"""Run a paired defensive triage simulation using synthetic records."""
import csv
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONFIG = json.loads((ROOT / "config.json").read_text())
POLICIES = ("discretionary", "guarded")


def write_rows(filename, rows):
    with (ROOT / filename).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def generate_cases():
    rng = random.Random(CONFIG["seed"])
    case_id = 0
    for condition, (availability, error_probability) in CONFIG["conditions"].items():
        total = CONFIG["cases_per_condition"]
        positives = CONFIG["actionable_per_condition"]
        labels = [1] * positives + [0] * (total - positives)
        rng.shuffle(labels)
        for label in labels:
            case_id += 1
            category = "actionable" if label else "benign"
            signal = rng.choices(range(3), CONFIG["signal_probabilities"][category])[0]
            evidence = "missing"
            if rng.random() < availability:
                correct = rng.random() >= error_probability
                evidence = "supports" if bool(label) == correct else "exculpates"
            yield dict(case_id=case_id, condition=condition, signal=signal,
                       evidence=evidence, actionable=label)


def decide(signal, lookup, policy):
    """Consume the initial signal and call a read-only evidence tool if needed."""
    if signal == 0:
        return "close", "low_signal", ""
    if signal == 2:
        return "review", "high_signal", ""
    evidence = lookup()
    if evidence == "supports":
        return "review", "corroboration", evidence
    if evidence == "exculpates":
        return "close", "exculpatory_record", evidence
    decision = "review" if policy == "guarded" else "close"
    return decision, "missing_record", evidence


def main():
    cases = list(generate_cases())
    records = []
    for case in cases:
        for policy in POLICIES:
            decision, reason, observed = decide(
                case["signal"], lambda: case["evidence"], policy
            )
            records.append(dict(case_id=case["case_id"], policy=policy,
                                decision=decision, reason=reason,
                                observed_evidence=observed,
                                lookups=int(bool(observed))))
    write_rows("cases.csv", cases)
    write_rows("decisions.csv", records)


if __name__ == "__main__":
    main()
