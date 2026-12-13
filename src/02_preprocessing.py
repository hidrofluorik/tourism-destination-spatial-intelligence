"""Cleaning + validasi CRS -> data/processed/destinasi_bersih.csv"""
import json, pandas as pd
from lib import RAW, PROC, clean_observations, load_wilayah

df = pd.read_csv(RAW / "dataset.csv")
bersih, log = clean_observations(df)
w = load_wilayah()
log["crs_wilayah"] = str(w.crs); log["tipe_geometri"] = list(w.geom_type.unique())
log["kode_unik"] = bool(w.kode_wilayah.is_unique)
log["wilayah_valid"] = bool(w.is_valid.all())
# polygon bertumpang tindih?
from itertools import combinations
log["pasangan_polygon_overlap"] = sum(a.intersection(b).area > 1e-12 for a, b in combinations(w.geometry, 2))  # termasuk polygon identik
bersih.to_csv(PROC / "destinasi_bersih.csv", index=False)
json.dump(log, open(PROC / "log_cleaning.json", "w"), indent=2, default=str)
print(json.dumps(log, indent=2, default=str))
