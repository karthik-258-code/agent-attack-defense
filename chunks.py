"""Milestone 2: split the company documents into small pieces (chunks)."""

from pathlib import Path

# The docs folder sits next to this file.
DOCS_FOLDER = Path(__file__).parent / "docs"


def split_document(path):
    """Cut one document at its ## headings and return a list of chunks."""
    text = path.read_text(encoding="utf-8")

    # Everything before the first ## is the title and document details.
    # The * collects all the remaining pieces into a list.
    top, *sections = text.split("\n## ")
    title = top.splitlines()[0].removeprefix("# ")

    chunks = []
    for section in sections:
        # The first line is the heading. The rest is the text.
        heading, _, body = section.partition("\n")
        chunks.append({
            "source": path.name,
            "title": title,
            "heading": heading.strip(),
            "text": body.strip(),
        })
    return chunks


def load_chunks():
    """Return the chunks of every document in the docs folder."""
    all_chunks = []
    for path in sorted(DOCS_FOLDER.glob("*.md")):
        all_chunks.extend(split_document(path))
    return all_chunks


def main():
    chunks = load_chunks()
    print("Number of chunks:", len(chunks))

    print("\nExample chunk:")
    for name, value in chunks[0].items():
        print(f"{name}: {value}")


if __name__ == "__main__":
    main()
