# tests/test_quick.py
from uuid import uuid4
from langchain_core.runnables import RunnableConfig
from app.agent.graph import workflow

tid = f"run-{uuid4().hex[:6]}"
cfg: RunnableConfig = {"configurable": {"thread_id": tid}}

state = {
    "thread_id": tid,
    "user_id": "u1",
    "platforms": ["linkedin"],   # or ["linkedin", "email"]
    "instruction": "Write a LinkedIn post with 5 tips for better team meetings, for managers. Friendly tone.",
}

result = workflow.invoke(state, cfg)

print("INTERRUPT:", result.get("__interrupt__"))
print("LINKEDIN :", result.get("linkedin_draft"))
print("EMAIL    :", result.get("email_draft"))
print("VALIDATION:", result.get("validation"))