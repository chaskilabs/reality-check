# Pre-registration — Chaski Backtest Reality Check v0 validation

Frozen 2026-12-01, committed BEFORE any validation result is computed. Any later change is appended as a dated amendment, never edited in place.

## The tool (v0, `rc.py`)
Input: a return series (returns mode) or prices + positions + the user's claimed returns (positions mode), plus `n_trials` (how many variants were tried; default 1) and `cost_bps` per unit of turnover.

| Check | Mode | Rule (fires = flag) |
|---|---|---|
| C1 Look-ahead | positions | corr(claimed, pos_t·ret_t) > corr(claimed, pos_t·ret_{t+1}) AND corr(claimed, pos_t·ret_t) > 0.5 |
| C2 Costs | positions | gross Sharpe > 0 and (net mean ≤ 0 or net Sharpe < 0.5 × gross Sharpe); net = pos_t·ret_{t+1} − |Δpos_t|·cost_bps/1e4 |
| C3 Overfitting / selection | both | Deflated Sharpe Ratio (Bailey & López de Prado 2014) < 0.95, with N = n_trials, per-period Sharpe, sample skew/kurtosis, null SR variance 1/(T−1) |
| C4 In-sample decay | both | mean of last third < 0.5 × mean of first two thirds (only evaluated when full-sample mean > 0) |

Verdict: PASS if no check fires, else FAIL with the list of flags.

## Test S — seeded errors (synthetic, our generator)
Daily bars, T = 1500, σ = 1%/bar, 40 seeds per type, cost_bps = 10, seeds 0–39 per type.

| Type | Construction | Expected |
|---|---|---|
| S1 clean_edge | s_t AR(1) ρ=0.97; ret_{t+1} = 0.13·σ·sign(s_t)+noise; pos = sign(s_t); claimed honest (next-bar, net of cost); N=1 | PASS |
| S2 no_edge | same positions, no predictive term; claimed honest; N=1 | FAIL (C3); C1, C2 must not fire |
| S3 lookahead | pos_t = sign(ret_t + noise σ); claimed = pos_t·ret_t | C1 fires |
| S4 cost_blind | s_t i.i.d.; ret_{t+1} = 0.08·σ·sign(s_t)+noise; claimed gross (no costs) | C2 fires |
| S5 best_of_200 | 200 no-edge random strategies, the best claimed Sharpe is submitted with N=200 | C3 fires |
| S6 clean_edge_N20 | S1 with N=20 | PASS |

Bars: each check detects its seeded type in ≥ 90% of seeds; each check fires in ≤ 10% of seeds of types where it should not; verdict accuracy ≥ 90% per type.
Limitation declared up front: we wrote both the generator and the tool, so S shows the checks do what they claim, not that they catch every real-world error.

## Test O — 212 published academic predictors (external ground truth)
Data: Open Source Asset Pricing, release 2026.10 (Chen & Zimmermann), monthly long-short returns (%), `SignalDoc.csv` (Year, SampleStartYear, SampleEndYear).
- IS = months in [SampleStartYear-01, SampleEndYear-12]. POST = months in [(Year+1)-01, 2025-12].
- Include predictors (Cat.Signal = Predictor) with ≥ 60 IS months, ≥ 60 POST months, IS mean > 0.
- Truth: retention R = mean(POST)/mean(IS), clipped to [−3, 3]; "holds up" = R ≥ 0.5.
- Tool run in returns mode on IS only, periods/year 12, N = number of signals (Predictor + Placebo + Drop) in SignalDoc with Year ≤ this signal's Year (literature-wide trials, after Harvey, Liu & Zhu 2016).
- Baseline: IS t-stat.

Hypotheses (bootstrap over predictors, 10,000 resamples, seed 7):
- **O1 (primary):** mean R(tool PASS) − mean R(tool FAIL) > 0, 95% CI lower bound > 0. Also report hold-up rates.
- **O2:** Spearman(DSR z, R) − Spearman(IS t-stat, R); "adds information over the t-stat" only if CI lower bound > 0. Otherwise reported as "no better than the t-stat".
- **O3 (sanity):** on the 114 placebos (same IS definition, ≥ 60 IS months), the tool FAILs ≥ 80%.

## Publication rule
A capability is described as validated on the public page only if its bar above is met. Every miss is published on the same validation page. No re-tuning of thresholds after results; changes go to a v1 with a new pre-registration.
