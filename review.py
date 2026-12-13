"""Replay review queues against labeled historical runs."""
import argparse
import csv
import json
import math
from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Run:
    run_id: str
    risk: float
    failed: bool
    workflow: str


def load(path):
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"run_id", "risk", "failed", "workflow"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("expected columns: run_id, risk, failed, workflow")
        runs = {}
        for line, row in enumerate(reader, start=2):
            run_id, risk, failed, workflow = (row[key] for key in
                                              ("run_id", "risk", "failed", "workflow"))
            if not run_id or run_id in runs or not workflow or failed not in {"0", "1"}:
                raise ValueError(f"row {line}: invalid ID, workflow, or failure label")
            score = float(risk)
            if not 0 <= score <= 1:
                raise ValueError(f"row {line}: risk must be between 0 and 1")
            runs[run_id] = Run(run_id, score, failed == "1", workflow)
    if not runs:
        raise ValueError("expected at least one run")
    return list(runs.values())


def summarize(runs, reviewed):
    failures = [run for run in runs if run.failed]
    missed = [run.run_id for run in failures if run.run_id not in reviewed]
    caught = len(failures) - len(missed)
    return {"runs": len(runs), "reviewed": sum(run.run_id in reviewed for run in runs),
            "failures": len(failures), "caught": caught, "missed": missed,
            "recall": caught / len(failures) if failures else None}


def replay(runs, budget):
    if not 0 <= budget <= 1:
        raise ValueError("budget must be between 0 and 1")
    slots = math.floor(len(runs) * budget)
    ranked = sorted(runs, key=lambda run: (-run.risk, run.run_id))
    groups = defaultdict(list)
    for run in runs:
        groups[run.workflow].append(run)

    report = {"slots": slots}
    for policy, queue in (("risk_first", ranked), ("fifo", runs)):
        selected = {run.run_id for run in queue[:slots]}
        report[policy] = {
            "overall": summarize(runs, selected),
            "workflows": {name: summarize(group, selected)
                          for name, group in sorted(groups.items())},
        }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="labeled runs, oldest first")
    parser.add_argument("--budget", type=float, required=True, help="fraction to review")
    args = parser.parse_args()
    try:
        print(json.dumps(replay(load(args.csv), args.budget), indent=2))
    except (OSError, ValueError, TypeError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
