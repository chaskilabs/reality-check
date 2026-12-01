# Reality Check v1 — validation results (2026-12-01)

Pre-registration: `PREREG_V1.md` (commit 6f404d8); code committed before running (aec0cb3).
Post-run fixes, declared: `run_tape.py` crashed on tape lines whose `k` had no `:` — those lines are now skipped, and the DOWN token name is hard-coded as `DOWN` (the key format seen in every file). Neither change touches a rule or threshold. The tape set is 19 files (09-04 → 10-01), as pre-registered.

## Test S1 — seeded errors, fresh seeds 100–139: bars NOT met
| Check | Detection | False alarms |
|---|---|---|
| C1 look-ahead | 100% | 0% everywhere ✅ |
| C2 costs (v1 gate) | **82.5%** ❌ (was 100%) | 0% everywhere ✅ (was 32–45%) |
| C3 overfit/selection | 100% | **20% on S6** ❌ |
Verdict accuracy: S1 92.5%, S2 95%, S3–S5 100%, **S6 72.5%** ❌.
Reading: the significance gate fixed C2's false alarms but now misses cost-killed strategies whose gross edge is not significant on its own (t < 2). C3 stays conservative: a true Sharpe ~1.8 strategy picked from 20 tries over 6 years is rejected 1 time in 5.

## Test O1 — 201 predictors: unchanged ❌ (O1, O2), ✅ O3 (86% of placebos FAIL)
Only C4 changed (fires on 12 predictors instead of 34). PASS vs FAIL retention unchanged: 0.39 vs 0.44.

## Test P — fill realism on our Polymarket tapes: P1 and P2 NOT met
Signal: Binance move ≥ 0.05% in 2 s → buy that side at the current best ask (first per window). 1,325 fills (5m 659, 15m 666).
- Reachable at +250 ms: **54%** (5m 59%, 15m 48%). P1 bar (< 50%) ❌.
- PnL per share: naive +152.9 total (+0.115 per fill), realistic +82.2 → **realistic = 54% of naive** (overstatement 1.9×). P2 bar (< 50%) ❌.
- Fees not modelled (not in the pre-registration).

**The important reading:** the live audition in Sep 2026 with real money reached **2.6%** of signals (4/152), against 29–38% in our earlier simulation. The tape-based C5 says 54%. So a latency-aware check on a real tape still **overstates reachability by ~20×** against live trading. Price-at-+250 ms misses what kills real fills: order build/sign/post time, other takers hitting the same stale ask first, queue and size, and the tape's own receive lag. **A fill check from public data alone cannot certify fills; only a live probe can.**

## What is validated (for public claims)
- C1 look-ahead detection: 100% detection, 0% false alarms, on two independent seed sets (synthetic).
- C3 detection of best-of-many selection: 100% (synthetic), conservative on honest few-trial strategies.
- Placebo rejection: 86–87% of 114 non-replicating academic signals.

## What is NOT validated
- Predicting which strategies survive (O1, O2 fail in v0 and v1).
- C2 cost check at the 90% bar (trade-off between false alarms and misses).
- C5 fill realism from tape alone: understates the live gap by an order of magnitude.
