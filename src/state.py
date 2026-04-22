from typing import TypedDict, List
from pydantic import BaseModel, Field

class AuditReport(BaseModel):
    conflict_found: bool = Field(description="Apakah ada kontradiksi hukum?")
    resolution: str = Field(description="Saran penyelesaian kontradiksi")
    risk_score: int = Field(description="Skala risiko 1-10")
    citations: List[str] = Field(description="Referensi pasal terkait")

class AgentState(TypedDict):
    user_query: str
    context: List[str]
    conflicts: List[str]
    critic_feedback: str # Field baru
    final_report: dict