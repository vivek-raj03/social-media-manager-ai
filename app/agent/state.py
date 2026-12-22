from typing import TypedDict, NotRequired, Literal
from pydantic import BaseModel, Field

class GateResult(BaseModel):
    status: Literal["pending", "ok", "failed"] = "pending"
    failed_type: Literal ["hard_fail","soft_fail"] | None = None
    reason: str | None = None

class GuardRailsResult(BaseModel):
    is_safe: bool
    category: str | None = None
    reason: str | None = None

class Plan(BaseModel):
    topic: str = Field(description="What the post is about, in one sentence")
    goal: str = Field(description="The purpose: announce, promote, inform, etc.")
    audience: str = Field(description="Who the content is for")
    tone: str = Field(description="e.g. professional, friendly, formal")
    needs_vision: bool = Field(description="True only if the writer must see the attached image")
    needs_web_search: bool = Field(description="True only if fresh facts from the web are needed")
    search_query: str | None = Field(default=None, description="Web search query, only if needs_web_search is True")
    missing_info: list[str] = Field(default_factory=list, description="Questions for the user if something essential is missing, else empty")
class LinkedInDraft(BaseModel):
    post_text: str = Field(description="This is the the main content that we have to post on Linkedin")
class EmailDraft(BaseModel):
    subject: str = Field(description="This is for the subject of the mail")
    body: str = Field(description="This is for the body of the mail")

class AgentState(TypedDict):
    #Always present before the graph run 
    thread_id: str
    user_id: str
    instruction: str
    platforms: list[str]

    # not required files
    image_id: NotRequired[str| None]
    attachment_ids: NotRequired[list[str]]
    typed_recipients: NotRequired[list[str]]
    validation: NotRequired[GateResult]
    output_guardrail: NotRequired[GateResult]
    recipient_file_id: NotRequired[str | None]
    input_guardrails_check: NotRequired[GuardRailsResult]
    search_results: NotRequired[str]
    plan:NotRequired[Plan]
    planner_check: NotRequired[GateResult]
    ask_attempts: NotRequired[int] # this is the planner ask attempt
    user_answer: NotRequired[str]
    rag_context: NotRequired[str]
    demo_for_resolve_recipient: NotRequired[str]
    linkedin_draft:NotRequired[LinkedInDraft]
    email_draft: NotRequired[EmailDraft]
    feedback: NotRequired[dict[str, str]]
    revision_count: NotRequired[int]
    failed_platforms: NotRequired[list[str]]
    approvals: NotRequired[dict[str, str]] 
    human_rounds: NotRequired[int]
    linkedin_result: NotRequired[dict]
    email_result: NotRequired[dict]
    recipient_list_id: NotRequired[str]
    recipient_count: NotRequired[int]
    recipient_preview: NotRequired[list[str]]
    recipient_check: NotRequired[GateResult]
