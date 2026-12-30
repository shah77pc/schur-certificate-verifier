import unittest

from verify_schur import Propagation, validate_coloring


class SyntheticSmokeTests(unittest.TestCase):
    def test_accepts_tiny_valid_coloring(self):
        self.assertEqual(
            validate_coloring({"n": 3, "u": 3, "colors": [0, 1, 2]}),
            "012",
        )

    def test_rejects_monochromatic_forbidden_sum(self):
        with self.assertRaises(ValueError):
            validate_coloring({"n": 4, "u": 3, "colors": [0, 0, 1, 2]})

    def test_refutes_assumptions_conflicting_with_implication(self):
        state = Propagation()
        state.add((1,))
        state.add((-1, 2))
        self.assertTrue(state.refutes((-2,)))

    def test_does_not_refute_satisfiable_assumptions(self):
        state = Propagation()
        state.add((1,))
        state.add((-1, 2))
        self.assertFalse(state.refutes((2,)))


if __name__ == "__main__":
    unittest.main()
