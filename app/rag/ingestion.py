from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.rag.vector_store import get_vector_store

def ingest_documents(documents: list[Document]) -> None:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        add_start_index=True,
    )

    chunks = splitter.split_documents(documents)

    if not chunks:
        return 
    vector_store = get_vector_store()
    vector_store.add_documents(chunks)