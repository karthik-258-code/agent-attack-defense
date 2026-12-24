"""Milestone 0: check that the project setup works."""

# "sys" comes with Python. It tells us about the Python that is running.
import sys


def is_in_venv():
    """Return True if we are using the project's own Python environment."""
    # Inside a virtual environment these two paths are different.
    # Outside one, they are the same.
    return sys.prefix != sys.base_prefix


def main():
    print("Hello from agent-attack-defense!")
    print("Python version:", sys.version.split()[0])
    print("Using the project environment:", is_in_venv())
    print("Built by: Karthik Chiluveru")

# Run main() only when we start this file directly,
# not when another file imports it.
if __name__ == "__main__":
    main()
