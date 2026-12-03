# Grounded or not: a small grounding checker

Given a reference document and an AI answer, say which claims the document supports.

## Run
    python checker.py          # runs the 3 example cases
    python -m pytest -q        # tests
    python checker.py --ref policy.txt --answer answer.txt

## How it works
1. Split the answer into claims (sentences, then ", and" / ", but" / ";").
2. For each claim, find the reference sentence with the highest content-word overlap.
3. Check risky details against that sentence: numbers/dates/money, negation, and
   absolute words like "always".
4. Verdict: supported / partial / unsupported, with a reason.

## Where it gets it wrong
Word overlap can't understand meaning. Paraphrases with different vocabulary look
unsupported, and a claim reusing the reference's words with a changed relationship
("refunds exceed 30 days") can look supported.

## What I'd change with more time
Replace word overlap with sentence embeddings or an entailment model, keeping the
number/negation checks as a guard.
