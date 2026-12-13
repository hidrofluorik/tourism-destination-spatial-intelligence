"""Pembuat grafik Plotly + KPI + insight. Dipakai oleh 04_visualisasi.py dan dashboard/app.py.

Logika data/agregasi tidak berubah dari versi sebelumnya. Yang berubah: tema (lihat theme.py),
judul, label, hover, dan tambahan fungsi spearman_rank() untuk KPI korelasi.
"""
import json, os
import numpy as np, pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from lib import aggregate
import theme as T

# Basemap (butuh internet). Pilihan MAP_STYLE: "satelit" (default, citra Esri), "carto-positron", "open-street-map", "white-bg" (offline)
MAP_STYLE = os.environ.get("MAP_STYLE", "satelit")
_PX_STYLE = "white-bg" if MAP_STYLE == "satelit" else MAP_STYLE
_ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services"
_SAT_LAYERS = [
    dict(below="traces", sourcetype="raster", source=[f"{_ESRI}/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}"],
         sourceattribution="Imagery: Esri, Maxar, Earthstar Geographics"),
    dict(sourcetype="raster", source=[f"{_ESRI}/Reference/World_Boundaries_and_Places/MapServer/tile/{{z}}/{{y}}/{{x}}"], opacity=.9),
]


def _basemap(fig):
    if MAP_STYLE == "satelit":
        fig.update_layout(map_layers=_SAT_LAYERS)


def _halo(fig):
    """Lingkaran putih di bawah tiap titik agar warna kategori tetap terbaca di atas citra satelit."""
    under = [go.Scattermap(lat=tr.lat, lon=tr.lon, mode="markers", hoverinfo="skip", showlegend=False,
                           marker=dict(size=tr.marker.size, sizemode=tr.marker.sizemode,
                                       sizeref=(tr.marker.sizeref / 1.45 if tr.marker.sizeref else None),
                                       color="#FFFFFF", opacity=.95)) for tr in fig.data]
    n = len(fig.data)
    fig.add_traces(under)
    fig.data = fig.data[n:] + fig.data[:n]          # halo digambar paling bawah
CENTER = dict(lat=-6.785, lon=108.575)
NAMA_BLN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def filter_obs(obs, wilayah_sel=None, kategori_sel=None, bulan=(1, 12)):
    o = obs.copy()
    if wilayah_sel: o = o[o.kode_wilayah.isin(wilayah_sel)]
    if kategori_sel: o = o[o.kategori.isin(kategori_sel)]
    return o[o.bulan.dt.month.between(*bulan)]


def kpis(o):
    o = o.dropna(subset=["kode_wilayah"])
    d = o.groupby("id_destinasi").rating.mean()
    return dict(n=o.id_destinasi.nunique(), kunjungan=float(o.kunjungan.sum()),
                rating=float(d.mean()) if len(d) else float("nan"))


def fmt(x):
    return "-" if pd.isna(x) else f"{x:,.0f}".replace(",", ".")


def spearman_rank(h):
    """Korelasi Spearman antara peringkat kunjungan total dan kunjungan per destinasi (wilayah berdestinasi).
    Sama dengan perhitungan di 03_analysis.py, tetapi mengikuti filter yang aktif. NaN bila wilayah < 3."""
    x = h[h.n_destinasi > 0]
    if len(x) < 3:
        return float("nan"), len(x)
    r = x.kunjungan.rank(ascending=False).corr(x.kunjungan_per_destinasi.rank(ascending=False), method="spearman")
    return float(r), len(x)


