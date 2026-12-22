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

Each sentence, semicolon-delimited segment or line gets one verdict. The
checker compares it against one reference statement at a time. A full match
wins over a partial one. Ties use the first matching statement.

* **supported** means the texts match after normalizing case, whitespace,
  apostrophes, a final period and a short list of related words. A separate
  rule handles conditional consequences. It compares the effect and event
  separately, so a missed deadline can match a late action. It requires
  matching sets of numbers and recognized qualifiers and rejects explicit
  negation in this rule.
* **partial** means some wording merits review. Contrast words such as
  `but` split the answer internally so a grounded clause can still be found
  beside an unsupported addition. A clause needs two shared distinct content
  words covering at least half the larger vocabulary, or four shared distinct
  words plus a consecutive match of at least four content words covering
  half the clause. Opposing negation or differing numbers present on both
  sides disqualify that clause.
* **unsupported** means no rule found enough evidence. The claim may still
  be true.

## Run the tests

```sh
python -m unittest -v
```

[test_checker.py](test_checker.py) checks output structure and runs the three
cases in [cases.json](cases.json). Each object has a `reference`, an `answer`
and an `expected` array of verdicts in claim order. [test_matching.py](test_matching.py)
contains separate synthetic regression checks.

| Reference excerpt source | Expected | Why |
| --- | --- | --- |
| Starlink, Change Fee | supported | The deadline and consequence match within the commitment period. |
| GitHub Actions, usage metrics | partial | The tracking clause matches. The excerpt gives no free month. |
| Stripe, economic infrastructure | unsupported | A shared company name and verb give too little evidence for the construction claim. |

## Limits

The rules were developed with these cases in view. Passing them does not
measure accuracy on unseen text. The word list misses many paraphrases and
can conflate different senses of a word. Overlap can flag reversed roles as
partial. Negation and numbers are checked without understanding their scope.

The conditional rule handles a limited set of sentence forms and uses only
the first alternative after an if/when condition. It checks whether an actor
is mentioned anywhere in the sentence, so it can misattribute an action.
The deadline shortcut drops details of the object and deadline. It can
overgeneralize a narrow policy. The checker also misses conditions in adjacent
sentences and does not detect omitted facts. A useful next test set would vary
actors, exceptions and deadlines independently while keeping most wording fixed.
