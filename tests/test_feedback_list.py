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
        # Deliberately insert rows out of timestamp order so an ID-only sort
        # cannot accidentally pass this newest-first assertion.
        db.add_all([newest, oldest, same_time_first, same_time_second])
        db.commit()
        expected_ids = [newest.id, same_time_second.id, same_time_first.id, oldest.id]

    response = client.get("/api/v1/feedbacks")

    assert response.status_code == 200
    items = response.json()
    assert [item["id"] for item in items] == expected_ids

    expected_feedbacks = [newest, same_time_second, same_time_first, oldest]
    assert [item["content"] for item in items] == [item.content for item in expected_feedbacks]
    for response_item, expected in zip(items, expected_feedbacks):
        actual_created_at = datetime.fromisoformat(response_item["created_at"])
        if actual_created_at.tzinfo is None:
            actual_created_at = actual_created_at.replace(tzinfo=timezone.utc)
        else:
            actual_created_at = actual_created_at.astimezone(timezone.utc)
        expected_created_at = expected.created_at
        if expected_created_at.tzinfo is None:
            expected_created_at = expected_created_at.replace(tzinfo=timezone.utc)
        else:
            expected_created_at = expected_created_at.astimezone(timezone.utc)
        assert actual_created_at == expected_created_at
        assert response_item["topic"] == expected.topic
        assert response_item["topic_source"] == expected.topic_source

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


def test_list_feedbacks_by_topic_returns_matching_content_topic_and_timestamps(isolated_client) -> None:
    client, SessionLocal = isolated_client
    with SessionLocal() as db:
        matching = Feedback(
            content="Mong có thêm buổi trao đổi định kỳ với mentor.",
            topic="Mentor",
            topic_source="manual",
            created_at=datetime(2026, 12, 22, 9, 30, tzinfo=timezone.utc),
            updated_at=datetime(2026, 12, 22, 10, 0, tzinfo=timezone.utc),
        )
        db.add_all([
            matching,
            Feedback(
                content="Lịch học nên được thông báo sớm hơn.",
                topic="Lịch học",
                topic_source="manual",
                created_at=datetime(2026, 12, 21, 9, 0, tzinfo=timezone.utc),
                updated_at=datetime(2026, 12, 21, 9, 0, tzinfo=timezone.utc),
            ),
        ])
        db.commit()

    response = client.get("/api/v1/feedbacks/by-topic", params={"topic": "  Mentor  "})

    assert response.status_code == 200
    payload = response.json()
    assert payload["count"] == 1
    assert len(payload["items"]) == 1
    item = payload["items"][0]
    assert item["content"] == "Mong có thêm buổi trao đổi định kỳ với mentor."
    assert item["topic"] == "Mentor"
    assert item["created_at"] == "2026-12-22T09:30:00"
    assert item["updated_at"] == "2026-12-22T10:00:00"


def test_list_feedbacks_by_topic_with_no_matches_returns_empty_items_and_zero_count(isolated_client) -> None:
    client, SessionLocal = isolated_client
    with SessionLocal() as db:
        seed_sample_data(db)

    response = client.get("/api/v1/feedbacks/by-topic", params={"topic": "Chủ đề chưa có"})

    assert response.status_code == 200
    assert response.json() == {"items": [], "count": 0}


@pytest.mark.parametrize("topic", ["", "   "])
def test_list_feedbacks_by_topic_rejects_blank_topic(topic: str, isolated_client) -> None:
    client, _ = isolated_client

    response = client.get("/api/v1/feedbacks/by-topic", params={"topic": topic})

    assert response.status_code == 422


def test_list_feedbacks_by_topic_rejects_topic_over_max_length(isolated_client) -> None:
    client, _ = isolated_client

    response = client.get("/api/v1/feedbacks/by-topic", params={"topic": "x" * 256})

    assert response.status_code == 422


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
