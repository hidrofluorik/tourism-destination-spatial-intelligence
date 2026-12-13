"""Tema bersama SpatialTour Intelligence.

Satu sumber kebenaran untuk palet warna, font, template Plotly, ikon SVG, dan logo.
Dipakai oleh figs.py (grafik), dashboard/app.py (UI), dan 04_visualisasi.py (HTML mandiri),
sehingga dashboard dan visualisasi_1..5.html tampil sebagai satu keluarga desain.
"""
from html import escape
from pathlib import Path
from urllib.parse import quote

import plotly.graph_objects as go
import plotly.io as pio

# ---------- Palet ----------
BG, SURFACE, RAIL, LINE = "#050814", "#0B1020", "rgba(255,255,255,.06)", "rgba(255,255,255,.16)"
T1, T2, T3 = "#F8FAFC", "#D3DCEB", "#9AA8C0"          # teks utama / sekunder / label kecil
ACCENT, ACCENT_SOFT = "#2DD4BF", "rgba(45,212,191,.16)"           # teal laut: aksen utama
AMBER = "#FBBF24"                                      # amber matahari: anomali / pembanding
BLUE = "#60A5FA"                                       # cobalt: aksen ketiga (indikator, titik terendah)
MUTED = "#64748B"                                      # data kurang andal

# Kategori destinasi: 7 warna yang dibedakan lewat hue dan terang-gelap (ramah buta warna)
CATEGORY_COLORS = ["#2DD4BF", "#FBBF24", "#60A5FA", "#F472B6", "#A78BFA", "#FB923C", "#BEF264"]   # neon, terbaca di atas kaca gelap
# Skala choropleth: satu hue teal, terang ke gelap secara monoton
SEQ_TEAL = [[0.0, "#312E81"], [0.3, "#7C3AED"], [0.55, "#EC4899"], [0.8, "#FB923C"], [1.0, "#FDE047"]]   # indigo -> ungu -> pink -> oranye -> kuning (terang naik monoton)

FONT = 'Inter, "Plus Jakarta Sans", system-ui, -apple-system, "Segoe UI", sans-serif'
FONT_URL = "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"


def cat_map(values):
    """Peta kategori -> warna yang stabil (urut abjad) agar warna tidak berubah saat filter."""
    cats = sorted({str(v) for v in values})
    return {c: CATEGORY_COLORS[i % len(CATEGORY_COLORS)] for i, c in enumerate(cats)}


# ---------- Template Plotly ----------
_axis = dict(gridcolor="rgba(255,255,255,.08)", linecolor=LINE, zerolinecolor=LINE, zeroline=False, ticks="",
             tickfont=dict(size=11, color=T3), title=dict(font=dict(size=12, color=T2)), automargin=True)

pio.templates["spatialtour"] = go.layout.Template(layout=dict(
    font=dict(family=FONT, size=12, color=T2),
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", colorway=CATEGORY_COLORS,
    hovermode="closest",
    hoverlabel=dict(bgcolor="rgba(8,11,28,.94)", bordercolor="rgba(255,255,255,.25)", font=dict(family=FONT, size=12, color=T1)),
    separators=",.",                       # format Indonesia: 1.234.567,89
    xaxis=_axis, yaxis=_axis,
    margin=dict(l=48, r=16, t=56, b=40),
    title=dict(font=dict(size=15, color=T1), x=0.015, xanchor="left"),
    legend=dict(font=dict(size=11, color=T2), bgcolor="rgba(8,11,28,.68)", bordercolor=LINE, borderwidth=1),
))
pio.templates.default = "plotly_dark+spatialtour"

