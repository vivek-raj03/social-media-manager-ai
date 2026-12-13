from typing import TypedDict, NotRequired, Literal
from pydantic import BaseModel

class GateResult(BaseModel):
    status: Literal["pending", "ok", "failed"] = "pending"
    failed_type: Literal ["hard_fail","soft_fail"] | None = None
    reason: str | None = None

class AgentState(TypedDict):
    #Always present before the graph run 
    thread_id: str
    user_id: str
    instruction: str
    platforms: list[str]

    # not required files
    image_id: NotRequired[str| None]
    typed_recipients: NotRequired[list[str]]
    validation: NotRequired[GateResult]
    input_guardrail: NotRequired[GateResult]
    output_guardrail: NotRequired[GateResult]
    recipient_file_id: NotRequired[str | None]
