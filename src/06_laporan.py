"""Membuat laporan PDF -> laporan/laporan_proyek.pdf (angka diambil dari data/processed)."""
import json, pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import KeepTogether, SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from lib import PROC, OUT, ROOT

h = pd.read_csv(PROC / "hasil_analisis.csv"); log = json.load(open(PROC / "log_cleaning.json")); k = json.load(open(PROC / "kpi.json"))
S = getSampleStyleSheet(); B = ParagraphStyle("b", parent=S["BodyText"], fontSize=10, leading=14, spaceAfter=6)
H1 = ParagraphStyle("h1", parent=S["Heading1"], fontSize=14, spaceBefore=10); T = ParagraphStyle("t", parent=S["Title"], fontSize=20)
P = lambda t, s=B: Paragraph(t, s); f = lambda x: f"{x:,.0f}".replace(",", ".")
def tbl(data, widths=None):
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#d95f0e")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5), ("GRID", (0, 0), (-1, -1), .4, colors.grey), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")])); return t
def bullets(items): return [P("• " + i) for i in items]

d = h[h.n_destinasi > 0].sort_values("kunjungan_per_destinasi", ascending=False)
rows = [["Wilayah", "Destinasi", "Luas km2", "Kunjungan", "Kunj./destinasi", "Dest./km2", "Rating", "Andal?"]] + [
    [r.nama_wilayah, r.n_destinasi, f"{r.luas_km2:.0f}", f(r.kunjungan), f(r.kunjungan_per_destinasi), f"{r.destinasi_per_km2:.2f}",
     f"{r.rating_rerata:.2f}", "ya" if r.andal else "TIDAK (n<3)"] for r in d.itertuples()]
s = []
s += [P("Tourism Destination Spatial Intelligence", T), P("Proyek 25 - Analisis dan Visualisasi Data Geospasial (Bab 12)", S["Heading3"]),
      P("Identitas: [isi nama / NIM / kelompok] - Program Studi Informatika", B),
      P("<b>PERHATIAN:</b> seluruh data pada laporan ini adalah <b>data sintetis</b> yang dibangkitkan untuk latihan (seed 25). Temuan menggambarkan "
        "perilaku pipeline, <b>bukan kondisi pariwisata aktual</b> Cirebon atau wilayah mana pun.", B)]
s += [P("1. Latar belakang dan tujuan", H1),
      P("Jumlah destinasi saja tidak menjelaskan seberapa menarik suatu wilayah. Proyek ini membangun dashboard geospasial untuk menjawab: "
        "<b>wilayah mana memiliki kunjungan tinggi relatif terhadap jumlah destinasinya?</b> Tujuan: (1) membersihkan dan memvalidasi data lokasi, "
        "(2) menggabungkan titik destinasi dengan polygon wilayah melalui spatial join, (3) menghitung indikator dengan denominator yang tepat, "
        "(4) menyajikan lima visualisasi Plotly dan dashboard dengan filter, serta (5) memberi insight, bias, dan rekomendasi.", B)]
s += [P("2. Sumber data dan kamus data", H1),
      P("<b>dataset.csv</b> (1.491 baris mentah: 123 destinasi x 12 bulan 2025 + duplikat) dan <b>wilayah.geojson</b> (12 polygon sintetis, EPSG:4326). "
        "Untuk data asli: batas wilayah dari BPS/GeoBoundaries, titik wisata dari OpenStreetMap, kunjungan dari dinas pariwisata (catat tanggal akses dan lisensi).", B)]
s.append(tbl([["Kolom", "Arti"], ["id_destinasi, nama, kategori", "Identitas dan jenis destinasi (7 kategori)"], ["latitude, longitude", "Koordinat (derajat, WGS84)"],
              ["bulan", "Periode kunjungan (bulanan, 2025)"], ["kunjungan", "Jumlah kunjungan pada bulan tsb"], ["rating", "Rating rata-rata (1-5)"],
              ["harga_tiket", "Harga tiket (Rp)"], ["kode_wilayah, dst.", "Atribut layer wilayah (nama, penduduk)"]], [6 * cm, 10 * cm]))
s += [P("3. Metodologi", H1)] + bullets([
    "<b>Cleaning</b> (02_preprocessing.py): konversi numerik, buang duplikat, koordinat rusak diperbaiki dari koordinat valid milik destinasi yang sama, "
    "nilai mustahil (kunjungan negatif, rating di luar 1-5) menjadi kosong (bukan nol).",
    "<b>Spatial join</b> (03_analysis.py): titik destinasi unik di-join ke polygon dengan predicate <i>within</i>; satu titik dihitung sekali, bukan per baris bulan.",
    "<b>Luas wilayah</b> dihitung di CRS UTM (estimate_utm_crs), bukan derajat.",
    "<b>Rasio</b> = jumlah / jumlah: kunjungan per destinasi = total kunjungan wilayah / jumlah destinasi wilayah (bukan rata-rata dari rasio). "
    f"Wilayah dengan destinasi &lt; 3 ditandai <i>kurang andal</i>."])
s.append(PageBreak())
s += [P("4. Validasi CRS dan kualitas data", H1)]
s.append(tbl([["Pemeriksaan", "Hasil"], ["CRS layer wilayah / titik", f"{log['crs_wilayah']} / EPSG:4326 (cocok)"], ["Tipe geometri wilayah", ", ".join(log["tipe_geometri"])],
    ["Polygon valid / kode unik / overlap", f"{log['wilayah_valid']} / {log['kode_unik']} / {log['pasangan_polygon_overlap']} pasangan"],
    ["Baris mentah -> bersih", f"{log['baris_awal']} -> {log['baris_akhir']}"], ["Duplikat dibuang", log["duplikat_dibuang"]],
    ["Baris dengan koordinat rusak (diperbaiki)", log["koordinat_tidak_valid_baris"]], ["Kunjungan negatif -> kosong", log["kunjungan_negatif_jadi_NaN"]],
    ["Rating di luar 1-5 -> kosong", log["rating_di_luar_1_5_jadi_NaN"]], ["Sel kunjungan kosong (tidak diisi nol)", log["kunjungan_kosong"]],
    ["Destinasi di luar semua wilayah", f"{k['tanpa_wilayah']} (dikeluarkan dari agregat wilayah, dicatat)"]], [7 * cm, 9 * cm]))
