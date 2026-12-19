"""Exact finite examples, all real-data witnesses and locked result checks."""

import json
import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations, product

from transfer import shared as sh


class SharedBudgetTests(unittest.TestCase):
    def test_two_shutdowns_can_expose_overlapping_catchments(self):
        # The two biggest single losses need not be the worst joint outage.
        points = Counter({(): 10, ("a",): 16, ("b",): 10, ("b", "c"): 30, ("a", "b", "c"): 34})
        result = sh.solve(points, {"a": "X", "b": "Y", "c": "Y"})
        self.assertEqual([x["coverage"] for x in result.values()], [90, 74, 50])
        self.assertEqual(result["2"]["sites"], ["b", "c"])

    def test_ties_allow_fewer_closures(self):
        points = Counter({("a", "b", "c"): 10})
        result = sh.solve(points, {"a": "X", "b": "X", "c": "X"})["2"]
        self.assertEqual(result["coverage"], 100)
        self.assertEqual(result["ties"], 7)
        self.assertFalse(result["sites"])

    def test_weighting_reverses_the_worst_single_outage(self):
        data = {"X": Counter({("a",): 20, (): 80}), "Y": Counter({("b",): 10})}
        for equal, worst in ((True, "b"), (False, "a")):
            result = sh.solve(sh.weighted(data, equal), {"a": "X", "b": "Y"})
            self.assertEqual(result["1"]["sites"], [worst])

    def test_independent_budget_allocation(self):
        curves = [[90, 80, 20], [80, 60, 45], [40, 10, 5]]
        exhaustive = [
            min(
                sum(v[k] for v, k in zip(curves, allocation, strict=True))
                for allocation in product(range(3), repeat=3)
                if sum(allocation) <= budget
            )
            for budget in range(7)
        ]
        self.assertEqual(sh.allocate(curves), exhaustive)

    def test_changing_a_service_boundary_does_not_double_count_need(self):
        plan = {"a": ("X", (0, 0)), "b": ("Y", (0, 0))}
        demand = {"X": [((0, 0), 10)], "Y": [((0, 0), 15)]}
        masks = sh.incidence(plan, demand)
        self.assertEqual(masks[10, "local"]["Y"], {("b",): 15})
        self.assertEqual(masks[10, "cross_border"]["Y"], {("a", "b"): 15})
        both = sh.weighted(masks[10, "cross_border"], False)
        self.assertEqual(sum(both.values()), 25)
        self.assertEqual(sh.solve(both, {"a": "X", "b": "Y"})["1"]["coverage"], 100)

    def test_invalid_inputs_fail(self):
        self.assertEqual(sh.burden(21, 3.2), 672)
        for n, p in ((2, -1), (1, 101), (1, 0.14), (-3, 10)):
            with self.assertRaises(ValueError):
                sh.burden(n, p)
        for key in (("z",), ("a", "a"), ("b", "a")):
            with self.assertRaises(ValueError):
                sh.solve(Counter({key: 5}), {"a": "X", "b": "Y"})

    def test_every_real_network_against_direct_surviving_sets(self):
        prior, plans, demand, digest = sh.load()
        saved = json.loads(sh.OUT.read_text())
        self.assertEqual(sh.SITE.read_bytes(), sh.OUT.read_bytes())
        self.assertEqual(saved["archive_sha256"], digest)
        self.assertEqual(saved["omitted"], {"VT": 192})
        self.assertEqual(len(saved["panels"]), 36)
        for method, plan in zip(prior["methods"], plans, strict=True):
            site_bits = {site: 1 << i for i, site in enumerate(sorted(plan))}
            failures = [
                (sum(site_bits[s] for s in combo), combo)
                for k in range(3)
                for combo in combinations(site_bits, k)
            ]
            self.assertEqual(len(failures), 821)
            for (radius, access), atoms in sh.incidence(plan, demand).items():
                for equal in (True, False):
                    weight = "equal" if equal else "pooled"
                    (panel,) = [
                        r
                        for r in saved["panels"]
                        if (r["method"], r["radius"], r["access"], r["weight"])
                        == (method, radius, access, weight)
                    ]
                    totals = {r: sum(m.values()) for r, m in atoms.items()}
                    # Rebuild the denominator with fractions, then directly test
                    # whether any bit survives in each tract's service set.
                    shares = Counter()
                    for area, masks in atoms.items():
                        denom = totals[area] * len(atoms) if equal else sum(totals.values())
                        for mask, mass in masks.items():
                            shares[sum(site_bits[s] for s in mask)] += Fraction(mass, denom)
                    self.assertEqual(sum(shares.values()), 1)
                    scores = [
                        (sum(w for available, w in shares.items() if available & ~closed), combo)
                        for closed, combo in failures
                    ]
                    for k in range(3):
                        subset = [(v, c) for v, c in scores if len(c) <= k]
                        expected = min(v for v, _ in subset)
                        actual = panel["budget"][str(k)]
                        self.assertEqual(actual["coverage"], round(float(100 * expected), 6))
                        ties = [c for v, c in subset if v == expected]
                        self.assertEqual(actual["ties"], len(ties))
                        self.assertEqual(tuple(actual["sites"]), ties[0])
                    if access == "local":
                        curve = panel["capped_curve"]
                        self.assertEqual(len(curve), 17)
                        self.assertEqual(sorted(curve, reverse=True), curve)
                        if equal:
                            self.assertAlmostEqual(curve[-1], panel["published"], delta=1.1e-5)
                    else:
                        self.assertNotIn("capped_curve", panel)


if __name__ == "__main__":
    unittest.main()
