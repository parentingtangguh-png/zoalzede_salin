# Handoff ke Codex — Bank Soal Fase B/C

**Status terbaru Codex, 6 Desember 2026, commit kerja `f2d2f36` plus perubahan
B2/C2 yang belum dikomit: T10 selesai pada sumber keenam indikator (240 soal),
T9 diputuskan pengguna, B2/C2 selesai.** Prompt unik 40/40 di masing-masing
indikator T10; pengulangan tuple teks/pertanyaan/deskripsi 181→0. Validator,
build, dan audit tambalan exit 0. B2 dan C2 masing-masing 173/173; ceklis
tegak 87.500/87.876; E2 indikatif 6.059/6.920. Build menyalin 173 bank JSON,
menghasilkan 0 SVG disetujui (sesuai status menunggu).
Pengguna membatalkan review Batch 06 lama dan mengizinkan koreksi menyeluruh
tampak bangun. Untuk T9 pengguna memilih **sah bila stimulus gambar berbeda**;
304 pengulangan teks/pertanyaan pada 11 indikator kini dibedakan oleh
deskripsi stimulus. Dua konflik sumber B2/C2 yang kemudian ditemukan
(ukuran sisi segitiga tidak cocok dengan label; opsi pengurutan berulang)
telah diperbaiki pada branch `codex/b2-c2-parameter`: sumber segitiga dan
tiga indikator urutan diregenerasi pada `3ee510c`; teks didaktis diperbaiki
pada perubahan kerja setelah `f2d2f36`. Belum ada SVG baru, preview, push,
merge, atau publikasi. Berikutnya: siapkan batch SVG sesuai manifest untuk
ChatGPT Work, audit handoff dan preview, lalu pertimbangkan penegakan ceklis
hanya setelah seluruh syarat isi siap. Rincian izin, batas koreksi, dan
perintah ada di `AGENTS.md` dan `soal_generator/patch_t10.py`. Catatan parsial dan laporan
`AGENTS.md` dan `soal_generator/patch_t10.py`. Catatan parsial dan laporan
Claude berikut dipertahankan sebagai riwayat, bukan status terkini.

**Pembaruan Codex, 6 Desember 2026:** T10 baru diperbaiki sebagian pada commit
`6fe0c5b` (branch `codex/t10-deskripsi-visual`): 40 soal indikator
`IDR-MTK-B-K3-B.1-KM03-I01`, prompt unik 18→40. Pengulangan isi T10 181→159.
Validator/build/audit exit 0; ceklis tegak tetap 87.374/87.876; panduan 491/491.
E2 indikatif 6145→6105 karena jumlah sasaran kini dinyatakan pada deskripsi
pembuatan gambar, tanpa perubahan teks/pertanyaan anak. Lima indikator lain
belum diubah: status pembatalan review Batch 06 `b9bd296` perlu dipastikan,
dan konflik tugas tampak bangun dengan indikator memerlukan keputusan pengguna.
Rincian penyebab, batas perbaikan, dan pemeriksaan tercatat di `AGENTS.md`
bagian knowledge capture T10. Informasi di bawah adalah laporan awal Claude,
bukan seluruhnya hasil verifikasi Codex.

**Ditulis:** 6 Desember 2026
**SHA:** `eadc821` · **cabang:** `docs/ceklis-field-didaktis` (sudah di `origin`, 41 commit di depan `main`)
**Penulis handoff:** Claude Code
**Pembaca:** Codex, melanjutkan tanpa riwayat percakapan

---

## 1. Latar belakang

Repo ini membangun bank soal Matematika Fase B (kelas 3–4) dan Fase C (kelas 5–6) dengan hierarki CP → TP → KM → Indikator → Soal. Generator menghasilkan 40 soal per indikator, terbagi rata atas empat jenis: DIA (diagnostik), PGT (penguatan), PYN (pengayaan), CU (capaian umum).

Sampai 5 Desember 2026, pekerjaan berfokus pada kelengkapan struktural: semua `soal_type` terdaftar, semua field terisi, validator lolos. **Pada tanggal itu pengguna menghentikan pekerjaan fitur** dan menyatakan empat field didaktis tidak memenuhi maksudnya:

