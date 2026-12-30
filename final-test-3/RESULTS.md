# Third final test results: agreement, then Opus

700 new photos, one registered run on 2026-12-30 UTC, no failed calls. The protocol was public at commit `8ac3360` before the first photo was judged. All numbers come from `analyse.py`; `analysis.md` holds its full output.

## Outcome

**All three registered claims passed.** The route wrongly cleared no blacklegged tick, stayed within the registered margin of Claude Opus 5.6 on dog ticks, and cost 44% as much.

| Claim | Limit | Result |
|---|---|---|
| H1, safety: blacklegged ticks wrongly cleared | upper end below 2.5% | 0/400 (0.0% to 0.9%), passes |
| H2, usefulness: dog ticks Opus cleared and the route did not | upper end below 5% | 5/300 (0.5% to 3.8%), passes |
| H3, cost against Opus alone | upper end below 0.50 | 0.436 (0.406 to 0.466), passes |

| Method | Dog ticks cleared | Blacklegged wrongly cleared | Cost per photo |
|---|---|---|---|
| **Route**: two clef-2 methods agree, else Opus if doubtful | 278/300 (89.1% to 95.3%) | 0/400 (up to 0.9%) | $0.0034 |
| Opus 5.6 on every photo | 283/300 (91.1% to 96.7%) | 0/400 (up to 0.9%) | $0.0078 |
| Route without agreement | 279/300 (89.5% to 95.6%) | 3/400 (up to 2.2%) | $0.0028 |
| `wording` alone | 227/300 (70.4% to 80.4%) | 3/400 (up to 2.2%) | $0.0010 |
| `autocrop-ref` alone | 244/300 (76.5% to 85.6%) | 0/400 (up to 0.9%) | $0.0013 |

*Exact 95% intervals. The route called Opus on 181 of 700 photos.*

## Reading

- **The route does not beat Opus.** Opus cleared five more dog ticks, and the route cleared none that Opus left. The gain is cost.
- **What agreement added.** It stopped all three wrongful clears that `wording` made, for $0.0006 more per photo and one dog tick fewer. The registered comparison is not significant (exact McNemar p = 0.25). Adding phase B and the pilot, after the fact, gives 4 stopped in 599 blacklegged ticks and none added (p = 0.13).
- **The margin was thin once.** `autocrop-ref` scored `c621` 0.838 against a cutoff of 0.84. With a slightly lower cutoff the route would have wrongly cleared 1 of 400, and H1 would still have passed.
- **The two methods share errors.** Their scores correlate 0.61 on blacklegged ticks, so a joint miss remains possible.
- **Canada and the United States agree.** The route cleared 142 of 150 dog ticks in Canada and 136 of 150 in the United States, with no wrongful clear in either.

## Review of errors

Viewed by an AI agent (Claude Opus 5.6), as registered.

Blacklegged ticks wrongly cleared by `wording`, all stopped by `autocrop-ref`, and all with light reflecting off a dark shield:

- **c085** (Canada): sharp close-up with a gold glint on the shield.
- **c371** (United States): blurred, with a blue-white streak along the shield.
- **c621** (United States): strong white glare over most of the shield.

Dog ticks Opus cleared and the route did not. All scored below the 0.20 floor on `wording`, so Opus was never asked:

- **c178**: the detector boxed an orange curved object, not the tick.
- **c214**: a small tick on a grass stem.
- **c249** and **c692**: dark ticks with faint markings, lit from behind or in shade.
- **c497**: blurred and overexposed.

No label looked wrong.

## Limits

- Opus judged the crop chosen by clef-2, not the full photo, with wording tuned for clef-2. It may do better with its own setup.
- Labels are community identifications, and public photos may have been in any model's training data.
- The sample is 57% blacklegged and covers two species, unlike a real queue.
- "Not blacklegged" does not mean safe.

## Departures

None. Opus spend was $4.96 of the $10 cap.
