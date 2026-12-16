# tests/test_full.py
from app.agent.graph import workflow
from langchain_core.runnables import RunnableConfig 

CASES = [
    ("linkedin_news", ["linkedin"],
     "Write a LinkedIn post about the biggest AI news this week for tech professionals. Professional tone."),
    ("linkedin_evergreen", ["linkedin"],
     "Write a LinkedIn post with 5 tips for better team meetings, for managers. Friendly tone."),
    ("both_news", ["linkedin", "email"],
     "Write a LinkedIn post and an email about the latest AI agent trends, for B2B marketing teams. Professional tone."),
]

for name, platforms, instruction in CASES:
    tid = f"full-{name}"
    cfg: RunnableConfig = {"configurable": {"thread_id": tid}}
    state = {
        "thread_id": tid,
        "user_id": "u1",
        "instruction": instruction,
        "platforms": platforms, 
    }
    if "email" in platforms:
        state["typed_recipients"] = ["test@example.com"]
    print(f"\n=== {name} {platforms} ===")
    nodes = []
    for update in workflow.stream(state, cfg, stream_mode="updates"):
        nodes.extend(update.keys())
    print("NODES:", nodes)

    final = workflow.get_state(cfg).values
    plan = final.get("plan")
    print("needs_web_search:", plan.needs_web_search if plan else None)
    print("search_query    :", plan.search_query if plan else None)
    print("search chars    :", len(final.get("search_results", "")))
    print("rag chars       :", len(final.get("rag_context", "")))
    print("LINKEDIN:", final.get("linkedin_draft"))
    print("EMAIL   :", final.get("email_draft"))
    print(final.get("validation"))