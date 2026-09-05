from config.settings import FAST_MODELS, POWER_MODELS, CHAT_MODELS

def select_models(prompt):
    prompt = prompt.lower()

    multi_model_words = [
        "deep",
        "think deeply",
        "compare",
        "best answer",
        "multiple model",
        "multi model",
    ]

    if any(word in prompt for word in multi_model_words):
        return CHAT_MODELS[:2]

    if "code" in prompt or "program" in prompt or "debug" in prompt:
        return POWER_MODELS[:1]

    return FAST_MODELS[:1]
