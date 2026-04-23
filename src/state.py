from typing import TypedDict, List, Annotated
import operator
from pydantic import BaseModel, Field

class AuditReport(BaseModel):
    conflict_found: bool = Field(description="Apakah ada kontradiksi hukum?")
    resolution: str = Field(description="Saran penyelesaian kontradiksi")
    risk_score: int = Field(description="Skala risiko 1-10")
    citations: List[str] = Field(description="Referensi pasal terkait")

class AgentState(TypedDict):
    user_query: str
    context: Annotated[list[str], operator.add]
    filtered_context: list[str]  # <-- TAMBAHKAN INI (Tanpa operator.add agar bisa ditimpa)
    conflicts: list[str]
    final_report: dict