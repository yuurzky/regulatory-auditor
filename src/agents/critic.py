from langchain_ollama import ChatOllama
from src.state import AgentState

def critic_node(state: AgentState):
    print("\n--- [AGENT CRITIC] VALIDATING LEGAL ANALYSIS ---")
    llm = ChatOllama(model="llama3", temperature=0)
    
    # Ambil analisis dari Agent B
    analysis = "\n".join(state.get("conflicts", []))
    context_str = "\n\n".join(state.get("context", []))
    
    prompt = f"""
    ROLE: Auditor Hukum Senior.
    TUGAS: Validasi temuan hukum Agent B berikut. Pastikan tidak ada halusinasi pasal.
    
    KONTEKS HUKUM ASLI: 
    {context_str}
    
    ANALISIS AGENT B: 
    {analysis}
    
    ATURAN MUTLAK FORMAT OUTPUT:
    1. KAMU WAJIB MENGGUNAKAN BAHASA INDONESIA. DILARANG KERAS MENGGUNAKAN BAHASA INGGRIS.
    2. Keluarkan output persis dengan template di bawah ini. JANGAN tulis penjelasan lain.
    
    RESOLUSI: [Tuliskan hasil validasi dan kesimpulan akhirmu di sini dalam Bahasa Indonesia]
    RISIKO: [Tuliskan angka 1-10]
    PASAL: [Sebutkan nomor pasal yang tervalidasi]
    """
    
    response = llm.invoke(prompt)
    print(f"LOG: Critic Output:\n{response.content[:150]}...")
    
    # Timpa state dengan hasil yang sudah divalidasi dan diformat
    return {"conflicts": [response.content]}