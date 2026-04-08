last_decision_reason = "No decision has been made yet."


def set_reason(reason):
    global last_decision_reason
    last_decision_reason = reason


def get_reason():
    return last_decision_reason
