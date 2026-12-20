"""Exhaustive small defense games and deliberately corrupted witnesses."""

import unittest
from itertools import combinations
from random import Random

from transfer.backup import solve, verify


class BackupTests(unittest.TestCase):
    def test_joint_beats_largest_single_losses(self):
        nodes = "abcd"
        points = {(): 10, ("a",): 9, ("b",): 8, ("c", "d"): 40, ("a", "b", "d"): 12}
        out = solve(nodes, points)
        verify(nodes, points, out)
        self.assertEqual(out[1], ("a", "b"))
        self.assertEqual(out[2][out[1]], 40)
        self.assertEqual(out[0], [("a", "c"), ("a", "d")])
        self.assertEqual(out[2][out[0][0]], 8)
        out[3][out[1]] = out[1]
        with self.assertRaises(ValueError):
            verify(nodes, points, out)

    def test_all_ties(self):
        result = solve("abcd", {("a", "b", "c"): 8})
        self.assertEqual(len(result[0]), 6)
        verify("abcd", {("a", "b", "c"): 8}, result)
        result[0].pop()
        with self.assertRaises(ValueError):
            verify("abcd", {("a", "b", "c"): 8}, result)

    def test_small_games(self):
        rng = Random(13)
        for size in range(4, 9):
            nodes = set(range(size))
            pairs = list(combinations(range(size), 2))
            for _ in range(12):
                cells = {
                    tuple(sorted(rng.sample(range(size), rng.randrange(size + 1)))): rng.randrange(
                        38
                    )
                    for _ in range(40)
                }
                game = solve(nodes, cells)
                verify(nodes, cells, game)
                for protection in [(), *pairs]:
                    options = [nodes - set(p) for p in pairs if not set(p) & set(protection)]
                    direct = min(sum(v for k, v in cells.items() if set(k) & s) for s in options)
                    intact = sum(v for k, v in cells.items() if k)
                    self.assertEqual(game[2][protection], intact - direct)
        for invalid in [{("z",): 2}, {("b", "a"): 2}, {("a", "a"): 4}, {(): -1}]:
            with self.assertRaises(ValueError):
                solve("abcd", invalid)
