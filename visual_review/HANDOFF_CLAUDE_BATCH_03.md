# Handoff Audit Claude — Batch 03

- SHA sumber: `298fb1c9159ce7966af86673efe9d79790793955`
- Preflight: `codex/batch03-preflight-refresh` @ `f47f2ee77052613cb66e3c172913f74a06da7506`
- Branch produksi: `codex/svg-batch03-review`
- Cakupan: 30 indikator, 1.200 soal = 1.200 SVG (masing-masing indikator 10 DIA, 10 PGT, 10 PYN, 10 CU).
- Field JSON yang diubah: `ilustrasi_svg`, `ilustrasi_svg_source_hash`, `status_visual` saja. Status tetap `PERLU_DITINJAU`; hash sumber SVG sama dengan `prompt_gambar_hash`.
- Preview lengkap inline: `visual_review/preview-svg-batch-03.html` (menampilkan ID indikator dan ID soal penuh; filter ID/jenis/indikator tersedia).
- Validator: `python soal_generator/periksa.py` — exit 0. Build: `python soal_generator/build_pages.py` — exit 0.
- Pemeriksaan teknis: 1.200/1.200 SVG unik, valid XML, inline satu baris, `viewBox="0 0 1200 900"`, tanpa script atau rujukan eksternal di SVG.
- Sampling visual lokal: ilustrasi kelompok/perkalian, pembagian, struk, grid dan nilai desimal, garis bilangan, kartu pecahan, perbandingan pecahan, dan tabel data terbaca; tidak ditemukan objek terpotong atau saling tumpang tindih pada sampel.
- Pengecualian: belum ada; status visual tetap menunggu audit Claude. Preview disimpan di branch dan dapat dibuka sebagai HTML; URL HTTPS yang merender preview belum disediakan.

## Permintaan audit

Audit semantik dan visual seluruh 1.200 SVG pada preview. Cocokkan masing-masing terhadap `prompt_gambar`, `deskripsi_gambar`, dan `spesifikasi_visual` pada soal sumber. Periksa jumlah, susunan, label, nilai/rentang, keterbacaan, clipping, tumpang tindih, dan kebocoran jawaban. Laporkan temuan dengan ID indikator dan ID soal penuh; jangan mengubah sumber atau menyetujui batch.