# ---------- Ikon (gaya Lucide, stroke 1.75) sebagai data-URI, jalan offline ----------
_ICONS = {
    "map-pin": '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    "compass": '<circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/>',
    "sliders": '<line x1="21" x2="14" y1="4" y2="4"/><line x1="10" x2="3" y1="4" y2="4"/><line x1="21" x2="12" y1="12" y2="12"/>'
               '<line x1="8" x2="3" y1="12" y2="12"/><line x1="21" x2="16" y1="20" y2="20"/><line x1="12" x2="3" y1="20" y2="20"/>'
               '<line x1="14" x2="14" y1="2" y2="6"/><line x1="8" x2="8" y1="10" y2="14"/><line x1="16" x2="16" y1="18" y2="22"/>',
    "layers": '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/>'
              '<path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/><path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/>',
    "users": '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>'
             '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "trending-up": '<polyline points="22 7 13.5 15.5 8.5 10.5 2 17"/><polyline points="16 7 22 7 22 13"/>',
    "map": '<polygon points="3 6 9 3 15 6 21 3 21 18 15 21 9 18 3 21"/><line x1="9" x2="9" y1="3" y2="18"/><line x1="15" x2="15" y1="6" y2="21"/>',
    "activity": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    "git-compare": '<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M13 6h3a2 2 0 0 1 2 2v7"/><path d="M11 18H8a2 2 0 0 1-2-2V9"/>',
    "lightbulb": '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/>'
                 '<path d="M9 18h6"/><path d="M10 22h4"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "rotate-ccw": '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/>',
    "download": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" x2="12" y1="15" y2="3"/>',
    "bar-chart": '<line x1="12" x2="12" y1="20" y2="10"/><line x1="18" x2="18" y1="20" y2="4"/><line x1="6" x2="6" y1="20" y2="16"/>',
    "calendar": '<rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    "star": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>',
    "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
}


def icon_uri(name, color=T3):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="{color}" '
           f'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">{_ICONS[name]}</svg>')
    return "data:image/svg+xml;utf8," + quote(svg)


LOGO_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40" width="40" height="40">'
    f'<rect width="40" height="40" rx="10" fill="{ACCENT}"/>'
    '<path d="M10 12h20M10 20h20M10 28h20M13 9v22M20 9v22M27 9v22" stroke="#fff" stroke-opacity=".28" stroke-width="1"/>'
    '<path d="M20 9.5c-4.4 0-7.5 3.2-7.5 7.2 0 5 7.5 13 7.5 13s7.5-8 7.5-13c0-4-3.1-7.2-7.5-7.2z" fill="#fff"/>'
    f'<circle cx="20" cy="16.8" r="3" fill="{AMBER}"/></svg>'
)
LOGO_URI = "data:image/svg+xml;utf8," + quote(LOGO_SVG)

# ---------- Penulis HTML mandiri (visualisasi_1..5.html) ----------
_PAGE_CSS = (
    f"html,body{{margin:0;background:radial-gradient(40% 40% at 15% 15%,rgba(34,211,238,.35),transparent 70%),"
    f"radial-gradient(40% 40% at 85% 10%,rgba(124,58,237,.4),transparent 70%),"
    f"radial-gradient(40% 40% at 80% 90%,rgba(244,114,182,.3),transparent 70%),{BG};"
    f"font-family:{FONT};font-variant-numeric:tabular-nums;color-scheme:dark}}"
    "body{padding:12px;box-sizing:border-box}"
    ".plotly-graph-div{box-sizing:border-box;background:rgba(9,13,30,.72);border:1px solid rgba(255,255,255,.14);border-radius:20px;"
    "box-shadow:inset 0 1px 0 rgba(255,255,255,.3),0 24px 60px rgba(0,0,0,.5);overflow:hidden}"
)


def write_html(fig, path, page_title=None):
    """Tulis figure sebagai HTML mandiri (plotly.js tertanam, jalan offline) dengan tema yang sama dengan dashboard."""
    title = page_title or (fig.layout.title.text if fig.layout.title and fig.layout.title.text else "Visualisasi")
    doc = fig.to_html(full_html=True, include_plotlyjs=True, default_width="100%", default_height="calc(100vh - 24px)",
                      config={"displaylogo": False, "responsive": True, "scrollZoom": True})
    head = ('<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{escape(title)} - SpatialTour Intelligence</title>'
            f'<link rel="stylesheet" href="{FONT_URL}"><style>{_PAGE_CSS}</style>')
    doc = doc.replace("<head>", head, 1)
    Path(path).write_text(doc, encoding="utf-8")
