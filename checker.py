"""Compare answer statements with reference text using local lexical rules."""

import argparse
from difflib import SequenceMatcher
import json
import re


STOP_WORDS = set(
    "a an the is are was were be been being to of in on at for and or it its "
    "this that with by from as can may will should must you your".split()
)
# Small vocabulary of related event forms, not a general synonym dictionary.
ALIASES = {
    "payment": "pay", "submission": "submit", "delivery": "deliver",
    "renewal": "renew", "registration": "register", "cancellation": "cancel",
    "overdue": "late", "purchase": "buy", "purchases": "buys",
}
CAUSE = {"trigger", "triggers", "cause", "causes", "incur", "incurs", "activate", "activates"}
EFFECT = {"applied", "imposed", "charged", "activated", "assessed"}
QUALIFIERS = set(
    "may might could can sometimes usually always never only unless except "
    "must should optional required before after until within during".split()
)


def statements(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|[;\n]+", text) if s.strip()]


def normalized(text):
    return " ".join(text.lower().replace("’", "'").split()).removesuffix(".")


def tokens(text):
    return re.findall(r"[+-]?\d+(?:\.\d+)?%?|[^\W\d_]+(?:'[^\W\d_]+)?", normalized(text))


def negated(words):
    return any(w in {"no", "not", "never", "cannot"} or w.endswith("n't") for w in words)


def numbers(words):
    return {w for w in words if re.search(r"\d", w)}


def canonical(text):
    """Preserve order, punctuation and qualifiers when replacing related words."""
    return re.sub(r"\w+", lambda m: ALIASES.get(m[0], m[0]), normalized(text))


def event_terms(words):
    """Keep timing constraints and reduce a missed deadline to a late action."""
    terms = set(words) - STOP_WORDS
    for i, word in enumerate(words[:-2]):
        if word in {"fail", "fails", "failed"} and words[i + 1] == "to":
            tail = words[i + 3:]
            if "by" in tail and {"deadline", "due"} & set(tail[tail.index("by") + 1:]):
                return (set(words[:i]) - STOP_WORDS) | {"late", words[i + 2]}
    return terms


def conditional_match(source, claim):
    """Compare effect and condition independently, keeping the first alternative."""
    split = next((i for i, w in enumerate(source) if w in {"if", "when"}), None)
    cause = next((i for i, w in enumerate(claim) if w in CAUSE), None)
    if not split or cause is None:
        return False
    result, condition = source[:split], source[split + 1:]
    if not EFFECT.intersection(result) or negated(source) or negated(claim):
        return False
    if QUALIFIERS.intersection(source) != QUALIFIERS.intersection(claim):
        return False
    if numbers(source) != numbers(claim):
        return False
    if "or" in condition:
        condition = condition[:condition.index("or")]
    # Accept both "event causes effect" and "actor triggers effect for event".
    before, after = claim[:cause], claim[cause + 1:]
    if "for" in after:
        if not (set(before) - STOP_WORDS) <= set(source):
            return False
        boundary = after.index("for")
        before, after = after[boundary + 1:], after[:boundary]
    effect = set(result) - STOP_WORDS - EFFECT - {"also"}
    event = event_terms(condition)
    return (bool(effect) and len(event) >= 2 and effect == set(after) - STOP_WORDS
            and event == event_terms(before))


def overlaps(source, clause):
    left = [w for w in source if w not in STOP_WORDS]
    right = [w for w in clause if w not in STOP_WORDS]
    shared = set(left) & set(right)
    if len(shared) >= 2 and 2 * len(shared) >= max(len(set(left)), len(set(right))):
        return True
    # A short clause can be embedded in a much longer source statement.
    match = SequenceMatcher(None, left, right, autojunk=False).find_longest_match()
    return len(shared) >= 4 and match.size >= 4 and 2 * match.size >= len(right)


def compare(statement, claim):
    if canonical(statement) == canonical(claim):
        return "supported"
    source = tokens(canonical(statement))
    answer = tokens(canonical(claim))
    if conditional_match(source, answer):
        return "supported"
    for clause in re.split(r"\b(?:but|however|yet|although|whereas)\b", claim, flags=re.I):
        words = tokens(canonical(clause))
        if negated(source) != negated(words):
            continue
        if numbers(source) and numbers(words) and numbers(source) != numbers(words):
            continue
        if overlaps(source, words):
            return "partial"
    return "unsupported"


def check(reference, answer):
    """Return one verdict per statement. Full support takes priority."""
    references = statements(reference)
    results = []
    for claim in statements(answer):
        verdict, evidence = "unsupported", None
        for statement in references:
            match = compare(statement, claim)
            if match == "supported":
                verdict, evidence = match, statement
                break
            if match == "partial" and evidence is None:
                verdict, evidence = match, statement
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
