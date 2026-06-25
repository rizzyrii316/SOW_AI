from typing import List, Optional
from pydantic import BaseModel, Field


class RecommendationRequest(BaseModel):
    issue_description: str = Field(min_length=5)
    short_description: Optional[str] = ""
    category: Optional[str] = ""
    subcategory: Optional[str] = ""
    channel: Optional[str] = ""
    interaction_sys_id: Optional[str] = ""


class SimilarIncident(BaseModel):
    number: str
    short_description: str
    issue_description: str
    resolution_notes: str
    resolution_code: str
    assigned_to: str
    category: str
    subcategory: str
    score: float


class RecommendationResponse(BaseModel):
    incident_summary: str
    similar_incidents: List[SimilarIncident]
    historical_resolutions: List[str]
    recommended_steps: List[str]
    suggested_resolution_notes: str
    suggested_resolution_code: str
    possible_assignment_group: str
    confidence_score: float
    disclaimer: str = "AI recommendation. Validate before closure."


class FeedbackRequest(BaseModel):
    interaction_sys_id: str
    recommendation_hash: str
    helpful: bool
    comment: Optional[str] = ""
