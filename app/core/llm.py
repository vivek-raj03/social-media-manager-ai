from mimetypes import init
from langchain.chat_models import init_chat_model
from app.core.config import settings


def get_llm(vision: bool=False):
    model = settings.vision_model if vision else settings.text_model
    llm= init_chat_model(
        model=model,
        model_provider="google_genai",
        google_api_key=settings.gemini_api_key.get_secret_value(),
        temperature=0
    )
    return llm
    