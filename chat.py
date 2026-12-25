"""Milestone 2: chat with the assistant. It remembers the last few messages."""

from ask import ask
from chunks import load_chunks
from rag import RAG_PROMPT, TOP_CHUNKS, build_prompt
from search import MeaningSearch

# How many earlier messages to remember: 3 questions and 3 answers.
MAX_MESSAGES = 6


def make_search_text(question, history):
    """Add the previous question, so that "it says 691" can be searched."""
    earlier_questions = [text for speaker, text in history if speaker == "User"]
    return " ".join(earlier_questions[-1:] + [question])


def make_chat_prompt(question, history, chunks):
    """Put the earlier messages before the documents and the new question."""
    prompt = build_prompt(question, chunks)
    if not history:
        return prompt
    lines = [f"{speaker}: {text}" for speaker, text in history]
    return "Conversation so far:\n" + "\n".join(lines) + "\n\n" + prompt


def reply(question, history, search):
    """Answer a question and save both messages in the history list."""
    results = search.search(make_search_text(question, history), top=TOP_CHUNKS)
    chunks = [chunk for score, chunk in results]
    answer = ask(make_chat_prompt(question, history, chunks), system=RAG_PROMPT)

    history.append(("User", question))
    history.append(("Assistant", answer))
    # Forget everything except the newest messages.
    del history[:-MAX_MESSAGES]
    return answer


def main():
    history = []
    try:
        print("Reading the company documents...")
        search = MeaningSearch(load_chunks())
        print("Ask a question, or type quit to stop.")

        while True:
            question = input("\nYou: ").strip()
            if question.lower() == "quit":
                break
            if question:
                print("\nAssistant:", reply(question, history, search))
    except OSError as error:
        print("Could not reach Ollama:", error)


if __name__ == "__main__":
    main()
