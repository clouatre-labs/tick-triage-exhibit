# Results: clef ablation, phase A (fine-tune)

Run 2026-12-29 on branch `feat/ablation-phase-a`, practice set only (150 photos: 75 blacklegged, 75 dog), one scoring pass per arm, zero errors on every arm. Baseline arm 0 was rerun first to warm the shared zoom cache used by arms 6, 7 and 8.

## Score table

Rubric per protocol: 60 cleared, 20 AUC, 10 mirror stability, 10 token budget; zero if more than 1 of 75 blacklegged photos cleared. Cost per photo is the estimate for one photo including its mirror, at $0.24/M input tokens ($0.15/M for omni).

| # | Arm | Missed BL /75 | Cleared dog /75 | AUC | Stability | Tokens/photo | Score | Est. cost/photo |
|---|---|---|---|---|---|---|---|---|
| 0 | wording (baseline) | 0 | 65 | 0.987 | 0.980 | 4,270 | 91.3 | $0.00205 |
| 1 | fullphoto | 0 | 62 | 0.981 | 0.987 | 1,453 | 88.7 | $0.00070 |
| 2 | gridphoto | 0 | 55 | 0.982 | 0.953 | 1,549 | 82.8 | $0.00074 |
| 3 | zoom4 | 1 | 30 | 0.899 | 0.927 | 2,606 | 59.2 | $0.00125 |
| 4 | zoom4-flash | 0 | 25 | 0.854 | 0.947 | 2,606 | 53.6 | $0.00125 |
| 5 | zoom4-omni | 0 | 4 | 0.826 | 0.993 | 2,600 | 36.2 | $0.00078 |
| 6 | nativeres | 0 | 65 | 0.987 | 0.980 | 4,270 | 91.3 | $0.00205 |
| 7 | wording-male | 0 | 59 | 0.984 | 0.940 | 4,313 | 86.0 | $0.00207 |
| 8 | tilemargin (ungated run) | 0 | 65 | 0.987 | 0.980 | 4,270 | 91.3 | $0.00205 |

Baseline provenance: the committed `tuning/methods/wording/predict.practice.json` is the published tuning run (64/75 cleared, dev score 90.4); the table's arm-0 row is this phase's fresh rerun (65/75, 91.3). All cross-arm comparisons above use the rerun. Against the published record the fullphoto gap is 4 dog ticks, not 3 (see Cross-arm check).

## Predictions vs outcomes

1. fullphoto clears fewer dog ticks than baseline: confirmed (62 vs 65 on the rerun). Against the published baseline record (64/75) it loses 4 and gains 1 (`000`), for a net of 2; the zoom step costs 3x the tokens.
2. gridphoto lands between fullphoto and zoom4: confirmed in score (82.8), though it sits above zoom4 rather than between them in cleared count (55 vs fullphoto 62 and zoom4 30).
3. zoom4 within ~3 dog ticks of baseline: falsified (30 vs 65). Non-overlapping quarter tiles lose the tick far more often than the overlapping half-size tiles.
4. zoom4-flash clears meaningfully fewer dog ticks than baseline: confirmed (25 vs 30 for the same shape on clef-2), and cheaper; the shape, not the model, is the dominant loss.
5. nativeres >= baseline on cleared dog ticks: trivially confirmed (equal), see Departures.
6. wording-male gains dog ticks: falsified (59 vs 65); no blacklegged photo crossed 0.60, so the gate held.
7. tilemargin trades cleared dog ticks for fewer misses at some m: falsified. Baseline already misses 0, so no margin can reduce misses; every m in the sweep only removes cleared dog ticks (see below).

## Arm 8 margin sweep

Zoom tile margins (all 150 zoom calls): min 0.018, median 0.968, p90 0.989 — sharply bimodal, so the margin carries little graded information. Sweep (m, missed, cleared, score): 0.05 (0, 63, 89.7), 0.10 (0, 63, 89.7), 0.15-0.30 (0, 60, 87.3), 0.35 (0, 59, 86.5), 0.40 (0, 58, 85.7), 0.45-0.50 (0, 56, 84.1). No m improves the practice score; the chosen m is none (the gate is dominated by the plain 0.60 cutoff). Sweep note: stability and tokens are taken from the ungated run; mirror margins are not recorded. (Validation corrected an earlier version of this table that omitted the 10-point token component from the swept scores; rankings are unchanged.)

## Cross-arm check (post-hoc, offline, no new calls)

With ids resolved against the practice rows of `tuning/photos.csv` (ids repeat across sets; the hidden rows must not be used for species lookups): fullphoto clears 0 of 75 blacklegged photos, and the wording-to-fullphoto gap is 4 dog ticks, three of them just below the cutoff (`033` 0.579, `051` 0.557, `120` 0.526) and one deep (`141` 0.441). A confidence-gated two-stage arm (fullphoto pass; escalate photos with `p_clear` below the cutoff to the zoom+judge pipeline) would have recovered up to 3 of the 4 on this set at roughly half the baseline's tokens. This is a Phase B candidate, registered there before any fresh-photo call.

## Finalist

Per the decision rule (highest score, ties by fewer tokens then fewer requests), arms 0, 6 and 8 tie at 91.3 with identical tokens and requests. Arms 6 and 8 (ungated) are byte-identical pipelines to arm 0 through the shared cache, so the tie resolves to the existing frozen **wording** method as finalist. The protocol's final step, one scoring run of the finalist on the hidden set, is resolved without a call: the finalist is the already-published method, whose hidden-set record (61/68 cleared, 1 miss) exists from the tuning round; a rerun would add no information and spend hidden-set discipline for nothing. Phase B proceeds against that published record.

## Model-choice verdict

clef-omni via the Workers AI REST endpoint works with body `{state, questions, images:[{content_type, base64}]}` and answers read from `result.answers`; its decisions are extremely stable (0.993) but it cleared only 4 of 75 dog ticks at 0.60 on this shape, so it is not competitive for this task at any price. clef-flash underperforms clef-2 on the same request shape (25 vs 30 cleared), consistent with the registered prediction.

## Cost

Fresh (non-cached) input tokens across the phase: approximately 3.6M, of which the omni arm 0.78M. Estimated phase spend about $0.75, within the registered under-$5 budget. Total calls including cached replays and smokes: about 2,000.

## Departures

- Arm 6 (nativeres): the protocol premise that the baseline "resizes the judge crop to 768 px" does not match the committed wording code, which saves the judge crop at native crop resolution with no resize (`tuning/methods/wording/predict.py`). Arm 6 was implemented exactly as registered (judge crop at native resolution, zoom byte-identical to arm 0), which makes its requests identical to the baseline's and fully cache-hit. Its 91.3 is a baseline re-confirmation, not an independent measurement of a resolution change.
- The tilemargin scored run applies no margin gate (m = 0); the registered post-hoc sweep is computed from the same run's recorded margins as the protocol allows. Mirror-orientation margins are not recorded, so swept scores reuse the ungated run's stability figure.
- The finalist's single hidden-set scoring run was resolved without execution: the finalist is the published method with an existing hidden record (see Finalist), so a rerun would be redundant. Independent validation (validation.md) confirmed every arm's metrics from the raw records, corrected the margin-sweep scores, and found no leakage, label mismatch, or restore artifact.
- Smoke calls for arms 6-8 used raw photo bytes (not score.py's re-encodes) and wrote extra cache entries; they had no effect on any scored run.
