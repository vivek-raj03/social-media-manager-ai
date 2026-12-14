from app.agent.state import AgentState, GateResult
import re


EMAIL_PATTERN = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"
#helper function to extracxt emails
def extract_emails(text: str) -> list[str]:
    found = re.findall(EMAIL_PATTERN, text)
    lowered = [e.lower() for e in found]
    return list(dict.fromkeys(lowered))

VALID_PLATFORMS = {"linkedin", "email"}
def _fail(reason: str) -> dict:
    """Build a hard-fail result so we don't repeat this block."""
    return {
        "validation": GateResult(
            status="failed",
            failed_type="hard_fail",
            reason=reason,
        )
    }
def validate_input(state: AgentState) -> dict:
    if not state["instruction"].strip():
        return _fail("No instruction was given. Please describe what you want to post.")

    platforms = [p.strip().lower() for p in state["platforms"] if p.strip()]
    platforms = list(dict.fromkeys(platforms))
    
    if not platforms:
        return _fail("No platform was provided. Please select at least one platform.")

    invalid = [p for p in platforms if p not in VALID_PLATFORMS]
    if invalid:
        return _fail(f"Unsupported platform: {', '.join(invalid)}.")

    typed_recipients: list[str] = []
    if "email" in platforms:
        typed_recipients=extract_emails(state["instruction"])
        has_sheet = bool(state.get("recipient_file_id"))
        if not typed_recipients and not has_sheet:
            return _fail("Add at least one recipient email address. or add a list of files containing email address")

    return {
        "validation": GateResult(status="ok"),
        "platforms": platforms,
        "typed_recipients":typed_recipients
    }