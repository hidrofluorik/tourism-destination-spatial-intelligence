"""Dashboard Dash - Tourism Destination Spatial Intelligence. Jalankan: python dashboard/app.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import pandas as pd
from dash import Dash, dcc, html, Input, Output
from lib import PROC, load_wilayah
from figs import figures, kpis, insight, fmt, NAMA_BLN

obs = pd.read_csv(PROC / "observasi_berwilayah.csv", parse_dates=["bulan"])
w = load_wilayah()
wil_opt = [{"label": r.nama_wilayah, "value": r.kode_wilayah} for r in w.itertuples()]
kat_opt = sorted(obs.kategori.unique())

def card(id_, title):
    return html.Div([html.Div(title, style={"fontSize": 13, "color": "#555"}),
                     html.Div(id=id_, style={"fontSize": 28, "fontWeight": 700})],
                    style={"flex": 1, "padding": 14, "background": "#fff", "borderRadius": 8, "border": "1px solid #ddd"})

app = Dash(__name__, title="Tourism Spatial Intelligence")
app.layout = html.Div(style={"fontFamily": "system-ui, sans-serif", "background": "#f4f5f7", "padding": 16}, children=[
    html.H2("Tourism Destination Spatial Intelligence", style={"margin": 0}),
    html.Div("Data SINTETIS untuk latihan (bukan kondisi aktual). Basemap OSM butuh internet.", style={"color": "#a33", "marginBottom": 12}),
    html.Div([
        html.Div([html.Label("Wilayah"), dcc.Dropdown(wil_opt, multi=True, id="f-wil", placeholder="Semua wilayah")], style={"flex": 2}),
        html.Div([html.Label("Kategori"), dcc.Dropdown(kat_opt, multi=True, id="f-kat", placeholder="Semua kategori")], style={"flex": 2}),
        html.Div([html.Label("Periode (bulan)"), dcc.RangeSlider(1, 12, 1, value=[1, 12], id="f-bln",
                  marks={i + 1: m for i, m in enumerate(NAMA_BLN)})], style={"flex": 3}),
    ], style={"display": "flex", "gap": 16, "marginBottom": 12}),
    html.Div([card("k-n", "Jumlah destinasi"), card("k-v", "Total kunjungan"), card("k-r", "Rerata rating")],
             style={"display": "flex", "gap": 12, "marginBottom": 12}),
    html.Div([dcc.Graph(id="g1", style={"flex": 1}), dcc.Graph(id="g2", style={"flex": 1})], style={"display": "flex", "gap": 12}),
    html.Div([dcc.Graph(id="g3", style={"flex": 1}), dcc.Graph(id="g4", style={"flex": 1})], style={"display": "flex", "gap": 12}),
    dcc.Graph(id="g5"),
    html.Div([html.H4("Panel insight"), html.Ul(id="insight")], style={"background": "#fff", "padding": 12, "borderRadius": 8}),
    html.Div("Sumber: dataset.csv & wilayah.geojson (sintetis, seed 25). Luas dihitung di CRS UTM; rasio = total/total.",
             style={"fontSize": 12, "color": "#666", "marginTop": 8}),
])

@app.callback([Output(i, "figure") for i in ("g1", "g2", "g3", "g4", "g5")] +
              [Output("k-n", "children"), Output("k-v", "children"), Output("k-r", "children"), Output("insight", "children")],
              Input("f-wil", "value"), Input("f-kat", "value"), Input("f-bln", "value"))
def update(wil, kat, bln):
    fg, h, o = figures(obs, w, None, wilayah_sel=wil, kategori_sel=kat, bulan=tuple(bln))
    k = kpis(o)
    rating = "-" if k["rating"] != k["rating"] else f"{k['rating']:.2f}"
    return (fg["f1"], fg["f2"], fg["f3"], fg["f4"], fg["f5"], fmt(k["n"]), fmt(k["kunjungan"]), rating,
            [html.Li(t) for t in insight(h, o)])

if __name__ == "__main__":
    app.run(debug=False, port=8050)
