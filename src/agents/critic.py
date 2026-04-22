from langchain_ollama import ChatOllama
from src.state import AgentState

def critic_node(state: AgentState):
    print("--- [AGENT D] FINAL VALIDATION ---")
    llm = ChatOllama(model="llama3", base_url="http://localhost:11434", temperature=0)
    
    findings = "\n".join(state["conflicts"])
    
    prompt = f"""
    TUGAS: Validasi temuan hukum berikut.
    TEMUAN: {findings}

    KRITERIA:
    1. Jika temuan menyebut Pasal 411 atau 412 sebagai Delik Aduan, itu BENAR (sesuai KUHP 2023).
    2. Pastikan laporan tidak berakhir dengan 'Data Tidak Relevan' jika Pasal 411/412 sudah ditemukan.
    
    Tuliskan kembali hasil analisis yang sudah divalidasi dan diperbaiki.
    """
    response = llm.invoke(prompt)
    return {"conflicts": [response.content]}