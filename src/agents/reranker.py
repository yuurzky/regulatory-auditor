import re
from langchain_ollama import ChatOllama
from src.state import AgentState

def reranker_node(state: AgentState):
    print("\n" + "-"*20)
    print("--- [AGENT RERANKER] ENTITY-MATCHING FILTER ---")
    llm = ChatOllama(model="llama3.2:1b", temperature=0)
    
    input_docs = state.get("context", [])
    context_str = "\n\n".join([f"<DOKUMEN_{i}>\n{c}\n</DOKUMEN_{i}>" for i, c in enumerate(input_docs)])
    
    prompt = f"""
    QUERY: {state['user_query']}
    PILIHAN DOKUMEN:
    {context_str}
    
    TUGAS SEBAGAI HAKIM STRICT:
    1. Identifikasi OBJEK/KORBAN utama di dalam QUERY (misal: "pemerintah").
    2. Cari dokumen yang SECARA EKSPLISIT mengatur tentang objek tersebut.
    3. ABAIKAN dokumen yang membahas hal lain (seperti lagu kebangsaan, bendera, atau individu umum) meskipun ada kata "menghina".
    
    ATURAN MUTLAK:
    - Pilih 1 pasal yang paling akurat.
    - COPAS teks pasalnya SECARA UTUH dari nomor pasal hingga selesai.
    - DILARANG MERINGKAS. DILARANG MEMBERI KALIMAT PENGANTAR.
    - Mulai jawabanmu langsung dengan kata "Pasal".
    
    CONTOH OUTPUT BENAR:
    Pasal 240
    (1) Setiap Orang yang Di Muka Umum dengan lisan atau tulisan menghina pemerintah...
    """
    
    response = llm.invoke(prompt)
    raw_output = response.content.strip()
    
    # Programmatic Slice: Memastikan output dimulai dari "Pasal"
    match = re.search(r'(Pasal\s+\d+.*)', raw_output, re.IGNORECASE | re.DOTALL)
    clean_output = match.group(1).strip() if match else raw_output
        
    print(f"LOG: Reranker Output (Cleaned):\n{clean_output[:150]}...")
    
    if "DATA TIDAK RELEVAN" in clean_output.upper():
        print("LOG: Reranker membuang semua dokumen.")
        return {"filtered_context": []} # <-- UBAH INI
        
    return {"filtered_context": [clean_output]}