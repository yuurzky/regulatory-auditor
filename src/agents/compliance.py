from langchain_ollama import ChatOllama
from src.state import AgentState

def compliance_node(state: AgentState):
    print("--- [AGENT B] ANALYZING WITH STRICT CONTEXT ---")
    llm = ChatOllama(model="llama3", base_url="http://localhost:11434", temperature=0)
    
    # Gabungkan context, pastikan tidak kosong
    context_str = "\n\n".join(state.get("context", []))
    
    prompt = f"""
    ROLE: Auditor Hukum Senior yang SANGAT DISIPLIN.
    
    TUGAS: Kamu adalah Auditor Hukum. 
    Jika di dalam KONTEKS terdapat nomor pasal yang relevan dengan QUERY (misal: Pasal 245 untuk penghinaan), 
    maka kamu WAJIB menganalisis isinya. 

    Jangan menyerah dengan bilang 'DATA TIDAK DIKETAHUI' jika teks pasal tersebut ada di KONTEKS.
    Fokus pada hukuman, subjek, dan jenis deliknya.

    TUGAS: Analisis konteks berikut terhadap query user.
    PENTING: Jika di dalam konteks ada pasal yang menyebutkan kata 'Penghinaan', 'Menista', atau 'Kekuasaan Umum', 
    kamu HARUS menjelaskan isinya meskipun nomor pasalnya tidak disebutkan secara eksplisit oleh user.
    
    QUERY USER: "{state['user_query']}"
    
    KONTEKS DOKUMEN:
    {context_str}

    ATURAN MUTLAK (ZERO-TOLERANCE):
    1. HANYA gunakan informasi dari KONTEKS DOKUMEN di atas. 
    2. JANGAN gunakan pengetahuan internal kamu tentang pasal lain (seperti pasal kohabitasi atau zina) jika tidak ada di teks KONTEKS.
    3. Jika KONTEKS berisi Pasal 245 (Penghinaan Pemerintah), maka fokus HANYA pada penghinaan pemerintah.
    4. Jika KONTEKS sama sekali tidak relevan dengan QUERY, jawab dengan: "DATA TIDAK RELEVAN".
    5. JANGAN BERHALUSINASI menghubungkan topik yang berbeda.
    """
    response = llm.invoke(prompt)
    return {"conflicts": [response.content]}