from collections.abc import Iterator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.db.base import Base
from app.db.session import get_db
from app.main import app


client = TestClient(app)


@pytest.fixture(autouse=True)
def isolate_database() -> Iterator[None]:
    existing_overrides = app.dependency_overrides.copy()
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    test_session = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        with test_session() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()
    app.dependency_overrides.update(existing_overrides)
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_delete_topic_returns_no_content_and_removes_topic() -> None:
    created = client.post("/api/v1/topics", json={"name": "Mentor"})
    assert created.status_code == 201

    response = client.delete(f"/api/v1/topics/{created.json()['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert all(topic["name"] != "Mentor" for topic in client.get("/api/v1/topics").json())


def test_delete_topic_returns_404_for_missing_id() -> None:
    response = client.delete("/api/v1/topics/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Topic not found"}


def test_create_feedback() -> None:
    response = client.post(
        "/api/v1/feedbacks",
        json={"content": "Wifi tại văn phòng thường chập chờn."},
    )
    assert response.status_code == 201
    assert response.json()["topic"] == "Cơ sở vật chất"
    assert response.json()["topic_source"] == "classified"
    assert response.json()["id"] > 0


def test_create_feedback_without_matching_keyword_uses_other_topic() -> None:
    response = client.post(
        "/api/v1/feedbacks",
        json={"content": "  Feedback without topic  "},
    )
    assert response.status_code == 201
    assert response.json()["content"] == "Feedback without topic"
    assert response.json()["topic"] == "Khác"
    assert response.json()["topic_source"] == "classified"


def test_create_feedback_rejects_client_supplied_topic() -> None:
    response = client.post(
        "/api/v1/feedbacks",
        json={"content": "Feedback text with enough characters", "topic": "Mentor"},
    )
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][-1] == "topic"


def test_create_feedback_rejects_client_supplied_topic_source() -> None:
    response = client.post(
        "/api/v1/feedbacks",
        json={"content": "Feedback text with enough characters", "topic_source": "automatic"},
    )
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][-1] == "topic_source"


def test_list_feedbacks_includes_created_feedback() -> None:
    content = "Integration check feedback"
    created = client.post("/api/v1/feedbacks", json={"content": content})
    assert created.status_code == 201

    response = client.get("/api/v1/feedbacks")
    assert response.status_code == 200
    assert any(item["id"] == created.json()["id"] and item["content"] == content for item in response.json())


def test_filter_feedbacks_by_topic_returns_matching_feedbacks_and_count() -> None:
    matching_feedback = client.post(
        "/api/v1/feedbacks",
        json={"content": "Wifi tại văn phòng thường xuyên bị chập chờn."},
    )
    other_feedback = client.post(
        "/api/v1/feedbacks",
        json={"content": "Mentor hướng dẫn kỹ năng lập trình rất dễ hiểu."},
    )
    another_matching_feedback = client.post(
        "/api/v1/feedbacks",
        json={"content": "Màn hình máy tính ở văn phòng thường xuyên bị lỗi."},
    )
    assert matching_feedback.status_code == 201
    assert other_feedback.status_code == 201
    assert another_matching_feedback.status_code == 201

    response = client.get(
        "/api/v1/feedbacks/by-topic",
        params={"topic": "Cơ sở vật chất"},
    )

    assert response.status_code == 200
    assert response.json()["count"] == 2
    assert {
        feedback["id"] for feedback in response.json()["items"]
    } == {
        matching_feedback.json()["id"],
        another_matching_feedback.json()["id"],
    }


def test_filter_feedbacks_by_topic_returns_empty_result_when_no_feedback_matches() -> None:
    response = client.get("/api/v1/feedbacks/by-topic", params={"topic": "No feedback"})

    assert response.status_code == 200
    assert response.json() == {"items": [], "count": 0}


def test_filter_feedbacks_by_topic_rejects_blank_topic() -> None:
    response = client.get("/api/v1/feedbacks/by-topic", params={"topic": "   "})

    assert response.status_code == 422


def test_role_endpoints_split_intern_management_and_owner_views() -> None:
    created = client.post(
        "/api/v1/feedbacks/intern",
        json={"content": "Máy tính và wifi trong phòng thực tập bị sự cố"},
    )
    assert created.status_code == 201
    assert created.json()["topic"] == "Cơ sở vật chất"
    assert created.json()["topic_source"] == "classified"

    management = client.get("/api/v1/feedbacks/management")
    assert management.status_code == 200
    assert created.json()["id"] in {item["id"] for item in management.json()}

    owner = client.get(
        "/api/v1/feedbacks/owner/by-topic",
        params={"topic": "Cơ sở vật chất"},
    )
    assert owner.status_code == 200
    assert owner.json()["count"] == 1
    assert owner.json()["items"][0]["id"] == created.json()["id"]


def test_intern_endpoint_does_not_accept_manual_topic() -> None:
    response = client.post(
        "/api/v1/feedbacks/intern",
        json={"content": "Góp ý thực tập sinh", "topic": "Dự án"},
    )
    assert response.status_code == 422


def test_create_feedback_rejects_blank_content() -> None:
    response = client.post(
        "/api/v1/feedbacks",
        json={"content": "   "},
    )
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"][-1] == "content"


def test_create_feedback_rejects_content_shorter_than_10_characters() -> None:
    response = client.post(
        "/api/v1/feedbacks",
        json={"content": "too short"},
    )
    assert response.status_code == 422

def test_create_feedback_rejects_trimmed_content_shorter_than_10_characters() -> None:
    response = client.post(
        "/api/v1/feedbacks",
        json={"content": "         a"},
    )

    assert response.status_code == 422

def test_create_feedback_rejects_trimmed_content_over_1000_characters() -> None:
    response = client.post(
        "/api/v1/feedbacks",
        json={"content": " " + ("x" * 1001) + " "},
    )

    assert response.status_code == 422
    
def test_create_feedback_accepts_content_up_to_1000_characters() -> None:
    content = "x" * 1000
    response = client.post(
        "/api/v1/feedbacks",
        json={"content": content},
    )
    assert response.status_code == 201
    assert response.json()["content"] == content


def test_submit_feedback_using_documented_router_path() -> None:
    response = client.post(
        "/api/feedbacks",
        json={"content": "Feedback without topic"},
    )
    assert response.status_code == 201
    assert response.json()["content"] == "Feedback without topic"
    assert response.json()["topic"] == "Khác"


def test_root_endpoint() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Intern Feedback API is running"}


def test_cors_allows_react_development_origin() -> None:
    response = client.options(
        "/api/feedbacks",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"

