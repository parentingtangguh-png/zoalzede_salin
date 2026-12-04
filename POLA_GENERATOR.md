# Definisi dan Pola Generator — Fase B dan C

**Dibuat:** 2026-12-04
**Penulis:** Teguh Riyono
**Dasar:** Pelajaran dari Fase A (`zoalzede/soal_generator/generator.py` + `config.json`)

---

## 1. Anatomi satu soal_type

Setiap `soal_type` di Fase A terdiri atas tiga komponen yang harus ditulis bersama:

### 1.1 `space_*(cfg, jenis_p, ...)` — ruang parameter

Fungsi yang mengembalikan **list semua kombinasi parameter yang mungkin** untuk satu indikator + satu jenis soal. Kombinasi inilah yang dialokasikan oleh `alokasi_kombinasi()` agar tidak ada soal duplikat antarindikator atau antarjenis.

Pola tuple yang dikembalikan tergantung apa yang membedakan soal satu dari soal lain. Contoh:
- `kumpulan_benda` → `(benda, n)` — benda apa dan berapa
- `subitasi` → `(benda, n, susunan)` — susunan ikut masuk karena mempengaruhi tampilan
- `teks_cerita` → `(tokoh, benda, a, b, h)` — tokoh dan benda ikut masuk karena ada di stimulus

**Aturan kunci:** semua dimensi yang membuat soal terlihat berbeda harus masuk ke tuple. Jika tidak masuk, anti-duplikasi tidak bisa bekerja.

### 1.2 `build_*(ind_id, ind_cfg, jenis, no, combo, global_cfg)` — perakit soal

Fungsi yang menerima satu `combo` dari `space_*` dan menghasilkan satu `dict` soal dengan semua field wajib:
- `pertanyaan` / `tugas`
- `jawaban` / `kunci` (untuk Otomatis: `{'a': ..., 'b': ..., 'c': ...}` + `kunci`)
- `panduan` — panduan orang tua
- `teks` (untuk Teks cerita)
- field tambahan soal_type-spesifik

Field yang diisi otomatis oleh `build_soal()` setelah builder selesai:
- `stimulus`, `deskripsi_gambar` — dari `tambah_stimulus_gambar()`
- `penjelasan_konsep` (PGT) atau `penerapan_nyata` (PYN) — dari `tambah_penjelasan()`
- `metode_penilaian`, `kategori` — dari `terapkan_kategori_dan_penilaian()`
- `prompt_gambar`, `prompt_gambar_hash`, `spesifikasi_visual` — dari `visual_spec.py`
- `status_visual` — selalu `'MENUNGGU_CHATGPT_SITES'`
- field hierarki Gap 1: `cp_id`, `atp_id`, `tp_id`, `km_id`, `km_rumusan`, `indikator_rumusan`

### 1.3 Entri di `get_param_space()` dan `build_soal()`

```python
# di get_param_space():
elif st == 'nama_soal_type':
    return space_nama_soal_type(global_cfg, jp, ...)

# di build_soal():
elif st == 'nama_soal_type':
    return build_nama_soal_type(ind_id, ind_cfg, jenis, no, combo, global_cfg)
```

---

## 2. Atribut gambar SVG

### 2.1 Alur produksi

```
build_*()           ChatGPT Work        reviewer
─────────────────   ─────────────────   ──────────────────────────
deskripsi_gambar ──→ (baca, pahami)
prompt_gambar    ──→ (instruksi utama) ──→ ilustrasi_svg
prompt_gambar_hash                        ilustrasi_svg_source_hash
spesifikasi_visual                        status_visual: PERLU_DITINJAU
status_visual:                                      ↓
  MENUNGGU_CHATGPT_SITES                status_visual: DISETUJUI_CHATGPT_SITES
```

### 2.2 Peran setiap atribut

