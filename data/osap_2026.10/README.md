# Open Source Asset Pricing — Data Release 2026.10 (external validation set)

Downloaded 2026-12-01 from the official Hugging Face dataset `OpenSourceAP/CrossSection`, branch `Data-Release-2026.10`
(linked from https://www.openassetpricing.com/data/). Cite: Chen & Zimmermann (2022), "Open Source Cross-Sectional Asset Pricing", Critical Finance Review.

Purpose: ground-truth set for validating the Backtest Reality Check — predict, from in-sample data only, which strategies decay after publication.

| File | sha256 (first 16) | Content |
|---|---|---|
| PredictorLSretWide.parquet | fc01df25d4383153 | Monthly long-short returns, 212 predictors, 1926-01 → 2025-12 |
| PredictorPortsFull.parquet | 76599d94beab94cc | Full portfolio returns per predictor (quantiles, N long/short) |
| PlaceboPortsFull.parquet | 8dc456ba220c4baf | 114 "placebos": signals that did not replicate / not significant → known negatives |
| PredictorSummary.xlsx / PlaceboSummary.xlsx | 69bb3bcbbeadaec6 / e0a445539272dc36 | Summary stats |
| SignalDoc.csv | 0ceb11020c2138c2 | Per signal: publication Year, SampleStartYear/EndYear of original paper, OP t-stat, category |
| Release Notes 2026.10.md | b349234f44b93df2 | Release notes |

Key: for each signal, original-paper sample = in-sample; months after `Year` (publication) = post-publication ground truth.
Not downloaded: firm-level characteristics (~5 GB) and daily portfolios — not needed for v0.
Raw data stays out of git (third-party data; re-download with `fetch_data.py`).
