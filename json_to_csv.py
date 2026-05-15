import json
import pandas as pd

# =========================
# CONFIG
# =========================

INPUT_FILE = "thales_jobs_ai.json"
OUTPUT_FILE = "thales_jobs_ai.csv"

# =========================
# LOAD JSON
# =========================

with open(INPUT_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

# =========================
# CONVERSION → DataFrame
# =========================

df = pd.DataFrame(data)

# =========================
# EXPORT CSV
# =========================

df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")

print(f"CSV généré : {OUTPUT_FILE} ({len(df)} lignes)")