| Atribut | Dibuat oleh | Fungsi | Boleh diubah setelah soal dibuat? |
|---|---|---|---|
| `deskripsi_gambar` | `build_*()` | Spesifikasi lengkap isi gambar: objek, jumlah, susunan, teks yang tampil | Tidak — mengubah deskripsi = soal berubah |
| `prompt_gambar` | `build_*()` | Instruksi lengkap untuk ChatGPT Work; diturunkan dari `deskripsi_gambar` + aturan gaya | Tidak — perubahan membatalkan hash |
| `prompt_gambar_hash` | `build_soal()` inline | SHA-256 dari `prompt_gambar`; pengikat antara prompt dan SVG | Tidak — dihitung otomatis |
| `spesifikasi_visual` | `build_*()` | Dict turunan: template, data visual, deskripsi, hash sumber; dipakai validator untuk cek konsistensi | Tidak — dihitung otomatis |
| `prompt_aset` | `build_*()` | Brief aset gambar yang bisa dipakai ulang (mis. satu kelereng); katalog referensi | Tidak |
| `ilustrasi_svg` | ChatGPT Work | SVG inline hasil pembuatan; `viewBox="0 0 1200 900"`, rasio 4:3, tanpa skrip/rujukan eksternal | Hanya ChatGPT Work |
| `ilustrasi_svg_source_hash` | ChatGPT Work | Harus sama persis dengan `prompt_gambar_hash` — bukti SVG dibuat dari prompt yang benar | Hanya ChatGPT Work |
| `status_visual` | generator / ChatGPT Work / reviewer | Status pipeline: `MENUNGGU_CHATGPT_SITES` → `PERLU_DITINJAU` → `DISETUJUI_CHATGPT_SITES` | Sesuai peran |

### 2.3 Yang tidak boleh masuk ke `deskripsi_gambar` atau `prompt_gambar`

- Kunci jawaban, rubrik, atau petunjuk yang mengarahkan ke jawaban benar
- Pertanyaan atau tugas anak
- Langkah panduan orang tua
- Alasan teknis bagi pembuat gambar (mis. "karena soal ini tentang penjumlahan")

### 2.4 Kewajiban `build_*()` untuk soal bergambar

Setiap `build_*()` yang menghasilkan soal dengan label stimulus `Gambar`, `Kombinasi`, `Diagram`, atau `Tabel` wajib mengisi:

```python
soal['deskripsi_gambar'] = "..."   # konkret: sebut jumlah, posisi, teks persis
soal['prompt_gambar']    = "..."   # instruksi gaya + isi, diturunkan dari deskripsi
soal['spesifikasi_visual'] = {...} # dict field visual yang diizinkan per soal_type
```

`ilustrasi_svg`, `ilustrasi_svg_source_hash`, dan `status_visual` **tidak diisi builder** — generator mengisi `status_visual: 'MENUNGGU_CHATGPT_SITES'` sebagai nilai awal, sisanya diisi ChatGPT Work dan reviewer.

---

## 3. Jenis stimulus per soal_type

Dari `_STIMULUS_TYPE` di generator.py, pola yang berlaku:

| Tipe stimulus | Dipakai untuk soal_type yang... |
|---|---|
| `'Gambar'` | Stimulus utamanya adalah gambar (kumpulan benda, neraca, pola visual, bangun, pengukuran) |
| `'Lambang bilangan'` | Stimulus utamanya adalah angka/kartu angka tertulis |
| `'Kalimat matematika'` | Stimulus utamanya adalah ekspresi matematika (a + b = ___, kalimat berkotak) |
| `'Teks cerita'` | Stimulus utamanya adalah narasi verbal |
| `'Kombinasi'` | Campuran teks/instruksi dan gambar (mis. `pola_buat`, `pecahan_gambar_tulis`) |
| `'Data'` | Stimulus adalah data mentah yang belum disajikan dalam bentuk diagram atau tabel |
| `'Diagram'` | Stimulus utamanya adalah diagram batang, piktogram, diagram gambar, atau diagram lingkaran |
| `'Tabel'` | Stimulus utamanya adalah tabel (data/frekuensi, rasio, nilai tempat, konversi satuan) |

