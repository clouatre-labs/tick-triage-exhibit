# Phase B results — end-to-end routes on fresh photos

Registered question: does the two-stage clef-2 route match the frozen route's accuracy at lower
cost, and do the Opus cascades deliver Opus-class accuracy at lower cost? 339 photos (139
blacklegged, 200 dog, all US — see Departures), one pass, cutoff 0.60, all numbers in
`analysis.md`.

## The reading

**H1 fails: twostage wrongly cleared 3 of 139 blacklegged ticks (95% interval 0.4% to 6.2%,
upper end above the 5% gate).** All three are pale-sheen errors, described below. The
replacement rule is doing exactly what it was registered to do — the escalation answer replaces,
never ORs — and that is the failure mode: when fullphoto wrongly clears a blacklegged tick, the
escalation is never consulted, so twostage inherits fullphoto's clear (2 photos) on top of
frozen's own miss (1 photo).

**H2 passes: twostage cleared 87.0% of dog ticks (81.5% to 91.3%).** McNemar against frozen is
one-sided: 7 additional dog ticks cleared, 0 lost (exact p = 0.016). Every one of the 7 is a
photo whose tile+judge call stayed unclear but whose fullphoto call read the pale shield
correctly. The escalation band is real and it leans the safe way on dog ticks.

**H3 passes: twostage costs $0.00049/photo against frozen's $0.00102** (2,025 vs 4,257 clef-2
input tokens) — half the cost, because the expensive 9-tile sweep never runs when fullphoto
clears. Phase A's fullphoto estimate (about one third of baseline tokens) survives here.

**H4 passes: twostage->opus cleared 190 dog ticks, frozen->opus 188 — within the registered
margin of 2.** Both cascades reach Opus-class clears (about 95%) on a decision rule that sends
only still-unclear photos to Opus.

**H5 passes: twostage->opus $0.00393/photo against frozen->opus $0.00469** (Opus on 162 vs 171
photos; total Opus spend $2.41, well under the $10 cap). Cheaper *and* two dog ticks better —
but it carries the three wrongly cleared blacklegged ticks, so the H1 failure, not the cost, is
what blocks deployment of the twostage routes as registered. On this evidence the frozen and
frozen->opus routes remain the safe choice for a person's queue: they wrongly cleared 1
blacklegged tick in 139; every twostage variant cleared 3.

For furet and hwo: the escalation band around 0.60 is thin (11 of 339 photos within ±0.05), and
twostage's median decision margin is 0.286; see `analysis.md` for the full distribution.

## Hand review (AI review by the runner agent, per the protocol's stated convention)

Every blacklegged tick wrongly cleared by twostage, and every frozen-vs-twostage disagreement,
viewed at full resolution:

Wrongly cleared blacklegged:

- **b277** (partially engorged female on red fabric): a large metallic blue-grey sheen covers
  the scutum region and reads as cream marbling; the tawny swollen body behind it fits the dog
  engorged description. fullphoto cleared it, so twostage cleared without escalating; the
  frozen->opus Opus call on the zoom crop did *not* clear it.
- **b286** (small dark tick on white paper beside a ruler): strong glare and white speckling at
  the body edges mimic pale streaking. The frozen judge itself cleared it (frozen's only
  blacklegged miss); fullphoto was unclear but the escalated judge cleared it again, so
  twostage cleared too. Both routes cleared it at stage 1, so no Opus call ever happened
  for this photo.
- **b315** (blurry tick on weathered wood): out of focus, with a pale blue-white flash sheen
  across the mid-body that reads as ornamentation. fullphoto cleared; twostage cleared without
  consulting Opus; frozen->opus Opus did not clear it.

All nine frozen-vs-twostage disagreements (twostage clears, frozen does not):

- **b002** (dog female, close-up on carpet): silvery sheen on the shield at a steep angle;
  fullphoto read it, tile+judge stayed unclear.
- **b120** (dog, macro on white plastic): iridescent blue-white marbling partly washed out by
  flash reflections.
- **b123** (dog, tiny tick on a printed roadside-services page inside a car): faint pale lines
  on the back, small in frame.
- **b148** (dog on ridged plastic): a large specular highlight beside the tick; the pale central
  scutum streak survives the glare in the full photo but not in the tile the zoom step picked.
- **b160** (dog on white crystalline surface): dark scutum with scattered bluish-white
  speckles; easy to read as unornamented in isolation.
- **b243** (dog female on skin): textbook white-and-cream marbling; the clearest correct clear
  of the set.
- **b257** (dog, glossy dark tick on white paper): back so dark the ornamentation is nearly
  invisible; only faint glints near the head give it away.
- **b277** and **b315**: the two wrongly cleared blacklegged ticks above.