1. `penjelasan_konsep` (dibacakan ke anak pada soal PGT) tidak memberi pemahaman berarti — isinya definisi umum yang berlaku sama untuk 10 soal.
2. `penerapan_nyata` (soal PYN) "tidak konkret dan aplikatif" — ia menerangkan bahwa konsepnya berguna, bukan memberi tugas yang bisa dikerjakan.
3. `panduan` orang tua "tidak bermakna".
4. `rubrik` belum dilihat sebagai **alat penilaian orang tua**, sehingga panduan, jawaban, dan rubrik tidak saling koheren.

Dua koreksi pengguna yang mengikat dan mudah dilanggar kembali:

- **`Jawaban yang diharapkan:` pada penutup panduan adalah keputusan desain.** Jangan mengusulkan pencabutannya. (Tersimpan juga di memori Claude: `feedback-field-didaktis.md`.)
- **Pembaca `panduan` adalah orang tua yang TIDAK paham soalnya.** Panduan berhasil bila orang tua itu menjadi mampu menuntun anaknya. Ia bukan catatan sutradara, bukan ringkasan untuk guru.

Pengguna juga menyatakan: *"Saya tidak bisa mengevaluasi progress pekerjaan anda. Saya hanya tahu bahwa hasil akhirnya sesuai atau tidak sesuai dengan rancangan."* Seluruh beban verifikasi ada pada agen yang bekerja. Karena itu dibangun meter terukur (bagian 4) — laporan berbentuk "sudah selesai" tidak diterima.

---

## 2. Tujuan akhir

Satu bank soal yang **dapat dipakai orang tua tanpa bantuan**, dan yang kelolosannya dapat dibuktikan mesin:

