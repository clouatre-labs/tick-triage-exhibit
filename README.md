<div align="center">

# Tick Photo Triage Exhibit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25733399.svg)](https://doi.org/10.5281/zenodo.25733399)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

</div>

Can an untrained, low-cost decision model clear tick photos that do not show a blacklegged tick, and send the rest to a person? **Outcome: in a pre-registered test on 400 photos, clef-2 cleared 159 of 200 American dog ticks and wrongly cleared 1 of 200 blacklegged ticks, for about $0.001 per photo. Claude Opus 5.6 cleared 190 and wrongly cleared none, for about $0.008. A second pre-registered run on 339 fresh photos then showed the deployed end-to-end route: clef-2 first, with Opus 5.6 escalating on unclear photos, clears 188 of 200 dog ticks with the same single blacklegged wrongful clear, at $0.0047 per photo.**

> [!WARNING]
> This is a research exhibit, not a diagnostic tool. "Cleared" means "not a blacklegged tick", never "safe": other ticks can carry other diseases. To have a tick identified in Canada, use [eTick.ca](https://www.etick.ca/).

## Status

The final test is complete: [results](final-test/RESULTS.md), [protocol](final-test/PROTOCOL.md) and [pre-registration](https://doi.org/10.5281/zenodo.25733164). The frozen protocol was deposited as Zenodo v0.1.0 before any test photo was judged; later versions archive the answers, results and timing data. Tracked in [clouatre.ca#2649](https://github.com/clouatre-labs/clouatre.ca/issues/2649). A registered ablation of request shapes and models ([tuning/ablation-2026-12-29/](tuning/ablation-2026-12-29/results.md)) and a second pre-registered run on end-to-end routes ([final-test-2/](final-test-2/RESULTS.md)) are complete; their records are frozen at their pre-registration commits, with Zenodo versions to follow.

## Method

<p align="center">
  <img alt="Flow diagram: a tick photo is split into nine crops and the best one is picked. The model clef-2 answers two questions about that crop. If the average is at least 0.60 the photo is cleared as not blacklegged; otherwise it goes to a person." src="docs/diagrams/pipeline.svg" width="360">
</p>

*The frozen method, two model calls per photo. Source: `docs/diagrams/pipeline.mmd`; code: `tuning/methods/wording/predict.py`.*

Why zoom before judging: clef-2 reads any image at about one megapixel (a 1,024-token cap per image), so cropping first concentrates those pixels on the tick. Tuning measured a ~9% zoom failure rate and ~17% small-tick crops; the [registered ablation](tuning/ablation-2026-12-29/results.md) then kept the zoom: full-photo judging cleared fewer dog ticks, non-overlapping tiles lost a third of them, and clef-flash and clef-omni lost badly on this task.

## Final test results

| Method | Blacklegged wrongly cleared | Dog ticks cleared | Cost per photo |
|---|---|---|---|
| **Tuned clef-2** | 1/200 (up to 2.8%) | 159/200 (73.2% to 84.9%) | $0.0010 |
| Untuned clef-2 | 2/200 (up to 3.6%) | 133/200 (59.5% to 73.0%) | $0.0009 |
| Claude Opus 5.6 | 0/200 (up to 1.8%) | 190/200 (91.0% to 97.6%) | $0.0079 |

*Exact 95% intervals. The Opus cost includes the clef-2 zoom step. The wording was tuned for clef-2, not for Opus. Source: `final-test/raw.jsonl`.*

Per 1,000 photos, the judging call costs $0.28 for tuned clef-2 and $7.14 for Opus 5.6 (25.5×); both routes also pay the clef-2 zoom step ($0.76), which narrows the full route to $1.04 vs $7.90 (7.6×). Source: `final-test/RESULTS.md`.

## End-to-end routes

A second pre-registered run ([final-test-2/](final-test-2/RESULTS.md)) judged 339 fresh photos (200 dog ticks; every Canadian photographer had already been used) once per route, cutoff 0.60 everywhere:

| Route | Dog ticks cleared | Blacklegged wrongly cleared | Model cost per photo |
|---|---|---|---|
| Frozen clef-2 | 167/200 | 1/139 (up to 3.9%) | $0.0010 |
| Frozen clef-2 → Opus 5.6 on unclear photos | **188/200** | **1/139** | $0.0047 |
| Full photo, one call | 164/200 | 2/139 | $0.0003 |
| Two-stage (full photo, escalate unclear to zoom+judge) | 174/200 | 3/139 (miss gate failed) | $0.0005 |

The cascade is the recommended route: Opus added 21 dog-tick clears and zero blacklegged wrongful clears, and once the cost of a professional review (roughly $0.25–5 per case) is priced in, it is also the cheapest option — an unclear photo sent to a person costs 35–700 Opus calls. Sending a photo to a person is the expensive path, not the free one.

## Tuning results

Each method was tuned on 150 practice photos, then scored once on 135 hidden photos by other photographers.

| Method | Dog ticks cleared | Blacklegged wrongly cleared | Tokens per photo |
|---|---|---|---|
| Start | 53/68 | 1/67 | 4,173 |
| **Wording (chosen)** | 61/68 | 1/67 | 4,549 |
| Combined questions | 62/68 | 1/67 | 5,426 |
| Reference photos | 59/68 | 0/67 | 7,509 |
| Imaging | 41/68 | 0/67 | 3,683 |

*Hidden set. Source: `tuning/methods/*/predict.hidden.json`, with each method's cutoff in its `predict.py`.*

The top methods are too close to separate, so the simplest and cheapest of them was chosen. Details are in [METHODOLOGY.md](METHODOLOGY.md).

## Limits

- One miss in 200 allows a true miss rate of up to 2.8% (exact 95% interval).
- Reference answers are iNaturalist community identifications. They can be wrong, and some are AI-assisted.
- Only two species are covered, in equal numbers, unlike a real queue. The tuning photos are all from the United States.

## Repository layout

- `tuning/`: photo list, scoring script and one directory per method; `tuning/ablation-2026-12-29/`: the registered shape/model ablation
- `final-test/`: protocol, photo list, scripts, raw answers and results of the final test
- `final-test-2/`: the phase-B end-to-end route comparison, same layout
- `experiments/`: template fixture only; it keeps the schema check running
- `docs/`: diagrams and repo standards; `validate_schema.py` checks the data schemas
- [METHODOLOGY.md](METHODOLOGY.md): design, rubric and data sources
- [DATA_DICTIONARY.md](DATA_DICTIONARY.md): file formats

## Reproduction

Install [uv](https://docs.astral.sh/uv/) and `hwo`, set `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN` and (for the phase-B routes) `OPENROUTER_API_KEY`, then run:

```bash
uv run --with pillow python tuning/fetch.py
PYTHONPATH=tuning uv run --with pillow --with numpy python tuning/score.py tuning/methods/wording/predict.py tuning/sets/hidden
uv run python final-test/analyse.py
uv run python final-test-2/analyse.py
```

The last two commands recompute each run's results from the saved answers and need no account.

## Licences

- Code and documentation: [Apache-2.0](LICENSE).
- Photos are not stored here, except the four CC0 examples in `tuning/methods/reference/reference_sheet.jpg`. `tuning/photos.csv` and `final-test/photos.csv` list the source, credit and licence (CC0, CC BY or CC BY-SA) of each photo.

## Citation

See [CITATION.cff](CITATION.cff). The dataset is [10.5281/zenodo.25733399](https://doi.org/10.5281/zenodo.25733399). The pre-registration is [10.5281/zenodo.25733164](https://doi.org/10.5281/zenodo.25733164). For a version-agnostic citation, use the concept DOI [10.5281/zenodo.25733163](https://doi.org/10.5281/zenodo.25733163). The work is written up at [Would You Let a $0.001 Judge Look at Your Tick?](https://clouatre.ca/posts/tick-photo-triage/).
