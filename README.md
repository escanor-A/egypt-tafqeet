# egypt-tafqeet

Write an Egyptian pound amount in Arabic words, the line a cheque needs.

```bash
python tafqeet.py 1500.50
```

```
فقط ألف وخمسمائة جنيه وخمسون قرشاً لا غير
```

```bash
python tafqeet.py 25000 3000000 0.75
```

```
فقط خمسة وعشرون ألف جنيه لا غير
فقط ثلاثة ملايين جنيه لا غير
فقط خمسة وسبعون قرشاً لا غير
```

## The problem

A cheque in Egypt carries the amount twice: in digits, and in words. The bank reads the words. A wrong word, a missing "لا غير", or a plural where Arabic wants a singular gets the cheque returned, and the person writing it is the one who has to explain.

The hard part is that Arabic does not have one word for the pound. It changes the counted noun with the number, and the change follows the **last** number word, not the size of the amount:

| Amount | Words | Shape |
|---|---|---|
| 1 | جنيه واحد | singular, number after the noun |
| 2 | جنيهان | dual |
| 3 - 10 | ثلاثة جنيهات | plural |
| 11 - 99 | خمسة وعشرون جنيهاً | accusative singular |
| 100, 1500, 25000 | مائة جنيه / ألف وخمسمائة جنيه / خمسة وعشرون ألف جنيه | plain singular after a hundred or after ألف |

Two smaller rules the tool follows:

- A dual word drops its ن when another word follows it: مائتان but مائتا جنيه; ألفان but ألفا جنيه.
- The piastre takes the same four shapes: قرش واحد, قرشان, ثلاثة قروش, خمسون قرشاً.

## What it does

- Writes the amount in words, wrapped the way a cheque is written: `فقط ... لا غير`.
- Handles pounds and piastres, up to 999 billion, with exactly two decimals.
- Reads amounts typed with commas (`1,500.50`) or with Arabic-Indic digits (`١٥٠٠.٥٠`).
- Checks a whole CSV column of amounts for a batch of cheques or receipts.

## Where the rules come from

The shapes above are Arabic number–noun agreement (the counted noun, التمييز), and the cheque wording is the convention Egyptian cheque printers use. Two references, both read on 2026-12-25:

- `https://cheques-egypt.com/docs/printing/tafqeet`, the documentation of an Egyptian cheque-printing program. It lists four worked examples: `25000` → «فقط خمسة وعشرون ألف جنيه مصري لا غير», `1500.50` → «فقط ألف وخمسمائة جنيه مصري وخمسون قرشاً لا غير», `1500.05` → «فقط ألف وخمسمائة جنيه مصري وخمسة قروش لا غير», and `3000000` → «فقط ثلاثة ملايين جنيه مصري لا غير». All four come out of this tool identical, except that this tool does not insert the word «مصري» (it writes جنيه, and the currency is stated once in the README).
- `https://lenqra.com/tools/amount-in-words`, a tafqeet page, states the four shapes directly: «جنيه واحد، جنيهان، ثلاثة جنيهات، ثم جنيهاً من أحد عشر إلى تسعة وتسعين، ومفرداً بعد المئة والألف», which is the rule implemented here.

## What it does not do

- It only writes Egyptian pounds and piastres. No dollars, riyals or dinars.
- It does not check the words against the digits printed elsewhere on the cheque. It writes what you give it.
- It does not decide whether an amount is payable, or fill a cheque form.
- Amounts with more than two decimals, negative amounts and anything from a trillion up are refused with an error instead of being rounded silently.

## Files

- `tafqeet.py` - the tool, standard library only.
- `test_tafqeet.py` - 31 tests, no network.
- `example-cheques.csv` - four amounts to try the CSV mode.

## Run the tests

```bash
python -m unittest -q test_tafqeet
```
