# Results: detector crop, phase C

Run 2026-12-29 under `protocol.md` (commit `f990c78`). One pass per arm, zero errors. `check.py` recomputes the clef-2 and cascade figures from the saved answers.

## Practice set (75 dog, 75 blacklegged)

| Arm | Dog cleared | Blacklegged wrongly cleared | AUC | Tokens | Score |
|---|---|---|---|---|---|
| `wording` (published answers) | 64 | 0 | 0.987 | 4,270 | 90.4 |
| `autocrop` | 65 | 0 | 0.976 | 1,575 | 90.9 |
| `autocrop-narrow` | 65 | 1 | 0.987 | 2,813 | 91.3 |
| `autocrop-fused` | 65 | 0 | 0.987 | 4,388 | 91.1 |
| **`autocrop-ref`** (finalist) | 67 | 0 | 0.985 | 5,259 | 92.7 |

## Hidden set (68 dog, 67 blacklegged)

| Method | Dog cleared | Blacklegged wrongly cleared |
|---|---|---|
| `wording` (published answers) | 61 | 1 (`036`) |
| `autocrop-ref` | 62 | 1 (`030`) |
| Claude Opus 5.6, `wording` crop | 67 | 0 |
| Claude Opus 5.6, detector crop | 66 | 0 |

Exact McNemar on dog ticks: `autocrop-ref` against `wording` +5/-4 (p = 1.0); against Opus +0/-5 (p = 0.06). `wording` against Opus +0/-6 (p = 0.03).

## Reading

- **Prediction 1 failed.** The detector framed 148 of 150 practice ticks, yet `autocrop` cleared 65, the same as the phase A rerun of `wording`. Framing is not the bottleneck. The crop does match the tile's result with one clef-2 call and about a third of the tokens.
- **Prediction 2 failed.** `autocrop-fused` tied for the highest AUC and did not lead.
- **Prediction 3 held in part.** `064` and `079` show no readable shield. `033`, `016` and `113` show a pale shield that clef-2 reads inconsistently.
- **clef-2 alone does not reach Opus.** It cleared no hidden dog tick that Opus left.

## Post hoc: agreement, then Opus

Not registered, computed from saved answers. A photo is cleared when `wording` and `autocrop-ref` both clear it. Other photos go to Opus only if the `wording` score reaches a floor. The 0.20 floor was already recorded in `final-test-2/RESULTS.md`; the others are shown for comparison.

| Route on the hidden set | Dog cleared | Blacklegged wrongly cleared | Opus calls of 135 | Cost per photo |
|---|---|---|---|---|
| Opus on every photo | 67 | 0 | 135 | $0.0082 |
| `wording`, then Opus | 67 | 1 | 73 | $0.0050 |
| Agreement, then Opus, no floor | 67 | 0 | 78 | $0.0067 |
| **Agreement, then Opus, floor 0.20** | 67 | 0 | 31 | $0.0042 |
| Agreement, then Opus, floor 0.30 | 67 | 0 | 16 | $0.0033 |

The two clef-2 methods wrongly cleared different ticks, so agreement removed both misses. That rests on two photos and needs a registered test.

## Limits and spend

The hidden set also helped choose `wording`, and 67 blacklegged photos with no miss still allow a true miss rate of up to 5.4% (exact 95% interval). Opus spend was $2.23. No departures from the protocol.
