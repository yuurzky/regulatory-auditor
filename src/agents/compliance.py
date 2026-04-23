from langchain_ollama import ChatOllama
from src.state import AgentState

def compliance_node(state: AgentState):
    print("\n--- [AGENT B] PERFORMING LEGAL ANALYSIS ---")
    llm = ChatOllama(model="llama3", temperature=0)
    
    context_str = "\n\n".join(state.get("filtered_context", []))
    
    if not context_str:
        return {"conflicts": ["RESOLUSI: Tidak ada pasal relevan ditemukan.\nRISIKO: 0\nPASAL: Tidak ada"]}
    
    prompt = f"""
    QUERY: {state['user_query']}
    KONTEKS HUKUM: {context_str}

    TUGAS: Lakukan analisis hukum berdasarkan konteks.

    ATURAN MUTLAK FORMAT OUTPUT:
    Kamu WAJIB mengeluarkan output persis dengan template di bawah ini, tanpa teks tambahan sebelum atau sesudahnya.

    RESOLUSI: [Tuliskan analisis dan kesimpulan hukummu di sini]
    RISIKO: [Tuliskan SATU ANGKA dari skala 1-10]
    PASAL: [Sebutkan nomor pasal saja, misal: Pasal 240]
    """
    
    response = llm.invoke(prompt)
    print(f"LOG: Hasil Analisis B:\n{response.content[:150]}...")
    return {"conflicts": [response.content]}