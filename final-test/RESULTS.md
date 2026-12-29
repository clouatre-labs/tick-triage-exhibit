# Final test results

Run once on 2026-12-28, after [pre-registration](https://doi.org/10.5281/zenodo.25733164). All 400 photos were judged by all three methods, with no failed calls. Full output: [analysis.md](analysis.md).

| Method | Blacklegged wrongly cleared | Dog ticks cleared | Model cost per photo |
|---|---|---|---|
| **Tuned clef-2** | 1/200 (up to 2.8%) | 159/200 (73.2% to 84.9%) | $0.0010 |
| Untuned clef-2 | 2/200 (up to 3.6%) | 133/200 (59.5% to 73.0%) | $0.0009 |
| Claude Opus 5.6 | 0/200 (up to 1.8%) | 190/200 (91.0% to 97.6%) | $0.0071, plus $0.0008 for the clef-2 zoom step it relies on |

*Brackets show exact 95% intervals, or their upper end.*

## Against the pass marks

- **H1 passed.** Tuned clef-2 wrongly cleared 1 of 200 blacklegged ticks; the limit was 3.
- **H2 passed.** It cleared 159 of 200 dog ticks (79.5%); the lower end of the interval, 73.2%, is above 50%.
- **H3:** tuning helped with dog ticks. The tuned method cleared 27 that the untuned one did not, and lost 1 (exact McNemar p < 0.001). For blacklegged ticks, 1 against 2 is too close to call.
- **Against Opus:** Opus cleared 31 dog ticks that tuned clef-2 did not, and missed none that clef-2 cleared (p < 0.001). For blacklegged ticks, 0 against 1 is too close to call. Opus cost about 7.6 times as much with the zoom step included.

In Canada alone, tuned clef-2 wrongly cleared 0 of 84 blacklegged ticks (up to 4.3%) and cleared 55 of 73 dog ticks (63.9% to 84.7%).

The tuned method cleared a smaller share of dog ticks here (79.5%) than on the hidden set used to choose it (61 of 68, 89.7%).

## What the photos show

**Blacklegged ticks wrongly cleared**

- `t078`, by tuned clef-2 with a score of 0.62 against a cutoff of 0.60: a swollen tan tick on skin. The shield is hidden, so by the method's own wording it should have gone to a person.
- `t249`, by untuned clef-2: a very small tick in the frame, with a dark shield, an orange body and pale glare.
- `t355`, by untuned clef-2: a plain shield that looks pinkish-grey from shine.

Opus called all three blacklegged. None of the three labels looks wrong.

**Dog ticks only Opus cleared (31).** Three patterns recur: the tick is small in the crop, it is a male with fine pale lines instead of a pale shield, or the photo is dark or blurred. `t214` shows the underside, so Opus cannot have used the shield there.

**Dog ticks gained by tuning (27).** Most show a clear pale shield that the untuned question scored too low.

**The one dog tick lost by tuning.** `t268` is in a plastic tube that distorts it. It scored 0.59, just under the cutoff.

## Exploratory, not registered

Sending only the photos clef-2 does not clear to Opus would have cleared 190 of 200 dog ticks, the same as Opus alone, with the one clef-2 miss kept. It would have cost $0.0054 per photo instead of $0.0079, or 32% less. This was worked out after seeing the results, on a set where half the ticks are dog ticks. Treat it as an idea to test.

Reweighted to 62% dog ticks, close to the share eTick receives, the estimate is $0.00476 per photo instead of $0.00795, or 40% less. It treats every other photo as a blacklegged tick.

The $0.0079 figure is the exact per-photo mean over all 400 photos; $0.00795 reweights the mix and uses each group's mean cost. The two methods differ by 0.6%.

## Cost by step

| Step | Input tokens | Output tokens | Price per million | Cost per photo |
|---|---|---|---|---|
| clef-2 zoom, nine crops | 3,164 | 0 | $0.24 | $0.00076 |
| Tuned clef-2 judging, one crop | 1,164 | 0 | $0.24 | $0.00028 |
| Untuned clef-2 judging, one crop | 788 | 0 | $0.24 | $0.00019 |
| Opus judging, the same crop | 1,635 | 30 | $4 in, $20 out | $0.00714 |

- **Judging call only:** Opus cost 25.5 times as much as tuned clef-2.
- **Full route:** 7.6 times, because both routes include the clef-2 zoom, which is 73% of the tuned method's cost.

Figures are means over 400 photos. clef-2 costs are tokens times list price; Opus costs are the amounts OpenRouter returned. Tokens per call are in [steps.csv](steps.csv). This section was added after version 1.0.0 was archived.

## Timing and repeatability, not registered

Measured after the final test by `timing.py`, on the 20 practice photos of `check.jsonl`, one at a time from one computer.

- **Time per photo:** tuned clef-2 took a median of 1.2 seconds for its two calls (0.8 to 1.6). Opus took 2.0 seconds more on the finished crop (1.8 to 4.8).
- **Repeatability:** both models made the same 20 decisions as in the earlier run, and the clef-2 scores were unchanged to three decimals.

Twenty photos cannot show how either model behaves under load or on borderline photos. This section was added after version 1.0.0 was archived.

## Departures from the protocol

- The photo review was done by an AI agent running Claude Opus 5.6, the same model as one of the methods, and it could see the scores and labels. A person has not checked it.
- The zoom step's cost was left out of the registered Opus cost figure. Both figures are given above.

The [limits in the protocol](PROTOCOL.md#limits) apply to every number here.
