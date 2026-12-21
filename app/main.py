from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.feedbacks import router as feedbacks_router
from app.api.v1.topics import router as topics_router
from app.core.config import get_settings


settings = get_settings()

app = FastAPI(title="Group 5 Feedback API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(feedbacks_router, prefix="/api/v1")
app.include_router(topics_router, prefix="/api/v1")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