| Lapis | Keadaan akhir yang dituju |
|---|---|
| **Isi didaktis** | Seluruh 25 butir ceklis `TARGET_AKHIR.md` lolos pada 6.920 soal. Setiap `penjelasan_konsep`, `penerapan_nyata`, `panduan`, dan `rubrik` terikat pada angka dan konteks soalnya sendiri, bukan pada `soal_type`-nya. |
| **Keunikan** | Tidak ada dua soal kembar dalam satu indikator (hierarki 3.5), dan tidak ada teks didaktis kembar di antara 10 soal satu jenis. |
| **Visual** | 6.920 SVG unik per ID, `viewBox="0 0 1200 900"`, cocok dengan kuncinya, berstatus `DISETUJUI_CHATGPT_SITES`. |
| **Penegakan** | Aturan ceklis A1–E3 masuk `periksa.py` sebagai penggagal build — **tetapi hanya setelah isi didaktis seluruh `soal_type` siap** (larangan keras #8). |

Sumber kebenaran tunggal, dalam urutan yang mengikat:
1. `hierarki_CP_ATP_TP_KM_Indikator.md` — kompas: definisi, aturan field, hierarki 3.5.
2. `TARGET_AKHIR.md` — ceklis lolos: 25 butir A1–A7, B1–B4, C1–C6, D1–D5, E1–E3.
3. Kode.

**Perubahan aturan ditulis ke dokumen lebih dahulu, baru ke kode** (larangan keras #5). Alasannya historis: pada 5 Desember ditemukan kode sudah menyalip dokumen induk di 96–100% soal tanpa mekanisme yang menahannya, sehingga dokumen berhenti berfungsi sebagai kompas.

---

## 3. Posisi faktual per `eadc821`

### 3.1 Data

| | |
|---|---:|
| Indikator | **173** (68 Fase B, 105 Fase C) |
| Soal | **6.920** (1.730 per jenis) |
| `soal_type` terpakai | **60** |
| Varian pertanyaan | **491** — seluruhnya tertutup panduan berslot (491/491) |
| `status_visual` | **6.920 `MENUNGGU_CHATGPT_SITES`** — nol disetujui |

Satuan progres isi didaktis adalah **varian pertanyaan**, bukan `soal_type`: satu `soal_type` memuat 6–12 varian tugas yang menuntut panduan berbeda, sementara varian yang sama berulang antar tipe. Angkanya tumbuh dari 441 ke 491 karena `soal_type` baru `c_kalender` dan teks yang dibentuk ulang memunculkan varian baru; semuanya ikut tertutup.

### 3.2 Penjagaan mesin — semuanya hijau

```
python soal_generator/periksa.py          -> exit 0  (config bersih, data bersih)
python soal_generator/audit_tambalan.py   -> exit 0  (bersih; field terlarang tidak tersentuh;
                                                      soal/ vs dist/bank/ 173/173 identik)
python soal_generator/build_pages.py      -> exit 0
```

### 3.3 Ceklis field didaktis — 99% butir tegak (87.374/87.876, +34.046 dari baseline)

```
python soal_generator/ukur_ceklis.py --banding soal_generator/ukur_ceklis_baseline.json
```

| Butir | Lolos | % |
|---|---:|---:|
| A1–A7 panduan (empat slot, ≤90 kata, kunci di penutup, tanpa boilerplate, terikat angka) | 6920/6920 | **100%** |
| B1 `penjelasan_konsep` terisi | 1730/1730 | **100%** |
| **B2 `penjelasan_konsep` unik 10/10 per indikator** | **173/173** | **100%** |
| C1 `penerapan_nyata` terisi | 1730/1730 | **100%** |
| **C2 `penerapan_nyata` unik 10/10 per indikator** | **173/173** | **100%** |
| C3 memuat ajakan bertindak · C5 tanpa pemanis | 1730/1730 | **100%** |
| D1 rubrik hadir tepat · D3 seluruh butir dapat dicentang | — | **100%** |
| D2 butir pertama = jawaban yang diharapkan | 6027/6110 | 99% |
| D4 tanpa butir generik berulang | 5910/6110 | 97% |
| E1 jawaban–panduan–rubrik selaras | 6837/6920 | 99% |

Indikatif, **jangan dipakai menggagalkan build** (larangan keras #9): E2 kunci tidak bocor ke anak, 6145/6920 (89%) — pemeriksaannya masih menghitung angka yang kebetulan sama sebagai bocor.

Belum terukur, menunggu isi didaktis lebih dulu: B3, B4, C4, C6, D5, E3.

### 3.4 Temuan T1–T8: semuanya ditutup

Tabel lengkap ada di `CLAUDE.md` bagian "Catatan terbuka". Ringkas: T1 soal degeneratif, T2 panduan tanpa kalimat kunci, T3 pembentukan tak deterministik (`set` tuple bermuatan string + pengacakan hash), T4 arah konversi waktu, T5 `soal_type` `c_kalender`, T6 soal kembar, T7 `deskripsi_gambar` generik, T8 penandaan angka tanpa tempat.

**Catatan penting tentang T7.** Ia ditutup dengan ukuran "tidak memakai teks cadangan generik", bukan "menyebut isi soalnya sendiri". Ukuran itu terlalu longgar — lihat T10 di bawah.

### 3.5 Akibat yang harus disadari

Seluruh 173 indikator dibentuk ulang dalam rangkaian commit ini, sehingga **4.400 SVG yang sudah disetujui sebelumnya (Batch 01–05) kini batal** dan semuanya kembali ke `MENUNGGU_CHATGPT_SITES`. Itu disengaja dan disetujui pengguna: *"Jika svg harus digambar ulang, saya izinkan anda dan lanjutkan pekerjaan."* `prompt_gambar` yang lama identik untuk seluruh 40 soal satu indikator; yang baru menyebut isi tiap soal.

---

## 4. Alat yang tersedia

| Berkas | Guna | Catatan |
|---|---|---|
| `soal_generator/ukur_ceklis.py` | meter progres 25 butir | **exit code selalu 0** — ia mengukur, bukan menggagalkan. `--banding <baseline.json>`, `--simpan`, `--soal <dir>`. Butir dipisah **tegak** (dapat dipercaya) dan **indikatif** (E2, masih kasar). |
| `soal_generator/audit_tambalan.py` | audit baca-saja terhadap HEAD | exit 1 bila field terlarang tersentuh, sub-kunci spec selain `source_hash` bergeser, atau `soal/` melenceng dari `dist/`. `--bentuk-ulang IDR-...,IDR-...` memutihkan pembentukan ulang yang disengaja. |
| `soal_generator/panduan_slot.py` | penyusun panduan empat slot | Dikunci pada **varian pertanyaan** lewat `pola_pertanyaan()` (angka → `N`). 81 kunci persis + 40 pola keluarga. Pencocokan memakai `rx.search()`, **bukan `match()`** — pola keluarga sengaja tidak berjangkar. |
| `soal_generator/didaktis_slot.py` | `penjelasan_untuk()` / `penerapan_untuk()` | Registri `_ISI` paralel, dikunci pada `__name__` fungsi slot panduan, supaya 125 fungsi slot yang sudah ada tak perlu disentuh. |
| `soal_generator/patch_teks_soal.py` | tambalan field teks | **Tanpa argumen hanya melaporkan.** Menulis menuntut `--tulis`. Membaca `soal_type` dari `config.json`, bukan dari soal (soal tidak pernah menyimpannya). Menyegarkan `spesifikasi_visual.source_hash`. |
| `soal_generator/periksa.py` | validator penggagal build | Aturan ceklis **belum** masuk (larangan keras #8). |

### Empat slot panduan yang wajib, berurutan

```
Yang diminta: …     Cara memastikan: …     Menuntun: …     <miskonsepsi khas>
Jawaban yang diharapkan: <kunci>.
```

Keempat slot bersama dibatasi **90 kata**; kalimat kunci penutup **tidak dihitung** — panjangnya ditentukan jawaban soal, dan soal yang jawabannya berupa daftar (misalnya seluruh kelipatan 2 sampai 100) akan menghabiskan batas itu sendirian.

---

## 5. Larangan keras — baca sebelum menyentuh apa pun

Lengkapnya 13 butir di `CLAUDE.md` bagian "Batasan kerja". Yang paling mudah dilanggar:

1. **Jangan `generate_all.py --force` untuk memperbaiki field teks.** Regenerasi menghapus `ilustrasi_svg` yang sudah disetujui. Pakai `patch_teks_soal.py`.
2. **Jangan menyentuh** `ilustrasi_svg`, `ilustrasi_svg_source_hash`, `status_visual`, `prompt_gambar`, `prompt_gambar_hash`, `spesifikasi_visual`, `prompt_aset` — kecuali lewat jalur batch visual yang resmi.
3. **Jangan menyunting `dist/`.** Ia dihapus `shutil.rmtree` setiap build. Sunting `soal/*.json`, lalu `build_pages.py`.
4. **Jangan mengubah semantik "satu soal benar hanya jika seluruh kriteria rubrik terpenuhi."** Perhitungan persentase bersandar padanya. Usulan butir inti, bobot, atau ambang per soal **sudah ditolak**.
5. **Jangan menambah butir rubrik tanpa menyatakan dampaknya pada standar kelulusan.** Satu butir tak terpenuhi membuat soal dinilai belum benar, jadi setiap butir baru menaikkan standar — itu pernah terjadi tanpa sengaja pada 44% butir.
6. **Satu langkah per commit.** Temuan di luar lingkup dicatat terpisah lalu ditanyakan, tidak diperbaiki diam-diam dalam commit yang sama.
7. **Laporkan selisih terukur**, dengan SHA, hasil `periksa.py`, hasil `audit_tambalan.py`, dan `n/491 varian pertanyaan`. Penurunan yang sudah diperkirakan dinyatakan sebagai penurunan, tidak disembunyikan.
8. Pembentukan ulang wajib lewat penjaga `audit_tambalan.py` yang membandingkan `teks`, `prompt_gambar_hash`, dan isi `spesifikasi_visual` lebih dahulu.

---

## 6. Pekerjaan yang tersisa

Dua butir berikut sudah **disetujui pengguna** lewat dialog pilihan; dua lagi adalah temuan baru yang **belum pernah ditanyakan**.

### Butir 3 — B2/C2: ikat teks didaktis ke lebih banyak parameter *(selesai 6 Desember 2026)*

Pengguna memilih "Ikat ke lebih banyak parameter". Diagnosis saya yang lama — "konsepnya tidak bergantung parameter" — **keliru**; sebab sebenarnya adalah teks didaktis yang hanya menyebut sebagian parameter soal, sehingga dua soal berbeda menerima teks sama kata demi kata.

Dari 136 kegagalan indikator (45 pada B2, 91 pada C2):

- **120 kegagalan** benar-benar karena teks didaktis kurang kaya → dapat diperbaiki di `didaktis_slot.py`.
- **16 kegagalan** terjadi karena **soalnya sendiri kembar** → tidak dapat diperbaiki dengan memperkaya teks. Lihat T9.

Contoh konkret yang sudah diverifikasi:

| Keluarga | Dua soal yang menerima teks sama | Parameter pembeda yang tidak disebut |
|---|---|---|
| `_slot_ciri_bangun` (8 indikator) | segitiga sembarang 3-4-5 cm · segitiga sama kaki 4-5-5 cm | ukuran sisi |
| `_slot_nilai_tempat` (4) | `9.500 — ratusan` · `9.500 — ribuan` | posisi yang ditanyakan |
| `_slot_nama_bilangan` (2) | `6.400` · `5.200` | bilangannya sendiri — tugasnya berbunyi "cari angka pada kemasan makanan di dapur" tanpa menyebut `n` sama sekali |

Reproduksi daftar lengkap:

```bash
python -c "
import sys,json,glob,collections; sys.path.insert(0,'soal_generator')
import panduan_slot as PS
fam=collections.Counter()
for p in glob.glob('soal/*.json'):
    d=json.load(open(p,encoding='utf-8'))
    for jenis,f in (('PGT','penjelasan_konsep'),('PYN','penerapan_nyata')):
        g=[s for s in d['soal'] if s.get('jenis')==jenis]
        if len({s.get(f) for s in g})!=len(g):
            fn=PS.slot_untuk(g[0]); fam[(fn.__name__ if fn else '?')]+=1
for k,v in fam.most_common(): print(v,k)
"
```

Terdampak **74 keluarga slot** pada diagnosis awal. Perbaikan akhir mengubah 1.259 soal di 88 indikator. Teks kini mengikat stimulus dan instruksi; penerapan menyertakan acuan hasil, dan kasus yang masih berulang mendapat strategi belajar atau latihan rumah yang sesuai keluarga tugas. `patch_teks_soal.py` hanya mengubah indikator gagal serta menyegarkan hash spesifikasi.

**Hasil terverifikasi:** B2 173/173 dan C2 173/173; `periksa.py`, `build_pages.py`, dan `audit_tambalan.py` exit 0. Ceklis tegak 87.500/87.876; E2 indikatif 6.059/6.920. B2/C2 selesai; perubahan kerja setelah commit `f2d2f36` menunggu commit terpisah.

### Butir 4 — Rintisan SVG *(menunggu preflight terbaru sesuai AGENTS.md)*

Catatan handoff lama menyebut 40 SVG untuk satu indikator. Instruksi Codex `AGENTS.md` yang lebih baru mensyaratkan batch tepat sepuluh indikator; ikuti aturan terbaru itu dan bekukan manifest setelah memeriksa `main` terbaru. Audit visual harus memastikan deskripsi menghasilkan gambar yang cocok dengan kunci sebelum pekerjaan diperluas.

Prosedur batch ada di `CLAUDE.md` bagian "Prosedur setiap batch". Claude Code tidak membuat SVG (`CLAUDE.md`: "Jangan membuat SVG pengganti"); bagiannya menyiapkan manifest.

**Calon rintisan yang direkomendasikan:** `IDR-MTK-B-K4-D.1-KM02-I01` (`b_data_analyze`). Alasannya: `prompt_gambar` unik 40/40, `deskripsi_gambar` unik 40/40, dan jawabannya memang dibaca dari gambar — jadi rintisan ini benar-benar menguji premisnya, bukan hanya menguji gambar hiasan. Deskripsinya sudah menyebut datanya sendiri:

> Tabel data dua kolom berjudul Kategori dan Jumlah dengan 4 baris; isi berurutan: Senin: 6; Selasa: 6; Rabu: 4; Kamis: 2. Tampilkan hanya data tersebut, tanpa hasil pengurutan, perbandingan, atau perhitungan.

Ada **134 indikator** yang `prompt_gambar` dan `deskripsi_gambar`-nya unik 40/40 — kelompok inilah yang layak digambar lebih dahulu.

---

## 7. Temuan baru — belum pernah ditanyakan ke pengguna

Kedua temuan ini muncul saat menyusun handoff ini, di luar lingkup butir 3 dan 4. Sesuai larangan keras #12, keduanya **dicatat, tidak diperbaiki**, dan perlu keputusan pengguna.

### T9 — 293 soal dengan teks/pertanyaan sama *(keputusan pengguna: stimulus gambar boleh membedakan)*

Diukur atas pasangan `(teks, pertanyaan)`:

| Indikator | Kembar / 40 | `soal_type` |
|---|---:|---|
| `IDR-MTK-C-K6-P.3-KM01-I01` | 39 | `c_clock_reading` |
| `IDR-MTK-C-K6-P.8-KM01-I01` | 39 | `c_measure_angles` |
| `IDR-MTK-B-K4-P.1-KM02-I02` | 39 | `b_measure_standard` |
| `IDR-MTK-C-K6-G.4-KM02-I01` | 38 | `c_grid_map` |
| `IDR-MTK-B-K4-P.1-KM01-I01` | 35 | `b_measure_standard` |
| `IDR-MTK-B-K4-P.1-KM02-I01` | 35 | `b_measure_standard` |
| `IDR-MTK-C-K6-G.2-KM01-I01` | 26 | `c_spatial_views` |
| `IDR-MTK-B-K3-B.1-KM03-I01` | 22 | `b_number_sense` |
| `IDR-MTK-C-K6-G.4-KM01-I01` | 17 | `c_grid_map` |
| `IDR-MTK-B-K3-B.2-KM03-I01` | 2 | `b_place_value` |
| `IDR-MTK-C-K5-B.2-KM01-I01` | 1 | `c_place_value_1000000` |

**11 indikator, 293 soal awalnya terdeteksi.** Keputusan pengguna (6 Desember 2026): sah bila stimulus gambar berbeda dan mendukung jawaban sesuai. Pemeriksaan setelah koreksi tampak bangun mencatat 304 pengulangan teks/pertanyaan pada 11 indikator, semuanya dengan deskripsi gambar unik. Ini tidak membuktikan SVG benar; verifikasi visual tetap diperlukan.

T6 pernah menutup masalah serupa, tetapi ia diukur atas "isi soal" yang sudah menyertakan `deskripsi_gambar`. Ukuran `(teks, pertanyaan)` lebih ketat dan menyingkap sisa ini.

### T10 — 181 soal tak dapat digambar: pembedanya tidak ada di data mana pun *(penghalang butir 4)*

Ini temuan terpenting dalam handoff ini, dan ia **mendahului butir 4**.

Pada 6 indikator, soal-soalnya tidak dapat dibedakan oleh `teks`, `pertanyaan`, **maupun** `deskripsi_gambar`. Lebih jauh: `prompt_gambar` dan `prompt_gambar_hash`-nya **identik untuk seluruh 40 soal**.

| Indikator | Soal terdampak | `soal_type` |
|---|---:|---|
| `IDR-MTK-C-K6-P.3-KM01-I01` | 39 | `c_clock_reading` |
| `IDR-MTK-C-K6-P.8-KM01-I01` | 39 | `c_measure_angles` |
| `IDR-MTK-C-K6-G.4-KM02-I01` | 38 | `c_grid_map` |
| `IDR-MTK-C-K6-G.2-KM01-I01` | 26 | `c_spatial_views` |
| `IDR-MTK-B-K3-B.1-KM03-I01` | 22 | `b_number_sense` |
| `IDR-MTK-C-K6-G.4-KM01-I01` | 17 | `c_grid_map` |
| | **181** | |

Contoh `c_clock_reading`: tiga soal pertama berkunci `pukul 02.10`, `pukul 02.25`, `pukul 05.10`, sementara ketiganya berbagi satu `deskripsi_gambar`:

> Sebuah jam analog bundar dengan angka 1 sampai 12, jarum pendek dan jarum panjang terlihat

Deskripsi itu tidak menyebut ke mana jarumnya menunjuk. **Tidak ada penggambar — manusia atau model — yang dapat menghasilkan jam yang benar dari instruksi itu**, dan satu SVG tidak dapat sekaligus menunjukkan 02.10 dan 05.10. Ketentuan "SVG unik per ID" mustahil dipenuhi selama prompt-nya 1/40.

Akibat untuk urutan kerja: **T10 harus ditutup sebelum rintisan SVG dijalankan pada indikator mana pun yang terdampak.** Rintisan pada `IDR-MTK-B-K4-D.1-KM02-I01` tetap aman dijalankan lebih dahulu karena indikator itu unik 40/40.

Sebarannya secara keseluruhan: **134 indikator** unik 40/40, **39 indikator** di bawahnya, **821 soal** berbagi `prompt_gambar` dengan soal lain. Enam indikator berada di titik terburuk, 1 prompt untuk 40 soal.

Reproduksi:

```bash
python -c "
import json,glob,collections
buta=[]
for p in sorted(glob.glob('soal/*.json')):
    d=json.load(open(p,encoding='utf-8'))
    grup=collections.defaultdict(list)
    for s in d['soal']: grup[(s.get('teks'),s.get('pertanyaan'))].append(s)
    n=0
    for g in grup.values():
        if len(g)<2: continue
        c=collections.Counter(s.get('deskripsi_gambar') for s in g)
        n+=sum(v-1 for v in c.values() if v>1)
    if n: buta.append((d['indikator_id'],n))
print(len(buta),'indikator,',sum(n for _,n in buta),'soal')
for i,n in buta: print(' ',i,n)
"
```

---

## 8. Urutan kerja yang disarankan

1. **T10 lebih dahulu** — 181 soal tak dapat digambar. Perbaikannya di `generator.py`: `_deskripsi_fase_bc()` harus menyebut isi yang membedakan soal (posisi jarum jam, besar sudut, koordinat peta, tampak bangun). Karena `prompt_gambar` ikut berubah, ini **pembentukan ulang** — wajib lewat penjaga, dan `status_visual` 6 indikator itu memang sudah `MENUNGGU_CHATGPT_SITES` sehingga tidak ada SVG disetujui yang hilang.
2. **T9** — keputusan pengguna sudah dicatat di hierarki, TARGET_AKHIR.md, CLAUDE.md, dan prompt pembuka.
3. **Butir 3 (B2/C2)** — selesai: 173/173 masing-masing, terverifikasi pada 6 Desember 2026.
4. **Butir 4** — siapkan batch sepuluh indikator dari `main` terbaru sesuai `AGENTS.md`; `IDR-MTK-B-K4-D.1-KM02-I01` tetap calon prioritas bila memenuhi inventaris/preflight terkini.
5. **Sisa D2/D4/E1** (83 · 200 · 83 soal) — sebabnya sama dengan T9: dua soal berbagi parameter relevan. Selesai sendiri bila T9 selesai.
6. **Terakhir** — pasang aturan A1–E3 ke `periksa.py` sebagai penggagal build, dan haluskan E2 sebelum menegakkannya.

Setiap langkah: satu commit, dengan `periksa.py`, `audit_tambalan.py`, dan selisih `ukur_ceklis.py` dilampirkan.

---

## 9. Hal-hal yang pernah menjebak

Dicatat agar tidak terulang.

- **`patch_teks_soal.py` versi lama** membaca `soal.get('soal_type','')`, padahal tak satu soal pun menyimpan field itu. Menjalankannya akan menimpa 2.860 field terisi dengan `None`. Sekarang dibaca dari config — tetapi pola "ambil field yang ternyata tidak ada" perlu diwaspadai di tempat lain.
- **Kode mati di dalam `if`.** Cadangan di `_penjelasan_pgt`/`_penerapan_nyata_pyn` ditulis *di dalam* blok `if` terakhir, sesudah `return`-nya, sehingga fungsi jatuh ke ujung dan mengembalikan `None` pada 600 soal. Sekarang mengangkat galat.
- **Mengubah `jawaban` membatalkan `spesifikasi_visual.source_hash`**, dan `periksa.py` menolak 620 soal. Setiap tambalan field sumber harus menyegarkan hash itu.
- **Pengacakan hash Python** membuat `set` berisi tuple bermuatan string menghasilkan urutan berbeda tiap proses (T3). Jangan memakai `set` untuk ruang parameter; `itertools.combinations` sudah menghasilkan tuple unik berurutan.
- **`rx.match()` vs `rx.search()`** — 11 pola keluarga pernah mati total karena berjangkar di awal string.
- **Meter pernah salah ke dua arah**: pencocokan kunci secara substring memberi 443 lolos palsu pada kunci satu karakter, dan membandingkan terhadap label alih-alih teks pilihan memberi 1.200 gagal palsu. Bila meter bergerak tajam, periksa meternya dahulu sebelum mempercayai angkanya.
- **Generator yang mengisi sendiri kekosongan** mengubah pekerjaan yang belum selesai menjadi pekerjaan yang tidak terlihat. Itu sebabnya `SoalTypeTidakTerdaftar`, `TeksDidaktisTidakTerdaftar`, `DeskripsiGambarTidakTerdaftar`, dan `KunciTidakTerterjemahkan` mengangkat galat alih-alih memakai cadangan. Jangan memasang cadangan generik lagi.

---

## 10. Izin yang berlaku

Pengguna menyatakan, dua kali dan eksplisit: *"anda saya izinkan membaca dan menulis selama anda tidak melanggar batasan dan mendekatkan progress pada hasil akhir."*

Izin itu **tidak** mencakup: melanggar 13 larangan keras, mengubah semantik penilaian, memperbaiki temuan di luar lingkup tanpa bertanya, atau push ke `main`. `generate_all.py` sengaja tetap meminta izin di `.claude/settings.json` — `--force` bergerak *menjauh* dari hasil akhir.
