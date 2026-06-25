from fastapi import APIRouter, Depends, Header, HTTPException
from app.core.config import get_settings
from app.models.schemas import FeedbackRequest, RecommendationRequest, RecommendationResponse
from app.services.recommendation_engine import RecommendationEngine
from app.services.servicenow_client import ServiceNowClient

router = APIRouter()
engine = RecommendationEngine()
sn_client = ServiceNowClient()


def guard_api_key(x_api_key: str = Header(default="")) -> None:
    expected = get_settings().app_api_key
    if not expected or x_api_key != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.post("/recommend", response_model=RecommendationResponse, dependencies=[Depends(guard_api_key)])
def recommend(payload: RecommendationRequest) -> RecommendationResponse:
    return engine.recommend(payload)


@router.post("/feedback", dependencies=[Depends(guard_api_key)])
def feedback(payload: FeedbackRequest) -> dict:
    # Store feedback in custom table (create in SN): u_ai_recommendation_feedback
    record = {
        "u_interaction": payload.interaction_sys_id,
        "u_recommendation_hash": payload.recommendation_hash,
        "u_helpful": "true" if payload.helpful else "false",
        "u_comment": payload.comment or "",
    }
    sn_client.insert_feedback("u_ai_recommendation_feedback", record)
    return {"status": "saved"}
