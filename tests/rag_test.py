from app.rag.vector_store import get_vector_store

store = get_vector_store()

store.add_texts(
    ["We write in a friendly, concise tone and avoid jargon."],
    metadatas=[{"user_id": "u1"}],
)

print(store.similarity_search("how do we sound?", k=1, filter={"user_id": "u1"}))
print(store.similarity_search("how do we sound?", k=1, filter={"user_id": "u2"}))