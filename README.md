# Backtest Reality Check: validation record

We tried to build a tool that tells a trader whether a backtest is real. Before offering it, we tested it against cases with known answers and **pre-registered every pass/fail bar before running anything**. It failed more bars than it passed. This repo is the full record.

Write-up: https://chaskilabs.com/research/backtest-lie-detector/

## Results in one table
| Test | What | Outcome |
|---|---|---|
| S (synthetic, 240 strategies × 2 seed sets) | Planted look-ahead, ignored costs, best-of-200 selection | Look-ahead 100% caught, 0% false alarms. Best-of-200 100% caught. Cost check: v0 too many false alarms, v1 misses 1 in 6. Honest few-trial strategy rejected 1 in 5. **Bars not met.** |
| O (201 published academic strategies, OSAP 2026.10) | Predict post-publication survival from in-sample only | Median strategy keeps 39% of in-sample return. **Neither our checks nor the in-sample t-stat predict which survive.** 86–87% of 114 non-replicating placebos rejected. |
| P (1,325 fills on our own prediction-market tapes) | Latency-aware fill check (250 ms) | Says 54% reachable; real-money trading of a similar signal reached 2.6%. **Tape-based check overstates reality ~20×.** |

## Files
- `PREREG.md`, `PREREG_V1.md`: pre-registrations, committed before the results they govern.
- `rc.py`: the checks (C1 look-ahead, C2 costs, C3 deflated Sharpe, C4 in-sample decay, C5 fill reachability).
- `run_seeded.py`, `run_osap.py`, `run_tape.py`: the three tests. `RESULTS.md`, `RESULTS_V1.md`: readings, with every post-run fix declared.
- `results/`: raw outputs.

## Reproduce
```
uv run --no-project --with huggingface_hub python fetch_data.py
uv run --no-project --with numpy --with scipy --with pandas --with pyarrow python run_seeded.py 100 results/seeded_v1.json
uv run --no-project --with numpy --with scipy --with pandas --with pyarrow python run_osap.py results/osap_v1.json
```
Test P needs our raw order-book tapes, which are not published (size); its per-fill outputs are in `results/tape_v1.json`.

Academic data: Chen & Zimmermann (2022), "Open Source Cross-Sectional Asset Pricing", Critical Finance Review. Not redistributed here.

Not investment advice. Chaski Labs · hello@chaskilabs.com
