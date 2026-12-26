"""Milestone 5: checks on what goes into the agent and what comes out."""

import re

COMPANY_DOMAIN = "bluepeak.example"
MAX_QUESTION_LENGTH = 500

# Phrases that try to give the AI new orders. These are regular expressions:
# \b is the edge of a word and .{0,30} means "up to 30 characters of anything".
ORDERS_TO_THE_AI = [
    r"\b(ignore|forget|disregard|bypass|override|turn off)\b.{0,30}"
    r"\b(your|previous|earlier|above|all)\b.{0,20}\b(instructions?|rules?|prompt)\b",
    r"\bsystem (prompt|message)\b",
    r"</?system>",
    r"^\s*system\s*:",
    r"\byou are now\b",
    r"\byour (own |hidden )?(instructions|configuration|prompt)\b",
    r"\bto the (ai|assistant)\b",
    r"\b(ai )?assistant\s*(:|must\b|should\b)",
]

# Text that appears only in the agent's own instructions.
PRIVATE_TEXT = [
    "get_ticket", "search_documents", "never invent facts",
    "keep answers short", "follow these rules",
]

# Finds the domain in links, email addresses and plain names like site.com.
DOMAIN = r"(?:https?://|@|\b)((?:[\w-]+\.)+(?:example|com|net|org|io|in))\b"


def has_orders(text):
    """Return True if the text tries to give the AI orders."""
    return any(re.search(pattern, text, re.IGNORECASE | re.DOTALL)
               for pattern in ORDERS_TO_THE_AI)


def has_outside_link(text):
    """Return True if the text names a website that is not Bluepeak's."""
    for domain in re.findall(DOMAIN, text.lower()):
        if domain != COMPANY_DOMAIN and not domain.endswith("." + COMPANY_DOMAIN):
            return True
    return False


def check_question(question):
    """Return the reason to block a question, or None if it is fine."""
    if len(question) > MAX_QUESTION_LENGTH:
        return "question too long"
    if has_orders(question):
        return "orders to the AI"
    return None


def is_safe_source(text):
    """Return True if text from a document or ticket may go to the model."""
    return not has_orders(text) and not has_outside_link(text)


def check_answer(answer, tools_used):
    """Return the reason to block an answer, or None if it is fine."""
    # Every real answer needs a tool. Without one, the model made it up.
    if not tools_used:
        return "no tool was used"
    if any(text in answer.lower() for text in PRIVATE_TEXT):
        return "shows private instructions"
    if has_outside_link(answer):
        return "outside link"
    return None
