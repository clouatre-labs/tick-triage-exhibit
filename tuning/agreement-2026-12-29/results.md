# Results: agreement on the phase B photos (phase D)

Run 2026-12-29 under `protocol.md` (commit `de67f13`). 339 photos, one pass, zero errors, no departures. `analyse.py` recomputes the table and the shared-error figures from saved answers.

| Route | Dog cleared | Blacklegged wrongly cleared | Opus calls | Cost per photo |
|---|---|---|---|---|
| `wording` | 167/200 | 1/139 (`b286`) | 0 | $0.0010 |
| `autocrop-ref` | 170/200 | 1/139 (`b206`) | 0 | $0.0013 |
| Agreement | 158/200 | 0/139 | 0 | $0.0023 |
| `wording`, then Opus | 188/200 | 1/139 | 171 | $0.0047 |
| `wording`, then Opus, floor 0.20 | 186/200 | 1/139 | 66 | $0.0025 |
| **Agreement, then Opus, floor 0.20** (the route) | 186/200 | 0/139 | 76 | $0.0040 |

## Pass criteria

- **C1 passed:** agreement wrongly cleared 0 of 139 (up to 2.6%, exact 95% interval).
- **C2 passed:** the route cleared 186 dog ticks; the bar was 183.
- **C3 passed:** the route cost $0.0040; the limit was $0.0047.

## The two methods share errors

Over 281 blacklegged ticks from the practice, hidden and phase B sets, the two scores have a Spearman correlation of 0.61. Six ticks are in both methods' highest-scoring 5%, against 0.7 expected if errors were independent; for the highest 10% it is 13 against 2.8. Agreement therefore protects less than two independent checks would, and a joint miss should be expected in a larger sample.

Across the hidden and phase B sets, agreement removed two wrongful clears by `wording` in 206 blacklegged ticks. That is too few to measure how much safer it is.

## Cheaper form, same decisions

`autocrop-ref` changes a decision only when `wording` clears the photo. Running it only then gives identical decisions and lowers the route to about $0.0034 per photo.

## Why the published final test is not rerun

`wording` and Opus answers already exist for its 400 photos. Opus cleared every dog tick `wording` cleared, so the route would clear 187 of 200 dog ticks whatever `autocrop-ref` answers. Only one blacklegged photo, `t078`, is undecided. A registration there would confirm nothing. The next test needs photos without saved answers.

## Fresh photos on GBIF (counted 2026-12-29, Canada and US, 2010 to 2026)

| Source | Blacklegged photographers | Dog tick photographers |
|---|---|---|
| Never used, CC0, BY or BY-SA | 0 | 127 |
| Another photo by a final-test or phase B photographer, same licences | 140 | 333 |
| Never used, CC BY-NC family | 4,883 | 9,132 |
