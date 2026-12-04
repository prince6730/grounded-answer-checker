# Grounded or not

A tiny, deterministic checker that compares each sentence in an AI answer with a reference policy. It labels claims **supported**, **mixed**, **unsupported**, or **contradicted**, and shows the closest reference sentence as evidence.

## Run

Requires Python 3.10+ and no external packages.

```powershell
python examples.py
python -m unittest -v
python grounded_checker.py --reference reference.txt --answer "Customers may request a refund within 30 days of purchase."
```

For JSON output, add `--json`. You can also omit `--answer` and pipe an answer on standard input.

## How it works

The checker splits text into sentences, removes common function words, and finds the reference sentence with the most shared words. Full content-word coverage is labeled supported. Partial overlap is mixed, and zero overlap is unsupported. A full overlap with different negation is labeled contradicted. These rules make the result explainable and repeatable.

## Limits and next step

This is a lexical baseline, not a semantic entailment system. It may miss valid paraphrases, and shared words can create false support. Negation detection is intentionally basic and can miss scope (for example, “not only”). With more time, I would add a small set of policy-specific checks and evaluate against human-labeled paraphrases and tricky negation cases.
