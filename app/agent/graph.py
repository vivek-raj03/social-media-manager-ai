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
from app.agent.nodes.output_guardrails import output_guardrails
from app.agent.nodes.human_approval import human_approval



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

def route_after_output_guardrail(state: AgentState) -> str | list[str]:
    result = state.get("output_guardrail")
    if result is None:
        return "stop"

    if result.status == "ok":
        return "approved"

    if result.failed_type == "soft_fail":
        failed = state.get("failed_platforms", [])
        if failed and state.get("revision_count", 0) < settings.max_guardrail_retries:
            return [f"{p}_writer" for p in failed]

    return "stop"  # hard fail, or soft fail with no retries left

def route_after_human_approval(state: AgentState) -> str | list[str]:
    approvals = state.get("approvals", {})
    platforms = state["platforms"]
    if all(approvals.get(p) == "approved" for p in platforms):
        return "approved"
    rejected = [p for p in platforms if approvals.get(p) == "rejected"]
    if rejected:
        if state.get("human_rounds", 0) <= settings.max_revision_rounds:
            return [f"{p}_writer" for p in rejected]
        return "stop"
    return "recheck"   # only edits: re-run the guardrail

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
graph.add_node("output_guardrails",output_guardrails)
graph.add_node("human_approval",human_approval)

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
graph.add_edge("linkedin_writer","output_guardrails")
graph.add_edge("email_writer","output_guardrails")
graph.add_conditional_edges(
    "output_guardrails",
    route_after_output_guardrail,
    {"stop":END,"approved":"human_approval", "linkedin_writer": "linkedin_writer",
        "email_writer": "email_writer",}
)
graph.add_conditional_edges(
     "human_approval",
      route_after_human_approval,
       {
        "approved": END,                 
        "stop": END,
        "recheck": "output_guardrails",
        "linkedin_writer": "linkedin_writer",
        "email_writer": "email_writer",
    }
)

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