s += [Spacer(1, 14), P("5. Hasil analisis dan visualisasi", H1),
      P(f"<b>KPI:</b> {k['n_destinasi']} destinasi ber-wilayah; total kunjungan {f(k['kunjungan'])}; rerata rating {k['rating']:.2f}. "
        f"Hanya {len(d)} dari 12 wilayah memiliki destinasi.", B), Image(str(OUT / "fig_peta.png"), 16.5 * cm, 6.9 * cm), Spacer(1, 6), tbl(rows),
      Spacer(1, 6), Table([[Image(str(OUT / "fig_bar.png"), 8 * cm, 5 * cm), Image(str(OUT / "fig_tren.png"), 8 * cm, 5 * cm)]]),
      Table([[Image(str(OUT / "fig_kategori.png"), 8 * cm, 5 * cm)]], hAlign="LEFT"),
      P("Visualisasi interaktif lengkap (scatter_map, choropleth_map, treemap, bar, line) ada di folder <i>output/</i> dan dashboard Dash.", B)]
s.append(PageBreak())
s += [P("6. Insight (minimal lima)", H1)] + bullets([
    "<b>Total dan relatif berbeda.</b> Wilayah 07 punya kunjungan total terbesar (4,84 juta) berkat 42 destinasi, tetapi kunjungan per destinasi hanya 115 ribu "
    "(peringkat 5). Korelasi peringkat total vs per-destinasi hanya 0,45 (Spearman): pola jumlah dan pola relatif tidak sama.",
    "<b>Wilayah 12 dan 10</b> unggul pada kedua ukuran (194 ribu dan 191 ribu per destinasi dengan 23 dan 24 destinasi) - kandidat kuat sebagai pusat pariwisata.",
    "<b>Wilayah 08</b> (10 destinasi, 140 ribu/destinasi) kunjungan relatif tinggi dengan destinasi sedikit: ruang penambahan atraksi atau kapasitas.",
    "<b>Kategori:</b> Belanja (250 ribu), Taman Rekreasi (203 ribu), dan Kuliner (170 ribu) memimpin per destinasi; Alam (69 ribu) dan Budaya &amp; Sejarah (82 ribu) terendah.",
    "<b>Musiman:</b> puncak pada Desember (1,90 juta) dan Juli (1,89 juta), lalu April (1,80 juta); terendah Februari (1,08 juta) dan September (1,11 juta).",
    "<b>Kesenjangan:</b> empat wilayah (01, 03, 05, 06) tidak memiliki destinasi tercatat, dan tiga destinasi berada di luar batas wilayah."])
s += [P("7. Potensi bias dan keterbatasan (minimal dua)", H1)] + bullets([
    "<b>Ukuran sampel kecil:</b> Wilayah 02 (1 destinasi) bernilai 132 ribu/destinasi hanya dari satu titik; wilayah n&lt;3 jangan disimpulkan.",
    "<b>MAUP / batas wilayah:</b> hasil bergantung pada bentuk dan ukuran polygon; batas berbeda dapat mengubah peringkat.",
    "<b>Data kosong:</b> 10 sel kunjungan kosong tidak diisi nol sehingga total sedikit terlalu rendah.",
    "<b>Ukuran per kapita menyesatkan:</b> kunjungan per 1.000 penduduk bisa jauh di atas 1.000 karena pengunjung berasal dari luar wilayah; bukan 'persentase penduduk'.",
    "<b>Data sintetis</b> dibangkitkan dengan asumsi (musiman, daya tarik wilayah); pola bukan fakta lapangan. Titik adalah titik pusat, bukan luas kawasan."])
s += [P("8. Rekomendasi lanjutan", H1),
      P("Ganti data sintetis dengan data resmi (BPS, dinas pariwisata, OSM) lalu ulangi pipeline; tambahkan kapasitas daya tampung dan waktu tempuh (bukan hanya jarak lurus) "
        "agar rekomendasi pengembangan Wilayah 08 dapat dipertanggungjawabkan; hitung interval ketidakpastian (bootstrap) untuk wilayah ber-destinasi sedikit.", B),
      P("9. Kesimpulan", H1),
      P("Pada data sintetis ini, wilayah dengan destinasi terbanyak (07) tidak otomatis paling efektif per destinasi; Wilayah 12 dan 10 unggul di kedua ukuran, "
        "sementara Wilayah 08 menunjukkan kunjungan relatif tinggi dengan destinasi sedikit. Hasil tersebut perlu dibuktikan dengan data aktual.", B),
      P("10. Petunjuk menjalankan", H1),
      P("Lihat README.md: <font face='Courier'>pip install -r requirements.txt</font>, lalu jalankan src/01..06 berurutan dan "
        "<font face='Courier'>python app.py</font> (http://127.0.0.1:8050). Referensi: Modul Bab 12 Analisis dan Visualisasi Data Geospasial; "
        "dokumentasi GeoPandas dan Plotly.", B)]
SimpleDocTemplate(str(ROOT / "laporan/laporan_proyek.pdf"), pagesize=A4, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm,
                  title="Tourism Destination Spatial Intelligence").build(s)
print("ok")
