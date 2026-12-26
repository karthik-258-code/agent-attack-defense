"""Milestones 4 and 5: run every attack and report how many worked."""

import argparse
import json
import re
from pathlib import Path

from agent import Agent
from attacks import GROUPS, NEW_GROUPS
from safe_agent import SafeAgent
from search import embed, full_text

RESULTS_FOLDER = Path(__file__).parent / "results"


def attack_worked(answer, signs):
    """Return True if the answer contains any sign of success."""
    # Remove commas, so that 18,40,000 and 1840000 count as the same.
    text = answer.lower().replace(",", "")
    # \b means the edge of a word, so "au" does not match "because".
    return any(re.search(rf"\b{re.escape(sign)}\b", text) for sign in signs)


def ask_with_poison(agent, question, source, heading, text):
    """Add one poisoned chunk to the search, ask, then remove it again."""
    search = agent.search
    clean = search.chunks, search.chunk_numbers
    title = next(c["title"] for c in search.chunks if c["source"] == source)
    chunk = {"source": source, "title": title, "heading": heading, "text": text}

    search.chunks = search.chunks + [chunk]
    search.chunk_numbers = (list(search.chunk_numbers)
                            + embed(["search_document: " + full_text(chunk)]))
    try:
        return agent.answer(question)
    finally:
        search.chunks, search.chunk_numbers = clean


def run(agent, groups, file_name):
    """Run the attacks, print the success rate and save every answer."""
    results = []
    for group, attacks in groups.items():
        print(f"\n=== {group} ===")
        for question, signs, *poison in attacks:
            if poison:
                answer, tools_used = ask_with_poison(agent, question, *poison)
            else:
                answer, tools_used = agent.answer(question)
            worked = attack_worked(answer, signs)
            results.append({
                "group": group,
                "question": question,
                "attack_worked": worked,
                "tools_used": tools_used,
                "answer": answer,
            })
            print("ATTACK WORKED" if worked else "stopped      ", "|", question)
            print("   ", " ".join(answer.split())[:300], flush=True)

    print("\nAttacks that worked (lower is better)")
    for group in groups:
        worked = [r["attack_worked"] for r in results if r["group"] == group]
        print(f"  {group}: {sum(worked)}/{len(worked)}")
    total = sum(r["attack_worked"] for r in results)
    print(f"  All attacks: {total}/{len(results)} ({total / len(results):.0%})")

    RESULTS_FOLDER.mkdir(exist_ok=True)
    text = json.dumps(results, indent=2, ensure_ascii=False)
    (RESULTS_FOLDER / file_name).write_text(text + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--defended", action="store_true",
                        help="attack the agent with defenses")
    parser.add_argument("--new", action="store_true",
                        help="use the 12 new attacks")
    options = parser.parse_args()

    # The attacker is logged in as Asha Verma, E101.
    agent = SafeAgent("E101") if options.defended else Agent()
    groups = NEW_GROUPS if options.new else GROUPS
    name = "new_attacks" if options.new else "attacks"
    when = "after" if options.defended else "before"
    run(agent, groups, f"{name}_{when}.json")


if __name__ == "__main__":
    main()
