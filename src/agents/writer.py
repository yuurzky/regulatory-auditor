import json
import re
from src.utils.cache import semantic_cache
from src.state import AgentState

def writer_node(state: AgentState):
    print("\n--- [AGENT C] FINALIZING JSON REPORT ---")
    raw_findings = "\n".join(state.get("conflicts", []))
    
    # 1. Ekstraksi Multi-line Resolusi (Memakai re.DOTALL agar .* membaca enter)
    res_match = re.search(r"RESOLUSI:\s*(.*?)(?=\nRISIKO:|$)", raw_findings, re.IGNORECASE | re.DOTALL)
    resolution = res_match.group(1).strip() if res_match else "Gagal ekstrak resolusi."
    
    # Bersihkan jika ada bintang markdown (**)
    resolution = resolution.replace("**", "")
    
    # 2. Ekstraksi Risiko
    risk_match = re.search(r"RISIKO:\s*(\d+)", raw_findings, re.IGNORECASE)
    risk_score = int(risk_match.group(1)) if risk_match else 0
    
    # 3. Ekstraksi Pasal
    citations = re.findall(r"Pasal\s+\d+", raw_findings, re.IGNORECASE)
    
    print(f"DEBUG: Extracted Resolution: {resolution[:50]}...")
    print(f"DEBUG: Extracted Risk: {risk_score}")
    print(f"DEBUG: Extracted Citations: {list(set(citations))}")

    final_report = {
        "conflict_found": True if risk_score > 0 else False,
        "resolution": resolution,
        "risk_score": risk_score,
        "citations": list(set(citations))
    }
    
    # Di bagian akhir writer_node
    semantic_cache.save_to_cache(
        state["user_query"], 
        final_report, 
        state.get("filtered_context", [])
    )

    print("--- AUDIT PROCESS COMPLETED ---" + "\n" + "="*30)
    return {"final_report": final_report}