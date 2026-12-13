from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as main_module
from app.database import Base, get_db
from app.models import ServerRecommendationLog, User


@pytest.fixture()
def db_session(monkeypatch) -> Generator[Session, None, None]:
    """Provide an isolated in-memory SQLite database session for endpoint tests."""
    test_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    monkeypatch.setattr(main_module, "engine", test_engine)

    def override_get_db() -> Generator[Session, None, None]:
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    main_module.app.dependency_overrides[get_db] = override_get_db
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        main_module.app.dependency_overrides.clear()


def test_log_click_updates_existing_recommendation(db_session: Session) -> None:
    """Scenario 2: Clicking a recommended album link updates is_clicked on existing row."""
    user = User(
        google_account_id="google-user-1",
        device_id="device-abc",
        subscription_status=True,
        token_expiration=1900000000,
    )
    existing_log = ServerRecommendationLog(
        recommendation_id="rec-123",
        google_account_id="google-user-1",
        source_album_mbid="src-mbid-001",
        recommended_album_mbid="rec-mbid-002",
        link="https://example.com/album/rec-mbid-002",
        similarity_score=0.85,
        is_clicked=False,
        display_count=3,
    )
    db_session.add_all([user, existing_log])
    db_session.commit()

    payload = {
        "google_account_id": "google-user-1",
        "source_album_mbid": "src-mbid-001",
        "recommended_album_mbid": "rec-mbid-002",
        "similarity_score": 0.85,
    }

    with TestClient(main_module.app) as client:
        response = client.post("/recommendations/click", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["recommendation_id"] == "rec-123"
    assert data["google_account_id"] == "google-user-1"
    assert data["source_album_mbid"] == "src-mbid-001"
    assert data["recommended_album_mbid"] == "rec-mbid-002"
    assert data["similarity_score"] == 0.85
    assert data["is_clicked"] is True
    assert data["display_count"] == 3
    assert data["link"] == "https://example.com/album/rec-mbid-002"

    db_session.expire_all()
    rows = db_session.query(ServerRecommendationLog).all()
    assert len(rows) == 1
    assert rows[0].is_clicked is True


def test_log_click_inserts_new_row_when_not_present(db_session: Session) -> None:
    """Clicking a recommendation creates a new ServerRecommendationLog row if none exists."""
    user = User(
        google_account_id="google-user-2",
        device_id="device-xyz",
        subscription_status=False,
        token_expiration=0,
    )
    db_session.add(user)
    db_session.commit()

    payload = {
        "google_account_id": "google-user-2",
        "source_album_mbid": "src-mbid-111",
        "recommended_album_mbid": "rec-mbid-222",
        "similarity_score": 0.92,
    }

    with TestClient(main_module.app) as client:
        response = client.post("/recommendations/click", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["recommendation_id"]
    assert data["google_account_id"] == "google-user-2"
    assert data["source_album_mbid"] == "src-mbid-111"
    assert data["recommended_album_mbid"] == "rec-mbid-222"
    assert data["similarity_score"] == 0.92
    assert data["is_clicked"] is True
    assert data["display_count"] == 0

    db_session.expire_all()
    saved = (
        db_session.query(ServerRecommendationLog)
        .filter_by(recommendation_id=data["recommendation_id"])
        .first()
    )
    assert saved is not None
    assert saved.is_clicked is True


def test_log_click_returns_404_when_user_not_found(db_session: Session) -> None:
    """Reject click logging with 404 when the user does not exist in USER_SUBSCRIPTION."""
    payload = {
        "google_account_id": "unknown-user",
        "source_album_mbid": "src-mbid-001",
        "recommended_album_mbid": "rec-mbid-002",
        "similarity_score": 0.75,
    }

    with TestClient(main_module.app) as client:
        response = client.post("/recommendations/click", json=payload)

    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"
    assert db_session.query(ServerRecommendationLog).count() == 0


def test_log_click_validates_required_fields(db_session: Session) -> None:
    """Missing required fields return 422 validation error."""
    with TestClient(main_module.app) as client:
        response = client.post(
            "/recommendations/click",
            json={"google_account_id": "google-user-1"},
        )

    assert response.status_code == 422
