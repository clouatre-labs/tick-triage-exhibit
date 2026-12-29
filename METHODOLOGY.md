# Methodology

## Research question

What share of tick photos can clef-2 clear as "not a blacklegged tick" while missing almost no blacklegged ticks?

## Data

- Photos come from iNaturalist research-grade records published through [GBIF](https://www.gbif.org/), limited to CC0, CC BY and CC BY-SA.
- **Practice set:** 150 US photos, 75 per species, one per photographer and species.
- **Hidden set:** 135 US photos (67 blacklegged, 68 dog ticks). It started at 150; 15 were removed before tuning because their photographers also appear in the practice set.
- **Sealed:** Canadian photos, kept for the final test and first used there.
- An earlier pilot used 160 Canadian records collected through the iNaturalist API, before we saw that its robots.txt disallows automated access. We stopped using it. Those record numbers are in `tuning/early-pilot-observations.txt`, so the final test can exclude their photographers.

## Scoring rubric

A method that wrongly clears more than 2% of blacklegged ticks scores zero. Otherwise it earns up to 100 points, computed by `tuning/score.py`:

| Points | Measure |
|---|---|
| 60 | Share of dog ticks cleared |
| 20 | Ranking quality (AUC) |
| 10 | Same decision when the photo is mirrored |
| 10 | Few tokens (full marks at 5,000 or less, none at 20,000) |

## Tuning

Four AI agents (Claude Opus) each took one approach: question wording, combined small questions, image handling, or reference photos. They could use the practice set only, and were told not to look for the hidden set; their logs contain no mention of its folder. Each reported how many versions it tried, in `tuning/methods/*/report.json`. Each method was then scored once on the hidden set.

The wording method was chosen because the top methods were close and it was the simplest and cheapest of them. That choice used the hidden set, so only the final test can give an unbiased result.

## Second tuning round (2026-12)

After the final test we registered a fine-tune round, [tuning/ablation-2026-12-29/protocol.md](tuning/ablation-2026-12-29/protocol.md), asking which request shape, crop resolution, question wording and model clear the most dog ticks at the same miss gate. The motivation is on the record: clef-2 tokenizes any image to at most 1,024 tokens (about one megapixel after downscaling), so the 9-tile zoom spends that budget on the tick; the first round never tested judging the full photo, a single-request grid, native-resolution crops, or the zoom answer's probability margin, and no clef model publishes image benchmarks, so model choice (clef-flash, clef-omni) is measured here rather than assumed. Discipline is unchanged: practice set only, the hidden set scored once for the finalist, and the frozen method and published final test stay untouched.

## Final test

See [final-test/PROTOCOL.md](final-test/PROTOCOL.md). It was [published on Zenodo](https://doi.org/10.5281/zenodo.25733164) before any test photo was judged. See [final-test/RESULTS.md](final-test/RESULTS.md) for the outcome.

## Threats to validity

- Community identifications may be wrong, and some are AI-assisted.
- Public photos may have been in the model's training data.
- The two species are balanced here, unlike a real queue.
- Male blacklegged ticks and views from below are the riskiest cases.
