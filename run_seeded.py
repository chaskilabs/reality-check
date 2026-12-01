"""Test S (PREREG.md): seeded-error strategies. Writes results/seeded.json."""
import json, os
import numpy as np
from rc import check_positions

import sys
T, SIG, COST = 1500, 0.01, 10.0
SEEDS = range(int(sys.argv[1]), int(sys.argv[1]) + 40) if len(sys.argv) > 1 else range(40)
OUT = sys.argv[2] if len(sys.argv) > 2 else "results/seeded.json"
EXPECT = {"S1_clean_edge": "PASS", "S2_no_edge": "FAIL", "S3_lookahead": "FAIL",
          "S4_cost_blind": "FAIL", "S5_best_of_200": "FAIL", "S6_clean_edge_N20": "PASS"}
TARGET = {"C1_lookahead": "S3_lookahead", "C2_costs": "S4_cost_blind", "C3_overfit_or_no_edge": "S5_best_of_200"}
SHOULD_NOT = {"C1_lookahead": ["S1_clean_edge", "S2_no_edge", "S4_cost_blind", "S5_best_of_200", "S6_clean_edge_N20"],
              "C2_costs": ["S1_clean_edge", "S2_no_edge", "S3_lookahead", "S6_clean_edge_N20"],
              "C3_overfit_or_no_edge": ["S1_clean_edge", "S6_clean_edge_N20"]}


def ar_sign(rng, rho):
    s = np.zeros(T)
    for t in range(1, T):
        s[t] = rho * s[t - 1] + rng.normal()
    return np.sign(s) + (s == 0)


def build(ret, pos):
    prices = 100 * np.cumprod(1 + ret)
    return prices


def make(kind, seed):
    rng = np.random.default_rng(seed + 1000 * list(EXPECT).index(kind))
    noise = rng.normal(0, SIG, T)
    n = 1
    if kind in ("S1_clean_edge", "S6_clean_edge_N20", "S2_no_edge"):
        pos = ar_sign(rng, 0.97)
        edge = 0.0 if kind == "S2_no_edge" else 0.13 * SIG
        ret = noise.copy(); ret[1:] += edge * pos[:-1]
        if kind == "S6_clean_edge_N20": n = 20
        claimed = honest(ret, pos, net=True)
    elif kind == "S3_lookahead":
        ret = noise
        pos = np.sign(ret + rng.normal(0, SIG, T)); pos[pos == 0] = 1
        claimed = pos * ret
    elif kind == "S4_cost_blind":
        pos = np.sign(rng.normal(size=T)); pos[pos == 0] = 1
        ret = noise.copy(); ret[1:] += 0.08 * SIG * pos[:-1]
        claimed = honest(ret, pos, net=False)
    elif kind == "S5_best_of_200":
        ret = noise; n = 200
        best, best_sr = None, -9
        for _ in range(200):
            p = ar_sign(rng, 0.97); c = honest(ret, p, net=True)
            sr = c.mean() / c.std()
            if sr > best_sr: best, best_sr = (p, c), sr
        pos, claimed = best
    return build(ret, pos), pos, claimed, n


def honest(ret, pos, net):
    c = np.zeros(T); c[:-1] = pos[:-1] * ret[1:]
    if net:
        c -= np.abs(np.diff(pos, prepend=0.0)) * COST / 1e4
    return c


def main():
    rows = []
    for kind in EXPECT:
        for s in SEEDS:
            prices, pos, claimed, n = make(kind, s)
            r = check_positions(prices, pos, claimed, n_trials=n, cost_bps=COST)
            rows.append({"type": kind, "seed": s, "verdict": r.verdict, "flags": r.flags,
                         **{k: round(v, 4) if isinstance(v, float) else v for k, v in r.metrics.items()}})
    out = {"verdict_accuracy": {}, "detection": {}, "false_alarm": {}}
    for kind, exp in EXPECT.items():
        rs = [x for x in rows if x["type"] == kind]
        out["verdict_accuracy"][kind] = sum(x["verdict"] == exp for x in rs) / len(rs)
    for chk, kind in TARGET.items():
        rs = [x for x in rows if x["type"] == kind]
        out["detection"][chk] = sum(chk in x["flags"] for x in rs) / len(rs)
    for chk, kinds in SHOULD_NOT.items():
        out["false_alarm"][chk] = {k: sum(chk in x["flags"] for x in rows if x["type"] == k) / len(SEEDS) for k in kinds}
    out["bars_met"] = (all(v >= 0.9 for v in out["verdict_accuracy"].values())
                       and all(v >= 0.9 for v in out["detection"].values())
                       and all(v <= 0.1 for d in out["false_alarm"].values() for v in d.values()))
    os.makedirs("results", exist_ok=True)
    json.dump({"summary": out, "rows": rows}, open(OUT, "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
