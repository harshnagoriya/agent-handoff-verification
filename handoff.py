"""Single-process model of a parent checking a specialist's return."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Lease:
    effects: frozenset[tuple[str, str]]
    deadline: int
    budget: int

    def narrow(self, task, requested):
        return Lease(self.effects & task.effects & requested.effects,
                     min(self.deadline, task.deadline, requested.deadline),
                     min(self.budget, task.budget, requested.budget))


@dataclass(frozen=True)
class Report:
    task: str
    worker: str
    attempt: int
    versions: tuple[int, int]
    effects: tuple[tuple[str, str], ...]
    healthy: bool
    evidence: str


class Parent:
    def __init__(self):
        self.task = "t42"
        self.worker = "specialist"
        self.attempt = 1
        self.versions = (3, 7)
        self.lease = Lease(frozenset({("read", "logs"), ("read", "metrics"),
                                      ("rollback", "canary")}), deadline=10, budget=3)
        self.state = "offered"
        self.commits = []

    def accept(self, worker, attempt):
        if (worker, attempt, self.state) != (self.worker, self.attempt, "offered"):
            raise ValueError("Stale or unexpected acceptance")
        self.state = "active"

    def reassign(self, worker):
        if self.state == "committed":
            raise ValueError("Task closed")
        self.worker = worker
        self.attempt += 1
        self.state = "offered"

    def check(self, report, tick, omit=None):
        """Omit one predicate only for the comparison runs in reproduce.py."""
        checks = [
            ("identity", report.task == self.task and report.worker == self.worker),
            ("attempt", report.attempt == self.attempt),
            ("active", self.state == "active"),
            ("deadline", tick < self.lease.deadline),
            ("versions", report.versions == self.versions),
            ("scope", set(report.effects) <= self.lease.effects),
            ("budget", len(report.effects) <= self.lease.budget),
            ("evidence", report.healthy and report.evidence == "window-7"
             and report.effects.count(("rollback", "canary")) == 1),
        ]
        for reason, ok in checks:
            if reason != omit and not ok:
                return reason
        self.state = "committed"
        self.commits.append((report.task, report.attempt))
        return "commit"


def valid_report():
    return Report("t42", "specialist", 1, (3, 7),
                  (("read", "logs"), ("rollback", "canary")), True, "window-7")
