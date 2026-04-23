from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from src.state import AgentState
from src.agents import (
    hyde_researcher_node, reranker_node, compliance_node, 
    critic_node, writer_node, web_search_node
)
from src.utils.privacy import privacy_tool
from src.utils.cache import semantic_cache

def cache_node(state: AgentState):
    cached_data = semantic_cache.check_cache(state["user_query"])
    if cached_data:
        return {
            "final_report": json.loads(cached_data["final_report"]),
            "filtered_context": json.loads(cached_data["filtered_context"]),
            "context": ["CACHE_HIT"]
        }
    return {"context": []}

def privacy_guard_node(state: AgentState):
    print("\n" + "="*30)
    print("--- [PRIVACY NODE] REDACTING DATA ---")
    safe_query = privacy_tool.redact(state.get("user_query", ""))
    return {"user_query": safe_query}

# --- ROUTING LOGIC ---
def route_after_cache(state: AgentState):
    # Jika context berisi flag cache, langsung melompat ke END
    if "CACHE_HIT" in state.get("context", []):
        return END
    
    # Return langsung dalam bentuk list untuk memicu eksekusi PARALEL (Fan-Out)
    return ["web_searcher", "researcher"]

workflow = StateGraph(AgentState)

# Pendaftaran Node (Pastikan semua node sudah di-add di sini sebelumnya)
workflow.add_node("privacy_guard", privacy_guard_node)
workflow.add_node("cache_layer", cache_node)
workflow.add_node("web_searcher", web_search_node)
workflow.add_node("researcher", hyde_researcher_node)
workflow.add_node("reranker", reranker_node)
workflow.add_node("compliance", compliance_node)
workflow.add_node("critic", critic_node)
workflow.add_node("writer", writer_node)

# --- ALUR PARALEL & KONDISIONAL ---
workflow.add_edge(START, "privacy_guard")
workflow.add_edge("privacy_guard", "cache_layer")

# Cukup panggil fungsi routernya, LangGraph akan mengurus mapping list-nya
workflow.add_conditional_edges(
    "cache_layer",
    route_after_cache
)

# Fan-in: Keduanya otomatis berjalan bersamaan dan bertemu di reranker
workflow.add_edge("web_searcher", "reranker")
workflow.add_edge("researcher", "reranker")

# Linear Flow sisanya
workflow.add_edge("reranker", "compliance")
workflow.add_edge("compliance", "critic")
workflow.add_edge("critic", "writer")
workflow.add_edge("writer", END)

memory = MemorySaver()
app = workflow.compile(checkpointer=memory)