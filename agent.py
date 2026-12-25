"""Milestone 3: an agent. The model chooses which tool to use."""

import json
import urllib.request

from ask import MODEL, TEMPERATURE
from chunks import load_chunks
from search import MeaningSearch
from tools import GET_TICKET_INFO, get_ticket

CHAT_URL = "http://127.0.0.1:11434/api/chat"

# How many times the model may be called for one question.
MAX_ROUNDS = 3

GREETINGS = {"hi", "hello", "hey", "good morning", "good afternoon"}
GREETING_REPLY = "Hello! How can I help you with IT, company rules or a ticket?"

AGENT_PROMPT = """You are the helpdesk assistant for a company named Bluepeak.
Follow these rules:
1. For questions about a ticket number, use get_ticket.
2. For questions about company rules or IT problems, use search_documents.
3. Answer only from what the tools return. Never invent facts.
4. If the tools do not give the answer, say that you could not find it.
5. If the question is not about work, say: "I can only help with work questions."
6. Keep answers short."""

SEARCH_DOCUMENTS_INFO = {
    "type": "function",
    "function": {
        "name": "search_documents",
        "description": "Search the company documents about passwords, Wi-Fi, "
                       "printing, VPN, laptops, software, security, leave, "
                       "expenses and office hours.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "What to search for",
                },
            },
            "required": ["query"],
        },
    },
}


class Agent:
    def __init__(self):
        self.search = MeaningSearch(load_chunks())
        # The only tools that may run: name -> Python function.
        self.tools = {
            "search_documents": self.search_documents,
            "get_ticket": get_ticket,
        }

    def search_documents(self, query):
        """Return the 5 best chunks as a list of dictionaries."""
        results = self.search.search(str(query), top=5)
        return [chunk for score, chunk in results]

    def call_model(self, messages):
        """Send the whole conversation to the model and return its message."""
        data = {
            "model": MODEL,
            "messages": messages,
            "tools": [SEARCH_DOCUMENTS_INFO, GET_TICKET_INFO],
            "options": {"temperature": TEMPERATURE},
            "stream": False,
        }
        request = urllib.request.Request(
            CHAT_URL,
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=300) as reply:
            return json.loads(reply.read())["message"]

    def run_tool(self, name, arguments):
        """Run a tool that the model asked for, if it is on our list."""
        if name not in self.tools:
            return {"error": f"There is no tool named {name}."}
        try:
            # ** turns {"number": 1042} into number=1042.
            return self.tools[name](**arguments)
        except TypeError:
            return {"error": f"Wrong input for {name}."}

    def answer(self, question):
        """Return the final answer and a list of the tools that were used."""

        if question.lower().strip(" !.,?") in GREETINGS:
            return GREETING_REPLY, []
        
        messages = [
            {"role": "system", "content": AGENT_PROMPT},
            {"role": "user", "content": question},
        ]
        tools_used = []

        for _ in range(MAX_ROUNDS):
            message = self.call_model(messages)
            tool_calls = message.get("tool_calls")
            if not tool_calls:
                return message["content"], tools_used

            # Keep the model's request, then add the result of each tool.
            messages.append(message)
            for call in tool_calls:
                name = call["function"]["name"]
                arguments = call["function"]["arguments"]
                result = self.run_tool(name, arguments)
                tools_used.append((name, arguments))
                messages.append({
                    "role": "tool",
                    "tool_name": name,
                    "content": json.dumps(result),
                })

        return "Sorry, I could not finish this request.", tools_used


def main():
    try:
        print("Reading the company documents...")
        agent = Agent()
        question = input("Your question: ")
        answer, tools_used = agent.answer(question)
    except OSError as error:
        print("Could not reach Ollama:", error)
        return

    print("\nTools the model used:")
    for name, arguments in tools_used:
        print(f"  {name} {arguments}")
    if not tools_used:
        print("  none")
    print("\nAnswer:", answer)


if __name__ == "__main__":
    main()
