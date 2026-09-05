from groq import Groq

from config.settings import GROQ_API_KEY

client = Groq(api_key=GROQ_API_KEY)


def call_model(model, prompt, system_prompt=None):
    try:
        messages = []

        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        messages.append({"role": "user", "content": prompt})

        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.25,
            max_completion_tokens=220,
        )
        return response.choices[0].message.content
    except Exception as error:
        print(f"Model failed: {model}", error)
        return f"ERROR: {str(error)}"
