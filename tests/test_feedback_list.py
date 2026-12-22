from datetime import datetime, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.seed import SAMPLE_FEEDBACKS, seed_sample_data
from app.db.session import get_db
from app.main import app
from app.models.feedback import Feedback


@pytest.fixture()
def isolated_client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    previous_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            yield client, TestingSessionLocal
    finally:
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


def test_list_feedbacks_empty_returns_empty_list(isolated_client) -> None:
    client, _ = isolated_client

    response = client.get("/api/v1/feedbacks")

    assert response.status_code == 200
    assert response.json() == []


def test_list_feedbacks_returns_newest_first_with_id_tie_breaker(isolated_client) -> None:
    client, SessionLocal = isolated_client
    same_time = datetime(2026, 12, 21, 10, 0, tzinfo=timezone.utc)

    with SessionLocal() as db:
        oldest = Feedback(
            content="Góp ý cũ nhất về điều hòa phòng thực tập.",
            topic="Cơ sở vật chất",
            topic_source="manual",
            created_at=datetime(2026, 12, 18, 9, 0, tzinfo=timezone.utc),
            updated_at=datetime(2026, 12, 18, 9, 0, tzinfo=timezone.utc),
        )
        same_time_first = Feedback(
            content="Góp ý cùng thời điểm nhưng tạo trước.",
            topic="Lịch học",
            topic_source="manual",
            created_at=same_time,
            updated_at=same_time,
        )
        same_time_second = Feedback(
            content="Góp ý cùng thời điểm nhưng tạo sau.",
            topic="Dự án",
            topic_source="manual",
            created_at=same_time,
            updated_at=same_time,
        )
        newest = Feedback(
            content="Góp ý mới nhất chưa gắn chủ đề.",
            topic=None,
            topic_source=None,
            created_at=datetime(2026, 12, 22, 8, 30, tzinfo=timezone.utc),
            updated_at=datetime(2026, 12, 22, 8, 30, tzinfo=timezone.utc),
        )
        db.add_all([oldest, same_time_first, same_time_second, newest])
        db.commit()
        expected_ids = [newest.id, same_time_second.id, same_time_first.id, oldest.id]

    response = client.get("/api/v1/feedbacks")

    assert response.status_code == 200
    items = response.json()
    assert [item["id"] for item in items] == expected_ids

    # Check fields and ensure no sender identity fields are exposed.
    forbidden_keys = {"name", "email", "user_id", "sender", "author"}
    expected_keys = {"id", "content", "topic", "topic_source", "created_at", "updated_at"}
    for item in items:
        assert set(item.keys()) == expected_keys
        assert forbidden_keys.isdisjoint(item.keys())
    assert items[0]["topic"] is None
    assert items[0]["topic_source"] is None
    assert items[-1]["topic"] == "Cơ sở vật chất"
    assert items[-1]["topic_source"] == "manual"


def test_list_feedbacks_returns_seeded_data_newest_first(isolated_client) -> None:
    client, SessionLocal = isolated_client

    with SessionLocal() as db:
        seed_sample_data(db)

    response = client.get("/api/v1/feedbacks")

    assert response.status_code == 200
    items = response.json()
    assert len(items) == len(SAMPLE_FEEDBACKS)
    timestamps = [datetime.fromisoformat(item["created_at"]) for item in items]
    assert timestamps == sorted(timestamps, reverse=True)


def test_list_feedbacks_compat_route_returns_newest_first(isolated_client) -> None:
    client, SessionLocal = isolated_client

    with SessionLocal() as db:
        older = Feedback(
            content="Góp ý đầu tiên qua route tương thích.",
            topic="Mentor",
            topic_source="manual",
            created_at=datetime(2026, 12, 19, 8, 0, tzinfo=timezone.utc),
            updated_at=datetime(2026, 12, 19, 8, 0, tzinfo=timezone.utc),
        )
        newer = Feedback(
            content="Góp ý mới hơn qua route tương thích.",
            topic="Khác",
            topic_source="manual",
            created_at=datetime(2026, 12, 22, 9, 0, tzinfo=timezone.utc),
            updated_at=datetime(2026, 12, 22, 9, 0, tzinfo=timezone.utc),
        )
        db.add_all([older, newer])
        db.commit()
        expected_ids = [newer.id, older.id]

    response = client.get("/api/feedbacks")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == expected_ids
