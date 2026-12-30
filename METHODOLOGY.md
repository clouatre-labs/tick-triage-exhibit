# Methodology

## Research question

What share of tick photos can clef-2 clear as "not a blacklegged tick" while missing almost no blacklegged ticks?

## Data

- Photos come from iNaturalist research-grade records published through [GBIF](https://www.gbif.org/), limited to CC0, CC BY and CC BY-SA. The third phase uses CC BY-NC and CC BY-NC-SA photos instead.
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

After the final test we registered a fine-tune round, [tuning/ablation-2026-12-29/protocol.md](tuning/ablation-2026-12-29/protocol.md), asking which request shape, crop resolution, question wording and model clear the most dog ticks at the same miss gate. The motivation is on the record: clef-2 tokenizes any image to at most 1,024 tokens (about one megapixel after downscaling), so the 9-tile zoom spends that budget on the tick; the first round never tested judging the full photo, a single-request grid, native-resolution crops, or the zoom answer's probability margin, and no clef model publishes image benchmarks, so model choice (clef-flash, clef-omni) is measured here rather than assumed. Discipline is unchanged: practice set only, the hidden set scored once for the finalist, and the frozen method and published final test stay untouched. The ablation kept the frozen method (full-photo judging cleared fewer dog ticks; non-overlapping 4-tile zooms lost a third; clef-flash and clef-omni lost badly on this task) and left one surprise: the full-photo arm cleared 62/75 dog ticks with no blacklegged wrongful clears at a third of the tokens.

## Phase B (2026-12)

The registered end-to-end comparison, [final-test-2/PROTOCOL.md](final-test-2/PROTOCOL.md), judged 339 fresh photos (200 dog ticks; 139 blacklegged, because every Canadian photographer had already been used) once per route. The two-stage arm missed its miss gate (3/139 blacklegged wrongful clears from glare, exact upper bound 6.2% vs the 5% limit); the frozen method held (1/139, upper 3.9%). Escalating unclear photos to Opus 5.6 added 21 dog-tick clears and zero blacklegged wrongful clears. Priced including a professional review of every unclear photo, the frozen-plus-Opus cascade is both the cheapest and the most accurate route at realistic review costs; the score-band escalation lever (Opus only between 0.20 and 0.60) is recorded for cheaper-review regimes. Zenodo versions follow the run, as before.

## Third phase: agreement (2026-12)

Three steps, each committed before it ran. First, an open detector framed the tick for clef-2 ([tuning/ablation-2026-12-29-c/](tuning/ablation-2026-12-29-c/results.md)); this did not bring clef-2 alone up to Opus, but two clef-2 methods turned out to miss different ticks. Second, a rule built on that, found after the fact, was checked on the phase B photos against criteria set in advance ([tuning/agreement-2026-12-29/](tuning/agreement-2026-12-29/results.md)). Third, after a 100-photo pilot, a registered test ran on 700 new photos ([final-test-3/PROTOCOL.md](final-test-3/PROTOCOL.md)). The first final test was not reused, because its saved answers already fixed the outcome. The unused openly licensed blacklegged photographers had run out, so all 700 photos are CC BY-NC or CC BY-NC-SA. See [final-test-3/RESULTS.md](final-test-3/RESULTS.md). The rule is close to Agreement-Based Cascading ([Kolawole et al., 2024](https://arxiv.org/abs/2407.02348)), with one model asked in two ways in place of several models.

## Final test

See [final-test/PROTOCOL.md](final-test/PROTOCOL.md). It was [published on Zenodo](https://doi.org/10.5281/zenodo.25733164) before any test photo was judged. See [final-test/RESULTS.md](final-test/RESULTS.md) for the outcome.

## Threats to validity

- Community identifications may be wrong, and some are AI-assisted.
- Public photos may have been in the model's training data.
- The two species appear in similar numbers here, unlike a real queue.
- Male blacklegged ticks and views from below are the riskiest cases.
