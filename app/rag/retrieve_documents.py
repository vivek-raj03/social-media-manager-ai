from langchain_core.documents import Document

from app.core.config import settings
from app.rag.vector_store import get_vector_store

def retrieve_documents(query:str,user_id:str)->list[Document]:
    vector_store= get_vector_store()

    return vector_store.similarity_search(
        query=query,
        k=settings.rag_top_k,
        filter={"user_id":user_id}
    )

