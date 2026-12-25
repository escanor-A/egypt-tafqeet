#!/usr/bin/env python3
"""Write an Egyptian pound amount in Arabic words, the way a cheque needs it.

    python tafqeet.py 1500.50
    فقط ألف وخمسمائة جنيه وخمسون قرشاً لا غير

The Arabic counted noun changes shape with the number: جنيه واحد (1), جنيهان (2),
ثلاثة جنيهات (3-10), خمسون جنيهاً (11-99), and a plain singular after a hundred or
after ألف / مليون: مائة جنيه, ألف جنيه, خمسة وعشرون ألف جنيه.
"""

import argparse
import csv
import sys
from decimal import Decimal, InvalidOperation

ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"
EXTENDED_ARABIC_INDIC = "۰۱۲۳۴۵۶۷۸۹"

ONES = ("", "واحد", "اثنان", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة", "ثمانية", "تسعة")
TEENS = ("عشرة", "أحد عشر", "اثنا عشر", "ثلاثة عشر", "أربعة عشر", "خمسة عشر",
         "ستة عشر", "سبعة عشر", "ثمانية عشر", "تسعة عشر")
TENS = ("", "", "عشرون", "ثلاثون", "أربعون", "خمسون", "ستون", "سبعون", "ثمانون", "تسعون")
HUNDREDS = ("", "مائة", "مائتان", "ثلاثمائة", "أربعمائة", "خمسمائة",
            "ستمائة", "سبعمائة", "ثمانمائة", "تسعمائة")

# (singular, dual, plural) for each group of three digits above the units.
SCALES = (
    ("", "", ""),
    ("ألف", "ألفان", "آلاف"),
    ("مليون", "مليونان", "ملايين"),
    ("مليار", "ملياران", "مليارات"),
)

# (1, 2, 3-10, 11+) for the pound and for the piastre.
POUND = ("جنيه واحد", "جنيهان", "جنيهات", "جنيهاً")
PIASTRE = ("قرش واحد", "قرشان", "قروش", "قرشاً")


def strip_dual(word):
    """مائتان -> مائتا, ألفان -> ألفا: a dual loses its ن when another word follows it."""
    return word[:-1] if word.endswith("ان") else word


def three_digits(number):
    """0..999 in words, with the hundreds first."""
    parts = []
    hundreds, rest = divmod(number, 100)
    if hundreds:
        parts.append(HUNDREDS[hundreds])
    if 0 < rest < 10:
        parts.append(ONES[rest])
    elif 10 <= rest < 20:
        parts.append(TEENS[rest - 10])
    elif rest >= 20:
        tens, ones = divmod(rest, 10)
        if ones:
            parts.append(ONES[ones] + " و" + TENS[tens])
        else:
            parts.append(TENS[tens])
    return " و".join(parts)


def integer_words(number):
    """The whole pounds in words, without the unit, and the value of the last group."""
    if number == 0:
        return "", 0, 0

    groups = []
    while number:
        number, group = divmod(number, 1000)
        groups.append(group)

    parts = []
    last_value = last_scale = 0
    for scale in range(len(groups) - 1, -1, -1):
        value = groups[scale]
        if value == 0:
            continue
        last_value, last_scale = value, scale
        if scale == 0:
            parts.append(three_digits(value))
            continue
        singular, dual, plural = SCALES[scale]
        if value == 1:
            parts.append(singular)
        elif value == 2:
            parts.append(dual)
        elif 3 <= value <= 10:
            parts.append(three_digits(value) + " " + plural)
        else:
            parts.append(strip_dual(three_digits(value)) + " " + singular)

    return " و".join(parts), last_value, last_scale


def unit_phrase(words, tail, last_scale, unit, singular):
    """Attach the counted noun with the shape Arabic asks for.

    جنيه واحد (1), جنيهان (2), ثلاثة جنيهات (3-10), خمسون جنيهاً (11-99), and a
    plain singular after a hundred or after ألف / مليون. The shape follows the
    last number word, so 250 is مائتان وخمسون جنيهاً but 1500 is ألف وخمسمائة جنيه.
    A word ending in ان loses its ن when the noun follows it: مائتا جنيه.
    """
    one, two, few, many = unit
    if last_scale or tail % 100 == 0:
        return strip_dual(words) + " " + singular
    sub = tail % 100
    if sub == 1 and words.endswith("واحد"):
        return words[:-len("واحد")] + one
    if sub == 2 and words.endswith("اثنان"):
        return words[:-len("اثنان")] + two
    if 3 <= sub <= 10:
        return words + " " + few
    return strip_dual(words) + " " + many


def amount_words(text):
    """The full cheque line for one amount."""
    number = parse(text)
    pounds = int(number)
    piastres = int((number - pounds) * 100)

    if pounds == 0 and piastres == 0:
        return "فقط صفر جنيه لا غير"

    pieces = []
    if pounds:
        words, last_value, last_scale = integer_words(pounds)
        pieces.append(pound_phrase(words, last_value, last_scale))
    if piastres:
        words, last_value, last_scale = integer_words(piastres)
        pieces.append(piastre_phrase(words, last_value, last_scale))

    return "فقط " + " و".join(pieces) + " لا غير"


def pound_phrase(words, last_value, last_scale):
    return unit_phrase(words, last_value, last_scale, POUND, "جنيه")


def piastre_phrase(words, last_value, last_scale):
    return unit_phrase(words, last_value, last_scale, PIASTRE, "قرش")


def parse(text):
    """Read an amount written with Latin or Arabic-Indic digits, commas allowed."""
    cleaned = text.strip()
    for index, digit in enumerate(ARABIC_INDIC):
        cleaned = cleaned.replace(digit, str(index))
    for index, digit in enumerate(EXTENDED_ARABIC_INDIC):
        cleaned = cleaned.replace(digit, str(index))
    cleaned = cleaned.replace(",", "").replace(" ", "")
    try:
        number = Decimal(cleaned)
    except InvalidOperation:
        raise ValueError("not a number: %r" % text)
    if number < 0:
        raise ValueError("amount is negative: %r" % text)
    if number != number.quantize(Decimal("0.01")):
        raise ValueError("more than two decimals: %r" % text)
    if number >= Decimal("1000000000000"):
        raise ValueError("amount is a trillion or more: %r" % text)
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write an Egyptian pound amount in Arabic words.")
    parser.add_argument("amount", nargs="*", help="one or more amounts, for example 1500.50")
    parser.add_argument("--csv", help="read amounts from a CSV file")
    parser.add_argument("--column", default="amount", help="column to read with --csv")
    args = parser.parse_args(argv)

    if args.csv:
        with open(args.csv, newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            if args.column not in (reader.fieldnames or []):
                raise SystemExit("%s has no column %r. Columns: %s"
                                 % (args.csv, args.column, ", ".join(reader.fieldnames or [])))
            for row in reader:
                print("%s -> %s" % (row[args.column], amount_words(row[args.column])))
        return 0

    if not args.amount:
        parser.error("give at least one amount, or --csv")

    for text in args.amount:
        print(amount_words(text))
    return 0


if __name__ == "__main__":
    sys.exit(main())
