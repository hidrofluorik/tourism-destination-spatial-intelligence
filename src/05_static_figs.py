"""Gambar statis (Matplotlib) untuk laporan & presentasi -> output/fig_*.png"""
import pandas as pd, geopandas as gpd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lib import PROC, OUT
h = gpd.read_file(PROC / "hasil_analisis.geojson"); t = pd.read_csv(PROC / "destinasi_titik.csv")
o = pd.read_csv(PROC / "observasi_berwilayah.csv", parse_dates=["bulan"])
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
h.plot(ax=ax[0], column="kunjungan_per_destinasi", cmap="YlOrRd", legend=True, edgecolor="k", linewidth=.6,
       missing_kwds={"color": "#e0e0e0", "label": "tanpa destinasi"}, legend_kwds={"shrink": .7, "label": "kunjungan/destinasi"})
for r in h.itertuples(): ax[0].annotate(f"{r.nama_wilayah[-2:]}\n(n={r.n_destinasi})", (r.geometry.centroid.x, r.geometry.centroid.y), ha="center", fontsize=7)
ax[0].set_title("Kunjungan per destinasi"); ax[0].set_axis_off()
h.plot(ax=ax[1], color="#f2f2f2", edgecolor="k", linewidth=.6)
ax[1].scatter(t.longitude, t.latitude, s=12, c="#d95f0e"); ax[1].set_title("Sebaran 123 destinasi (3 di luar wilayah)"); ax[1].set_axis_off()
plt.tight_layout(); plt.savefig(OUT / "fig_peta.png", dpi=160); plt.close()
b = h[h.n_destinasi > 0].sort_values("kunjungan_per_destinasi", ascending=False)
fig, ax = plt.subplots(figsize=(6, 3.8))
ax.bar(b.nama_wilayah.str[-2:], b.kunjungan_per_destinasi / 1000, color=["#d95f0e" if a else "#bdbdbd" for a in b.andal])
for i, n in enumerate(b.n_destinasi): ax.text(i, b.kunjungan_per_destinasi.iloc[i] / 1000 + 8, f"n={n}", ha="center", fontsize=8)
ax.set_ylabel("Ribu kunjungan / destinasi"); ax.set_xlabel("Wilayah (abu-abu: n<3)"); ax.set_title("Kunjungan per destinasi"); plt.tight_layout()
plt.savefig(OUT / "fig_bar.png", dpi=160); plt.close()
m = o.groupby(o.bulan.dt.month).kunjungan.sum() / 1e6
fig, ax = plt.subplots(figsize=(6, 3.8)); ax.plot(m.index, m.values, marker="o", color="#d95f0e")
ax.set_xticks(range(1, 13)); ax.set_ylabel("Juta kunjungan"); ax.set_xlabel("Bulan 2025"); ax.set_title("Tren bulanan"); plt.tight_layout()
plt.savefig(OUT / "fig_tren.png", dpi=160); plt.close()
k = o.dropna(subset=["kode_wilayah"]).groupby("kategori").agg(n=("id_destinasi", "nunique"), v=("kunjungan", "sum"))
k = (k.v / k.n / 1000).sort_values()
fig, ax = plt.subplots(figsize=(6, 3.8)); ax.barh(k.index, k.values, color="#d95f0e"); ax.set_xlabel("Ribu kunjungan / destinasi")
ax.set_title("Per kategori"); plt.tight_layout(); plt.savefig(OUT / "fig_kategori.png", dpi=160); plt.close(); print("ok")
