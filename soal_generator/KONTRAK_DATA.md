# Kontrak Generator → JSON → Browser

Dokumen ini menetapkan sumber kebenaran, tanggung jawab, dan status setiap
tahap bank soal. Gunakan kontrak yang sama saat menambah mata pelajaran atau
fase agar generator, berkas soal, dan halaman tidak menafsirkan data dengan
aturan yang berbeda.

## Definisi dan fungsi

| Bagian | Fungsi | Status yang dapat dibuktikan |
| --- | --- | --- |
| Konfigurasi generator (`config.json`) | Menetapkan indikator, metadata kurikulum, jenis soal, metode dasar, alokasi kategori, serta kombinasi parameter yang boleh dibentuk. | **Dikonfigurasi** setelah lulus `periksa_config`; ini belum berarti soal sudah dibuat. |
| Generator (`generator.py`, `generate_all.py`) | Membentuk soal dari konfigurasi, template, dan kombinasi teralokasi. Soal dibentuk di memori lebih dulu. | **Dibentuk** setelah seluruh soal tersedia di memori; belum menjadi sumber yang dibaca situs. |
| Pemeriksa (`periksa.py`) | Memeriksa konfigurasi, struktur dan isi hasil, hubungan metode dengan jawaban/rubrik, serta aturan lintas berkas sebelum hasil ditulis. | **Lolos pemeriksaan** hanya jika tidak ada temuan yang menggagalkan proses. Pemeriksaan bukan persetujuan semantik manusia. |
| Berkas kanonis `soal/<ID-INDIKATOR>.json` | Menyimpan data soal yang sudah dibentuk dan lolos pemeriksaan. Berkas ini menjadi sumber yang dibaca builder. | **Tersimpan** ketika JSON valid dan identitas berkas sama dengan `indikator_id`. |
| Builder Pages (`build_pages.py`) | Menyalin JSON kanonis ke `dist/bank/`, membuat manifest, merender SVG dari spesifikasi visual, dan menyiapkan berkas situs. | **Dibangun** setelah proses builder selesai tanpa galat. `dist/` adalah keluaran, bukan sumber data. |
| Browser (`pages/app.js`) | Membaca manifest dan JSON hasil build, lalu menampilkan soal, panduan, stimulus, dan komponen penilaian. Browser tidak mengarang atau memperbaiki isi soal. | **Tampil lokal** setelah build dibuka melalui server HTTP; **live** setelah workflow Pages sukses dan hasil terbit dapat dibuka. |

Alur normalnya adalah:

```text
Konfigurasi → Generator → Pemeriksaan → soal/<ID>.json → Builder → dist/ → Pages → Browser
```

Satu tahap tidak otomatis membuktikan tahap berikutnya. Contohnya, status
“dibentuk” tidak membuktikan soal telah ditulis, dan commit ke `main` tidak
sendiri membuktikan Pages sudah menerbitkan build tersebut.

## Kontrak data penilaian

`kategori_kecakapan` dan `metode_penilaian` memiliki fungsi berbeda. Kategori
menjelaskan tingkat kecakapan/tuntutan tugas. Metode menentukan cara orang tua
atau sistem memberi nilai. Tampilan penilaian **wajib mengikuti
`metode_penilaian`**, bukan menebaknya dari kategori.

| `metode_penilaian` | Data wajib per soal | Perilaku browser |
| --- | --- | --- |
| `Otomatis` | `pilihan` dengan kunci `a`, `b`, `c`, serta `jawaban` yang menunjuk salah satu kunci itu. Tidak menggunakan `rubrik`. | Tampilkan pilihan radio A/B/C. Setelah jawaban dipilih, tampilkan skor 0 atau 1 beserta kunci. Bila pilihan atau kunci tidak lengkap, tampilkan masalah data; jangan menggantinya dengan rubrik. |
| `Orang tua` | `rubrik` berupa daftar kriteria yang tidak kosong. Tidak menggunakan `pilihan`. | Tampilkan satu ceklis per kriteria. Nilai adalah jumlah kriteria tercentang dari jumlah seluruh kriteria. |

Kebijakan kurikulum saat ini menetapkan Kategori III sebagai `Orang tua`;
kategori lain mengikuti metode dasar indikator. Kebijakan tersebut divalidasi
oleh generator/pemeriksa, tetapi tidak mengubah aturan render: browser tetap
membaca metode pada soal aktif. Jika metode tidak dikenal atau tidak ada,
browser menampilkan status data yang belum lengkap dan tidak memilih model
penilaian secara diam-diam.

## Pemetaan sumber ke tampilan

- `panduan` → isi Panduan Orang Tua, tanpa diringkas atau ditulis ulang oleh
  browser.
- `pertanyaan` → teks pertanyaan, sesuai isi JSON.
- `rubrik[]` → kriteria ceklis per butir untuk metode `Orang tua`.
- `pilihan` dan `jawaban` → pilihan serta dasar skor untuk metode `Otomatis`.
- `deskripsi_gambar` → acuan isi gambar yang dimaksud.
- `prompt_gambar` → instruksi turunan dari deskripsi dan aturan gaya; ChatGPT
  Sites menggunakannya untuk membuat gambar, bukan browser.
- `prompt_gambar_hash` → hash SHA-256 prompt kanonis agar hasil gambar dapat
  diikat ke teks prompt yang tepat.
- `ilustrasi_svg` → SVG hasil ChatGPT Sites yang telah disetujui dan menjadi
  gambar persis yang dimuat browser.
