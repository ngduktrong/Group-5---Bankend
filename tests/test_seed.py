from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.db.seed import SAMPLE_FEEDBACKS, SAMPLE_TOPICS, seed_sample_data
from app.models.feedback import Feedback
from app.models.topic import Topic
from app.schemas.feedback import FeedbackRead


def _make_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return Session(), engine


def test_sample_feedbacks_meet_requirements() -> None:
    assert len(SAMPLE_FEEDBACKS) >= 5
    for item in SAMPLE_FEEDBACKS:
        content = item["content"]
        assert content == content.strip()
        assert 10 <= len(content) <= 1000
        if item["topic"] is None:
            assert item["topic_source"] is None
        else:
            assert item["topic"] in SAMPLE_TOPICS
            assert item["topic_source"] == "manual"


def test_seed_sample_data_inserts_and_is_idempotent() -> None:
    db, engine = _make_session()
    try:
        first_run = seed_sample_data(db)
        assert first_run == {
            "topics_added": len(SAMPLE_TOPICS),
            "feedbacks_added": len(SAMPLE_FEEDBACKS),
        }
        assert db.query(Topic).count() == len(SAMPLE_TOPICS)
        assert db.query(Feedback).count() == len(SAMPLE_FEEDBACKS)

        # Ensure every seeded row validates against the API response schema.
        for row in db.query(Feedback).order_by(Feedback.created_at.desc(), Feedback.id.desc()).all():
            validated = FeedbackRead.model_validate(row)
            assert validated.content == row.content

        second_run = seed_sample_data(db)
        assert second_run == {"topics_added": 0, "feedbacks_added": 0}
        assert db.query(Topic).count() == len(SAMPLE_TOPICS)
        assert db.query(Feedback).count() == len(SAMPLE_FEEDBACKS)
    finally:
        db.close()
        engine.dispose()
