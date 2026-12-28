<div align="center">

# Tick Photo Triage Exhibit

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

</div>

Can an untrained, low-cost decision model clear tick photos that do not show a blacklegged tick, and send the rest to a person? **Outcome so far: on 135 hidden photos, the tuned method cleared 61 of 68 American dog ticks and wrongly cleared 1 of 67 blacklegged ticks. The final test has not been run.**

> [!WARNING]
> This is a research exhibit, not a diagnostic tool. "Cleared" means "not a blacklegged tick", never "safe": other ticks can carry other diseases. To have a tick identified in Canada, use [eTick.ca](https://www.etick.ca/).

## Status

Tuning is complete and the method is frozen. The final test is planned in [final-test/PROTOCOL.md](final-test/PROTOCOL.md) and tracked in [clouatre.ca#2649](https://github.com/clouatre-labs/clouatre.ca/issues/2649).

## Method

<p align="center">
  <img alt="Flow diagram: a tick photo is split into nine crops and the best one is picked. The model clef-2 answers two questions about that crop. If the average is at least 0.60 the photo is cleared as not blacklegged; otherwise it goes to a person." src="docs/diagrams/pipeline.svg" width="360">
</p>

*The frozen method, two model calls per photo. Source: `docs/diagrams/pipeline.mmd`; code: `tuning/methods/wording/predict.py`.*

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

- One miss in 67 allows a true miss rate of up to 8.0% (exact 95% interval).
- Reference answers are iNaturalist community identifications. They can be wrong, and some are AI-assisted.
- Only two species are covered, and the tuning photos are all from the United States.

## Repository layout

- `tuning/`: photo list, scoring script and one directory per method
- `final-test/`: protocol, photo list and scripts for the final test
- `experiments/`: template fixture only; it keeps the schema check running
- [METHODOLOGY.md](METHODOLOGY.md): design, rubric and data sources
- [DATA_DICTIONARY.md](DATA_DICTIONARY.md): file formats

## Reproduction

Install [uv](https://docs.astral.sh/uv/) and `hwo`, set `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN`, then run:

```bash
uv run --with pillow python tuning/fetch.py
PYTHONPATH=tuning uv run --with pillow --with numpy python tuning/score.py tuning/methods/wording/predict.py tuning/sets/hidden
```

## Licences

- Code and documentation: [Apache-2.0](LICENSE).
- Photos are not stored here, except the four CC0 examples in `tuning/methods/reference/reference_sheet.jpg`. `tuning/photos.csv` lists the source, credit and licence (CC0 or CC BY) of each photo.

## Citation

See [CITATION.cff](CITATION.cff). A DOI will be added with the pre-registration.
