"""Grounding checker: which claims in an AI answer does a reference document support?

Usage:
    python checker.py                              # runs the bundled examples
    python checker.py --ref policy.txt --answer answer.txt
"""
import argparse
import json
import re
import sys

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "of", "to", "in",
    "on", "for", "and", "or", "with", "at", "by", "that", "this", "it", "its",
    "you", "your", "we", "our", "can", "will", "may", "as", "from", "if", "any",
    "do", "does", "have", "has", "within", "over",
}
NEGATIONS = {"not", "no", "never", "cannot", "without", "n't"}
ABSOLUTES = {"always", "all", "every", "any", "guaranteed", "unlimited", "only"}
NUMBER = re.compile(r"\$?\d[\d,]*(?:\.\d+)?%?")


def split_claims(answer: str) -> list[str]:
    """Split into sentences, then split sentences joined by ', and' / ', but' / ';'."""
    sentences = re.split(r"(?<=[.!?])\s+", answer.strip())
    claims = []
    for s in sentences:
        for part in re.split(r",\s+(?:and|but)\s+|;\s+", s):
            part = part.strip(" .!?")
            if part:
                claims.append(part)
    return claims


def _stem(word: str) -> str:
    for suffix in ("ing", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def tokens(text: str) -> set[str]:
    """Lowercased content words, lightly stemmed, with stopwords and numbers removed."""
    text = NUMBER.sub(" ", text.lower().replace("n't", " not"))
    words = re.findall(r"[a-z]+", text)
    return {_stem(w) for w in words if w not in STOPWORDS}


def key_facts(text: str) -> set[str]:
    """Numbers, dates, money, percentages: the details answers most often get wrong."""
    return {m.replace(",", "") for m in NUMBER.findall(text)}


def _words(text: str) -> set[str]:
    return set(re.findall(r"[a-z']+", text.lower().replace("n't", " not")))


def check(reference: str, answer: str) -> list[dict]:
    ref_sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", reference) if s.strip()]
    ref_tokens = [tokens(s) for s in ref_sentences]
    results = []

    for claim in split_claims(answer):
        c_tokens = tokens(claim)
        if not c_tokens:
            continue

        # 1. Find the reference sentence that overlaps the claim the most.
        scores = [len(c_tokens & r) / len(c_tokens) for r in ref_tokens]
        best = max(range(len(scores)), key=scores.__getitem__) if scores else None
        score = scores[best] if best is not None else 0.0
        evidence = ref_sentences[best] if best is not None else ""

        # 2. Check the risky details against that evidence.
        missing_facts = key_facts(claim) - key_facts(evidence)
        negation_flip = bool(_words(claim) & NEGATIONS) != bool(_words(evidence) & NEGATIONS)
        unbacked_absolutes = (_words(claim) & ABSOLUTES) - _words(evidence)

        # 3. Decide the verdict.
        if score < 0.5:
            verdict, reason = "unsupported", "no reference sentence covers this claim"
        elif missing_facts:
            verdict, reason = "unsupported", f"details not in reference: {sorted(missing_facts)}"
        elif negation_flip:
            verdict, reason = "unsupported", "claim and reference disagree on negation"
        elif unbacked_absolutes:
            verdict, reason = "partial", f"overstated: {sorted(unbacked_absolutes)}"
        elif score >= 0.7:
            verdict, reason = "supported", "matches reference"
        else:
            verdict, reason = "partial", "only partly covered by the reference"

        results.append({
            "claim": claim,
            "verdict": verdict,
            "reason": reason,
            "evidence": evidence if verdict != "unsupported" or score >= 0.5 else None,
            "score": round(score, 2),
        })
    return results


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--ref")
    p.add_argument("--answer")
    args = p.parse_args()

    if args.ref and args.answer:
        cases = [{"name": "input", "reference": open(args.ref).read(), "answer": open(args.answer).read()}]
    else:
        with open("examples/cases.json") as f:
            cases = json.load(f)

    for case in cases:
        print(f"\n== {case['name']} ==")
        for r in check(case["reference"], case["answer"]):
            print(f"[{r['verdict'].upper():11}] {r['claim']}\n              -> {r['reason']}")


if __name__ == "__main__":
    sys.exit(main())
