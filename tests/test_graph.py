# test_ask_user.py
from langgraph.types import Command
from langchain_core.runnables import RunnableConfig
from app.agent.graph import workflow


def run_turn(payload, config):
    """Run one turn and print what happened."""
    result = workflow.invoke(payload, config)
    interrupt = result.get("__interrupt__")
    print("  interrupt:", bool(interrupt))
    if interrupt:
        print("  question :", interrupt[0].value)
    print("  attempts :", result.get("ask_attempts"))
    print("  plan set :", result.get("plan") is not None)
    print("  rag chars:", len(result.get("rag_context", "")))
    return result


def base_state(thread_id: str) -> dict:
    return {
        "thread_id": thread_id,
        "user_id": "u1",
        "instruction": "Post something",   # deliberately vague
        "platforms": ["linkedin"],
    }


# Test 1: happy path (pause, then a complete answer)
print("\n=== TEST 1: happy path ===")
cfg1: RunnableConfig = {"configurable": {"thread_id": "ask-happy"}}

print("Turn 1 (vague instruction):")
run_turn(base_state("ask-happy"), cfg1)

print("Turn 2 (full answer):")
run_turn(
    Command(resume=(
        "Announce our new AI scheduling tool launch to B2B sales teams, "
        "professional tone"
    )),
    cfg1,
)


# Test 2: max attempts (keep answering vaguely)
print("\n=== TEST 2: max attempts ===")
cfg2: RunnableConfig = {"configurable": {"thread_id": "ask-max"}}

print("Turn 1:")
result = run_turn(base_state("ask-max"), cfg2)

for i in range(2, 7):
    if not result.get("__interrupt__"):
        print("Run ended (no more interrupts).")
        break
    print(f"Turn {i} (vague answer):")
    result = run_turn(Command(resume="idk"), cfg2)
else:
    print("WARNING: still interrupting after 6 turns, the limit is not working.")