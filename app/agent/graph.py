from app.agent.state import AgentState
from langgraph.graph import END, START, StateGraph
from app.agent.nodes.validate_input import validate_input
from app.agent.nodes.input_guardrails import input_guardrails
from app.agent.nodes.planner import content_planner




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

def route_after_planner_check(state:AgentState)-> str:
    result = state.get("planner_check")
    if result is not None and result.status=="ok":
        return "continue"
    return "stop"

# Create a Graph
graph = StateGraph(AgentState)  # ty: ignore[invalid-argument-type]
graph.add_node("validate_input",validate_input)
graph.add_node("input_guardrails",input_guardrails)
graph.add_node("planner",content_planner)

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
    {"continue":END,"stop":END}
    )
workflow = graph.compile()
