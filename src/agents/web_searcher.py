import os
from src.state import AgentState

# Robust import strategy
try:
    from langchain_tavily import TavilySearchResults
except ImportError:
    # Fallback ke community tools jika partner package bermasalah
    from langchain_community.tools.tavily_search import TavilySearchResults

def web_search_node(state: AgentState):
    print("--- [WEB SEARCHER] SEARCHING FOR REAL-TIME CONTEXT ---")
    
    if not os.environ.get("TAVILY_API_KEY"):
        return {"conflicts": state.get("conflicts", []) + ["Web Search di-skip: API Key tidak ditemukan."]}

    # Inisialisasi tool
    try:
        search = TavilySearchResults(max_results=3)
        search_results = search.invoke(state["user_query"])
        
        web_context = "\n\n".join([
            f"Source: {res['url']}\nContent: {res['content']}" 
            for res in search_results
        ])
        
        current_context = state.get("context", [])
        return {"context": current_context + [f"WEB DATA:\n{web_context}"]}
    except Exception as e:
        print(f"Web Search Error: {e}")
        return {"context": state.get("context", [])}