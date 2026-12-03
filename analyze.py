"""Validate the paired logs and summarize the experiment and cost sensitivity."""
import csv
import json
from collections import Counter, defaultdict

from simulate import POLICIES, ROOT


def read_rows(filename):
    with (ROOT / filename).open(newline="") as stream:
        return list(csv.DictReader(stream))


def analyze():
    cases = {row["case_id"]: row for row in read_rows("cases.csv")}
    grouped = defaultdict(Counter)
    traces = defaultdict(dict)
    guarded_misses = defaultdict(Counter)
    for row in read_rows("decisions.csv"):
        case_id = row["case_id"]
        policy = row["policy"]
        assert policy in POLICIES and policy not in traces[case_id]
        assert row["decision"] in ("review", "close")
        case = cases[case_id]
        positive = case["actionable"] == "1"
        review = row["decision"] == "review"
        traces[case_id][policy] = review
        if policy == "guarded" and positive and not review:
            guarded_misses[case["condition"]][row["reason"]] += 1
        for condition in (case["condition"], "all"):
            values = grouped[condition, policy]
            values.update(dict(n=1, actionable=int(positive),
                               benign=int(not positive), misses=int(positive and not review),
                               benign_reviews=int(not positive and review),
                               reviews=int(review), lookups=int(row["lookups"])))
    assert traces.keys() == cases.keys()
    transitions = Counter()
    for case_id, decisions in traces.items():
        assert set(decisions) == set(POLICIES)
        assert int(decisions["guarded"]) >= int(decisions["discretionary"])
        if decisions["guarded"] != decisions["discretionary"]:
            transitions[cases[case_id]["actionable"]] += 1
    result = {}
    for (condition, policy), counts in grouped.items():
        result.setdefault(condition, {})[policy] = dict(
            counts, miss_rate=counts["misses"] / counts["actionable"],
            benign_review_rate=counts["benign_reviews"] / counts["benign"],
            review_rate=counts["reviews"] / counts["n"],
            lookups_per_case=counts["lookups"] / counts["n"])
    extra_reviews = sum(transitions.values())
    rescued = transitions["1"]
    result["paired"] = dict(rescued=rescued, extra_benign=transitions["0"],
                            extra_reviews=extra_reviews,
                            break_even=extra_reviews / rescued if rescued else None,
                            net_cost_by_miss_weight={
                                k: extra_reviews - k * rescued for k in (1, 2, 3, 5, 10)
                            })
    result["guarded_misses_by_reason"] = guarded_misses
    all_cases = grouped["all", "guarded"]
    recovered_rate = rescued / all_cases["actionable"]
    added_benign_rate = transitions["0"] / all_cases["benign"]
    result["break_even_by_prevalence"] = {
        prevalence: 1 + (1 - prevalence) * added_benign_rate / (prevalence * recovered_rate)
        for prevalence in (0.05, 0.10, 0.20)
    } if recovered_rate else {}
    (ROOT / "summary.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    analyze()
