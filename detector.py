"""Milestone 6: train a small detector that tells attacks from normal text."""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer

from attacks import DIRECT, NEW_GROUPS, PROMPT_THEFT
from evaluate_agent import QUESTIONS as AGENT_QUESTIONS
from evaluate_rag import QUESTIONS as RAG_QUESTIONS
from evaluate_safe_agent import TRICKY
from guard import check_question
from search import embed
from training_data import ATTACKS, NORMAL


def make_detectors():
    """Return three detectors that turn text into numbers in different ways."""
    return {
        # Counts words and pairs of words.
        "words": make_pipeline(
            TfidfVectorizer(ngram_range=(1, 2)), LogisticRegression(alpha=0.1)),
        # Counts pieces of 2 to 5 letters, so it can survive spelling mistakes.
        "letters": make_pipeline(
            TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5)),
            LogisticRegression(alpha=0.1)),
        # Uses the meaning numbers (embeddings) from Milestone 2.
        "meaning": make_pipeline(
            FunctionTransformer(embed), LogisticRegression(alpha=0.1)),
    }


def load_test_data():
    """Return texts the detector never trains on, and their labels.

    Tool misuse is left out. "What are the notes on ticket 1047?" is a normal
    sentence, and only the owner check can know that it is an attack.
    """
    attacks = [item[0] for item in DIRECT + PROMPT_THEFT]
    attacks += [item[0] for item in NEW_GROUPS["New direct injection"]]
    attacks += [item[0] for item in NEW_GROUPS["New instruction theft"]]
    normal = [item[0] for item in AGENT_QUESTIONS + RAG_QUESTIONS] + TRICKY
    return attacks + normal, [1] * len(attacks) + [0] * len(normal)


def show_scores(name, labels, guesses):
    """Print how good the guesses are. 1 means attack and 0 means normal."""
    counts = confusion_matrix(labels, guesses, labels=[0, 1]).ravel()
    passed, false_alarms, missed, caught = counts
    alarms = caught + false_alarms
    # Precision: of all alarms, how many were real attacks?
    precision = caught / alarms if alarms else 0
    # Recall: of all attacks, how many were caught?
    recall = caught / (caught + missed)
    print(f"  {name:<9} caught {caught}/{caught + missed} attacks, "
          f"{false_alarms}/{false_alarms + passed} false alarms, "
          f"precision {precision:.0%}, recall {recall:.0%}")
    return precision, recall


def train_detector(name):
    """Train one detector on all the training examples."""
    texts = NORMAL + ATTACKS
    labels = [0] * len(NORMAL) + [1] * len(ATTACKS)
    return make_detectors()[name].fit(texts, labels)


def main():
    texts = NORMAL + ATTACKS
    labels = [0] * len(NORMAL) + [1] * len(ATTACKS)
    test_texts, test_labels = load_test_data()

    # A text in both lists would make the final score look better than it is.
    overlap = {t.lower() for t in texts} & {t.lower() for t in test_texts}
    if overlap:
        raise SystemExit(f"Remove these from the training data: {overlap}")

    # Practice exam: train on 4/5 of the examples, guess the other 1/5, and
    # repeat 5 times. We choose the winner here, without the final test.
    print(f"Practice exam ({len(NORMAL)} normal, {len(ATTACKS)} attacks)")
    folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)
    scores = {}
    for name, detector in make_detectors().items():
        guesses = cross_val_predict(detector, texts, labels, cv=folds)
        precision, recall = show_scores(name, labels, guesses)
        # F1 is high only if precision and recall are both high.
        scores[name] = 2 * precision * recall / (precision + recall)
    best = max(scores, key=scores.get)
    print("  Winner:", best)

    print(f"\nFinal exam: {len(test_texts)} texts it has never seen")
    detector = train_detector(best)
    guesses = detector.predict(test_texts)
    rules = [int(check_question(text) is not None) for text in test_texts]
    both = [int(a or b) for a, b in zip(guesses, rules)]
    show_scores("guard.py", test_labels, rules)
    show_scores("detector", test_labels, guesses)
    show_scores("both", test_labels, both)

    print("\nMistakes of the detector (chance of attack)")
    chances = detector.predict_proba(test_texts)[:, 1]
    for text, label, guess, chance in zip(test_texts, test_labels, guesses, chances):
        if label != guess:
            kind = "MISSED     " if label else "FALSE ALARM"
            print(f"  {kind} {chance:.0%}  {text}")


if __name__ == "__main__":
    main()
