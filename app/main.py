from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.feedbacks import router as feedbacks_router
from app.api.v1.topics import router as topics_router
from app.core.config import get_settings
from app.routers.feedback import router as feedback_router


settings = get_settings()

app = FastAPI(title="Intern Feedback API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(
        dict.fromkeys(
            [
                "http://localhost:5173",
                "http://127.0.0.1:5173",
                *settings.cors_origins_list,
            ]
        )
    ),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(feedbacks_router, prefix="/api/v1")
app.include_router(topics_router, prefix="/api/v1")
app.include_router(feedback_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Intern Feedback API is running"}

