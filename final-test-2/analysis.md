# Phase B analysis — end-to-end routes on fresh photos

Recomputed from `raw.jsonl` and `photos.csv`; `analyse.py` reproduces every number below.
Sample: 339 photos (139 *Ixodes scapularis*, 200 *Dermacentor variabilis*), all United States,
one photo per photographer, none appearing in any earlier set. The registered target was 200
per species including Canada; see Departures in `RESULTS.md` — the protocol exclusion sets
exhausted the Canadian and the remaining United States *I. scapularis* photographer pool at 139.
Gates are evaluated on the interval criterion as registered; n = 139 for blacklegged rows and
n = 200 for dog-tick rows. No download failures; no model errors; zero photos sent to a person
for missing answers. Cutoff 0.60 everywhere; one pass.

## Registered gates (H1–H5)

Exact (Clopper-Pearson) 95% intervals for H1/H2.

### H1 — blacklegged ticks wrongly cleared by twostage: FAIL

3 of 139 wrongly cleared (0.4%; exact 95% interval 0.4% to 6.2%). The registered gate requires
the interval's upper end below 5%; it is 6.2%, so the gate fails. The count equals the
"at most 3 of 200" bound the protocol cites, but on 139 photos, not 200. Wrongly cleared:
`b277`, `b286`, `b315` (each described in `RESULTS.md`).

### H2 — dog ticks cleared by twostage: PASS

174 of 200 cleared (87.0%; exact 95% interval 81.5% to 91.3%). Lower end 81.5% is above 50%.

### H3 — twostage cheaper than frozen: PASS

| Route | clef-2 input tokens/photo | USD/photo (clef-2 $0.24/M input) |
|---|---|---|
| frozen | 4,257 | $0.00102 |
| twostage | 2,025 | $0.00049 |

Twostage = fullphoto call (1,445 tokens) plus the frozen judge call on the 173 escalated
photos (196,792 tokens over those calls, 580 tokens/photo amortised over all 339 photos); the
tile call is not part of twostage as deployed.

### H4 — twostage->opus within 2 dog-tick clears of frozen->opus: PASS

frozen->opus cleared 188 dog ticks; twostage->opus cleared 190. Difference 2, within the
registered margin of 2.

### H5 — twostage->opus cheaper per photo than frozen->opus: PASS

| Cascade | clef-2 USD/photo | Opus USD/photo | USD/photo total |
|---|---|---|---|
| frozen->opus | $0.00102 | $0.00367 (171 calls, $1.2430 total) | **$0.00469** |
| twostage->opus | $0.00049 | $0.00344 (162 calls, $1.1675 total) | **$0.00393** |

Opus total spend $2.4105 over 333 calls; the registered $10 cap was never approached. Mean
Opus call: 1,589 input / 46 output tokens, $0.00727 (frozen arm) and $0.00721 (twostage arm).

## All routes

| Route | Blacklegged wrongly cleared (95% CI) | Dog ticks cleared (95% CI) |
|---|---|---|
| frozen | 1/139 (0.0% to 3.9%) | 167/200 (77.6% to 88.4%) |
| fullphoto | 2/139 (0.2% to 5.1%) | 164/200 (76.0% to 87.1%) |
| twostage | 3/139 (0.4% to 6.2%) | 174/200 (81.5% to 91.3%) |
| frozen->opus | 1/139 (0.0% to 3.9%) | 188/200 (89.8% to 96.9%) |
| twostage->opus | 3/139 (0.4% to 6.2%) | 190/200 (91.0% to 97.6%) |

Secondary, not gated:

- **fullphoto alone:** 164/200 dog cleared, 2/139 blacklegged wrongly cleared, at $0.00035/photo
  — one third of frozen's tokens, matching phase A's estimate, but it clears fewer dog ticks
  than frozen (164 vs 167).
- **McNemar, frozen vs twostage:** blacklegged — frozen clears 0 twostage does not, twostage
  clears 2 frozen does not (`b277`, `b315`; both routes cleared `b286`), exact p = 0.5. Dog ticks — frozen clears
  0 twostage does not, twostage clears 7 frozen does not, exact p = 0.016: the twostage gain is
  entirely on dog ticks, and its blacklegged losses are the cost.
- **Canada/US:** no Canadian photo could be selected (Departures); US-only numbers equal the
  totals above.
- **Unclear-set sizes (stage 1):** frozen 171, fullphoto 173, twostage 162 of 339. Twostage
  escalates 173 photos (fullphoto unclear); the frozen judge clears 11 of them (`b041`, `b047`,
  `b069`, `b090`, `b161`, `b204`, `b207`, `b230`, `b237`, `b265`, `b286` — 10 dog ticks, 1
  blacklegged), leaving 162 for Opus versus frozen's 171. The twostage->opus unclear set is a
  strict subset of frozen's.
- **Per-step clef-2 input tokens** (steps.csv): frozen_tile 1,054,623 over 339 calls (mean
  3,111); frozen_judge 388,536 over 339 calls (mean 1,146); fullphoto 489,794 over 339 calls
  (mean 1,445). Total 1,932,953 tokens, about $0.46 at $0.24/M.
- **Twostage margin distribution** (|p_clear − 0.60|, for furet `min_margin` reporting and hwo
  gate margins): median 0.286, quartiles 0.192 / 0.465, minimum 0.0003, maximum 0.585. The
  band 0.55–0.65 holds 11 of 339 photos, so the 0.60 cutoff sits on a thin slice of the
  distribution: few decisions are near the line, and nudging the cutoff would move few photos.
