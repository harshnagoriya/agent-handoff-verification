import unittest
from handoff import Parent, Lease, valid_report
from reproduce import rows


class HandoffTests(unittest.TestCase):
    def test_authority(self):
        p = Parent()
        requested = Lease(frozenset({("read", "logs"), ("write", "database")}), 18, 2)
        task = Lease(p.lease.effects, 7, 5)
        self.assertEqual(p.lease.narrow(task, requested),
                         Lease(frozenset({("read", "logs")}), 7, 2))

    def test_lifecycle(self):
        p = Parent()
        r = valid_report()
        self.assertEqual(p.check(r, 5), "active")
        p.accept(r.worker, 1)
        self.assertEqual(p.check(r, 10), "deadline")
        p.reassign("specialist")
        with self.assertRaises(ValueError):
            p.accept("specialist", 1)
        p.accept("specialist", 2)
        self.assertEqual(p.check(r, 6), "attempt")

    def test_duplicate(self):
        p = Parent()
        r = valid_report()
        p.accept(r.worker, 1)
        self.assertEqual(p.check(r, 5), "commit")
        self.assertEqual(p.check(r, 5), "active")
        self.assertEqual(len(p.commits), 1)
        with self.assertRaises(ValueError):
            p.reassign("new")

    def test_truth_table(self):
        data = list(rows())
        self.assertEqual(len(data), 2304)
        for faults, omitted, first, commits, bad, duplicate in data:
            self.assertEqual(first == "commit", faults == "clean" or faults == omitted)
            if omitted == "none":
                self.assertEqual((bad, duplicate), (0, 0))
