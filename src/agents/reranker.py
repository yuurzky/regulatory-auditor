from langchain_ollama import ChatOllama
from src.state import AgentState

def reranker_node(state: AgentState):
    print("--- [AGENT RERANKER] FILTERING CONTEXT ---")
    llm = ChatOllama(model="llama3", temperature=0)
    
    context_str = "\n\n".join([f"DOC {i}: {c}" for i, c in enumerate(state['context'])])
    
    prompt = f"""
    QUERY USER: {state['user_query']}
    
    KANDIDAT PASAL:
    {context_str}
    
    TUGAS:
    Pilih maksimal 3 Pasal/Ayat yang PALING RELEVAN secara hukum untuk menjawab query.
    Buang dokumen yang hanya mengandung kata kunci mirip tapi topiknya tidak nyambung.
    
    OUTPUT: Berikan isi teks Pasal/Ayat yang terpilih saja, dipisahkan dengan garis baru.
    """
    
    response = llm.invoke(prompt)
    return {"context": [response.content]}