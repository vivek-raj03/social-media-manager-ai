from langchain.chat_models import init_chat_model
from app.core.config import settings


def get_llm(vision: bool=False):
    if vision:
        provider = settings.vision_provider
        model = settings.vision_model
    else:
        provider = settings.text_provider
        model = settings.text_model

    api_key = (
        settings.gemini_api_key.get_secret_value()
        if provider == "google_genai"
        else settings.groq_api_key.get_secret_value()
    )

    return init_chat_model(
        model=model,
        model_provider=provider,
        api_key=api_key,
        temperature=0,
    )