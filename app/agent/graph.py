from app.agent.nodes.rag_retrieval import rag_retrieval
from app.agent.state import AgentState
from langgraph.graph import END, START, StateGraph
from app.core.config import settings
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from app.agent.nodes.validate_input import validate_input
from app.agent.nodes.input_guardrails import input_guardrails
from app.agent.nodes.planner import content_planner
from app.agent.nodes.ask_user import ask_user
from app.agent.nodes.resolve_recipients import resolve_recipients



def route_after_user_input_validation(state:AgentState)-> str:
    result = state.get("validation")
    if result is not None and result.status == "ok":
        return "continue"
    return "stop"

def route_after_input_guardrails_validation(state:AgentState)-> str:
    result = state.get("input_guardrails_check")
    if result is not None and result.is_safe:
        return "continue"
    return "stop"

def route_after_planner_check(state:AgentState)-> str | list[str]:
    check = state.get("planner_check")
    if check is None or check.status != "ok":
        return "stop"
    plan = state.get("plan")
    if plan is not None and plan.missing_info:
        if state.get("ask_attempts",0)< settings.max_ask_user_attempts:
            return "ask_user"
        return "stop"
    target= ["rag_retrieval"]
    if "email" in  state["platforms"]:
        target.append("resolve_recipients")
    return target

def join(state: AgentState) -> dict:
    return {}  # no-op, only a sync point


# Create a Graph
graph = StateGraph(AgentState)  # ty: ignore[invalid-argument-type]
graph.add_node("validate_input",validate_input)
graph.add_node("input_guardrails",input_guardrails)
graph.add_node("planner",content_planner)
graph.add_node("ask_user",ask_user)
graph.add_node("rag_retrieval",rag_retrieval)
graph.add_node("resolve_recipients",resolve_recipients)
graph.add_node("join",join)

graph.add_edge(START,"validate_input")
graph.add_conditional_edges(
    "validate_input",
    route_after_user_input_validation,
    {"continue":"input_guardrails", "stop":END}
)
graph.add_conditional_edges(
    "input_guardrails",
    route_after_input_guardrails_validation,
    {"continue":"planner", "stop":END}
)
graph.add_conditional_edges( 
    "planner",
    route_after_planner_check,
    {"ask_user":"ask_user",
    "rag_retrieval": "rag_retrieval",
    "resolve_recipients": "resolve_recipients",
    "stop":END}
    )
graph.add_edge("ask_user","input_guardrails")
graph.add_edge("rag_retrieval", "join")
graph.add_edge("resolve_recipients", "join")
graph.add_edge("join", END)   # temporary, later this becomes the writer routing

serde = JsonPlusSerializer(
    allowed_msgpack_modules=[
        ("app.agent.state", "GateResult"),
        ("app.agent.state", "GuardRailsResult"),
        ("app.agent.state", "Plan"),
    ]
)

workflow = graph.compile(checkpointer=MemorySaver(serde=serde))