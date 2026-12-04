"""A small, deterministic reference-grounding checker.

This intentionally uses lexical overlap rather than an LLM: it is easy to run and
inspect but it cannot reliably understand paraphrases or entailment.
"""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path

WORD_RE = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "in", "is", "it", "of", "on", "or", "that", "the", "their", "this",
    "to", "was", "were", "with", "you", "your",
}
NEGATIONS = {"not", "no", "never", "cannot", "can't", "won't", "without"}


@dataclass
class ClaimVerdict:
    claim: str
    verdict: str
    evidence: str | None
    reason: str


def split_sentences(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|\n+", text.strip()) if part.strip()]


def tokens(text: str) -> set[str]:
    return {word for word in WORD_RE.findall(text.lower()) if word not in STOP_WORDS}


def has_negation(text: str) -> bool:
    return bool(set(WORD_RE.findall(text.lower())) & NEGATIONS)


def check(reference: str, answer: str, threshold: float = 0.6) -> list[ClaimVerdict]:
    """Classify each answer sentence using its best reference-sentence overlap.

    Scores are shared content words divided by the answer's content-word count.
    Exact coverage is supported; partial coverage is mixed; no overlap is
    unsupported. Opposite polarity on an otherwise well-matched sentence is
    reported as contradicted.
    """
    ref_sentences = split_sentences(reference)
    ref_data = [(sentence, tokens(sentence)) for sentence in ref_sentences]
    verdicts = []
    for claim in split_sentences(answer):
        claim_tokens = tokens(claim)
        if not claim_tokens:
            verdicts.append(ClaimVerdict(claim, "uncertain", None, "No content words to compare."))
            continue
        best_sentence, shared = None, set()
        for sentence, ref_tokens in ref_data:
            overlap = claim_tokens & ref_tokens
            if len(overlap) > len(shared):
                best_sentence, shared = sentence, overlap
        score = len(shared) / len(claim_tokens)
        if score == 1 and best_sentence:
            if has_negation(claim) != has_negation(best_sentence):
                verdict, reason = "contradicted", "Strong word overlap, but the reference and claim differ in negation."
            else:
                verdict, reason = "supported", "All claim content words appear in one reference sentence."
        elif score >= threshold and best_sentence:
            verdict, reason = "mixed", f"Some content is grounded ({len(shared)}/{len(claim_tokens)} words); the rest is unverified."
        elif shared and best_sentence:
            verdict, reason = "mixed", f"Only limited content is grounded ({len(shared)}/{len(claim_tokens)} words)."
        else:
            verdict, reason = "unsupported", "No content-word overlap with the reference."
        verdicts.append(ClaimVerdict(claim, verdict, best_sentence, reason))
    return verdicts


def main() -> None:
    parser = argparse.ArgumentParser(description="Check answer sentences against a reference document.")
    parser.add_argument("--reference", type=Path, required=True, help="Path to reference text")
    parser.add_argument("--answer", help="Answer text; if omitted, read stdin")
    parser.add_argument("--json", action="store_true", help="Print JSON")
    args = parser.parse_args()
    reference = args.reference.read_text(encoding="utf-8")
    if args.answer is None:
        import sys
        answer = sys.stdin.read()
    else:
        answer = args.answer
    results = check(reference, answer)
    if args.json:
        print(json.dumps([asdict(item) for item in results], indent=2))
    else:
        for item in results:
            print(f"[{item.verdict.upper()}] {item.claim}")
            print(f"  {item.reason}")
            if item.evidence:
                print(f"  Reference: {item.evidence}")


if __name__ == "__main__":
    main()
