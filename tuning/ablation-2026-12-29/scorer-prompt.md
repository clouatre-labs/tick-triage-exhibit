# Scorer prompt: clef ablation, phase A

Score and validate the phase A outputs produced under `runner-prompt.md`.
Independent of the runner: recompute, do not trust.

## Scoring

For each arm, from `tuning/methods/<slug>/predict.practice.json`:

1. Verify record counts: 150 practice photos, each with `p_clear`, `label`,
   `tokens`, `calls`; errors recorded per `protocol.md` rule.
2. Recompute the four rubric components at the arm's CUTOFF (0.60): cleared
   dog ticks of 75, missed blacklegged of 75 (gate: more than 1 fails the arm
   to zero), AUC by Mann-Whitney on practice pairs, mirror stability, and
   mean tokens against the 5,000-token full-marks budget; cross-check against
   `tuning/score.py` output.
3. Cost per photo: tokens x $0.24/M (clef-2, clef-flash), x $0.15/M
   (clef-omni), rounded as in `final-test/RESULTS.md`.

## Validation checks

- Cache discipline: arms 0, 6, 7, 8 share identical zoom request hashes; spot
  check that their zoom `calls` counts reflect cache hits rather than
  divergent request bodies.
- Guard rule: in `fullphoto`, list every photo that hit the 8,000 px / 8 MiB
  guard and confirm the guard is byte-identical for all of them.
- `tilemargin`: recompute the margin sweep from `report.json` margins; confirm
  the chosen m is the argmax of cleared-minus-missed trade on practice and
  report the margin distribution (min/median/p90).
- Labels: every prediction file's `label` matches `tuning/photos.csv` species.
- No hidden-set record appears anywhere in the outputs.

## Report

Write `tuning/ablation-2026-12-29/validation.md`: per-arm recomputed table
(signed differences vs `score.py`), the checks above, verdict on the finalist
per the protocol decision rule, and any discrepancy found. State plainly if
any number cannot be reproduced.
