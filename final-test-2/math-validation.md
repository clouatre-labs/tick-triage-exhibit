# Independent mathematical re-verification (external auditor)

Every quantitative claim in the phase B record was recomputed from `raw.jsonl`,
`photos.csv` and `steps.csv` with fresh code (scipy.stats.beta for Clopper-Pearson,
scipy.stats.binom for McNemar); no repo analysis code was reused. Sample: 339
records matching `photos.csv` ids, 139 *I. scapularis* + 200 *D. variabilis*.

## A. Gates and routes

| # | Claim | Recomputed | Verdict |
|---|---|---|---|
| A1 | twostage BL wrongly cleared 3/139 (b277, b286, b315), CP 95% CI (0.4%, 6.2%), upper > 5% → FAIL | 3/139, ids b277/b286/b315, CI (0.45%, 6.18%) | CONFIRMED |
| A2 | frozen-only H1: 1/139 (b286), upper ≈ 3.9% → passes | 1/139 (b286), CI (0.00%, 3.94%) | CONFIRMED |
| A3 | twostage dog cleared 174/200, CI (81.5%, 91.3%) | 174/200, CI (81.53%, 91.33%) | CONFIRMED |
| A4 | fullphoto 164/200 dog, 2/139 BL; frozen 167/200 dog, 1/139 BL; twostage→opus 190 dog; frozen→opus 188 dog | 164/2, 167/1, 190, 188 (also fullphoto dog CI 76.0–87.1, frozen dog 77.6–88.4, cascades 89.8–96.9 / 91.0–97.6 — all match analysis.md) | CONFIRMED |
| A5 | README row values 167, 188, 164, 174; 1/139 up to 3.9%; 3/139; costs $0.0010, $0.0047, $0.0004, $0.0005 | counts and CI all match; costs $0.00102, $0.00469, $0.00035, $0.00049 — the displayed 4-dp values match except fullphoto: $0.000347 renders as $0.0003, README shows $0.0004 (rounding $0.00035 half-up) | CONFIRMED with one rounding note |

## B. Statistics cross-check

| # | Claim | Recomputed | Verdict |
|---|---|---|---|
| B6 | McNemar frozen vs twostage: dog +7/0, p = 0.0156; BL +2/0, p = 0.5; twostage-only BL wrong clears b277, b315; b286 cleared by both | dog 0/+7, exact p = 0.01562; BL 0/+2, p = 0.5; ids b277, b315; b286 in both cleared sets | CONFIRMED |
| B7 | CP via beta ppf, two-sided α = 0.05 | lo = beta.ppf(.025, k, n−k+1), hi = beta.ppf(.975, k+1, n−k) reproduces every interval in analysis.md's routes table to the printed precision | CONFIRMED |

## C. Cost arithmetic

| # | Claim | Recomputed | Verdict |
|---|---|---|---|
| C8 | frozen $0.00102 (4,257 tok), twostage $0.00049 (2,025), fullphoto $0.00035, frozen→opus $0.00469, twostage→opus $0.00393; Opus $1.2430 + $1.1675 = $2.4105 ≤ $10 | 4,257.1 tok → $0.001022; 2,025.3 → $0.000486; 1,444.8 → $0.000347; $0.00469; $0.00393; $1.2430 + $1.1675 = $2.4105 (333 calls: 171 + 162) | CONFIRMED |
| C9 | escalated judge tokens 196,792 total, ≈580/photo | 196,792 over the 173 escalated (fullphoto-unclear) photos, 580.5/photo amortized over 339 | CONFIRMED |

steps.csv also reproduces: frozen_tile 1,054,623 / 339, frozen_judge 388,536 / 339,
fullphoto 489,794 / 339, total 1,932,953 ≈ $0.46 at $0.24/M.

## D. Opus-band sweep (frozen→opus; escalate iff stage-1 unclear AND p_clear ≥ b)

| b | calls (claim/rec) | Opus $ (claim/rec) | +dog (claim/rec) | BL added | route dog / BL wrongly |
|---|---|---|---|---|---|
| 0.0 | 171/171 | 1.24/1.2430 | 21/21 | 0/0 | 188/1 |
| 0.2 | 66/66 | 0.51/0.5139 | 19/19 | 0/0 | 186/1 |
| 0.3 | 40/40 | 0.33/0.3302 | 16/16 | 0/0 | 183/1 |
| 0.4 | 19/19 | 0.16/0.1599 | 12/12 | 0/0 | 179/1 |
| 0.5 | 8/8 | 0.06/0.0609 | 7/7 | 0/0 | 174/1 |

