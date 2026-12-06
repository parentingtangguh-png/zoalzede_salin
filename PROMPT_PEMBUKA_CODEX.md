# Prompt pembuka untuk Codex

Tempelkan isi blok di bawah sebagai pesan pertama di sesi Codex. Perbarui SHA bila sudah bergerak.

---

Kamu melanjutkan pekerjaan bank soal Matematika Fase B/C di repo ini.

**Repo:** `d:\ribuan_pengguna\CLAUDE\zoalzede_salin`
**Cabang:** `docs/ceklis-field-didaktis` · **SHA:** `dea4d6f` · 41 commit di depan `main`

## Langkah pertama, sebelum menyentuh apa pun

Baca tiga berkas ini, dalam urutan ini, utuh:

1. `HANDOFF_CODEX.md` — latar belakang, tujuan akhir, posisi faktual, urutan kerja, dan daftar hal yang pernah menjebak.
2. `CLAUDE.md` — bagian "Batasan kerja — larangan keras" (13 butir) dan tabel catatan terbuka T1–T10.
3. `hierarki_CP_ATP_TP_KM_Indikator.md` bagian 1 dan 3.5, lalu `TARGET_AKHIR.md` bagian "Ceklis lolos field didaktis".

Kedua dokumen terakhir adalah **sumber kebenaran tunggal**, dalam urutan: hierarki → target akhir → kode. Perubahan aturan ditulis ke dokumen lebih dahulu, baru ke kode. Pernah terjadi kode menyalip dokumen di 96–100% soal tanpa ada yang menahannya, sehingga dokumen berhenti berfungsi sebagai kompas.

Jangan mulai mengubah kode sebelum ketiganya selesai dibaca. Setelah itu, nyatakan kembali dengan kata-katamu sendiri: apa tujuan akhirnya, dan apa tugas pertamamu. Aku ingin tahu bacaannya nyangkut sebelum ada yang ditulis.

## Keadaan sekarang, ringkas

173 indikator · 6.920 soal · 491 varian pertanyaan, semuanya tertutup panduan berslot.
`periksa.py` exit 0 · `audit_tambalan.py` bersih · `soal/` dan `dist/bank/` 173/173 identik.
Ceklis field didaktis: **99% butir tegak** (87.374/87.876).
Seluruh 6.920 SVG berstatus `MENUNGGU_CHATGPT_SITES` — nol disetujui, dan itu disengaja.

## Yang akan merusak data bila dilanggar

- **Jangan `python soal_generator/generate_all.py --force`** untuk memperbaiki field teks. Regenerasi menghapus `ilustrasi_svg` yang sudah disetujui. Pakai `patch_teks_soal.py`, yang tanpa argumen hanya melaporkan dan menuntut `--tulis` untuk menulis.
- **Jangan menyentuh** `ilustrasi_svg`, `ilustrasi_svg_source_hash`, `status_visual`, `prompt_gambar`, `prompt_gambar_hash`, `spesifikasi_visual`, `prompt_aset` — kecuali lewat jalur batch visual resmi di `CLAUDE.md`.
- **Jangan menyunting `dist/`.** Ia dihapus `shutil.rmtree` setiap build. Sunting `soal/*.json`, lalu `build_pages.py`.
- **Jangan mengubah semantik "satu soal benar hanya jika seluruh kriteria rubrik terpenuhi."** Usulan butir inti, bobot, atau ambang per soal sudah ditolak pemilik proyek.
- **Jangan push ke `main`.**
- Setiap tambalan yang bersumber dari pembentukan ulang wajib lewat `audit_tambalan.py`.

## Tugas pertama: tutup T10

181 soal pada 6 indikator tidak dapat digambar. `prompt_gambar` dan `prompt_gambar_hash`-nya identik untuk seluruh 40 soal, sementara kuncinya berbeda. Pada `c_clock_reading`, soal berkunci `pukul 02.10` dan `pukul 05.10` berbagi satu `deskripsi_gambar` yang berbunyi "jarum pendek dan jarum panjang terlihat" — tanpa menyebut ke mana jarumnya menunjuk. Tidak ada penggambar yang bisa menghasilkan jam yang benar dari instruksi itu, dan satu SVG tidak bisa sekaligus menunjukkan dua waktu.

Indikatornya: `IDR-MTK-C-K6-P.3-KM01-I01`, `IDR-MTK-C-K6-P.8-KM01-I01`, `IDR-MTK-C-K6-G.4-KM02-I01`, `IDR-MTK-C-K6-G.2-KM01-I01`, `IDR-MTK-B-K3-B.1-KM03-I01`, `IDR-MTK-C-K6-G.4-KM01-I01`.

Perbaikannya di `_deskripsi_fase_bc()` pada `soal_generator/generator.py`: deskripsi harus menyebut isi yang membedakan soal — posisi jarum jam, besar sudut, koordinat peta, tampak bangun. Karena `prompt_gambar` ikut berubah, ini pembentukan ulang; tidak ada SVG disetujui yang hilang sebab keenam indikator itu sudah `MENUNGGU_CHATGPT_SITES`.

Satu hal yang perlu dijaga sendiri: **`teks` tidak boleh ikut menyebut jawabannya.** Pada soal baca jam, waktunya memang yang ditanyakan — ia harus muncul di `deskripsi_gambar` supaya dapat digambar, tetapi tidak di `teks` atau `pertanyaan`. T8 menyelesaikan persoalan yang sama pada penandaan nilai tempat; tirulah pemisahan itu.

T10 mendahului rintisan SVG. Jangan menyiapkan batch SVG sebelum ia tertutup.

## Cara melapor

Satu langkah per commit. Setiap laporan memuat, dengan angka:

```
SHA                         : <short sha>
python soal_generator/periksa.py          -> exit <n>
python soal_generator/audit_tambalan.py   -> <bersih | rincian pelanggaran>
python soal_generator/ukur_ceklis.py --banding soal_generator/ukur_ceklis_baseline.json
varian pertanyaan tertutup  : n/491
```

Laporkan selisih terukur, bukan pernyataan selesai. Penurunan angka yang sudah diperkirakan dinyatakan sebagai penurunan, jangan disembunyikan. `ukur_ceklis.py` selalu exit 0 — ia mengukur, bukan menggagalkan; butir **indikatif** (saat ini E2) jangan dipakai menggagalkan build.

Bila meter bergerak tajam, periksa meternya dahulu sebelum mempercayai angkanya. Ia pernah salah ke dua arah: pencocokan kunci secara substring memberi 443 lolos palsu, dan membandingkan terhadap label alih-alih teks pilihan memberi 1.200 gagal palsu.

## Yang menunggu keputusan pemilik proyek, bukan keputusanmu

**T9** — 293 soal pada 11 indikator kembar diukur atas `(teks, pertanyaan)`. Dari jumlah itu, 112 soal dibedakan hanya oleh `deskripsi_gambar`-nya. Apakah pembeda yang hanya ada di gambar sah menurut hierarki 3.5, atau `teks` wajib ikut membedakan — tanyakan, jangan diputuskan sendiri.

Temuan lain di luar lingkup: catat terpisah lalu tanyakan. Jangan diperbaiki diam-diam dalam commit yang sama.
