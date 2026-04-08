from commands import FORWARD, BACKWARD, LEFT, RIGHT, STOP, EXPLAIN, UNKNOWN


def parse_command(text):
    text = text.lower().strip()

    if "forward" in text:
        return FORWARD
    if "backward" in text or "reverse" in text or text == "back":
        return BACKWARD
    if "left" in text:
        return LEFT
    if "right" in text:
        return RIGHT
    if "stop" in text or "halt" in text:
        return STOP
    if "explain" in text or "why" in text:
        return EXPLAIN

    return UNKNOWN