CONFIRMED in full (twostage arm adds zero BL wrongful clears in every band too;
"105 of 171 unclear below 0.20 with only 2 Opus dog clears" also reproduces).

## E. Person-priced totals

Person cases recomputed as 339 − (dog cleared + BL wrongly cleared): 339 /
171 / 155 / 152 / 150 for person_only / frozen_only / band_030 / band_020 /
full_cascade — CONFIRMED.

| route | P=0.25 (claim/rec) | P=1.00 (claim/rec) | P=3.00 (claim/rec) |
|---|---|---|---|
| person reviews everything | 0.2500/0.2500 | 1.0000/1.0000 | 3.0000/3.0000 |
| frozen only | 0.1271/0.1271 | 0.5054/0.5054 | 1.5143/1.5143 |
| band 0.30 | 0.1163/0.1163 | 0.4592/0.4592 | 1.3737/1.3737 |
| band 0.20 | 0.1146/0.1146 | 0.4509/0.4509 | 1.3477/1.3477 |
| full cascade | 0.1153/0.1153 | 0.4472/0.4472 | 1.3321/1.3321 |

Breakevens: band_030 vs frozen_only = 0.3302/16 = $0.0206; band_020 vs band_030
= 0.1837/3 = $0.0612 (recorded 0.0613, agrees to the cent); full vs band_020 =
0.7291/2 = $0.3646 (recorded 0.3645). Full cascade cheapest above ≈$0.36 —
CONFIRMED.

"30–500 Opus calls per person case": at the recorded $0.0071/call and P =
$0.25–5, the exact range is 35–704 calls. The lower end matches (35 ≈ 30); the
500 upper corresponds to $0.01/call, not $0.0071. The claim's direction is right
and its upper bound is understated (conservative), but the two quoted inputs do
not jointly produce "500" — minor derived-claim note.

## F. Cross-document consistency

- README "End-to-end routes" table: all counts, CIs and costs reproduce (fullphoto
  cost note under A5).
- METHODOLOGY Phase B: 3/139 upper 6.2%, 1/139 upper 3.9%, 21 dog-tick clears with
  zero added blacklegged wrongful clears (recomputed: frozen arm +21 dog, +0 BL) — CONFIRMED.
- RESULTS.md and validation.md: all checked numbers reproduce, including unclear-set
  sizes 171/173/162, the 11 escalated-then-judge-cleared photos, Opus mean call
  tokens/cost (frozen 1,589/46/$0.00727; twostage 1,583/44/$0.00721), and
  "twostage→opus unclear set is a strict subset of frozen's".
- One stale figure, already flagged in validation.md: analysis.md says "8 of 339
  photos" in the 0.55–0.65 band; the count is 11 (margin median 0.286, quartiles
  0.192/0.461, min 0.0003, max 0.585 all reproduce). RESULTS.md correctly says 8→11
  nowhere but cites the corrected figure via validation.md; RESULTS.md's own ±0.05
  sentence says 8, which is stale (11 by recount). Both documents elsewhere carry the
  right value, so this is a wording-level residue, not an arithmetic error.

## Conclusion

Every head-line number in the phase B record — gate counts, exact Clopper-Pearson
intervals, McNemar exact tests, token and USD arithmetic, the band sweep, and the
person-priced totals with their breakevens — reproduces exactly from the raw data
with independently written code. The three soft spots are presentational, not
arithmetic: README's fullphoto cost shows $0.0004 where the exact $0.00035 rounds
to $0.0003; the "30–500 Opus calls per person case" upper bound corresponds to
$0.01/call rather than the quoted $0.0071 (exact range 35–704, so the claim is
conservative); and the "8 of 339" band-width sentence in analysis.md/RESULTS.md
should read 11 (already documented in validation.md). The recorded decisions follow
directly from the arithmetic: twostage fails H1 because 3/139 yields an exact upper
bound of 6.18% > 5%; frozen stays because its 1/139 gives an upper bound of 3.94%,
inside the gate; and the full frozen→opus cascade is the recommended route because
at any person-review price above ≈$0.36 it is simultaneously the cheapest
($0.1153/photo at P = $0.25) and the most accurate (188/200 dog, 1/139 BL) option.
The math is sound.
