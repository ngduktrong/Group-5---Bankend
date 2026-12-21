from collections.abc import Iterator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.core.database import Base, get_db
from app.main import app
from app.models.feedback import Feedback


client = TestClient(app)


@pytest.fixture
def session_factory() -> Iterator[sessionmaker[Session]]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    testing_session_factory = sessionmaker(
        bind=engine,
        autoflush=False,
        expire_on_commit=False,
    )

    def override_get_db() -> Iterator[Session]:
        with testing_session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    yield testing_session_factory
    app.dependency_overrides.pop(get_db, None)
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_feedback() -> None:
    response = client.post(
        "/api/v1/feedbacks",
        json={"topic": "UI", "content": "Improve the dashboard"},
    )
    assert response.status_code == 200
    assert response.json()["topic"] == "UI"


def test_filter_feedbacks_by_topic_returns_matching_feedbacks_and_count(
    session_factory: sessionmaker[Session],
) -> None:
    with session_factory() as session:
        session.add_all(
            [
                Feedback(topic="UI", content="Improve the dashboard"),
                Feedback(topic="Backend", content="Add an endpoint"),
                Feedback(topic="UI", content="Improve navigation"),
            ]
        )
        session.commit()

    response = client.get("/api/v1/feedbacks/by-topic", params={"topic": "UI"})

    assert response.status_code == 200
    assert response.json()["topic"] == "UI"
    assert response.json()["count"] == 2
    assert [item["content"] for item in response.json()["feedbacks"]] == [
        "Improve the dashboard",
        "Improve navigation",
    ]


def test_filter_feedbacks_by_topic_returns_empty_result(
    session_factory: sessionmaker[Session],
) -> None:
    response = client.get(
        "/api/v1/feedbacks/by-topic",
        params={"topic": "Unknown"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "topic": "Unknown",
        "count": 0,
        "feedbacks": [],
    }

