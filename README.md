<div align="center">

# Tick Photo Triage Exhibit

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25733163.svg)](https://doi.org/10.5281/zenodo.25733163)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Result](https://img.shields.io/badge/result-0%2F400_blacklegged_wrongly_cleared-009E73)](final-test-3/RESULTS.md)
[![Cost](https://img.shields.io/badge/cost-44%25_of_Opus_alone-0072B2)](final-test-3/RESULTS.md)
[![Data](https://img.shields.io/badge/data-3_registered_tests%2C_1%2C439_photos-orange)](#data)

</div>

Can low-cost decision models clear tick photos that do not show a blacklegged tick, and send the rest to a person? **Outcome: yes, with help from a larger model on the doubtful photos.** In a registered test on 700 new photos, a route that clears a photo only when two clef-2 methods agree, and otherwise asks Claude Opus 5.6 if the photo is doubtful, wrongly cleared 0 of 400 blacklegged ticks. It cleared 278 of 300 American dog ticks, against 283 for Opus on every photo, at 44% of the cost. It does not beat Opus, and clef-2 alone clears far fewer dog ticks.

> [!WARNING]
> This is a research exhibit, not a diagnostic tool. "Cleared" means "not a blacklegged tick", never "safe": other ticks can carry other diseases. To have a tick identified in Canada, use [eTick.ca](https://www.etick.ca/).

## Status

**Complete.** Three registered tests are finished and frozen. All three claims of the third test passed. Each protocol was public before its photos were judged, except the second, which was frozen in a commit and published with its results.

## Pipeline

<p align="center">
  <img alt="Flow diagram of the route. The first clef-2 method picks the best of nine crops and asks two questions. A score below 0.20 sends the photo to a person. A score from 0.20 to 0.60 sends it to Claude Opus 5.6. A score of 0.60 or more sends it to the second clef-2 method, which crops the tick with a detector and compares it with labelled photos. If that score is 0.84 or more, both methods agree and the photo is cleared; otherwise it goes to Opus. Opus clears the photo if it answers dog tick; otherwise it goes to a person." src="docs/diagrams/pipeline.svg" width="520">
</p>

*The route tested in the third test. Source: `docs/diagrams/pipeline.mmd`; rules: `final-test-3/PROTOCOL.md`.*

- **First clef-2 method** (`wording`): `tuning/methods/wording/predict.py`.
- **Second clef-2 method** (`autocrop-ref`): `tuning/methods/autocrop-ref/predict.py`. An open detector, used without training, frames the tick.
- **Doubtful** means the first method scores at least 0.20 and the two methods do not both clear the photo. Opus was asked about 181 of 700 photos.

The design is close to Agreement-Based Cascading ([Kolawole et al., 2024](https://arxiv.org/abs/2407.02348)), where a group of cheap models must agree or the case moves up to a larger one. It differs in two ways: both checks use the same model, asked differently, and agreement can only clear a photo, never label it blacklegged. Models often share errors ([Kim et al., 2025](https://arxiv.org/abs/2506.07962)), and two checks on one model are more exposed to that.

## Results

*Table 1: Third registered test, 700 new photos, half of them Canadian (`final-test-3/analysis.md`).*

| Method | Dog ticks cleared | Blacklegged wrongly cleared | Cost per photo |
|---|---|---|---|
| **Two clef-2 methods agree, else Opus if doubtful** | 278/300 (89.1% to 95.3%) | **0/400 (up to 0.9%)** | **$0.0034** |
| One clef-2 method, else Opus if doubtful | 279/300 (89.5% to 95.6%) | 3/400 (up to 2.2%) | $0.0028 |
| Opus 5.6 on every photo | 283/300 (91.1% to 96.7%) | 0/400 (up to 0.9%) | $0.0078 |
| Second clef-2 method alone | 244/300 (76.5% to 85.6%) | 0/400 (up to 0.9%) | $0.0013 |
| First clef-2 method alone | 227/300 (70.4% to 80.4%) | 3/400 (up to 2.2%) | $0.0010 |

*Exact 95% intervals. Costs are model costs only.*

*Table 2: Registered claims, tested in this order (`final-test-3/PROTOCOL.md`).*

| Claim | Limit | Result | Verdict |
|---|---|---|---|
| Safety: blacklegged ticks wrongly cleared by the route | below 2.5% | 0 of 400, at most 0.9% | passes |
| Usefulness: dog ticks that Opus clears and the route does not | below 5% | 5 of 300, at most 3.8% | passes |
| Cost compared with Opus on every photo | below 50% | 44%, at most 47% | passes |

*"At most" is the upper end of the 95% interval, which is what each limit applies to. A separate 100-photo pilot passed its four checks first (`final-test-3/pilot/RESULTS.md`).*

- **Agreement stopped all three wrongful clears made by the first method**, each caused by glare on a dark shield. Three cases are too few to prove that agreement makes the route safer (exact McNemar p = 0.25).
- **One was close.** The second method scored `c621` 0.838 against a cutoff of 0.84. The safety claim would have passed even with that miss.
- **The two methods share errors.** Their scores correlate 0.61 on blacklegged ticks, so both can be wrong on the same photo.

## Figures

![Two dot plots with 95% intervals for five methods on 700 photos. Left, dog ticks cleared out of 300: two clef-2 methods then Opus 278, one clef-2 method then Opus 279, Opus on every photo 283, second clef-2 method alone 244, first clef-2 method alone 227. Right, blacklegged ticks wrongly cleared out of 400: 0, 3, 0, 0 and 3 in the same order. Every interval on the right ends below the 2.5% safety limit.](figures/fig1-accuracy.png)

*Figure 1: Accuracy of each method in the third test. Source: `final-test-3/raw.jsonl`.*

![Scatter plot of model cost per photo against the share of dog ticks cleared. The two clef-2 methods alone cost 0.0010 and 0.0013 dollars and clear 76% and 81%. The two routes that call Opus on doubtful photos cost 0.0028 and 0.0034 dollars and clear about 93%. Opus on every photo costs 0.0078 dollars and clears 94%.](figures/fig2-cost.png)

*Figure 2: What each method costs and clears. The vertical axis starts at 70%. Source: `final-test-3/raw.jsonl`.*

![Scatter plot of the two clef-2 scores for 700 photos. Most dog ticks sit at the top right, where both methods clear the photo, and most blacklegged ticks at the bottom left. No blacklegged tick is in the cleared area. Three circled blacklegged ticks, c621, c371 and c085, pass the first cutoff of 0.60 but not the second of 0.84; c621 sits just under it.](figures/fig3-agreement.png)

*Figure 3: Why agreement helps, and how close one photo came. Source: `final-test-3/raw.jsonl`.*

## Data

*Table 3: Registered tests. No photographer appears in two of them.*

| Test | Photos | Question | Outcome |
|---|---|---|---|
| [First](final-test/RESULTS.md) | 200 dog, 200 blacklegged | Is clef-2 alone safe and useful? | Passed: 159 cleared, 1 wrongly cleared. Opus cleared 190 and 0. |
| [Second](final-test-2/RESULTS.md) | 200 dog, 139 blacklegged | Can a cheaper two-stage route replace it? | Failed its safety limit: 3 of 139 wrongly cleared. |
| [Third](final-test-3/RESULTS.md) | 300 dog, 400 blacklegged | Can two clef-2 methods plus Opus match Opus for less? | Passed all three claims. |

All photos come from iNaturalist research-grade records on [GBIF](https://www.gbif.org/), with community identifications as reference answers. Separate photos were used for tuning (285) and for the third test's pilot (100).

## Earlier results

*Table 4: First registered test, 400 photos (`final-test/RESULTS.md`).*

| Method | Dog ticks cleared | Blacklegged wrongly cleared | Cost per photo |
|---|---|---|---|
| Tuned clef-2 (`wording`) | 159/200 (73.2% to 84.9%) | 1/200 (up to 2.8%) | $0.0010 |
| Untuned clef-2 | 133/200 (59.5% to 73.0%) | 2/200 (up to 3.6%) | $0.0009 |
| Claude Opus 5.6 | 190/200 (91.0% to 97.6%) | 0/200 (up to 1.8%) | $0.0079 |

*Table 5: Second registered test, 339 photos (`final-test-2/RESULTS.md`).*

| Route | Dog ticks cleared | Blacklegged wrongly cleared | Cost per photo |
|---|---|---|---|
| Tuned clef-2 | 167/200 | 1/139 (up to 3.9%) | $0.0010 |
| Tuned clef-2, then Opus on every unclear photo | 188/200 | 1/139 (up to 3.9%) | $0.0047 |
| Full photo, one call | 164/200 | 2/139 | $0.0003 |
| Two-stage: full photo, then tuned clef-2 if unclear | 174/200 | 3/139 (up to 6.2%, limit 5%) | $0.0005 |

<details>
<summary>Tuning: what was tried, and what did not help</summary>

*Table 6: First tuning round, scored once on 135 hidden photos (`tuning/methods/*/predict.hidden.json`).*

| Method | Dog ticks cleared | Blacklegged wrongly cleared | Tokens per photo |
|---|---|---|---|
| Start | 53/68 | 1/67 | 4,173 |
| **Wording (chosen)** | 61/68 | 1/67 | 4,549 |
| Combined questions | 62/68 | 1/67 | 5,426 |
| Reference photos | 59/68 | 0/67 | 7,509 |
| Imaging | 41/68 | 0/67 | 3,683 |

- **Other request shapes and models** ([ablation](tuning/ablation-2026-12-29/results.md)): judging the full photo cleared fewer dog ticks, and clef-flash and clef-omni did much worse.
- **Better framing alone** ([detector crop](tuning/ablation-2026-12-29-c/results.md)): the detector framed 148 of 150 practice ticks, yet clef-2 cleared no more dog ticks than before.
- **Agreement** ([check on 339 photos](tuning/agreement-2026-12-29/results.md)): found after the fact on the hidden photos, then passed three criteria set in advance on the second test's photos.

</details>

## Limits

- No miss in 400 still allows a true rate of up to 0.9%.
- Opus judged the crop chosen by clef-2, with wording tuned for clef-2. It may do better with its own setup.
- Reference answers are community identifications. They can be wrong, and some are AI-assisted.
- Public photos may have been in any model's training data.
- Only two species are covered, in proportions unlike a real queue.
- Costs leave out the person who reviews the photos that are not cleared, and the computer that runs the detector.

## Repository layout

- [METHODOLOGY.md](METHODOLOGY.md): design, rubric and data sources
- [DATA_DICTIONARY.md](DATA_DICTIONARY.md): file formats
- `final-test/`, `final-test-2/`, `final-test-3/`: protocol, photo list, scripts, raw answers and results of each registered test; `final-test-3/pilot/` holds the pilot
- `tuning/`: photo list, scoring script, one directory per method, and the three later rounds in dated directories
- `figures/`: one script and one PNG per figure, with shared code in `common.py`
- `docs/`: pipeline diagram (Mermaid source and SVG) and repo standards
- `experiments/`: template fixture that keeps the schema check running; `validate_schema.py` runs it

## Reproduction

Install [uv](https://docs.astral.sh/uv/) and clone the repository. These commands recompute every registered result and figure from the saved answers, with no account:

```bash
uv run python final-test/analyse.py
uv run python final-test-2/analyse.py
uv run python final-test-3/analyse.py
uv run --with matplotlib==3.11.2 python figures/fig1-accuracy.py
uv run --with matplotlib==3.11.2 python figures/fig2-cost.py
uv run --with matplotlib==3.11.2 python figures/fig3-agreement.py
```

Judging photos again needs [hwo](https://github.com/clouatre-labs/hwo), `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN`, plus `OPENROUTER_API_KEY` for Opus. hwo is maintained by this repository's author; the same Clef requests can be replayed with any client that posts the same question JSON to Workers AI. For example, to score a tuning method:

```bash
uv run --with pillow python tuning/fetch.py
PYTHONPATH=tuning uv run --with pillow --with numpy python tuning/score.py tuning/methods/wording/predict.py tuning/sets/hidden
```

## Licences

- Code, documentation and figures: [Apache-2.0](LICENSE).
- Photos are not stored here, except the four CC0 examples in `tuning/methods/reference/reference_sheet.jpg`. Each `photos.csv` lists the source, credit and licence of every photo.
- Photos for tuning and the first two tests are CC0, CC BY or CC BY-SA. Photos for the third test and its pilot are CC BY-NC or CC BY-NC-SA, used here for non-commercial research.

## Citation

Clouâtre, H. (2026). *Tick Photo Triage Exhibit: two agreeing clef-2 checks plus Claude Opus wrongly clear 0 of 400 blacklegged ticks at 44% of the cost of Opus alone* (Version 1.2.0) [Data set]. Zenodo. <https://doi.org/10.5281/zenodo.25733163>

This DOI covers all versions. [CITATION.cff](CITATION.cff) has the same reference in a machine-readable format. The first test's protocol is registered at [10.5281/zenodo.25733164](https://doi.org/10.5281/zenodo.25733164). The work is written up at [Clef 2 and Claude Opus: An LLM Cascade at 44% of the Cost](https://clouatre.ca/posts/tick-photo-triage/).
