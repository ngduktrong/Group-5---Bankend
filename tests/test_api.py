from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_feedback() -> None:
    response = client.post(
        "/api/v1/feedbacks",
        json={"topic": "UI", "content": "Improve the dashboard"},
    )
    assert response.status_code == 201
    assert response.json()["topic"] == "UI"
    assert response.json()["topic_source"] == "manual"
    assert response.json()["id"] > 0


def test_create_feedback_without_topic() -> None:
    response = client.post(
        "/api/v1/feedbacks",
        json={"content": "  Feedback without topic  "},
    )
    assert response.status_code == 201
    assert response.json()["content"] == "Feedback without topic"
    assert response.json()["topic"] is None
    assert response.json()["topic_source"] is None


def test_create_feedback_with_blank_topic_normalizes_to_null() -> None:
    response = client.post(
        "/api/v1/feedbacks",
        json={"content": "Feedback text", "topic": "   "},
    )
    assert response.status_code == 201
    assert response.json()["topic"] is None
    assert response.json()["topic_source"] is None


def test_create_feedback_rejects_unsupported_topic_source() -> None:
    response = client.post(
        "/api/v1/feedbacks",
        json={"content": "Feedback text", "topic": "UI", "topic_source": "automatic"},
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
        json={"content": "Feedback submitted through router"},
    )
    assert response.status_code == 201
    assert response.json()["content"] == "Feedback submitted through router"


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

