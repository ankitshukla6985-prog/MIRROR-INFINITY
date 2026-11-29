# MIRROR ∞ — Decision Crash-Test Laboratory

A Streamlit prototype for exploring precomputed MIRROR simulation outputs.

## Important status
This starter application visualizes exported results. It does **not** yet execute the complete Kaggle simulation engine from the web interface. The scenario controls are deliberately disabled until the real engine is connected.

## 1. Export files from Kaggle

Create the following folder in this project:

```text
data/
```

Copy these files from your Kaggle output directory:

### Required
- `obligation_waterfall_summary.csv`
- `obligation_waterfall_monthly.csv`

### Recommended
- `waterfall_forensic_tests.csv`
- `waterfall_forensic_policy_metrics.csv`
- `waterfall_forensic_paired_policy_comparison.csv`
- `waterfall_forensic_disruption_by_policy.csv`
- `waterfall_forensic_report.json`
- `financial_baseline_audit.csv`

The app detects the required files automatically. Optional reports populate the corresponding pages when present.

## 2. Run locally

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install and run:
```bash
pip install -r requirements.txt
streamlit run app.py
```

## 3. Publish to GitHub

1. Create a new public GitHub repository named `mirror-infinity`.
2. Upload `app.py`, `requirements.txt`, `README.md`, `.gitignore`, and the `data/` folder with the exported CSV/JSON files.
3. Do not upload API keys, passwords, private datasets, or notebook secrets.

## 4. Deploy to Streamlit Community Cloud

1. Open https://share.streamlit.io/
2. Sign in with GitHub.
3. Select **Create app**.
4. Choose your `mirror-infinity` repository.
5. Select branch `main`.
6. Set main file path to `app.py`.
7. Deploy.
8. Open the public app URL in an incognito/private browser window to verify access.

## 5. Kaggle export helper

Run this at the end of your Kaggle notebook after Cell 15:

```python
import os
import shutil

SOURCE = "/kaggle/working/MIRROR_INFINITY/data/model_integrity_v01"
DEST = "/kaggle/working/mirror_deploy_data"

os.makedirs(DEST, exist_ok=True)

FILES = [
    "obligation_waterfall_summary.csv",
    "obligation_waterfall_monthly.csv",
    "waterfall_forensic_tests.csv",
    "waterfall_forensic_policy_metrics.csv",
    "waterfall_forensic_paired_policy_comparison.csv",
    "waterfall_forensic_disruption_by_policy.csv",
    "waterfall_forensic_report.json",
    "financial_baseline_audit.csv",
]

for filename in FILES:
    src = os.path.join(SOURCE, filename)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(DEST, filename))
        print("EXPORTED:", filename)
    else:
        print("NOT FOUND (optional or export from another folder):", filename)

print("Export folder:", DEST)
```

Download the `mirror_deploy_data` folder from Kaggle's Output panel, then place its contents inside this project's `data/` folder.

Note: `financial_baseline_audit.csv` may be stored in a different output folder in your notebook. If so, copy it separately from its actual location.

## 6. Before submission

- Verify the app loads without errors.
- Verify all displayed values come from your exported CSV files.
- Test the public link in a private browser window.
- Record the demo from the deployed app.
- State clearly that simulation evidence is conditional and is not real-world safety certification.
