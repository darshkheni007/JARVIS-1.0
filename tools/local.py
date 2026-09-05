import ast
import operator
from pathlib import Path

from memory.memory import recall_fact, remember_fact
from utils.realtime_info import get_datetime_answer

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def safe_eval_math(expression):
    def eval_node(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](eval_node(node.left), eval_node(node.right))

        if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
            return OPERATORS[type(node.op)](eval_node(node.operand))

        raise ValueError("Unsupported expression")

    tree = ast.parse(expression, mode="eval")
    return eval_node(tree.body)


def calculate(prompt):
    text = prompt.lower()

    if not any(word in text for word in ["calculate", "calculator", "what is", "solve"]):
        return None

    expression = text

    for word in ["calculate", "calculator", "what is", "solve"]:
        expression = expression.replace(word, "")

    expression = expression.replace("plus", "+")
    expression = expression.replace("minus", "-")
    expression = expression.replace("times", "*")
    expression = expression.replace("multiplied by", "*")
    expression = expression.replace("divided by", "/")
    expression = expression.strip()

    try:
        result = safe_eval_math(expression)
    except Exception:
        return None

    return f"The answer is {result}."


def remember(prompt):
    text = prompt.strip()
    lower = text.lower()

    if not lower.startswith("remember "):
        return None

    fact = text[9:].strip()

    if " is " in fact:
        key, value = fact.split(" is ", 1)
    elif " = " in fact:
        key, value = fact.split(" = ", 1)
    else:
        key, value = "note", fact

    remember_fact(key, value)
    return f"I will remember that {key.strip()} is {value.strip()}."


def recall(prompt):
    lower = prompt.lower()

    if not lower.startswith(("what is my ", "who is my ", "remember my ")):
        return None

    key = lower

    for prefix in ["what is my ", "who is my ", "remember my "]:
        key = key.replace(prefix, "")

    key = key.replace("?", "").strip()
    value = recall_fact(key)

    if value:
        return f"Your {key} is {value}."

    return None


def current_datetime(prompt):
    return get_datetime_answer(prompt)


def find_file(prompt):
    lower = prompt.lower()

    if "find file" not in lower and "search file" not in lower:
        return None

    query = lower.replace("find file", "").replace("search file", "").strip()

    if not query:
        return "Tell me the file name to find."

    root = Path(__file__).resolve().parents[1]
    matches = []

    for path in root.rglob("*"):
        if path.is_file() and query in path.name.lower():
            matches.append(path.relative_to(root).as_posix())

        if len(matches) >= 5:
            break

    if not matches:
        return f"I could not find a file matching {query}."

    return "I found: " + ", ".join(matches)
