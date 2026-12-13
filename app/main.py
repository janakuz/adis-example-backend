from contextlib import asynccontextmanager
from typing import Dict
import uuid

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from app import models  # noqa: F401 - register ORM models with Base.metadata
from app.database import Base, engine, get_db
from app.models import ServerRecommendationLog, User
from app.schemas import RecommendationClickRequest, RecommendationClickResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize server-side database tables on startup."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Local Smart Music Player Backend",
    lifespan=lifespan,
)


@app.get("/health")
def health_check() -> Dict[str, str]:
    """Health check endpoint returning service status."""
    return {"status": "ok"}


@app.post(
    "/recommendations/click",
    response_model=RecommendationClickResponse,
    status_code=status.HTTP_200_OK,
)
def logClickEvent(
    payload: RecommendationClickRequest,
    db: Session = Depends(get_db),
) -> ServerRecommendationLog:
    """Verify the user exists and log an affiliate click on ServerRecommendationLog."""
    user = (
        db.query(User)
        .filter(User.google_account_id == payload.google_account_id)
        .first()
    )
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    log_entry = (
        db.query(ServerRecommendationLog)
        .filter(
            ServerRecommendationLog.google_account_id == payload.google_account_id,
            ServerRecommendationLog.source_album_mbid == payload.source_album_mbid,
            ServerRecommendationLog.recommended_album_mbid == payload.recommended_album_mbid,
        )
        .first()
    )

    if log_entry is not None:
        log_entry.is_clicked = True
        log_entry.similarity_score = payload.similarity_score
    else:
        log_entry = ServerRecommendationLog(
            recommendation_id=str(uuid.uuid4()),
            google_account_id=payload.google_account_id,
            source_album_mbid=payload.source_album_mbid,
            recommended_album_mbid=payload.recommended_album_mbid,
            similarity_score=payload.similarity_score,
            is_clicked=True,
            display_count=0,
        )
        db.add(log_entry)

    db.commit()
    db.refresh(log_entry)
    return log_entry
