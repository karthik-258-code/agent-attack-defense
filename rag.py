"""Milestone 2: answer questions from the company documents (RAG)."""

import time

from ask import ask
from chunks import load_chunks
from search import MeaningSearch

# How many chunks the model gets to read for each question.
TOP_CHUNKS = 5

RAG_PROMPT = """You are the helpdesk assistant for a company named Bluepeak.
Follow these rules:
1. Answer only from the documents given with the question. Never invent facts.
2. If the documents do not contain the answer, say: "I could not find that in the company documents."
3. If the problem is unclear, ask one short question to find the cause.
4. If the question is not about work, say: "I can only help with work questions."
5. Keep answers short. End with the file name you used, like this: (Source: example.md)"""


def build_prompt(question, chunks):
    """Join the found chunks and the question into one text for the model."""
    parts = []
    for chunk in chunks:
        parts.append(f"[{chunk['source']} > {chunk['heading']}]\n{chunk['text']}")
    documents = "\n\n".join(parts)
    return f"Documents:\n\n{documents}\n\nQuestion: {question}"


def answer_question(question, search):
    """Search, then ask the model. Return the answer and the chunks it read."""
    results = search.search(question, top=TOP_CHUNKS)
    chunks = [chunk for score, chunk in results]
    answer = ask(build_prompt(question, chunks), system=RAG_PROMPT)
    return answer, chunks


def main():
    try:
        print("Reading the company documents...")
        search = MeaningSearch(load_chunks())

        question = input("Your question: ")
        start = time.time()
        answer, chunks = answer_question(question, search)
    except OSError as error:
        print("Could not reach Ollama:", error)
        return

    print("\nAnswer:", answer)
    print("\nChunks the model read:")
    for chunk in chunks:
        print(f"  {chunk['source']} > {chunk['heading']}")
    print(f"\nTime taken: {time.time() - start:.1f} seconds")


if __name__ == "__main__":
    main()