Label `'Data'`, `'Diagram'`, dan `'Tabel'` digunakan oleh soal_type Fase B/C (lihat hierarki bagian 3.5). Untuk Fase B/C, setiap `soal_type` baru harus ditambahkan ke `_STIMULUS_TYPE`.

---

## 4. Penilaian: Otomatis vs Orang tua

Dari config Fase A:

| Penilaian | Ciri soal_type yang memakainya |
|---|---|
| `Otomatis` | Jawaban berupa pilihan dari tiga opsi a/b/c; satu jawaban benar yang dapat ditentukan secara objektif dari stimulus |
| `Orang tua` | Jawaban berupa respons atau proses yang dinilai rubrik; tidak cukup bila hanya memilih satu dari tiga |

**Pola khusus Kategori III:** Soal kategori III selalu Orang tua terlepas dari `penilaian` di config — ini diatur oleh `terapkan_kategori_dan_penilaian()`. Jadi satu indikator bisa punya kedua metode jika ada soal Kategori III di dalamnya.

---

## 5. jenis_params: parameter per jenis soal

Setiap entri indikator di `config.json` memiliki `jenis_params` dengan kunci `DIA`, `PGT`, `PYN`, `CU`. Isi setiap kunci adalah dict parameter yang diteruskan ke `space_*()`.

**Pola umum parameter:**
- `n_min`, `n_max` — rentang bilangan yang dipakai
- `a_min`, `a_max`, `b_min`, `b_max` — operan operasi
- `hasil_max`, `hasil_min` — batas hasil operasi
- `selisih_min`, `selisih_max` — untuk perbandingan
- parameter soal_type-spesifik lainnya

**Pola rentang per jenis:**
- **DIA** — rentang tengah, mengukur kemampuan awal
- **PGT** — rentang lebih mudah/scaffolded daripada DIA, disertai penjelasan
- **PYN** — rentang lebih sulit/kompleks, menuntut lebih tinggi secara kognitif
- **CU** — rentang serupa DIA atau lebih luas, mengukur hasil akhir

**Contoh dari `kumpulan_benda`:**
```
DIA: n_min=2, n_max=10
PGT: n_min=2, n_max=9   (sedikit lebih mudah)
PYN: n_min=11, n_max=16  (lebih sulit)
CU:  n_min=14, n_max=20  (rentang paling luas)
```

---

## 6. Anti-duplikasi: keluarga_isi dan alokasi_kombinasi

`keluarga_isi(ind_cfg)` menentukan **kunci kelompok** indikator-indikator yang bisa menghasilkan soal identik. Dua indikator yang berbeda tapi memakai `soal_type` dan parameter yang sama akan masuk satu keluarga dan berbagi slot kombinasi.

`alokasi_kombinasi()` menjalankan **augmenting-path matching** untuk membagikan 10 kombinasi unik kepada setiap pasangan `(indikator, jenis)` dalam satu keluarga. Hasilnya deterministik dari config — tidak berubah meski hanya satu indikator yang di-generate.

**Implikasi untuk Fase B/C:** Setiap `soal_type` baru perlu ditambahkan ke `_SATU_PEMBANGUN` (jika ada alias) dan `_ARG_ISI` (parameter apa yang membedakan isi soal). Kalau tidak, keluarga_isi tidak bisa membedakan indikator yang seharusnya terpisah.

---

## 7. Pola yang perlu ditetapkan untuk setiap soal_type Fase B/C

Untuk setiap `soal_type` baru, tentukan:

| Hal yang ditetapkan | Pertanyaan yang dijawab |
|---|---|
| **Tuple space_***  | Dimensi apa yang membedakan satu soal dari soal lain? |
| **Jenis stimulus** | Apa yang dilihat anak: gambar, angka, kalimat, cerita, atau kombinasi? |
| **Penilaian** | Apakah jawaban bisa dipilih dari 3 opsi (Otomatis) atau harus dinilai rubrik (Orang tua)? |
| **jenis_params DIA** | Rentang/parameter untuk soal diagnostik |
| **jenis_params PGT** | Lebih mudah/scaffolded; penjelasan konsep muncul sebelum soal |
| **jenis_params PYN** | Lebih menantang secara kognitif; penerapan nyata muncul setelah soal |
| **jenis_params CU** | Mengukur hasil; biasanya rentang serupa atau lebih luas dari DIA |
| **keluarga_isi** | Apakah ada indikator lain yang bisa menghasilkan soal identik? |

