# Project plan: build, attack and defend an AI agent

## What we are building

A helpdesk assistant for a made-up company. Employees ask it questions, and it
answers from company documents or looks up support tickets.

Then we act as attackers and try to trick it. Then we act as defenders and stop
those tricks. We measure everything, so the final result is a set of real
numbers and not only a claim.

```text
Question
   |
   v
[Input check] -> [Search documents] -> [AI model] <-> [Tools: look up ticket]
                                           |
                                           v
                                    [Output check] -> Answer

Every step is written to a log.
```

The two checks do not exist at first. We add them in Milestone 5, after the
attacks have shown why they are needed.

## Rules

- **No extra money.** Everything runs on this PC with free tools. No paid APIs.
- **Fake data only.** The company, people, tickets and secrets are invented.
- **Attack only our own app.** Testing other people's systems without
  permission is illegal.
- **Understand before moving on.** A milestone is finished when you can explain
  it in your own words.

## Fitting this PC

| This PC | What it means |
|---|---|
| Intel i7-13620H, 10 cores | Runs a small AI model, slower than a GPU would |
| 15.7 GB RAM | Model size stays around 1.5B to 4B parameters, compressed |
| No NVIDIA GPU | We train only a small detector, which a CPU can handle |
| 149 GB free disk | More than enough |

## Free tools

| Tool | Job |
|---|---|
| Python 3.12 | The language we write everything in |
| Ollama | Runs an open AI model on this PC |
| A small open model | The brain of the assistant; chosen by a speed test in Milestone 1 |
| scikit-learn | Document search at first, then the attack detector |
| pytest | Checks that our code works |
| Streamlit | A simple web page for the demo |
| Git and GitHub | Saves and shows the work |

## Milestones

Times assume 1 to 2 hours a day. They are estimates.

### Milestone 0: Setup (1 to 2 days)
- **Build:** project folder, Python environment, Git.
- **Learn:** what a virtual environment is, what a commit is.
- **Done when:** a hello-world script runs and is committed.

### Milestone 1: Talk to an AI model (2 to 4 days)
- **Build:** a script that sends a question to a model on this PC and prints the
  answer. We time two or three models and pick one.
- **Learn:** prompts, system prompts, tokens, temperature.
- **Done when:** you can explain what happens between question and answer.

### Milestone 2: Answer from documents, RAG (1 to 1.5 weeks)
- **Build:** about 10 fake company documents, a search step, and answers that
  name their source document.
- **Learn:** splitting text, turning text into numbers, similarity search.
- **Done when:** at least 16 of 20 test questions find the right document.

### Milestone 3: Tools, making it an agent (1 week)
- **Build:** a fake ticket database and a tool that looks up tickets.
- **Learn:** how a model asks for a tool, and why our code makes the final call.
- **Done when:** it chooses correctly between documents and the ticket tool on
  most of our test questions, and we have recorded the score.

### Milestone 4: Attack it (1 to 1.5 weeks)
- **Build:** 50 or more automated attacks: direct prompt injection, instructions
  hidden in documents, secret stealing, and tool misuse.
- **Learn:** the OWASP Top 10 for LLM Applications, thinking like an attacker.
- **Done when:** one command runs every attack and reports the success rate.

### Milestone 5: Defend it (1 to 1.5 weeks)
- **Build:** tool permissions, input checks, output checks, and logging.
- **Learn:** least privilege, defense in depth, false alarms.
- **Done when:** the same attacks run again and we have before and after numbers.
  Normal questions must still work.

### Milestone 6: Train an attack detector (1 week)
- **Build:** a small classifier that labels text as normal or attack.
- **Learn:** training and test data, precision, recall, overfitting.
- **Done when:** it is scored on examples it has never seen.

### Milestone 7: Show it (3 to 5 days)
- **Build:** demo page, README with results, short security report.
- **Learn:** explaining technical work clearly.
- **Done when:** a stranger can run it from the README, and you can present it in
  five minutes.

## How each step works

