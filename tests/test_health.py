from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect
from sqlalchemy.pool import StaticPool

import app.main as main_module
from app.database import get_database_url
from app.models import ServerRecommendationLog, User


def test_get_database_url_reads_env_and_defaults_to_localhost(monkeypatch) -> None:
    """Verify DATABASE_URL is read from env and falls back to localhost PostgreSQL."""
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg2://user:pass@localhost:5432/custom_db")
    assert get_database_url() == "postgresql+psycopg2://user:pass@localhost:5432/custom_db"

    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("POSTGRES_USER", raising=False)
    monkeypatch.delenv("POSTGRES_PASSWORD", raising=False)
    monkeypatch.delenv("POSTGRES_HOST", raising=False)
    monkeypatch.delenv("POSTGRES_PORT", raising=False)
    monkeypatch.delenv("POSTGRES_DB", raising=False)
    assert get_database_url() == "postgresql+psycopg2://postgres:password@localhost:5432/smart_music_player"


def test_health_check_and_table_initialization(monkeypatch) -> None:
    """Verify startup initializes the expected tables and GET /health returns 200 OK."""
    test_engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    monkeypatch.setattr(main_module, "engine", test_engine)

    with TestClient(main_module.app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

    inspector = inspect(test_engine)
    table_names = set(inspector.get_table_names())
    assert User.__tablename__ == "USER_SUBSCRIPTION"
    assert ServerRecommendationLog.__tablename__ == "SERVER_RECOMMENDATION_LOG"
    assert table_names == {"USER_SUBSCRIPTION", "SERVER_RECOMMENDATION_LOG"}

    user_columns = {col["name"] for col in inspector.get_columns("USER_SUBSCRIPTION")}
    assert user_columns == {
        "google_account_id",
        "device_id",
        "subscription_status",
        "token_expiration",
    }

    log_columns = {col["name"] for col in inspector.get_columns("SERVER_RECOMMENDATION_LOG")}
    assert log_columns == {
        "recommendation_id",
        "google_account_id",
        "source_album_mbid",
        "recommended_album_mbid",
        "link",
        "similarity_score",
        "is_clicked",
        "display_count",
    }
