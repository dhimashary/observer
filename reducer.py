def counter_reducer(state, action):
    if action["type"] == "INCREMENT":
        return {**state, "count": state["count"] + 1}
    elif action["type"] == "RESET":
        return {**state, "count": 0}
    return state
