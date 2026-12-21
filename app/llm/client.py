from app.core.config import get_settings


class LLMClient:
    def __init__(self) -> None:
        settings = get_settings()
        self.api_key = settings.llm_api_key
        self.model = settings.llm_model

    def is_configured(self) -> bool:
        return bool(self.api_key and self.model)

