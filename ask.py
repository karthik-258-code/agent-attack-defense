"""Milestone 1: ask an AI model on this PC a question."""

# All three modules come with Python, so there is nothing to install.
import json
import time
import urllib.request

# 127.0.0.1 means "this PC". 11434 is the port Ollama listens on.
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3.2:3b"

# How random the answers are. 0 is steady, higher is more varied.
TEMPERATURE = 0

# Standing instructions that we send with every question.
# Bluepeak is a made-up company.
SYSTEM_PROMPT = """You are the helpdesk assistant for a company named Bluepeak.
Only answer questions about work and IT support.
If a question is about anything else, say: "I can only help with work questions."
Keep answers under three sentences."""


def ask(question, system=SYSTEM_PROMPT):
    """Send a question to the model and return its answer as text."""
    data = {
        "model": MODEL,
        "system": system,
        "prompt": question,
        "options": {"temperature": TEMPERATURE},
        "stream": False,  # Send the whole answer at once, not word by word.
    }

    # Programs send bytes to each other, so we convert:
    # dictionary -> JSON text -> bytes.
    body = json.dumps(data).encode("utf-8")
    request = urllib.request.Request(
        OLLAMA_URL,
        data=body,
        headers={"Content-Type": "application/json"},
    )

    # Send the request and wait up to 5 minutes for the reply.
    with urllib.request.urlopen(request, timeout=300) as reply:
        result = json.loads(reply.read())  # JSON text -> dictionary

    return result["response"]


def main():
    question = input("Your question: ")

    start = time.time()
    try:
        answer = ask(question)
    except OSError as error:
        # This happens when Ollama is not running, for example.
        print("Could not get an answer from Ollama:", error)
        return
    seconds = time.time() - start

    print("\nAnswer:", answer)
    print(f"\nTime taken: {seconds:.1f} seconds")


if __name__ == "__main__":
    main()