- `spesifikasi_visual` → data terstruktur untuk memeriksa hubungan gambar
  dengan isi soal dan mengikat hasil melalui `source_hash`; bukan jalur gambar
  produksi baru.

Untuk `soal_type: sortir_atribut`, konfigurasi `atribut: mixed` berarti dimensi
berbeda boleh dipakai pada soal yang berbeda. Satu soal tetap memakai tepat satu
dimensi (`warna`, `bentuk`, atau `ukuran`); label kelompok dalam satu soal tidak
boleh mencampur dimensi. JSON mencatat dimensi yang benar-benar dipakai pada
field `atribut`. Untuk soal pengelompokan bentuk, gunakan objek netral `keping`
agar bentuk benda tidak membatasi atau bertentangan dengan label kelompok.

Status gambar baru bersifat eksplisit:

- `MENUNGGU_CHATGPT_SITES`: generator sudah membuat soal dan prompt; belum ada
  SVG. Browser menyatakan gambar belum dibuat.
- `PERLU_DITINJAU`: JSON memuat `ilustrasi_svg` serta
  `ilustrasi_svg_source_hash` yang cocok dengan `prompt_gambar_hash`,
  tetapi gambar belum disetujui. Browser tidak menampilkannya.
- `DISETUJUI_CHATGPT_SITES`: SVG lolos validasi teknis dan tinjauan visual.
  Builder menerbitkan file visual berdasarkan persis pada `ilustrasi_svg`, lalu
  browser memuat file tersebut. Browser tidak membuat ulang atau mengganti
  gambar itu dengan renderer lain.

Data lama yang belum memiliki `status_visual` sementara tetap berada pada jalur
renderer lama. Itu status migrasi, bukan pola untuk soal baru. Soal baru yang
dihasilkan generator selalu menunggu keluaran ChatGPT Sites.

Untuk audit, cocokkan ID soal aktif di browser dengan ID pada berkas indikator,
lalu bandingkan teks dan kriteria langsung. Skor di browser adalah hasil
interaksi pengguna dengan data sumber, bukan field baru yang ditulis kembali
ke JSON.

## Template penerapan untuk mapel atau fase baru

1. Tambahkan metadata dan indikator ke konfigurasi bersama ID yang mengikuti
   pola kurikulum. Tetapkan metode dasar, alokasi kategori, jenis soal, dan
   kombinasi parameter secara eksplisit.
2. Pastikan setiap jenis soal memakai handler/template yang tepat. Tambahkan
   aturan atau handler khusus di generator bila struktur kontennya berbeda;
   jangan menambal JSON hasil secara manual untuk menghindari generator.
3. Bentuk berkas melalui alur normal `generate_all.py`. Pemeriksaan config dan
   hasil harus bersih sebelum berkas ditulis. Gunakan `--force` hanya ketika
   memang bermaksud membentuk ulang berkas yang sudah ada.
4. Pastikan setiap berkas mengikuti amplop JSON kanonis:

   ```json
   {
     "indikator_id": "<ID indikator>",
     "metode_penilaian": "Otomatis | Orang tua | Bervariasi",
     "total_soal": 40,
     "soal": []
   }
   ```

   Setiap objek dalam `soal` membawa `id`, `jenis`, `no`, kategori, metode,
   pertanyaan, panduan, stimulus/deskripsi/prompt, spesifikasi visual, status
   visual, dan tepat satu bentuk penilaian yang diwajibkan metode.
5. Serahkan prompt soal kepada ChatGPT Sites. Simpan keluaran SVG per soal di
   `ilustrasi_svg`, salin `prompt_gambar_hash` ke
   `ilustrasi_svg_source_hash`, lalu tandai `PERLU_DITINJAU`. Setelah memeriksa
   gambar terhadap deskripsi dan stimulus, tandai `DISETUJUI_CHATGPT_SITES`.
6. Bangun Pages dengan `python soal_generator/build_pages.py`. Builder
   memvalidasi SVG yang disetujui dan menyalin persis isi `ilustrasi_svg` ke
   aset produksi. SVG yang menunggu atau belum disetujui tidak diterbitkan.
7. Publikasikan melalui workflow Pages. Catat commit yang diterbitkan dan
   pastikan status workflow sukses.
8. Buka indikator di browser dan cocokkan sekurangnya satu contoh setiap
   kombinasi jenis soal dan metode penilaian yang digunakan. Periksa teks
   sumber, gambar, pilihan/rubrik, navigasi, dan skor.

## Batas sumber kebenaran

- Dokumen kurikulum menentukan makna indikator dan kebijakan kategori/metode.
- Konfigurasi dan kode generator menentukan bagaimana bank soal dibentuk.
- `soal/*.json` menentukan isi soal yang disediakan untuk situs.
- Untuk soal baru, SVG ChatGPT Sites yang berstatus disetujui dalam JSON adalah
  sumber visual yang diterbitkan; `pages/app.js` hanya memuat aset tersebut.
- `spesifikasi_visual` mengikat gambar ke data soal, sedangkan deskripsi dan
  prompt menjelaskan instruksi generasinya.
- Pillow, Blender, dan renderer SVG lama bukan bagian dari jalur kebenaran
  gambar baru.
- `dist/` dan situs live adalah keluaran build. Jika tampilan salah, telusuri
  kembali JSON sumber dan kode renderer untuk menemukan tahap yang berbeda.

Perubahan terhadap kontrak ini harus diikuti pembaruan pemeriksa, generator,
browser, dan dokumentasi yang terdampak dalam perubahan yang sama.

