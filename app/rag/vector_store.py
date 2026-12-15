from functools import lru_cache
from langchain_chroma import Chroma

from langchain_huggingface import HuggingFaceEmbeddings

from app.core.config import settings

@lru_cache
def get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(model_name=settings.embedding_model)

@lru_cache
def get_vector_store() -> Chroma:
    return Chroma(
        collection_name="brand_knowledge",
        embedding_function=get_embeddings(),
        persist_directory=settings.chroma_dir,
    )

