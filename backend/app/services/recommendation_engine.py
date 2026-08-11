from __future__ import annotations
import hashlib
from urllib.parse import urlparse
from cachetools import TTLCache
from app.core.config import get_settings
from app.models.schemas import RecommendationRequest, RecommendationResponse, SimilarIncident
from app.services.embeddings import EmbeddingService
from app.services.llm_service import LLMService
from app.services.vector_store import VectorStore


class RecommendationEngine:
    def __init__(self) -> None:
        s = get_settings()
        self.settings = s
        self.emb = EmbeddingService()
        self.store = VectorStore()
        self.llm = LLMService()
        self.cache = TTLCache(maxsize=5000, ttl=s.cache_ttl_seconds)

    def _confidence(self, distances: list[float]) -> float:
        if not distances:
            return 0.0
        top = distances[0]
        # cosine distance in [0,2] => transform to percentage-like confidence
        return round(max(0.0, min(1.0, 1.0 - (top / 2.0))), 3)

    def _source_instance(self) -> str:
        return urlparse(self.settings.sn_instance_url).netloc.lower()

    def recommend(self, req: RecommendationRequest) -> RecommendationResponse:
        cache_key_basis = f"{self._source_instance()}:{req.issue_description.strip().lower()}"
        cache_key = hashlib.sha256(cache_key_basis.encode("utf-8")).hexdigest()
        if cache_key in self.cache:
            return self.cache[cache_key]

        vec = self.emb.embed(req.issue_description)
        raw = self.store.query(vec, self.settings.top_k, where={"source_instance": self._source_instance()})
        metadatas = raw.get("metadatas", [[]])[0]
        distances = raw.get("distances", [[]])[0]

        similar: list[SimilarIncident] = []
        for i, md in enumerate(metadatas):
            similar.append(
                SimilarIncident(
                    number=md.get("number", ""),
                    short_description=md.get("short_description", ""),
                    issue_description=md.get("issue_description", ""),
                    resolution_notes=md.get("resolution_notes", ""),
                    resolution_code=md.get("resolution_code", ""),
                    assigned_to=md.get("assigned_to", ""),
                    category=md.get("category", ""),
                    subcategory=md.get("subcategory", ""),
                    score=round(1.0 - min(1.0, float(distances[i] if i < len(distances) else 1.0)), 4),
                )
            )

        llm_payload = self.llm.generate(req.issue_description, [s.model_dump() for s in similar])
        resp = RecommendationResponse(
            incident_summary=llm_payload.get("incident_summary", req.issue_description[:160]),
            similar_incidents=similar,
            historical_resolutions=llm_payload.get("historical_resolutions", [s.resolution_notes for s in similar if s.resolution_notes][:3]),
            recommended_steps=llm_payload.get("recommended_steps", []),
            suggested_resolution_notes=llm_payload.get("suggested_resolution_notes", ""),
            suggested_resolution_code=llm_payload.get("suggested_resolution_code", ""),
            possible_assignment_group=llm_payload.get("possible_assignment_group", "CSM_TEAM_GCC_IT_Hub_Support_Guru"),
            confidence_score=self._confidence([float(d) for d in distances]),
        )
        self.cache[cache_key] = resp
        return resp
