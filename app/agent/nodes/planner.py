from app.agent.state import AgentState, GateResult

def content_planner(state: AgentState) -> dict:
    return {
        "validation": GateResult(status="ok")
    }