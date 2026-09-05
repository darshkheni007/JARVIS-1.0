from models.groq_client import call_model

def evaluate_responses(prompt, responses):
    if len(responses) == 1:
        return responses[0]

    combined = "\n".join(responses)

    judge_prompt = f"""
Return best answer in simple, clean, human language.

Question:
{prompt}

Answers:
{combined}

Return only final answer.
"""

    return call_model("llama-3.3-70b-versatile", judge_prompt)