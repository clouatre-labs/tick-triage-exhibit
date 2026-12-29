# Protocol: clef ablation, phase A (fine-tune)

Written 2026-12-29 before any ablation call was made. Committed before running
(see `runner-prompt.md`). Phase B (pre-registered contest on fresh photos) will
be registered separately after a finalist emerges here.

## Question

Which request shape, image resolution, question wording and model get the most
dog ticks cleared at a fixed miss gate, per photo, with clef-family models,
and what does each documented-but-untested alternative actually cost or gain?

## Motivation (facts on record)

- clef-2 tokenizes any image to at most 1,024 tokens (~1 MP after downscale;
  [model doc](https://developers.cloudflare.com/workers-ai/models/clef-2/)).
  The 9-tile zoom exists to spend that budget on the tick, not the background.
- The imaging tuning report measured ~9% zoom body-cut failures and ~17%
  small-tick-in-crop on the practice set, and lists "crop plus whole photo",
  "single image with labelled grid" and "native-resolution final crop" as
  explicitly untested.
- No clef-family model publishes image-accuracy benchmarks; Cloudflare
  disclaims multimodal evals on the clef-2 model card. Model choice
  (clef-flash at 6.3x lower price; clef-omni multimodal) must be measured.
- The zoom tile answer returns a 9-option probability distribution that the
  chosen method reads as argmax only; the distribution is otherwise unused.

## Data

Practice set only: 150 US photos from `tuning/photos.csv` (`set == practice`),
75 blacklegged / 75 dog, one per photographer and species. The hidden set is
not touched in phase A except for one single scoring run of the chosen
finalist at the end. No photo is added, removed or replaced.

## Arms

All arms use CUTOFF = 0.60 on `p_clear` for comparability with the chosen
wording method, and the same two judging questions (`pale_detail`, `stage`)
with their committed criteria unless stated. `p_clear` is computed exactly as
in `tuning/methods/wording/predict.py` (mean of `pale_detail.noul` and the
summed `dog_*` option probabilities).

| # | Slug | Requests per photo | Change under test |
|---|---|---|---|
| 0 | `wording` (baseline rerun) | zoom + judge (2) | none; anchor for comparison, cache shared with arms 6 and 7 |
| 1 | `fullphoto` | 1 | no zoom; full photo, guard-encode to <= 8,000 px longest side only if the original exceeds 8 MiB or 24 MP (mechanical cap, logged per photo) |
| 2 | `gridphoto` | 1 | no zoom; full photo pre-encoded to <= 1,024 px longest side with a drawn 3x3 grid, tile question over the 9 cells, then judging questions in the same request |
| 3 | `zoom4` | 2 | 2x2 quarter tiles (700 px) instead of 3x3 half-size tiles |
| 4 | `zoom4-flash` | 2 | arm 3 sent to clef-flash (4-image cap respected; $0.038/M) |
| 5 | `zoom4-omni` | 2 | arm 3 shape sent to clef-omni via the REST API directly (hwo excludes omni per its SPEC; 4-image cap; images 64-1,024 tokens each) |
| 6 | `nativeres` | zoom + judge (2) | judge crop kept at native resolution instead of resized to 768 px; zoom request identical to arm 0 (cache shared) |
| 7 | `wording-male` | zoom + judge (2) | judging criteria extended: male dog tick fine pale lines over the whole back, and underside views, named in `pale_detail.criteria.false`; zoom identical to arm 0 (cache shared) |
| 8 | `tilemargin` | zoom + judge (2) | decisions additionally gated on the zoom tile margin (top option minus runner-up probability); zoom identical to arm 0 (cache shared) |

Arm 8 rule: cleared iff `p_clear >= 0.60` and tile margin >= m. The margin m
is chosen post hoc on the practice set by sweeping m in {0.05, 0.10, ..., 0.50}
over the same calls; this sweep requires no additional model calls and its
post-hoc nature is recorded. The raw margin distribution (all 150 zoom calls)
is exported in the arm's `report.json` for hwo margin calibration.

## Predictions (registered before running)

1. `fullphoto` clears fewer dog ticks than the baseline (small-tick loss from
   the ~1 MP downscale). Falsification: it clears >= baseline; zoom would then
   be unjustified cost.
2. `gridphoto` lands between `fullphoto` and `zoom4`.
3. `zoom4` is within ~3 dog ticks of baseline.
4. `zoom4-flash` clears meaningfully fewer dog ticks than baseline (its only
   image-adjacent benchmark hint trails clef-2).
5. `nativeres` is >= baseline on cleared dog ticks.
6. `wording-male` gains dog ticks but must not raise the maximum blacklegged
   `p_clear` above 0.60 (the reference round measured a BL outlier of 0.83 for
   species-named wording variants).
7. `tilemargin` trades a small number of cleared dog ticks for a reduced miss
   count at some margin m.

## Decision rule

Score every arm with `tuning/score.py` on the practice set (rubric: 60
cleared, 20 AUC, 10 mirror stability, 10 token budget; zero if more than 2% of
blacklegged photos are cleared, i.e. more than 1 of 75). The finalist is the
arm with the highest practice score; ties break by fewer tokens, then by fewer
requests per photo. The finalist is then scored once on the hidden set. If the
finalist's hidden run violates the 2% gate, the baseline wording method stays
the frozen method and phase B proceeds without it. This protocol does not
change the frozen method or the published final test.

## Rules

- One scoring pass per arm on practice; only failed calls are retried.
- Failed call on a photo: the photo is scored as not cleared and counted as an
  error in that arm's `report.json`; it is never dropped.
- No cutoff, question or arm is changed after the first practice call. The
  arm-8 margin sweep and the finalist selection are the only post-hoc steps.
- The hidden set is used exactly once, for the finalist.
- clef-omni calls go through a documented REST call in the arm's `predict.py`,
  visibly labelled; no hwo change is made in this phase.
- Estimated cost of the whole phase: under $5 (about 2,400 calls).

## Deliverables

- Per arm: `tuning/methods/<slug>/predict.py`, `predict.practice.json`,
  `report.json` (variants tried, errors, tokens, arm-8 margins).
- `tuning/ablation-2026-12-29/results.md`: score table, finalist, margin
  distribution summary, model-choice verdict, cost per arm.
- hwo deliverable: tile-margin distribution summary plus the doc-fact note
  (image-order/abstention guidance is third-party, not Cloudflare's), filed as
  an hwo issue after the phase closes.
