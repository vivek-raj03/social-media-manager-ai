from app.agent.nodes.rag_retrieval import rag_retrieval
from app.agent.state import AgentState
from langgraph.graph import END, START, StateGraph
from app.core.config import settings
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from app.agent.nodes.validate_input import validate_input
from app.agent.nodes.input_guardrails import input_guardrails
from app.agent.nodes.planner import content_planner
from app.agent.nodes.research_agent import research_agent
from app.agent.nodes.ask_user import ask_user
from app.agent.nodes.resolve_recipients import resolve_recipients
from app.agent.nodes.linkedin_writer import linkedin_writer
from app.agent.nodes.email_writer import email_writer
RECENCY_WORDS = ("latest", "recent", "today", "yesterday", "this week", "breaking", "news")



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
    if "email" in  state["platforms"] and state.get("recipient_file_id"):
        target.append("resolve_recipients")
    
    instruction = state["instruction"].lower()
    if plan is not None and (
        plan.needs_web_search or any(w in instruction for w in RECENCY_WORDS)
    ):
        target.append("research_agent")   
    return target

def join(state: AgentState) -> dict:
    return {}  # no-op, only a sync point

def route_after_join(state: AgentState)->list[str]:
    target = []
    if "email" in state.get("platforms"):
        target.append("email_writer")
    if "linkedin" in state.get("platforms"):
        target.append("linkedin_writer")
    return target


# Create a Graph
graph = StateGraph(AgentState)  # ty: ignore[invalid-argument-type]
graph.add_node("validate_input",validate_input)
graph.add_node("input_guardrails",input_guardrails)
graph.add_node("planner",content_planner)
graph.add_node("ask_user",ask_user)
graph.add_node("rag_retrieval",rag_retrieval)
graph.add_node("resolve_recipients",resolve_recipients)
graph.add_node("research_agent", research_agent)
graph.add_node("join",join)
graph.add_node("linkedin_writer",linkedin_writer)
graph.add_node("email_writer",email_writer)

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
    "research_agent": "research_agent",
    "stop":END}
    )
graph.add_edge("research_agent", "join")
graph.add_edge("ask_user","input_guardrails")
graph.add_edge("rag_retrieval", "join")
graph.add_edge("resolve_recipients", "join")
graph.add_conditional_edges(
    "join",
    route_after_join,
    {"linkedin_writer":"linkedin_writer","email_writer":"email_writer"}
    )
graph.add_edge("linkedin_writer",END)
graph.add_edge("email_writer",END)


serde = JsonPlusSerializer(
    allowed_msgpack_modules=[
        ("app.agent.state", "GateResult"),
        ("app.agent.state", "GuardRailsResult"),
        ("app.agent.state", "Plan"),
        ("app.agent.state", "LinkedInDraft"),
        ("app.agent.state", "EmailDraft"),
    ]
)

workflow = graph.compile(checkpointer=MemorySaver(serde=serde))