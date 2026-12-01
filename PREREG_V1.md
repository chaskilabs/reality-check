# Pre-registration — Reality Check v1 (amendment to PREREG.md)

Frozen 2026-12-01, committed BEFORE any v1 result. v0 results stand as published in RESULTS.md and are not re-scored.

## Changes from v0 (motivated by v0 misses, declared before re-testing)
- **C2 costs** fires only if gross t-stat ≥ 2 (then: net mean ≤ 0 or net Sharpe < 0.5 × gross Sharpe). Rationale: v0 fired on noise.
- **C4 in-sample decay** fires only if late-third mean < 0.5 × early mean AND one-sided Welch t-test late < early has p < 0.05.
- C1, C3 unchanged.
- **New C5 fill realism** (fills mode): input = claimed fills (time, token, claimed price) + a quote tape + latency L. A fill is reachable if the best ask at time + L is ≤ the claimed price. Reports reachable share and PnL with unreachable fills dropped.

## Test S1 — seeded errors, fresh seeds
Same generator and bars as PREREG.md Test S, but seeds 100–139 (never run before). Bars: detection ≥ 90%, false alarms ≤ 10%, verdict accuracy ≥ 90% per type.

## Test O1 — rerun on the 201 predictors
Same definitions. Only C4 changed for returns mode, so O is re-reported for completeness; the v0 failure of O1/O2 stands, and a v1 "pass" on O would not be claimed as prediction of decay unless both O1 and O2 bars are met.

## Test P — fill realism on Leo's Polymarket tapes (real market data)
Data: local tick tapes `EC2_BACKUPS/ireland_tapes_*/ticks_*.jsonl.gz` (19 days, 2026-09-04 → 10-01), BTC 5m and 15m Up/Down.
- **Signal (fixed):** Binance mid moves ≥ 0.05% within the last 2.0 s (receive-time), window age between 60 s and (length − 60 s). Up move → buy UP, down move → buy DOWN. The first signal per window only.
- **Naive backtest fill:** best ask of that token at the signal's receive time (last tob at or before). Skip if none or ask ≥ 0.99.
- **Realistic fill (C5):** L = 250 ms (our measured taker delay). Reachable if the last tob ask at t + L is ≤ the naive ask.
- **Settlement:** last UP tob of the window: bid ≥ 0.9 → UP won; ask ≤ 0.1 → DOWN won; else excluded.
- **P1:** reachable share < 50%.
- **P2:** if naive total PnL per share > 0, realistic total PnL (unreachable = 0) < 50% of naive.
Disclosure: this test is NOT blind. We already know from the live audition (Sep 2026: 4 of 152 signals reachable, 2.6%, vs 29–38% in simulation) that the gap exists. Test P shows the C5 mechanism on real market data and its order of magnitude; it is not evidence the tool predicts anything new.

## Publication rule
Unchanged: a capability is called validated only where its bar is met; every miss is published.