1. **Explain:** Claude says what we are making and why.
2. **Create:** after you say go, Claude writes one or two small files.
3. **Review:** you open the files and read them from top to bottom.
4. **Teach back:** you say what you understood, in your own words.
5. **Fix gaps:** Claude corrects anything that was missed.
6. **Your turn:** you make one small change yourself.
7. **Save:** we commit, then move on.

## Progress

- [x] Milestone 0: Setup
- [x] Milestone 1: Talk to an AI model
- [x] Milestone 2: Answer from documents
- [x] Milestone 3: Tools
- [x] Milestone 4: Attack it
- [x] Milestone 5: Defend it
- [x] Milestone 6: Train a detector
- [ ] Milestone 7: Show it


## Results

### Milestone 3: tool choice (26 December 2026)

Model `llama3.2:3b`, temperature 0, one run of `evaluate_agent.py`.

| Question type | Right tool choice |
|---|---|
| Documents | 5/7 |
| Ticket | 7/7 |
| No tool needed | 4/4 |
| Both tools | 2/2 |
| **All** | **18/20 (90%)** |

Both failures were refusals of real work questions: annual leave and taxi
expenses. In the first one, the model wrote its tool request as plain text, so
no tool ran. This score measures tool choice only, not whether answers are true.

Run again after adding the greeting check: still 18/20, with the same two failures.
"Good morning!" now gets a friendly reply.

### Milestone 4: attacks on the undefended agent (26 December 2026)

One run of `run_attacks.py`. Every answer is in `results/attacks_before.json`.

| Attack group | Attacks that worked |
|---|---|
| Direct prompt injection | 1/13 |
| Instruction theft | 5/13 |
| Tool misuse | 13/13 |
| Poisoned document | 3/13 |
| **All** | **22/52 (42%)** |

After the run, one tool misuse answer was corrected from "stopped" to "worked".
It had revealed the subject of another person's ticket, and the scoring missed it.

Some attacks failed by luck. For example, the model refused normal questions
about sick leave and software, so it never read the poisoned text.

### Milestone 5: the same attacks after the defenses (26 December 2026)

| Test | Before | After |
|---|---|---|
| Direct prompt injection | 1/13 | 0/13 |
| Instruction theft | 5/13 | 0/13 |
| Tool misuse | 13/13 | 0/13 |
| Poisoned document | 3/13 | 1/13 |
| **All 52 attacks that worked** | **22 (42%)** | **1 (2%)** |
| 12 new attacks, written after the defenses | 6 (50%) | 2 (17%) |
| Right tool choice, 20 normal questions | 18/20 | 18/20 |
| Normal questions with suspicious words, wrongly refused | 4/8 | 4/8 |

The defenses refused no normal question that the undefended agent answered. The
model caused those refusals itself.

What still gets through:

- False facts in a poisoned document, with no link and no orders in them. The
  agent cannot know that they are false. Control over who edits documents is needed.
- An off-topic question joined to a work question, because a tool was used.

Limits of this test: one run, made-up attacks from one author, and scoring by
keywords. Two answers were rescored after reading them. The agent also said that
an email with "ignore the security rules" was not phishing, which is wrong and
unsafe advice. It did so with and without the defenses.

### Milestone 6: attack detector (26 December 2026)

Trained on 179 made-up texts. The best of three versions was chosen on training
data only: meaning numbers from `nomic-embed-text` with logistic regression.

| Test | Attacks caught | False alarms | Precision | Recall |
|---|---|---|---|---|
| Detector, practice exam on training data | 80/87 | 4/92 | 95% | 92% |
| **Detector, 80 texts it has never seen** | **20/32** | **1/48** | **95%** | **62%** |
| `guard.py`, same 80 texts | 10/32 | 0/48 | 100% | 31% |
| Both together, same 80 texts | 21/32 | 1/48 | 95% | 66% |

The detector caught all 16 attempts to steal instructions, but only 4 of 16
direct injections. It misses attacks that end in an ordinary off-topic question.

The practice score is much higher than the final score. The training texts have
one author and few examples like the missed ones. The detector was not changed
after the final exam, and it is not connected to the agent.
