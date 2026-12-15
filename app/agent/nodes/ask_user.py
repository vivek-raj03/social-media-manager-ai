from app.agent.state import AgentState, GateResult
from langgraph.types import interrupt
from app.agent.nodes.validate_input import extract_emails
from app.core.config import settings

def ask_user(state:AgentState)-> dict:
    questions = state["plan"].missing_info

    #pause here
    answer= interrupt({"questions":questions})

    # pull any new email if its there in the answer
    existing=state.get("typed_recipients",[])
    merged = list(dict.fromkeys(existing + extract_emails(answer)))
    merged = merged[:settings.max_typed_recipients]
    
    return {
        "instruction": state["instruction"] + "\n" + answer,
        "typed_recipients": merged,
        "user_answer": answer,
        "ask_attempts": state.get("ask_attempts", 0) + 1,
    }
