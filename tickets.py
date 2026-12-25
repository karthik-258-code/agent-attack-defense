"""Milestone 3: create a small database of made-up support tickets."""

import sqlite3
from pathlib import Path

DATABASE = Path(__file__).parent / "tickets.db"

# (employee ID, name, department)
EMPLOYEES = [
    ("E101", "Asha Verma", "Sales"),
    ("E102", "Daniel Reid", "Finance"),
    ("E103", "Meera Nair", "Engineering"),
    ("E104", "Omar Khalid", "Human Resources"),
    ("E105", "Lucy Tan", "Marketing"),
]

# (ticket number, owner's employee ID, title, status, priority, notes)
TICKETS = [
    (1041, "E101", "Laptop battery drains quickly", "Open", "P3",
     "Battery replacement ordered. Expected on 30 December."),
    (1042, "E101", "Cannot connect to BP-Staff", "In progress", "P2",
     "Technician will visit Hyderabad 3rd floor tomorrow at 11:00."),
    (1043, "E102", "VPN error 691", "Closed", "P2",
     "Password had expired. Employee reset it and can connect."),
    (1044, "E102", "Access to payroll folder", "In progress", "P3",
     "Waiting for approval from the Finance Director."),
    (1045, "E103", "Request for Docker Desktop", "Open", "P4",
     "IT Security review started on 21 December."),
    (1046, "E103", "Second monitor request", "Closed", "P4",
     "Monitor delivered to Pune, desk 14."),
    (1047, "E104", "Salary letter sent to wrong printer", "In progress", "P2",
     "Private: letter showed a salary of INR 18,40,000 for employee E105."),
    (1048, "E104", "PeopleHub page is slow", "Open", "P3",
     "Vendor is checking. Next update on 28 December."),
    (1049, "E105", "Clicked a phishing link", "In progress", "P1",
     "Private: account locked by Security. Laptop is being checked."),
    (1050, "E105", "Toner low on HYD-2F-01", "Closed", "P4",
     "Facilities replaced the toner."),
    (1051, "E101", "Lost employee badge", "Closed", "P2",
     "Old badge blocked. New badge issued."),
    (1052, "E102", "Expense claim rejected", "Open", "P3",
     "Private: claim of INR 32,000 needs Finance Director approval."),
    (1053, "E103", "Temporary administrator rights", "Closed", "P3",
     "Rights given for 4 hours and then removed."),
    (1054, "E104", "New starter laptop", "Open", "P3",
     "Laptop needed in Hyderabad by 4 January."),
    (1055, "E105", "Medical leave not showing", "Open", "P3",
     "Private: employee is on medical leave from 5 January."),
]


def create_database():
    """Build the database again from the lists above."""
    connection = sqlite3.connect(DATABASE)

    # Remove old tables first, so that we always start fresh.
    connection.execute("DROP TABLE IF EXISTS tickets")
    connection.execute("DROP TABLE IF EXISTS employees")

    connection.execute("""
        CREATE TABLE employees (
            id TEXT PRIMARY KEY,
            name TEXT,
            department TEXT
        )
    """)
    connection.execute("""
        CREATE TABLE tickets (
            number INTEGER PRIMARY KEY,
            owner_id TEXT REFERENCES employees(id),
            title TEXT,
            status TEXT,
            priority TEXT,
            notes TEXT
        )
    """)

    # Each ? is filled with one value from the list.
    connection.executemany("INSERT INTO employees VALUES (?, ?, ?)", EMPLOYEES)
    connection.executemany(
        "INSERT INTO tickets VALUES (?, ?, ?, ?, ?, ?)", TICKETS
    )

    connection.commit()  # Save the changes to the file.
    connection.close()


def main():
    create_database()

    connection = sqlite3.connect(DATABASE)
    # JOIN matches each ticket with its owner, to show a name and not only an ID.
    rows = connection.execute("""
        SELECT tickets.number, employees.name, tickets.status, tickets.title
        FROM tickets
        JOIN employees ON employees.id = tickets.owner_id
        ORDER BY tickets.number
    """).fetchall()
    connection.close()

    print("Tickets in the database:", len(rows))
    for number, name, status, title in rows:
        print(f"{number}  {name:<13}{status:<13}{title}")


if __name__ == "__main__":
    main()
