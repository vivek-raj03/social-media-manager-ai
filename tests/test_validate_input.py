from app.agent.state import AgentState
from app.agent.nodes.validate_input import validate_input
from app.agent.nodes.validate_input import extract_emails


empty: AgentState= {
    "thread_id": "t1",
    "user_id": "u1",
    "instruction": "   ",
    "platforms": ["linkedin"],
}
emptyplatform:AgentState = {
    "thread_id": "t1",
    "user_id": "u1",
    "instruction": "Post about our product launch",
    "platforms": [" "],
}
emptyplusvalid: AgentState ={
    "thread_id": "t1",
    "user_id": "u1",
    "instruction": "Post about our product launch",
    "platforms": ["  ","linkedin"],
}
good:AgentState={
    "thread_id": "t1",
    "user_id": "u1",
    "instruction": "Post about our product launch",
    "platforms": ["linkedin"]
}

print(validate_input(empty))
print(validate_input(good))
print(validate_input(emptyplatform))
print(validate_input(emptyplusvalid))

print(extract_emails("send and email to vivekraj322003@gmail.com and sdjn.sdfsd@gmail.com"))

print(extract_emails("send to bob@x.com, and also Bob@x.com and amy@y.org"))
print(extract_emails("no addresses here"))
print(extract_emails("email me at bob@x.com."))