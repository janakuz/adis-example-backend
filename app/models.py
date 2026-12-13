from sqlalchemy import BigInteger, Boolean, Column, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    """Server-side subscription record for an authenticated Android app user."""

    __tablename__ = "USER_SUBSCRIPTION"

    google_account_id = Column(String, primary_key=True, index=True)
    device_id = Column(String, nullable=False)
    subscription_status = Column(Boolean, nullable=False, default=False)
    token_expiration = Column(BigInteger, nullable=False, default=0)

    recommendation_logs = relationship(
        "ServerRecommendationLog",
        back_populates="user",
        cascade="all, delete-orphan",
    )


class ServerRecommendationLog(Base):
    """Server-side analytics log for user interactions with recommended albums."""

    __tablename__ = "SERVER_RECOMMENDATION_LOG"

    recommendation_id = Column(String, primary_key=True, index=True)
    google_account_id = Column(
        String,
        ForeignKey("USER_SUBSCRIPTION.google_account_id"),
        nullable=True,
        index=True,
    )
    source_album_mbid = Column(String, nullable=False, index=True)
    recommended_album_mbid = Column(String, nullable=False, index=True)
    link = Column(String, nullable=True)
    similarity_score = Column(Float, nullable=False)
    is_clicked = Column(Boolean, nullable=False, default=False)
    display_count = Column(Integer, nullable=False, default=0)

    user = relationship("User", back_populates="recommendation_logs")
