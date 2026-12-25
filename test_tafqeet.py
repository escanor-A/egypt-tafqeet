import unittest

import tafqeet


def words(text):
    return tafqeet.amount_words(text)


class WholePounds(unittest.TestCase):
    """The shape of جنيه follows the last number word."""

    def test_zero(self):
        self.assertEqual(words("0"), "فقط صفر جنيه لا غير")

    def test_one_is_singular_with_the_number_after_the_noun(self):
        self.assertEqual(words("1"), "فقط جنيه واحد لا غير")

    def test_two_is_the_dual(self):
        self.assertEqual(words("2"), "فقط جنيهان لا غير")

    def test_three_to_ten_take_the_plural(self):
        self.assertEqual(words("3"), "فقط ثلاثة جنيهات لا غير")
        self.assertEqual(words("10"), "فقط عشرة جنيهات لا غير")

    def test_eleven_to_ninety_nine_take_the_accusative_singular(self):
        self.assertEqual(words("11"), "فقط أحد عشر جنيهاً لا غير")
        self.assertEqual(words("21"), "فقط واحد وعشرون جنيهاً لا غير")
        self.assertEqual(words("99"), "فقط تسعة وتسعون جنيهاً لا غير")

    def test_after_a_hundred_the_noun_is_a_plain_singular(self):
        self.assertEqual(words("100"), "فقط مائة جنيه لا غير")
        self.assertEqual(words("250"), "فقط مائتان وخمسون جنيهاً لا غير")
        self.assertEqual(words("999"), "فقط تسعمائة وتسعة وتسعون جنيهاً لا غير")


class DualLosesItsNoon(unittest.TestCase):
    def test_two_hundred_before_the_noun(self):
        self.assertEqual(words("200"), "فقط مائتا جنيه لا غير")

    def test_two_thousand_before_the_noun(self):
        self.assertEqual(words("2000"), "فقط ألفا جنيه لا غير")

    def test_two_hundred_thousand_before_alf(self):
        self.assertEqual(words("200000"), "فقط مائتا ألف جنيه لا غير")

    def test_two_million_before_the_noun(self):
        self.assertEqual(words("2000000"), "فقط مليونا جنيه لا غير")


class ThousandsAndMillions(unittest.TestCase):
    def test_one_thousand(self):
        self.assertEqual(words("1000"), "فقط ألف جنيه لا غير")

    def test_three_thousand_takes_the_plural_scale(self):
        self.assertEqual(words("3000"), "فقط ثلاثة آلاف جنيه لا غير")

    def test_eleven_thousand_takes_the_singular_scale(self):
        self.assertEqual(words("11000"), "فقط أحد عشر ألف جنيه لا غير")

    def test_twenty_five_thousand(self):
        self.assertEqual(words("25000"), "فقط خمسة وعشرون ألف جنيه لا غير")

    def test_one_million(self):
        self.assertEqual(words("1000000"), "فقط مليون جنيه لا غير")

    def test_three_million(self):
        self.assertEqual(words("3000000"), "فقط ثلاثة ملايين جنيه لا غير")

    def test_a_thousand_and_one_puts_the_noun_inside(self):
        self.assertEqual(words("1001"), "فقط ألف وجنيه واحد لا غير")
        self.assertEqual(words("1002"), "فقط ألف وجنيهان لا غير")

    def test_a_mixed_amount(self):
        self.assertEqual(
            words("1234567"),
            "فقط مليون ومائتان وأربعة وثلاثون ألف وخمسمائة وسبعة وستون جنيهاً لا غير")


class Piastres(unittest.TestCase):
    def test_fifty_piastres(self):
        self.assertEqual(words("1500.50"),
                         "فقط ألف وخمسمائة جنيه وخمسون قرشاً لا غير")

    def test_five_piastres(self):
        self.assertEqual(words("1500.05"),
                         "فقط ألف وخمسمائة جنيه وخمسة قروش لا غير")

    def test_one_piastre(self):
        self.assertEqual(words("0.01"), "فقط قرش واحد لا غير")

    def test_piastres_without_pounds(self):
        self.assertEqual(words("0.75"), "فقط خمسة وسبعون قرشاً لا غير")

    def test_zero_piastres_are_not_mentioned(self):
        self.assertNotIn("قرش", words("12.00"))


class ReadingTheInput(unittest.TestCase):
    def test_commas_are_ignored(self):
        self.assertEqual(words("1,500.50"), words("1500.50"))

    def test_arabic_indic_digits_are_read(self):
        self.assertEqual(words("١٥٠٠.٥٠"), words("1500.50"))

    def test_a_negative_amount_is_refused(self):
        with self.assertRaises(ValueError):
            tafqeet.parse("-5")

    def test_three_decimals_are_refused(self):
        with self.assertRaises(ValueError):
            tafqeet.parse("1.005")

    def test_a_word_is_refused(self):
        with self.assertRaises(ValueError):
            tafqeet.parse("abc")

    def test_a_trillion_is_refused(self):
        with self.assertRaises(ValueError):
            tafqeet.parse("1000000000000")


class Pieces(unittest.TestCase):
    def test_three_digits(self):
        self.assertEqual(tafqeet.three_digits(15), "خمسة عشر")
        self.assertEqual(tafqeet.three_digits(40), "أربعون")
        self.assertEqual(tafqeet.three_digits(345), "ثلاثمائة وخمسة وأربعون")

    def test_strip_dual(self):
        self.assertEqual(tafqeet.strip_dual("مائتان"), "مائتا")
        self.assertEqual(tafqeet.strip_dual("خمسون"), "خمسون")


if __name__ == "__main__":
    unittest.main()
