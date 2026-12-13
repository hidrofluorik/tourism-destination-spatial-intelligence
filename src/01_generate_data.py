"""Membangun DATA SINTETIS (bukan kondisi aktual) untuk Proyek 25. Ganti dengan data asli (BPS/OSM/GeoBoundaries) bila ada."""
import numpy as np, pandas as pd, geopandas as gpd, shapely
from shapely.geometry import box, Point
from lib import RAW

rng = np.random.default_rng(25)
BBOX = (108.40, -6.95, 108.75, -6.62)   # sekitar Cirebon (sintetis)

# --- Layer wilayah: 12 polygon Voronoi tak beraturan ---
seeds = np.column_stack([rng.uniform(BBOX[0], BBOX[2], 12), rng.uniform(BBOX[1], BBOX[3], 12)])
vor = shapely.voronoi_polygons(shapely.MultiPoint(seeds), extend_to=box(*BBOX))
polys = [p.intersection(box(*BBOX)) for p in vor.geoms]
polys = [next(p for p in polys if p.contains(Point(s))) for s in seeds]   # sel Voronoi yang memuat seed-nya
w = gpd.GeoDataFrame({
    "kode_wilayah": [f"W{i:02d}" for i in range(1, 13)],
    "nama_wilayah": [f"Wilayah {i:02d}" for i in range(1, 13)],
    "jumlah_penduduk": rng.integers(40_000, 220_000, 12)}, geometry=polys, crs=4326)
w.to_file(RAW / "wilayah.geojson", driver="GeoJSON")

# --- Destinasi: 120 titik (+3 sengaja di luar wilayah) ---
kat = ["Pantai", "Budaya & Sejarah", "Alam", "Kuliner", "Religi", "Taman Rekreasi", "Belanja"]
kat_p = [.15, .18, .17, .17, .12, .11, .10]
kat_base = dict(zip(kat, [9000, 5000, 6000, 12000, 7000, 11000, 15000]))
kat_harga = dict(zip(kat, [10, 15, 12, 0, 0, 40, 0]))   # ribu rupiah
wil_w = rng.dirichlet(np.ones(12) * .7); wil_w[:2] = [.02, .015]; wil_w /= wil_w.sum()  # 2 wilayah sepi destinasi
wil_att = rng.uniform(.6, 1.6, 12); wil_att[:2] = [3.2, 2.6]  # tapi sangat menarik per destinasi

def rand_in(poly):
    x0, y0, x1, y1 = poly.bounds
    while True:
        p = Point(rng.uniform(x0, x1), rng.uniform(y0, y1))
        if poly.contains(p): return p

dest = []
for i in range(120):
    wi = rng.choice(12, p=wil_w); p = rand_in(w.geometry[wi]); k = rng.choice(kat, p=kat_p)
    dest.append((f"D{i+1:03d}", f"Destinasi {k.split()[0]} {i+1:03d}", k, p.y, p.x, wi))
for j in range(3):  # di laut / luar batas
    dest.append((f"D{121+j}", f"Destinasi Luar {j+1}", "Pantai", -6.55 - .02*j, 108.5 + .05*j, -1))

season = np.array([.9, .8, 1.0, 1.3, 1.0, 1.2, 1.35, 1.1, .85, .9, .85, 1.4])
rows = []
for did, nm, k, la, lo, wi in dest:
    base = kat_base[k] * rng.lognormal(0, .5) * (wil_att[wi] if wi >= 0 else 1)
    rate0 = np.clip(rng.normal(4.2, .35), 2.8, 4.9)
    harga = max(0, kat_harga[k] + rng.integers(-5, 15)) if kat_harga[k] else 0
    for m in range(12):
        s = season[m] * (1.3 if k == "Pantai" and m in (5, 6) else 1)
        rows.append([did, nm, k, la, lo, f"2025-{m+1:02d}-01",
                     int(base * s * rng.lognormal(0, .15)),
                     round(float(np.clip(rate0 + rng.normal(0, .12), 1, 5)), 2), harga * 1000])
df = pd.DataFrame(rows, columns=["id_destinasi", "nama", "kategori", "latitude", "longitude",
                                 "bulan", "kunjungan", "rating", "harga_tiket"])

# --- Kotoran data sengaja (untuk latihan cleaning) ---
ix = rng.choice(len(df), 40, replace=False)
df.loc[ix[:8], ["latitude", "longitude"]] = np.nan
df.loc[ix[8:13], "latitude"] = 95.0
df.loc[ix[13:20], "kunjungan"] = np.nan
df.loc[ix[20:23], "kunjungan"] = -100
df.loc[ix[23:27], "rating"] = 7.5
df.loc[ix[27:30], "kategori"] = "  pantai "
df = pd.concat([df, df.sample(15, random_state=1)], ignore_index=True)
df.to_csv(RAW / "dataset.csv", index=False)
print("SINTETIS:", df.shape, "| wilayah:", len(w))
