# Final test protocol

Written before any test photo was judged by a model. It is frozen once its DOI is in `PREREGISTRATION.txt`.

## Question

What share of tick photos can clef-2 clear as "not a blacklegged tick" while missing almost no blacklegged ticks?

## Photos

`photos.csv` lists 400 photos, chosen by `select_photos.py` (seed 2649) from iNaturalist research-grade records on [GBIF](https://www.gbif.org/) on 2026-12-28.

| Species | Canada | United States | Total |
|---|---|---|---|
| Blacklegged tick (*Ixodes scapularis*) | 84 | 116 | 200 |
| American dog tick (*Dermacentor variabilis*) | 73 | 127 | 200 |

- One photo per photographer, and no photographer appears twice.
- Only the first photo of a record is used, and only if it is CC0, CC BY or CC BY-SA.
- All available Canadian photographers are included; US photos from 2023 to 2026 fill the rest.
- Photographers in the practice and hidden sets are excluded by name. So are those of the early pilot, for 159 of its 160 records; one record could not be matched.
- Nobody screened the photos for quality.

## Methods compared

Each photo is judged once by each method. A photo is cleared or goes to a person.

| Method | Clears a photo when |
|---|---|
| **Tuned clef-2** (`tuning/methods/wording`) | score is 0.60 or more |
| **Untuned clef-2** (`tuning/methods/start`) | score is 0.75 or more |
| **Claude Opus 5.6**, `medium` effort, through OpenRouter | it answers `dog_tick` |

Opus gets the crop chosen by clef-2's zoom step and the same written descriptions. This compares the two as judges of one image; it does not test Opus on the full photo. The descriptions were tuned for clef-2, not for Opus. Agents running Claude Opus helped write them.

## Measures

- **H1, primary:** blacklegged ticks wrongly cleared by tuned clef-2. It passes if the upper end of the exact 95% interval is below 5%, which means at most 3 of 200.
- **H2:** dog ticks cleared by tuned clef-2. It passes if the lower end of the exact 95% interval is above 50%.
- **H3:** tuned against untuned clef-2 on the same photos, by exact McNemar test per species.
- **Secondary:** tuned clef-2 against Opus, same test, plus measured tokens and cost per photo.

Everything is reported for all photos, Canada alone and US alone. Only H1 is confirmatory; the other p-values are not corrected for multiple tests.

## Rules

- One run. Only failed calls are retried, never an answer we dislike. A photo with no usable answer goes to a person and is counted.
- No photo is removed or replaced after registration. A photo that no longer downloads counts as sent to a person.
- Opus spending stops at $10. If that happens, the Opus comparison is reported as incomplete.
- Every wrongly cleared blacklegged tick and every disagreement is looked at by hand and described. Suspected wrong labels are reported, but the main result keeps the original labels.
- Any departure from this protocol is listed with the results.

## Checked beforehand

`check.jsonl` holds 20 practice photos, run once to confirm the answer format and cost. Opus averaged $0.0070 per photo, or about $2.80 for 400. Nothing was changed afterwards.

## Limits

- Labels are community identifications. They can be wrong, and some are AI-assisted.
- Public photos may have been in either model's training data.
- The species are balanced here, unlike a real queue, and rarer ticks are not covered.
- "Not blacklegged" does not mean safe: other ticks can carry other diseases.

## Commands

```bash
uv run --with pillow python final-test/run.py
uv run python final-test/analyse.py
```
