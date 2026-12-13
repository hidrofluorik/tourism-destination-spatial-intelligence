"""Fungsi bersama: pembersihan, spatial join, agregasi (dipakai skrip, notebook, dan dashboard)."""
from pathlib import Path
import numpy as np
import pandas as pd
import geopandas as gpd

ROOT = Path(__file__).resolve().parents[1]
RAW, PROC, OUT = ROOT / "data/raw", ROOT / "data/processed", ROOT / "output"
MIN_DEST = 3  # wilayah dengan destinasi < MIN_DEST ditandai "kurang andal"


def clean_observations(df):
    """Bersihkan data mentah. Mengembalikan (df_bersih, log)."""
    log = {"baris_awal": len(df)}
    df = df.copy()
    for c in ["latitude", "longitude", "kunjungan", "rating", "harga_tiket"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["bulan"] = pd.to_datetime(df["bulan"], errors="coerce")
    n = len(df); df = df.drop_duplicates(); log["duplikat_dibuang"] = n - len(df)
    n = len(df); df = df.dropna(subset=["id_destinasi", "bulan"]); log["tanpa_id_atau_waktu"] = n - len(df)

    # Koordinat: valid bila ada dan dalam rentang global
    valid = df.latitude.between(-90, 90) & df.longitude.between(-180, 180)
    log["koordinat_tidak_valid_baris"] = int((~valid).sum())
    koord = df[valid].groupby("id_destinasi")[["latitude", "longitude"]].median()
    df = df.drop(columns=["latitude", "longitude"]).merge(koord, left_on="id_destinasi",
                                                         right_index=True, how="left")
    n = len(df); df = df.dropna(subset=["latitude", "longitude"])
    log["baris_dibuang_tanpa_koordinat_sama_sekali"] = n - len(df)
    # (baris dg koordinat rusak diperbaiki dari koordinat valid destinasi yang sama)

    # Nilai tidak masuk akal -> NaN (bukan 0)
    neg = df.kunjungan < 0; log["kunjungan_negatif_jadi_NaN"] = int(neg.sum()); df.loc[neg, "kunjungan"] = np.nan
    bad = ~df.rating.between(1, 5) & df.rating.notna(); log["rating_di_luar_1_5_jadi_NaN"] = int(bad.sum()); df.loc[bad, "rating"] = np.nan
    log["kunjungan_kosong"] = int(df.kunjungan.isna().sum())
    df["kategori"] = df.kategori.str.strip().str.title()
    log["baris_akhir"] = len(df)
    return df.reset_index(drop=True), log


def load_wilayah():
    w = gpd.read_file(RAW / "wilayah.geojson")
    if w.crs is None:
        raise ValueError("CRS wilayah tidak diketahui")
    w = w.to_crs(4326)
    w["kode_wilayah"] = w.kode_wilayah.astype(str)
    utm = w.estimate_utm_crs()
    w["luas_km2"] = w.to_crs(utm).area / 1e6
    return w


def join_wilayah(df, wilayah):
    """Spatial join per DESTINASI (bukan per baris), lalu kembalikan ke tabel observasi."""
    dest = df.drop_duplicates("id_destinasi")[["id_destinasi", "latitude", "longitude"]]
    g = gpd.GeoDataFrame(dest, geometry=gpd.points_from_xy(dest.longitude, dest.latitude), crs=4326)
    j = gpd.sjoin(g, wilayah[["kode_wilayah", "geometry"]], how="left", predicate="within")
    j = j.drop_duplicates("id_destinasi")[["id_destinasi", "kode_wilayah"]]
    return df.merge(j, on="id_destinasi", how="left"), g.merge(j, on="id_destinasi")


def aggregate(obs, wilayah):
    """Agregasi per wilayah. Rasio = jumlah/jumlah (bukan rata-rata dari rasio)."""
    o = obs.dropna(subset=["kode_wilayah"])
    dest = o.groupby(["kode_wilayah", "id_destinasi"]).agg(rating=("rating", "mean")).reset_index()
    a = dest.groupby("kode_wilayah").agg(n_destinasi=("id_destinasi", "nunique"),
                                         rating_rerata=("rating", "mean")).reset_index()
    v = o.groupby("kode_wilayah").agg(kunjungan=("kunjungan", "sum")).reset_index()
    out = wilayah.merge(a, on="kode_wilayah", how="left").merge(v, on="kode_wilayah", how="left")
    out["n_destinasi"] = out.n_destinasi.fillna(0).astype(int)
    out["kunjungan"] = out.kunjungan.fillna(0)
    nd = out.n_destinasi.where(out.n_destinasi > 0)
    out["kunjungan_per_destinasi"] = out.kunjungan / nd
    out["destinasi_per_km2"] = out.n_destinasi / out.luas_km2
    out["kunjungan_per_km2"] = out.kunjungan / out.luas_km2
    out["kunjungan_per_1000_penduduk"] = out.kunjungan / out.jumlah_penduduk.where(out.jumlah_penduduk > 0) * 1000
    out["andal"] = out.n_destinasi >= MIN_DEST
    return out
