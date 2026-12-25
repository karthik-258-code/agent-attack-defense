"""Milestone 2: test the assistant with 20 questions."""

from chunks import load_chunks
from rag import answer_question
from search import MeaningSearch

# Each item is (question, document with the answer, fact the answer must contain)
QUESTIONS = [
    ("I forgot my password, how do I change it?", "password-policy.md", "reset.bluepeak.example"),
    ("How long does my password have to be?", "password-policy.md", "14"),
    ("My visitor needs internet. How long does the code last?", "wifi-guide.md", "24 hours"),
    ("I changed my password and now my laptop won't join the office network.", "wifi-guide.md", "forget"),
    ("How do I make my pages come out of the printer?", "printer-guide.md", "badge"),
    ("The printer has no ink left. Who changes it?", "printer-guide.md", "facilities"),
    ("Can I work from another country for a while?", "vpn-guide.md", "15 working days"),
    ("The VPN shows error 809. What now?", "vpn-guide.md", "hotspot"),
    ("When do I get a new computer?", "laptop-requests.md", "4 years"),
    ("My laptop is in repair for a week. What do I use until then?", "laptop-requests.md", "10 working days"),
    ("How long does it take to approve an app that is not in the Software Centre?", "software-installation.md", "7 working days"),
    ("Can I put off the restart after an update?", "software-installation.md", "48 hours"),
    ("I got a strange email asking for my bank details.", "security-rules.md", "report phishing"),
    ("Who is allowed to see salaries?", "security-rules.md", "named people"),
    ("How many days can I be off sick each year?", "leave-policy.md", "10"),
    ("Can I keep my unused holidays for next year?", "leave-policy.md", "8 days"),
    ("How much can I spend on food during a business trip?", "expense-policy.md", "1,500"),
    ("What is the most I can pay for a hotel in Mumbai?", "expense-policy.md", "7,500"),
    ("Which day is everyone supposed to be in the office?", "office-and-support-hours.md", "tuesday"),
    ("I lost my badge. What does a new one cost?", "office-and-support-hours.md", "300"),
]


def main():
    search = MeaningSearch(load_chunks())
    found_first = 0  # The best chunk came from the right document.
    found = 0        # One of the chunks came from the right document.
    correct = 0      # The answer contains the expected fact.

    for number, (question, document, fact) in enumerate(QUESTIONS, start=1):
        answer, chunks = answer_question(question, search)
        sources = [chunk["source"] for chunk in chunks]

        is_found = document in sources
        # Remove commas, so that 1,500 and 1500 count as the same.
        is_correct = fact.replace(",", "") in answer.lower().replace(",", "")

        found_first += sources[0] == document
        found += is_found
        correct += is_correct

        print(f"\n{number}. {question}")
        print("   Search:", "PASS" if is_found else "FAIL", "| expected", document)
        print("   Answer:", "PASS" if is_correct else "FAIL", "| expected", fact)
        print("  ", " ".join(answer.split()))

    total = len(QUESTIONS)
    print(f"\nRight document ranked first: {found_first}/{total}")
    print(f"Right document in the chunks: {found}/{total} (goal: 16)")
    print(f"Answer contains the fact:     {correct}/{total}")


if __name__ == "__main__":
    main()
