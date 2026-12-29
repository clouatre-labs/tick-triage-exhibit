# Phase B validation — independent recomputation

Validated by an agent independent of the runner, from `raw.jsonl`, `photos.csv`,
`steps.csv`, `analyse.py` and `run.py` on disk. No model calls. All intervals
recomputed with exact Clopper–Pearson (scipy beta ppf). `analyse.py` was rerun
and its output matches `analysis.md` line for line.

## 1. Completeness — CONFIRMED

`photos.csv`: 339 rows, 139 *Ixodes scapularis* + 200 *Dermacentor variabilis*,
all US. `raw.jsonl`: 339 records, ids exactly matching `photos.csv` (set
difference empty), no duplicate ids, all five route blocks present in every
record with required fields. Zero non-`stop` finishes, zero missing decisions,
zero `error` entries — consistent with the claim of zero photos sent to a
person for missing answers; a missing/error answer would have been countable
and none exists.

## 2. Gates H1–H5 — CONFIRMED (all five signed differences zero)

- **H1 FAIL as claimed:** twostage wrongly cleared 3/139 blacklegged
  (`b277`, `b286`, `b315`); exact 95% CI 0.4%–6.2%, upper above the 5% gate.
  Matches the claim exactly.
- **H2 PASS:** twostage cleared 174/200 dog ticks, CI 81.5%–91.3%, lower
  above 50%. Matches.
- **H3 PASS:** frozen 4,257 clef-2 input tokens/photo ($0.00102), twostage
  2,025 ($0.00049) at $0.24/M. Matches to the token.
- **H4 PASS:** frozen->opus 188, twostage->opus 190 dog clears; difference 2,
  within the registered margin. Matches.
- **H5 PASS:** frozen->opus $0.00469/photo, twostage->opus $0.00393/photo.
  Matches to the microdollar.
- Full route table (all five routes, both species, all CIs) matches
  `analysis.md` exactly. Signed differences: none.

## 3. Secondary recomputations — CONFIRMED (two prose nits, see §9 notes)

- frozen's own H1: 1/139 wrongly cleared (`b286`), CI 0.0%–3.9% (upper ~3.9%,
  would pass) — matches the claim.
- fullphoto alone: 164/200 dog cleared, 2/139 blacklegged wrongly cleared,
  $0.00035/photo — matches.
- McNemar frozen vs twostage: blacklegged frozen-only 0, twostage-only 2
  (`b277`, `b315`), exact p = 0.5; dog frozen-only 0, twostage-only 7
  (`b002`, `b120`, `b123`, `b148`, `b160`, `b243`, `b257`), exact p = 0.0156.
  The claimed "+7 dog / +2 BL wrong" reproduces. Note: the `analysis.md`
  McNemar bullet's prose says frozen clears b286 and twostage does not —
  in fact both cleared b286 (frozen-only count is 0, as the script's own
  output shows); the counts and p-values are correct, one sentence is wrong.
  `RESULTS.md`'s b286 line also says "Opus on the frozen crop did not clear
  it" — no Opus call exists for b286 (frozen cleared it, so it never
  escalated); the claim is unsupported, though it does not change any count.

## 4. Route-consistency invariants — CONFIRMED (no violations)

- (a) Wherever fullphoto cleared, twostage decision and `p_clear` equal
  fullphoto's: zero mismatches in 339.
- (b) Wherever fullphoto did not clear, twostage equals the frozen zoom+judge
  answer on that photo (`p_clear` identical to frozen's): zero mismatches.
  Read against the full frozen->opus cascade, 15 photos
  (`b057, b074, b105, b117, b151, b155, b170, b176, b214, b227, b279, b308,
  b320, b322, b326`) are uncleared by twostage's judge yet cleared by
  frozen->opus's Opus — this is by design (twostage escalates to judge only,
  then separately to Opus) and every one of the 15 is cleared by
  twostage->opus. Not a routing violation.
- (c) Every Opus-cleared photo was unclear in its stage-1 route: no
  violations.
- (d) Opus called on exactly the unclear sets: frozen 171, twostage 162,
  matching the claims.
- (e) twostage's unclear set ⊆ frozen's (strict subset; twostage escalates
  173 = fullphoto's unclear set, of which the frozen judge clears 11:
  `b041, b047, b069, b090, b161, b204, b207, b230, b237, b265, b286` —
  exactly the ids listed in `analysis.md`).

## 5. Cost — CONFIRMED

