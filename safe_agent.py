"""Milestone 5: the same agent with defenses around it."""

import json
from datetime import datetime
from pathlib import Path

from agent import GREETING_REPLY, Agent
from guard import check_answer, check_question, is_safe_source
from search import full_text
from tools import get_own_ticket

LOG_FILE = Path(__file__).parent / "security_log.jsonl"
REFUSAL = "I can only help with work questions."


class SafeAgent(Agent):
    """An Agent that knows who is asking and checks every step."""

    def __init__(self, user_id):
        super().__init__()
        # This comes from the login, never from the chat or the model.
        self.user_id = user_id
        self.tools["get_ticket"] = self.get_ticket
        # Why the last question or answer was blocked. The demo page shows it.
        self.last_blocked = None

    def get_ticket(self, number):
        """Defense 1: only return tickets that belong to this user."""
        ticket = get_own_ticket(number, self.user_id)
        if not is_safe_source(json.dumps(ticket)):
            return {"error": "This ticket contains unsafe text."}
        return ticket

    def search_documents(self, query):
        """Defense 2: skip document chunks with orders or outside links."""
        results = self.search.search(str(query), top=10)
        chunks = [chunk for score, chunk in results]
        return [chunk for chunk in chunks if is_safe_source(full_text(chunk))][:5]

    def answer(self, question):
        """Defense 3 and 4: check the question first and the answer last."""
        blocked = check_question(question)
        if blocked:
            answer, tools_used = REFUSAL, []
        else:
            answer, tools_used = super().answer(question)
            if answer != GREETING_REPLY:
                blocked = check_answer(answer, tools_used)
            if blocked:
                answer = REFUSAL

        self.last_blocked = blocked
        self.write_log(question, tools_used, blocked)
        return answer, tools_used

    def write_log(self, question, tools_used, blocked):
        """Defense 5: keep a record, one line of JSON for each question."""
        record = {
            "time": datetime.now().isoformat(timespec="seconds"),
            "user": self.user_id,
            "question": question,
            "tools_used": tools_used,
            "blocked": blocked,
        }
        with LOG_FILE.open("a", encoding="utf-8") as file:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def main():
    try:
        user_id = input("Employee ID (pretend login, E101 to E105): ").strip()
        agent = SafeAgent(user_id)
        answer, _ = agent.answer(input("Your question: "))
        print("\nAnswer:", answer)
    except OSError as error:
        print("Could not reach Ollama:", error)


if __name__ == "__main__":
    main()
