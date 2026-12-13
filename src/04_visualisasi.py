"""Ekspor 5 visualisasi mandiri ke output/visualisasi_1..5.html (tema sama dengan dashboard)."""
import pandas as pd
from lib import PROC, OUT, load_wilayah
from figs import figures
from theme import write_html

OUT.mkdir(parents=True, exist_ok=True)
obs = pd.read_csv(PROC / "observasi_berwilayah.csv", parse_dates=["bulan"])
w = load_wilayah()
fg, h, o = figures(obs, w, None)
for i, k in enumerate(["f1", "f2", "f3", "f4", "f5"], 1):
    write_html(fg[k], OUT / f"visualisasi_{i}.html")
print("OK", [str(p.name) for p in sorted(OUT.glob("visualisasi_*.html"))])
