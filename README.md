# Escalation Policies for Agentic Cybersecurity Triage

## Reproduce the run

From this directory, run:

```sh
python simulate.py
python analyze.py
```

Requires Python 3 and its standard library. The commands overwrite generated outputs. The fixed seed and configuration reproduce the archived workload. All records are synthetic.

| File | Purpose |
|---|---|
| config.json | Seed, scenario size, class mix, signal distribution and evidence parameters |
| simulate.py | Generates cases and records one decision per case per policy |
| analyze.py | Checks paired decision traces and computes rates and cost sensitivity |
| cases.csv | 2,400 cases with condition, initial signal, available evidence and scoring label |
| decisions.csv | 4,800 decisions with policy, disposition, reason, observed evidence and lookup count |
| summary.json | Aggregated results, error counts, policy differences and sensitivity |

Signals 0, 1, and 2 mean low, ambiguous, and high. The low and high branches directly decide close and review respectively. Ambiguous cases trigger one lookup. A record that supports action triggers review, and an exculpatory record triggers closure. The policies differ only when that lookup returns missing. The discretionary policy closes, and the guarded policy refers. A blank observed evidence field means the agent skipped lookup. A referral represents entry to a simulated analyst queue.
