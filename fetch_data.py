"""Download the Open Source Asset Pricing files used by run_osap.py into data/osap_2026.10/.
Data: Chen & Zimmermann, Open Source Cross-Sectional Asset Pricing (Hugging Face dataset OpenSourceAP/CrossSection,
branch Data-Release-2026.10). It is not redistributed here; please cite the authors.
Run:  uv run --no-project --with huggingface_hub python fetch_data.py"""
import os, shutil
from huggingface_hub import HfApi, hf_hub_download

REPO, REV, OUT = "OpenSourceAP/CrossSection", "Data-Release-2026.10", "data/osap_2026.10"
WANT = ["PredictorLSretWide.parquet", "PredictorPortsFull.parquet", "PlaceboPortsFull.parquet", "SignalDoc.csv"]
files = HfApi().list_repo_files(REPO, repo_type="dataset", revision=REV)
os.makedirs(OUT, exist_ok=True)
for w in WANT:
    match = [f for f in files if f.endswith(w)]
    if not match:
        raise SystemExit(f"{w} not found in {REPO}@{REV}")
    p = hf_hub_download(REPO, match[0], repo_type="dataset", revision=REV)
    shutil.copy(p, os.path.join(OUT, w))
    print("ok", w)