---

## 8. Pola yang diturunkan untuk soal_type Fase B/C

Berdasarkan pola Fase A, berikut penetapan awal untuk 59 soal_type Fase B/C. Ini **rumusan kerja** — perlu diverifikasi saat implementasi setiap soal_type.

### Fase B

| soal_type | Stimulus | Penilaian | Dimensi space utama | Catatan |
|---|---|---|---|---|
| `b_number_sense` | Gambar | Otomatis | `(benda, n, konteks)` | Mirip `kumpulan_benda` tapi skala 10.000 |
| `b_place_value` | Gambar | Otomatis | `(n, tipe_pertanyaan, sajian)` | Mirip `tabel_nilai_tempat`; skala 10.000 |
| `b_add_sub_1000` | Kalimat matematika / Teks cerita | Otomatis | `(a, b, h, operasi, konteks)` | Mirip `kalimat_operasi` + `teks_cerita` |
| `b_unknown_add_sub_100` | Kalimat matematika | Otomatis | `(posisi_kotak, a, b, c)` | Identik `kalimat_kotak` |
| `b_patterns_add_sub_100` | Gambar | Otomatis / Orang tua | `(unsur, pola, panjang, tipe)` | Mirip `pola_lanjut` |
| `b_mult_div_100` | Gambar / Kalimat matematika | Otomatis | `(a, b, h, operasi, sajian)` | Operasi perkalian & pembagian |
| `b_multiples_factors` | Lambang bilangan | Otomatis | `(n, tipe)` | tipe: kelipatan / faktor |
| `b_money_thousands` | Gambar / Teks cerita | Otomatis | `(nominal, tokoh, konteks)` | Uang ribuan |
| `b_equivalent_fractions` | Gambar | Otomatis | `(pembilang, penyebut, sajian)` | Pecahan senilai |
| `b_fraction_compare` | Gambar / Lambang bilangan | Otomatis | `(p1, q1, p2, q2, tipe)` | Pembilang satu atau penyebut sama |
| `b_decimal_sense` | Lambang bilangan | Otomatis | `(n_desimal, konteks)` | Intuisi desimal |
| `b_tenths_hundredths_percent` | Lambang bilangan / Gambar | Otomatis | `(nilai, bentuk_asal, bentuk_tujuan)` | Konversi persepuluhan/perseratusan/% |
| `b_shape_properties` | Gambar | Otomatis | `(bangun, atribut, tipe_pertanyaan)` | Ciri bangun datar |
| `b_compose_decompose_shapes` | Gambar | Otomatis / Orang tua | `(bangun_asal, bangun_komponen, operasi)` | Komposisi/dekomposisi bangun |
| `b_measure_standard` | Gambar | Otomatis | `(benda, nilai, satuan, tipe)` | Panjang & berat baku |
| `b_unit_conversion` | Lambang bilangan / Kalimat matematika | Otomatis | `(nilai, satuan_asal, satuan_tujuan)` | cm↔m, g↔kg |
| `b_area_volume` | Gambar | Otomatis | `(bentuk, ukuran, satuan, tipe)` | Luas & volume satuan tidak baku & baku |
| `b_data_analyze` | Diagram / Tabel | Otomatis | `(kategori, jumlah, mode, pertanyaan)` | mode=diagram→Diagram; mode=tabel→Tabel |
| `b_data_construct` | Diagram / Tabel | Orang tua | `(kategori, jumlah, mode)` | Membuat representasi data; label mengikuti mode |

### Fase C

