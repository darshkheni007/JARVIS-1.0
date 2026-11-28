import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

CHAT_MODELS = [
    "llama-3.1-8b-instant",
    "llama-3.3-70b-versatile",
    "qwen/qwen3-32b",
    "meta-llama/llama-4-scout-17b-16e-instruct",
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b"
]

FAST_MODELS = [
    "llama-3.1-8b-instant",
    "groq/compound-mini"
]

POWER_MODELS = [
    "llama-3.3-70b-versatile",
    "openai/gpt-oss-120b"
]

SAFETY_MODELS = [
    "meta-llama/llama-prompt-guard-2-22m",
    "meta-llama/llama-prompt-guard-2-86m"
]

VOICE_MODELS = [
    "whisper-large-v3",
    "whisper-large-v3-turbo"
]