No photo shows an error the routing rule caused beyond the replacement rule itself: in every
disagreement the information was present in the full photo; the zoom path was the one that
missed it. The three blacklegged misses, conversely, are all full-photo glare errors that the
zoom+judge path resisted (b277, b315) or caught only after a fresh judge call (b286).

## Departures

1. **Sample shortfall (affects H1's denominator).** The protocol registered 200 photos per
   species from Canada and the US. Canada contributed zero: every openly licensed Canadian
   photographer of either species on GBIF (102 for *I. scapularis*, 130 for *D. variabilis*) is
   already in the practice set, the hidden set, the early pilot, or the published final test,
   which the protocol excludes by name. The US *I. scapularis* pool was then exhausted at 139
   unique fresh photographers across all available years (2011–2026); there are no unnamed
   candidates to fall back on. Two adaptations of `final-test/select_photos.py` were made
   before selection and are committed with it: the inherited blanket exclusion of every
   photographer who has ever recorded in Canada (2,404 names, not required by this protocol)
   was dropped, and the year fallback was extended from 2023 down to 2005. Neither recovers a
   single Canadian photographer; the 139 maximum stands. H1 is therefore evaluated as the
   registered interval criterion on n = 139 (the gate fails on the interval either way).
2. **Opus spend $2.41 against the protocol's roughly $0.6 estimate**, because the unclear sets
   were far larger than the estimated ~80 photos (171 and 162 of 339). The $10 cap was
   respected; no arm is incomplete.
3. **The hand review is by the runner agent itself** (not Claude Opus), following the
   protocol's stated convention that the review is done by an AI agent and listed here.
4. **Smoke-test photos retained.** The three smoke-test photos (`b000`–`b002`) were judged once
   during the smoke test and kept in `raw.jsonl`; they were never re-judged, so the one-pass
   rule holds.

## Opus-band sweep (post-hoc, offline, no new calls)

Opus was called on every stage-1-unclear photo (171 frozen, 162 twostage), but
the unclear pool is dominated by confidently blacklegged photos: 105 of
frozen's 171 unclear photos score below 0.20, and Opus added only 2 dog clears
across those 105 calls. Sweeping the escalation rule (call Opus only when the
stage-1 `p_clear` is at least `b`) over the stored answers, frozen->opus:

| band `b` | Opus calls | Opus $ | +dog clears | BL added by Opus | route: dog cleared / BL wrongly |
|---|---|---|---|---|---|
| 0.00 (as run) | 171 | $1.24 | 21 | 0 | 188 / 1 |
| 0.20 | 66 | $0.51 | 19 | 0 | 186 / 1 |
| 0.30 | 40 | $0.33 | 16 | 0 | 183 / 1 |
| 0.40 | 19 | $0.16 | 12 | 0 | 179 / 1 |
| 0.50 | 8 | $0.06 | 7 | 0 | 174 / 1 |

Opus added no blacklegged wrongful clear in any band in either arm; the
cascades' blacklegged risk equals stage 1's own. A `b = 0.30` policy makes
77% fewer Opus calls for 91.5% dog clears (183/200) instead of 94% (188/200),
at about $0.0020 end-to-end per photo instead of $0.0047. The band is chosen
post hoc on this sample; a fresh confirmation run stays the discipline before
deployment. Post-hoc, like the final test's cascade estimate.

### Total cost with person review priced (correction of the above)

Per-photo Opus cost is not the right objective: an unclear photo sent to a
person costs a professional review (P), anchored at roughly $0.25-5 per case
(eTick identifies by professionals; 2026 annotation benchmarks price expert
labels at $0.20-5 and trained in-house reviewers around $0.30 per label).
Pricing person cases in, total cost per photo (339-photo run):

| route | P=$0.25 | P=$1.00 | P=$3.00 |
|---|---|---|---|
| person reviews everything | $0.2500 | $1.0000 | $3.0000 |
| frozen only | $0.1271 | $0.5054 | $1.5143 |
| band 0.30 | $0.1163 | $0.4592 | $1.3737 |
| band 0.20 | $0.1146 | $0.4509 | $1.3477 |
| full cascade (as run) | $0.1153 | $0.4472 | $1.3321 |

Breakevens: band 0.30 beats frozen-only above P = $0.02; band 0.20 beats it
above P = $0.06; the full cascade beats band 0.20 above P = $0.36. At any
realistic expert-review price the full cascade is simultaneously the cheapest
and the most accurate route, and every Opus call that clears a dog tick
removes a person case worth 35-700 Opus calls at the recorded $0.0071 mean call cost. `hwo judge` on the same
accounting: `opus_needed` noul 0.942; policy choice band_0.20 (0.488, low
confidence) as the min-max option; full-cascade robustness 1.75/3. Recorded
choice, pending the post-hoc caveat above: **frozen + full cascade**, with
the 0.20 band as the documented cost lever if P is ever measured below
$0.36.
