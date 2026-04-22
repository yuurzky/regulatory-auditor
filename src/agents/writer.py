from langchain_ollama import ChatOllama
from src.state import AgentState, AuditReport
from langchain_core.output_parsers import JsonOutputParser # Gunakan ini
import json
import re

def writer_node(state: AgentState):
    print("--- [AGENT C] SYNTHESIZING FINAL REPORT ---")
    llm = ChatOllama(model="llama3", base_url="http://localhost:11434", temperature=0)
    
    prompt = f"""
    TUGAS: Hasilkan JSON laporan audit hukum.
    TEMUAN: {state['conflicts']}
    
    FORMAT JSON WAJIB:
    {{
      "conflict_found": boolean,
      "resolution": "string",
      "risk_score": integer,
      "citations": ["string"]
    }}
    
    ATURAN: HANYA OUTPUT JSON. JANGAN ADA TEKS LAIN.
    """
    
    response = llm.invoke(prompt)
    content = response.content.strip()
    
    try:
        # STRATEGI: Ambil teks di antara kurung kurawal pertama dan terakhir
        match = re.search(r'\{.*\}', content, re.DOTALL)
        if match:
            json_str = match.group(0)
            # Bersihkan escape character yang sering bikin crash di Llama 3
            json_str = json_str.replace('\\n', ' ').replace('\\"', '"')
            parsed_report = json.loads(json_str)
        else:
            raise ValueError("No JSON found")
            
        return {"final_report": parsed_report}
    except Exception as e:
        print(f"ULTIMATE PARSE FAILED: {content[:100]}...")
        return {"final_report": {
            "conflict_found": False, 
            "resolution": "Parsing Error: LLM output was too chatty.", 
            "risk_score": 0, 
            "citations": []
        }}