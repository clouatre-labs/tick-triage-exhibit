# Data Dictionary

This document defines the schema and field meanings for experiment data files in this repository. `validate_schema.py` enforces the required fields below; run `uv run python validate_schema.py` before every PR that touches `experiments/`.

## Tuning files

- `tuning/photos.csv`: one row per case. `set` (practice or hidden), `id`, `species`, `year`, `source` (record link), `photo_urls` (space-separated), `credit`, `license`.
- `tuning/methods/<method>/predict.<set>.json`: one entry per case. `p_clear` is the score from 0 to 1 that the tick is not blacklegged; `label` is `blacklegged` or `other`; `tokens` and `calls` are the cost. A case is cleared when `p_clear` reaches the `CUTOFF` in that method's `predict.py`.
- `tuning/methods/<method>/report.json`: the tuning agent's own report. The start method has none.

## Final test files

- `final-test/photos.csv`: one row per test photo, with species, country, year, source record, photo link, credit and licence.
- `final-test/check.jsonl` and `raw.jsonl`: one line per photo. `tuned` and `untuned` hold `p_clear` and `tokens`; `opus` holds `answer`, tokens and `usd`. A failed call holds `error` instead.
- `final-test/timing.jsonl`: the same fields for 20 practice photos, plus `clef_seconds`, `opus_seconds` and `same_decision`, which compares with `check.jsonl`.
- `final-test/steps.csv`: one row per clef-2 call, with the step (`zoom`, `judge_tuned`, `judge_untuned`) and its tokens. Rows are sorted by step and size, not by photo.

## Phase B files (final-test-2/)

- `final-test-2/photos.csv`: one row per photo: `id`, `species`, `country`, `year`, `source`, `photo_urls` (space-separated), `credit`, `license`. Ids repeat across sets in `tuning/photos.csv` but are unique here.
- `final-test-2/raw.jsonl`: one line per photo. `frozen`, `fullphoto` and `twostage` hold `p_clear`, `decision`, `tokens` and `calls` (`twostage` adds `escalated`); `frozen_opus` and `twostage_opus` hold the Opus `answer`, `decision`, token counts and `usd` when that photo was unclear in the stage-1 route; `steps` lists the photo's clef calls.
- `final-test-2/steps.csv`: one row per clef-2 call: `id`, `step`, `tokens`.
- `final-test-2/analysis.md`: registered analysis output; `RESULTS.md`: the reading; `validation.md`: independent recomputation verdicts.

## Third final test files (final-test-3/)

- `final-test-3/photos.csv`: one row per photo, same columns as `final-test/photos.csv`. All photos are CC BY-NC or CC BY-NC-SA.
- `final-test-3/check.jsonl` and `raw.jsonl`: one line per photo. `wording` and `ref` (the `autocrop-ref` method) hold `p_clear`, `tokens` and `calls`; `ref.det` is the detector's score; `zoom_tokens` is the part of `wording` tokens spent on the zoom step; `opus` holds `answer`, tokens and `usd`. A failed call holds `error` instead.
- `tuning/agreement-2026-12-29/raw.jsonl`: one line per phase B photo. `ref` is as above; `opus` is filled only where `wording` cleared the photo and `autocrop-ref` did not.
- `tuning/ablation-2026-12-29-c/bar.jsonl`: Opus answers for the hidden set, on the `wording` crop (`tile`) and the detector crop (`auto`).

## Layout

Each experiment directory `experiments/<slug>/` contains:

- `analysis.json`: run metadata, message counts, and evaluation scores (schema below)
- `scores.json`: per-criterion rubric scores with justifications
- `protocol.md`, `runner-prompt.md`, `scorer-prompt.md`: pre-registration artifacts
- `label-map.json`: sealed group assignments, committed before scoring
- `sessions/`: raw session logs or database exports

## analysis.json

### Top-level schema

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `experiment` | string | no | Experiment slug, matches the directory name |
| `schema_version` | string | no | Version of this schema the record conforms to |
| `title` | string | no | Human-readable experiment title |
| `issue` | string \| null | yes | Target issue or task reference |
| `date` | string | no | Experiment date (YYYY-MM-DD) |
| `model` | string | no | Model identifier under test |
| `n_per_group` | integer | no | Number of runs per group |
| `control_condition` | string | no | Description of the control condition |
| `treatment_condition` | string | no | Description of the treatment condition |
| `rubric_version` | string | no | Rubric identifier used for scoring |
| `orchestrator_session` | string \| null | yes | Orchestrator session reference, if any |
| `repo_head` | string | no | Repository commit at run time |
| `experiment_start` | string | no | ISO 8601 timestamp with UTC offset of first run |
| `experiment_end` | string | no | ISO 8601 timestamp with UTC offset of last run |
| `analyzed_at` | string | no | ISO 8601 timestamp with UTC offset of analysis |
| `runs` | object | no | Map of run ID to run record |
| `scores` | object | no | Scoring summary keyed by run ID |
| `statistical_test` | string | no | Pre-registered statistical test name |
| `conclusion` | string | no | Result summary |
| `pre_acknowledged_limitations` | array | no | Limitations stated before analysis |

### Run record schema

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `group` | string | no | `control` or `treatment` |
| `session_id` | string | no | Session identifier from the run harness |
| `messages` | integer | no | Message count in the session |
| `input_tokens` | integer | no | Accumulated input tokens |
| `output_tokens` | integer | no | Accumulated output tokens |
| `total_tokens` | integer | no | Sum of input and output tokens |
| `wall_clock_seconds` | number | no | Elapsed wall-clock seconds |
| `bytes` | integer \| null | yes | Session byte size, if recorded |
| `note` | string \| null | yes | Optional note (e.g. failure reason) |

## scores.json

Free-form per-criterion scoring keyed by run ID; each entry SHOULD include the score value, per-criterion results, and scorer justifications.
