from memory.memory import load_memory, remember_fact


def show_contacts(prompt):
    text = prompt.lower().strip()
    if text not in ["show contacts", "list contacts", "contacts"]:
        return None

    data = load_memory()
    facts = data.get("facts", {})
    contacts = []
    for key, value in facts.items():
        if key.startswith("contact:"):
            contacts.append((key.replace("contact:", "", 1), value))

    if not contacts:
        return "No contacts saved."

    contacts.sort(key=lambda x: x[0])
    return "Contacts: " + " | ".join([f"{name}={phone}" for name, phone in contacts[:10]])


def forget_contact(prompt):
    text = prompt.lower().strip()
    if not text.startswith("forget contact "):
        return None

    name = text.replace("forget contact", "", 1).strip()
    if not name:
        return "Say: forget contact DK"

    # Overwrite with empty; memory module doesn't have delete, keep simple.
    remember_fact(f"contact:{name}", "")
    return f"Forgot contact {name}."

