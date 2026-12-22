"""A conservative, lexical claim checker. Run with REFERENCE and ANSWER arguments."""

import argparse
import json
import re


STOP_WORDS = set(
    "a an the is are was were be been being to of in on at for and or it its "
    "this that with by from as can may will should must".split()
)


def statements(text):
    """Split on sentence boundaries, semicolons and newlines."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|[;\n]+", text) if part.strip()]


def tokens(text):
    return re.findall(r"\d+(?:\.\d+)?|[^\W\d_]+(?:'[^\W\d_]+)?", text.lower().replace("’", "'"))


def normalized(text):
    return " ".join(text.lower().replace("’", "'").split()).removesuffix(".")


def negated(words):
    return any(w in {"no", "not", "never", "cannot"} or w.endswith("n't") for w in words)


def conflicts(left, right):
    """Treat mismatched explicit negation or numbers as unsafe matches."""
    if negated(left) != negated(right):
        return True
    left_numbers = {word for word in left if word[0].isdigit()}
    right_numbers = {word for word in right if word[0].isdigit()}
    return bool(left_numbers and right_numbers and left_numbers != right_numbers)


def check(reference, answer):
    """Return one verdict and its best matching reference statement per answer claim."""
    references = [(statement, tokens(statement)) for statement in statements(reference)]
    results = []
    for claim in statements(answer):
        claim_tokens = tokens(claim)
        verdict, evidence = "unsupported", None
        if claim_tokens:
            for statement, reference_tokens in references:
                if normalized(claim) == normalized(statement):
                    verdict, evidence = "supported", statement
                    break
            else:
                claim_terms = set(claim_tokens) - STOP_WORDS
                best_score = 0
                for statement, reference_tokens in references:
                    if conflicts(claim_tokens, reference_tokens):
                        continue
                    reference_terms = set(reference_tokens) - STOP_WORDS
                    shared = claim_terms & reference_terms
                    score = len(shared) / max(len(claim_terms), len(reference_terms), 1)
                    if len(shared) >= 2 and score >= 0.5 and score > best_score:
                        best_score = score
                        verdict, evidence = "partial", statement
        results.append({"claim": claim, "verdict": verdict, "evidence": evidence})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", help="Reference text")
    parser.add_argument("answer", help="Answer to check")
    args = parser.parse_args()
    print(json.dumps(check(args.reference, args.answer), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
