"""Test O (PREREG.md): 212 published predictors, in-sample only -> post-publication retention. Writes results/osap.json."""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from rc import check_returns

D = "data/osap_2026.10/"
doc = pd.read_csv(D + "SignalDoc.csv")
ls = pd.read_parquet(D + "PredictorLSretWide.parquet")
ls["date"] = pd.to_datetime(ls["date"])
pl = pd.read_parquet(D + "PlaceboPortsFull.parquet")
pl = pl[pl.port == "LS"].copy(); pl["date"] = pd.to_datetime(pl["date"])


def n_trials(year):
    return int((doc["Year"] <= year).sum())


def split(series, row):
    s = series.dropna()
    is_ = s[(s.index.year >= row.SampleStartYear) & (s.index.year <= row.SampleEndYear)].values
    post = s[s.index.year >= row.Year + 1].values
    return is_, post


rows = []
ser = ls.set_index("date")
for _, row in doc[doc["Cat.Signal"] == "Predictor"].iterrows():
    if row.Acronym not in ser:
        continue
    is_, post = split(ser[row.Acronym], row)
    if len(is_) < 60 or len(post) < 60 or is_.mean() <= 0:
        continue
    rep = check_returns(is_, n_trials=n_trials(row.Year), ppy=12)
    R = float(np.clip(post.mean() / is_.mean(), -3, 3))
    t_is = is_.mean() / (is_.std(ddof=1) / np.sqrt(len(is_)))
    rows.append(dict(signal=row.Acronym, year=int(row.Year), n_is=len(is_), n_post=len(post), t_is=float(t_is),
                     dsr=rep.metrics["dsr"], dsr_z=rep.metrics["dsr_z"], n_trials=rep.metrics["n_trials"],
                     verdict=rep.verdict, flags=rep.flags, R=R, holds=R >= 0.5))
df = pd.DataFrame(rows)

rng = np.random.default_rng(7)
B = 10000
idx = rng.integers(0, len(df), (B, len(df)))
pas = (df.verdict == "PASS").values; R = df.R.values
d_boot, rho_boot = [], []
for i in idx:
    p, r = pas[i], R[i]
    d_boot.append(r[p].mean() - r[~p].mean() if p.any() and (~p).any() else np.nan)
    rho_boot.append(spearmanr(df.dsr_z.values[i], r)[0] - spearmanr(df.t_is.values[i], r)[0])
ci = lambda a: [float(np.nanpercentile(a, 2.5)), float(np.nanpercentile(a, 97.5))]

pre = []
for _, row in doc[doc["Cat.Signal"] == "Placebo"].iterrows():
    s = pl[pl.signalname == row.Acronym].set_index("date")["ret"]
    if s.empty:
        continue
    is_, _ = split(s, row)
    if len(is_) < 60:
        continue
    pre.append(check_returns(is_, n_trials=n_trials(row.Year), ppy=12).verdict)

out = {
    "n_predictors": len(df), "n_pass": int(pas.sum()), "n_fail": int((~pas).sum()),
    "median_R_all": float(np.median(R)), "holds_rate_all": float(df.holds.mean()),
    "O1_meanR_pass": float(R[pas].mean()), "O1_meanR_fail": float(R[~pas].mean()),
    "O1_diff": float(R[pas].mean() - R[~pas].mean()), "O1_ci95": ci(d_boot),
    "O1_holds_rate_pass": float(df.holds[pas].mean()), "O1_holds_rate_fail": float(df.holds[~pas].mean()),
    "O2_spearman_dsr_z": float(spearmanr(df.dsr_z, R)[0]), "O2_spearman_t_is": float(spearmanr(df.t_is, R)[0]),
    "O2_diff_ci95": ci(rho_boot),
    "O3_placebos": len(pre), "O3_fail_rate": float(np.mean([v == "FAIL" for v in pre])) if pre else None,
    "flag_counts": df.explode("flags")["flags"].value_counts().to_dict(),
}
out["O1_met"] = out["O1_ci95"][0] > 0
out["O2_adds_info"] = out["O2_diff_ci95"][0] > 0
out["O3_met"] = out["O3_fail_rate"] is not None and out["O3_fail_rate"] >= 0.8
os.makedirs("results", exist_ok=True)
json.dump({"summary": out, "rows": df.to_dict("records")}, open(sys.argv[1] if len(sys.argv) > 1 else "results/osap.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1))