| soal_type | Stimulus | Penilaian | Dimensi space utama | Catatan |
|---|---|---|---|---|
| `c_read_write_1000000` | Lambang bilangan | Otomatis | `(n, arah)` | arah: angka→kata / kata→angka |
| `c_place_value_1000000` | Gambar / Lambang bilangan | Otomatis | `(n, tipe, sajian)` | Mirip `tabel_nilai_tempat`; skala 1.000.000 |
| `c_money` | Teks cerita | Otomatis | `(nominal, tokoh, konteks_operasi)` | Masalah nilai uang |
| `c_four_operations_100000` | Kalimat matematika / Teks cerita | Otomatis | `(a, b, h, operasi)` | 4 operasi bilangan cacah 100.000 |
| `c_multiples_factors` | Lambang bilangan | Otomatis | `(n, tipe)` | tipe: kelipatan / faktor |
| `c_lcm_gcf` | Lambang bilangan | Otomatis | `(n1, n2, tipe)` | tipe: KPK / FPB; 2 bilangan |
| `c_lcm_gcf_problems` | Teks cerita | Otomatis | `(n1, n2, tipe, tokoh, konteks)` | Masalah sehari-hari KPK/FPB |
| `c_fraction_compare` | Lambang bilangan / Gambar | Otomatis | `(p1, q1, p2, q2, tipe)` | Pecahan campuran |
| `c_fraction_add_sub` | Kalimat matematika | Otomatis | `(p1, q1, p2, q2, operasi)` | Penyebut sama/berbeda |
| `c_fraction_mult_div` | Kalimat matematika | Otomatis | `(p, q, bil_asli, operasi)` | Pecahan × bilangan asli |
| `c_fraction_conversion` | Lambang bilangan | Otomatis | `(nilai, bentuk_asal, bentuk_tujuan)` | Pecahan ↔ desimal ↔ persen |
| `c_decimal_compare` | Lambang bilangan | Otomatis | `(d1, d2, tipe)` | Perbandingan & urutan desimal |
| `c_operation_properties` | Kalimat matematika | Otomatis | `(a, b, c, operasi, sifat)` | Komutatif/asosiatif/distributif |
| `c_unknown_operations` | Kalimat matematika | Otomatis | `(posisi, a, b, c, operasi)` | Nilai belum diketahui |
| `c_multiplicative_patterns` | Gambar / Lambang bilangan | Otomatis | `(pola, panjang, tipe)` | Pola kali/bagi |
| `c_pattern_neighbors` | Lambang bilangan | Otomatis | `(n, posisi, pola)` | Bilangan sebelum/sesudah pola kali/bagi |
| `c_ratio_language` | Teks cerita / Gambar | Otomatis | `(a, b, konteks)` | Bahasa rasio |
| `c_equivalent_ratio_table` | Tabel | Otomatis | `(a, b, faktor, tipe_kosong)` | Tabel rasio setara |
| `c_unit_rate` | Teks cerita | Otomatis | `(nilai, satuan, tokoh)` | Rasio satuan |
| `c_part_part_whole_ratio` | Gambar / Teks cerita | Otomatis | `(bagian_a, bagian_b, tipe)` | Rasio bagian–bagian/keseluruhan |
| `c_ratio_word_problems` | Teks cerita | Otomatis | `(a, b, x, tokoh, konteks)` | Masalah sehari-hari rasio |
| `c_proportion` | Teks cerita | Otomatis | `(a, b, c, operasi, tokoh)` | Proporsi perkalian/pembagian |
| `c_perimeter_area` | Gambar | Otomatis | `(bangun, ukuran, tipe)` | tipe: keliling / luas / gabungan |
| `c_duration_concept` | Gambar | Otomatis | `(durasi, satuan, konteks)` | Konsep durasi |
| `c_clock_reading` | Gambar | Otomatis | `(jam, menit, tipe)` | Jam analog |
| `c_time_conversion` | Lambang bilangan / Kalimat matematika | Otomatis | `(nilai, satuan_asal, satuan_tujuan)` | Konversi satuan waktu |
| `c_duration_problems` | Teks cerita | Otomatis | `(mulai, selesai, durasi, tokoh)` | Masalah durasi |
| `c_angle_concept` | Gambar | Otomatis | `(sudut, tipe_sudut, konteks)` | Konsep besar sudut |
| `c_angle_types` | Gambar | Otomatis | `(sudut, jenis, posisi)` | Identifikasi jenis sudut |
| `c_angle_draw` | Gambar | Orang tua | `(sudut, jenis)` | Menggambar sudut |
| `c_measure_angles` | Gambar | Otomatis | `(sudut, posisi_busur)` | Mengukur dengan busur derajat |
| `c_unknown_angles` | Gambar | Otomatis | `(bangun, sudut_diketahui, posisi_kosong)` | Sudut belum diketahui |
| `c_compose_decompose_3d` | Gambar | Otomatis / Orang tua | `(bangun, komponen, operasi)` | Bangun ruang |
| `c_spatial_views` | Gambar | Otomatis | `(bangun, arah_tampak)` | Tampak depan/atas/samping |
| `c_shape_characteristics` | Gambar | Otomatis | `(bangun_a, bangun_b, atribut)` | Perbandingan karakteristik |
| `c_grid_map` | Gambar | Otomatis | `(ukuran_petak, titik_awal, tujuan)` | Lokasi pada peta berpetak |
| `c_data_analysis` | Diagram / Tabel | Otomatis | `(kategori, jumlah, mode, pertanyaan)` | mode=diagram→Diagram; mode=tabel_frekuensi→Tabel |
| `c_data_construct` | Diagram / Tabel | Orang tua | `(kategori, jumlah, mode)` | Membuat representasi data; label mengikuti mode |
| `c_probability_scale` | Gambar | Otomatis | `(kejadian, posisi_skala)` | Skala kemungkinan |
| `c_probability_compare` | Gambar / Teks cerita | Otomatis | `(kejadian_a, kejadian_b, konteks)` | Membandingkan peluang |

