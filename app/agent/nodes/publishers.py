from app.agent.state import AgentState


def publish_linkedin(state: AgentState) -> dict:
    # Phase 8 replaces this with the real MCP call
    return {"linkedin_result": {"status": "posted", "dry_run": True}}


def publish_email(state: AgentState) -> dict:
    # Phase 8 replaces this with the real MCP call
    return {"email_result": {"status": "posted", "dry_run": True}}