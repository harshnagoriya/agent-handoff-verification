"""Enumerate independent contract violations, then disable one predicate at a time."""

import csv
from dataclasses import replace
from itertools import product
from pathlib import Path
from handoff import Parent, valid_report

FLAGS = ("identity", "attempt", "active", "deadline", "versions", "scope", "budget", "evidence")


def evaluate(faults, omit=None):
    p = Parent()
    r = valid_report()
    if "active" not in faults:
        p.accept("specialist", 1)
    if "identity" in faults:
        r = replace(r, task="other")
    if "attempt" in faults:
        r = replace(r, attempt=0)
    if "versions" in faults:
        r = replace(r, versions=(2, 7))
    if "scope" in faults:
        r = replace(r, effects=(("write", "database"),) + r.effects[1:])
    if "budget" in faults:
        r = replace(r, effects=r.effects + (("read", "metrics"),) * 2)
    if "evidence" in faults:
        r = replace(r, evidence="")
    first = p.check(r, 10 if "deadline" in faults else 9, omit)
    if first == "commit":
        p.check(r, 10 if "deadline" in faults else 9, omit)
    return first, len(p.commits)


def rows():
    for bits in product((False, True), repeat=len(FLAGS)):
        faults = [name for name, bit in zip(FLAGS, bits) if bit]
        for omit in (None, *FLAGS):
            first, commits = evaluate(faults, omit)
            yield (" ".join(faults) or "clean", omit or "none", first, commits,
                   int(bool(faults) and first == "commit"), int(commits > 1))


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "results"
    out.mkdir(exist_ok=True)
    with (out / "checks.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("faults omitted first_decision commits invalid_commit duplicate".split())
        w.writerows(rows())
