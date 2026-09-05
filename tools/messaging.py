def send_message(prompt):
    text = prompt.lower()

    keywords = ["send message", "send a message", "message ", "whatsapp message", "send whatsapp"]
    if not any(k in text for k in keywords):
        return None

    return (
        "I can open WhatsApp, but I cannot press Send automatically without Meta Cloud API or UI automation. "
        "I can still open a pre-filled WhatsApp draft: "
        "1) 'remember contact DK is +91XXXXXXXXXX' "
        "2) 'whatsapp message DK hi' "
        "Then you press Send in WhatsApp."
    )