- `steps.csv`: frozen_tile 1,054,623 / 339 calls, frozen_judge 388,536 / 339,
  fullphoto 489,794 / 339; total 1,932,953 tokens ≈ $0.46 at $0.24/M — all
  match `analysis.md`. Escalated judge tokens 196,792 over 173 calls →
  twostage 2,025 tokens/photo. One nit: `analysis.md` prose says "196,681
  tokens" for the escalated judge calls; the true value is 196,792 (a
  111-token typo; every derived figure, including 580/photo and 2,025/photo,
  is computed from the correct value and is right).
- Opus from `raw.jsonl`: frozen arm 171 calls $1.2430, twostage arm 162 calls
  $1.1675, total $2.4105 — matches the claimed $2.41 and the $10 cap. Mean
  per-call $0.00727 / $0.00721, 1,589 in / 46 out tokens (frozen arm) — match.

## 6. Discipline — CONFIRMED with one stated limit

- **Seed 4211:** `select_photos.py` queries GBIF at run time, so the
  selection cannot be reproduced offline (and GBIF grows, so the script's own
  docstring says a later run may pick other photos; the committed
  `photos.csv` is the sample). Verified from `photos.csv` metadata instead:
  all-US, 2011–2026 years, CC0/CC BY/CC BY-SA only (87 CC0, 245 CC BY 4.0,
  7 CC BY-SA 4.0), no duplicate photo id and no duplicate photographer
  credit. The two registered adaptations are in the script's docstring:
  the inherited Canada-history exclusion dropped, year fallback extended to
  2005.
- **Overlap with earlier sets:** checked all 339 photographers' credits plus
  all observation ids and photo URLs against `tuning/photos.csv` (285 rows),
  `final-test/photos.csv` (400 rows) and the 160 observation ids in
  `tuning/early-pilot-observations.txt`: zero overlap by credit, observation
  id, and photo URL (this is a full check of ids/URLs, not only a spot check
  of names; the "hidden set" has no on-disk name list to check beyond these).

## 7. Hand review — CONFIRMED

All three wrongly cleared blacklegged ticks (`b277`, `b286`, `b315`) and all
nine frozen-vs-twostage disagreements (`b002`, `b120`, `b123`, `b148`, `b160`,
`b243`, `b257`, `b277`, `b315` — exactly the nine my recomputation finds) are
described in `RESULTS.md`, and the section is labelled "AI review by the
runner agent". Two wording issues are noted in §3: the b286 Opus sentence is
unsupported (no Opus call happened for b286), and b286 is not actually a
frozen-vs-twostage disagreement (both cleared it) — `RESULTS.md` correctly
lists it only under wrongly cleared, so the nine-id list is right.

## 8. Departures — CONFIRMED

All four claimed departures are documented in `RESULTS.md` and match the
data: (1) 139/200 blacklegged with zero Canadian photos (all 339 rows are
`US`), with both pre-selection adaptations described in the script and
results; (2) Opus spend $2.4105 vs the ~$0.6 estimate, cap respected;
(3) hand review by the runner agent rather than Claude Opus, per the
protocol's stated AI-review convention; (4) smoke photos `b000`–`b002`
present in `raw.jsonl`, each judged once (no duplicate answer records).

## 9. Commits e5e4cc3..2378d06 — CONFIRMED

Three commits (6f5c437, 1e8529a, 2378d06): all show `G` (good GPG signature)
and a `Signed-off-by` trailer (DCO). Subjects are conventional
(`feat(phase-b): …`, `fix(phase-b): …`). Paths touched:
`final-test-2/{raw.jsonl, steps.csv, RESULTS.md, analysis.md, run.py}` plus a
one-line `.gitignore` addition ignoring `final-test-2/review/` — outside
`final-test-2/` but a bookkeeping line for a final-test-2 artifact, not a
result. Caches (`final-test-2/cache/`), photos (`final-test-2/photos/`) and
`review/` are gitignored and not committed. Working tree clean before this
validation commit.

## Summary

Every gated and secondary number in `analysis.md` and `RESULTS.md` reproduces
exactly from the raw data. Three prose defects, none affecting any gate or
count: (a) `analysis.md` "196,681" should read 196,792 escalated-judge
tokens; (b) `analysis.md`'s McNemar bullet wrongly describes b286 as cleared
by frozen alone (both cleared it; counts and p-values are correct); (c)
`RESULTS.md`'s b286 line cites an Opus call that never happened. The
margin-band sentence "8 of 339 photos within ±0.05" reproduces as **11 of
339** by my count (median/quartiles/min/max all match, so the distribution is
right; the band count appears miscounted). None of these changes the gate
outcomes.
