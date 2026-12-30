# Third final test protocol: agreement, then Opus

Written before any photo in `photos.csv` was seen or judged by a model. It is frozen at the commit named in `PREREGISTRATION.txt`, pushed to GitHub before the run. A Zenodo version follows the run, as in phase B.

## Question

Can two clef-2 readings that must agree, with Claude Opus 5.6 called only on doubtful photos, match Opus on every photo at less than half its cost, while wrongly clearing almost no blacklegged ticks?

## Why this test

- Detector crops and new questions did not bring clef-2 alone up to Opus (`tuning/ablation-2026-12-29-c/results.md`).
- Agreement was found after the fact on 135 photos, then passed three criteria set in advance on 339 others (`tuning/agreement-2026-12-29/results.md`).
- The first final test's 400 photos cannot test it: their saved answers already fix the outcome.

## Photos

`photos.csv` lists 700 photos chosen by `select_photos.py` (seed 5303) from iNaturalist research-grade records on [GBIF](https://www.gbif.org/), 2010 to 2026.

| Species | Canada | United States | Total |
|---|---|---|---|
| Blacklegged tick (*Ixodes scapularis*) | 200 | 200 | 400 |
| American dog tick (*Dermacentor variabilis*) | 150 | 150 | 300 |

- One photo per photographer, and no photographer from any earlier set, by name.
- Only the first photo of a record is used.
- Every photo is CC BY-NC or CC BY-NC-SA. The unused openly licensed blacklegged photographers ran out in phase B. Both species use the same licences, so licence cannot hint at species. The project is non-commercial, and only links and credits are published, not photos.
- Nobody screened the photos for quality.

## Methods compared

| Method | Clears a photo when |
|---|---|
| **Route** (tested) | `wording` is at least 0.60 and `autocrop-ref` is at least 0.84; otherwise, if `wording` is at least 0.20, when Opus answers `dog_tick` |
| **Opus alone** (the bar) | Opus answers `dog_tick` |
| **Route without agreement** | `wording` is at least 0.60; otherwise, if `wording` is at least 0.20, when Opus answers `dog_tick` |

- `wording` and `autocrop-ref` are the committed `tuning/methods/*/predict.py`, unchanged.
- Opus 5.6 runs at `medium` effort through OpenRouter, with the phase B prompt, on the crop the `wording` zoom step picks. It judges each photo once, and that one answer serves every method. This tests Opus as a judge of that crop, not of the full photo.
- `autocrop-ref` runs on every photo so shared errors can be measured. The route is charged for it only when `wording` clears the photo, because it cannot change any other decision.

## Hypotheses

Tested in this order. Each is confirmatory only if those before it passed.

- **H1, safety:** blacklegged ticks wrongly cleared by the route. Passes if the upper end of the exact 95% interval is below 2.5%, half the earlier limit. That means at most 3 of 400.
- **H2, as useful as Opus:** dog ticks that Opus alone clears and the route does not. Passes if the upper end of the exact 95% interval is below 5%. That means at most 7 of 300.
- **H3, cost:** route cost per photo divided by the cost of Opus alone, including its zoom step. Passes if the upper end of the 95% bootstrap interval (10,000 resamples, seed 5303) is below 0.50.

## Expected results

From 206 blacklegged and 268 dog ticks in the hidden and phase B sets, the route wrongly cleared none and cleared 253 (94%). Shared errors between the two clef-2 methods make one or two wrongful clears in 400 likely.

Chance of passing H1 is 86% if the true rate of wrongful clears is 0.5%, and 43% if it is 1%. Chance of passing H2 is 91% if the route loses 1.5% of dog ticks Opus clears, and 32% if it loses 3%.

## Secondary results, not confirmatory

- The route against the route without agreement, by exact McNemar test on blacklegged ticks. `wording` wrongly cleared 3 of 406 blacklegged ticks in earlier sets, so this test will probably be too small to separate them.
- Each clef-2 method alone, agreement alone, and Opus alone.
- Spearman correlation of the two clef-2 scores on blacklegged ticks.
- Canada and the United States separately.

## Rules

- One run. Only failed calls are retried, never an answer we dislike. A photo with no usable answer goes to a person and is counted.
- If Opus fails on a photo, that photo counts as not cleared by every method that needed the answer.
- No photo is removed or replaced after registration. A photo that no longer downloads counts as sent to a person.
- Opus spending stops at $10. If that happens, the test is reported as incomplete.
- An AI agent views and describes every blacklegged tick wrongly cleared by any method and every dog tick Opus cleared and the route did not. Suspected wrong labels are reported, but the main result keeps the original labels.
- Any departure from this protocol is listed with the results.

## Checked beforehand

`check.jsonl` holds 6 practice photos, run once to confirm the scripts, answer format and cost.

A pilot on 100 separate photos passed its four go or no-go rules (`pilot/RESULTS.md`). The hypotheses, limits, methods and photo list were committed before the pilot (`394175e`) and did not change after it.

## Limits

- Labels are community identifications. They can be wrong, and some are AI-assisted.
- Public photos may have been in any model's training data.
- The detector and both clef-2 methods were tuned or chosen on US photos.
- The species mix is unlike a real queue, and rarer ticks are not covered.
- "Not blacklegged" does not mean safe: other ticks can carry other diseases.

## Commands

```bash
PYTHONPATH=tuning uv run --with torch==2.16.0 --with torchvision --with transformers==5.27.1 --with pillow python final-test-3/run.py
uv run python final-test-3/analyse.py
```
