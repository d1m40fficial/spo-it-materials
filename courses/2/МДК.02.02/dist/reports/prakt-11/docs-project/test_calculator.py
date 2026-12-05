import unittest

from calculator import apply_discount


class DiscountTests(unittest.TestCase):
    def test_below_100(self):
        self.assertEqual(apply_discount(99), 99)

    def test_100(self):
        self.assertEqual(apply_discount(100), 90)

    def test_500(self):
        self.assertEqual(apply_discount(500), 400)


if __name__ == "__main__":
    unittest.main()
