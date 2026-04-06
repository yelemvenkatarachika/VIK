from pydantic import BaseModel
from typing import List

class MatchDetail(BaseModel):
    bullet: str
    similarity_score: float

class GapAnalysis(BaseModel):
    missing_skills: List[str]
    underrepresented_skills: List[str]
    low_alignment_bullets: List[MatchDetail]

class DiagnosticResponse(BaseModel):
    job_title: str
    overall_match_percentage: float
    ats_keyword_match_percentage: float
    gap_analysis: GapAnalysis
    recommendations: List[str]
