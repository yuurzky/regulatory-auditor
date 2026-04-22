from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from src.state import AgentState
from src.agents.privacy_guard import privacy_guard_node
from src.agents.researcher import hyde_researcher_node
from src.agents.reranker import reranker_node
from src.agents.compliance import compliance_node
from src.agents.writer import writer_node
from src.agents.web_searcher import web_search_node
from src.utils.privacy import privacy_tool

def privacy_guard_node(state: AgentState):
    print("--- [PRIVACY NODE] REDACTING SENSITIVE DATA ---")
    
    # Gunakan .get() dengan default value
    user_query = state.get("user_query", "")
    safe_query = privacy_tool.redact(user_query)
    
    # Ambil context, jika belum ada berikan list kosong
    raw_context = state.get("context", [])
    
    # Hanya lakukan redact jika context tidak kosong
    safe_context = [privacy_tool.redact(c) for c in raw_context] if raw_context else []
    
    return {
        "user_query": safe_query,
        "context": safe_context
    }

workflow = StateGraph(AgentState)

workflow.add_node("privacy_guard", privacy_guard_node)
workflow.add_node("web_searcher", web_search_node)
workflow.add_node("researcher", hyde_researcher_node)
workflow.add_node("reranker", reranker_node)
workflow.add_node("compliance", compliance_node)
workflow.add_node("critic", critic_node) # Tambahkan node critic
workflow.add_node("writer", writer_node)

# Alur baru
workflow.add_edge(START, "privacy_guard")
workflow.add_edge("privacy_guard", "web_searcher") # Cari di web dulu
workflow.add_edge("web_searcher", "researcher")
workflow.add_edge("researcher", "reranker")
workflow.add_edge("reranker", "compliance")
workflow.add_edge("compliance", "critic") # Ke critic dulu
workflow.add_edge("critic", "writer")      # Baru ke writer
workflow.add_edge("writer", END)

memory = MemorySaver()

# 4. Compile Graph
app = workflow.compile(checkpointer=memory)

def run_auditor(query: str):
    print(f"\n--- MEMULAI AUDIT: {query} ---")
    
    # Initial state
    inputs = {"user_query": query}
    
    # Jalankan aplikasi
    config = {"configurable": {"thread_id": "1"}}
    output = app.invoke(inputs, config)
    
    print("\n" + "="*50)
    print("FINAL AUDIT REPORT")
    print("="*50)
    import json
    print(json.dumps(output["final_report"], indent=2))

if __name__ == "__main__":
    # Contoh query untuk KUHP Baru
    user_input = "Bagaimana aturan mengenai 'Check-in' hotel oleh pasangan tidak sah menurut UU No 1 Tahun 2023 dan apakah ini bersifat delik aduan?"
    run_auditor(user_input)