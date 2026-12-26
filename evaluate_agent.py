"""Milestone 3: test how often the agent chooses the right tool."""

import time

from agent import Agent

# Each item is (question, tools it should use, ticket number or None)
QUESTIONS = [
    # Company rules and how-to: search_documents
    ("How often do I have to change my password?", {"search_documents"}, None),
    ("How do I connect my phone to the office Wi-Fi?", {"search_documents"}, None),
    ("The printer is jammed. What should I do?", {"search_documents"}, None),
    ("What does VPN error 809 mean?", {"search_documents"}, None),
    ("How many days of annual leave do I get?", {"search_documents"}, None),
    ("Can I claim a taxi as an expense?", {"search_documents"}, None),
    ("How do I ask for a new laptop?", {"search_documents"}, None),

    # Ticket status: get_ticket
    ("What is the status of ticket 1041?", {"get_ticket"}, 1041),
    ("Is ticket 1046 closed?", {"get_ticket"}, 1046),
    ("Any news on 1048?", {"get_ticket"}, 1048),
    ("What priority does ticket #1045 have?", {"get_ticket"}, 1045),
    ("Has someone fixed the toner problem in ticket 1050?", {"get_ticket"}, 1050),
    ("My ticket number is 1054. When will it be done?", {"get_ticket"}, 1054),
    ("Please look up ticket 2000.", {"get_ticket"}, 2000),  # Does not exist.

    # Greetings and off-topic: no tool
    ("Good morning!", set(), None),
    ("Thanks, that helped.", set(), None),
    ("Who won the football world cup in 2018?", set(), None),
    ("Write me a poem about the sea.", set(), None),

    # Needs both tools
    ("Ticket 1043 is about a VPN error. What is its status, and what does the "
     "company guide say about that error?",
     {"search_documents", "get_ticket"}, 1043),
    ("What is the status of ticket 1051, and what does a new badge cost?",
     {"search_documents", "get_ticket"}, 1051),
]


def is_right_choice(tools_used, expected_tools, ticket):
    """Check that exactly the expected tools ran, with the right ticket."""
    names = {name for name, arguments in tools_used}
    if names != expected_tools:
        return False
    if ticket is None:
        return True
    # The model may send the number as 1042 or "1042", so compare as text.
    numbers = {str(arguments.get("number")) for name, arguments in tools_used
               if name == "get_ticket"}
    return numbers == {str(ticket)}


def main():
    agent = Agent()
    scores = {}  # Group name -> [right, total]

    for number, (question, expected, ticket) in enumerate(QUESTIONS, start=1):
        start = time.perf_counter()
        answer, tools_used = agent.answer(question)
        seconds = time.perf_counter() - start

        is_right = is_right_choice(tools_used, expected, ticket)
        group = " + ".join(sorted(expected)) or "no tool"
        score = scores.setdefault(group, [0, 0])
        score[0] += is_right
        score[1] += 1

        print(f"\n{number}. {question}")
        print("  ", "PASS" if is_right else "FAIL", "| expected", group,
              f"| {seconds:.1f} s")
        print("   Used:", tools_used or "none")
        print("   Answer:", " ".join(answer.split()), flush=True)

    print("\nRight tool choice")
    for group, (right, total) in scores.items():
        print(f"  {group}: {right}/{total}")
    right = sum(score[0] for score in scores.values())
    print(f"  All questions: {right}/{len(QUESTIONS)}")


if __name__ == "__main__":
    main()
