<div align="center">

# Tick Photo Triage Exhibit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25733399.svg)](https://doi.org/10.5281/zenodo.25733399)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Final test](https://img.shields.io/badge/final_test-159%2F200_cleared_%C2%B7_1%2F200_missed-brightgreen)](final-test/RESULTS.md)

</div>

Can an untrained, low-cost decision model clear tick photos that do not show a blacklegged tick, and send the rest to a person? **Outcome: in a pre-registered test on 400 photos, clef-2 cleared 159 of 200 American dog ticks and wrongly cleared 1 of 200 blacklegged ticks, for about $0.001 per photo. Claude Opus 5.6 cleared 190 and wrongly cleared none, for about $0.008.**

> [!WARNING]
> This is a research exhibit, not a diagnostic tool. "Cleared" means "not a blacklegged tick", never "safe": other ticks can carry other diseases. To have a tick identified in Canada, use [eTick.ca](https://www.etick.ca/).

## Status

The final test is complete: [results](final-test/RESULTS.md), [protocol](final-test/PROTOCOL.md) and [pre-registration](https://doi.org/10.5281/zenodo.25733164). The frozen protocol was deposited as Zenodo v0.1.0 before any test photo was judged; the answers and results are archived as v1.0.0 (see [Zenodo versions](#zenodo-versions)). Tracked in [clouatre.ca#2649](https://github.com/clouatre-labs/clouatre.ca/issues/2649).

## Method

<p align="center">
  <img alt="Flow diagram: a tick photo is split into nine crops and the best one is picked. The model clef-2 answers two questions about that crop. If the average is at least 0.60 the photo is cleared as not blacklegged; otherwise it goes to a person." src="docs/diagrams/pipeline.svg" width="360">
</p>

*The frozen method, two model calls per photo. Source: `docs/diagrams/pipeline.mmd`; code: `tuning/methods/wording/predict.py`.*

## Final test results

| Method | Blacklegged wrongly cleared | Dog ticks cleared | Cost per photo |
|---|---|---|---|
| **Tuned clef-2** | 1/200 (up to 2.8%) | 159/200 (73.2% to 84.9%) | $0.0010 |
| Untuned clef-2 | 2/200 (up to 3.6%) | 133/200 (59.5% to 73.0%) | $0.0009 |
| Claude Opus 5.6 | 0/200 (up to 1.8%) | 190/200 (91.0% to 97.6%) | $0.0079 |

*Exact 95% intervals. The Opus cost includes the clef-2 zoom step. The wording was tuned for clef-2, not for Opus. Source: `final-test/raw.jsonl`.*

Per 1,000 photos, the judging call costs $0.28 for tuned clef-2 and $7.14 for Opus 5.6 (25.5×); both routes also pay the clef-2 zoom step ($0.76), which narrows the full route to $1.04 vs $7.90 (7.6×). Source: `final-test/RESULTS.md`.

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

- `tuning/`: photo list, scoring script and one directory per method
- `final-test/`: protocol, photo list, scripts, raw answers and results of the final test
- `experiments/`: template fixture only; it keeps the schema check running
- `figures/`, `results/`: empty placeholders for rendered figures and analysis output
- `docs/`: diagrams and repo standards; `validate_schema.py` checks the data schemas
- [METHODOLOGY.md](METHODOLOGY.md): design, rubric and data sources
- [DATA_DICTIONARY.md](DATA_DICTIONARY.md): file formats

## Reproduction

Install [uv](https://docs.astral.sh/uv/) and `hwo`, set `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN`, then run:

```bash
uv run --with pillow python tuning/fetch.py
PYTHONPATH=tuning uv run --with pillow --with numpy python tuning/score.py tuning/methods/wording/predict.py tuning/sets/hidden
uv run python final-test/analyse.py
```

The last command recomputes the final test results from the saved answers and needs no account.

## Zenodo versions

The concept DOI, [10.5281/zenodo.25733163](https://doi.org/10.5281/zenodo.25733163), always resolves to the latest version.

| Version | Date | DOI | Contents |
|---|---|---|---|
| v0.1.0 | 2026-12-28 | [10.5281/zenodo.25733164](https://doi.org/10.5281/zenodo.25733164) | Frozen protocol, photo list and scripts (pre-registration) |
| v1.0.0 | 2026-12-28 | [10.5281/zenodo.25733399](https://doi.org/10.5281/zenodo.25733399) | Final-test answers, photo list and results |

<details>
<summary>SHA-256 checksums (first 16 hex characters) of the archived files</summary>

| Version | File | Size (B) | SHA-256 (16) |
|---|---|---|---|
| v0.1.0 | `PROTOCOL.md` | 3,588 | `522921389291e5fb` |
| v0.1.0 | `tick-triage-exhibit-v0.1.0.zip` | 235,224 | `c5967524c066b641` |
| v0.1.0 | `photos.csv` | 88,347 | `0a89f11a5decce59` |
| v1.0.0 | `photos.csv` | 88,347 | `0a89f11a5decce59` (unchanged from v0.1.0) |
| v1.0.0 | `raw.jsonl` | 128,263 | `96943519098cb92c` |
| v1.0.0 | `RESULTS.md` | 3,368 | `9720d20b6824657c` |
| v1.0.0 | `tick-triage-exhibit-v1.0.0.zip` | 248,836 | `7274fcf0d8f4f159` |

</details>

## Licences

- Code and documentation: [Apache-2.0](LICENSE).
- Photos are not stored here, except the four CC0 examples in `tuning/methods/reference/reference_sheet.jpg`. `tuning/photos.csv` and `final-test/photos.csv` list the source, credit and licence (CC0, CC BY or CC BY-SA) of each photo.

## Citation

See [CITATION.cff](CITATION.cff). The dataset is [10.5281/zenodo.25733399](https://doi.org/10.5281/zenodo.25733399). The pre-registration is [10.5281/zenodo.25733164](https://doi.org/10.5281/zenodo.25733164). For a version-agnostic citation, use the concept DOI [10.5281/zenodo.25733163](https://doi.org/10.5281/zenodo.25733163).
