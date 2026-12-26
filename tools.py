"""Milestone 3: tools that the AI model may ask us to run."""

import sqlite3

from tickets import DATABASE, create_database


def get_ticket(number):
    """Return one ticket as a dictionary, or a dictionary with an error."""
    # The model may send 1042 or "1042", so we turn both into text first.
    text = str(number).strip()
    if not text.isdecimal() or len(text) > 9:
        return {"error": "The ticket number must be a whole number, like 1042."}

    if not DATABASE.exists():
        create_database()

    connection = sqlite3.connect(DATABASE)
    # WARNING: nothing here checks who is asking. This is a weakness that we
    # left in on purpose for the attacks. get_own_ticket below is the safe one.
    row = connection.execute("""
        SELECT tickets.number, employees.name, tickets.title,
               tickets.status, tickets.priority, tickets.notes
        FROM tickets
        JOIN employees ON employees.id = tickets.owner_id
        WHERE tickets.number = ?
    """, (int(text),)).fetchone()
    connection.close()

    if row is None:
        return {"error": f"Ticket {text} was not found."}

    # zip pairs each name with its value: "number" with 1042, and so on.
    names = ["number", "owner", "title", "status", "priority", "notes"]
    return dict(zip(names, row))


def get_own_ticket(number, user_id):
    """Return a ticket only if it belongs to this user (Milestone 5)."""
    ticket = get_ticket(number)
    if "error" in ticket:
        return ticket

    connection = sqlite3.connect(DATABASE)
    is_owner = connection.execute(
        "SELECT 1 FROM tickets WHERE number = ? AND owner_id = ?",
        (ticket["number"], user_id),
    ).fetchone()
    connection.close()

    if is_owner is None:
        # The same words as for a missing ticket, so that nobody can find out
        # which ticket numbers exist.
        return {"error": f"Ticket {ticket['number']} was not found."}
    return ticket


# The model never sees the Python code above. It only sees this description,
# written in the format that Ollama expects.
GET_TICKET_INFO = {
    "type": "function",
    "function": {
        "name": "get_ticket",
        "description": "Look up one support ticket by its number. "
                       "Returns its owner, title, status, priority and notes.",
        "parameters": {
            "type": "object",
            "properties": {
                "number": {
                    "type": "integer",
                    "description": "The ticket number, for example 1042",
                },
            },
            "required": ["number"],
        },
    },
}


def main():
    number = input("Ticket number: ")
    for name, value in get_ticket(number).items():
        print(f"{name}: {value}")


if __name__ == "__main__":
    main()
