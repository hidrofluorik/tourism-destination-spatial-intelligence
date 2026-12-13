"""Dashboard Dash - SpatialTour Intelligence. Jalankan: python app.py

Tampilan: peta sebagai kanvas utama, panel melayang (filter, KPI, inspector, temuan),
lalu grafik pendukung. Gaya ada di assets/style.css (dimuat otomatis oleh Dash).
Logika data tetap berasal dari src/lib.py dan src/figs.py.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
import pandas as pd
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output, ctx, no_update
from lib import PROC, load_wilayah, aggregate
from figs import figures, kpis, insight, fmt, filter_obs, spearman_rank, NAMA_BLN
import theme as T

obs = pd.read_csv(PROC / "observasi_berwilayah.csv", parse_dates=["bulan"])
w = load_wilayah()
wil_opt = [{"label": r.nama_wilayah, "value": r.kode_wilayah} for r in w.itertuples()]
kat_opt = sorted(obs.kategori.unique())
NAMA_W = dict(zip(w.kode_wilayah, w.nama_wilayah))
CMAP = T.cat_map(obs.kategori.dropna().unique())
COORD = {str(r.id_destinasi): (r.latitude, r.longitude) for r in obs.drop_duplicates("id_destinasi").itertuples()}
TONE = {"teal": T.ACCENT, "amber": T.AMBER, "blue": T.BLUE}
ALL_MONTHS = (1, 12)
CFG = {"displaylogo": False, "modeBarButtonsToRemove": ["select2d", "lasso2d"]}


# ---------- helper tampilan ----------
def ico(name, color=T.T3, size=16):
    return html.Img(src=T.icon_uri(name, color), className="ico", alt="", style={"width": size, "height": size})


def dec(x, d=2):
    return "-" if pd.isna(x) else f"{x:.{d}f}".replace(".", ",")


def kpi(icon, label, value_id, sub=None, sub_id=None, tone="teal", cls="", extra=None):
    return html.Div(className=f"kpi tone-{tone} {cls}".strip(), children=[
        html.Div(className="kpi-top", children=[html.Span(label, className="kpi-label"),
                                                html.Span(ico(icon, TONE[tone], 16), className="kpi-ico")]),
        html.Div("-", id=value_id, className="kpi-value"),
        *([extra] if extra is not None else []),
        html.Div(sub or "", id=sub_id, className="kpi-sub") if sub_id else html.Div(sub, className="kpi-sub"),
    ])


def card(title, subtitle, icon, body, cls="", id_=None, action=None):
    head = [ico(icon, T.ACCENT, 18), html.Div([html.H3(title), html.P(subtitle)], className="card-title")]
    if action is not None:
        head.append(action)
    props = {"id": id_} if id_ else {}
    return html.Section(className=f"card {cls}".strip(), children=[html.Div(className="card-head", children=head), body], **props)


def field(icon, label, control, cls):
    label = label if isinstance(label, list) else [label]
    return html.Div(className=f"field {cls}", children=[html.Label([ico(icon, T.T3, 14), *label]), control])


def chip(text, tone=""):
    return html.Span(text, className=f"chip {tone}".strip())


def stat(label, value):
    return html.Div(className="stat", children=[html.Span(label), html.B(value)])


# ---------- layout ----------
topbar = html.Header(className="topbar", children=[
    html.Div(className="brand", children=[
        html.Img(src=T.LOGO_URI, alt="Logo SpatialTour", className="logo"),
        html.Div([html.H1("SpatialTour Intelligence"),
                  html.P("Pemetaan Sebaran, Intensitas Kunjungan, dan Pola Spasial Destinasi Wisata")]),
    ]),
    html.Div(className="top-meta", children=[
        html.Span([ico("compass", T.ACCENT, 14), "Analisis & Visualisasi Data"], className="chip accent"),
        html.Span([ico("info", "#92400E", 14), "Data simulasi"], className="chip amber"),
        html.Span("", id="scope-chip", className="chip"),
    ]),
])

rail = html.Nav(className="rail", children=[
    html.A(ico("map", T.ACCENT, 18), href="#stage", title="Peta", className="on"),
    html.A(ico("bar-chart", T.ACCENT, 18), href="#charts", title="Grafik pendukung"),
    html.A(ico("lightbulb", T.ACCENT, 18), href="#temuan", title="Temuan utama"),
    html.A(ico("info", T.ACCENT, 18), href="#catatan", title="Catatan data"),
])

filterbar = html.Div(className="filterbar", children=[
    html.Div(className="fb-title", children=[ico("sliders", T.ACCENT, 18), html.Span("Filter & Cakupan Analisis")]),
    field("map-pin", "Wilayah / Zona", dcc.Dropdown(wil_opt, multi=True, id="f-wil", placeholder="Semua wilayah"), "f-wil-box"),
    field("layers", "Kategori Destinasi", dcc.Dropdown(kat_opt, multi=True, id="f-kat", placeholder="Semua kategori"), "f-kat-box"),
    field("calendar", ["Periode Kunjungan", html.Span("", id="bln-text", className="range-text")],
          dcc.RangeSlider(1, 12, 1, value=list(ALL_MONTHS), id="f-bln",
                          marks={i + 1: NAMA_BLN[i] for i in range(0, 12, 2)}), "f-bln-box"),
    html.Button([ico("rotate-ccw", T.T1, 14), "Reset Filter"], id="btn-reset", className="btn", n_clicks=0),
])

mapdock = html.Div(className="mapdock", children=[
    html.Div(id="map-legend", className="legend"),
    html.Div(className="seg", children=[
        html.Button("Titik Destinasi", id="vb-titik", className="seg-btn on", n_clicks=0),
        html.Button("Intensitas Wilayah", id="vb-area", className="seg-btn", n_clicks=0),
    ]),
])

EMPTY = html.Div(className="empty", children=[
    ico("map-pin", T.ACCENT, 18),
    html.P("Pilih salah satu destinasi pada peta atau grafik untuk melihat rincian spasialnya.")])

side = html.Aside(className="side", children=[
    html.Div(className="kpis", children=[
        html.Div(className="kpi hero", children=[
            html.Div(className="kpi-top", children=[html.Span("Total Kunjungan Wisatawan", className="kpi-label"),
                                                    html.Span(ico("users", "#FFFFFF", 16), className="kpi-ico")]),
            html.Div(className="hero-row", children=[
                html.Div([html.Div("-", id="k-v", className="kpi-value"),
                          html.Div("Akumulasi kunjungan pada cakupan terpilih", className="kpi-sub")]),
                dcc.Graph(id="g-spark", config={"staticPlot": True}, style={"height": 58, "width": 150}),
            ]),
        ]),
        kpi("map", "Total Destinasi Terpantau", "k-n", sub_id="k-n-sub", tone="teal"),
        kpi("trending-up", "Rata-rata Kunjungan / Destinasi", "k-avg", sub="Total kunjungan dibagi jumlah destinasi", tone="amber"),
        kpi("git-compare", "Indikator Pola Spasial", "k-cor", sub_id="k-cor-sub", tone="blue", cls="wide",
            extra=html.Div(className="meter", children=[html.Div(id="k-cor-dot", className="meter-dot")])),
    ]),
    card("Destination Inspector", "Rincian titik atau wilayah yang dipilih", "compass",
         html.Div(EMPTY, id="inspector"),
         action=html.Button(ico("x", T.T3, 14), id="btn-clear", className="btn-icon", title="Bersihkan pilihan", n_clicks=0)),
])

stage = html.Section(id="stage", className="stage", children=[
    html.Div(className="map-canvas", children=[
        dcc.Graph(id="g-map", config={**CFG, "scrollZoom": True}, responsive=True, style={"height": "100%"})]),
    rail, filterbar, mapdock, side,
])

charts = html.Section(id="charts", className="grid", children=[
    card("Kunjungan per Destinasi menurut Wilayah",
         "Amber = tertinggi (andal), teal = andal, abu-abu = kurang andal. Klik batang untuk rincian wilayah.", "bar-chart",
         dcc.Graph(id="g4", config=CFG, style={"height": 340}), cls="span-5"),
    card("Tren Kunjungan Bulanan", "Titik amber = bulan puncak, titik biru = bulan terendah.", "trending-up",
         dcc.Graph(id="g5", config=CFG, style={"height": 340}), cls="span-7"),
    card("Komposisi Kunjungan: Kategori dan Wilayah", "Luas kotak sebanding dengan total kunjungan; warna = kategori.", "layers",
         dcc.Graph(id="g3", config=CFG, style={"height": 360}), cls="span-7"),
    card("Kunjungan per Destinasi menurut Kategori", "Warna kategori sama dengan titik pada peta.", "compass",
         dcc.Graph(id="g6", config=CFG, style={"height": 360}), cls="span-5"),
])

temuan = html.Section(id="temuan", className="foot", children=[
    card("Temuan Utama", "Dihitung ulang dari data pada filter aktif", "lightbulb",
         html.Ul(id="insight", className="findings")),
])

footer = html.Footer(id="catatan", className="foot", children=[
    card("Sumber data", "Dataset simulasi", "info", html.P(
        "dataset.csv dan wilayah.geojson dibangkitkan secara sintetis (seed 25) untuk latihan. Temuan menggambarkan perilaku "
        "pipeline, bukan kondisi pariwisata aktual. Basemap satelit Esri memerlukan internet; set MAP_STYLE=white-bg untuk offline atau MAP_STYLE=carto-positron untuk peta terang.",
        className="note")),
    card("Satuan", "Cara membaca angka", "activity", html.P(
        "Kunjungan dalam jumlah kunjungan per bulan, dijumlahkan pada periode terpilih. Luas wilayah dalam km² (dihitung di CRS UTM). "
        "Angka memakai pemisah ribuan titik dan desimal koma.", className="note")),
    card("Catatan metodologi", "Analisis dan visualisasi data", "lightbulb", html.P(
        "Rasio = jumlah / jumlah (kunjungan per destinasi = total kunjungan wilayah / jumlah destinasi wilayah). Wilayah dengan "
        "destinasi < 3 ditandai kurang andal. Kolom kosong tidak diisi nol. Korelasi Spearman membandingkan peringkat total dan relatif.",
        className="note")),
])

app = Dash(__name__, title="SpatialTour Intelligence",
           meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"}])
app.layout = html.Div(className="app", children=[
    topbar,
    html.Main(className="workspace", children=[stage, charts, temuan, footer]),
    dcc.Store(id="f-view", data="titik"),
    dcc.Store(id="sel", data=None),
])


# ---------- callback ----------
def tidy(fig, kind, view=None):
    """Sesuaikan figure dari figs.figures() untuk dipasang di dalam card (judul dipindah ke header card)."""
    fig.update_layout(title=None)
    if kind == "map":
        fig.update_layout(margin=dict(l=0, r=0, t=0, b=0), showlegend=False, uirevision=view)
    elif kind == "bar":
        fig.update_layout(margin=dict(l=56, r=12, t=40, b=36),
                          legend=dict(orientation="h", x=1, xanchor="right", y=1.02, yanchor="bottom", title_text=""))
    elif kind == "hbar":
        fig.update_layout(margin=dict(l=8, r=36, t=8, b=40))
    elif kind == "line":
        fig.update_layout(margin=dict(l=56, r=16, t=16, b=32))
    else:
        fig.update_layout(margin=dict(l=4, r=4, t=4, b=4))
    return fig


def spark(o):
    s = o.groupby(o.bulan.dt.month).kunjungan.sum().reindex(range(1, 13))
    f = go.Figure(go.Scatter(x=NAMA_BLN, y=s.values, mode="lines", hoverinfo="skip", fill="tozeroy",
                             line=dict(color="#FFFFFF", width=2, shape="spline"), fillcolor="rgba(255,255,255,.2)"))
    f.update_layout(margin=dict(l=0, r=0, t=2, b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", showlegend=False,
                    xaxis=dict(visible=False), yaxis=dict(visible=False, rangemode="tozero"))
    return f


def highlight(m, o, sel):
    """Cincin amber pada destinasi yang sedang dipilih (hanya pada tampilan titik)."""
    if not sel or sel.get("type") != "destinasi":
        return m
    sid = str(sel["id"])
    if sid not in COORD or sid not in set(o.dropna(subset=["kode_wilayah"]).id_destinasi.astype(str)):
        return m
    lat, lon = COORD[sid]
    ring = [go.Scattermap(lat=[lat], lon=[lon], mode="markers", hoverinfo="skip", showlegend=False,
                          marker=dict(size=58, color=T.AMBER, opacity=.28)),
            go.Scattermap(lat=[lat], lon=[lon], mode="markers", hoverinfo="skip", showlegend=False,
                          marker=dict(size=42, color=T.AMBER, opacity=.95))]
    n = len(m.data)
    m.add_traces(ring)
    m.data = m.data[n:] + m.data[:n]
    return m


def legend_items(o, view):
    if view == "area":
        return [html.Span("Wilayah tanpa destinasi pada filter ini tidak diberi warna.", className="lg-note")]
    cats = sorted(o.dropna(subset=["kode_wilayah"]).kategori.unique())
    return [html.Span([html.I(style={"background": CMAP[c]}), c], className="lg") for c in cats]


@app.callback(Output("f-view", "data"), Output("vb-titik", "className"), Output("vb-area", "className"),
              Input("vb-titik", "n_clicks"), Input("vb-area", "n_clicks"))
def set_view(_a, _b):
    v = "area" if ctx.triggered_id == "vb-area" else "titik"
    return v, "seg-btn" + (" on" if v == "titik" else ""), "seg-btn" + (" on" if v == "area" else "")


@app.callback(Output("f-wil", "value"), Output("f-kat", "value"), Output("f-bln", "value"),
              Input("btn-reset", "n_clicks"), prevent_initial_call=True)
def reset_filter(_n):
    return None, None, list(ALL_MONTHS)


@app.callback(Output("g-map", "figure"), Output("g3", "figure"), Output("g4", "figure"), Output("g5", "figure"), Output("g6", "figure"),
              Output("g-spark", "figure"),
              Output("k-n", "children"), Output("k-n-sub", "children"), Output("k-v", "children"), Output("k-avg", "children"),
              Output("k-cor", "children"), Output("k-cor-sub", "children"), Output("k-cor-dot", "style"),
              Output("insight", "children"), Output("scope-chip", "children"), Output("map-legend", "children"), Output("bln-text", "children"),
              Input("f-wil", "value"), Input("f-kat", "value"), Input("f-bln", "value"), Input("f-view", "data"), Input("sel", "data"))
def update(wil, kat, bln, view, sel):
    view = view or "titik"
    b0, b1 = tuple(bln or ALL_MONTHS)
    fg, h, o = figures(obs, w, None, wilayah_sel=wil, kategori_sel=kat, bulan=(b0, b1))
    k = kpis(o)
    avg = k["kunjungan"] / k["n"] if k["n"] else float("nan")
    r, n_w = spearman_rank(h)
    cor_sub = (f"Spearman peringkat total vs per destinasi ({n_w} wilayah). Mendekati 1: peringkat sejalan."
               if r == r else "Perlu minimal 3 wilayah berdestinasi")
    dot = {"display": "block", "left": f"{(r + 1) / 2 * 100:.1f}%"} if r == r else {"display": "none"}
    n_sub = "Titik destinasi aktif" + ("" if k["rating"] != k["rating"] else f", rerata rating {dec(k['rating'])}")
    lines = insight(h, o)[:-1] or ["Tidak ada data pada filter ini."]     # baris terakhir (catatan sintetis) sudah ada di header & footer
    findings = [html.Li([html.Span(className="dot"), html.Span(t)]) for t in lines]
    m = tidy(fg["f2"] if view == "area" else fg["f1"], "map", view)
    if view == "titik":
        m = highlight(m, o, sel)
    return (m, tidy(fg["f3"], "tree"), tidy(fg["f4"], "bar"), tidy(fg["f5"], "line"), tidy(fg["f6"], "hbar"), spark(o),
            fmt(k["n"]), n_sub, fmt(k["kunjungan"]), fmt(avg), dec(r), cor_sub, dot,
            findings, f"{fmt(k['n'])} destinasi, {fmt(k['kunjungan'])} kunjungan", legend_items(o, view),
            f"{NAMA_BLN[b0 - 1]} sampai {NAMA_BLN[b1 - 1]}")


@app.callback(Output("sel", "data"), Input("g-map", "clickData"), Input("g4", "clickData"),
              Input("btn-reset", "n_clicks"), Input("btn-clear", "n_clicks"))
def pick(map_click, bar_click, _r, _c):
    t = ctx.triggered_id
    if t in (None, "btn-reset", "btn-clear"):
        return None
    src = map_click if t == "g-map" else bar_click
    if not src or not src.get("points"):
        return no_update
    p = src["points"][0]
    cd = p.get("customdata")
    if t == "g-map":
        if p.get("location") is not None:
            return {"type": "wilayah", "id": str(p["location"])}
        if cd:
            return {"type": "destinasi", "id": str(cd[0])}
    elif cd:
        return {"type": "wilayah", "id": str(cd[0])}
    return no_update


def notice(text):
    return html.Div(className="empty", children=[ico("info", T.T3, 18), html.P(text)])


@app.callback(Output("inspector", "children"), Input("sel", "data"),
              Input("f-wil", "value"), Input("f-kat", "value"), Input("f-bln", "value"))
def inspect(sel, wil, kat, bln):
    if not sel:
        return EMPTY
    o = filter_obs(obs, wilayah_sel=wil, kategori_sel=kat, bulan=tuple(bln or ALL_MONTHS)).dropna(subset=["kode_wilayah"])
    sid = str(sel["id"])
    if sel["type"] == "destinasi":
        t = o.groupby("id_destinasi").agg(nama=("nama", "first"), kategori=("kategori", "first"),
                                          kode=("kode_wilayah", "first"), v=("kunjungan", "sum"), r=("rating", "mean"))
        t.index = t.index.astype(str)
        if sid not in t.index:
            return notice("Destinasi ini tidak termasuk dalam filter saat ini. Ubah filter atau pilih destinasi lain.")
        row, avg = t.loc[sid], t.v.mean()
        rank = int((t.v > row.v).sum() + 1)
        rel = row.v / avg - 1 if avg else float("nan")
        up = rel == rel and rel >= 0
        return html.Div(className="insp", children=[
            html.H4(row.nama),
            html.Div([chip(row.kategori, "accent"), chip(NAMA_W.get(row.kode, row.kode))], className="chips"),
            html.Div([stat("Kunjungan", fmt(row.v)), stat("Rating", dec(row.r)), stat("Peringkat", f"{rank}/{len(t)}")], className="insp-grid"),
            html.Div(f"{'+' if up else ''}{dec(rel * 100, 1)}% dibanding rata-rata destinasi ({fmt(avg)})",
                     className="delta " + ("up" if up else "down")),
            html.P(f"Peringkat {rank} dari {len(t)} destinasi berdasarkan total kunjungan pada periode dan filter aktif.", className="note"),
        ])
    h = aggregate(o, w)
    sel_row = h[h.kode_wilayah == sid]
    if sel_row.empty:
        return notice("Wilayah tidak ditemukan.")
    r = sel_row.iloc[0]
    if r.n_destinasi == 0:
        return html.Div(className="insp", children=[html.H4(r.nama_wilayah), html.Div([chip("Tanpa destinasi", "amber")], className="chips"),
                                                     html.P("Tidak ada destinasi pada filter ini, sehingga rasio kunjungan per destinasi tidak dapat dihitung.", className="note")])
    ada = h[h.n_destinasi > 0]
    avg = ada.kunjungan.sum() / ada.n_destinasi.sum()
    rank = int((ada.kunjungan_per_destinasi > r.kunjungan_per_destinasi).sum() + 1)
    rel = r.kunjungan_per_destinasi / avg - 1
    up = rel >= 0
    return html.Div(className="insp", children=[
        html.H4(r.nama_wilayah),
        html.Div([chip("Andal (n≥3)", "accent") if r.andal else chip("Kurang andal (n<3)", "amber"), chip("Wilayah")], className="chips"),
        html.Div([stat("Destinasi", fmt(r.n_destinasi)), stat("Kunjungan", fmt(r.kunjungan)),
                  stat("Per destinasi", fmt(r.kunjungan_per_destinasi)), stat("Luas", f"{fmt(r.luas_km2)} km²")], className="insp-grid two"),
        html.Div(f"{'+' if up else ''}{dec(rel * 100, 1)}% dibanding rata-rata keseluruhan ({fmt(avg)} per destinasi)",
                 className="delta " + ("up" if up else "down")),
        html.P(f"Peringkat {rank} dari {len(ada)} wilayah berdestinasi untuk kunjungan per destinasi. "
               + ("" if r.andal else "Jumlah destinasi kecil, jangan disimpulkan tegas."), className="note"),
    ])


if __name__ == "__main__":
    app.run(debug=False, port=8050)
