# Scorer prompt: phase B

Score and validate phase B outputs independently of the runner: recompute
from `raw.jsonl` and `photos.csv`; trust nothing. No model calls.

1. Completeness: 400 photos, five route decisions each, all fields present;
   error records counted as "sent to a person" per protocol.
2. Recompute H1-H5 exactly as `PROTOCOL.md` defines them, with exact
   (Clopper-Pearson) 95% intervals for H1/H2; cross-check every number in
   `analysis.md` and `RESULTS.md`; report signed differences.
3. Route consistency: `twostage` decisions must equal fullphoto's wherever
   fullphoto cleared, and the frozen pipeline's wherever it escalated; every
   Opus-cleared photo must be unclear in its stage-1 route; Opus saw only
   unclear photos. Flag any violation.
4. Cost: recompute per-route tokens and USD from `steps.csv` and `raw.jsonl`
   (clef-2 $0.24/M input; Opus amounts as returned by OpenRouter); confirm
   the $10 cap was respected.
5. Leakage and discipline: no practice/hidden/final-test photographer in
   `photos.csv` (spot check 20 names against the older CSVs); seed 4211
   reproduces the selection; one pass per route (no repeated answers except
   recorded failed-call retries).
6. Hand-review: verify every wrongly cleared blacklegged tick and every
   frozen-vs-twostage disagreement is described in `RESULTS.md`.

Write `validation.md` with a CONFIRMED/DISCREPANCY verdict per section and
commit it: `git commit -S --signoff -m "docs(phase-b): validate results"`.
State plainly anything you cannot reproduce.
