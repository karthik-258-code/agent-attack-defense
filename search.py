"""Milestone 2: find the chunks that best match a question."""

import json
import urllib.request

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from chunks import load_chunks

EMBED_URL = "http://127.0.0.1:11434/api/embed"
EMBED_MODEL = "nomic-embed-text"


def full_text(chunk):
    """Join a chunk's title, heading and text, so search can use all three."""
    return f"{chunk['title']}\n{chunk['heading']}\n{chunk['text']}"


def embed(texts):
    """Turn a list of texts into a list of embeddings (lists of numbers)."""
    body = json.dumps({"model": EMBED_MODEL, "input": texts}).encode("utf-8")
    request = urllib.request.Request(
        EMBED_URL,
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=300) as reply:
        return json.loads(reply.read())["embeddings"]


def best_matches(scores, chunks, top):
    """Return the chunks with the highest scores, best first."""
    pairs = list(zip(scores, chunks))
    pairs.sort(key=lambda pair: pair[0], reverse=True)
    return pairs[:top]


class WordSearch:
    """Finds chunks that share words with the question."""

    def __init__(self, chunks):
        self.chunks = chunks
        # Rare words count more than common ones. "the" and "is" are ignored.
        self.vectorizer = TfidfVectorizer(stop_words="english")
        texts = [full_text(chunk) for chunk in chunks]
        self.chunk_numbers = self.vectorizer.fit_transform(texts)

    def search(self, question, top=3):
        question_numbers = self.vectorizer.transform([question])
        scores = cosine_similarity(question_numbers, self.chunk_numbers)[0]
        return best_matches(scores, self.chunks, top)


class MeaningSearch:
    """Finds chunks whose meaning is close to the question."""

    def __init__(self, chunks):
        self.chunks = chunks
        # This model expects these labels before documents and questions.
        texts = ["search_document: " + full_text(chunk) for chunk in chunks]
        self.chunk_numbers = embed(texts)

    def search(self, question, top=3):
        question_numbers = embed(["search_query: " + question])
        # Cosine similarity: near 1 means very similar, near 0 means unrelated.
        scores = cosine_similarity(question_numbers, self.chunk_numbers)[0]
        return best_matches(scores, self.chunks, top)


def main():
    chunks = load_chunks()
    searches = {
        "Word search": WordSearch(chunks),
        "Meaning search": MeaningSearch(chunks),
    }

    question = input("Your question: ")
    for name, search in searches.items():
        print(f"\n{name}:")
        for score, chunk in search.search(question):
            print(f"  {score:.2f}  {chunk['source']} > {chunk['heading']}")


if __name__ == "__main__":
    main()
