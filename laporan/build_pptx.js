const pptxgen = require("pptxgenjs");
const O = "../output/";
const p = new pptxgen(); p.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
p.title = "Tourism Destination Spatial Intelligence";
const OR = "D95F0E", DK = "2B2B2B", GR = "6B6B6B", BG = "FFF8F2";
const head = (s, t) => { s.background = { color: BG };
  s.addShape(p.ShapeType.rect, { x: 0, y: 0, w: 0.25, h: 7.5, fill: { color: OR } });
  s.addText(t, { x: 0.7, y: 0.4, w: 12, h: 0.8, fontSize: 30, bold: true, color: DK, isTextBox: true, margin: 0 });
  s.addText("Data sintetis untuk latihan - bukan kondisi aktual", { x: 0.7, y: 7.0, w: 8, h: 0.3, fontSize: 11, color: GR, isTextBox: true, margin: 0 }); };
const bl = (arr) => arr.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < arr.length - 1, paraSpaceAfter: 8 } }));

let s = p.addSlide(); s.background = { color: OR };
s.addText("Tourism Destination Spatial Intelligence", { x: 0.8, y: 2.2, w: 11.5, h: 1.2, fontSize: 42, bold: true, color: "FFFFFF", isTextBox: true, margin: 0 });
s.addText("Wilayah mana memiliki kunjungan tinggi relatif terhadap jumlah destinasi?", { x: 0.8, y: 3.5, w: 11.5, h: 0.6, fontSize: 22, color: "FFFFFF", isTextBox: true, margin: 0 });
s.addText("Proyek 25 | Analisis dan Visualisasi Data Geospasial | [nama / NIM]", { x: 0.8, y: 6.4, w: 11, h: 0.4, fontSize: 14, color: "FFE9D6", isTextBox: true, margin: 0 });
s.addNotes("Buka dengan pertanyaan inti. Tekankan bahwa data sintetis.");

s = p.addSlide(); head(s, "Masalah dan data");
s.addText(bl(["Jumlah destinasi tidak sama dengan daya tarik wilayah", "123 destinasi x 12 bulan (2025), 7 kategori: kunjungan, rating, harga tiket",
  "12 polygon wilayah sintetis (EPSG:4326, luas dihitung di UTM)", "Cleaning: 15 duplikat, 13 koordinat rusak diperbaiki, 7 nilai mustahil dikosongkan",
  "3 destinasi di luar wilayah dicatat, tidak dipaksa masuk"]), { x: 0.7, y: 1.6, w: 12, h: 4.8, fontSize: 20, color: DK, valign: "top", isTextBox: true });

s = p.addSlide(); head(s, "Metode");
s.addText(bl(["Spatial join titik ke polygon (within) - per destinasi unik, bukan per baris", "Rasio = total / total: kunjungan per destinasi wilayah",
  "Wilayah dengan destinasi < 3 ditandai kurang andal", "Kuadran: kunjungan/destinasi vs jumlah destinasi (batas = median)",
  "Dashboard Dash: filter wilayah, kategori, periode; 3 KPI; 5 visual"]), { x: 0.7, y: 1.6, w: 12, h: 4.8, fontSize: 20, color: DK, valign: "top", isTextBox: true });

s = p.addSlide(); head(s, "Hasil: kunjungan per destinasi");
s.addImage({ path: O + "fig_peta.png", x: 0.7, y: 1.4, w: 8.3, h: 3.47 });
s.addText([{ text: "120", options: { fontSize: 40, bold: true, color: OR, breakLine: true } }, { text: "destinasi ber-wilayah", options: { fontSize: 14, color: GR, breakLine: true } },
  { text: "16,97 jt", options: { fontSize: 40, bold: true, color: OR, breakLine: true } }, { text: "total kunjungan", options: { fontSize: 14, color: GR, breakLine: true } },
  { text: "4,20", options: { fontSize: 40, bold: true, color: OR, breakLine: true } }, { text: "rerata rating", options: { fontSize: 14, color: GR } }],
  { x: 9.5, y: 1.4, w: 3.3, h: 4.2, isTextBox: true, valign: "top" });
s.addText("Wilayah 12 (194 rb) dan 10 (191 rb) unggul; Wilayah 07 terbesar secara total tetapi hanya peringkat 5 per destinasi. 4 wilayah tanpa destinasi.",
  { x: 0.7, y: 5.2, w: 8.3, h: 1.2, fontSize: 18, color: DK, isTextBox: true, margin: 0, valign: "top" });

s = p.addSlide(); head(s, "Insight");
s.addImage({ path: O + "fig_bar.png", x: 0.7, y: 1.4, w: 4.7, h: 2.97 }); s.addImage({ path: O + "fig_kategori.png", x: 5.6, y: 1.4, w: 4.7, h: 2.97 });
s.addText(bl(["Total vs relatif: korelasi peringkat hanya 0,45", "Belanja, Taman Rekreasi, Kuliner memimpin per destinasi", "Puncak Des dan Jul; terendah Feb dan Sep",
  "Wilayah 08: kunjungan relatif tinggi, destinasi sedikit"]), { x: 0.7, y: 4.6, w: 11.8, h: 2.2, fontSize: 17, color: DK, valign: "top", isTextBox: true });
s.addImage({ path: O + "fig_tren.png", x: 10.5, y: 1.4, w: 2.4, h: 1.5 });

s = p.addSlide(); head(s, "Bias dan rekomendasi");
s.addText([{ text: "Potensi bias", options: { bold: true, color: OR, fontSize: 22, breakLine: true } }, ...bl(["n kecil: Wilayah 02 hanya 1 destinasi", "MAUP: hasil bergantung bentuk polygon",
  "Sel kosong tidak diisi nol", "Data sintetis, titik bukan luas kawasan"])], { x: 0.7, y: 1.6, w: 5.8, h: 4.8, fontSize: 18, color: DK, valign: "top", isTextBox: true });
s.addText([{ text: "Rekomendasi lanjutan", options: { bold: true, color: OR, fontSize: 22, breakLine: true } }, ...bl(["Ganti dengan data resmi (BPS, OSM, dinas)", "Tambah kapasitas dan waktu tempuh",
  "Hitung ketidakpastian (bootstrap)", "Kaji penambahan atraksi di Wilayah 08"])], { x: 6.9, y: 1.6, w: 5.8, h: 4.8, fontSize: 18, color: DK, valign: "top", isTextBox: true });

s = p.addSlide(); head(s, "Demo dan kesimpulan");
s.addText(bl(["Demo: python dashboard/app.py - ubah filter, KPI, peta, dan insight ikut berubah", "Jumlah destinasi terbanyak tidak otomatis paling efektif per destinasi",
  "Wilayah 12 dan 10 kuat di kedua ukuran; Wilayah 08 berpotensi", "Semua temuan perlu diuji pada data aktual"]), { x: 0.7, y: 1.6, w: 12, h: 4.5, fontSize: 22, color: DK, valign: "top", isTextBox: true });
p.writeFile({ fileName: "presentasi.pptx" }).then(() => console.log("ok"));
