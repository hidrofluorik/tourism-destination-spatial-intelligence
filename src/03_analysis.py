"""Spatial join + agregasi + klasifikasi -> hasil_analisis.csv/.geojson"""
import json, numpy as np, pandas as pd
from lib import PROC, load_wilayah, join_wilayah, aggregate

df = pd.read_csv(PROC / "destinasi_bersih.csv", parse_dates=["bulan"])
w = load_wilayah()
obs, titik = join_wilayah(df, w)
tanpa = titik[titik.kode_wilayah.isna()]
print("Destinasi tanpa wilayah:", len(tanpa), list(tanpa.id_destinasi))
obs.to_csv(PROC / "observasi_berwilayah.csv", index=False)
titik.drop(columns="geometry").to_csv(PROC / "destinasi_titik.csv", index=False)

hasil = aggregate(obs, w)
# Kuadran: kunjungan per destinasi vs jumlah destinasi (median sebagai batas, hanya wilayah berdestinasi)
ok = hasil.n_destinasi > 0
mk, md = hasil.loc[ok, "kunjungan_per_destinasi"].median(), hasil.loc[ok, "n_destinasi"].median()
def kuadran(r):
    if r.n_destinasi == 0: return "Tanpa destinasi"
    hi_k, hi_n = r.kunjungan_per_destinasi >= mk, r.n_destinasi >= md
    return {(True, False): "Kunjungan tinggi / destinasi sedikit", (True, True): "Kunjungan tinggi / destinasi banyak",
            (False, True): "Kunjungan rendah / destinasi banyak", (False, False): "Kunjungan rendah / destinasi sedikit"}[(hi_k, hi_n)]
hasil["kuadran"] = hasil.apply(kuadran, axis=1)
hasil.to_file(PROC / "hasil_analisis.geojson", driver="GeoJSON")
hasil.drop(columns="geometry").to_csv(PROC / "hasil_analisis.csv", index=False)

# Perbandingan pola: peringkat total vs per destinasi
h = hasil[ok].copy()
h["rank_total"] = h.kunjungan.rank(ascending=False); h["rank_per_dest"] = h.kunjungan_per_destinasi.rank(ascending=False)
print(h[["nama_wilayah", "n_destinasi", "kunjungan", "kunjungan_per_destinasi", "rank_total", "rank_per_dest", "andal", "kuadran"]]
      .sort_values("rank_per_dest").round(1).to_string(index=False))
kat = obs.dropna(subset=["kode_wilayah"]).groupby("kategori").agg(n=("id_destinasi", "nunique"), kunjungan=("kunjungan", "sum"))
kat["per_dest"] = kat.kunjungan / kat.n; print(kat.sort_values("per_dest", ascending=False).round(0))
bln = obs.groupby(obs.bulan.dt.month).kunjungan.sum(); print(bln)
print("Spearman rank total vs per-dest:", round(h.rank_total.corr(h.rank_per_dest, method="spearman"), 2))
kpi = {"n_destinasi": int(h.n_destinasi.sum()), "kunjungan": int(hasil.kunjungan.sum()),
       "rating": round(float(obs.dropna(subset=["kode_wilayah"]).drop_duplicates("id_destinasi").id_destinasi.map(
           obs.groupby("id_destinasi").rating.mean()).mean()), 2), "tanpa_wilayah": int(len(tanpa)),
       "median_kunjungan_per_dest": round(float(mk)), "median_n_dest": float(md)}
json.dump(kpi, open(PROC / "kpi.json", "w"), indent=2); print(kpi)