def figures(obs, w, titik, **flt):
    o = filter_obs(obs, **flt)
    h = aggregate(o, w)
    gj = json.loads(h[["kode_wilayah", "geometry"]].to_json())
    h["status"] = np.where(h.n_destinasi == 0, "Tanpa destinasi (terfilter)",
                           np.where(h.andal, "Andal (n≥3)", "Kurang andal (n<3)"))
    cmap = T.cat_map(obs.kategori.dropna().unique())

    # 1. Peta titik destinasi
    t = o.dropna(subset=["kode_wilayah"]).groupby(["id_destinasi", "nama", "kategori", "latitude", "longitude"],
                                                  as_index=False).agg(kunjungan=("kunjungan", "sum"), rating=("rating", "mean"))
    f1 = px.scatter_map(t, lat="latitude", lon="longitude", color="kategori", size="kunjungan", size_max=26,
                        hover_name="nama", custom_data=["id_destinasi"],
                        hover_data={"kategori": True, "kunjungan": ":,.0f", "rating": ":.2f", "latitude": False, "longitude": False},
                        color_discrete_map=cmap, category_orders={"kategori": sorted(cmap)},
                        labels={"kategori": "Kategori", "kunjungan": "Kunjungan", "rating": "Rating"},
                        zoom=9, center=CENTER, map_style=_PX_STYLE,
                        title="Peta Sebaran Destinasi Wisata (ukuran titik = total kunjungan)")
    f1.update_traces(marker=dict(opacity=1))
    _halo(f1)

    # 2. Choropleth: kunjungan per destinasi per wilayah
    f2 = px.choropleth_map(h, geojson=gj, locations="kode_wilayah", featureidkey="properties.kode_wilayah",
                           color="kunjungan_per_destinasi", hover_name="nama_wilayah",
                           hover_data={"n_destinasi": True, "kunjungan": ":,.0f", "status": True, "kode_wilayah": False},
                           color_continuous_scale=T.SEQ_TEAL, zoom=9, center=CENTER, opacity=.8, map_style=_PX_STYLE,
                           labels={"kunjungan_per_destinasi": "Kunjungan / destinasi", "n_destinasi": "Jumlah destinasi",
                                   "kunjungan": "Total kunjungan", "status": "Keandalan"},
                           title="Intensitas Kunjungan per Destinasi menurut Wilayah (tanpa warna = tanpa destinasi)")
    f2.update_traces(marker_line_width=1.5, marker_line_color="#FFFFFF")
    f2.update_layout(coloraxis_colorbar=dict(
        title=dict(text="Kunjungan / destinasi", side="top", font=dict(size=11)), orientation="h", thickness=10, len=.26,
        x=.38, xanchor="left", y=.03, yanchor="bottom", tickformat=",.0f", tickfont=dict(size=10),
        bgcolor="rgba(8,11,28,.78)", borderwidth=1, bordercolor=T.LINE, outlinewidth=0))

    # 3. Treemap kategori > wilayah
    tm = o.dropna(subset=["kode_wilayah"]).merge(w[["kode_wilayah", "nama_wilayah"]], on="kode_wilayah")
    tm = tm.groupby(["kategori", "nama_wilayah"], as_index=False).kunjungan.sum()
    tm = tm[tm.kunjungan > 0]
    f3 = px.treemap(tm, path=["kategori", "nama_wilayah"], values="kunjungan", color="kategori",
                    color_discrete_map={**cmap, "(?)": T.MUTED}, title="Komposisi Kunjungan menurut Kategori dan Wilayah")
    f3.update_traces(marker=dict(line=dict(width=2, color="#050814")), textfont=dict(family=T.FONT, size=12, color="#06111F"),
                     texttemplate="<b>%{label}</b><br>%{value:,.0f}",
                     hovertemplate="<b>%{label}</b><br>%{parent}<br>Kunjungan: %{value:,.0f}<br>%{percentParent:.1%} dari induk<extra></extra>")

    # 4. Bar: kunjungan per destinasi (+ jumlah destinasi)
    b = h[h.n_destinasi > 0].sort_values("kunjungan_per_destinasi", ascending=False).copy()
    ia = b.index[b.andal]
    if len(ia): b.loc[ia[0], "status"] = "Tertinggi (andal)"      # sorotan amber untuk wilayah andal teratas
    f4 = px.bar(b, x="nama_wilayah", y="kunjungan_per_destinasi", color="status", text="n_destinasi",
                hover_name="nama_wilayah", custom_data=["kode_wilayah"],
                hover_data={"nama_wilayah": False, "kunjungan_per_destinasi": ":,.0f", "n_destinasi": True,
                            "kunjungan": ":,.0f", "status": True},
                color_discrete_map={"Andal (n≥3)": T.ACCENT, "Kurang andal (n<3)": T.MUTED, "Tertinggi (andal)": T.AMBER},
                labels={"kunjungan_per_destinasi": "Kunjungan / destinasi", "nama_wilayah": "", "n_destinasi": "Jumlah destinasi",
                        "kunjungan": "Total kunjungan", "status": "Keandalan"},
                title="Kunjungan per Destinasi menurut Wilayah (n = jumlah destinasi)")
    f4.update_traces(texttemplate="n=%{text}", textposition="outside", cliponaxis=False, textfont=dict(size=11, color=T.T2))
    f4.update_layout(bargap=.35, legend_title_text="", yaxis_tickformat=",.0f")

    # 5. Tren bulanan
    tr = o.groupby(o.bulan.dt.month).kunjungan.sum().reindex(range(1, 13)).reset_index()
    tr["Bulan"] = tr.bulan.map(lambda m: NAMA_BLN[m - 1])
    f5 = px.line(tr, x="Bulan", y="kunjungan", markers=True, labels={"kunjungan": "Kunjungan"},
                 title="Tren Kunjungan Bulanan 2025")
    f5.update_traces(line=dict(color=T.ACCENT, width=2.5), marker=dict(size=7, color=T.ACCENT),
                     fill="tozeroy", fillcolor="rgba(45,212,191,.16)", hovertemplate="%{x}: %{y:,.0f}<extra></extra>")
    if tr.kunjungan.notna().any():                              # tandai bulan puncak dengan amber
        pk = tr.loc[tr.kunjungan.idxmax()]
        f5.add_scatter(x=[pk.Bulan], y=[pk.kunjungan], mode="markers", showlegend=False,
                       marker=dict(size=12, color=T.AMBER, line=dict(color="#FFFFFF", width=2)),
                       hovertemplate="Puncak %{x}: %{y:,.0f}<extra></extra>")
    if tr.kunjungan.notna().any():
        lo = tr.loc[tr.kunjungan.idxmin()]
        f5.add_scatter(x=[lo.Bulan], y=[lo.kunjungan], mode="markers", showlegend=False,
                       marker=dict(size=12, color=T.BLUE, line=dict(color="#FFFFFF", width=2)),
                       hovertemplate="Terendah %{x}: %{y:,.0f}<extra></extra>")
    f5.update_layout(hovermode="x unified", yaxis=dict(rangemode="tozero", tickformat=",.0f", title_text="Kunjungan"),
                     xaxis_title_text="")

    # 6. Kunjungan per destinasi menurut kategori (hanya dashboard)
    kt = o.dropna(subset=["kode_wilayah"]).groupby("kategori").agg(n=("id_destinasi", "nunique"), v=("kunjungan", "sum")).reset_index()
    kt["per_dest"] = kt.v / kt.n
    kt = kt.sort_values("per_dest")
    f6 = px.bar(kt, x="per_dest", y="kategori", orientation="h", color="kategori", color_discrete_map=cmap, text="n",
                hover_data={"per_dest": ":,.0f", "n": True, "v": ":,.0f", "kategori": False},
                labels={"per_dest": "Kunjungan / destinasi", "n": "Jumlah destinasi", "v": "Total kunjungan", "kategori": ""},
                title="Kunjungan per Destinasi menurut Kategori")
    f6.update_traces(texttemplate="n=%{text}", textposition="outside", cliponaxis=False, textfont=dict(size=11, color=T.T2))
    f6.update_layout(showlegend=False, bargap=.3, xaxis_tickformat=",.0f", xaxis_title_text="Kunjungan / destinasi")

    # Gaya peta bersama (judul di kiri atas, legend di kanan atas untuk HTML mandiri)
    for f in (f1, f2):
        f.update_layout(margin=dict(l=0, r=0, t=52, b=0),
                        legend=dict(title_text="Kategori", orientation="v", x=.99, xanchor="right", y=.98, yanchor="top"))
    for f in (f1, f2): _basemap(f)
    return dict(f1=f1, f2=f2, f3=f3, f4=f4, f5=f5, f6=f6), h, o


def insight(h, o):
    a = h[h.andal].sort_values("kunjungan_per_destinasi", ascending=False)
    k = o.dropna(subset=["kode_wilayah"]).groupby("kategori").agg(n=("id_destinasi", "nunique"), v=("kunjungan", "sum"))
    k = (k.v / k.n).sort_values(ascending=False)
    m = o.groupby(o.bulan.dt.month).kunjungan.sum()
    L = []
    if len(a): L.append(f"Wilayah andal (n≥3) dengan kunjungan/destinasi tertinggi: {a.iloc[0].nama_wilayah} ({fmt(a.iloc[0].kunjungan_per_destinasi)}).")
    ku = h[(~h.andal) & (h.n_destinasi > 0)]
    if len(ku): L.append("Kurang andal (n<3, jangan disimpulkan tegas): " + ", ".join(ku.nama_wilayah) + ".")
    if len(k): L.append(f"Kategori dengan kunjungan/destinasi tertinggi: {k.index[0]}.")
    if len(m) and m.sum() > 0: L.append(f"Bulan puncak pada filter ini: {NAMA_BLN[int(m.idxmax()) - 1]}.")
    L.append("Data SINTETIS - bukan kondisi aktual.")
    return L
