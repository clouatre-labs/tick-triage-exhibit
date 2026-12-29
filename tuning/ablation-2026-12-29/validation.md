# Validation: clef ablation phase A (independent recomputation)

Scorer: independent recompute from raw `predict.practice.json` / `report.json` / `photos.csv` only. No model calls. Method note: `predict.practice.json` records hold only case-level forward-pass aggregates (`id`, `label`, `p_clear`, `tokens`, `calls`) — `tuning/score.py` writes only the un-mirrored list — so **mirror stability cannot be recomputed from the prediction files**; stability values below are verified against each arm's own `report.json` `mirror_stability` field (path 2 of the two allowed). Everything else (missed, cleared, AUC, tokens, errors, labels) is recomputed from raw records.

## Per-arm recomputed table (CUTOFF 0.60, n=150, 75/75)

Recomputed missed/cleared/AUC/tokens from records; stability from `report.json`; score = 60·clr/75 + 20·(auc−.5)/.5 + 10·stab + 10·min(1,(20000−tok)/15000), zeroed if missed > 1 (gate passed for all arms: max blacklegged p_clear < 0.60 everywhere).

| # | Arm | Miss | Clear | AUC (rec) | Stab (report) | Tok (rec) | Score (rec) | results.md | Δ |
|---|---|---|---|---|---|---|---|---|---|
| 0 | wording (rerun, via arms 6/8 files) | 0 | 65 | 0.9872 | 0.980 | 4,270 | 91.29 | 91.3 | 0 |
| 1 | fullphoto | 0 | 62 | 0.9810 | 0.987 | 1,453 | 88.71 | 88.7 | 0 |
| 2 | gridphoto | 0 | 55 | 0.9817 | 0.953 | 1,549 | 82.80 | 82.8 | 0 |
| 3 | zoom4 | 1 | 30 | 0.8987 | 0.927 | 2,606 | 59.22 | 59.2 | 0 |
| 4 | zoom4-flash | 0 | 25 | 0.8542 | 0.947 | 2,606 | 53.64 | 53.6 | 0 |
| 5 | zoom4-omni | 0 | 4 | 0.8256 | 0.993 | 2,600 | 36.15 | 36.2 | −0.05 (rounding) |
| 6 | nativeres | 0 | 65 | 0.9872 | 0.980 | 4,270 | 91.29 | 91.3 | 0 |
| 7 | wording-male | 0 | 59 | 0.9844 | 0.940 | 4,313 | 85.98 | 86.0 | 0 |
| 8 | tilemargin (ungated) | 0 | 65 | 0.9872 | 0.980 | 4,270 | 91.29 | 91.3 | 0 |

Arm 0 note: `tuning/methods/wording/predict.practice.json` as committed is the **published** run (recomputed: 0 missed, **64** cleared, AUC 0.9872, tok 4,270 — matching `report.json` `dev_score` 90.4, stab 0.973). The rerun's 65-cleared records exist only in the cache-identical arm 6/8 files; the runner's departure (d) restore is confirmed (see §8). Results.md's arm-0 row is therefore a rerun figure backed by arms 6/8, not by the wording file.

Costs: recomputed as 2·tokens·rate ($0.24/M clef-2/flash, $0.15/M omni, photo + mirror): 0.00205 / 0.00070 / 0.00074 / 0.00125 / 0.00125 / 0.00078 / 0.00205 / 0.00207 / 0.00205 — all match results.md exactly.

## 1. Labels

Record `label` uses `blacklegged`/`other`; photos.csv uses species names. Mapping blacklegged→*Ixodes scapularis*, other→*Dermacentor variabilis* holds for **all 150 records in all 9 files**. Zero mismatches. Finding: none (scheme difference only).

## 2. Completeness and errors

150 records per arm, unique ids, every record has `p_clear`/`label`/`tokens`/`calls`; **zero `err` records in any arm** — confirms the runner's 0-error claim. `calls` = 2 per photo in every arm.

## 3. tilemargin sweep

