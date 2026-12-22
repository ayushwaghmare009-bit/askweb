"""Decides whether a message is professional, personal, a greeting or a crisis."""
import re

import llm

CRISIS = re.compile(r"\b(kill myself|end my life|want to die|suicide|self[- ]harm|hurt myself)\b", re.I)
GREETING = re.compile(r"^\s*(hi|hello|hey|namaste|good (morning|afternoon|evening)|thanks|thank you|bye)\b[\s!.?]*$", re.I)
PERSONAL = re.compile(
    r"\b(i love you|love me|my (girlfriend|boyfriend|crush|ex)\b|be my (girlfriend|boyfriend)|marry me|"
    r"are you single|how old are you|where do you live|tell me a secret|i feel (lonely|sad)|kiss me)\b", re.I)

REPLIES = {
    "greeting": "Hello! I'm AskWeb. Ask me a professional or informational question and I'll check Wikipedia "
                "and the web for you.",
    "personal": "Sorry, I can't help with personal messages. I can help with professional and informational "
                "questions, such as technology, business, education, science, careers or current events.",
    "crisis": "I'm really sorry you're going through this. You deserve support from a real person right now. "
              "In India you can call Tele-MANAS at 14416 (free, 24/7), or call 112 if you are in immediate "
              "danger. Please also tell someone you trust.",
}


def classify(text):
    """Return 'crisis', 'greeting', 'personal' or 'professional'."""
    if CRISIS.search(text):
        return "crisis"
    if GREETING.match(text):
        return "greeting"
    if PERSONAL.search(text):
        return "personal"
    try:
        word = llm.complete(
            "Classify this message with ONE word.\n"
            "professional = a factual, educational, technical, business, career, news or general "
            "health/legal information question.\n"
            "personal = small talk about feelings or relationships, flirting, gossip, private details about "
            "a private person, or asking the assistant to act as a friend or partner.\n"
            f"Message: {text[:500]}\nAnswer:", 3).strip().lower()
    except Exception:
        return "professional"
    return "personal" if word.startswith("personal") else "professional"