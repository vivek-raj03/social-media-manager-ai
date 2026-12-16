from app.agent.state import AgentState
from app.rag.retrieve_documents import retrieve_documents

def rag_retrieval(state:AgentState)-> dict:
    plan = state["plan"]
    query = f"{plan.topic}. Goal:{plan.goal}. Tone:{plan.tone}"
    try:
        documents = retrieve_documents(query, user_id=state["user_id"])
        rag_context = "\n\n".join(d.page_content for d in documents)
    except Exception as e:
        print("RAG ERROR:", repr(e))   # temporary, remove later
        rag_context = ""
    return {
        "rag_context": rag_context
    }