From `margin_list_all_150_zoom_calls` (150 values, aligned to forward zoom calls by photo order — reproduces the claimed cleared counts exactly): min **0.0180** ✓; median 0.96815 → **0.968** ✓ (report.json's internal `margin_median` 0.9686 is slightly off its own list; the claimed 0.968 is correct); p90 **0.9894 ≈ 0.989** ✓ under nearest-rank (linear interpolation gives 0.9868 — method-sensitive, claimed value is a valid percentile).

Sweep (cutoff 0.60 AND margin ≥ m), recomputed missed/cleared: 0.05→(0,63), 0.10→(0,63), 0.15–0.30→(0,60), 0.35→(0,59), 0.40→(0,58), 0.45–0.50→(0,56) — **matches results.md exactly**; missed stays 0 and cleared only drops (65→56), confirming "no m improves". **Discrepancy (minor):** the sweep *scores* in results.md/report.json (79.7 … 74.1) omit the 10-point token component; with the full rubric they are 89.7, 89.7, 87.3, 86.5, 85.7, 84.1. Ranking is unchanged (all < 91.3), so the conclusion stands.

## 4. Cache discipline (arms 6/7/8)

`diff` of predict.py sources: arms 6, 7, 8 construct the zoom step (tiles, body, model) **byte-identically to wording**; the diffs are comments, a refactored `zoom()` helper, the male wording addition in the *judge* question (arm 7), margin computation (arm 8), and native judge crop (arm 6). Consistent with calls=2 and tokens 4,270 (arms 0/6/8) and 4,313 for arm 7 (+43 tokens = longer judge question only, zoom cached).

## 5. Departure (d) — nativeres premise

`tuning/methods/wording/predict.py` line 23:
`z=tmpdir+"/z.jpg"; im.crop(bx[int(a["answers"]["tile"]["choice"].split("_")[1])-1]).save(z,quality=93)`
— the judge crop is saved **directly with no resize** (only the 700 px tiles at line 21 use `thumbnail`). The protocol's 768 px premise is indeed false; arm 6 is a cached baseline re-run as the runner states.

## 6. Leakage

Grep of all 8 new arm dirs and `tuning/ablation-2026-12-29/` for `hidden` / `predict.hidden` / set filtering: no code reference. No predict.py selects a set; all scoring ran on practice only. `tuning/methods/wording/predict.hidden.json` is pre-existing (published) and untouched by this branch.

## 7. Restore verification

`git status --porcelain` clean. `git diff origin/main HEAD -- tuning/methods/wording/` is **empty** — committed wording predict.practice.json and report.json are identical to origin/main. Branch is `feat/ablation-phase-a`.

## 8. Commit hygiene (2dba678..69786fe)

- `69786fe` feat(tuning): record ablation phase A results… — signature `G` (valid GPG), Signed-off-by present, touches only `tuning/ablation-2026-12-29/results.md`
- `91df579` feat(tuning): implement eight ablation arms… — signature `G`, Signed-off-by present, touches only the 8 new arm dirs (24 files)
Both conventional-format; no photos.csv, no final-test/, no hidden files.

## 9. Prose cross-checks

fullphoto guard list empty (`guarded_photo_ids: []`) ✓; omni cleared 4/75, stab 0.993 ✓; zoom4 missed 1 ✓ (max BL p_clear crosses 0.60 exactly once); gridphoto 55/75 ✓; published wording 64 vs rerun 65 explained in the table note ✓.

## Finalist verdict

Arms 0/6/8 tie at 91.3 with identical tokens (4,270) and calls (2/photo); tie-break (fewer tokens, then requests) cannot separate them because 6/8 are byte-identical pipelines through the shared cache. Selecting the existing frozen **wording** method follows from the protocol decision rule. Caveat carried forward: the arm-0 rerun figure is evidenced via the arm 6/8 files, not by a stored wording rerun record.

**Overall: CONFIRMED, with one minor discrepancy (margin-sweep scores understate by the 10-point token component; ranking unaffected) and one method note (stability verified from report.json, not recomputable from prediction files).**
