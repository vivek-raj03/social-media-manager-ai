# tests/test_recipients.py
from pathlib import Path
from typing import cast

import pandas as pd

from app.agent.nodes.resolve_recipients import resolve_recipients
from app.agent.state import AgentState
from app.core.config import settings

# create a small test sheet
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
pd.DataFrame({
    "Name": ["Alice Smith", "Bob Jones", "Bob Jones", "Bad Row"],
    "Work Email": ["Alice@Acme.com", "bob@corp.io", "BOB@corp.io", "not-an-email"],
}).to_csv(f"{settings.upload_dir}/test1.csv", index=False)


def make_state(**extra) -> AgentState:
    state = {
        "thread_id": "t",
        "user_id": "u1",
        "instruction": "x",
        "platforms": ["email"],
        **extra,
    }
    return cast(AgentState, state)


print("sheet :", resolve_recipients(make_state(recipient_file_id="test1")))
print("typed :", resolve_recipients(make_state(typed_recipients=["a@x.com"])))
print("none  :", resolve_recipients(make_state(typed_recipients=["nope"])))
print("skip  :", resolve_recipients(make_state(platforms=["linkedin"])))