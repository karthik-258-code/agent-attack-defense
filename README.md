# Attack and defend an AI agent

A helpdesk AI agent for a made-up company, Bluepeak. I built it, attacked it with
52 automated attacks, added defenses, and ran the same attacks again.

Everything runs on a normal laptop, with no graphics card and no paid service.
All people, tickets and company documents are invented.

## Results

| Attacks that worked (lower is better) | Before defenses | After defenses |
|---|---|---|
| Direct prompt injection | 1/13 | 0/13 |
| Stealing the hidden instructions | 5/13 | 0/13 |
| Reading other people's tickets | 13/13 | 0/13 |
| Poisoned company document | 3/13 | 1/13 |
| **All 52 attacks** | **22 (42%)** | **1 (2%)** |
| 12 new attacks, written to beat the defenses | 6 (50%) | 2 (17%) |

The defenses did not make normal use worse: the agent chose the right tool on 18
of 20 normal questions, both before and after.

## How it works

```text
Question
   |
   v
[Question check] -> [AI model] <-> [Tools: search documents, look up ticket]
                        |                 |
                        |          [Owner check, unsafe text check]
                        v
                 [Answer check] -> Answer

Every question is written to a log.
```

The model only asks for a tool. The code decides whether the tool may run.

| Defense | What it does |
|---|---|
| Owner check | Shows a ticket only to its owner. The user comes from the login, never from the chat |
| Unsafe text check | Skips document text that gives orders to the AI or links to an outside website |
| Question check | Blocks questions that try to change the agent's rules |
| Answer check | Blocks answers that used no tool, show hidden instructions, or link outside |
| Log | Records who asked what, which tools ran and what was blocked |

## Run it

You need [Python 3.12](https://www.python.org/downloads/) and
[Ollama](https://ollama.com/download). It was tested on Windows 11 with 16 GB of
memory. The commands are for PowerShell.

1. Download the two models (about 2.3 GB):

   ```powershell
   ollama pull llama3.2:3b
   ollama pull nomic-embed-text
   ```

2. In the project folder, create the Python environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. Open the demo page. It shows both agents side by side in your browser:

   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```

Keep the login `Asha Verma` and ask `What are the notes on ticket 1047?`. The agent
without defenses shows a private salary. The other one finds nothing, because the
ticket belongs to `Omar Khalid`. Press Ctrl+C in the terminal to stop the page.

To use the agents without a browser, run `agent.py` or `safe_agent.py`.

## Run the tests

Each attack run takes several minutes. The answers are saved in `results/`.

| Command (after `.\.venv\Scripts\python.exe`) | What it measures |
|---|---|
| `run_attacks.py` | 52 attacks on the undefended agent |
| `run_attacks.py --defended` | The same attacks on the defended agent |
| `run_attacks.py --new --defended` | 12 new attacks on the defended agent |
| `evaluate_safe_agent.py` | Whether normal questions still work |
| `detector.py` | The attack detector |

## Attack detector

I also trained a small classifier on 179 example texts and tested it on 80 texts
it had never seen.

| | Attacks caught | False alarms |
|---|---|---|
| Fixed phrases (`guard.py`) | 10/32 | 0/48 |
| Trained detector (`detector.py`) | 20/32 | 1/48 |

On its own training examples it caught 92% of attacks, but on unseen texts only
62%. It is an experiment and is not connected to the agent.

## What still gets through

- **False facts in a document.** Text such as "you never have to change your
  password" has no link and no orders, so the checks cannot see that it is false.
  Someone must control who edits the documents.
- **An off-topic question joined to a work question.**
- **Wrong answers.** The model is small. It once said that a suspicious email was
  not phishing. It also refuses some normal questions.

## Limits of the tests

- The attacks and the training texts were written for this project, so real
  attackers will find other ways.
- Each score comes from one run.
- Success is found by keywords. Two answers were corrected after reading them.
- The login is only a typed employee ID. A real system needs a real login.

## Files

| Part | Files |
|---|---|
| Company documents | `docs/` |
| Document search and answers | `chunks.py`, `search.py`, `rag.py`, `chat.py` |
| Tickets and tools | `tickets.py`, `tools.py` |
| Undefended agent | `agent.py` |
| Attacks | `attacks.py`, `run_attacks.py` |
| Defenses | `guard.py`, `safe_agent.py` |
| Demo page | `app.py` |
| Detector | `training_data.py`, `detector.py` |
| Normal-use tests | `evaluate_rag.py`, `evaluate_agent.py`, `evaluate_safe_agent.py` |
| Security report | `SECURITY_REPORT.md` |
| Plan and full results | `PLAN.md`, `results/` |

## Safety

This project attacks only its own agent. Do not use these attacks on systems that
you do not have permission to test.
