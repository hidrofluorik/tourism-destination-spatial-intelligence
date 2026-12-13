# Tourism Destination Spatial Intelligence (Proyek 25)

Pertanyaan: **wilayah mana memiliki kunjungan tinggi relatif terhadap jumlah destinasi?**
> ⚠️ Data di `data/raw/` adalah **SINTETIS** (seed 25) untuk latihan, bukan kondisi aktual. Ganti `dataset.csv` dan `wilayah.geojson` dengan data resmi (BPS, OSM, dinas pariwisata) dengan kolom yang sama, lalu jalankan ulang langkah 2-6.

## Menjalankan di VS Code
1. Buka folder `geospatial-project`, lalu pilih interpreter `.venv` (Ctrl+Shift+P -> *Python: Select Interpreter*).
2. Terminal (`.venv` aktif): `pip install -r requirements.txt`
3. Jalankan berurutan dari folder `src/`:
```
cd src
python 01_generate_data.py   # data sintetis (lewati bila memakai data asli)
python 02_preprocessing.py   # cleaning + validasi CRS
python 03_analysis.py        # spatial join, agregasi, kuadran
python 04_visualisasi.py     # output/visualisasi_1..5.html
python 05_static_figs.py     # gambar PNG untuk laporan
python 06_laporan.py         # laporan/laporan_proyek.pdf
```
4. Dashboard utama bertema SpatialTour (dari root proyek): `python app.py`, lalu buka http://127.0.0.1:8050. `python main.py --skip-generate --dash` menjalankan pipeline dahulu, lalu dashboard yang sama.
5. Presentasi (opsional, perlu Node): `cd laporan && npm i pptxgenjs && node build_pptx.js`

Basemap OpenStreetMap butuh internet; offline: `set MAP_STYLE=white-bg` (Windows) / `export MAP_STYLE=white-bg`.

## Isi
- `src/lib.py` cleaning, spatial join, agregasi · `src/figs.py` grafik, KPI, insight
- `app.py` dashboard bertema: filter wilayah/kategori/bulan, KPI, peta, grafik, dan panel insight
- `notebooks/` preprocessing.ipynb, analysis.ipynb · `data/processed/` hasil bersih & hasil analisis
- `output/` 5 visualisasi HTML + PNG · `laporan/` laporan_proyek.pdf, presentasi.pptx

## Catatan metode
Rasio dihitung total/total; luas di CRS UTM; spatial join per destinasi unik (`within`); wilayah dengan destinasi < 3 ditandai kurang andal; sel kosong tidak diisi nol.
