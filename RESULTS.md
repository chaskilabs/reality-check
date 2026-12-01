# Reality Check v0 — validation results (2026-12-01)

Pre-registration: `PREREG.md` (commit 09397f1). Code committed before running (next commit). One post-run fix: a pandas attribute error in the summary line of `run_osap.py` (`df.explode("flags").flags` → `["flags"]`); it crashed before any number was printed and changes no computation.

## Test S — seeded errors: bars NOT met
| Check | Detection on its type | False alarms where it should not fire |
|---|---|---|
| C1 look-ahead | 100% (S3) | 0% on all other types ✅ |
| C2 costs | 100% (S4) | **32.5% on S2 no-edge, 45% on S3** ❌ — fires whenever gross Sharpe is a small positive by chance |
| C3 overfit/selection | 100% (S5 best-of-200) | 0% on S1; **17.5% on S6 (clean edge, N=20)** ❌ — realised Sharpe 1.1–1.4 over 6y with 20 trials is genuinely ambiguous |
| C4 in-sample decay | — | fires on noise (part of S1 5% and S6 misses) — no significance test |

Verdict accuracy: S1 95%, S2–S5 100%, **S6 72.5%** ❌.

## Test O — 201 published predictors (Open Source Asset Pricing 2026.10): primary NOT met
- Median post-publication retention R = 0.39; only 40% keep ≥ half of their in-sample return (consistent with the literature).
- **O1 ❌** Tool PASS (60) vs FAIL (141): mean R 0.39 vs 0.44, diff −0.05, 95% CI [−0.20, +0.09]. Hold-up rate 32% vs 43%. The verdict does not predict who survives.
- **O2 ❌** Spearman with R: DSR z −0.015, in-sample t-stat −0.025; diff CI [−0.02, +0.04]. Neither predicts decay.
- **O3 ✅** 87% of 114 placebos FAIL.

## Reading
1. In-sample statistics (t-stat, deflated Sharpe, decay inside the sample) do not tell which published strategies keep working. Decay after publication looks broadly uniform (~60% lost) and is not visible from the backtest alone.
2. The tool reliably catches **mechanical** errors it was built for (look-ahead 100/0; selection from many trials 100%), but C2 and C4 have false-alarm problems that need a significance gate.
3. Validated claims we can make today: look-ahead detection (synthetic only); placebo rejection. Not validated: "tells you whether your strategy will work".

## Next (v1, needs a new pre-registration)
- C2 fires only if gross Sharpe is significant (t ≥ 2); C4 needs a significance test.
- Layer 3: Leo's own backtests vs live outcomes (fill realism — the differentiator).
- Layer 4: predictions on the 16 forward-paper strategies, resolved 2027-01-05.
