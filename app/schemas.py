from typing import Optional

from pydantic import BaseModel, ConfigDict


class RecommendationClickRequest(BaseModel):
    """Request payload for logging an affiliate recommendation click event."""

    google_account_id: str
    source_album_mbid: str
    recommended_album_mbid: str
    similarity_score: float


class RecommendationClickResponse(BaseModel):
    """Response payload representing the persisted ServerRecommendationLog row."""

    model_config = ConfigDict(from_attributes=True)

    recommendation_id: str
    google_account_id: Optional[str] = None
    source_album_mbid: str
    recommended_album_mbid: str
    link: Optional[str] = None
    similarity_score: float
    is_clicked: bool
    display_count: int
