"""Test P (PREREG_V1.md): fill realism on local Polymarket BTC 5m/15m tapes. Writes results/tape_v1.json."""
import bisect, collections, glob, gzip, json, os, sys
from rc import check_fills

ROOT = os.environ.get("TAPES_DIR", "tapes")  # our raw tapes (not published)
FILES = sorted(glob.glob(f"{ROOT}/ireland_tapes_*/ticks_*.jsonl.gz") + glob.glob(f"{ROOT}/ireland_tapes_*/ticks/ticks_*.jsonl.gz"))
CAD = {"5m": 300, "15m": 900}
MOVE, LOOKBACK_MS, LAT = 0.0005, 2000, 250.0


def run_day(path):
    tob = collections.defaultdict(lambda: ([], []))  # (k, ws) -> (times, asks)
    upbid = {}                                       # (cad, ws) -> (t, bb, ba) last UP tob
    sigs, done, dq, keys = [], set(), collections.deque(), collections.Counter()
    with gzip.open(path, "rt") as f:
        for line in f:
            d = json.loads(line)
            s = d.get("s")
            if s == "pm" and d.get("e") == "tob":
                k, ws, t = d["k"], d["ws"], d["t"]
                keys[k] += 1
                if k.count(":") != 1:  # parse fix: skip malformed keys (counted in keys)
                    continue
                if d.get("ba") is not None:
                    ts, a = tob[(k, ws)]; ts.append(t); a.append(d["ba"])
                cad, side = k.split(":")
                if side == "UP":
                    upbid[(cad, ws)] = (t, d.get("bb"), d.get("ba"))
            elif s == "bn" and d.get("a") and d.get("b"):
                t, mid = d["t"], (d["a"] + d["b"]) / 2
                dq.append((t, mid))
                while dq and dq[0][0] < t - LOOKBACK_MS:
                    dq.popleft()
                mv = mid / dq[0][1] - 1
                if abs(mv) >= MOVE:
                    for cad, L in CAD.items():
                        ws = int(t / 1000 // L * L); age = t / 1000 - ws
                        if 60 <= age <= L - 60 and (cad, ws) not in done:
                            done.add((cad, ws)); sigs.append((t, cad, ws, "UP" if mv > 0 else "DOWN"))
    down_name = "DOWN"  # parse fix: keys are 5m:UP/5m:DOWN; malformed keys skipped above

    def ask_at(key, t):
        ts, a = tob.get(key, ([], []))
        i = bisect.bisect_right(ts, t) - 1
        return a[i] if i >= 0 else None

    fills, skipped = [], collections.Counter()
    for t, cad, ws, side in sigs:
        key = (f"{cad}:{side if side == 'UP' else down_name}", ws)
        a0 = ask_at(key, t)
        if a0 is None or a0 >= 0.99:
            skipped["no_ask_or_ge_0.99"] += 1; continue
        last = upbid.get((cad, ws))
        if not last or last[0] / 1000 < ws + CAD[cad] - 5:
            skipped["no_settlement"] += 1; continue
        _, bb, ba = last
        if bb is not None and bb >= 0.9: up_won = True
        elif ba is not None and ba <= 0.1: up_won = False
        else: skipped["ambiguous_settlement"] += 1; continue
        payoff = 1.0 if (side == "UP") == up_won else 0.0
        fills.append({"t_ms": t, "token": key, "price": a0, "payoff": payoff, "cad": cad})
    return fills, ask_at, skipped, len(sigs), dict(keys)


def main():
    allrows, tot_skip, per_day = [], collections.Counter(), []
    for p in FILES:
        fills, ask_at, sk, nsig, keys = run_day(p)
        rep = check_fills(fills, ask_at, LAT)
        for f in fills:
            a = ask_at(f["token"], f["t_ms"] + LAT)
            allrows.append({**{k: v for k, v in f.items() if k != "token"}, "day": os.path.basename(p)[6:14],
                            "ask_after": a, "reachable": a is not None and a <= f["price"]})
        tot_skip.update(sk)
        per_day.append({"day": os.path.basename(p)[6:14], "signals": nsig, **rep.metrics})
        print(per_day[-1], dict(sk), file=sys.stderr)
    n = len(allrows); r = sum(x["reachable"] for x in allrows)
    naive = sum(x["payoff"] - x["price"] for x in allrows)
    real = sum(x["payoff"] - x["price"] for x in allrows if x["reachable"])
    out = {"files": len(FILES), "fills": n, "reachable": r, "reachable_share": r / n if n else None,
           "naive_pnl_per_share_total": naive, "realistic_pnl_total": real,
           "naive_pnl_per_fill": naive / n if n else None,
           "realistic_over_naive": real / naive if naive > 0 else None,
           "by_cadence": {c: {"fills": sum(x["cad"] == c for x in allrows),
                              "reachable_share": (sum(x["reachable"] for x in allrows if x["cad"] == c) /
                                                  max(1, sum(x["cad"] == c for x in allrows)))} for c in CAD},
           "skipped": dict(tot_skip)}
    out["P1_met"] = out["reachable_share"] is not None and out["reachable_share"] < 0.5
    out["P2_applicable"] = naive > 0
    out["P2_met"] = (real < 0.5 * naive) if naive > 0 else None
    os.makedirs("results", exist_ok=True)
    json.dump({"summary": out, "per_day": per_day, "rows": allrows}, open("results/tape_v1.json", "w"), indent=1, default=str)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
