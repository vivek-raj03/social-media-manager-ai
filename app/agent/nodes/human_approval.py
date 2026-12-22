from langgraph.types import interrupt
from app.agent.state import AgentState, LinkedInDraft, EmailDraft

VALID_ACTIONS = {"approve", "edit", "reject", "cancel"}
DONE = ("approved", "cancelled")


def human_approval(state: AgentState) -> dict:
    platforms = state["platforms"]
    approvals = dict(state.get("approvals", {}))
    pending = [p for p in platforms if approvals.get(p) not in DONE]

    # Everything before interrupt() re-runs on resume, so keep it free of side effects.
    drafts = {}
    linkedin_draft = state.get("linkedin_draft")
    if "linkedin" in pending and linkedin_draft is not None:
        drafts["linkedin"] = {"text": linkedin_draft.post_text}
    email_draft = state.get("email_draft")
    if "email" in pending and email_draft is not None:

        drafts["email"] = {
            "subject": email_draft.subject,
            "body": email_draft.body,
            "recipient_count": state.get("recipient_count", 0),
            "recipient_preview": state.get("recipient_preview", []),
        }

    decision = interrupt({"pending": pending, "drafts": drafts})

    updates: dict = {}
    feedback: dict[str, str] = {}
    rejected: list[str] = []

    for p in pending:
        d = decision.get(p) or {}
        action = d.get("action")
        if action not in VALID_ACTIONS:
            raise ValueError(f"Invalid or missing decision for {p}: {action!r}")

        if action == "approve":
            approvals[p] = "approved"
        elif action == "cancel":
            approvals[p] = "cancelled"          # dropped, never posted
        elif action == "edit":
            approvals[p] = "edited"             # goes back through the guardrail
            if p == "linkedin":
                updates["linkedin_draft"] = LinkedInDraft(post_text=d["text"])
            else:
                updates["email_draft"] = EmailDraft(subject=d["subject"], body=d["body"])
        else:  # reject
            approvals[p] = "rejected"
            feedback[p] = d.get("feedback", "")
            rejected.append(p)

    result = {
        **updates,
        "approvals": approvals,
        "feedback": feedback,
        "failed_platforms": rejected,
    }
    if rejected:
        result["human_rounds"] = state.get("human_rounds", 0) + 1
        result["revision_count"] = 0   # fresh guardrail retry budget for the new draft
    return result