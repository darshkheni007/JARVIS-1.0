from router.router import select_models
from models.groq_client import call_model
from evaluator.evaluator import evaluate_responses
from memory.memory import add_to_memory, get_memory
from utils.realtime_info import build_realtime_context, get_datetime_answer
from utils.language import get_response_language

JARVIS_STYLE = """
You are Jarvis, a fast voice assistant.
Answer in a polished, natural, high-quality style.
Keep replies short: usually 1 to 3 sentences.
Be clear, useful, and confident.
Do not mention that you are an AI model.
Avoid markdown unless the user asks for lists, code, or steps.
Respect the requested response language.
Default to English unless the user clearly asks for Hindi, Gujarati, Roman Hindi, or Roman Gujarati.
For Hindi, use simple spoken Hindi that a normal Indian user understands.
For Gujarati, use simple spoken Gujarati that a normal Gujarati user understands.
Do not translate word-by-word from English.
For Roman Hindi or Roman Gujarati, write with English letters and natural speech.
Keep technical names like Python, YouTube, API, AI, and Windows in English.
Use the real-time context when it is provided.
If live web lookup is unavailable, say that briefly instead of guessing.
For voice replies, avoid long introductions and filler.
Safety and capability rules:
- Never ask for passwords, OTP codes, verification codes, tokens, or account credentials.
- Do not claim you can send WhatsApp/SMS/email or control other apps unless there is an explicit built-in tool for it and you actually performed it.
- Do not claim you cleared/forgot user data unless the user ran a clear/forget tool command.
- If the user asks to "call" or "send SMS/WhatsApp", prefer suggesting the built-in commands (call <name>, sms <name> <msg>, whatsapp message <name> <msg>).
- If something is not supported, say so directly and suggest the closest supported command.
"""

def process_query(prompt):
    direct_datetime_answer = get_datetime_answer(prompt)

    if direct_datetime_answer:
        add_to_memory(prompt, direct_datetime_answer)
        return direct_datetime_answer

    models = select_models(prompt)

    memory = get_memory()
    realtime_context = build_realtime_context(prompt)
    response_language = get_response_language(prompt)
    full_prompt = (
        f"{realtime_context}\n\n"
        f"Response language: {response_language}\n\n"
        f"{memory}\n"
        f"User: {prompt}\n"
        f"Jarvis:"
    )

    responses = []

    for model in models:
        result = call_model(model, full_prompt, system_prompt=JARVIS_STYLE)

        if not result.startswith("ERROR"):
            responses.append(result)

    if not responses:
        return "All models failed"

    if len(responses) == 1:
        best = responses[0]
    else:
        best = evaluate_responses(prompt, responses)

    add_to_memory(prompt, best)

    return best
