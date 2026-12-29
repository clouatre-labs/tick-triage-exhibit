# Protocol: detector crop, phase C (exploratory tuning)

Written 2026-12-29 before any phase C judging call. The detector was first run on the 150 practice photos (no judging) and its crops viewed: 148 of 150 framed the tick; `032` boxed a printed letter and `093` was loose.

## Question

Does framing the tick with code, before clef-2 judges it, clear more dog ticks at the same miss gate than the fixed half-size tile, and does it reach Claude Opus 5.6 on the same photos?

## Motivation

- Practice and hidden failures of `wording` include ticks that are a speck in the tile and large ticks the tile cuts in half.
- Lowering the cutoff cannot close the gap: on the final test, 185 of 200 dog ticks cleared would cost 25 blacklegged misses.
- eTick's published pipeline detects and crops before classifying ([Insects 2025, 16(8), 813](https://www.mdpi.com/2075-4450/16/8/813)).

## Crop step (all arms)

`IDEA-Research/grounding-dino-tiny` (Apache-2.0) at revision `a2bb814dd30d776dcf7e30523b00659f4f141c71`, prompt `a tick.`, highest-scoring box, no training. Square crop 1.3 times the box's long side, clipped to the photo, long side resized to 1,024 px. No box means `p_clear` 0.

## Arms

| Slug | Judging step | Cutoff |
|---|---|---|
| `wording` | published baseline, stored answers | 0.60 |
| `autocrop` | the two `wording` questions, unchanged | 0.60 |
| `autocrop-narrow` | the three `combined` questions on the crop and its mirror, unchanged rule | 0.574 |
| `autocrop-fused` | mean log-odds of `autocrop` and `autocrop-narrow`, same calls | 0.60 |
| `autocrop-ref` | the `reference` questions and sheet, unchanged rule | 0.84 |

Questions and cutoffs are copied from the earlier methods, not refitted.

## Predictions

1. `autocrop` clears more dog ticks than `wording` (65 of 75 in the phase A rerun) with at most 1 miss.
2. `autocrop-fused` has the highest AUC.
3. Remaining failures are photos where the shield is not visible or the label is doubtful.

## Decision rule

Score each arm once with `tuning/score.py` on the practice set. The finalist has the highest score; ties go to fewer tokens. The finalist is then scored once on the hidden set. No question, crop or cutoff changes after the first judging call.

## Bar

Claude Opus 5.6 judges the hidden set once, with the phase B prompt and settings, on the crop the `wording` zoom step picks (the published Opus route) and on the finalist's crop. Spend cap $4.

## Limits

The hidden set already helped choose `wording`, so this result is a tuning result. A claim against Opus needs a separate pre-registered test.
