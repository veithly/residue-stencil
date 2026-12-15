import itertools
import random
import unittest

from residue_stencil import Cover, allowed, choose, uncovered


def pack(xs):
    return sum(1 << x for x in xs)


class Tests(unittest.TestCase):
    def test_single_rule(self):
        for width, origin, period in itertools.product(range(17), range(-4, 5), range(1, 15)):
            for r in range(period):
                self.assertEqual(allowed(origin, width, [(r, period)]), pack(
                    i for i in range(width) if (origin + i) % period != r
                ))

    def test_random_schedules(self):
        rng = random.Random(907)
        for _ in range(1000):
            n = rng.randrange(160)
            lo = rng.randrange(-100, 100)
            rules = [(rng.randrange(-50, 51), rng.randrange(1, 40))
                     for _ in range(rng.randrange(15))]
            shifts = [rng.randrange(-n, n+1) for _ in range(rng.randrange(16))]
            good = {i for i in range(n) if all((lo + i - r) % p for r, p in rules)}
            self.assertEqual(allowed(lo, n, iter(rules)), pack(good))
            holes = set(range(n))
            solution = []
            while shifts:
                gain, _, shift = max((len(holes.intersection(i+s for i in good)), -s, s)
                                     for s in shifts)
                if not gain:
                    break
                holes.difference_update(i+shift for i in good)
                solution.append(shift)
            answer = choose(pack(good), n, iter(shifts))
            self.assertEqual(answer, Cover(tuple(solution), pack(holes)))
            self.assertEqual(uncovered(pack(good), n, shifts), pack(holes))
            self.assertEqual(uncovered(pack(good), n, answer.offsets), pack(holes))

    def test_extreme_inputs(self):
        z = 10**100
        self.assertEqual(allowed(-z, 8, [(1, z), (3, z), (-2, z)]), 245)
        self.assertEqual(choose(4, 6, [-z, z, -2, -2, 1, 3]), Cover((-2, 1, 3), 22))

    def test_uncoverable_and_empty(self):
        self.assertEqual(choose(0, 0, [1]), Cover((), 0))
        self.assertEqual(choose(1, 8, []), Cover((), 255))
        self.assertEqual(choose(0, 8, [1]), Cover((), 255))
        self.assertEqual(allowed(9, 27, [(4, 1)]), 0)

    def test_invalid(self):
        for bad in [lambda: allowed(0, 0, [(1, 0)]), lambda: allowed(0, -5, []),
                    lambda: choose(-2, 4, []), lambda: uncovered(8, 3, [])]:
            with self.assertRaises(ValueError):
                bad()
        for bad in [lambda: allowed(True, 0, []), lambda: choose(1, 1, [1.0]),
                    lambda: uncovered(2, 4, ['x'])]:
            with self.assertRaises(TypeError):
                bad()


if __name__ == "__main__":
    unittest.main()
