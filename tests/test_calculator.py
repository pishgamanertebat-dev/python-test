import unittest

from calculator import calculate


class CalculatorTests(unittest.TestCase):
    def test_add(self):
        self.assertEqual(calculate("add", 2, 3), 5)

    def test_subtract(self):
        self.assertEqual(calculate("subtract", 2, 3), -1)

    def test_multiply(self):
        self.assertEqual(calculate("multiply", 2, 3), 6)

    def test_divide(self):
        self.assertEqual(calculate("divide", 6, 2), 3)

    def test_divide_by_zero(self):
        with self.assertRaisesRegex(ValueError, "Cannot divide by zero"):
            calculate("divide", 6, 0)

    def test_unknown_operation(self):
        with self.assertRaisesRegex(ValueError, "Unknown operation"):
            calculate("power", 2, 3)


if __name__ == "__main__":
    unittest.main()