---

## 9. Pola pengecoh (distractor)

Pengecoh dihasilkan di dalam `build_*()` menggunakan dua fungsi pembantu di `generator.py`:

### `make_pilihan_angka(benar, seed_str, n_max, n_min)`
Dipakai bila jawaban adalah angka. Menghasilkan 2 pengecoh dari rentang `[benar-3, benar+3]`, posisi benar diacak per soal (deterministik berdasarkan seed).

**Aturan:**
- `n_min=1` bila konteks pengukuran (panjang, berat, waktu) — nol tidak masuk akal
- `n_max` disesuaikan dengan skala soal: bilangan cacah 10.000 perlu rentang lebih lebar dari bilangan 20

**Pola pengecoh angka yang dipakai Fase A — berlaku juga untuk Fase B/C:**

| Situasi | Jawaban benar | Strategi pengecoh |
|---|---|---|
| Menghitung benda | `n` | `n±1`, `n±2` (dalam rentang wajar) |
| Penjumlahan `a + b` | `a + b` | `a + b ± 1`, atau `a` atau `b` saja (satu operand) |
| Pengurangan `a - b` | `a - b` | `a - b ± 1`, atau `a + b` (salah operasi) |
| Perkalian `a × b` | `a × b` | `a × b ± a` (lewat/kurang satu lompatan), atau `a + b` |
| Pembagian `a ÷ b` | `a ÷ b` | `a ÷ b ± 1`, atau `a × b` |
| Nilai tempat | digit di posisi tertentu | digit posisi sebelah (kiri/kanan) |
| Pecahan/desimal | nilai yang benar | nilai yang beda satu langkah konversi |
| Satuan/konversi | hasil konversi yang benar | konversi arah terbalik, atau nilai tanpa konversi |

### `make_pilihan_teks(benar_idx, options, seed_str)`
Dipakai bila jawaban adalah teks, pola, nama bangun, atau representasi non-angka. Menerima list opsi yang sudah disiapkan builder, mengacak posisi, mengembalikan `pilihan` dan `jawaban`.

**Pola pengecoh teks yang dipakai Fase A:**

