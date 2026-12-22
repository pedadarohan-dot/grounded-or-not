# Grounded or not

Compare an answer with a reference, one statement at a time. This is a lexical
screening tool. It uses Python 3.9+ and the standard library.

## Run

Replace both quoted placeholders with your own text.

```sh
python checker.py "<reference text>" "<answer text>"
```

The CLI prints a JSON array in answer order. Each item contains the original
`claim`, its `verdict`, and the matching reference statement as `evidence`
(`null` if unsupported). In Python, call `checker.check(reference, answer)`.

## How it decides

Both inputs split at semicolons, newlines, and sentence punctuation followed
by whitespace. The checker compares each claim with individual statements so
words from unrelated parts of the reference cannot add up to a match.

* **supported** requires a complete statement match after normalizing case,
  whitespace, curly apostrophes and a final period.
* **partial** flags a possible match for review. Remove common words and count
  distinct shared terms. Require at least two and at least half the size of
  the larger term set. Keep the highest score, breaking ties by reference order.
  Skip candidates if only one side has an explicit negation or both contain
  numbers but their sets of numeric tokens differ.
* **unsupported** means neither rule found a match. It does not establish falsity.

## Tests and cases

Run `python -m unittest -v` from this directory. Two structural tests check
empty input, ordering, repeatability and evidence. The case test **skips**
while [cases.json](cases.json) is empty.

Replace `[]` with a JSON array of three original objects. Each needs these fields.

| Field | Type | Meaning |
| --- | --- | --- |
| `reference` | nonempty string | Source text |
| `answer` | nonempty string | Text to check |
| `expected` | array of strings | One verdict per claim in answer order |

Cover `supported`, `partial` and `unsupported` across the three cases. Choose
expected labels independently before running the checker. The test compares
the entire ordered list, so extra or missing claims also fail.

## Limits

Paraphrases can be missed. Shared vocabulary can hide reversed roles or
different units. The number check ignores signs and currency. Negation is
detected by word presence without considering its scope. A compound sentence
can contain several facts, and an adjacent sentence may impose a condition
that the checker misses. It does not detect omissions.

The overlap threshold is a heuristic. A useful next step would be to measure
false matches and misses on independently labeled cases before changing it.