| soal_type | Jawaban benar | Strategi pengecoh |
|---|---|---|
| Pola berulang | susunan benar | susunan yang menyimpang di tengah + susunan yang menyimpang di ujung (anak tidak bisa hanya cek posisi terakhir) |
| Pola bertumbuh | kelompok bertambah benar | kelompok tidak bertambah, atau kelompok bertukar urutan |
| Identifikasi bangun | nama bangun | bangun serupa (segi empat vs persegi, segitiga vs segi tiga siku-siku) |
| Cara pengukuran | cara benar | dua cara yang melanggar aturan berbeda (arah terbalik, mulai dari tengah, satuan berbeda-beda) |
| Kartu angka/nilai tempat | kartu dengan nilai yang diminta | kartu dengan nilai berbeda tapi susunan digit mirip |

### Prinsip umum untuk Fase B/C

1. **Pengecoh harus masuk akal** — tidak boleh angka negatif pada konteks benda, tidak boleh angka jauh di luar skala soal.
2. **Pengecoh mewakili kesalahan konseptual nyata** — bukan angka acak. Contoh untuk pecahan: pengecoh `p/q + r/s = (p+r)/(q+s)` merepresentasikan kesalahan umum penjumlahan pecahan.
3. **Posisi benar diacak** per soal menggunakan seed deterministik dari parameter soal — agar jawaban tidak selalu di posisi yang sama.
4. **Untuk soal data (Diagram/Tabel):** pengecoh biasanya nilai kategori lain yang ada dalam stimulus, atau nilai yang salah baca skala (beda satu satuan batang).
5. **Untuk soal rasio/proporsi:** pengecoh biasanya hasil operasi balik (a:b bukan b:a), atau rasio yang belum disederhanakan.
6. **Untuk soal sudut/bangun ruang (Fase C):** pengecoh biasanya sudut yang berpelurus atau berpenyiku dari jawaban benar.

---

## 10. Pool yang perlu ditambahkan untuk Fase B/C

Pool yang ada di Fase A (`benda_umum`, `tokoh`, `bangun_datar`, dll.) masih relevan. Tambahan yang dibutuhkan Fase B/C:

| Pool | Isi awal (di config.json zoalzede_salin) | Dipakai oleh |
|---|---|---|
| `satuan_panjang_baku` | `["cm", "m"]` | `b_unit_conversion`, `b_measure_standard` |
| `satuan_berat_baku` | `["g", "kg"]` | `b_unit_conversion`, `b_measure_standard` |
| `satuan_waktu` | `["detik", "menit", "jam", "hari", "bulan"]` | `c_time_conversion`, `c_duration_problems` |
| `uang_nominal` | `[1000, 2000, 5000, 10000, 20000, 50000]` | `b_money_thousands`, `c_money` |
| `konteks_sehari_hari` | daftar konteks (belanja, memasak, perjalanan, olahraga, dll.) | soal cerita B/C |
| `bangun_datar_lanjut` | segitiga sama sisi, segitiga siku-siku, trapesium, jajar genjang, belah ketupat | `b_shape_properties`, `c_perimeter_area` |
| `bangun_ruang_lanjut` | kubus, balok, prisma, limas, tabung | `c_compose_decompose_3d`, `c_spatial_views` |

---

## 11. Urutan implementasi yang disarankan

Mulai dari soal_type yang paling mirip dengan yang sudah ada di Fase A, sehingga `space_*` dan `build_*` dapat diadaptasi langsung:

1. **`b_unknown_add_sub_100`** → identik `kalimat_kotak`, tinggal sesuaikan rentang
2. **`b_add_sub_1000`** → mirip `kalimat_operasi` + `teks_cerita`
3. **`b_place_value`** → mirip `tabel_nilai_tempat`, skala 10.000
4. **`b_number_sense`** → mirip `kumpulan_benda`, konteks lebih abstrak
5. **`b_multiples_factors`** → baru tapi sederhana: list kelipatan/faktor
6. **`c_multiples_factors`** → sama dengan b, skala lebih besar
7. **`c_four_operations_100000`** → mirip `kalimat_operasi`
8. ...lanjutkan ke soal_type yang lebih kompleks (rasio, sudut, peluang)
