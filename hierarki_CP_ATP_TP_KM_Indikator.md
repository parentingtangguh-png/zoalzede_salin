# Peta CP, TP, ATP, KM, Indikator, dan Soal

## Status

- **Cakupan Bank Soal:** Kelas 1–6, Fase A–C. Fase A mencakup MTK, BI, PAI, dan PPKn; Fase B mencakup seluruh mapel Fase A ditambah Bing dan IPAS; Fase C mencakup mapel yang sama dengan Fase B.
- **Lingkup operasional dokumen ini:** Matematika Fase A, Kelas 1 dan Kelas 2. Dokumen juga memuat bagian referensi ATP Matematika Fase B dan C dari panduan pemerintah; daftar referensi itu bukan TP operasional Bank Soal dan tidak termasuk jumlah kerja saat ini.
- **Fokus pengerjaan saat ini:** menyelesaikan mapel Matematika Fase A Kelas 1 dan Kelas 2.
- **Sifat dokumen:** dokumen induk tunggal yang menggabungkan peta ketertelusuran, audit stimulus dan penilaian, spesifikasi gambar, serta keputusan arsitektur dan desain. Dokumen ini mengacu pada rumusan CP resmi; TP dirumuskan untuk kebutuhan pembelajaran, sedangkan KM dan indikator merupakan penguraian internal Bank Soal.
- **Catatan status:** Peta awal ditetapkan pada 26 November 2026. Revisi rumusan TP dan KM pada 28 November 2026, penyempurnaan redaksi 35 TP, dan penyusunan satu alur ATP Fase A pada 29 November 2026 berstatus **rumusan kerja yang menunggu ratifikasi pihak berwenang** sesuai bagian 4 aturan 8. CP mengacu pada rumusan resmi; kode seperti `CP-MTK-A-1.1` adalah kode internal Bank Soal untuk penelusuran. Pembaruan dan penggabungan dokumen dicatat pada riwayat revisi.
- **Jumlah kerja:** 35 TP, 85 KM, 87 indikator, dan 3.480 soal (87 indikator × 40 soal). Kategori kecakapan berpikir dicatat pada setiap soal; sebarannya fleksibel dalam setiap kelompok 10 soal dan alokasi tiap nomor tercantum di konfigurasi (lihat bagian 3.6).
- **Struktur dokumen:** materi dari tiga dokumen yang sebelumnya terpisah kini disatukan ke dalam Lampiran A–C; dokumen ini menjadi satu-satunya dokumen Markdown induk Bank Soal.
- **Lampiran dalam dokumen ini:**
  - [Lampiran A — Audit Stimulus Soal](#lampiran-a-audit-stimulus-soal) — jenis stimulus per indikator dan metode dasar untuk soal Kategori I/II.
  - [Lampiran B — Spesifikasi Gambar Soal](#lampiran-b-spesifikasi-gambar-soal) — batas konten, parameter, dan format visual per indikator.
  - [Lampiran C — Keputusan Arsitektur dan Desain](#lampiran-c-keputusan-arsitektur-dan-desain) — arsitektur gambar, teknologi, distribusi aplikasi, dan desain UX.

## 1. Definisi Bank Soal

Bank Soal adalah sistem soal terstruktur untuk siswa SD Kelas 1–6, Fase A–C, pada mata pelajaran yang ditetapkan untuk setiap fase. Fase A mencakup MTK, BI, PAI, dan PPKn; Fase B mencakup mapel Fase A ditambah Bing dan IPAS; Fase C mencakup mapel yang sama dengan Fase B. Bank Soal diorganisasi dengan ketertelusuran **CP → TP → KM → Indikator → Soal**; ATP menyusun TP secara sistematis dan logis dalam satu fase. Setiap indikator menghasilkan 40 soal yang terdiri atas empat jenis soal masing-masing 10 soal. Setiap soal dirancang untuk mengecek kemampuan siswa sesuai fase dan kelas, dengan lintasan: **Diagnostik** (cek kemampuan awal) → **Penguatan atau Pengayaan** (tergantung hasil Diagnostik) → **Cek Ulang** (mengukur hasil setelah lintasan belajar).

**Fokus pengerjaan saat ini adalah menyelesaikan Matematika Fase A Kelas 1 dan Kelas 2.** Isi dan angka pada dokumen ini—termasuk 35 TP, 85 KM, 87 indikator, dan 3.480 soal—merujuk pada lingkup kerja tersebut, bukan keseluruhan cakupan Bank Soal.

Setiap soal menggunakan tepat satu metode penilaian:

- **Otomatis** — anak memilih tepat satu jawaban dari tiga pilihan berlabel **a**, **b**, dan **c**. Sistem mencocokkan pilihan anak dengan kunci jawaban. Stimulus dan tugas harus menyajikan informasi serta kondisi yang cukup agar pilihan yang benar dapat ditentukan secara objektif.
- **Orang tua** — orang tua menilai respons anak menggunakan rubrik ceklis yang disediakan sistem. Metode ini digunakan apabila bukti kemampuan yang diminta berupa respons atau proses yang tidak dapat dinilai secara memadai dengan memilih satu dari tiga pilihan.

Metode penilaian ditetapkan pada setiap soal. Untuk Kategori I dan II, soal memakai metode dasar indikator yang dicatat dalam konfigurasi. Soal Kategori III selalu memakai metode Orang tua karena responsnya harus menunjukkan jawaban atau representasi yang disusun murid beserta alasan atau penalarannya. Karena itu, satu indikator dapat memuat kedua metode; berkas indikator merangkum keadaan ini sebagai `Bervariasi`, sedangkan nilai yang berlaku tercatat pada setiap soal.

Setiap soal selalu disertai **panduan orang tua**, yaitu instruksi yang disediakan sistem untuk memberi tahu orang tua cara menyajikan stimulus, menyampaikan pertanyaan/tugas yang tercantum terpisah pada soal, serta mendampingi atau mengamati respons sesuai metode penilaiannya. Panduan orang tua tidak menggantikan, mengulang, atau mengubah isi pertanyaan/tugas; panduan menjelaskan tindakan orang tua. Panduan orang tua adalah atribut soal yang terpisah dari stimulus, pertanyaan, dan metode penilaian.

**Pembaca panduan orang tua adalah orang tua yang belum tentu memahami materi soal.** Panduan dinyatakan berhasil apabila orang tua yang semula tidak memahami soal menjadi paham dan mampu menuntun anaknya tanpa membacakan jawaban. Panduan yang hanya mengulang apa yang sudah terlihat pada kartu soal — menampilkan stimulus, membacakan pertanyaan — tidak memenuhi definisi ini karena tidak menambahkan informasi apa pun bagi pembacanya. Karena itu panduan orang tua memuat **empat slot wajib** secara berurutan, lalu ditutup kunci jawaban:

1. **Yang ditanyakan** — menyatakan apa yang sebenarnya diminta soal, termasuk pembedaan yang menentukan bila ada (misalnya *nama tempat* berbeda dari *nilai*).
2. **Cara orang tua memastikan sendiri** — langkah yang dapat ditempuh orang tua untuk sampai pada jawaban dengan yakin, memakai angka atau konteks soal itu sendiri, bukan contoh lain.
3. **Kalimat menuntun** — kalimat atau tindakan konkret untuk mengarahkan anak menemukan jawaban sendiri, tanpa menyebutkan jawabannya.
4. **Miskonsepsi khas dan cara meluruskannya** — kekeliruan yang paling mungkin muncul pada soal itu, beserta pertanyaan yang meluruskannya.

Kunci jawaban dicantumkan pada akhir panduan dengan kalimat `Jawaban yang diharapkan: <kunci>.` Pencantuman ini **disengaja**: orang tua memerlukannya untuk menilai respons anak, dan slot 3 menjamin panduan tetap mengarahkan anak menemukan jawaban sendiri alih-alih menerimanya. Kriteria penilaian tetap ditempatkan pada rubrik ceklis, bukan pada panduan.

Keempat slot bersama-sama dibatasi **paling banyak 90 kata**. Keempat slot menjaga panduan tetap bermakna; batas kata menjaganya tetap terbaca sekali duduk. Panduan tidak boleh memuat instruksi menilai lebih dari sekali, dan tidak boleh menyuruh orang tua menilai sebelum pertanyaan disampaikan kepada anak.

**Kalimat kunci penutup tidak dihitung dalam batas itu.** Panjangnya ditentukan oleh jawaban soal, bukan oleh panduannya: soal yang jawabannya berupa daftar — misalnya seluruh kelipatan 2 sampai 100, yang memuat 50 bilangan — akan menghabiskan batas itu sendirian dan menyisakan ruang yang tidak cukup bagi keempat slot. Menghitungnya berarti menghukum soal berjawab daftar dengan panduan yang lebih miskin, padahal batas ini dibuat untuk menjaga keterbacaan panduan, bukan untuk memperpendek jawaban.

Setiap soal juga memiliki **stimulus**, yaitu informasi, bahan, representasi, atau konteks yang perlu diperhatikan anak untuk menjawab soal dan menghasilkan bukti kemampuan sesuai indikator. Pertanyaan atau tugas menyatakan tindakan yang harus dilakukan anak terhadap stimulus. Keduanya merupakan komponen berbeda, meskipun dapat ditampilkan pada layar atau halaman yang sama. Pertanyaan tidak mengulang seluruh stimulus, tetapi boleh merujuk kepadanya secara singkat. **Stimulus adalah atribut soal, bukan atribut indikator.** Indikator menentukan label jenis stimulus yang harus digunakan oleh seluruh 40 soal turunannya; stimulus konkret — seperti gambar tertentu, angka tertentu, atau konteks cerita tertentu — melekat pada tiap soal. Dua soal dari indikator yang sama memiliki stimulus konkret yang berbeda meskipun memakai label jenis yang sama.

**Deskripsi gambar** adalah spesifikasi visual untuk satu soal yang menyebutkan secara konkret seluruh isi yang perlu tampak pada gambar stimulus, sehingga pembuat atau perender gambar tidak perlu menebak. Deskripsi menetapkan objek atau bentuk, jumlah atau nilai yang digambarkan, susunan dan hubungan antarobjek, penanda, ruang kosong, serta—bila ada—teks yang harus tampil. Jika gambar berisi beberapa panel atau pilihan, deskripsi menetapkan isi setiap panel/pilihan beserta label dan urutannya. Teks yang dicantumkan harus utuh dan tepat seperti yang akan terlihat; teks tidak boleh dipotong dengan elipsis (`...` atau `…`). Deskripsi hanya memuat isi visual, bukan pertanyaan/tugas untuk murid, langkah panduan orang tua, atau alasan teknis bagi pembuat gambar. Semua isi harus selaras dengan indikator dan pertanyaan, mendukung murid untuk menunjukkan kemampuan yang diuji, serta tidak membocorkan jawaban melalui tulisan, label, atau penanda pada gambar kecuali informasi itu memang merupakan bagian stimulus yang perlu ditafsirkan. Deskripsi gambar adalah spesifikasi pembuatan gambar, bukan stimulus yang dibaca murid; gambar hasilnya yang menjadi stimulus visual. Batas spesifikasi gambar per indikator dan kolom deskripsi konten dijelaskan dalam [Lampiran B — Spesifikasi Gambar Soal](#lampiran-b-spesifikasi-gambar-soal).

Dengan demikian setiap soal memiliki tiga atribut yang saling terpisah: stimulus, metode penilaian, dan panduan orang tua. **Penjelasan konsep** adalah materi belajar untuk membantu anak memahami atau memperdalam kompetensi; penjelasan ini terpisah dari stimulus, pertanyaan atau tugas, dan panduan orang tua. Pada soal PGT, penjelasan konsep disampaikan sebelum anak mengerjakan soal dan disimpan pada field `penjelasan_konsep`. Pada soal PYN, perluasan pemahaman disampaikan setelah anak mengerjakan soal dan disimpan pada field `penerapan_nyata`. Soal DIA dan CU tidak memuat field ini.

**Pembaca `penjelasan_konsep` adalah anak**, dibacakan oleh orang tua. Penjelasan konsep terikat pada soal yang sedang dikerjakan: ia menyebut angka, objek, atau konteks soal itu sendiri, sehingga anak memperoleh jembatan dari konsep ke tugas di hadapannya. Definisi umum yang berlaku bagi seluruh soal dalam satu indikator — rumusan selayaknya entri kamus atau buku teks — tidak memenuhi ketentuan ini. Dua soal berbeda dari indikator yang sama memiliki penjelasan konsep yang berbeda, karena stimulus konkretnya berbeda.

**`penerapan_nyata` memuat satu tugas penerapan yang dapat dikerjakan anak bersama orang tua setelah soal selesai**, bukan keterangan bahwa konsep itu berguna. Tugas tersebut memuat tiga unsur: situasi nyata yang dekat dengan kehidupan anak, tindakan konkret memakai angka soal dan benda yang tersedia di rumah, serta jawaban atau rentang jawaban yang diharapkan agar orang tua dapat memeriksanya. Penyebutan profesi, fakta menarik, atau pujian kepada anak tidak dihitung sebagai penerapan, karena tidak menuntut anak melakukan apa pun. Larangan modalitas pada stimulus (lihat ketentuan modalitas di bawah) tidak berlaku bagi `penerapan_nyata`, sebab ia bukan stimulus dan tidak dinilai; namun tugasnya hanya boleh memakai benda yang lazim ada di rumah.

**Modalitas stimulus hanya ada dua: teks/kalimat dan gambar.** Untuk keperluan pengelompokan, setiap indikator menetapkan satu label jenis stimulus bagi seluruh soal turunannya: **Gambar, Kombinasi, Kalimat matematika, Lambang bilangan, Teks cerita, Data, Diagram,** atau **Tabel**. Label tersebut menjelaskan bentuk penyajian stimulus, bukan modalitas tambahan. Stimulus berlabel **Kombinasi** memadukan teks/kalimat dan gambar. Stimulus tidak boleh mengandalkan suara, gerakan, video, benda fisik, atau modalitas lain di luar teks/kalimat dan gambar. Batas ini mengikat seluruh tingkat hierarki: rumusan TP, KM, maupun indikator tidak boleh menuntut modalitas di luar teks dan gambar, dan panduan orang tua tidak boleh menuntut orang tua menyediakan bahan fisik, memperdengarkan bunyi, atau memperagakan gerakan. Alasan dan konsekuensinya dicatat pada Lampiran C bagian 7.

Orang tua boleh membacakan teks/kalimat yang ditampilkan sebagai stimulus. Pembacaan itu hanya cara menyampaikan stimulus tekstual, bukan jenis stimulus tambahan; informasi yang diuji harus tetap terlihat sebagai teks atau gambar.

Batas ini membatasi **stimulus**, bukan cara anak menjawab. Anak tetap boleh menjawab secara lisan, menunjuk, menuliskan, atau menggambar, dan orang tua tetap membacakan soal bila diperlukan — semuanya diatur metode penilaian dan panduan orang tua, yang merupakan atribut terpisah.

## 2. Bentuk hierarki

```text
BANK SOAL SD
└── Fase
    ├── Kelas-kelas dalam fase
    └── Mata Pelajaran
        └── CP (Capaian Pembelajaran)
            ├── TP (Tujuan Pembelajaran)
            │   └── KM (Kompetensi Mikro)
            │       └── Indikator
            │           └── Soal (DIA / PGT / PYN / CU)
            └── ATP (Alur Tujuan Pembelajaran yang menyusun TP dalam satu fase)
```

ATP mengurutkan TP dalam satu fase; ATP bukan tingkat induk yang menjadi sumber rumusan TP. Diagram ini menunjukkan ketertelusuran kompetensi dan turunan soal, bukan urutan proses perencanaan pembelajaran.

Hubungan yang berlaku:

1. Setiap fase terdiri atas kelas-kelas terkait.
2. Setiap kelas memiliki mata pelajaran.
3. Setiap mata pelajaran memiliki CP sesuai fase.
4. Pendidik merumuskan TP berdasarkan CP; TP mencakup kompetensi dan konten pada ruang lingkup materi yang harus dicapai murid.
5. TP disusun secara sistematis dan logis menjadi ATP yang tuntas dalam satu fase untuk membantu murid mencapai CP.
6. Setiap TP memiliki satu atau lebih KM.
7. Setiap KM memiliki indikator; jumlah indikator fleksibel sesuai cakupan KM.
8. Setiap indikator menjadi dasar empat jenis soal: Diagnostik, Penguatan, Pengayaan, dan Cek Ulang.

## 3. Isi setiap tingkat

### 3.1 CP — Capaian Pembelajaran

**Definisi resmi:**

> Capaian Pembelajaran (CP) merupakan kompetensi pembelajaran yang harus dicapai peserta didik di akhir setiap fase.

CP ditetapkan menurut fase dan mata pelajaran, bukan dibuat sebagai CP berbeda untuk setiap kelas dalam fase yang sama. Untuk konteks jenjang SD, Fase A mencakup Kelas I–II, Fase B Kelas III–IV, dan Fase C Kelas V–VI. Rumusan CP Matematika Fase A yang menjadi acuan dokumen ini mencakup lima elemen berikut. [Sumber resmi: Pengertian Capaian Pembelajaran (CP), Kemendikdasmen](https://pusatinformasi.rumahpendidikan.kemendikdasmen.go.id/hc/id/articles/52513313951257-Pengertian-Capaian-Pembelajaran-CP)

| Kode internal | Elemen CP | Isi/cakupan |
|---|---|---|
| `CP-MTK-A-1.1` | Bilangan | Bilangan cacah sampai 100; nilai tempat; perbandingan dan pengurutan; komposisi/dekomposisi; penjumlahan dan pengurangan sampai 20; setengah dan seperempat. |
| `CP-MTK-A-1.2` | Aljabar | Makna tanda sama dengan pada penjumlahan dan pengurangan sampai 20; pola nonbilangan. |
| `CP-MTK-A-1.3` | Pengukuran | Perbandingan panjang, berat, dan durasi; pengukuran/perkiraan dengan satuan tidak baku. |
| `CP-MTK-A-1.4` | Geometri | Bangun datar dan bangun ruang sederhana; menyusun/mengurai bangun datar; posisi relatif. |
| `CP-MTK-A-1.5` | Analisis Data dan Peluang | Mengurutkan, menyortir, mengelompokkan, membandingkan, dan menyajikan data dengan turus serta piktogram sampai empat kategori. |

**Pemetaan CP → TP.** Huruf pertama pada kode TP menyatakan elemen CP induknya: `B` = Bilangan, `A` = Aljabar, `P` = Pengukuran, `G` = Geometri, `D` = Analisis Data dan Peluang. Setiap TP tertelusur ke tepat satu elemen CP.

| Kode internal | Elemen CP | Kode TP | TP Kelas 1 | TP Kelas 2 |
|---|---|---|---|---|
| `CP-MTK-A-1.1` | Bilangan | `B` | B.1, B.2, B.3, B.4, B.5, B.6, B.7, B.8 | B.2, B.3, B.4, B.5, B.6, B.8, B.9, B.10 |
| `CP-MTK-A-1.2` | Aljabar | `A` | A.1, A.3 | A.3, A.4 |
| `CP-MTK-A-1.3` | Pengukuran | `P` | P.1, P.2, P.3 | P.4, P.5 |
| `CP-MTK-A-1.4` | Geometri | `G` | G.1 | G.2, G.3, G.4, G.5, G.6, G.7 |
| `CP-MTK-A-1.5` | Analisis Data dan Peluang | `D` | — | D.1, D.2, D.3 |

**Catatan pemetaan yang masih perlu diverifikasi terhadap rumusan CP resmi:**

1. **Penempatan `B.7` tetap di Fase A Kelas I.** Huruf `B` pada kode internal berarti elemen Bilangan, bukan Fase B. Panduan Mata Pelajaran Matematika 2025 memuat B.7 dalam contoh ATP Fase A Kelas I, sedangkan CP Fase A sendiri tidak merinci pencarian bilangan yang belum diketahui. TP internal ini dibatasi pada representasi soal cerita sederhana tentang penjumlahan dengan hasil sampai 20 atau pengurangan dengan bilangan awal sampai 20 menjadi kalimat matematika yang memuat tepat satu bilangan belum diketahui, lalu menentukan nilainya. Batas tersebut membedakannya dari B.6 (menyelesaikan soal cerita dengan informasi kuantitas tersedia) dan A.1 (memahami makna tanda `=`). Pencarian nilai yang belum diketahui juga muncul pada fase berikutnya dengan operasi dan lingkup bilangan yang lebih luas. [Panduan Mata Pelajaran Matematika 2025](https://repositori.kemendikdasmen.go.id/33608/).
2. **Penempatan `G.7` tetap di Fase A Kelas II.** Panduan Mata Pelajaran Matematika 2025 memuat G.7 dalam contoh ATP Fase A Kelas II, sedangkan contoh ATP Fase C memuat G4 tentang lokasi pada peta menggunakan sistem berpetak. TP internal G.7 dibatasi pada mengikuti petunjuk arah, jarak sederhana, atau jumlah langkah dari titik awal untuk menentukan rute/lokasi akhir sederhana pada gambar atau denah. Petak boleh menjadi latar visual, tetapi soal G.7 tidak boleh meminta pembacaan koordinat baris-kolom, perbandingan beberapa rute, atau pencarian rute terpendek. Kemampuan lokasi pada peta bersistem petak dicatat sebagai TP referensi Fase C. [Panduan Mata Pelajaran Matematika 2025, contoh ATP Fase A Kelas I–II dan Fase C](https://repositori.kemendikdasmen.go.id/33608/).
3. **Elemen CP 1.5** bernama "Analisis Data dan Peluang", tetapi rumusan isinya tidak memuat peluang, dan tidak ada TP, KM, maupun indikator untuk peluang pada Fase A.
4. **Kode `A.2` tidak digunakan** pada Fase A; penomoran TP Aljabar melompat dari `A.1` ke `A.3`.
5. **Istilah estimasi.** CP menggunakan kata "perkiraan", sedangkan TP, KM, dan indikator menggunakan "mengestimasi". Keduanya merujuk pada kompetensi yang sama; rantai turunan diseragamkan memakai "mengestimasi".

### 3.2 ATP — Alur Tujuan Pembelajaran

**Definisi resmi:**

> Alur Tujuan Pembelajaran (ATP) adalah rangkaian Tujuan Pembelajaran (TP) yang disusun secara sistematis dan logis di dalam fase pembelajaran untuk murid dapat mencapai Capaian Pembelajaran tersebut.

Pedoman Kemendikdasmen menyatakan ATP perlu menuntaskan satu fase; TP yang telah dirumuskan disusun menjadi satu alur yang sistematis dan logis dari awal hingga akhir fase. Karena itu ATP mencakup satu mata pelajaran dalam satu fase, bukan hanya satu kelas. [Sumber resmi: Perumusan Tujuan Pembelajaran (TP) dan Penyusunan Alur Tujuan Pembelajaran (ATP), Kemendikdasmen](https://pusatinformasi.rumahpendidikan.kemendikdasmen.go.id/hc/id/articles/52513306767897-Perumusan-Tujuan-Pembelajaran-TP-dan-Penyusunan-Alur-Tujuan-Pembelajaran-ATP)

Untuk kebutuhan kerja saat ini, satu alur ATP Matematika Fase A memuat 35 TP: 14 TP yang dialokasikan ke Kelas 1, lalu 21 TP yang dialokasikan ke Kelas 2. Urutan fase ditampilkan berkesinambungan pada satu tabel; penanda kelas menunjukkan kapan TP direncanakan untuk dipelajari, bukan cabang atau ATP fase yang berdiri sendiri. Susunan ini merupakan rumusan kerja dan perlu ditelaah secara kolaboratif oleh pendidik Kelas 1 dan Kelas 2 sebelum ratifikasi. ID ATP internal yang sudah ada (`ATP-MTK-A-K1` dan `ATP-MTK-A-K2`) dipertahankan sebagai penanda pengelompokan dan penempatan kelas. ID TP, KM, indikator, dan soal tidak digabung atau diubah. Referensi ATP Fase B dan C dari Panduan Mata Pelajaran Matematika 2025 dicantumkan pada bagian 3.3.1; keduanya adalah contoh resmi pemerintah yang dibagi menurut kelas dalam satu fase dan tidak termasuk TP/KM/indikator/soal operasional Bank Soal saat ini. Urutan kode TP tidak harus naik secara numerik.

Format identitas internal ATP:

```text
ATP-{kode_mapel}-{fase}-K{kelas}
```

Contoh:

```text
ATP-MTK-A-K1
```

Posisi sebuah TP di dalam satu alur ATP Fase A dinyatakan oleh atribut `urutan` (1–35), bukan oleh identitas tersendiri. Atribut kelas dan ID ATP internal kelas dicatat terpisah sebagai informasi penempatan; keduanya tidak mengubah ID TP atau ID turunannya.

### 3.3 TP — Tujuan Pembelajaran

**Definisi resmi:**

> Tujuan pembelajaran sebagaimana dimaksud dalam Pasal 5 huruf a merupakan kompetensi dan konten pada ruang lingkup materi pembelajaran yang harus dicapai oleh Murid.

Dalam pedoman perumusan Kemendikdasmen, pendidik memahami CP, mengidentifikasi kata kunci untuk merumuskan TP yang lebih operasional dan konkret, lalu menyusun TP tersebut ke dalam ATP. Penulisan TP memuat kompetensi serta lingkup materi. [Sumber resmi: Permendikdasmen Nomor 1 Tahun 2026 tentang Standar Proses, Pasal 6](https://kurikulum.kemendikdasmen.go.id/file/1768297742_manage_file.pdf); [Pedoman perumusan TP dan penyusunan ATP, Kemendikdasmen](https://pusatinformasi.rumahpendidikan.kemendikdasmen.go.id/hc/id/articles/52513306767897-Perumusan-Tujuan-Pembelajaran-TP-dan-Penyusunan-Alur-Tujuan-Pembelajaran-ATP)

Format identitas TP:

```text
TP-{kode_mapel}-{fase}-K{kelas}-{kode_tp}
```

Contoh:

```text
TP-MTK-A-K1-B.1
```

**`{kode_tp}` saja tidak cukup untuk menunjuk satu TP.** Kode TP hanya unik di dalam satu mata pelajaran, fase, dan kelas; kode yang sama dipakai ulang di kelas lain dengan isi yang berbeda. Pada Matematika Fase A terdapat tujuh kode yang dipakai di Kelas 1 maupun Kelas 2 — `A.3`, `B.2`, `B.3`, `B.4`, `B.5`, `B.6`, dan `B.8` — misalnya `B.2` berarti "urutan, komposisi, dekomposisi, dan nilai tempat sampai 20" di Kelas 1, tetapi "membaca dan menulis bilangan sampai 100" di Kelas 2. Karena itu rujukan yang harus tidak ambigu wajib memakai id TP yang lengkap, sedangkan `{kode_tp}` dipakai sebagai segmen di dalam id KM, indikator, dan soal yang lingkup mapel, fase, dan kelasnya sudah dinyatakan segmen lain.

Rumusan TP tidak boleh menuntut stimulus di luar teks dan gambar. Penyebutan alat bantu belajar yang bersifat fisik — benda konkret, alat peraga, manipulatif — tidak dipakai pada rumusan TP, karena seluruh soal turunannya hanya dapat menyajikan teks dan gambar (lihat bagian 1). Yang dipakai adalah gambar benda.

Berikut rumusan kerja 35 TP Matematika Fase A. Setiap rumusan menyatakan kemampuan yang diharapkan dari murid beserta konten atau ruang lingkup materinya. Catatan keselarasan terhadap CP, termasuk untuk `B.7` dan `G.7`, tetap merujuk pada bagian 3.1.

#### ATP Matematika Fase A (Kelas 1–2)

Tabel berikut menyajikan **satu alur ATP Matematika Fase A** dari awal hingga akhir fase. Nomor pada kolom *Urutan ATP Fase A* berkesinambungan dari 1 sampai 35; kolom *Kelas* menandai rencana penempatan TP. Kolom *ID ATP internal* mempertahankan kode kelas yang sudah digunakan (`ATP-MTK-A-K1` atau `ATP-MTK-A-K2`) sebagai penanda pengelompokan dan penempatan kerja. Kode ATP internal dan seluruh ID TP serta turunannya tetap utuh; nomor urutan fase tidak menjadi bagian dari ID. Urutan Kelas 1 tetap seperti yang telah disetujui, lalu alur berlanjut ke TP Kelas 2.

| Urutan ATP Fase A | Kelas | ID ATP internal | Kode TP | Rumusan TP (rumusan kerja) |
|---:|---|---|---|---|
| 1 | 1 | `ATP-MTK-A-K1` | `B.1` | Murid dapat menentukan banyak benda dalam suatu kumpulan dengan membilang satu per satu atau mengenali jumlah kumpulan kecil tanpa membilang (subitasi), serta membandingkan dua kumpulan menggunakan istilah sama banyak, lebih banyak, atau lebih sedikit. |
| 2 | 1 | `ATP-MTK-A-K1` | `B.2` | Murid dapat mengurutkan bilangan cacah sampai 20 secara maju dan mundur, menyusun dan menguraikan bilangan sampai 20, serta menentukan nilai tempat puluhan dan satuan pada bilangan tersebut. |
| 3 | 1 | `ATP-MTK-A-K1` | `B.3` | Murid dapat membaca dan menulis bilangan cacah sampai 20 serta memadankan lambang bilangan dengan banyak benda yang diwakilinya. |
| 4 | 1 | `ATP-MTK-A-K1` | `B.4` | Murid dapat menentukan hasil penjumlahan dua bilangan cacah dengan hasil sampai 20 melalui strategi membilang atau menyusun dan menguraikan bilangan, dengan dukungan gambar kumpulan benda. |
| 5 | 1 | `ATP-MTK-A-K1` | `B.5` | Murid dapat menentukan hasil pengurangan bilangan cacah sampai 20 melalui strategi mengambil benda, menghitung mundur, atau menyusun dan menguraikan bilangan, dengan dukungan gambar kumpulan benda. |
| 6 | 1 | `ATP-MTK-A-K1` | `B.6` | Murid dapat menyelesaikan soal cerita sederhana yang melibatkan penjumlahan dengan hasil sampai 20 atau pengurangan bilangan cacah sampai 20 berdasarkan informasi dalam cerita. |
| 7 | 1 | `ATP-MTK-A-K1` | `B.7` | Murid dapat mengubah soal cerita sederhana tentang penjumlahan dengan hasil sampai 20 atau pengurangan dengan bilangan awal sampai 20 menjadi kalimat matematika yang memuat tepat satu bilangan cacah yang belum diketahui, lalu menentukan nilai bilangan tersebut. |
| 8 | 1 | `ATP-MTK-A-K1` | `B.8` | Murid dapat menunjukkan setengah dan seperempat dari satu benda utuh atau suatu kumpulan benda dengan membagi keseluruhan menjadi dua atau empat bagian sama besar atau kelompok sama banyak. |
| 9 | 1 | `ATP-MTK-A-K1` | `A.3` | Murid dapat menyusun urutan, mengelompokkan benda, serta menjelaskan keteraturan pola visual sederhana berdasarkan contoh atau ciri yang diberikan. |
| 10 | 1 | `ATP-MTK-A-K1` | `A.1` | Murid dapat menjelaskan makna tanda sama dengan (=) pada kalimat matematika penjumlahan dan pengurangan bilangan cacah sampai 20 berdasarkan diagram atau gambar, serta membedakan keadaan ketika nilai kedua sisi sama dan berbeda. |
| 11 | 1 | `ATP-MTK-A-K1` | `G.1` | Murid dapat mengenali dan menamai segitiga, persegi, persegi panjang, dan lingkaran serta menjelaskan ciri sederhananya berdasarkan gambar bangun atau gambar benda. |
| 12 | 1 | `ATP-MTK-A-K1` | `P.1` | Murid dapat membandingkan panjang atau tinggi dua benda secara langsung maupun dengan membandingkan masing-masing terhadap acuan yang sama, lalu menyatakan hubungan lebih panjang, lebih pendek, lebih tinggi, atau sama panjang. |
| 13 | 1 | `ATP-MTK-A-K1` | `P.2` | Murid dapat menentukan cara dan hasil pengukuran panjang benda menggunakan satuan tidak baku yang sama, disusun dari ujung ke ujung tanpa celah atau tumpang tindih, berdasarkan gambar pengukuran. |
| 14 | 1 | `ATP-MTK-A-K1` | `P.3` | Murid dapat membandingkan berat dua benda secara langsung atau dengan menggunakan benda acuan yang sama, lalu menyatakan hubungan lebih berat, lebih ringan, atau sama berat berdasarkan representasi visual. |
| 15 | 2 | `ATP-MTK-A-K2` | `B.2` | Murid dapat membaca lambang bilangan cacah sampai 100 dengan menyebutkan nama bilangannya, serta menuliskan lambang atau nama bilangan yang sesuai dengan nama bilangan atau informasi jumlah benda yang diberikan. |
| 16 | 2 | `ATP-MTK-A-K2` | `B.3` | Murid dapat menyusun bilangan cacah sampai 100 dari bagian-bagiannya, menguraikan bilangan menjadi bagian-bagian pembentuknya, dan menentukan nilai angka pada tempat satuan, puluhan, atau ratusan. Untuk nilai tempat ratusan, cakupan dibatasi pada bilangan 100. |
| 17 | 2 | `ATP-MTK-A-K2` | `B.10` | Murid dapat membandingkan dua bilangan cacah sampai 100 dan mengurutkan beberapa bilangan tersebut dari yang terkecil ke terbesar atau dari yang terbesar ke terkecil. |
| 18 | 2 | `ATP-MTK-A-K2` | `B.4` | Murid dapat menentukan hasil penjumlahan dua bilangan cacah dengan hasil sampai 20 dan menentukan nilai bilangan yang belum diketahui dalam kalimat matematika penjumlahan yang menggunakan simbol tambah dan sama dengan. |
| 19 | 2 | `ATP-MTK-A-K2` | `B.5` | Murid dapat menentukan hasil pengurangan bilangan cacah dengan bilangan awal sampai 20, menentukan bilangan yang belum diketahui dalam kalimat pengurangan, serta menghubungkan kalimat pengurangan dengan penjumlahan yang bersesuaian. |
| 20 | 2 | `ATP-MTK-A-K2` | `B.6` | Murid dapat menyelesaikan masalah rutin dan nonrutin yang melibatkan penjumlahan dengan hasil sampai 20 atau pengurangan dengan bilangan awal sampai 20 dan hasil berupa bilangan cacah, menggunakan strategi yang sesuai dengan informasi masalah. |
| 21 | 2 | `ATP-MTK-A-K2` | `B.9` | Murid dapat merepresentasikan setengah dan seperempat dari satu benda utuh atau suatu kumpulan benda serta menuliskan simbol ½ dan ¼ berdasarkan nama pecahan atau representasi yang diberikan. |
| 22 | 2 | `ATP-MTK-A-K2` | `B.8` | Murid dapat menyelesaikan masalah sehari-hari dengan menerapkan konsep setengah atau seperempat dari satu benda utuh atau suatu kumpulan benda sesuai hubungan antara keseluruhan dan bagian yang sama besar atau kelompok yang sama banyak. |
| 23 | 2 | `ATP-MTK-A-K2` | `A.3` | Murid dapat menyalin, melanjutkan, dan membuat pola nonbilangan sederhana berupa gambar atau warna, baik pola berulang maupun pola visual bertumbuh sederhana. |
| 24 | 2 | `ATP-MTK-A-K2` | `A.4` | Murid dapat mendeskripsikan aturan keteraturan dan menentukan kelanjutan pola nonbilangan sederhana berdasarkan atribut warna, bentuk, ukuran, atau kombinasi atribut tersebut. |
| 25 | 2 | `ATP-MTK-A-K2` | `G.2` | Murid dapat mengenali, mendeskripsikan, dan mengelompokkan bangun datar sederhana—segitiga, segiempat, segi banyak sederhana, dan lingkaran—berdasarkan bentuk batas, sisi, titik sudut, atau hubungan panjang sisi yang relevan. |
| 26 | 2 | `ATP-MTK-A-K2` | `G.3` | Murid dapat menyusun dan menggabungkan beberapa bangun datar sederhana menjadi bangun lain serta menguraikan bangun datar menjadi bagian-bagian yang dapat disusun kembali tanpa celah atau tumpang tindih. |
| 27 | 2 | `ATP-MTK-A-K2` | `G.4` | Murid dapat mengenali, menyebutkan nama, dan mendeskripsikan ciri sederhana kubus, balok, kerucut, dan bola berdasarkan representasi bangun ruang atau gambar benda sehari-hari. |
| 28 | 2 | `ATP-MTK-A-K2` | `G.5` | Murid dapat menentukan, mendeskripsikan, dan mengelompokkan kubus, balok, kerucut, dan bola berdasarkan ciri geometris seperti sisi datar, permukaan lengkung, rusuk, titik sudut, atau titik puncak. |
| 29 | 2 | `ATP-MTK-A-K2` | `G.6` | Murid dapat menentukan dan menjelaskan posisi suatu objek terhadap objek acuan menggunakan hubungan kanan, kiri, depan, belakang, atas, atau bawah berdasarkan sudut pandang yang jelas. |
| 30 | 2 | `ATP-MTK-A-K2` | `P.4` | Murid dapat membandingkan durasi dua atau lebih kejadian atau aktivitas berdasarkan pengamatan, gambar, deskripsi, atau informasi waktu yang dapat dibandingkan, serta menentukan yang paling lama atau paling singkat jika diminta. |
| 31 | 2 | `ATP-MTK-A-K2` | `P.5` | Murid dapat menentukan hasil pengukuran berat benda dengan satuan tidak baku serta mengestimasi panjang dan berat benda berdasarkan acuan atau representasi yang diberikan. |
| 32 | 2 | `ATP-MTK-A-K2` | `G.7` | Murid dapat menentukan rute perpindahan sederhana atau lokasi tujuan dengan mengikuti petunjuk arah, jarak sederhana, atau jumlah langkah dari lokasi awal yang disajikan melalui gambar atau denah sederhana. |
| 33 | 2 | `ATP-MTK-A-K2` | `D.1` | Murid dapat membandingkan banyak benda pada dua sampai empat kategori dan mengurutkan kategori berdasarkan jumlah anggotanya dari yang paling sedikit ke yang paling banyak. |
| 34 | 2 | `ATP-MTK-A-K2` | `D.2` | Murid dapat menyortir dan mengelompokkan data dari kumpulan benda yang disajikan secara acak menjadi paling banyak empat kategori berdasarkan atribut atau kriteria yang relevan. |
| 35 | 2 | `ATP-MTK-A-K2` | `D.3` | Murid dapat menyajikan data banyak benda dalam bentuk turus dan piktogram untuk paling banyak empat kategori dengan mempertahankan kesesuaian antara kategori dan jumlah benda. |

#### 3.3.1 Referensi ATP Matematika Fase B dan C dari pemerintah

Daftar berikut disalin **verbatim** dari bagian “Contoh Rumusan ATP dari CP Matematika Fase B” (hlm. 257–258) dan “Contoh Rumusan ATP dari CP Matematika Fase C” (hlm. 258–260) dalam *Panduan Mata Pelajaran Matematika Fase A–F dan Fase F Tingkat Lanjut* terbitan Pusat Kurikulum dan Pembelajaran, BSKAP, 2025. Penomoran dan kode pada kolom pertama adalah nomor/kode **sumber**; bukan ID TP internal Bank Soal. Penanda “Kelas III/IV/V/VI” mengikuti pembagian dalam contoh sumber. Daftar ini adalah contoh ATP pemerintah yang dapat diadaptasi, bukan ketentuan bahwa setiap sekolah wajib memakai redaksi atau urutan ini. Daftar ini tidak menambah jumlah TP, KM, indikator, atau soal operasional yang tercatat pada status dokumen.

**ATP Fase B**

| No. sumber | Kelas dalam contoh | Rumusan ATP (verbatim) |
|---:|---|---|
| 1 | III | Menunjukkan pemahaman dan intuisi bilangan (number sense) pada bilangan cacah sampai 10.000. |
| 2 | III | Membaca, menulis, menentukan nilai tempat, membandingkan, mengurutkan, menggunakan nilai tempat, melakukan komposisi dan dekomposisi bilangan cacah sampai 10.000. |
| 3 | III | Melakukan operasi penjumlahan dan pengurangan bilangan cacah sampai 1.000. |
| 4 | III | Mengisi nilai yang belum diketahui dalam sebuah kalimat matematika yang berkaitan dengan penjumlahan dan pengurangan pada bilangan cacah sampai 100. |
| 5 | III | Mengidentifikasi, meniru, dan mengembangkan pola gambar atau objek sederhana dan pola bilangan membesar dan mengecil yang melibatkan penjumlahan dan pengurangan pada bilangan cacah sampai 100. |
| 6 | III | Melakukan operasi perkalian dan pembagian bilangan cacah sampai 100 menggunakan benda-benda konkret, gambar dan simbol matematika. |
| 7 | III | Menyelesaikan masalah berkaitan dengan kelipatan dan faktor. |
| 8 | III | Menyelesaikan masalah berkaitan dengan uang menggunakan ribuan sebagai satuan. |
| 9 | IV | Mengenali pecahan senilai menggunakan gambar dan simbol matematika. |
| 10 | IV | Membandingkan dan mengurutkan antar-pecahan dengan pembilang satu dan antar-pecahan dengan penyebut yang sama. |
| 11 | IV | Menunjukkan pemahaman dan intuisi bilangan (number sense) pada bilangan desimal. |
| 12 | IV | Menyatakan pecahan desimal persepuluhan dan perseratusan, serta menghubungkan pecahan desimal perseratusan dengan konsep persen. |
| 13 | IV | Mendeskripsikan ciri berbagai bentuk bangun datar (segiempat, segitiga, segi banyak). |
| 14 | IV | Menyusun (komposisi) dan menguraikan (dekomposisi) berbagai bangun datar (segiempat, segitiga, segi banyak). |
| 15 | IV | Mengukur panjang dan berat benda menggunakan satuan baku. |
| 16 | IV | Menentukan hubungan antar-satuan baku panjang (cm, m). |
| 17 | IV | Mengukur dan mengestimasi luas dan volume menggunakan satuan tidak baku dan satuan baku berupa bilangan cacah. |
| 18 | IV | Mengurutkan, membandingkan, dan menyajikan data dalam bentuk tabel, diagram gambar, piktogram, dan diagram batang (skala satu satuan). |
| 19 | IV | Menganalisis dan menginterpretasi data dalam bentuk tabel, diagram gambar, piktogram, dan diagram batang (skala satu satuan). |

**ATP Fase C**

| Kode/no. sumber | Kelas dalam contoh | Rumusan ATP (verbatim) |
|---|---|---|
| B1 (1) | V | Menunjukkan kemampuan membaca, menulis, bilangan cacah sampai 1.000.000 |
| B2 (2) | V | Menentukan nilai tempat, membandingkan, mengurutkan, melakukan komposisi dan dekomposisi bilangan bilangan cacah sampai 1.000.000 menggunakan nilai tempat. |
| B3 (3) | V | Menyelesaikan masalah sehari-hari yang terkait dengan uang. |
| B4 (4) | V | Melakukan operasi penjumlahan, pengurangan, perkalian dan pembagian bilangan cacah sampai 100.000 dengan prosedur yang benar. |
| B5 (5) | V | Menentukan kelipatan dan faktor dari suatu bilangan. |
| B6 (6) | V | Menentukan KPK dan FPB dari 2 dan 3 bilangan |
| B7 (7) | V | Menyelesaikan permasalahan sehari-hari yang terkait dengan KPK dan FPB |
| B8 (8) | V | Membandingkan, mengurutkan berbagai pecahan termasuk pecahan campuran |
| B9 (9) | V | Melakukan operasi penjumlahan dan pengurangan pecahan termasuk pecahan yang berbeda penyebutnya. |
| B10 (10) | V | Melakukan operasi perkalian dan pembagian pecahan dengan bilangan asli dan sebaliknya. |
| B11 (11) | V | Mengubah pecahan menjadi berbagai bentuk pecahan (pecahan campuran, desimal, persen). |
| B12 (12) | V | Membandingkan, mengurutkan bilangan desimal. |
| A1 (13) | V | Memahami sifat-sifat bilangan dan operasi hitung (komutatif, asosiatif, distributif). |
| A2 (14) | V | Menentukan nilai yang belum diketahui dalam kalimat matematika yang melibatkan penjumlahan, pengurangan, perkalian, dan pembagian pada bilangan cacah sampai 1.000. |
| A3 (15) | V | Mengidentifikasi, meniru, dan mengembangkan pola bilangan membesar dan mengecil yang melibatkan perkalian dan pembagian. |
| A4 (16) | V | Menentukan bilangan selanjutnya atau sebelumnya dari pola bilangan tertentu yang melibatkan perkalian dan pembagian. |
| A5 (17) | VI | Memahami konsep rasio dan menggunakan bahasa rasio untuk menjelaskan hubungan perbandingan antara dua besaran. |
| A6 (18) | VI | Menentukan kesamaan rasio dengan menggunakan tabel rasio. |
| A7 (19) | VI | Menentukan rasio satuan. |
| A8 (20) | VI | Menentukan rasio bagian terhadap bagian dan rasio bagian terhadap keseluruhan. |
| A9 (21) | VI | Menyelesaikan masalah sehari-hari dengan rasio. |
| A10 (22) | VI | Menggunakan operasi perkalian dan pembagian dalam menyelesaikan masalah sehari-hari yang terkait dengan proporsi. |
| P1 (23) | VI | Menentukan keliling dan luas berbagai bentuk bangun datar (segitiga, segiempat, dan segi banyak) serta gabungannya. |
| P2 (24) | VI | Memahami konsep durasi waktu. |
| P3 (25) | VI | Menjelaskan, membaca gerakan jarum jam. |
| P4 (26) | VI | Mengubah satuan waktu (detik, menit, jam, hari, bulan, windu, dan lain-lain). |
| P5 (27) | VI | Menyelesaikan masalah sehari-hari yang terkait dengan durasi waktu. |
| P6 (28) | VI | Memahami konsep besar sudut. |
| P7 (29) | VI | Mengidentifikasi, menunjukkan, menggambar jenis-jenis sudut. |
| P8 (30) | VI | Mengukur besar sudut menggunakan penggaris busur. |
| P9 (31) | VI | Menentukan sudut yang belum diketahui pada bangun datar. |
| G1 (32) | VI | Mengonstruksi dan mengurai bangun ruang (kubus, balok, dan gabungannya). |
| G2 (33) | VI | Mengenali, menggambarkan visualisasi spasial (bagian depan, atas, dan samping). |
| G3 (34) | VI | Membandingkan karakteristik antar bangun datar dan antar bangun ruang. |
| G4 (35) | VI | Menentukan lokasi pada peta menggunakan sistem berpetak. |
| D1 (36) | VI | Mengurutkan, membandingkan, menyajikan, dan menganalisis data banyak benda dan data hasil pengukuran dalam bentuk gambar, piktogram, diagram batang, dan tabel frekuensi untuk mendapatkan informasi. |
| D2 (37) | VI | Menentukan, menggambar skala kemungkinan (tidak mungkin, kurang mungkin, mungkin, sangat mungkin, pasti). |
| D3 (38) | VI | Menentukan kejadian dengan kemungkinan yang lebih besar dalam suatu percobaan acak. |

**Sumber resmi:** [Panduan Mata Pelajaran Matematika Fase A–F dan Fase F Tingkat Lanjut (2025), repositori Kemendikdasmen](https://repositori.kemendikdasmen.go.id/33608/). Dalam panduan tersebut, contoh ATP Fase A Kelas I mencantumkan B.7 dan contoh ATP Fase A Kelas II mencantumkan G.7; contoh ATP Fase C mencantumkan G4 tentang lokasi pada peta bersistem petak. Contoh pemerintah tersebut mendukung penempatan fase, tetapi tidak menjadikan kode sumber sebagai kode internal Bank Soal.

### 3.4 KM — Kompetensi Mikro

KM adalah rumusan satu kemampuan utama yang spesifik dalam suatu TP, yang menyatakan tindakan atau hasil belajar yang dapat diamati dan dinilai pada konten atau kondisi yang jelas. KM menguraikan bagian tertentu dari TP menjadi dasar bagi satu atau lebih indikator; seluruh KM di bawah TP bersama-sama mencakup TP tanpa menambah kompetensi di luar cakupannya. Definisi ini menjelaskan penggunaan KM dalam struktur internal Bank Soal.

Isi KM harus:

1. selaras dengan TP induk;
2. berfokus pada satu kemampuan utama;
3. memiliki cakupan yang spesifik dan dapat dibedakan;
4. dapat diturunkan menjadi bukti yang diamati dan dinilai;
5. sesuai dengan perkembangan anak;
6. mendukung empat jenis soal tanpa mengubah kompetensi;
7. dapat ditelusuri ke TP, CP, dan mata pelajaran; dan
8. memiliki identitas yang tepat, unik, dan tidak ambigu;
9. tidak menuntut stimulus di luar teks dan gambar (lihat bagian 1).

Butir 9 berlaku pada rumusan KM itu sendiri: KM tidak boleh menyebut bunyi, gerakan, video, maupun benda fisik yang harus disediakan sebagai bahan soal. KM boleh menyebut benda sejauh benda itu disajikan sebagai gambar.

Format identitas KM:

```text
KM-{kode_mapel}-{fase}-K{kelas}-{kode_tp}-{nomor_km}
```

Contoh:

```text
KM-MTK-A-K1-B.1-01
```

Rekapitulasi KM:

| Lingkup | TP | Jumlah KM | Jumlah indikator |
|---|---:|---:|---:|
| Matematika Fase A Kelas 1 | 14 | 41 | 41 |
| Matematika Fase A Kelas 2 | 21 | 44 | 46 |
| **Total** | **35** | **85** | **87** |

Contoh isi KM pada `TP B.1` Kelas 1:

| ID KM | Isi kemampuan mikro |
|---|---|
| `KM-MTK-A-K1-B.1-01` | Menentukan banyak benda dalam suatu kumpulan dengan membilang satu per satu secara tepat. |
| `KM-MTK-A-K1-B.1-02` | Menentukan banyak benda dalam kumpulan kecil secara langsung tanpa menghitung satu per satu (subitasi). |
| `KM-MTK-A-K1-B.1-03` | Membandingkan dua kumpulan benda dan menyatakan sama banyak, lebih banyak, atau lebih sedikit. |

#### 3.4.1 KM Matematika Fase B

**Status:** LULUS BERSYARAT — 59 KM ditetapkan sebagai baseline indikator (ChatGPT R4, 2026-12-04). Ketentuan bersyarat berlaku pada 6 TP; lihat AUDIT_KM_DRAFT.md bagian "Ketentuan Bersyarat" untuk rincian.

---

##### TP-MTK-B-K3-B.1
**Rumusan TP:** Menunjukkan pemahaman dan intuisi bilangan cacah sampai 10.000.

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K3-B.1-01 | Murid mampu menempatkan bilangan cacah sampai 10.000 pada garis bilangan berdasarkan skala yang diketahui. |
| KM-MTK-B-K3-B.1-02 | Murid mampu memperkirakan posisi bilangan cacah sampai 10.000 pada garis bilangan berdasarkan dua nilai acuan. |
| KM-MTK-B-K3-B.1-03 | Murid mampu memperkirakan besaran suatu kuantitas sampai 10.000 berdasarkan acuan yang diketahui. |

---

##### TP-MTK-B-K3-B.2
**Rumusan TP:** Membaca, menulis, menentukan nilai tempat, membandingkan, mengurutkan, menggunakan nilai tempat, melakukan komposisi dan dekomposisi bilangan cacah sampai 10.000.

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K3-B.2-01 | Murid mampu menentukan nama bilangan yang sesuai dengan lambang bilangan cacah sampai 10.000. |
| KM-MTK-B-K3-B.2-02 | Murid mampu menulis lambang bilangan cacah sampai 10.000 dari namanya. |
| KM-MTK-B-K3-B.2-03 | Murid mampu menentukan nama tempat dan nilai angka pada bilangan cacah sampai 10.000. |
| KM-MTK-B-K3-B.2-04 | Murid mampu membandingkan dua bilangan cacah sampai 10.000 menggunakan simbol <, =, atau >. |
| KM-MTK-B-K3-B.2-05 | Murid mampu mengurutkan beberapa bilangan cacah sampai 10.000 dari nilai terkecil ke terbesar atau sebaliknya. |
| KM-MTK-B-K3-B.2-06 | Murid mampu menyusun bilangan cacah sampai 10.000 dari nilai tempat bagian-bagiannya (komposisi). |
| KM-MTK-B-K3-B.2-07 | Murid mampu menguraikan bilangan cacah sampai 10.000 menurut nilai tempatnya (dekomposisi). |

---

##### TP-MTK-B-K3-B.3
**Rumusan TP:** Melakukan operasi penjumlahan dan pengurangan bilangan cacah sampai 1.000.

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K3-B.3-01 | Murid mampu menentukan hasil penjumlahan dua bilangan cacah dengan hasil sampai 1.000. |
| KM-MTK-B-K3-B.3-02 | Murid mampu menentukan hasil pengurangan dua bilangan cacah dengan bilangan pertama sampai 1.000. |

---

##### TP-MTK-B-K3-A.1
**Rumusan TP:** Mengisi nilai yang belum diketahui dalam sebuah kalimat matematika yang berkaitan dengan penjumlahan dan pengurangan pada bilangan cacah sampai 100.

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K3-A.1-01 | Murid mampu menentukan nilai bilangan cacah yang belum diketahui dalam kalimat matematika penjumlahan sampai 100. |
| KM-MTK-B-K3-A.1-02 | Murid mampu menentukan nilai bilangan cacah yang belum diketahui dalam kalimat matematika pengurangan sampai 100. |

---

##### TP-MTK-B-K3-A.2
**Rumusan TP:** Mengidentifikasi, meniru, dan mengembangkan pola gambar atau objek sederhana dan pola bilangan membesar dan mengecil yang melibatkan penjumlahan dan pengurangan pada bilangan cacah sampai 100.

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K3-A.2-01 | Murid mampu mengidentifikasi aturan pada pola gambar atau objek sederhana yang ditampilkan. |
| KM-MTK-B-K3-A.2-02 | Murid mampu meniru pola gambar atau objek sederhana berdasarkan aturan yang ditampilkan. |
| KM-MTK-B-K3-A.2-03 | Murid mampu mengembangkan pola gambar atau objek sederhana dengan melanjutkan atau melengkapi susunan berdasarkan aturan yang dikenali. |
| KM-MTK-B-K3-A.2-04 | Murid mampu mengidentifikasi aturan pada pola bilangan yang membesar atau mengecil dengan penjumlahan atau pengurangan sampai 100. |
| KM-MTK-B-K3-A.2-05 | Murid mampu meniru pola bilangan yang membesar atau mengecil dengan aturan penjumlahan atau pengurangan sampai 100 berdasarkan contoh yang diberikan. |
| KM-MTK-B-K3-A.2-06 | Murid mampu mengembangkan pola bilangan membesar atau mengecil dengan menentukan suku berikutnya berdasarkan aturan penjumlahan atau pengurangan sampai 100. |

---

##### TP-MTK-B-K3-B.4
**Rumusan TP:** Melakukan operasi perkalian dan pembagian bilangan cacah sampai 100 menggunakan benda-benda konkret, gambar dan simbol matematika.

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K3-B.4-01 | Murid mampu merepresentasikan operasi perkalian bilangan cacah sampai 100 melalui hubungan antara model gambar dan kalimat matematika yang bersesuaian. |
| KM-MTK-B-K3-B.4-02 | Murid mampu menentukan hasil perkalian bilangan cacah sampai 100 menggunakan representasi gambar atau simbol matematika. |
| KM-MTK-B-K3-B.4-03 | Murid mampu merepresentasikan operasi pembagian bilangan cacah sampai 100 melalui hubungan antara model gambar dan kalimat matematika yang bersesuaian. |
| KM-MTK-B-K3-B.4-04 | Murid mampu menentukan hasil pembagian bilangan cacah sampai 100 menggunakan representasi gambar atau simbol matematika. |

---

##### TP-MTK-B-K3-B.5
**Rumusan TP:** Menyelesaikan masalah berkaitan dengan kelipatan dan faktor.

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K3-B.5-01 | Murid mampu menentukan kelipatan suatu bilangan cacah. |
| KM-MTK-B-K3-B.5-02 | Murid mampu menentukan faktor suatu bilangan cacah. |
| KM-MTK-B-K3-B.5-03 | Murid mampu menyelesaikan masalah sehari-hari yang penyelesaiannya menggunakan konsep kelipatan. |
| KM-MTK-B-K3-B.5-04 | Murid mampu menyelesaikan masalah sehari-hari yang penyelesaiannya menggunakan konsep faktor. |

---

##### TP-MTK-B-K3-B.6
**Rumusan TP:** Menyelesaikan masalah berkaitan dengan uang menggunakan ribuan sebagai satuan.

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K3-B.6-01 | Murid mampu menyelesaikan masalah sehari-hari yang berkaitan dengan nilai uang menggunakan ribuan sebagai satuan. |

---

##### TP-MTK-B-K4-B.7
**Rumusan TP:** Mengenali pecahan senilai menggunakan gambar dan simbol matematika.

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K4-B.7-01 | Murid mampu mengenali dua pecahan yang senilai berdasarkan representasi gambar. |
| KM-MTK-B-K4-B.7-02 | Murid mampu menentukan pecahan yang senilai dengan pecahan yang diketahui menggunakan hubungan pembilang dan penyebut. |

---

##### TP-MTK-B-K4-B.8
**Rumusan TP:** Membandingkan dan mengurutkan antar-pecahan dengan pembilang satu dan antar-pecahan dengan penyebut yang sama.

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K4-B.8-01 | Murid mampu membandingkan dua pecahan berpembilang satu berdasarkan nilainya. |
| KM-MTK-B-K4-B.8-02 | Murid mampu mengurutkan beberapa pecahan berpembilang satu dari nilai terkecil ke terbesar atau sebaliknya. |
| KM-MTK-B-K4-B.8-03 | Murid mampu membandingkan dua pecahan berpenyebut sama berdasarkan nilainya. |
| KM-MTK-B-K4-B.8-04 | Murid mampu mengurutkan beberapa pecahan berpenyebut sama dari nilai terkecil ke terbesar atau sebaliknya. |

---

##### TP-MTK-B-K4-B.9
**Rumusan TP:** Menunjukkan pemahaman dan intuisi bilangan (number sense) pada bilangan desimal.

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K4-B.9-01 | Murid mampu merepresentasikan bilangan desimal sampai perseratusan dalam gambar, lambang, atau kata. |
| KM-MTK-B-K4-B.9-02 | Murid mampu menentukan nama tempat dan nilai angka persepuluhan dan perseratusan pada bilangan desimal. |
| KM-MTK-B-K4-B.9-03 | Murid mampu menentukan posisi tepat maupun perkiraan posisi bilangan desimal sampai perseratusan pada garis bilangan berdasarkan nilai dan acuan yang diketahui. |
| KM-MTK-B-K4-B.9-04 | Murid mampu membandingkan dua bilangan desimal sampai perseratusan. |
| KM-MTK-B-K4-B.9-05 | Murid mampu mengurutkan beberapa bilangan desimal sampai perseratusan. |

---

##### TP-MTK-B-K4-B.10
**Rumusan TP:** Menyatakan pecahan desimal persepuluhan dan perseratusan, serta menghubungkan pecahan desimal perseratusan dengan konsep persen.

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K4-B.10-01 | Murid mampu menyatakan nilai persepuluhan dan perseratusan sebagai bilangan desimal berdasarkan gambar atau lambang pecahan. |
| KM-MTK-B-K4-B.10-02 | Murid mampu menghubungkan pecahan desimal perseratusan dengan persen yang senilai. |

---

##### TP-MTK-B-K4-G.1
**Rumusan TP:** Mendeskripsikan ciri berbagai bentuk bangun datar (segiempat, segitiga, segi banyak).

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K4-G.1-01 | Murid mampu mendeskripsikan ciri berbagai bentuk segitiga berdasarkan jumlah sisi, sudut, dan hubungan panjang sisinya. |
| KM-MTK-B-K4-G.1-02 | Murid mampu mendeskripsikan ciri berbagai bentuk segiempat berdasarkan jumlah sisi, hubungan panjang sisi, kesejajaran sisi, dan sifat sudutnya. |
| KM-MTK-B-K4-G.1-03 | Murid mampu mendeskripsikan ciri segi banyak selain segitiga dan segiempat (segi lima, segi enam, dan seterusnya) berdasarkan jumlah sisi dan sudutnya. |

---

##### TP-MTK-B-K4-G.2
**Rumusan TP:** Menyusun (komposisi) dan menguraikan (dekomposisi) berbagai bangun datar (segiempat, segitiga, segi banyak).

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K4-G.2-01 | Murid mampu menyusun beberapa bangun datar menjadi bentuk bangun baru tanpa celah atau tumpang tindih. |
| KM-MTK-B-K4-G.2-02 | Murid mampu mengurai suatu bangun datar menjadi dua atau lebih bangun datar yang lebih kecil. |

---

##### TP-MTK-B-K4-P.1
**Rumusan TP:** Mengukur panjang dan berat benda menggunakan satuan baku.

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K4-P.1-01 | Murid mampu menentukan panjang benda dengan menerapkan prosedur pengukuran menggunakan satuan baku melalui representasi alat ukur yang sesuai. |
| KM-MTK-B-K4-P.1-02 | Murid mampu menentukan berat benda dengan menerapkan prosedur pengukuran menggunakan satuan baku melalui representasi alat ukur yang sesuai. |

---

##### TP-MTK-B-K4-P.2
**Rumusan TP:** Menentukan hubungan antar-satuan baku panjang (cm, m).

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K4-P.2-01 | Murid mampu menentukan kesetaraan ukuran panjang yang dinyatakan dalam sentimeter dan meter. |

---

##### TP-MTK-B-K4-P.3
**Rumusan TP:** Mengukur dan mengestimasi luas dan volume menggunakan satuan tidak baku dan satuan baku berupa bilangan cacah.

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K4-P.3-01 | Murid mampu mengukur luas bangun datar dalam bilangan cacah menggunakan satuan tidak baku dan satuan baku berdasarkan representasi gambar. |
| KM-MTK-B-K4-P.3-02 | Murid mampu mengestimasi luas suatu bidang dalam bilangan cacah menggunakan satuan tidak baku dan satuan baku berdasarkan acuan visual. |
| KM-MTK-B-K4-P.3-03 | Murid mampu mengukur volume benda dalam bilangan cacah menggunakan satuan tidak baku dan satuan baku berdasarkan representasi gambar. |
| KM-MTK-B-K4-P.3-04 | Murid mampu mengestimasi volume benda dalam bilangan cacah menggunakan satuan tidak baku dan satuan baku berdasarkan acuan visual. |

---

##### TP-MTK-B-K4-D.1
**Rumusan TP:** Mengurutkan, membandingkan, dan menyajikan data dalam bentuk tabel, diagram gambar, piktogram, dan diagram batang (skala satu satuan).

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K4-D.1-01 | Murid mampu mengurutkan data berdasarkan nilai dari terkecil ke terbesar atau sebaliknya berdasarkan representasi yang disajikan. |
| KM-MTK-B-K4-D.1-02 | Murid mampu membandingkan banyaknya data antar kategori pada tabel, diagram gambar, piktogram, atau diagram batang berskala satu satuan. |
| KM-MTK-B-K4-D.1-03 | Murid mampu menyajikan data dalam tabel, diagram gambar, piktogram, atau diagram batang berskala satu satuan. |

---

##### TP-MTK-B-K4-D.2
**Rumusan TP:** Menganalisis dan menginterpretasi data dalam bentuk tabel, diagram gambar, piktogram, dan diagram batang (skala satu satuan).

| ID KM | Rumusan |
|---|---|
| KM-MTK-B-K4-D.2-01 | Murid mampu menganalisis data pada tabel, diagram gambar, piktogram, atau diagram batang berskala satu satuan untuk menemukan hubungan atau informasi melalui pengolahan lebih dari satu nilai. |
| KM-MTK-B-K4-D.2-02 | Murid mampu menginterpretasi data pada tabel, diagram gambar, piktogram, atau diagram batang berskala satu satuan untuk membuat kesimpulan yang didukung data. |

---

#### 3.4.2 KM Matematika Fase C

**Status:** LULUS BERSYARAT — 95 KM ditetapkan sebagai baseline indikator (ChatGPT R4, 2026-12-04). Ketentuan bersyarat berlaku pada 14 TP; lihat AUDIT_KM_DRAFT.md bagian "Ketentuan Bersyarat" untuk rincian.

---

##### TP-MTK-C-K5-B.1
**Rumusan TP:** Menunjukkan kemampuan membaca, menulis, bilangan cacah sampai 1.000.000.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-B.1-01 | Murid mampu menentukan nama bilangan yang sesuai dengan lambang bilangan cacah sampai 1.000.000. |
| KM-MTK-C-K5-B.1-02 | Murid mampu menulis lambang bilangan cacah sampai 1.000.000 dari namanya. |

---

##### TP-MTK-C-K5-B.2
**Rumusan TP:** Menentukan nilai tempat, membandingkan, mengurutkan, melakukan komposisi dan dekomposisi bilangan cacah sampai 1.000.000 menggunakan nilai tempat.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-B.2-01 | Murid mampu menentukan nama tempat dan nilai angka pada bilangan cacah sampai 1.000.000 berdasarkan kedudukannya. |
| KM-MTK-C-K5-B.2-02 | Murid mampu membandingkan dua bilangan cacah sampai 1.000.000. |
| KM-MTK-C-K5-B.2-03 | Murid mampu mengurutkan beberapa bilangan cacah sampai 1.000.000. |
| KM-MTK-C-K5-B.2-04 | Murid mampu menyusun bilangan cacah sampai 1.000.000 dari nilai tempat bagian-bagiannya (komposisi). |
| KM-MTK-C-K5-B.2-05 | Murid mampu menguraikan bilangan cacah sampai 1.000.000 menurut nilai tempatnya (dekomposisi). |

---

##### TP-MTK-C-K5-B.3
**Rumusan TP:** Menyelesaikan masalah sehari-hari yang terkait dengan uang.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-B.3-01 | Murid mampu menyelesaikan masalah sehari-hari yang melibatkan operasi hitung pada nilai uang, termasuk menentukan total harga, kembalian, dan sisa uang. |

---

##### TP-MTK-C-K5-B.4
**Rumusan TP:** Melakukan operasi penjumlahan, pengurangan, perkalian dan pembagian bilangan cacah sampai 100.000 dengan prosedur yang benar.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-B.4-01 | Murid mampu menentukan hasil penjumlahan dua bilangan cacah sampai 100.000 menggunakan prosedur yang benar. |
| KM-MTK-C-K5-B.4-02 | Murid mampu menentukan hasil pengurangan dua bilangan cacah sampai 100.000 menggunakan prosedur yang benar. |
| KM-MTK-C-K5-B.4-03 | Murid mampu menentukan hasil perkalian bilangan cacah sampai 100.000 menggunakan prosedur yang benar. |
| KM-MTK-C-K5-B.4-04 | Murid mampu menentukan hasil pembagian bilangan cacah sampai 100.000 menggunakan prosedur yang benar. |

---

##### TP-MTK-C-K5-B.5
**Rumusan TP:** Menentukan kelipatan dan faktor dari suatu bilangan.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-B.5-01 | Murid mampu menentukan kelipatan suatu bilangan cacah. |
| KM-MTK-C-K5-B.5-02 | Murid mampu menentukan faktor suatu bilangan cacah. |

---

##### TP-MTK-C-K5-B.6
**Rumusan TP:** Menentukan KPK dan FPB dari 2 dan 3 bilangan.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-B.6-01 | Murid mampu menentukan kelipatan persekutuan terkecil (KPK) dari dua atau tiga bilangan. |
| KM-MTK-C-K5-B.6-02 | Murid mampu menentukan faktor persekutuan terbesar (FPB) dari dua atau tiga bilangan. |

---

##### TP-MTK-C-K5-B.7
**Rumusan TP:** Menyelesaikan permasalahan sehari-hari yang terkait dengan KPK dan FPB.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-B.7-01 | Murid mampu menyelesaikan masalah sehari-hari yang penyelesaiannya menggunakan KPK. |
| KM-MTK-C-K5-B.7-02 | Murid mampu menyelesaikan masalah sehari-hari yang penyelesaiannya menggunakan FPB. |

---

##### TP-MTK-C-K5-B.8
**Rumusan TP:** Membandingkan, mengurutkan berbagai pecahan termasuk pecahan campuran.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-B.8-01 | Murid mampu membandingkan berbagai pecahan, termasuk pecahan campuran, berdasarkan nilainya. |
| KM-MTK-C-K5-B.8-02 | Murid mampu mengurutkan berbagai pecahan, termasuk pecahan campuran, dari nilai terkecil ke terbesar atau sebaliknya. |

---

##### TP-MTK-C-K5-B.9
**Rumusan TP:** Melakukan operasi penjumlahan dan pengurangan pecahan termasuk pecahan yang berbeda penyebutnya.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-B.9-01 | Murid mampu menjumlahkan dua pecahan berpenyebut sama. |
| KM-MTK-C-K5-B.9-02 | Murid mampu menjumlahkan dua pecahan berpenyebut berbeda. |
| KM-MTK-C-K5-B.9-03 | Murid mampu mengurangkan dua pecahan berpenyebut sama. |
| KM-MTK-C-K5-B.9-04 | Murid mampu mengurangkan dua pecahan berpenyebut berbeda. |

---

##### TP-MTK-C-K5-B.10
**Rumusan TP:** Melakukan operasi perkalian dan pembagian pecahan dengan bilangan asli dan sebaliknya.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-B.10-01 | Murid mampu menentukan hasil perkalian antara pecahan dan bilangan asli dalam kedua urutan faktor. |
| KM-MTK-C-K5-B.10-02 | Murid mampu membagi pecahan dengan bilangan asli. |
| KM-MTK-C-K5-B.10-03 | Murid mampu membagi bilangan asli dengan pecahan. |

---

##### TP-MTK-C-K5-B.11
**Rumusan TP:** Mengubah pecahan menjadi berbagai bentuk pecahan (pecahan campuran, desimal, persen).

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-B.11-01 | Murid mampu mengubah pecahan biasa yang lebih dari satu menjadi pecahan campuran yang setara. |
| KM-MTK-C-K5-B.11-02 | Murid mampu mengubah pecahan campuran menjadi pecahan biasa yang setara. |
| KM-MTK-C-K5-B.11-03 | Murid mampu mengubah pecahan menjadi bilangan desimal yang setara. |
| KM-MTK-C-K5-B.11-04 | Murid mampu mengubah pecahan menjadi persen yang setara. |

---

##### TP-MTK-C-K5-B.12
**Rumusan TP:** Membandingkan, mengurutkan bilangan desimal.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-B.12-01 | Murid mampu membandingkan dua bilangan desimal berdasarkan nilainya. |
| KM-MTK-C-K5-B.12-02 | Murid mampu mengurutkan beberapa bilangan desimal dari nilai terkecil ke terbesar atau sebaliknya. |

---

##### TP-MTK-C-K5-A.1
**Rumusan TP:** Memahami sifat-sifat bilangan dan operasi hitung (komutatif, asosiatif, distributif).

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-A.1-01 | Murid mampu menggunakan sifat komutatif penjumlahan atau perkalian untuk mengenali kesetaraan bentuk operasi dan menyederhanakan perhitungan. |
| KM-MTK-C-K5-A.1-02 | Murid mampu menggunakan sifat asosiatif penjumlahan atau perkalian untuk mengenali kesetaraan bentuk operasi dan menyederhanakan perhitungan. |
| KM-MTK-C-K5-A.1-03 | Murid mampu menggunakan sifat distributif perkalian terhadap penjumlahan atau pengurangan untuk mengenali kesetaraan bentuk dan menyelesaikan perhitungan. |

---

##### TP-MTK-C-K5-A.2
**Rumusan TP:** Menentukan nilai yang belum diketahui dalam kalimat matematika yang melibatkan penjumlahan, pengurangan, perkalian, dan pembagian pada bilangan cacah sampai 1.000.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-A.2-01 | Murid mampu menentukan nilai yang belum diketahui dalam kalimat matematika penjumlahan sampai 1.000. |
| KM-MTK-C-K5-A.2-02 | Murid mampu menentukan nilai yang belum diketahui dalam kalimat matematika pengurangan sampai 1.000. |
| KM-MTK-C-K5-A.2-03 | Murid mampu menentukan nilai yang belum diketahui dalam kalimat matematika perkalian sampai 1.000. |
| KM-MTK-C-K5-A.2-04 | Murid mampu menentukan nilai yang belum diketahui dalam kalimat matematika pembagian sampai 1.000. |

---

##### TP-MTK-C-K5-A.3
**Rumusan TP:** Mengidentifikasi, meniru, dan mengembangkan pola bilangan membesar dan mengecil yang melibatkan perkalian dan pembagian.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-A.3-01 | Murid mampu mengidentifikasi aturan pada pola bilangan yang membesar atau mengecil dengan perkalian atau pembagian. |
| KM-MTK-C-K5-A.3-02 | Murid mampu meniru pola bilangan membesar atau mengecil dengan perkalian atau pembagian berdasarkan contoh yang diberikan. |
| KM-MTK-C-K5-A.3-03 | Murid mampu mengembangkan suatu pola bilangan membesar atau mengecil menjadi rangkaian bilangan yang lebih panjang dengan mempertahankan aturan perkalian atau pembagian. |

---

##### TP-MTK-C-K5-A.4
**Rumusan TP:** Menentukan bilangan selanjutnya atau sebelumnya dari pola bilangan tertentu yang melibatkan perkalian dan pembagian.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K5-A.4-01 | Murid mampu menentukan suku berikutnya pada pola perkalian atau pembagian. |
| KM-MTK-C-K5-A.4-02 | Murid mampu menentukan suku sebelumnya pada pola perkalian atau pembagian. |

---

##### TP-MTK-C-K6-A.5
**Rumusan TP:** Memahami konsep rasio dan menggunakan bahasa rasio untuk menjelaskan hubungan perbandingan antara dua besaran.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-A.5-01 | Murid mampu menyatakan perbandingan dua besaran sebagai rasio dalam bentuk a:b. |
| KM-MTK-C-K6-A.5-02 | Murid mampu menjelaskan makna hubungan rasio antara dua besaran berdasarkan representasi yang diberikan. |

---

##### TP-MTK-C-K6-A.6
**Rumusan TP:** Menentukan kesamaan rasio dengan menggunakan tabel rasio.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-A.6-01 | Murid mampu menentukan kesetaraan dua rasio menggunakan tabel rasio. |
| KM-MTK-C-K6-A.6-02 | Murid mampu menentukan nilai yang belum diketahui dalam tabel rasio berdasarkan kesetaraan rasio. |

---

##### TP-MTK-C-K6-A.7
**Rumusan TP:** Menentukan rasio satuan.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-A.7-01 | Murid mampu menentukan nilai suatu besaran untuk setiap satu satuan besaran pembanding berdasarkan hubungan rasio yang diberikan. |

---

##### TP-MTK-C-K6-A.8
**Rumusan TP:** Menentukan rasio bagian terhadap bagian dan rasio bagian terhadap keseluruhan.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-A.8-01 | Murid mampu menyatakan rasio bagian terhadap bagian dari suatu situasi yang diberikan. |
| KM-MTK-C-K6-A.8-02 | Murid mampu menyatakan rasio bagian terhadap keseluruhan dari suatu situasi yang diberikan. |

---

##### TP-MTK-C-K6-A.9
**Rumusan TP:** Menyelesaikan masalah sehari-hari dengan rasio.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-A.9-01 | Murid mampu menyelesaikan masalah sehari-hari yang melibatkan rasio, termasuk memodelkan situasi sebagai rasio dan mendapatkan hasil yang diminta. |

---

##### TP-MTK-C-K6-A.10
**Rumusan TP:** Menggunakan operasi perkalian dan pembagian dalam menyelesaikan masalah sehari-hari yang terkait dengan proporsi.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-A.10-01 | Murid mampu menyelesaikan masalah sehari-hari terkait proporsi menggunakan hubungan perkalian dan pembagian yang sesuai. |

---

##### TP-MTK-C-K6-P.1
**Rumusan TP:** Menentukan keliling dan luas berbagai bentuk bangun datar (segitiga, segiempat, dan segi banyak) serta gabungannya.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-P.1-01 | Murid mampu menentukan keliling bangun datar tunggal (segitiga, segiempat, atau segi banyak). |
| KM-MTK-C-K6-P.1-02 | Murid mampu menentukan keliling bangun datar gabungan dari dua atau lebih bangun datar. |
| KM-MTK-C-K6-P.1-03 | Murid mampu menentukan luas segitiga berdasarkan alas dan tingginya. |
| KM-MTK-C-K6-P.1-04 | Murid mampu menentukan luas berbagai segiempat (persegi, persegi panjang, jajar genjang, trapesium, belah ketupat, dan layang-layang) berdasarkan ukuran yang diperlukan untuk masing-masing bentuk. |
| KM-MTK-C-K6-P.1-05 | Murid mampu menentukan luas segi banyak yang memiliki lima sisi atau lebih maupun bangun datar gabungan melalui penguraian atau penyusunan bangun menjadi bagian-bagian yang luasnya dapat ditentukan. |

---

##### TP-MTK-C-K6-P.2
**Rumusan TP:** Memahami konsep durasi waktu.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-P.2-01 | Murid mampu menjelaskan durasi sebagai lamanya suatu kegiatan yang dinyatakan sebagai selang antara waktu mulai dan waktu selesai, berbeda dari waktu kejadian itu sendiri. |
| KM-MTK-C-K6-P.2-02 | Murid mampu menentukan durasi suatu kegiatan berdasarkan waktu mulai dan waktu selesai yang diberikan. |

---

##### TP-MTK-C-K6-P.3
**Rumusan TP:** Menjelaskan, membaca gerakan jarum jam.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-P.3-01 | Murid mampu membaca waktu yang ditunjukkan jarum jam pada representasi jam analog. |
| KM-MTK-C-K6-P.3-02 | Murid mampu menjelaskan hubungan antara perubahan posisi jarum jam dan waktu yang berlalu berdasarkan representasi jam analog. |

---

##### TP-MTK-C-K6-P.4
**Rumusan TP:** Mengubah satuan waktu (detik, menit, jam, hari, bulan, windu, dan lain-lain).

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-P.4-01 | Murid mampu mengonversi satuan waktu antara detik, menit, jam, dan hari menggunakan nilai konversi yang berlaku (1 menit = 60 detik, 1 jam = 60 menit, 1 hari = 24 jam). |
| KM-MTK-C-K6-P.4-02 | Murid mampu menentukan kesetaraan satuan waktu antara hari, minggu, dan bulan berdasarkan hubungan satuan yang tetap (1 minggu = 7 hari) atau konvensi yang dinyatakan dalam soal untuk hubungan hari-bulan yang bervariasi. |
| KM-MTK-C-K6-P.4-03 | Murid mampu mengonversi satuan waktu antara bulan, tahun, dan windu menggunakan nilai konversi yang ditetapkan (1 tahun = 12 bulan, 1 windu = 8 tahun). |

---

##### TP-MTK-C-K6-P.5
**Rumusan TP:** Menyelesaikan masalah sehari-hari yang terkait dengan durasi waktu.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-P.5-01 | Murid mampu menentukan durasi kegiatan dalam masalah waktu sehari-hari. |
| KM-MTK-C-K6-P.5-02 | Murid mampu menentukan waktu mulai suatu kegiatan berdasarkan durasi dan waktu selesai yang diketahui. |
| KM-MTK-C-K6-P.5-03 | Murid mampu menentukan waktu selesai suatu kegiatan berdasarkan durasi dan waktu mulai yang diketahui. |

---

##### TP-MTK-C-K6-P.6
**Rumusan TP:** Memahami konsep besar sudut.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-P.6-01 | Murid mampu menjelaskan besar sudut sebagai ukuran bukaan dua sinar garis yang bertemu pada satu titik, terlepas dari panjang kaki sudut atau orientasi gambar. |
| KM-MTK-C-K6-P.6-02 | Murid mampu membandingkan besar sudut berdasarkan bukaannya tanpa dipengaruhi panjang kaki atau orientasi gambar. |

---

##### TP-MTK-C-K6-P.7
**Rumusan TP:** Mengidentifikasi, menunjukkan, menggambar jenis-jenis sudut.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-P.7-01 | Murid mampu mengidentifikasi dan menunjukkan jenis sudut (lancip, siku-siku, tumpul, dan lurus) pada representasi gambar berdasarkan besar bukaannya. |
| KM-MTK-C-K6-P.7-02 | Murid mampu menggambar sudut dengan jenis tertentu (lancip, siku-siku, tumpul, atau lurus) yang menunjukkan ciri besar bukaan sudut tersebut secara jelas. |

---

##### TP-MTK-C-K6-P.8
**Rumusan TP:** Mengukur besar sudut menggunakan penggaris busur.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-P.8-01 | Murid mampu membaca besar sudut dari representasi gambar busur derajat yang sudah diposisikan pada sudut, termasuk memilih skala yang tepat berdasarkan perkiraan jenis sudut. |
| KM-MTK-C-K6-P.8-02 | Murid mampu menentukan posisi dan orientasi busur derajat yang benar untuk mengukur sudut tertentu berdasarkan gambar sudut yang diberikan. |

---

##### TP-MTK-C-K6-P.9
**Rumusan TP:** Menentukan sudut yang belum diketahui pada bangun datar.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-P.9-01 | Murid mampu menentukan besar sudut yang belum diketahui pada segitiga menggunakan jumlah sudut dalam segitiga (180°). |
| KM-MTK-C-K6-P.9-02 | Murid mampu menentukan besar sudut yang belum diketahui pada segiempat menggunakan jumlah sudut dalam segiempat (360°). |
| KM-MTK-C-K6-P.9-03 | Murid mampu menentukan besar sudut yang belum diketahui pada segi banyak dengan lima sisi atau lebih berdasarkan hubungan besar sudut dan informasi yang tersedia. |

---

##### TP-MTK-C-K6-G.1
**Rumusan TP:** Mengonstruksi dan mengurai bangun ruang (kubus, balok, dan gabungannya).

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-G.1-01 | Murid mampu mengonstruksi kubus atau balok dari jaring-jaring yang diberikan. |
| KM-MTK-C-K6-G.1-02 | Murid mampu mengurai kubus atau balok menjadi jaring-jaring yang sesuai. |
| KM-MTK-C-K6-G.1-03 | Murid mampu mengonstruksi bangun ruang gabungan dari kubus dan balok berdasarkan representasi yang diberikan. |
| KM-MTK-C-K6-G.1-04 | Murid mampu mengurai bangun ruang gabungan menjadi bagian-bagian kubus dan balok penyusunnya. |

---

##### TP-MTK-C-K6-G.2
**Rumusan TP:** Mengenali, menggambarkan visualisasi spasial (bagian depan, atas, dan samping).

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-G.2-01 | Murid mampu mengenali tampak depan, atas, atau samping suatu bangun atau susunan benda dari representasi tiga dimensi yang diberikan. |
| KM-MTK-C-K6-G.2-02 | Murid mampu menggambarkan tampak depan, atas, atau samping suatu bangun atau susunan benda berdasarkan representasi tiga dimensi yang diberikan. |

---

##### TP-MTK-C-K6-G.3
**Rumusan TP:** Membandingkan karakteristik antar bangun datar dan antar bangun ruang.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-G.3-01 | Murid mampu membandingkan karakteristik dua atau lebih bangun datar berdasarkan sifat geometrisnya. |
| KM-MTK-C-K6-G.3-02 | Murid mampu membandingkan karakteristik dua atau lebih bangun ruang berdasarkan sifat geometrisnya. |

---

##### TP-MTK-C-K6-G.4
**Rumusan TP:** Menentukan lokasi pada peta menggunakan sistem berpetak.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-G.4-01 | Murid mampu menentukan posisi suatu tempat pada peta berpetak berdasarkan koordinat baris dan kolom yang diberikan. |
| KM-MTK-C-K6-G.4-02 | Murid mampu menentukan koordinat suatu tempat pada peta berpetak berdasarkan posisinya. |

---

##### TP-MTK-C-K6-D.1
**Rumusan TP:** Mengurutkan, membandingkan, menyajikan, dan menganalisis data banyak benda dan data hasil pengukuran dalam bentuk gambar, piktogram, diagram batang, dan tabel frekuensi untuk mendapatkan informasi.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-D.1-01 | Murid mampu mengurutkan data banyak benda atau data hasil pengukuran berdasarkan nilai dari terkecil ke terbesar atau sebaliknya. |
| KM-MTK-C-K6-D.1-02 | Murid mampu membandingkan data banyak benda atau data hasil pengukuran berdasarkan nilai maupun frekuensi yang ditampilkan pada representasi data yang sesuai. |
| KM-MTK-C-K6-D.1-03 | Murid mampu menyajikan data banyak benda atau data hasil pengukuran dalam gambar, piktogram, diagram batang, atau tabel frekuensi. |
| KM-MTK-C-K6-D.1-04 | Murid mampu menganalisis data pada representasi untuk menemukan hubungan atau informasi dan menarik kesimpulan yang didukung data. |

---

##### TP-MTK-C-K6-D.2
**Rumusan TP:** Menentukan, menggambar skala kemungkinan (tidak mungkin, kurang mungkin, mungkin, sangat mungkin, pasti).

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-D.2-01 | Murid mampu menentukan tingkat kemungkinan suatu kejadian berdasarkan informasi yang diberikan (tidak mungkin, kurang mungkin, mungkin, sangat mungkin, atau pasti). |
| KM-MTK-C-K6-D.2-02 | Murid mampu menggambarkan skala kemungkinan dengan lima tingkat dalam urutan yang benar. |

---

##### TP-MTK-C-K6-D.3
**Rumusan TP:** Menentukan kejadian dengan kemungkinan yang lebih besar dalam suatu percobaan acak.

| ID KM | Rumusan |
|---|---|
| KM-MTK-C-K6-D.3-01 | Murid mampu menentukan kejadian yang lebih mungkin terjadi berdasarkan karakteristik hasil yang mungkin dalam suatu percobaan acak. |

---

### 3.5 Indikator

**Keunikan soal berstimulus gambar — keputusan pemilik proyek, 6 Desember
2026 (T9).** Dua soal dalam satu indikator boleh mempunyai teks dan pertanyaan
yang sama apabila stimulus gambar konkretnya berbeda dan masing-masing
mendukung jawaban yang sesuai. Keunikan tidak dinilai dari teks/pertanyaan
saja: periksa isi stimulus bersama tugasnya. Perbedaan ID, warna dekoratif,
atau hash semata tidak menggantikan perbedaan isi stimulus. `deskripsi_gambar`
dipakai sebagai kontrak sumber sebelum SVG tersedia; kesesuaian gambar
aktual tetap harus diaudit setelah Work menggambarnya. Keputusan ini tidak
menghapus kewajiban penjelasan konsep dan penerapan nyata yang terikat soal.

**Penerapan T10 Fase C, 6 Desember 2026.** Pada
`IDR-MTK-C-K6-G.2-KM01-I01`, stimulus memuat acuan susunan kubus tiga dimensi
dengan orientasi depan dan samping yang jelas serta tiga panel tampak dua
dimensi. Tugas menyebut arah yang harus dicocokkan; anak menentukan panel
yang sesuai dan menjelaskan dasarnya. Gunakan susunan dengan ukuran panjang,
lebar, dan tinggi berbeda sehingga ketiga panel dapat dibedakan secara
objektif. Ukuran dan isi setiap panel ditetapkan pada spesifikasi sumber,
bukan diserahkan untuk ditebak penggambar. Panel tidak diberi nama arah
tampaknya atau penanda benar. Penilaian tetap mengikuti kategori per soal
dan seluruh kriteria rubrik; koreksi ini tidak menambah syarat kelulusan.

Indikator adalah rumusan bukti unjuk kemampuan murid untuk satu KM, yang dapat diamati dan dinilai. Indikator menyebutkan tindakan atau hasil yang harus ditunjukkan murid, konten atau objek yang dikerjakan, serta kriteria keberhasilan yang dapat diperiksa; kondisi atau konteks tugas dicantumkan bila diperlukan untuk memperjelas bukti tersebut. Jika satu KM mencakup beberapa unjuk kemampuan yang berbeda, indikator dapat dirumuskan lebih dari satu. Secara bersama-sama, indikator dalam satu KM harus mewakili seluruh cakupan KM tanpa menambah atau mengubah kompetensinya.

Indikator menetapkan satu atau lebih **label jenis stimulus** yang wajib digunakan oleh soal-soal turunannya. Jika kemampuan yang sama dapat dibuktikan menggunakan representasi yang berbeda tanpa mengubah substansi kemampuan, indikator boleh menetapkan beberapa label alternatif (mis. `Diagram atau Tabel`); setiap soal turunannya menggunakan tepat satu label dari daftar tersebut. Jika perbedaan representasi mengubah substansi kemampuan yang diukur, buat indikator terpisah. Label yang digunakan ialah **Gambar, Kombinasi, Kalimat matematika, Lambang bilangan, Teks cerita, Data, Diagram,** atau **Tabel**. Semua label tersebut diwujudkan melalui satu atau gabungan modalitas **teks/kalimat dan gambar**; tidak ada modalitas lain yang diizinkan.

Bentuk konkret yang termasuk dalam label-label tersebut adalah sebagai berikut.

| No. | Jenis stimulus | Contoh bentuk | Contoh penggunaan dalam KM |
|---:|---|---|---|
| 1 | Teks/kalimat | Narasi/cerita konteks, instruksi soal, kalimat matematika (3 × 4 = …) | Semua KM |
| 2 | Gambar | Ilustrasi benda/konteks, kelompok benda, uang kertas/koin | B.4, B.6, B.3 |
| 3 | Gambar alat ukur | Penggaris, timbangan, busur derajat yang sudah diposisikan | K4-P.1, K6-P.7, K6-P.8 |
| 4 | Gambar jam analog | Jam dengan posisi jarum tertentu | K6-P.3, K6-P.5 |
| 5 | Model luas area | Kotak atau lingkaran yang dibagi menjadi bagian-bagian | K4-B.7, K4-B.8, K5-B.9–B.11 |
| 6 | Garis bilangan | Garis dengan skala atau acuan tertentu | K3-B.1, K4-B.9 |
| 7 | Diagram batang / piktogram / diagram gambar | Grafik dengan skala satu satuan atau lebih | K4-D.1, K4-D.2, K6-D.1 |
| 8 | Diagram lingkaran | Lingkaran yang dibagi sektor | K6-D.1 |
| 9 | Jaring-jaring bangun ruang | Jaring-jaring kubus atau balok | K6-G.1 |
| 10 | Susunan bangun datar atau ruang | Tampak depan/atas/samping, susunan kubus satuan | K4-G.1, K4-G.2, K6-G.1, K6-G.2 |
| 11 | Peta berpetak / koordinat | Grid dengan label baris dan kolom | K6-G.4 |
| 12 | Skala kemungkinan | Skala lima tingkat dari "tidak mungkin" sampai "pasti" | K6-D.2 |
| 13 | Tabel data / frekuensi | Tabel dengan kategori dan nilai | K4-D.1, K4-D.2, K6-D.1 |
| 14 | Tabel rasio | Tabel dua kolom besaran yang saling berkaitan | K6-A.6, K6-A.9, K6-A.10 |
| 15 | Tabel nilai tempat | Kolom satuan, puluhan, ratusan, dst. | K3-B.2, K5-B.2 |
| 16 | Tabel konversi satuan | Pasangan nilai dalam dua satuan berbeda | K6-P.4 |
| 17 | Infografis gabungan | Kombinasi teks, tabel, dan diagram dalam satu stimulus | K6-D.1, soal analisis data kompleks |
| 18 | Denah / peta sederhana | Peta jalan atau denah ruangan berskala sederhana | Soal konteks jarak atau lokasi |

Indikator tidak memiliki stimulus konkret; stimulus konkret merupakan atribut setiap soal (lihat bagian 1). Metode penilaian ditetapkan untuk setiap soal berdasarkan bukti respons yang diminta, fungsi stimulus dan tugas dalam memunculkan bukti tersebut, serta apakah respons dapat dicocokkan secara objektif dengan kunci a/b/c. Soal Kategori III memakai metode Orang tua; soal Kategori I/II memakai metode dasar indikator.

Rumusan indikator dan soal turunannya tidak boleh menuntut stimulus berupa suara/bunyi, gerakan, video, benda fisik, ataupun modalitas lain di luar teks/kalimat dan gambar. Rumusan indikator juga tidak boleh memakai frasa penutup terbuka seperti "atau jenis unsur lainnya" pada daftar modalitas, dan tidak boleh menuntut modalitas yang tidak disebut KM induknya.

Format identitas indikator:

```text
IDR-{kode_mapel}-{fase}-K{kelas}-{kode_tp}-KM{nomor_km}-I{nomor_indikator}
```

Contoh:

```text
IDR-MTK-A-K1-B.1-KM01-I01
```

Indikator memiliki hubungan ketertelusuran:

```text
Indikator → KM → TP → CP → Mata Pelajaran
```

Setiap indikator memiliki empat jenis soal; jenis, fungsi, dan format identitasnya diuraikan pada bagian **3.7 Jenis Soal**.

#### Contoh ketertelusuran kompetensi dan soal

| Tingkat | Identitas | Isi |
|---|---|---|
| CP | `CP-MTK-A-1.1` | Elemen Bilangan: bilangan cacah, nilai tempat, operasi sampai 20, serta pecahan setengah dan seperempat. |
| ATP (id internal) | `ATP-MTK-A-K1` / `ATP-MTK-A-K2` | Menandai pengelompokan dan penempatan TP menurut kelas dalam satu alur Matematika Fase A; kedua ID dipertahankan sebagai kode internal. |
| TP | `TP-MTK-A-K1-B.1` | Membilang, mengenali banyak benda tanpa membilang satu per satu, dan membandingkan banyak benda. |
| KM | `KM-MTK-A-K1-B.1-01` | Menentukan banyak benda dalam suatu kumpulan dengan membilang satu per satu secara tepat. |
| Indikator | `IDR-MTK-A-K1-B.1-KM01-I01` | Menentukan banyak benda dalam satu kumpulan yang ditampilkan melalui gambar dengan membilang setiap benda tepat satu kali dan menyebutkan jumlah akhirnya secara benar. |
| Soal | `SOA-MTK-A-K1-B.1-KM01-I01-DIA-01` | Contoh soal Diagnostik pertama untuk indikator di atas. |

### 3.6 Kategori Kecakapan Berpikir

Setiap soal diberi satu kategori kecakapan berpikir berdasarkan tuntutan utama tugasnya. Kerangka kategori ini diadaptasi dari **Desain Pembelajaran PAKEM** (Paket Pelatihan 2, Program Managing Basic Education/MBE, USAID), yang membedakan pertanyaan dan tugas berdasarkan tuntutan berpikir murid.

> **Hubungan kategori:** Dalam penggunaan Bank Soal ini, ketiga kategori menggambarkan tuntutan berpikir yang bertahap: murid **mengambil informasi** (Kategori I), **mengolah atau menggunakan informasi** (Kategori II), lalu **menghasilkan sesuatu atau menyampaikan penilaian dengan alasan** (Kategori III). Kategori yang lebih tinggi dapat mencakup proses kategori sebelumnya. Tetapkan kategori berdasarkan tuntutan berpikir tertinggi yang diperlukan untuk memenuhi tugas. Kategori ini menunjukkan jenis tuntutan berpikir, bukan tingkat kesulitan soal.

| Kategori | Definisi |
|---|---|
| **I — Mencari informasi** | Murid mengenali, menyebutkan, atau memilih fakta, nama, lambang, atau informasi yang ditanyakan secara langsung. Tugas terutama menuntut pengambilan atau pengenalan informasi, tanpa mengharuskan murid mengolah hubungan, menerapkan prosedur, atau menarik kesimpulan. |
| **II — Memanfaatkan pengetahuan** | Murid mengolah informasi dalam tugas dengan menggunakan konsep, aturan, atau prosedur yang relevan. Tugas dapat meminta murid membandingkan atau mengelompokkan objek, menjelaskan hubungan, menafsirkan informasi, menarik kesimpulan, atau menyelesaikan masalah dengan sasaran yang jelas. |
| **III — Menciptakan sesuatu yang baru dan memberikan pendapat** | Murid menghasilkan atau menyusun representasi, jawaban, strategi, atau gagasan berdasarkan ketentuan tugas; **atau** menyampaikan penilaian atau pendapat beserta alasannya. Respons harus menunjukkan hasil susunan atau penalaran murid; sekadar mengenali atau memilih jawaban yang sudah disediakan tidak cukup untuk membuktikan tuntutan Kategori III. |

Setiap indikator memiliki 10 soal untuk masing-masing jenis soal—10 DIA, 10 PGT, 10 PYN, dan 10 CU—sehingga berjumlah 40 soal. Dalam setiap kelompok 10 soal untuk satu jenis, sebaran ketiga kategori kecakapan berpikir (I, II, dan III) bersifat fleksibel; tidak ada kuota tetap dan tidak semua kategori harus muncul. Kategori setiap soal ditetapkan berdasarkan tuntutan tugasnya dan tidak boleh menambah kompetensi di luar indikator.

**Pencatatan kategori dan metode:** setiap soal menyimpan satu nilai `kategori_kecakapan` (I, II, atau III) dan satu `metode_penilaian`. `config.json` mencatat kategori untuk setiap nomor soal pada setiap jenis soal; metode dasar indikator berlaku bagi Kategori I/II, sedangkan Kategori III beralih ke metode Orang tua. Jika kategori dalam satu kelompok bercampur, generator harus menghubungkan setiap kategori dengan tuntutan tugas yang sesuai; kategori tidak boleh ditempelkan terpisah dari isi tugas. Generator menyediakan varian respons Kategori III untuk semua tipe soal. Campuran Kategori I dan II hanya boleh digunakan jika tipe soal tersebut memiliki varian tugas khusus untuk keduanya. Sebaran tetap fleksibel dan tidak memiliki kuota wajib.

### 3.7 Jenis Soal

**Definisi soal:** Soal adalah satu pertanyaan atau tugas konkret yang dirancang untuk memunculkan bukti tentang kemampuan murid sesuai satu indikator tertentu. Setiap soal memiliki field `pertanyaan` yang berisi tugas untuk murid, menyajikan stimulus sesuai ketentuan indikator, meminta respons yang dapat dinilai dengan tepat satu metode penilaian, dan dilengkapi panduan orang tua. Isi pertanyaan/tugas harus terpisah dari panduan orang tua; panduan tidak mengulang pertanyaan/tugas. Pertanyaan atau tugas, stimulus, respons yang diharapkan, dan kriteria penilaian harus selaras dengan indikator tanpa menuntut kompetensi lain. Dalam Bank Soal ini, setiap indikator diwujudkan melalui empat jenis soal—Diagnostik, Penguatan, Pengayaan, dan Cek Ulang—masing-masing 10 soal; keempat jenis tersebut tetap mengukur indikator yang sama, tetapi memiliki fungsi pembelajaran yang berbeda.

**Pemeriksaan keselarasan soal:** Pada setiap soal, (1) stimulus menyajikan informasi, konteks, atau representasi yang digunakan murid untuk menunjukkan kemampuan dalam indikator; (2) pertanyaan atau tugas meminta tindakan atau hasil yang dirumuskan dalam indikator; dan (3) respons yang diharapkan serta kunci jawaban atau rubrik menilai bukti kemampuan berdasarkan kriteria indikator. Pada metode Otomatis, sistem mencocokkan pilihan murid dengan kunci; pada metode Orang tua, soal dinilai benar apabila seluruh kriteria rubrik terpenuhi. Panduan orang tua menjelaskan cara menyajikan stimulus, menyampaikan pertanyaan/tugas yang terpisah, serta mengamati atau menilai respons tanpa mengubah tuntutan tugas; panduan tidak mengulang tugas, memuat empat slot wajib sesuai bagian 1, dan ditutup kunci jawaban pada kalimat terakhir. Deskripsi gambar merinci isi visual secara konkret, selaras dengan indikator, stimulus, dan tugas; deskripsi itu tidak memuat tugas murid atau langkah panduan orang tua, dan tidak mengungkap jawaban melalui label atau penanda kecuali informasi tersebut memang bagian stimulus yang harus ditafsirkan. Jika disertakan pada PGT atau PYN, penjelasan konsep mendukung indikator yang sama dan tetap terpisah dari stimulus, pertanyaan/tugas, serta panduan orang tua. Seluruh komponen soal tidak boleh menuntut kemampuan tambahan di luar indikator.

Setiap indikator memiliki empat jenis soal, masing-masing sepuluh soal, sehingga total 40 soal per indikator. Jenis soal adalah dimensi fungsi pembelajaran yang terpisah dari kategori kecakapan berpikir — Diagnostik tidak otomatis Kategori I, dan Pengayaan tidak otomatis Kategori III.

Format identitas soal:

```text
SOA-{kode_mapel}-{fase}-K{kelas}-{kode_tp}-KM{nomor_km}-I{nomor_indikator}-{kode_jenis}-{nomor_soal}
```

Contoh:

```text
SOA-MTK-A-K1-B.1-KM01-I01-DIA-01
SOA-MTK-A-K1-B.1-KM01-I01-PGT-07
SOA-MTK-A-K1-B.1-KM01-I01-CU-10
```

Dengan `{kode_jenis}` = `DIA`, `PGT`, `PYN`, atau `CU`, dan `{nomor_soal}` = `01` sampai `10`. Setiap soal memiliki identitas unik yang tidak dapat diduplikasi karena seluruh rantai hierarki tercermin dalam id-nya.

| Jenis Soal | Kode | Fungsi |
|---|---|---|
| **Diagnostik** | DIA | Mengetahui kemampuan awal anak |
| **Penguatan** | PGT | Membantu anak memahami dan memperkuat kompetensi |
| **Pengayaan** | PYN | Memperluas serta memperdalam penguasaan kompetensi |
| **Cek Ulang** | CU | Mengukur hasil anak pada indikator setelah menempuh Penguatan atau Pengayaan melalui soal yang lebih kompleks; hasil dilaporkan sebagai persentase benar |

**Definisi operasional:**

- **Diagnostik (DIA)** — Soal yang dikerjakan anak tanpa penjelasan konsep sebelumnya. Bertujuan mengukur kemampuan awal anak pada indikator yang bersangkutan. Kompleksitas relatif seragam di antara kesepuluh soal. Hasil DIA menentukan lintasan berikutnya: 100% benar masuk PYN, kurang dari 100% masuk PGT.

- **Penguatan (PGT)** — Soal yang didahului komponen penjelasan konsep tersendiri yang disediakan sistem, terpisah dari panduan orang tua. Orang tua membacakan penjelasan konsep tersebut sebelum anak mengerjakan soal. Ditempuh apabila hasil DIA kurang dari 100%.

- **Pengayaan (PYN)** — Anak mengerjakan soal terlebih dahulu, kemudian menerima satu tugas penerapan yang disediakan sistem sebagai perluasan pemahaman, disimpan pada field `penerapan_nyata` (lihat bagian 1). Tugas itu dikerjakan anak bersama orang tua di luar sesi soal dan tidak dinilai. Ditempuh apabila hasil DIA 100% benar.

- **Cek Ulang (CU)** — Soal yang dikerjakan anak tanpa penjelasan konsep sebelumnya, seperti DIA. Bertujuan mengukur hasil anak pada indikator setelah menempuh PGT atau PYN. Kompleksitas lebih tinggi daripada DIA, sedangkan kategori kecakapan berpikir ditetapkan berdasarkan tuntutan tugas pada setiap soal. Cakupan indikator tetap sama di seluruh soal. Hasil CU dilaporkan apa adanya sebagai persentase jawaban benar; tidak ada ambang persentase atau label kategoris "tercapai/belum tercapai".

**Karakteristik isi soal per jenis:**

| Jenis | Struktur soal | Tanpa penjelasan sebelumnya | Kompleksitas |
|---|---|---|---|
| DIA | Pertanyaan atau tugas langsung | Ya | Seragam antar 10 soal |
| PGT | Penjelasan konsep → pertanyaan atau tugas | Tidak | Seragam antar 10 soal |
| PYN | Pertanyaan atau tugas → tugas penerapan nyata | Tidak | Seragam antar 10 soal |
| CU | Pertanyaan atau tugas langsung | Ya | Lebih tinggi dari DIA |

**Aturan anti-duplikasi:**

1. Setiap soal harus unik secara global — isi soal tidak boleh identik atau hampir identik dengan soal lain dalam kelompok yang sama, antar kelompok DIA/PGT/PYN/CU dalam satu indikator, maupun antar indikator yang berbeda.
2. Keunikan `id_soal` menjamin keunikan identitas, tetapi tidak menjamin keunikan isi. Keunikan isi wajib diverifikasi secara terpisah.
3. Variasi yang sah mencakup perbedaan angka, gambar, konteks cerita, urutan pilihan, atau objek yang digunakan — selama kemampuan yang diukur tetap sama sesuai indikator. Variasi ini terletak pada **stimulus** masing-masing soal, yang merupakan atribut soal (lihat bagian 1); jenis stimulusnya tetap sama di seluruh 40 soal karena ditentukan indikator.

**Rubrik ceklis:**

Rubrik ceklis adalah instrumen penilaian yang disediakan sistem berupa daftar kriteria keberhasilan yang dapat diamati pada respons anak. Kriteria diturunkan dari indikator dan tugas pada soal, serta tidak menambahkan kemampuan di luar indikator. Jumlah kriteria ceklis bersifat fleksibel dan disesuaikan dengan bukti kemampuan yang perlu dinilai pada soal; jumlahnya tidak harus sama antarsoal. Untuk setiap kriteria, orang tua menandai apakah respons anak memenuhi kriteria tersebut. Rubrik ceklis hanya digunakan pada soal dengan metode penilaian Orang tua; soal dengan metode Otomatis dinilai dengan mencocokkan pilihan anak dengan kunci jawaban. Satu soal dengan metode Orang tua dinilai benar hanya jika seluruh kriteria pada rubriknya terpenuhi; jika ada kriteria yang tidak terpenuhi, soal dinilai belum benar.

Karena satu kriteria yang tidak terpenuhi sudah membuat soal dinilai belum benar, **setiap butir rubrik menaikkan standar kelulusan soal**. Karena itu berlaku ketentuan berikut:

- **Setiap butir harus dapat dicentang.** Butir dinyatakan sebagai keadaan respons anak yang dapat diamati orang tua — *"Anak menyebut …"*, *"Anak melengkapi …"*. Kunci jawaban, contoh jawaban benar, atau keterangan bagi penyusun soal bukan kriteria dan tidak boleh menjadi butir rubrik. Kunci jawaban ditempatkan pada field `jawaban` dan pada kalimat penutup panduan orang tua.
- **Butir pertama menyatakan ulang jawaban yang diharapkan sebagai sesuatu yang dapat dicentang.** Dengan begitu rubrik, panduan orang tua, dan field `jawaban` tidak dapat saling menyimpang.
- **Butir generik dilarang.** Kriteria yang sama kata demi kata pada banyak soal berbeda — dan yang karenanya tidak menilai bukti kemampuan soal itu — tidak boleh dipakai. Khususnya, tuntutan agar anak menyebutkan dasar jawabannya tidak boleh ditambahkan sebagai butir rubrik secara otomatis, karena akan membuat anak yang jawabannya benar dinilai belum benar hanya karena tidak menjelaskan.
- **Miskonsepsi yang disebut pada slot 4 panduan orang tua tidak menjadi butir rubrik tersendiri.** Miskonsepsi adalah bekal orang tua untuk meluruskan, bukan kriteria tambahan yang harus dipenuhi anak.

**Laporan akhir:**

Laporan akhir adalah ringkasan hasil pengerjaan satu kelompok soal (10 soal) oleh anak. Laporan dihasilkan setelah seluruh 10 soal dalam satu jenis soal selesai dinilai. Isi laporan mencakup:

- Persentase jawaban benar (jumlah benar ÷ 10 × 100%)
- Jenis soal yang dikerjakan (DIA / PGT / PYN / CU)
- Untuk DIA: rekomendasi lintasan berikutnya (PYN jika 100%, PGT jika < 100%)
- Untuk CU: persentase jawaban benar disampaikan apa adanya, tanpa ambang atau label status ketercapaian indikator.

Untuk soal dengan metode penilaian orang tua, persentase dihitung berdasarkan hasil ceklis yang diinput orang tua ke sistem — satu soal dianggap benar apabila seluruh kriteria dalam rubrik ceklis dicentang.

**Lintasan pengerjaan:**

- DIA = 100% benar → PYN → CU → laporan sesi.
- DIA < 100% benar → PGT → CU → laporan sesi.

### 3.8 Kompleksitas Soal

**Definisi operasional:** Kompleksitas soal adalah tingkat kerumitan tuntutan kemampuan yang harus ditangani anak untuk menghasilkan bukti penguasaan sesuai indikator, berdasarkan karakteristik informasi, stimulus, hubungan, kondisi tugas dan proses yang diperlukan, tanpa menambahkan hambatan yang tidak relevan dengan kemampuan yang diukur.

Kompleksitas harus berasal dari kemampuan yang diperiksa, bukan dari cara penyusun mempersulit anak menjawab soal.

**Tiga istilah yang harus dibedakan:**

| Istilah | Pengertian | Pertanyaan panduan |
|---|---|---|
| **Kategori kecakapan berpikir** | Jenis pekerjaan berpikir yang dituntut indikator | Apa yang harus dilakukan anak dengan pengetahuannya? |
| **Kompleksitas soal** | Kerumitan tuntutan tugas dalam kategori dan indikator yang sama | Seberapa kompleks pekerjaan berpikir yang harus dilakukan? |
| **Kesulitan soal** | Tingkat kesukaran yang dialami anak ketika mengerjakan tugas | Seberapa sulit soal ini bagi anak? |

**Ketentuan kompleksitas per jenis soal:**

| Jenis soal | Ketentuan kompleksitas |
|---|---|
| DIA | Relatif seragam di antara 10 soal; bentuk tugas relatif langsung |
| PGT | Relatif seragam di antara 10 soal; membantu membangun dan memperkuat pemahaman |
| PYN | Relatif seragam di antara 10 soal; memperluas dan memperdalam pemahaman |
| CU | Relatif seragam di antara 10 soal; wajib lebih kompleks daripada DIA |

Ketentuan tambahan: tidak ada distribusi kesulitan bertahap dalam satu kelompok 10 soal. Kemampuan utama dan cakupan indikator tetap sama di seluruh 40 soal; kategori kecakapan berpikir ditetapkan untuk setiap soal dan dapat berbeda sesuai tuntutan tugasnya.

### 3.9 Awalan identitas dan jaminan keunikan global

Setiap tingkat memakai awalan tersendiri pada id-nya:

| Awalan | Tingkat | Contoh | Segmen sesudah awalan |
|---|---|---|---:|
| `CP-` | **C**apaian **P**embelajaran | `CP-MTK-A-1.1` | 3 |
| `ATP-` | **A**lur **T**ujuan **P**embelajaran | `ATP-MTK-A-K1` | 3 |
| `TP-` | **T**ujuan **P**embelajaran | `TP-MTK-A-K1-B.1` | 4 |
| `KM-` | **K**ompetensi **M**ikro | `KM-MTK-A-K1-B.1-01` | 5 |
| `IDR-` | In**d**ikato**r** | `IDR-MTK-A-K1-B.1-KM01-I01` | 6 |
| `SOA-` | **Soa**l | `SOA-MTK-A-K1-B.1-KM01-I01-DIA-01` | 8 |

Keenam jenis entitas pada bagian 2 memiliki format identitas internal. Posisi TP dalam satu alur ATP Fase A dinyatakan oleh atribut `urutan` 1–35, bukan identitas tersendiri. ID ATP bersegmen kelas (`ATP-MTK-A-K1` dan `ATP-MTK-A-K2`) dipertahankan sebagai penanda pengelompokan/penempatan internal; urutan fase yang berkesinambungan pada tabel 3.3 menyajikan satu ATP yang tuntas dalam satu fase.

Komponen lain: `{kode_mapel}` adalah kode mata pelajaran (`MTK` = Matematika); `{fase}` adalah kode fase (`A`, `B`, `C`); `{kelas}` ditulis `K1`–`K6`; `{kode_jenis}` adalah `DIA`, `PGT`, `PYN`, atau `CU`; `{nomor_soal}` adalah `01`–`10`; huruf pertama `{kode_tp}` menyatakan elemen CP induknya (lihat bagian 3.1).

**Jaminan: id pada keenam jenis entitas — termasuk id TP dan id ATP internal — wajib unik secara global** — bukan hanya di dalam satu mata pelajaran atau satu fase, melainkan di seluruh Bank Soal lintas mata pelajaran, fase, dan kelas.

Keunikan itu tidak bergantung pada daftar terpusat, melainkan pada bentuk id: setiap id adalah **jalur lengkap** menuruni hierarki.

```text
SOA-  MTK  -  A   -  K1   -  B.1  - KM01 -  I01   -  DIA  -  01
      mapel   fase   kelas    TP      KM   indikator  jenis   nomor
```

Dua entitas yang berbeda tidak mungkin menghasilkan jalur yang sama, selama setiap segmen unik di dalam lingkup induknya. Karena itu keunikan global terjaga dengan sendirinya ketika Bank Soal diperluas: mata pelajaran baru berbeda pada segmen pertama, fase baru pada segmen kedua, kelas baru pada segmen ketiga.

**Tiga syarat yang wajib dijaga** agar jaminan itu tidak runtuh:

1. **Kode mata pelajaran wajib unik dan berupa satu token tanpa tanda hubung.** Tanda hubung adalah pemisah segmen; kode seperti `SENI-BUDAYA` akan terbaca sebagai mapel `SENI` dengan fase `BUDAYA` dan merusak seluruh jalur. Gunakan bentuk seperti `SBD` atau `SENIBUDAYA`.
2. **`CP`, `ATP`, `TP`, `KM`, `IDR`, dan `SOA` adalah kata terpesan** dan tidak boleh dipakai sebagai kode mata pelajaran, agar awalan tingkat tidak pernah ambigu dengan kode mapel.
3. **Setiap kode wajib unik di dalam lingkup induknya:** kode TP unik dalam satu mapel + fase + kelas; `{nomor_km}` unik dalam satu TP; `{nomor_indikator}` unik dalam satu KM; `{nomor_soal}` unik dalam satu indikator + jenis soal.

Catatan tentang jumlah segmen: dengan enam tingkat, jumlah segmen **tidak lagi** membedakan semua tingkat — `CP-` dan `ATP-` sama-sama berisi tiga segmen (`MTK-A-1.1` dan `MTK-A-K1`), dan hanya dapat dibedakan dari bentuk segmen ketiganya. Karena itu **awalan tingkatlah yang menjadi pembeda jenis entitas**, bukan jumlah segmennya. Awalan wajib selalu disertakan pada setiap rujukan id.

## 4. Aturan ketertelusuran yang harus dipertahankan

1. Satu soal merujuk kepada satu indikator induk; kode jenis soal (DIA/PGT/PYN/CU) dan nomor soal (01–10) harus konsisten dengan indikatornya.
2. Satu indikator merujuk kepada satu KM induk.
3. Satu KM merujuk kepada satu TP induk.
4. Urutan TP kelas-kelas dalam satu fase harus dapat ditelusuri ke ATP fase yang menuntaskan CP; daftar kelas dan ID ATP berakhiran kelas dalam proyek ini adalah pengelompokan internal.
5. CP tetap berada pada tingkat fase dan mata pelajaran; CP tidak digandakan per kelas.
6. Kode CP internal tidak menggantikan rumusan CP resmi pemerintah.
7. Identitas fase, kelas, mata pelajaran, TP, dan CP harus konsisten di seluruh rantai.
8. Perubahan rumusan atau identitas kompetensi final tidak boleh dilakukan tanpa keputusan yang berwenang.
9. Id indikator dan id soal wajib unik secara global di seluruh Bank Soal, lintas mata pelajaran, fase, dan kelas (lihat bagian 3.9).
10. Kode mata pelajaran wajib berupa satu token tanpa tanda hubung, dan tidak boleh berupa `CP`, `ATP`, `TP`, `KM`, `IDR`, atau `SOA`.
11. Isi soal tidak boleh bergantung pada awalan id. Pengacakan parameter dipangkalkan pada jalur identitas tanpa awalan tingkat, sehingga perubahan skema awalan tidak mengubah isi soal.

## 5. Batas penggunaan berkas ini

Bagian utama dokumen ini menetapkan struktur dan ketertelusuran Bank Soal. Lampiran A–C mempertahankan rincian audit stimulus, spesifikasi gambar, dan keputusan arsitektur/desain dari dokumen yang digabung. Untuk produksi atau verifikasi, gunakan rumusan lengkap pada bagian verbatim beserta bukti persetujuan yang terkait.

## 6. Lampiran salinan verbatim

Blok berikut menyalin secara verbatim rumusan kerja KM dan indikator yang digunakan dalam Bank Soal; isinya tidak disederhanakan atau diparafrasekan. Salinan ini bukan penetapan resmi pemerintah. Revisi TP dan KM yang belum diratifikasi tetap berstatus menunggu ratifikasi sebagaimana dicatat pada bagian Status dan riwayat revisi. Tata letak blok dipisahkan menjadi bagian KM dan indikator agar mudah dibaca.

### 6.1 KM — rumusan kerja (salinan verbatim)

Setiap baris berisi `id_km`, `nomor_km`, `nama_km`, lalu `isi_km`.

```text
| `KM-MTK-A-K1-B.1-01` | `01` | Membilang benda | Menentukan banyak benda dalam suatu kumpulan dengan membilang satu per satu secara tepat. |
| `KM-MTK-A-K1-B.1-02` | `02` | Mengenali jumlah tanpa membilang | Menentukan banyak benda dalam kumpulan kecil secara langsung tanpa menghitung satu per satu (subitasi). |
| `KM-MTK-A-K1-B.1-03` | `03` | Membandingkan banyak benda | Membandingkan dua kumpulan benda dan menyatakan hubungan jumlahnya, yaitu sama banyak, lebih banyak, atau lebih sedikit. |
| `KM-MTK-A-K1-B.2-01` | `01` | Mengurutkan bilangan | Mengurutkan bilangan cacah sampai 20 secara maju (dari kecil ke besar) dan mundur (dari besar ke kecil). |
| `KM-MTK-A-K1-B.2-02` | `02` | Komposisi bilangan | Menyusun bilangan cacah sampai 20 dari bagian-bagian bilangan yang membentuknya. |
| `KM-MTK-A-K1-B.2-03` | `03` | Dekomposisi bilangan | Menguraikan bilangan cacah sampai 20 menjadi bagian-bagian bilangan yang membentuknya. |
| `KM-MTK-A-K1-B.2-04` | `04` | Menentukan nilai tempat | Mengidentifikasi nilai tempat puluhan dan satuan pada bilangan cacah sampai 20. |
| `KM-MTK-A-K1-B.3-01` | `01` | Membaca bilangan | Mengenali lambang bilangan cacah sampai 20 dan menyebutkan nama bilangannya secara tepat. |
| `KM-MTK-A-K1-B.3-02` | `02` | Menulis bilangan | Menuliskan lambang bilangan cacah sampai 20 berdasarkan nama bilangan yang diberikan. |
| `KM-MTK-A-K1-B.3-03` | `03` | Menghubungkan bilangan dengan banyak benda | Memadankan lambang bilangan cacah sampai 20 dengan banyak benda yang ditampilkan melalui korespondensi satu-satu. |
| `KM-MTK-A-K1-B.4-01` | `01` | Penjumlahan dengan menghitung semua benda | Menentukan hasil penjumlahan sampai 20 dengan menggabungkan dua kumpulan benda dan membilang seluruhnya. |
| `KM-MTK-A-K1-B.4-02` | `02` | Penjumlahan dengan menghitung lanjut | Menentukan hasil penjumlahan sampai 20 dengan memulai dari bilangan pertama dan menghitung maju sebanyak bilangan yang ditambahkan. |
| `KM-MTK-A-K1-B.4-03` | `03` | Penjumlahan dengan komposisi dan dekomposisi | Menentukan hasil penjumlahan sampai 20 dengan menyusun atau menguraikan bilangan menjadi bagian-bagian yang memudahkan penghitungan. |
| `KM-MTK-A-K1-B.5-01` | `01` | Pengurangan dengan mengambil benda | Menentukan hasil pengurangan bilangan cacah sampai 20 dengan mengambil sejumlah benda dari suatu kumpulan dan menghitung benda yang tersisa. |
| `KM-MTK-A-K1-B.5-02` | `02` | Pengurangan dengan menghitung mundur | Menentukan hasil pengurangan bilangan cacah sampai 20 dengan menghitung mundur dari bilangan awal sebanyak bilangan yang dikurangkan. |
| `KM-MTK-A-K1-B.5-03` | `03` | Pengurangan dengan komposisi dan dekomposisi | Menentukan hasil pengurangan bilangan cacah sampai 20 dengan menyusun atau menguraikan bilangan menjadi bagian-bagian yang memudahkan penghitungan. |
| `KM-MTK-A-K1-B.6-01` | `01` | Memecahkan soal cerita penjumlahan | Menyelesaikan soal cerita sederhana yang melibatkan penjumlahan bilangan cacah dengan hasil sampai 20 berdasarkan informasi dalam cerita. |
| `KM-MTK-A-K1-B.6-02` | `02` | Memecahkan soal cerita pengurangan | Menyelesaikan soal cerita sederhana yang melibatkan pengurangan bilangan cacah sampai 20 berdasarkan informasi dalam cerita. |
| `KM-MTK-A-K1-B.7-01` | `01` | Menuliskan kalimat matematika penjumlahan | Mengubah informasi dari soal cerita sederhana menjadi kalimat matematika penjumlahan dengan hasil sampai 20 dan tepat satu bilangan yang belum diketahui. |
| `KM-MTK-A-K1-B.7-02` | `02` | Menentukan bilangan yang belum diketahui pada penjumlahan | Menentukan nilai bilangan yang belum diketahui dalam kalimat matematika penjumlahan dua bilangan sampai 20 berdasarkan soal cerita sederhana. |
| `KM-MTK-A-K1-B.7-03` | `03` | Menuliskan kalimat matematika pengurangan | Mengubah informasi dari soal cerita sederhana menjadi kalimat matematika pengurangan dengan bilangan awal sampai 20 dan tepat satu bilangan yang belum diketahui. |
| `KM-MTK-A-K1-B.7-04` | `04` | Menentukan bilangan yang belum diketahui pada pengurangan | Menentukan nilai bilangan yang belum diketahui dalam kalimat matematika pengurangan dua bilangan sampai 20 berdasarkan soal cerita sederhana. |
| `KM-MTK-A-K1-B.8-01` | `01` | Menunjukkan setengah dari satu benda | Mengidentifikasi satu dari dua bagian sama besar pada sebuah benda yang dibagi menjadi dua bagian. |
| `KM-MTK-A-K1-B.8-02` | `02` | Menunjukkan setengah dari kumpulan benda | Mengidentifikasi satu dari dua kelompok sama banyak yang diperoleh dengan membagi suatu kumpulan benda. |
| `KM-MTK-A-K1-B.8-03` | `03` | Menunjukkan seperempat dari satu benda | Mengidentifikasi satu dari empat bagian sama besar yang terbentuk melalui pembagian sebuah benda menjadi dua bagian sama besar, kemudian masing-masing bagian dibagi dua kembali. |
| `KM-MTK-A-K1-B.8-04` | `04` | Menunjukkan seperempat dari kumpulan benda | Mengidentifikasi satu dari empat kelompok sama banyak yang terbentuk melalui pembagian kumpulan benda menjadi dua kelompok sama banyak, kemudian setiap kelompok dibagi dua kembali. |
| `KM-MTK-A-K1-A.3-01` | `01` | Mengurutkan benda berdasarkan pola | Menyusun urutan benda berdasarkan pola visual sederhana yang telah ditentukan atau dicontohkan. |
| `KM-MTK-A-K1-A.3-02` | `02` | Mengelompokkan benda berdasarkan pola | Mengelompokkan benda berdasarkan kesamaan ciri atau keteraturan pola visual sederhana yang ditampilkan. |
| `KM-MTK-A-K1-A.3-03` | `03` | Menjelaskan pola benda | Mengidentifikasi dan menjelaskan aturan atau keteraturan pola pada urutan maupun kelompok benda menggunakan bahasa sederhana. |
| `KM-MTK-A-K1-A.1-01` | `01` | Memahami makna tanda sama dengan | Menjelaskan bahwa simbol `=` menunjukkan kedua sisi memiliki nilai yang sama berdasarkan diagram atau gambar. |
| `KM-MTK-A-K1-A.1-02` | `02` | Menjelaskan kesetaraan dalam penjumlahan | Menjelaskan kesamaan nilai kedua sisi pada berbagai bentuk kalimat matematika penjumlahan bilangan cacah sampai 20 menggunakan diagram atau gambar. |
| `KM-MTK-A-K1-A.1-03` | `03` | Menjelaskan kesetaraan dalam pengurangan | Menjelaskan kesamaan nilai kedua sisi pada berbagai bentuk kalimat matematika pengurangan bilangan cacah sampai 20 menggunakan diagram atau gambar. |
| `KM-MTK-A-K1-G.1-01` | `01` | Mengidentifikasi bangun datar | Mengenali dan membedakan bentuk segitiga, persegi, persegi panjang, dan lingkaran berdasarkan gambar yang ditampilkan. |
| `KM-MTK-A-K1-G.1-02` | `02` | Menyebutkan nama bangun datar | Menentukan dan menyebutkan nama bangun datar yang sesuai dengan bentuk benda di lingkungan sekitar yang ditampilkan melalui gambar. |
| `KM-MTK-A-K1-G.1-03` | `03` | Mendeskripsikan ciri bangun datar | Menjelaskan ciri sederhana segitiga, persegi, persegi panjang, dan lingkaran berdasarkan bentuk, sisi, atau sudut yang dapat diamati. |
| `KM-MTK-A-K1-P.1-01` | `01` | Membandingkan panjang secara langsung | Menentukan hubungan panjang atau tinggi antara dua benda yang ditampilkan berdampingan dengan menggunakan istilah lebih panjang, lebih pendek, lebih tinggi, atau sama panjang. |
| `KM-MTK-A-K1-P.1-02` | `02` | Membandingkan panjang secara tidak langsung | Menentukan hubungan panjang atau tinggi antara dua benda berdasarkan perbandingan masing-masing terhadap acuan yang sama, menggunakan istilah lebih panjang, lebih pendek, lebih tinggi, atau sama panjang. |
| `KM-MTK-A-K1-P.2-01` | `01` | Mengukur panjang dengan satuan tidak baku | Menentukan cara mengukur panjang benda menggunakan satuan tidak baku yang berukuran sama, disusun berurutan dari ujung ke ujung tanpa celah atau tumpang tindih, berdasarkan gambar yang ditampilkan. |
| `KM-MTK-A-K1-P.2-02` | `02` | Menentukan hasil pengukuran panjang | Menentukan panjang benda dengan menghitung banyaknya satuan tidak baku yang digunakan pada gambar pengukuran, kemudian menyatakan hasilnya sesuai satuan yang digunakan. |
| `KM-MTK-A-K1-P.3-01` | `01` | Membandingkan berat secara langsung | Menentukan hubungan berat antara dua benda berdasarkan hasil perbandingan langsung yang ditampilkan melalui gambar neraca atau representasi visual lainnya, menggunakan istilah lebih berat, lebih ringan, atau sama berat. |
| `KM-MTK-A-K1-P.3-02` | `02` | Membandingkan berat secara tidak langsung | Menentukan hubungan berat antara dua benda berdasarkan informasi perbandingan masing-masing benda terhadap benda acuan yang sama, menggunakan istilah lebih berat, lebih ringan, atau sama berat. |
| `KM-MTK-A-K2-B.2-01` | `01` | Membaca bilangan | Mengenali lambang bilangan cacah sampai 100 dan menyebutkan nama bilangan yang sesuai dengan lambang tersebut secara tepat. |
| `KM-MTK-A-K2-B.2-02` | `02` | Menulis bilangan | Menyatakan bilangan cacah sampai 100 secara tertulis dalam bentuk lambang bilangan atau nama bilangan yang sesuai dengan informasi bilangan yang diberikan. |
| `KM-MTK-A-K2-B.3-01` | `01` | Komposisi bilangan | Menyusun bilangan cacah sampai 100 dari bagian-bagian bilangan yang membentuknya secara tepat. |
| `KM-MTK-A-K2-B.3-02` | `02` | Dekomposisi bilangan | Menguraikan bilangan cacah sampai 100 menjadi bagian-bagian bilangan yang membentuknya tanpa mengubah nilai bilangan keseluruhan. |
| `KM-MTK-A-K2-B.3-03` | `03` | Menentukan nilai tempat | Mengidentifikasi nilai tempat setiap angka dalam bilangan cacah sampai 100 dan menentukan nilai yang diwakili angka tersebut berdasarkan posisinya secara tepat. |
| `KM-MTK-A-K2-B.10-01` | `01` | Perbandingan bilangan cacah | Menentukan hubungan antara dua bilangan cacah sampai 100 sebagai lebih besar, lebih kecil, atau sama. |
| `KM-MTK-A-K2-B.10-02` | `02` | Pengurutan bilangan cacah | Mengurutkan bilangan cacah sampai 100 dari yang terkecil ke terbesar atau dari yang terbesar ke terkecil. |
| `KM-MTK-A-K2-B.4-01` | `01` | Menentukan hasil penjumlahan | Menentukan hasil penjumlahan dua bilangan cacah dengan hasil sampai 20 yang disajikan dalam kalimat matematika menggunakan simbol penjumlahan dan sama dengan secara tepat. |
| `KM-MTK-A-K2-B.4-02` | `02` | Menentukan bilangan yang belum diketahui pada penjumlahan | Menentukan nilai salah satu bilangan cacah yang belum diketahui dalam kalimat matematika penjumlahan dua bilangan dengan hasil sampai 20 berdasarkan hubungan antara bilangan yang diketahui sehingga kalimat matematika tersebut bernilai benar. |
| `KM-MTK-A-K2-B.5-01` | `01` | Menentukan hasil pengurangan | Menentukan hasil pengurangan dua bilangan cacah dengan bilangan awal sampai 20 yang disajikan dalam kalimat matematika menggunakan simbol pengurangan dan sama dengan secara tepat. |
| `KM-MTK-A-K2-B.5-02` | `02` | Menentukan bilangan yang belum diketahui pada pengurangan | Menentukan nilai salah satu bilangan cacah yang belum diketahui pada posisi bilangan awal atau pengurang dalam kalimat matematika pengurangan dengan bilangan awal sampai 20 berdasarkan hubungan antara bilangan yang diketahui sehingga kalimat matematika tersebut bernilai benar. |
| `KM-MTK-A-K2-B.5-03` | `03` | Menghubungkan pengurangan dengan penjumlahan | Menunjukkan hubungan antara operasi pengurangan dan penjumlahan bilangan cacah sampai 20 sebagai operasi yang saling berkebalikan dengan menghubungkan kalimat matematika pengurangan dan penjumlahan yang bersesuaian secara tepat. |
| `KM-MTK-A-K2-B.6-01` | `01` | Menyelesaikan masalah rutin | Menyelesaikan masalah rutin yang melibatkan penjumlahan dan pengurangan bilangan cacah sampai 20 dengan menerapkan strategi penyelesaian yang telah dikenal sesuai informasi dan hubungan matematika dalam masalah secara tepat. |
| `KM-MTK-A-K2-B.6-02` | `02` | Menyelesaikan masalah nonrutin | Menyelesaikan masalah nonrutin yang melibatkan penjumlahan dan pengurangan bilangan cacah sampai 20 dengan menemukan atau menyesuaikan strategi penyelesaian berdasarkan informasi dan hubungan matematika dalam masalah sehingga diperoleh penyelesaian yang tepat. |
| `KM-MTK-A-K2-B.9-01` | `01` | Menyatakan pecahan melalui gambar | Menyatakan pecahan setengah dan seperempat melalui berbagai representasi gambar satu benda yang dibagi menjadi bagian-bagian sama besar atau kumpulan benda yang dibagi menjadi kelompok-kelompok sama banyak secara tepat. |
| `KM-MTK-A-K2-B.9-02` | `02` | Menuliskan simbol pecahan | Menuliskan simbol pecahan setengah dan seperempat, yaitu ½ dan ¼, secara tepat berdasarkan nama pecahan atau representasi gambar yang diberikan. |
| `KM-MTK-A-K2-B.8-01` | `01` | Menerapkan pecahan pada satu benda utuh | Menyelesaikan masalah sehari-hari yang melibatkan konsep setengah dan seperempat dari satu benda utuh berdasarkan hubungan antara keseluruhan dan bagian-bagian yang sama besar secara tepat. |
| `KM-MTK-A-K2-B.8-02` | `02` | Menerapkan pecahan pada kumpulan benda | Menyelesaikan masalah sehari-hari yang melibatkan konsep setengah dan seperempat dari suatu kumpulan benda berdasarkan hubungan antara jumlah seluruh benda dan kelompok-kelompok yang sama banyak secara tepat. |
| `KM-MTK-A-K2-A.3-01` | `01` | Menyalin pola nonbilangan | Menyalin pola nonbilangan sederhana berupa gambar atau warna dengan menghasilkan kembali urutan unsur pola sesuai contoh yang diberikan secara tepat. |
| `KM-MTK-A-K2-A.3-02` | `02` | Melanjutkan pola nonbilangan | Melanjutkan pola nonbilangan sederhana berupa gambar atau warna dengan menentukan unsur berikutnya berdasarkan keteraturan pola yang diberikan secara tepat. |
| `KM-MTK-A-K2-A.3-03` | `03` | Membuat pola nonbilangan | Membuat pola nonbilangan sederhana menggunakan gambar atau warna dengan menentukan dan menerapkan aturan keteraturan pola secara konsisten. |
| `KM-MTK-A-K2-A.4-01` | `01` | Mendeskripsikan pola berdasarkan atribut benda | Mendeskripsikan aturan keteraturan pola nonbilangan sederhana berdasarkan atribut warna, bentuk, ukuran, atau kombinasi atribut tersebut pada benda menggunakan bahasa atau representasi sederhana secara tepat. |
| `KM-MTK-A-K2-A.4-02` | `02` | Melanjutkan pola berdasarkan atribut benda | Melanjutkan pola nonbilangan sederhana pada benda dengan menerapkan dan menunjukkan kesesuaian unsur berikutnya terhadap aturan keteraturan atribut warna, bentuk, ukuran, atau kombinasi atribut tersebut secara tepat. |
| `KM-MTK-A-K2-G.2-01` | `01` | Mengidentifikasi bangun datar berdasarkan sifatnya | Mengidentifikasi dan membedakan bangun datar sederhana yang mencakup segitiga, segiempat, segi banyak sederhana, dan lingkaran berdasarkan ciri atau sifat geometris yang dimilikinya secara tepat meskipun disajikan dalam variasi ukuran, warna, bentuk, atau orientasi. |
| `KM-MTK-A-K2-G.2-02` | `02` | Mendeskripsikan ciri atau sifat bangun datar | Mendeskripsikan ciri atau sifat geometris bangun datar sederhana yang mencakup segitiga, segiempat, segi banyak sederhana, dan lingkaran berdasarkan bentuk batas, sisi, titik sudut, atau hubungan panjang sisinya menggunakan bahasa atau representasi sederhana secara tepat. |
| `KM-MTK-A-K2-G.2-03` | `03` | Mengelompokkan bangun datar berdasarkan sifatnya | Mengelompokkan berbagai bangun datar sederhana yang mencakup segitiga, segiempat, segi banyak sederhana, dan lingkaran berdasarkan persamaan atau perbedaan ciri atau sifat geometrisnya dengan menerapkan kriteria pengelompokan secara tepat dan konsisten. |
| `KM-MTK-A-K2-G.3-01` | `01` | Komposisi bangun datar | Menyusun dan menggabungkan beberapa bangun datar sederhana berdasarkan kesesuaian bentuk dan posisi bangun pembentuknya sehingga menghasilkan bangun datar lain secara tepat. |
| `KM-MTK-A-K2-G.3-02` | `02` | Dekomposisi bangun datar | Menguraikan suatu bangun datar sederhana menjadi beberapa bangun datar pembentuknya secara tepat sehingga seluruh bagian hasil penguraian dapat disusun kembali menjadi bangun semula. |
| `KM-MTK-A-K2-G.4-01` | `01` | Mengidentifikasi bangun ruang | Mengenali dan membedakan bentuk kubus, balok, kerucut, dan bola berdasarkan representasi bangun ruang atau bentuk benda di lingkungan sekitar yang ditampilkan secara tepat. |
| `KM-MTK-A-K2-G.4-02` | `02` | Menyebutkan nama bangun ruang | Menentukan dan menyebutkan nama bangun ruang kubus, balok, kerucut, atau bola yang sesuai dengan representasi bangun ruang maupun bentuk benda di lingkungan sekitar yang ditampilkan secara tepat. |
| `KM-MTK-A-K2-G.4-03` | `03` | Mendeskripsikan ciri bangun ruang | Mendeskripsikan ciri sederhana kubus, balok, kerucut, dan bola berdasarkan bentuk keseluruhan, bentuk permukaan, serta keberadaan titik sudut atau titik puncak yang dapat diamati pada representasi bangun ruang atau benda di lingkungan sekitar secara tepat. |
| `KM-MTK-A-K2-G.5-01` | `01` | Mengidentifikasi bangun ruang berdasarkan sifatnya | Mengidentifikasi bangun ruang kubus, balok, kerucut, dan bola berdasarkan kesesuaian ciri atau sifat geometris berupa bentuk dan jumlah sisi, rusuk, titik sudut, atau titik puncak yang diketahui secara tepat. |
| `KM-MTK-A-K2-G.5-02` | `02` | Mendeskripsikan sifat geometris bangun ruang | Mendeskripsikan sifat geometris kubus, balok, kerucut, dan bola berdasarkan bentuk, jumlah, serta keberadaan sisi, rusuk, titik sudut, atau titik puncak menggunakan bahasa atau representasi sederhana secara tepat. |
| `KM-MTK-A-K2-G.5-03` | `03` | Mengklasifikasikan bangun ruang berdasarkan sifatnya | Mengklasifikasikan berbagai bangun ruang kubus, balok, kerucut, dan bola berdasarkan persamaan atau perbedaan ciri atau sifat geometrisnya dengan menerapkan kriteria pengelompokan secara tepat dan konsisten. |
| `KM-MTK-A-K2-G.6-01` | `01` | Menjelaskan posisi relatif objek | Menjelaskan posisi suatu objek terhadap objek lainnya sebagai acuan menggunakan hubungan posisi sebelah kanan, kiri, depan, belakang, atas, atau bawah berdasarkan sudut pandang yang jelas secara tepat. |
| `KM-MTK-A-K2-P.4-01` | `01` | Membandingkan durasi waktu | Membandingkan durasi waktu antara dua atau lebih kejadian atau aktivitas berdasarkan pengamatan, representasi, atau informasi lama berlangsungnya kejadian atau aktivitas tersebut menggunakan hubungan lebih lama, lebih singkat, atau sama lama secara tepat. |
| `KM-MTK-A-K2-P.5-01` | `01` | Pengukuran berat dengan satuan tidak baku | Menentukan hasil pengukuran berat benda menggunakan satuan tidak baku. |
| `KM-MTK-A-K2-P.5-02` | `02` | Estimasi panjang benda | Mengestimasi panjang benda menggunakan satuan tidak baku. |
| `KM-MTK-A-K2-P.5-03` | `03` | Estimasi berat benda | Mengestimasi berat benda menggunakan satuan tidak baku. |
| `KM-MTK-A-K2-G.7-01` | `01` | Menggunakan petunjuk perpindahan menuju lokasi tujuan | Mengikuti petunjuk arah, jarak sederhana, atau jumlah langkah dari titik awal yang ditandai untuk menentukan rute perpindahan atau lokasi akhir sederhana berdasarkan gambar atau denah, tanpa membaca koordinat baris-kolom atau membandingkan rute. |
| `KM-MTK-A-K2-D.1-01` | `01` | Membandingkan dan mengurutkan data berdasarkan banyak benda | Membandingkan jumlah anggota antarkategori, kemudian mengurutkan data beberapa kategori benda berdasarkan jumlah anggota setiap kategori dari yang paling sedikit ke yang paling banyak secara tepat dengan mempertahankan kesesuaian antara kategori dan jumlah bendanya. |
| `KM-MTK-A-K2-D.2-01` | `01` | Menyortir dan mengelompokkan data menjadi paling banyak empat kategori | Menyortir dan mengelompokkan data dari kumpulan benda yang disajikan secara acak menjadi paling banyak empat kategori berdasarkan atribut warna, ukuran, bentuk, sifat, atau kriteria lainnya dengan menerapkan kriteria pengelompokan secara tepat dan konsisten. |
| `KM-MTK-A-K2-D.3-01` | `01` | Penyajian data dengan turus | Menyajikan data dari banyak benda ke dalam turus untuk paling banyak empat kategori. |
| `KM-MTK-A-K2-D.3-02` | `02` | Penyajian data dengan piktogram | Menyajikan data dari banyak benda ke dalam piktogram untuk paling banyak empat kategori. |
```

### 6.2 Indikator — `id_indikator` dan `nama_indikator`

Setiap baris berisi `id_indikator`, tab, lalu `nama_indikator`. Kategori kecakapan berpikir dicatat pada masing-masing soal, bukan pada baris indikator (lihat bagian 3.6).

```text
IDR-MTK-A-K1-B.1-KM01-I01	Menentukan banyak benda dalam satu kumpulan yang ditampilkan melalui gambar dengan membilang setiap benda tepat satu kali dan menyebutkan jumlah akhirnya secara benar.
IDR-MTK-A-K1-B.1-KM02-I01	Menentukan banyak benda dalam satu kumpulan kecil yang ditampilkan melalui gambar secara langsung tanpa menghitung benda satu per satu, serta menyatakan jumlahnya dengan tepat.
IDR-MTK-A-K1-B.1-KM03-I01	Membandingkan banyak benda dalam dua kumpulan yang ditampilkan melalui gambar, kemudian menentukan dan menyatakan hubungan jumlah kedua kumpulan secara tepat menggunakan istilah sama banyak, lebih banyak, atau lebih sedikit.
IDR-MTK-A-K1-B.2-KM01-I01	Mengurutkan sejumlah bilangan cacah sampai 20 yang disajikan secara acak menjadi urutan dari bilangan terkecil ke terbesar atau dari bilangan terbesar ke terkecil secara tepat.
IDR-MTK-A-K1-B.2-KM02-I01	Menentukan bilangan cacah sampai 20 yang terbentuk dari penggabungan bagian-bagian bilangan yang disajikan melalui gambar atau lambang bilangan, kemudian menyatakan bilangan keseluruhannya secara tepat.
IDR-MTK-A-K1-B.2-KM03-I01	Menguraikan bilangan cacah sampai 20 yang disajikan melalui gambar atau lambang bilangan menjadi bagian-bagian bilangan yang membentuknya, kemudian menyatakan hasil penguraian secara tepat.
IDR-MTK-A-K1-B.2-KM04-I01	Mengidentifikasi angka pada tempat puluhan dan satuan dalam bilangan cacah sampai 20 yang disajikan melalui lambang bilangan atau gambar, kemudian menentukan nilai yang diwakili setiap angka berdasarkan posisi tempatnya secara tepat.
IDR-MTK-A-K1-B.3-KM01-I01	Mengenali lambang bilangan cacah sampai 20 yang disajikan secara tertulis, kemudian menyebutkan nama bilangan yang sesuai dengan lambang tersebut secara tepat.
IDR-MTK-A-K1-B.3-KM02-I01	Menuliskan lambang bilangan cacah sampai 20 yang sesuai dengan nama bilangan yang diberikan melalui sistem secara tepat.
IDR-MTK-A-K1-B.3-KM03-I01	Memadankan lambang bilangan cacah sampai 20 dengan kumpulan benda yang ditampilkan melalui gambar berdasarkan korespondensi satu-satu, kemudian menentukan kecocokan antara lambang bilangan dan banyak benda secara tepat.
IDR-MTK-A-K1-B.4-KM01-I01	Menentukan hasil penjumlahan dua bilangan cacah dengan hasil sampai 20 melalui penggabungan dua kumpulan benda yang ditampilkan dalam gambar, kemudian membilang seluruh benda satu per satu dan menyatakan jumlah akhirnya secara tepat.
IDR-MTK-A-K1-B.4-KM02-I01	Menentukan hasil penjumlahan dua bilangan cacah dengan hasil sampai 20 melalui strategi menghitung lanjut, yaitu memulai dari bilangan pertama kemudian menghitung maju sebanyak bilangan kedua yang ditambahkan, serta menyatakan hasil akhirnya secara tepat.
IDR-MTK-A-K1-B.4-KM03-I01	Menentukan hasil penjumlahan dua bilangan cacah dengan hasil sampai 20 melalui strategi komposisi atau dekomposisi, yaitu menyusun atau menguraikan bilangan menjadi bagian-bagian yang memudahkan penghitungan, kemudian menyatakan hasil penjumlahan secara tepat.
IDR-MTK-A-K1-B.5-KM01-I01	Menentukan hasil pengurangan bilangan cacah sampai 20 melalui representasi gambar suatu kumpulan benda, dengan mengidentifikasi sejumlah benda yang diambil dari kumpulan tersebut, kemudian membilang benda yang tersisa satu per satu dan menyatakan hasil pengurangan secara tepat.
IDR-MTK-A-K1-B.5-KM02-I01	Menentukan hasil pengurangan dua bilangan cacah dengan bilangan awal sampai 20 melalui strategi menghitung mundur, yaitu memulai dari bilangan awal kemudian menghitung mundur sebanyak bilangan yang dikurangkan, serta menyatakan hasil pengurangan secara tepat.
IDR-MTK-A-K1-B.5-KM03-I01	Menentukan hasil pengurangan dua bilangan cacah dengan bilangan awal sampai 20 melalui strategi komposisi atau dekomposisi, yaitu menyusun atau menguraikan bilangan menjadi bagian-bagian yang memudahkan penghitungan, kemudian menyatakan hasil pengurangan secara tepat.
IDR-MTK-A-K1-B.6-KM01-I01	Menyelesaikan soal cerita sederhana yang melibatkan penjumlahan dua bilangan cacah dengan hasil sampai 20, dengan mengidentifikasi informasi yang diperlukan dalam cerita, menentukan operasi penjumlahan yang sesuai, kemudian menyatakan hasil penyelesaian secara tepat berdasarkan pertanyaan dalam cerita.
IDR-MTK-A-K1-B.6-KM02-I01	Menyelesaikan soal cerita sederhana yang melibatkan pengurangan dua bilangan cacah dengan bilangan awal sampai 20, dengan mengidentifikasi informasi yang diperlukan dalam cerita, menentukan operasi pengurangan yang sesuai, kemudian menyatakan hasil penyelesaian secara tepat berdasarkan pertanyaan dalam cerita.
IDR-MTK-A-K1-B.7-KM01-I01	Menuliskan kalimat matematika penjumlahan berdasarkan soal cerita sederhana dengan hasil sampai 20 dan tepat satu bilangan yang belum diketahui, dengan menempatkan bilangan yang diketahui, tanda tambah, tanda sama dengan, dan penanda bilangan yang belum diketahui secara tepat sesuai hubungan penjumlahan dalam cerita.
IDR-MTK-A-K1-B.7-KM02-I01	Menentukan nilai bilangan cacah yang belum diketahui dalam kalimat matematika penjumlahan dua bilangan dengan hasil sampai 20 berdasarkan soal cerita sederhana, baik pada posisi bilangan awal, bilangan penambah, maupun hasil penjumlahan, dengan menggunakan hubungan antara bilangan yang diketahui sehingga kalimat matematika tersebut bernilai benar.
IDR-MTK-A-K1-B.7-KM03-I01	Menuliskan kalimat matematika pengurangan berdasarkan soal cerita sederhana dengan bilangan awal sampai 20 dan tepat satu bilangan yang belum diketahui, dengan menempatkan bilangan yang diketahui, tanda kurang, tanda sama dengan, dan penanda bilangan yang belum diketahui secara tepat sesuai hubungan pengurangan dalam cerita.
IDR-MTK-A-K1-B.7-KM04-I01	Menentukan nilai bilangan cacah yang belum diketahui dalam kalimat matematika pengurangan dua bilangan dengan bilangan awal sampai 20 berdasarkan soal cerita sederhana, baik pada posisi bilangan awal, bilangan pengurang, maupun hasil pengurangan, dengan menggunakan hubungan antara bilangan yang diketahui sehingga kalimat matematika tersebut bernilai benar.
IDR-MTK-A-K1-B.8-KM01-I01	Mengidentifikasi dan menunjukkan satu bagian yang merupakan setengah dari sebuah benda utuh berdasarkan pembagian benda tersebut menjadi dua bagian sama besar, dengan membedakannya dari pembagian menjadi dua bagian yang tidak sama besar.
IDR-MTK-A-K1-B.8-KM02-I01	Mengidentifikasi dan menunjukkan satu kelompok yang merupakan setengah dari suatu kumpulan benda berdasarkan pembagian seluruh benda dalam kumpulan tersebut menjadi dua kelompok sama banyak, dengan membedakannya dari pengelompokan menjadi dua kelompok yang tidak sama banyak.
IDR-MTK-A-K1-B.8-KM03-I01	Mengidentifikasi dan menunjukkan satu bagian yang merupakan seperempat dari sebuah benda utuh berdasarkan pembagian benda tersebut menjadi dua bagian sama besar, kemudian masing-masing bagian dibagi dua sama besar kembali sehingga terbentuk empat bagian sama besar, dengan membedakannya dari pembagian menjadi empat bagian yang tidak sama besar.
IDR-MTK-A-K1-B.8-KM04-I01	Mengidentifikasi dan menunjukkan satu kelompok yang merupakan seperempat dari suatu kumpulan benda berdasarkan pembagian seluruh benda dalam kumpulan tersebut menjadi dua kelompok sama banyak, kemudian setiap kelompok dibagi dua sama banyak kembali sehingga terbentuk empat kelompok sama banyak, dengan membedakannya dari pengelompokan menjadi empat kelompok yang tidak sama banyak.
IDR-MTK-A-K1-A.3-KM01-I01	Menyusun urutan benda atau gambar benda berdasarkan pola visual sederhana yang telah ditentukan atau dicontohkan, dengan menempatkan setiap benda pada posisi yang sesuai dengan keteraturan pola tersebut.
IDR-MTK-A-K1-A.3-KM02-I01	Mengelompokkan benda atau gambar benda berdasarkan kesamaan ciri atau keteraturan pola visual sederhana yang ditampilkan, dengan menempatkan setiap benda atau gambar benda pada kelompok yang sesuai dengan dasar pengelompokan tersebut.
IDR-MTK-A-K1-A.3-KM03-I01	Mengidentifikasi dan menjelaskan aturan atau keteraturan pola visual sederhana pada urutan maupun kelompok benda atau gambar benda yang ditampilkan, dengan menyampaikan menggunakan bahasa sederhana keteraturan yang mendasari urutan atau pengelompokan tersebut.
IDR-MTK-A-K1-A.1-KM01-I01	Mengidentifikasi kesamaan nilai kedua sisi berdasarkan diagram atau gambar dan menjelaskan menggunakan bahasa sederhana bahwa simbol sama dengan (=) menunjukkan kedua sisi memiliki nilai yang sama, dengan membedakannya dari keadaan ketika nilai kedua sisi tidak sama.
IDR-MTK-A-K1-A.1-KM02-I01	Mengidentifikasi dan menjelaskan menggunakan bahasa sederhana kesamaan nilai kedua sisi pada berbagai bentuk kalimat matematika penjumlahan bilangan cacah sampai 20 berdasarkan diagram atau gambar, dengan menunjukkan bahwa simbol sama dengan (=) tepat digunakan apabila kedua sisi memiliki nilai yang sama dan tidak tepat digunakan apabila nilai kedua sisi berbeda.
IDR-MTK-A-K1-A.1-KM03-I01	Mengidentifikasi dan menjelaskan menggunakan bahasa sederhana kesamaan nilai kedua sisi pada berbagai bentuk kalimat matematika pengurangan bilangan cacah sampai 20 berdasarkan diagram atau gambar, dengan menunjukkan bahwa simbol sama dengan (=) tepat digunakan apabila kedua sisi memiliki nilai yang sama dan tidak tepat digunakan apabila nilai kedua sisi berbeda.
IDR-MTK-A-K1-G.1-KM01-I01	Mengenali dan membedakan bentuk segitiga, persegi, persegi panjang, dan lingkaran berdasarkan gambar yang ditampilkan, dengan menunjukkan bentuk bangun datar yang sesuai meskipun terdapat variasi warna, ukuran, posisi, atau arah hadap gambar.
IDR-MTK-A-K1-G.1-KM02-I01	Menentukan dan menyebutkan secara mandiri nama bangun datar berupa segitiga, persegi, persegi panjang, atau lingkaran yang sesuai dengan bentuk benda atau bagian benda di lingkungan sekitar berdasarkan gambar yang ditampilkan.
IDR-MTK-A-K1-G.1-KM03-I01	Menjelaskan menggunakan bahasa sederhana ciri segitiga, persegi, persegi panjang, dan lingkaran berdasarkan gambar yang ditampilkan, dengan mendeskripsikan secara tepat bentuk, jumlah atau karakteristik sisi, maupun jumlah atau karakteristik sudut yang dapat diamati sesuai dengan ciri yang ditanyakan.
IDR-MTK-A-K1-P.1-KM01-I01	Menentukan dan menyatakan secara tepat hubungan panjang atau tinggi antara dua benda yang ditampilkan berdampingan melalui gambar berdasarkan perbandingan langsung, dengan menggunakan istilah lebih panjang, lebih pendek, lebih tinggi, atau sama panjang sesuai dengan hasil perbandingan.
IDR-MTK-A-K1-P.1-KM02-I01	Menentukan dan menyatakan secara tepat hubungan panjang atau tinggi antara dua benda berdasarkan hasil perbandingan masing-masing terhadap acuan yang sama melalui gambar yang ditampilkan, dengan menggunakan istilah lebih panjang, lebih pendek, lebih tinggi, atau sama panjang sesuai dengan kesimpulan perbandingan.
IDR-MTK-A-K1-P.2-KM01-I01	Menentukan secara tepat cara mengukur panjang benda berdasarkan gambar yang ditampilkan, dengan menggunakan satuan tidak baku yang berukuran sama dan disusun secara berurutan dari ujung ke ujung benda tanpa celah atau tumpang tindih.
IDR-MTK-A-K1-P.2-KM02-I01	Menentukan secara tepat panjang benda berdasarkan gambar pengukuran yang ditampilkan dengan menghitung banyaknya satuan tidak baku yang digunakan, kemudian menyatakan hasil pengukuran berupa bilangan dan satuan tidak baku yang sesuai.
IDR-MTK-A-K1-P.3-KM01-I01	Menentukan dan menyatakan secara tepat hubungan berat antara dua benda berdasarkan hasil perbandingan langsung yang ditampilkan melalui gambar neraca atau representasi visual lainnya, dengan menggunakan istilah lebih berat, lebih ringan, atau sama berat sesuai dengan hasil perbandingan.
IDR-MTK-A-K1-P.3-KM02-I01	Menentukan dan menyatakan secara tepat hubungan berat antara dua benda dengan menghubungkan informasi hasil perbandingan masing-masing benda terhadap benda acuan yang sama, menggunakan istilah lebih berat, lebih ringan, atau sama berat sesuai dengan kesimpulan perbandingan.
IDR-MTK-A-K2-B.2-KM01-I01	Mengenali lambang bilangan cacah dari 0 sampai 100 yang disajikan secara tertulis, kemudian menyebutkan secara lisan nama bilangan yang sesuai dengan lambang tersebut secara tepat.
IDR-MTK-A-K2-B.2-KM02-I01	Menuliskan lambang bilangan cacah dari 0 sampai 100 yang sesuai dengan nama bilangan atau informasi jumlah benda yang diberikan melalui sistem secara tepat.
IDR-MTK-A-K2-B.2-KM02-I02	Menuliskan nama bilangan cacah dari 0 sampai 100 yang sesuai dengan lambang bilangan atau informasi jumlah benda yang diberikan melalui sistem secara tepat.
IDR-MTK-A-K2-B.3-KM01-I01	Menentukan bilangan cacah dari 0 sampai 100 yang terbentuk dari penggabungan bagian-bagian bilangan yang disajikan melalui gambar, diagram, atau lambang bilangan, kemudian menyatakan bilangan keseluruhannya secara tepat.
IDR-MTK-A-K2-B.3-KM02-I01	Menguraikan bilangan cacah dari 0 sampai 100 yang disajikan melalui gambar, diagram, atau lambang bilangan menjadi bagian-bagian bilangan yang membentuknya, kemudian menyatakan hasil penguraian secara tepat tanpa mengubah nilai bilangan keseluruhan.
IDR-MTK-A-K2-B.3-KM03-I01	Mengidentifikasi posisi angka pada tempat satuan, puluhan, atau ratusan dalam bilangan cacah dari 0 sampai 100 yang disajikan melalui lambang bilangan, gambar, atau tabel nilai tempat, kemudian menentukan nilai yang diwakili angka tersebut berdasarkan posisinya secara tepat, dengan nilai tempat ratusan terbatas pada bilangan 100.
IDR-MTK-A-K2-B.10-KM01-I01	Menentukan hubungan antara dua bilangan cacah sampai 100 sebagai lebih besar, lebih kecil, atau sama berdasarkan representasi yang diberikan.
IDR-MTK-A-K2-B.10-KM02-I01	Mengurutkan bilangan cacah sampai 100 dari yang terkecil ke terbesar atau dari yang terbesar ke terkecil sesuai arah yang diminta.
IDR-MTK-A-K2-B.4-KM01-I01	Menentukan dan menyatakan hasil penjumlahan dua bilangan cacah yang diketahui dengan hasil dari 0 sampai 20, berdasarkan kalimat matematika yang menggunakan simbol penjumlahan dan sama dengan, baik dengan posisi hasil di sebelah kiri maupun kanan tanda sama dengan, secara tepat.
IDR-MTK-A-K2-B.4-KM02-I01	Menentukan nilai bilangan cacah yang belum diketahui pada posisi bilangan pertama atau kedua dalam kalimat matematika penjumlahan dua bilangan dengan hasil dari 0 sampai 20, berdasarkan hasil penjumlahan dan satu bilangan pembentuk yang diketahui, sehingga kalimat matematika tersebut bernilai benar.
IDR-MTK-A-K2-B.5-KM01-I01	Menentukan dan menyatakan hasil pengurangan dua bilangan cacah yang diketahui dengan bilangan awal dari 0 sampai 20 dan pengurang yang tidak melebihi bilangan awal, berdasarkan kalimat matematika yang menggunakan simbol pengurangan dan sama dengan, baik dengan posisi hasil di sebelah kiri maupun kanan tanda sama dengan, secara tepat.
IDR-MTK-A-K2-B.5-KM02-I01	Menentukan nilai bilangan cacah yang belum diketahui pada posisi bilangan awal atau pengurang dalam kalimat matematika pengurangan dua bilangan dengan bilangan awal dari 0 sampai 20 dan hasil berupa bilangan cacah, berdasarkan hasil pengurangan dan satu bilangan pembentuk yang diketahui, sehingga kalimat matematika tersebut bernilai benar.
IDR-MTK-A-K2-B.5-KM03-I01	Menentukan atau menyatakan kalimat matematika penjumlahan dan pengurangan yang saling bersesuaian berdasarkan kalimat matematika yang diberikan atau representasi hubungan bagian dengan keseluruhan, sehingga menunjukkan hubungan kebalikan kedua operasi pada bilangan cacah dengan hasil penjumlahan atau bilangan awal pengurangan dari 0 sampai 20 secara tepat.
IDR-MTK-A-K2-B.6-KM01-I01	Menyelesaikan masalah rutin yang disajikan melalui teks, gambar, diagram, atau kalimat matematika dengan mengidentifikasi informasi yang diperlukan, menentukan dan menerapkan strategi penyelesaian yang telah dikenal sesuai hubungan matematika dalam masalah, kemudian menyatakan penyelesaian secara tepat sesuai pertanyaan, dengan melibatkan penjumlahan bilangan cacah dengan hasil dari 0 sampai 20, pengurangan dengan bilangan awal dari 0 sampai 20 dan hasil berupa bilangan cacah, atau hubungan kedua operasi tersebut.
IDR-MTK-A-K2-B.6-KM02-I01	Menyelesaikan masalah nonrutin yang disajikan melalui teks, gambar, diagram, atau kalimat matematika dengan mengidentifikasi informasi yang diperlukan, menelusuri hubungan matematika dalam masalah, menemukan atau menyesuaikan strategi penyelesaian, kemudian menerapkan strategi tersebut dan menyatakan penyelesaian secara tepat sesuai kondisi masalah, dengan melibatkan penjumlahan bilangan cacah dengan hasil dari 0 sampai 20, pengurangan dengan bilangan awal dari 0 sampai 20 dan hasil berupa bilangan cacah, atau hubungan kedua operasi tersebut.
IDR-MTK-A-K2-B.9-KM01-I01	Menunjukkan atau menghasilkan representasi gambar setengah dan seperempat dari satu benda utuh berdasarkan pembagian benda tersebut menjadi dua atau empat bagian sama besar, dengan menunjukkan satu bagian yang sesuai dengan pecahan yang dimaksud secara tepat.
IDR-MTK-A-K2-B.9-KM01-I02	Menunjukkan atau menghasilkan representasi gambar setengah dan seperempat dari suatu kumpulan benda berdasarkan pembagian seluruh benda dalam kumpulan tersebut menjadi dua atau empat kelompok sama banyak, dengan menunjukkan satu kelompok yang sesuai dengan pecahan yang dimaksud secara tepat.
IDR-MTK-A-K2-B.9-KM02-I01	Menuliskan simbol pecahan setengah dan seperempat, yaitu ½ dan ¼, secara tepat berdasarkan nama pecahan yang diberikan atau representasi gambar yang menunjukkan satu dari dua atau empat bagian sama besar pada satu benda utuh maupun satu dari dua atau empat kelompok sama banyak pada suatu kumpulan benda.
IDR-MTK-A-K2-B.8-KM01-I01	Menyelesaikan masalah sehari-hari yang disajikan melalui teks, gambar, diagram, atau simbol pecahan dengan menerapkan konsep setengah atau seperempat dari satu benda utuh berdasarkan hubungan antara keseluruhan dan dua atau empat bagian sama besar, kemudian menyatakan penyelesaian yang tepat sesuai kondisi masalah.
IDR-MTK-A-K2-B.8-KM02-I01	Menyelesaikan masalah sehari-hari yang disajikan melalui teks, gambar, diagram, atau simbol pecahan dengan menerapkan konsep setengah atau seperempat dari suatu kumpulan benda berdasarkan hubungan antara jumlah seluruh benda dan dua atau empat kelompok sama banyak, kemudian menyatakan penyelesaian yang tepat sesuai jumlah benda dan kondisi masalah.
IDR-MTK-A-K2-A.3-KM01-I01	Menghasilkan kembali urutan pola nonbilangan sederhana yang diberikan melalui contoh gambar atau warna, baik berupa pola berulang maupun pola visual bertumbuh sederhana, dengan menghasilkan unsur dan urutan yang sesuai dengan contoh secara tepat.
IDR-MTK-A-K2-A.3-KM02-I01	Menentukan dan menyatakan satu atau beberapa unsur berikutnya dari pola nonbilangan sederhana yang disajikan melalui gambar atau warna, baik berupa pola berulang maupun pola visual bertumbuh sederhana, berdasarkan keteraturan sebagian urutan pola yang diberikan secara tepat.
IDR-MTK-A-K2-A.3-KM03-I01	Menentukan dan menerapkan aturan keteraturan secara konsisten untuk menghasilkan pola nonbilangan sederhana menggunakan gambar atau warna, baik berupa pola berulang maupun pola visual bertumbuh sederhana, berdasarkan unsur yang tersedia atau ketentuan tugas sehingga pola yang dihasilkan menunjukkan keteraturan yang sesuai.
IDR-MTK-A-K2-A.4-KM01-I01	Mendeskripsikan aturan keteraturan pola nonbilangan sederhana pada susunan benda atau gambar benda berdasarkan atribut warna, bentuk, ukuran, atau kombinasi atribut tersebut, baik pada pola berulang maupun perubahan atribut sederhana, menggunakan bahasa atau representasi sederhana yang memperlihatkan keteraturan antarunsur secara tepat.
IDR-MTK-A-K2-A.4-KM02-I01	Menentukan dan menyatakan satu atau beberapa unsur berikutnya dari pola nonbilangan sederhana pada susunan benda atau gambar benda dengan menerapkan aturan keteraturan atribut warna, bentuk, ukuran, atau kombinasi atribut tersebut, baik pada pola berulang maupun perubahan atribut sederhana, serta menunjukkan kesesuaian kelanjutan tersebut terhadap aturan atribut melalui bahasa atau representasi sederhana secara tepat.
IDR-MTK-A-K2-G.2-KM01-I01	Menentukan dan membedakan bangun atau jenis bangun datar sederhana yang mencakup segitiga, segiempat, segi banyak sederhana, dan lingkaran berdasarkan gambar bangun, gambar bentuk benda sehari-hari, atau informasi ciri geometris dengan memperhatikan bentuk batas, sisi, titik sudut, atau hubungan panjang sisi yang relevan, secara tepat meskipun terdapat variasi warna, ukuran, orientasi, atau proporsi yang tidak mengubah jenis bangun.
IDR-MTK-A-K2-G.2-KM02-I01	Mengamati dan mendeskripsikan ciri atau sifat geometris bangun datar sederhana yang mencakup segitiga, segiempat, segi banyak sederhana, dan lingkaran berdasarkan gambar bangun atau gambar bentuk benda sehari-hari, dengan menyatakan bentuk batas, jumlah atau karakteristik sisi, jumlah titik sudut, atau hubungan panjang sisi yang relevan menggunakan bahasa atau representasi sederhana secara tepat meskipun terdapat variasi warna, ukuran, orientasi, atau proporsi yang tidak mengubah sifat yang dideskripsikan.
IDR-MTK-A-K2-G.2-KM03-I01	Mengelompokkan kumpulan bangun datar sederhana yang mencakup segitiga, segiempat, segi banyak sederhana, dan lingkaran berdasarkan persamaan atau perbedaan bentuk batas, jumlah atau karakteristik sisi, jumlah titik sudut, atau hubungan panjang sisi yang relevan, dengan menerapkan kriteria pengelompokan yang diberikan atau ditentukan berdasarkan informasi yang tersedia secara tepat dan konsisten sehingga setiap bangun ditempatkan pada kelompok yang sesuai meskipun terdapat variasi warna, ukuran, orientasi, atau proporsi yang tidak mengubah sifat yang menjadi dasar pengelompokan.
IDR-MTK-A-K2-G.3-KM01-I01	Menyusun dan menggabungkan beberapa bangun datar sederhana yang disajikan melalui gambar, diagram, atau keping bangun digital dengan menentukan kesesuaian bentuk, ukuran, dan posisi bangun pembentuknya, berdasarkan bangun pembentuk yang tersedia atau bentuk bangun sasaran yang diberikan, sehingga menghasilkan bangun datar lain secara tepat sesuai kondisi tugas.
IDR-MTK-A-K2-G.3-KM02-I01	Menguraikan suatu bangun datar sederhana yang disajikan melalui gambar, diagram, atau keping bangun digital menjadi beberapa bangun datar pembentuk dengan menentukan pembagian yang sesuai, sehingga seluruh bagian hasil penguraian mencakup bangun awal tanpa celah atau tumpang tindih pada bagian dalamnya dan dapat disusun kembali menjadi bangun semula secara tepat sesuai kondisi tugas.
IDR-MTK-A-K2-G.4-KM01-I01	Mengenali dan membedakan bentuk keseluruhan bangun ruang kubus, balok, kerucut, dan bola yang disajikan melalui representasi bangun ruang atau gambar benda sehari-hari dengan menunjukkan bangun atau benda yang sesuai berdasarkan kesesuaian bentuknya secara tepat meskipun terdapat variasi warna, ukuran, orientasi, atau sudut pandang yang tidak mengubah jenis bangun.
IDR-MTK-A-K2-G.4-KM02-I01	Menentukan dan menyebutkan secara mandiri nama bangun ruang berupa kubus, balok, kerucut, atau bola yang sesuai dengan bentuk keseluruhan bangun ruang atau benda sehari-hari yang ditampilkan melalui representasi bangun ruang atau gambar benda, secara lisan atau melalui respons lain yang menunjukkan penguasaan nama geometris secara tepat meskipun terdapat variasi warna, ukuran, orientasi, atau sudut pandang yang tidak mengubah jenis bangun.
IDR-MTK-A-K2-G.4-KM03-I01	Mengamati dan mendeskripsikan ciri sederhana bangun ruang kubus, balok, kerucut, dan bola yang disajikan melalui representasi bangun ruang atau gambar benda sehari-hari, dengan menyatakan bentuk keseluruhan, karakteristik permukaan datar atau lengkung, bentuk permukaan yang relevan, serta keberadaan atau ketiadaan titik sudut atau titik puncak yang dapat diamati menggunakan bahasa atau representasi sederhana secara tepat sesuai ciri yang diminta.
IDR-MTK-A-K2-G.5-KM01-I01	Menentukan dan menunjukkan satu atau beberapa bangun ruang berupa kubus, balok, kerucut, atau bola yang memenuhi informasi satu atau beberapa ciri atau sifat geometris yang diberikan melalui bahasa, gambar, diagram, atau representasi sederhana, berdasarkan bentuk, jumlah, atau keberadaan sisi datar, permukaan lengkung, rusuk, titik sudut, atau titik puncak secara tepat sesuai kondisi tugas.
IDR-MTK-A-K2-G.5-KM02-I01	Mengamati, menentukan, dan mendeskripsikan sifat geometris bangun ruang kubus, balok, kerucut, dan bola yang disajikan melalui gambar, diagram, atau representasi bangun ruang dengan menyatakan bentuk, jumlah, atau keberadaan sisi datar, permukaan lengkung, rusuk lurus atau lengkung, titik sudut, atau titik puncak menggunakan bahasa, bilangan, atau representasi sederhana secara tepat sesuai unsur geometris dan aspek sifat yang diminta.
IDR-MTK-A-K2-G.5-KM03-I01	Mengklasifikasikan kumpulan bangun ruang berupa kubus, balok, kerucut, dan bola yang disajikan melalui gambar, diagram, representasi bangun ruang, atau gambar benda sehari-hari berdasarkan persamaan atau perbedaan bentuk, jumlah, atau keberadaan sisi datar, permukaan lengkung, rusuk, titik sudut, titik puncak, atau sifat geometris sederhana lainnya yang relevan, dengan menerapkan kriteria pengelompokan yang diberikan atau ditentukan berdasarkan informasi yang tersedia secara tepat dan konsisten sehingga setiap bangun ditempatkan pada kelompok yang sesuai dengan kondisi tugas.
IDR-MTK-A-K2-G.6-KM01-I01	Mengamati, menentukan, dan menjelaskan posisi suatu objek terhadap objek lainnya sebagai acuan dalam susunan dua atau lebih objek yang disajikan melalui gambar dua dimensi, ilustrasi tiga dimensi, atau deskripsi situasi sederhana, dengan menyatakan hubungan posisi sebelah kanan, kiri, depan, belakang, atas, atau bawah menggunakan bahasa atau representasi sederhana secara tepat berdasarkan objek acuan dan sudut pandang yang jelas sesuai kondisi tugas.
IDR-MTK-A-K2-P.4-KM01-I01	Mengamati dan membandingkan lama berlangsungnya dua atau lebih kejadian atau aktivitas sehari-hari berdasarkan pengamatan yang disajikan, gambar, diagram, deskripsi situasi, atau informasi durasi dengan rentang waktu atau satuan yang setara, dengan menentukan dan menyatakan hubungan lebih lama, lebih singkat, atau sama lama, termasuk menentukan kejadian atau aktivitas yang berlangsung paling lama atau paling singkat apabila relevan, menggunakan bahasa atau representasi sederhana secara tepat sesuai informasi yang tersedia.
IDR-MTK-A-K2-P.5-KM01-I01	Menentukan hasil pengukuran berat benda menggunakan satuan tidak baku yang disediakan atau ditampilkan.
IDR-MTK-A-K2-P.5-KM02-I01	Mengestimasi panjang benda menggunakan satuan tidak baku berdasarkan acuan atau representasi yang diberikan.
IDR-MTK-A-K2-P.5-KM03-I01	Mengestimasi berat benda menggunakan satuan tidak baku berdasarkan acuan atau representasi yang diberikan.
IDR-MTK-A-K2-G.7-KM01-I01	Mengikuti petunjuk arah atau jumlah langkah sederhana dari titik awal yang ditandai pada gambar atau denah sederhana untuk menentukan rute perpindahan atau lokasi akhir secara tepat, dengan acuan arah yang jelas dan tanpa menggunakan koordinat baris-kolom, membandingkan beberapa rute, atau mencari rute terpendek.
IDR-MTK-A-K2-D.1-KM01-I01	Menentukan dan membandingkan banyak benda pada setiap kategori dalam data yang terdiri atas dua sampai empat kategori yang disajikan melalui gambar kumpulan benda, informasi jumlah, turus, atau piktogram sederhana, kemudian mengurutkan kategori berdasarkan jumlah anggotanya dari yang paling sedikit ke yang paling banyak secara tepat dengan mempertahankan kesesuaian antara kategori dan jumlah bendanya, termasuk apabila terdapat kategori dengan jumlah anggota yang sama.
IDR-MTK-A-K2-D.2-KM01-I01	Menyortir dan mengelompokkan data dari kumpulan benda yang disajikan secara acak melalui gambar benda, simbol visual, atau informasi sederhana menjadi paling banyak empat kategori berdasarkan atribut warna, ukuran, bentuk, sifat, atau kriteria lainnya yang relevan, dengan menerapkan kriteria pengelompokan yang diberikan atau ditentukan berdasarkan informasi yang tersedia secara tepat dan konsisten sehingga seluruh benda ditempatkan pada kategori yang sesuai tanpa ada benda yang terlewat atau ditempatkan lebih dari satu kali dalam satu pengelompokan.
IDR-MTK-A-K2-D.3-KM01-I01	Menyajikan data dari banyak benda ke dalam turus untuk paling banyak empat kategori dengan mempertahankan kesesuaian antara kategori dan jumlah benda.
IDR-MTK-A-K2-D.3-KM02-I01	Menyajikan data dari banyak benda ke dalam piktogram untuk paling banyak empat kategori dengan mempertahankan kesesuaian antara kategori dan jumlah benda.
```
### 6.3 Catatan status

- Salinan pada bagian ini mencakup seluruh 85 KM dan 87 indikator yang berlaku.
- Salinan indikator memuat rumusan kerja lengkap yang digunakan saat ini; tidak disederhanakan menjadi label singkat.
- Jika terdapat perbedaan antara ringkasan pada bagian awal dokumen ini dan blok verbatim, blok verbatim menjadi acuan rumusan kerja; status ratifikasinya tetap mengikuti catatan pada bagian Status dan riwayat revisi.

## Lampiran A — Audit Stimulus Soal

*Materi ini digabung dari dokumen sumber **Audit Stimulus Soal**. Penomoran bagian internal dipertahankan; rujukan bagian dalam lampiran mengacu pada penomoran tersebut.*

### Keterangan lampiran

- **Lingkup dokumen:** Matematika Fase A, Kelas 1 dan Kelas 2.
- **Fokus pengerjaan saat ini:** menyelesaikan mapel Matematika Fase A Kelas 1 dan Kelas 2, dalam cakupan Bank Soal Kelas 1–6, Fase A–C.
- **Fungsi lampiran:** hasil audit jenis stimulus dan metode dasar Kategori I/II, dikelompokkan menurut indikator yang mensyaratkannya; Kategori III dinilai dengan metode Orang tua pada tingkat soal.
- **Catatan:** Materi ini berasal dari dokumen yang ditetapkan pada 28 November 2026 dan diperbarui pada 29 November 2026 untuk memisahkan panduan orang tua dari penjelasan konsep PGT. Audit dilakukan terhadap seluruh 87 indikator yang termuat dalam dokumen ini. Stimulus adalah atribut soal, bukan atribut indikator (lihat bagian 1); tabel dalam lampiran ini mengelompokkan ketentuan stimulus menurut indikator yang mensyaratkannya.
- **Lampiran terkait:** [Lampiran B — Spesifikasi Gambar Soal](#lampiran-b-spesifikasi-gambar-soal) — batas jenis visual, deskripsi konten, dan format bagi gambar setiap soal, dikelompokkan per indikator.

### 1. Definisi Stimulus dalam Konteks Ini

Stimulus adalah informasi, bahan, representasi, atau konteks yang perlu diperhatikan anak untuk menjawab soal dan menghasilkan bukti kemampuan sesuai indikator. Pertanyaan atau tugas menyatakan tindakan yang harus dilakukan anak terhadap stimulus. Keduanya merupakan komponen berbeda, meskipun dapat ditampilkan pada layar atau halaman yang sama. Pertanyaan tidak mengulang seluruh stimulus, tetapi boleh merujuk kepadanya secara singkat.

**Stimulus adalah atribut soal, bukan atribut indikator.** Yang memiliki stimulus adalah soal: setiap soal menyajikan stimulusnya sendiri. Indikator tidak memiliki stimulus; indikator hanya **menentukan jenis** stimulus yang wajib dipakai oleh seluruh 40 soal turunannya. Karena itu:

- Stimulus yang konkret — gambar tertentu, angka tertentu, konteks cerita tertentu — melekat pada masing-masing soal.
- Dua soal dari indikator yang sama memiliki stimulus yang **berbeda** meskipun **jenisnya sama**. Perbedaan itulah yang memungkinkan aturan anti-duplikasi (bagian 3.7 dokumen ini) dipenuhi.
- Setiap baris pada bagian 4 lampiran ini karena itu dibaca sebagai **ketentuan yang mengikat 40 soal** dari indikator tersebut, bukan sebagai properti indikatornya.

Dasar definisi ini merujuk pada bagian **3.8 Kompleksitas Soal** dalam dokumen ini, yang menyebut stimulus sebagai salah satu faktor penentu kompleksitas:

> *"Kompleksitas soal adalah tingkat kerumitan tuntutan kemampuan yang harus ditangani anak untuk menghasilkan bukti penguasaan sesuai indikator, berdasarkan karakteristik informasi, **stimulus**, hubungan, kondisi tugas dan proses yang diperlukan, tanpa menambahkan hambatan yang tidak relevan dengan kemampuan yang diukur."*

---

### 2. Hubungan Stimulus dengan Panduan Orang Tua

Setiap soal dalam Bank Soal selalu disertai **panduan orang tua**, yaitu instruksi untuk memberi tahu orang tua cara menyajikan stimulus dan menyampaikan atau membacakan pertanyaan/tugas kepada anak, serta cara mendampingi atau mengamati respons sesuai metode penilaian (lihat bagian **1. Definisi Bank Soal** dalam dokumen ini).

Struktur isi panduan orang tua — empat slot wajib, kalimat kunci penutup, dan batas 90 kata — ditetapkan pada bagian **1. Definisi Bank Soal**. Bagian ini hanya mengatur bagaimana jenis stimulus memengaruhi cara penyajian pada slot-slot tersebut.

Hubungan antara stimulus dan panduan orang tua bersifat **satu arah**:

- Stimulus dan panduan orang tua keduanya atribut soal — **setiap soal selalu memiliki keduanya**, seberapa pun sederhana stimulusnya.
- Jenis stimulus soal **menentukan isi** panduan orang tua soal tersebut, khususnya bagian yang menjelaskan cara menyampaikan stimulus kepada anak.
- Pada soal PGT, penjelasan konsep adalah komponen tersendiri yang disediakan sebelum soal; isi penjelasan konsep bukan bagian dari panduan orang tua maupun stimulus. Panduan orang tua dan penjelasan konsep tetap menjalankan fungsi yang berbeda.

| Jenis stimulus | Bagian panduan orang tua yang terdampak |
|---|---|
| Gambar | Cara menunjukkan dan mendeskripsikan gambar kepada anak |
| Teks cerita | Cara membacakan narasi/soal cerita kepada anak |
| Kalimat matematika | Cara menyampaikan/membacakan ekspresi matematika kepada anak |
| Lambang bilangan | Cara menunjukkan lambang bilangan kepada anak |
| Data | Cara menyampaikan data/informasi jumlah benda kepada anak |
| Kombinasi | Cara menyampaikan stimulus yang bervariasi (gambar, teks, simbol, atau diagram) kepada anak |

---

### 3. Kesimpulan Audit

**Seluruh 3.480 soal wajib menyajikan stimulus — tidak ada satu pun dari 87 indikator yang dapat disoalkan tanpa stimulus.**

Tidak ada soal yang dapat dikerjakan anak tanpa terlebih dahulu disajikan sesuatu kepadanya. Perbedaan antar indikator terletak pada **jenis** stimulus yang disyaratkannya bagi soal-soalnya, bukan pada ada atau tidaknya stimulus.

#### 3.1 Rekapitulasi per jenis stimulus

Jumlah indikator yang mensyaratkan setiap jenis stimulus bagi soal-soalnya:

| Jenis stimulus | Jumlah indikator yang mensyaratkan | Persentase | Keterangan |
|---|---:|---:|---|
| Gambar | 48 | 55,2% | Fase A |
| Kombinasi | 16 | 18,4% | Fase A |
| Kalimat matematika | 9 | 10,3% | Fase A |
| Lambang bilangan | 8 | 9,2% | Fase A |
| Teks cerita | 4 | 4,6% | Fase A |
| Data | 2 | 2,3% | Fase A — turus dan piktogram sederhana |
| Diagram | 0 | — | Fase B/C — diagram batang, diagram gambar, piktogram yang dirender sebagai gambar |
| Tabel | 0 | — | Fase B/C — tabel data, tabel frekuensi, tabel rasio |
| **Total Fase A** | **87** | **100%** | |

#### 3.2 Rekapitulasi per kelas

| Kelas | Jumlah indikator | Mensyaratkan stimulus |
|---|---:|---:|
| Kelas 1 | 41 | 41 (100%) |
| Kelas 2 | 46 | 46 (100%) |
| **Total** | **87** | **87 (100%)** |

#### 3.3 Rekapitulasi metode penilaian

Setiap soal menggunakan tepat satu metode penilaian. Metode dasar untuk Kategori I/II ditetapkan per indikator berdasarkan kata kerja output dalam rumusan indikator; soal Kategori III memakai metode Orang tua karena bukti yang diminta berupa respons yang disusun murid beserta alasan atau penalarannya. Dengan demikian, indikator dapat memiliki soal dengan metode berbeda:

- **Otomatis** — output anak dapat berupa pilihan (a/b/c) yang dinilai langsung oleh sistem. Kata kerja khas: *menentukan, mengidentifikasi, membandingkan, memadankan, mengurutkan, mengenali, mengelompokkan, menyebutkan nama (dengan pilihan), menunjukkan (dengan tap), membilang (dengan pilih hasil), menyusun/menguraikan (dengan pilih/drag digital)*.
- **Orang tua** — output anak berupa ucapan lisan, tulisan tangan, gambar, atau proses yang perlu diamati langsung dan tidak dapat dinilai sistem; dinilai orang tua menggunakan rubrik ceklis. Kata kerja khas: *menjelaskan (dalam bahasa sederhana), mendeskripsikan, menuliskan, membuat, menyajikan (turus/piktogram), membilang satu per satu (proses harus diobservasi)*.

| Metode dasar Kategori I/II | K1 | K2 | Total indikator | Persentase |
|---|---:|---:|---:|---:|
| Otomatis | 32 | 34 | 66 | 75,9% |
| Orang tua | 9 | 12 | 21 | 24,1% |
| **Total indikator** | **41** | **46** | **87** | **100%** |

Angka pada tabel menunjukkan metode dasar indikator, bukan jumlah soal yang dinilai dengan masing-masing metode. Semua soal Kategori III memakai metode Orang tua; rekap aktual per soal harus dihitung dari kategori yang tercatat pada soal.

Rekap data 3.480 soal setelah metode diterapkan per soal:

| Metode aktual | Kelas 1 | Kelas 2 | Total soal | Persentase |
|---|---:|---:|---:|---:|
| Otomatis | 1.024 | 1.086 | 2.110 | 60,6% |
| Orang tua | 616 | 754 | 1.370 | 39,4% |
| **Total** | **1.640** | **1.840** | **3.480** | **100%** |

Sebaran kategori aktual pada 3.480 soal ialah Kategori I **552**, Kategori II **2.033**, dan Kategori III **895**. Alokasi saat ini memuat Kategori III pada seluruh 348 kelompok indikator-jenis soal; 81 indikator memuat lebih dari satu kategori dalam data yang sekarang. Ini adalah alokasi saat ini, bukan kuota tetap untuk generasi berikutnya.

---

### 4. Rincian per Indikator

Setiap baris menyatakan jenis stimulus yang mengikat **40 soal** dari indikator tersebut dan metode dasar untuk soal Kategori I/II. Soal Kategori III pada setiap baris memakai metode Orang tua.

Kolom: `id_indikator` | TP | Jenis stimulus yang wajib dipakai soal | Metode dasar Kategori I/II | Kutipan kata kunci dari rumusan indikator

#### 4.1 Kelas 1

| ID Indikator | TP | Jenis Stimulus Soal | Metode Dasar Kategori I/II | Kutipan Kata Kunci |
|---|---|---|---|---|---|
| `IDR-MTK-A-K1-B.1-KM01-I01` | B.1 | Gambar | Orang tua | "ditampilkan melalui gambar" |
| `IDR-MTK-A-K1-B.1-KM02-I01` | B.1 | Gambar | Otomatis | "ditampilkan melalui gambar" |
| `IDR-MTK-A-K1-B.1-KM03-I01` | B.1 | Gambar | Otomatis | "ditampilkan melalui gambar" |
| `IDR-MTK-A-K1-B.2-KM01-I01` | B.2 | Lambang bilangan | Otomatis | "disajikan secara acak" |
| `IDR-MTK-A-K1-B.2-KM02-I01` | B.2 | Gambar | Otomatis | "disajikan melalui gambar atau lambang bilangan" |
| `IDR-MTK-A-K1-B.2-KM03-I01` | B.2 | Gambar | Otomatis | "disajikan melalui gambar atau lambang bilangan" |
| `IDR-MTK-A-K1-B.2-KM04-I01` | B.2 | Gambar | Otomatis | "disajikan melalui lambang bilangan atau gambar" |
| `IDR-MTK-A-K1-B.3-KM01-I01` | B.3 | Lambang bilangan | Otomatis | "disajikan secara tertulis" |
| `IDR-MTK-A-K1-B.3-KM02-I01` | B.3 | Lambang bilangan | Orang tua | "nama bilangan yang diberikan melalui sistem" |
| `IDR-MTK-A-K1-B.3-KM03-I01` | B.3 | Gambar | Otomatis | "ditampilkan melalui gambar" |
| `IDR-MTK-A-K1-B.4-KM01-I01` | B.4 | Gambar | Otomatis | "ditampilkan dalam gambar" |
| `IDR-MTK-A-K1-B.4-KM02-I01` | B.4 | Kalimat matematika | Otomatis | (bilangan disajikan untuk dihitung lanjut) |
| `IDR-MTK-A-K1-B.4-KM03-I01` | B.4 | Kalimat matematika | Otomatis | (bilangan disajikan untuk disusun/diurai) |
| `IDR-MTK-A-K1-B.5-KM01-I01` | B.5 | Gambar | Otomatis | "melalui representasi gambar suatu kumpulan benda" |
| `IDR-MTK-A-K1-B.5-KM02-I01` | B.5 | Kalimat matematika | Otomatis | (bilangan disajikan untuk dihitung mundur) |
| `IDR-MTK-A-K1-B.5-KM03-I01` | B.5 | Kalimat matematika | Otomatis | (bilangan disajikan untuk disusun/diurai) |
| `IDR-MTK-A-K1-B.6-KM01-I01` | B.6 | Teks cerita | Otomatis | "soal cerita sederhana" |
| `IDR-MTK-A-K1-B.6-KM02-I01` | B.6 | Teks cerita | Otomatis | "soal cerita sederhana" |
| `IDR-MTK-A-K1-B.7-KM01-I01` | B.7 | Teks cerita | Orang tua | "berdasarkan informasi dalam soal cerita sederhana" |
| `IDR-MTK-A-K1-B.7-KM02-I01` | B.7 | Kombinasi | Otomatis | "berdasarkan soal cerita sederhana" |
| `IDR-MTK-A-K1-B.7-KM03-I01` | B.7 | Teks cerita | Orang tua | "berdasarkan informasi dalam soal cerita sederhana" |
| `IDR-MTK-A-K1-B.7-KM04-I01` | B.7 | Kombinasi | Otomatis | "berdasarkan soal cerita sederhana" |
| `IDR-MTK-A-K1-B.8-KM01-I01` | B.8 | Gambar | Otomatis | "berdasarkan pembagian benda...menjadi dua bagian sama besar" |
| `IDR-MTK-A-K1-B.8-KM02-I01` | B.8 | Gambar | Otomatis | "berdasarkan pembagian seluruh benda dalam kumpulan tersebut menjadi dua kelompok sama banyak" |
| `IDR-MTK-A-K1-B.8-KM03-I01` | B.8 | Gambar | Otomatis | "berdasarkan pembagian benda tersebut...sehingga terbentuk empat bagian sama besar" |
| `IDR-MTK-A-K1-B.8-KM04-I01` | B.8 | Gambar | Otomatis | "berdasarkan pembagian seluruh benda dalam kumpulan tersebut...sehingga terbentuk empat kelompok sama banyak" |
| `IDR-MTK-A-K1-A.3-KM01-I01` | A.3 | Gambar | Otomatis | "pola visual sederhana yang telah ditentukan atau dicontohkan" |
| `IDR-MTK-A-K1-A.3-KM02-I01` | A.3 | Gambar | Otomatis | "pola visual sederhana yang ditampilkan" |
| `IDR-MTK-A-K1-A.3-KM03-I01` | A.3 | Gambar | Orang tua | "pada urutan maupun kelompok benda...yang ditampilkan" |
| `IDR-MTK-A-K1-A.1-KM01-I01` | A.1 | Gambar | Orang tua | "berdasarkan diagram atau gambar" |
| `IDR-MTK-A-K1-A.1-KM02-I01` | A.1 | Gambar | Orang tua | "berdasarkan diagram atau gambar" |
| `IDR-MTK-A-K1-A.1-KM03-I01` | A.1 | Gambar | Orang tua | "berdasarkan diagram atau gambar" |
| `IDR-MTK-A-K1-G.1-KM01-I01` | G.1 | Gambar | Otomatis | "berdasarkan gambar yang ditampilkan" |
| `IDR-MTK-A-K1-G.1-KM02-I01` | G.1 | Gambar | Otomatis | "berdasarkan gambar yang ditampilkan" |
| `IDR-MTK-A-K1-G.1-KM03-I01` | G.1 | Gambar | Orang tua | "berdasarkan gambar yang ditampilkan" |
| `IDR-MTK-A-K1-P.1-KM01-I01` | P.1 | Gambar | Otomatis | "ditampilkan berdampingan melalui gambar" |
| `IDR-MTK-A-K1-P.1-KM02-I01` | P.1 | Gambar | Otomatis | "melalui gambar yang ditampilkan" |
| `IDR-MTK-A-K1-P.2-KM01-I01` | P.2 | Gambar | Otomatis | "berdasarkan gambar yang ditampilkan" |
| `IDR-MTK-A-K1-P.2-KM02-I01` | P.2 | Gambar | Otomatis | "berdasarkan gambar pengukuran yang ditampilkan" |
| `IDR-MTK-A-K1-P.3-KM01-I01` | P.3 | Gambar | Otomatis | "melalui gambar neraca atau representasi visual lainnya" |
| `IDR-MTK-A-K1-P.3-KM02-I01` | P.3 | Kombinasi | Otomatis | "menghubungkan informasi hasil perbandingan...terhadap benda acuan yang sama" |

#### 4.2 Kelas 2

| ID Indikator | TP | Jenis Stimulus Soal | Metode Dasar Kategori I/II | Kutipan Kata Kunci |
|---|---|---|---|---|---|
| `IDR-MTK-A-K2-B.2-KM01-I01` | B.2 | Lambang bilangan | Otomatis | "disajikan secara tertulis" |
| `IDR-MTK-A-K2-B.2-KM02-I01` | B.2 | Lambang bilangan | Orang tua | "nama bilangan...yang diberikan melalui sistem" |
| `IDR-MTK-A-K2-B.2-KM02-I02` | B.2 | Lambang bilangan | Orang tua | "lambang bilangan...yang diberikan melalui sistem" |
| `IDR-MTK-A-K2-B.3-KM01-I01` | B.3 | Kombinasi | Otomatis | "disajikan melalui gambar, diagram, atau lambang bilangan" |
| `IDR-MTK-A-K2-B.3-KM02-I01` | B.3 | Kombinasi | Otomatis | "disajikan melalui gambar, diagram, atau lambang bilangan" |
| `IDR-MTK-A-K2-B.3-KM03-I01` | B.3 | Kombinasi | Otomatis | "disajikan melalui lambang bilangan, gambar, atau tabel nilai tempat" |
| `IDR-MTK-A-K2-B.10-KM01-I01` | B.10 | Lambang bilangan | Otomatis | "berdasarkan representasi yang diberikan" |
| `IDR-MTK-A-K2-B.10-KM02-I01` | B.10 | Lambang bilangan | Otomatis | (daftar bilangan disajikan untuk diurutkan) |
| `IDR-MTK-A-K2-B.4-KM01-I01` | B.4 | Kalimat matematika | Otomatis | "berdasarkan kalimat matematika yang menggunakan simbol penjumlahan" |
| `IDR-MTK-A-K2-B.4-KM02-I01` | B.4 | Kalimat matematika | Otomatis | "dalam kalimat matematika penjumlahan" |
| `IDR-MTK-A-K2-B.5-KM01-I01` | B.5 | Kalimat matematika | Otomatis | "berdasarkan kalimat matematika yang menggunakan simbol pengurangan" |
| `IDR-MTK-A-K2-B.5-KM02-I01` | B.5 | Kalimat matematika | Otomatis | "dalam kalimat matematika pengurangan" |
| `IDR-MTK-A-K2-B.5-KM03-I01` | B.5 | Kalimat matematika | Otomatis | "berdasarkan kalimat matematika yang diberikan atau representasi hubungan" |
| `IDR-MTK-A-K2-B.6-KM01-I01` | B.6 | Kombinasi | Otomatis | "disajikan melalui teks, gambar, diagram, atau kalimat matematika" |
| `IDR-MTK-A-K2-B.6-KM02-I01` | B.6 | Kombinasi | Orang tua | "disajikan melalui teks, gambar, diagram, atau kalimat matematika" |
| `IDR-MTK-A-K2-B.9-KM01-I01` | B.9 | Gambar | Otomatis | "berdasarkan pembagian benda...menjadi dua atau empat bagian sama besar" |
| `IDR-MTK-A-K2-B.9-KM01-I02` | B.9 | Gambar | Otomatis | "berdasarkan pembagian seluruh benda dalam kumpulan tersebut menjadi dua atau empat kelompok sama banyak" |
| `IDR-MTK-A-K2-B.9-KM02-I01` | B.9 | Kombinasi | Orang tua | "berdasarkan nama pecahan...atau representasi gambar" |
| `IDR-MTK-A-K2-B.8-KM01-I01` | B.8 | Kombinasi | Otomatis | "disajikan melalui teks, gambar, diagram, atau simbol pecahan" |
| `IDR-MTK-A-K2-B.8-KM02-I01` | B.8 | Kombinasi | Otomatis | "disajikan melalui teks, gambar, diagram, atau simbol pecahan" |
| `IDR-MTK-A-K2-A.3-KM01-I01` | A.3 | Gambar | Otomatis | "baik berupa pola berulang maupun pola visual bertumbuh sederhana" |
| `IDR-MTK-A-K2-A.3-KM02-I01` | A.3 | Gambar | Otomatis | "baik berupa pola berulang maupun pola visual bertumbuh sederhana" |
| `IDR-MTK-A-K2-A.3-KM03-I01` | A.3 | Kombinasi | Orang tua | "berdasarkan unsur yang tersedia atau ketentuan tugas" |
| `IDR-MTK-A-K2-A.4-KM01-I01` | A.4 | Gambar | Orang tua | "pada susunan benda atau gambar benda" |
| `IDR-MTK-A-K2-A.4-KM02-I01` | A.4 | Gambar | Otomatis | "pada susunan benda atau gambar benda" |
| `IDR-MTK-A-K2-G.2-KM01-I01` | G.2 | Gambar | Otomatis | "berdasarkan gambar bangun, gambar bentuk benda sehari-hari..." |
| `IDR-MTK-A-K2-G.2-KM02-I01` | G.2 | Gambar | Orang tua | "berdasarkan gambar bangun atau gambar bentuk benda sehari-hari" |
| `IDR-MTK-A-K2-G.2-KM03-I01` | G.2 | Gambar | Otomatis | (kumpulan bangun datar disajikan untuk dikelompokkan) |
| `IDR-MTK-A-K2-G.3-KM01-I01` | G.3 | Gambar | Otomatis | "disajikan melalui gambar, diagram, atau keping bangun digital" |
| `IDR-MTK-A-K2-G.3-KM02-I01` | G.3 | Gambar | Otomatis | "disajikan melalui gambar, diagram, atau keping bangun digital" |
| `IDR-MTK-A-K2-G.4-KM01-I01` | G.4 | Gambar | Otomatis | "disajikan melalui representasi bangun ruang atau gambar benda sehari-hari" |
| `IDR-MTK-A-K2-G.4-KM02-I01` | G.4 | Gambar | Otomatis | "ditampilkan melalui representasi bangun ruang atau gambar benda" |
| `IDR-MTK-A-K2-G.4-KM03-I01` | G.4 | Gambar | Orang tua | "disajikan melalui representasi bangun ruang atau gambar benda sehari-hari" |
| `IDR-MTK-A-K2-G.5-KM01-I01` | G.5 | Kombinasi | Otomatis | "diberikan melalui bahasa, gambar, diagram, atau representasi" |
| `IDR-MTK-A-K2-G.5-KM02-I01` | G.5 | Gambar | Orang tua | "disajikan melalui gambar, diagram, atau representasi bangun ruang" |
| `IDR-MTK-A-K2-G.5-KM03-I01` | G.5 | Gambar | Otomatis | "disajikan melalui gambar, diagram, representasi bangun ruang..." |
| `IDR-MTK-A-K2-G.6-KM01-I01` | G.6 | Kombinasi | Orang tua | "disajikan melalui gambar dua dimensi, ilustrasi tiga dimensi, atau deskripsi situasi" |
| `IDR-MTK-A-K2-P.4-KM01-I01` | P.4 | Kombinasi | Otomatis | "gambar, diagram, deskripsi situasi, atau informasi durasi" |
| `IDR-MTK-A-K2-P.5-KM01-I01` | P.5 | Gambar | Otomatis | "satuan tidak baku yang disediakan atau ditampilkan" |
| `IDR-MTK-A-K2-P.5-KM02-I01` | P.5 | Gambar | Otomatis | "berdasarkan acuan atau representasi yang diberikan" |
| `IDR-MTK-A-K2-P.5-KM03-I01` | P.5 | Gambar | Otomatis | "berdasarkan acuan atau representasi yang diberikan" |
| `IDR-MTK-A-K2-G.7-KM01-I01` | G.7 | Gambar | Otomatis | "dari titik awal yang ditandai pada gambar atau denah sederhana" |
| `IDR-MTK-A-K2-D.1-KM01-I01` | D.1 | Kombinasi | Otomatis | "disajikan melalui gambar kumpulan benda, informasi jumlah, turus, atau piktogram" |
| `IDR-MTK-A-K2-D.2-KM01-I01` | D.2 | Gambar | Otomatis | "disajikan secara acak melalui gambar benda, simbol visual, atau informasi" |
| `IDR-MTK-A-K2-D.3-KM01-I01` | D.3 | Data | Orang tua | "data dari banyak benda" (data harus disajikan sebagai stimulus) |
| `IDR-MTK-A-K2-D.3-KM02-I01` | D.3 | Data | Orang tua | "data dari banyak benda" (data harus disajikan sebagai stimulus) |

---
### 5. Batas penggunaan lampiran ini

Lampiran ini adalah hasil audit terhadap rumusan indikator yang tercantum dalam [dokumen hierarki](#peta-cp-atp-tp-km-indikator). Jika rumusan indikator dalam dokumen ini berubah, audit ini perlu diperbarui. Lampiran ini tidak menggantikan rumusan indikator; ia mendokumentasikan jenis stimulus yang wajib dipakai soal dan metode dasar untuk Kategori I/II. Metode aktual serta stimulus konkret dicatat pada setiap soal; soal Kategori III menggunakan metode Orang tua.

## Lampiran B — Spesifikasi Gambar Soal

*Materi ini digabung dari dokumen sumber **Spesifikasi Gambar Soal**. Penomoran bagian internal dipertahankan; rujukan bagian dalam lampiran mengacu pada penomoran tersebut.*

### Keterangan lampiran

- **Lingkup dokumen:** Matematika Fase A, Kelas 1 dan Kelas 2.
- **Fokus pengerjaan saat ini:** menyelesaikan mapel Matematika Fase A Kelas 1 dan Kelas 2, dalam cakupan Bank Soal Kelas 1–6, Fase A–C.
- **Fungsi lampiran:** batas jenis visual, deskripsi konten, parameter, dan format bagi gambar **setiap soal**, dikelompokkan menurut indikator yang mengikatnya; menjadi acuan bagi penulis fungsi renderer, desainer sprite aset, dan generator gambar.
- **Catatan:** Materi ini berasal dari dokumen yang ditetapkan pada 28 November 2026 dan diperbarui pada 29 November 2026 untuk membedakan batas deskripsi konten per indikator dari deskripsi gambar konkret per soal. Gambar dan spesifikasinya adalah atribut soal, bukan atribut indikator (lihat bagian 1); tiap baris dalam lampiran ini adalah ketentuan yang mengikat 40 soal, bukan deskripsi satu gambar milik indikator.
- **Lampiran terkait:**
  - [Lampiran A — Audit Stimulus Soal](#lampiran-a-audit-stimulus-soal) — jenis stimulus dan metode dasar Kategori I/II, dikelompokkan per indikator.
  - [Lampiran C — Keputusan Arsitektur dan Desain](#lampiran-c-keputusan-arsitektur-dan-desain) — keputusan arsitektur gambar yang menentukan cara spesifikasi ini diwujudkan.

### 1. Konvensi Spesifikasi

Setiap gambar dalam Bank Soal adalah **stimulus milik satu soal** — bahan yang wajib disajikan agar soal itu bermakna dan terukur. Stimulus adalah atribut soal, bukan atribut indikator (lihat [Lampiran A — Audit Stimulus Soal §1](#lampiran-a-audit-stimulus-soal)).

**Spesifikasi gambar pun atribut soal, bukan atribut indikator.** Yang memiliki gambar beserta spesifikasinya adalah soal: setiap soal memiliki satu gambar dengan jenis visual, isi, parameter, dan format yang konkret. Indikator tidak memiliki gambar; indikator hanya **mengikat batas** yang harus dipenuhi gambar seluruh 40 soal turunannya.

Karena itu setiap baris di bawah **bukan deskripsi satu gambar**, melainkan **ketentuan yang mengikat 40 soal**: baris itu menetapkan batas, bukan isi final. Konsekuensinya:

- Spesifikasi gambar yang final dan konkret ditetapkan **pada saat soal disusun**, satu per soal, di dalam batas yang ditetapkan baris indikatornya.
- Empat puluh soal dari satu indikator memiliki empat puluh gambar yang **berbeda**, meskipun semuanya berjenis visual **sama** dan berformat sama.
- Perbedaan itu wajib ada demi aturan anti-duplikasi soal (bagian 3.7 dokumen ini), dan dihasilkan dengan mengganti parameter di dalam batas tersebut (lihat §1.2).

#### 1.1 Kolom spesifikasi

| Kolom | Keterangan |
|---|---|
| **Jenis visual** | Kategori gambar: Ilustrasi kumpulan / Kartu angka / Diagram nilai tempat / Kalimat matematika / Number bond / Teks cerita / Neraca / Pola visual / Bangun geometri / Denah / Tabel data / dll. |
| **Deskripsi konten** | Apa yang harus ditampilkan: objek, susunan, hubungan visual. |
| **Parameter** | Rentang angka, jumlah benda, jumlah kategori, dsb. — batas yang berlaku bagi gambar setiap soal dari indikator ini; nilai konkretnya dipilih per soal. |
| **Format** | Rasio aspek dan orientasi dominan: `4:3 L` (landscape), `3:4 P` (portrait), `1:1 S` (square). |
| **Catatan** | Hal khusus yang harus diperhatikan penyusun soal dan desainer. |

Kolom **Deskripsi konten** menetapkan batas visual yang mengikat seluruh 40 soal di bawah satu indikator; kolom itu bukan deskripsi final untuk satu gambar. Untuk setiap soal, field `deskripsi_gambar` menguraikan isi gambar secara konkret sesuai definisi **Deskripsi gambar** pada [dokumen hierarki, bagian 1](#1-definisi-bank-soal). Rincian yang dicantumkan harus cukup spesifik agar gambar dapat dibuat tanpa menebak isi visual, dan harus selaras dengan pertanyaan serta indikator. Jika gambar memuat teks, tuliskan teksnya secara utuh dan tepat seperti yang harus tampil. Jangan mencantumkan tugas murid, langkah panduan orang tua, atau label/penanda yang menyatakan jawaban soal.

#### 1.2 Hubungan dengan arsitektur gambar

Meskipun gambar adalah milik soal, lampiran ini **bukan** daftar pesanan file gambar yang disimpan satu per soal. Menurut [Lampiran C — Keputusan Arsitektur dan Desain §2](#lampiran-c-keputusan-arsitektur-dan-desain), gambar soal tidak disimpan sebagai file per soal, melainkan diwujudkan melalui dua jalur:

| Jalur | Porsi | Cara diwujudkan | Kolom yang dipakai |
|---|---|---|---|
| **Diagram parametrik** | ~70% soal | Di-render di browser dengan Canvas API dari parameter JSON soal; tidak ada file gambar | **Parameter** menjadi masukan fungsi renderer; **Format** menyatakan rasio bidang render |
| **Ilustrasi konteks** | ~30% soal | Sprite aset WebP dari library bersama (dihasilkan sekali oleh developer) | **Deskripsi konten** menjadi brief sprite; **Format** menyatakan rasio penempatan |

Karena itu kolom **Jenis visual** menentukan jalur mana yang berlaku: kategori seperti kartu angka, kalimat matematika, number bond, tabel nilai tempat, pola visual, neraca, pecahan, dan denah grid ditempuh sebagai diagram parametrik, sedangkan benda sehari-hari dan bangun ruang tiga dimensi ditempuh sebagai sprite aset. Satu baris spesifikasi berlaku untuk seluruh 40 soal dalam satu indikator — variasinya dihasilkan dengan mengganti parameter, bukan dengan menggambar ulang.

#### 1.3 Gaya ilustrasi global

- Gaya: ilustrasi vektor bersih, warna solid terbatas (maks. 5 warna), tidak fotorealistis.
- Tipografi pada gambar: sans-serif tebal, ukuran cukup besar agar terbaca di layar kecil.
- Objek benda sehari-hari dipilih dari konteks anak Indonesia: buah lokal, hewan umum, benda sekolah/rumah.
- Latar belakang: putih atau abu-abu sangat terang.
- Tidak ada elemen dekoratif yang dapat mengalihkan perhatian dari informasi matematis.

---

### 2. Spesifikasi Gambar Soal, Dikelompokkan per Indikator

Setiap baris menyatakan batas yang mengikat gambar **40 soal** dari indikator tersebut. Kolom `ID Indikator` berfungsi sebagai kunci pengelompokan — bukan penanda bahwa indikator itu memiliki gambar.

#### 2.1 Kelas 1

| ID Indikator | Jenis Visual | Deskripsi Konten | Parameter | Format | Catatan |
|---|---|---|---|---|---|
| `IDR-MTK-A-K1-B.1-KM01-I01` | Ilustrasi kumpulan benda | Kumpulan benda sehari-hari (buah, hewan kecil, pensil, kelereng) tersusun acak dalam satu area kotak; setiap benda terpisah, tidak bertumpang tindih | 1–20 benda | 4:3 L | Benda berukuran cukup besar agar dapat ditunjuk satu per satu oleh anak; gunakan benda yang dikenal anak usia 6–7 tahun |
| `IDR-MTK-A-K1-B.1-KM02-I01` | Ilustrasi kumpulan kecil | Kumpulan benda kecil yang susunannya mengikuti `susunan` pada soal: **pola dadu** → susunan dadu (1 tengah, 2 atas-bawah, 3 diagonal, 4 sudut, 5 tengah+sudut); **sebaris** → satu baris rapat berjarak sama; **acak** → tersebar tanpa pola, tidak bertumpang tindih | 1–5 benda | 1:1 S | Susunan adalah bagian informasi soal, bukan pilihan penggambar: mengenali banyaknya benda sekilas justru bergantung pada susunannya |
| `IDR-MTK-A-K1-B.1-KM03-I01` | Dua ilustrasi kumpulan berdampingan | Dua kelompok benda berbeda ditempatkan berdampingan, dipisahkan garis vertikal tipis; masing-masing benda terpisah jelas | 1–10 benda per kelompok | 4:3 L | Pastikan selisih jumlah cukup jelas secara visual; boleh benda sejenis maupun berbeda |
| `IDR-MTK-A-K1-B.2-KM01-I01` | Kartu angka tersebar | 4–5 kartu angka berbentuk persegi panjang tersebar acak (tidak berurutan) dalam satu area; angka ditulis tebal di tengah kartu | 1–20 | 4:3 L | Kartu boleh berbeda arah (sedikit miring) untuk kesan acak; satu kartu boleh kosong sebagai tanda posisi yang harus diisi |
| `IDR-MTK-A-K1-B.2-KM02-I01` | Bagian-bagian bilangan yang digabungkan | Dua atau tiga bagian terpisah yang akan digabungkan, sesuai `sajian` pada soal: **gambar** → tiap bagian berupa kelompok blok dalam kotak bergaris sendiri dengan warna berbeda; **lambang** → tiap bagian berupa kartu angka terpisah dengan tanda "+" di antaranya dan satu kartu kosong bertanda tanya | 11–20 | 4:3 L | Bagian-bagian wajib terlihat terpisah; kartu angka tidak boleh berdampingan tanpa jarak karena akan terbaca sebagai satu bilangan. Banyaknya bagian dan nilai tiap bagian mengikuti `bagian` pada soal |
| `IDR-MTK-A-K1-B.2-KM03-I01` | Number bond (diagram penguraian) | Lingkaran besar di tengah berisi angka; dua garis melengkung ke dua lingkaran kecil berisi bagian-bagian bilangan; satu lingkaran kecil kosong sebagai tanya | 2–20 | 4:3 L | Number bond vertikal (atas ke bawah) lebih mudah dibaca anak kelas 1 |
| `IDR-MTK-A-K1-B.2-KM04-I01` | Tabel nilai tempat | Tabel dua kolom: **Puluhan \| Satuan**, kedua sel terisi, sesuai `sajian` pada soal: **lambang** → sel berisi angka; **gambar** → sel berisi batang puluhan dan kubus satuan | 10–20 | 3:4 P | Judul tabel jelas; ukuran sel cukup besar; border tebal agar kolom terbaca. Tidak ada sel yang dikosongkan: yang ditanyakan adalah angka atau nilai pada kolom tertentu, bukan isi sel yang hilang |
| `IDR-MTK-A-K1-B.3-KM01-I01` | Lambang bilangan pada empat media | Satu angka besar ditulis pada media sesuai `media` pada soal: **kartu angka** → kartu putih bertepi warna; **papan tulis** → papan hijau dengan kapur putih; **buku** → halaman buku terbuka; **stiker** → stiker bundar berwarna yang tertempel. Angka mengisi sebagian besar area | 0–20 | 1:1 S | Font angka harus sangat jelas; pertimbangkan angka yang mirip (6/9, 1/7) untuk variasi soal diskriminasi. Media berbeda dipakai karena bilangan sampai 20 hanya menyediakan dua puluh satu lambang, tidak cukup untuk 40 soal yang berbeda |
| `IDR-MTK-A-K1-B.3-KM02-I01` | Nama bilangan, tiga cara penyajian | Mengikuti `sajian` pada soal: **tertulis** → kata nama bilangan ditulis tebal di kartu; **dalam kalimat** → satu kalimat pendek dengan kata nama bilangan dicetak tebal; **balon kata** → nama bilangan ditulis jelas di dalam balon kata bergambar. Ketiga variasi menampilkan nama bilangan sebagai teks yang dapat dibaca anak | 0–20 | 4:3 L | Gunakan font yang jelas; pastikan kata panjang (seperti "sembilan belas") tetap terbaca. Orang tua boleh membacakan kata yang tampil, tetapi teksnya harus tetap terlihat |
| `IDR-MTK-A-K1-B.3-KM03-I01` | Ilustrasi kumpulan + kartu angka | Gambar kumpulan benda di kiri; tiga kartu angka sebagai pilihan di kanan (a/b/c) | 1–20 | 4:3 L | Pilihan jawaban harus memiliki dua pengecoh yang masuk akal (berbeda 1 atau 2 dari jawaban benar) |
| `IDR-MTK-A-K1-B.4-KM01-I01` | Dua kumpulan + panah gabung | Dua kelompok benda terpisah oleh jarak; panah atau tanda "+" di antara keduanya; kotak kosong di bawah untuk jumlah total | 1–10 per kelompok; hasil ≤20 | 4:3 L | Panah penggabung harus mengisyaratkan "disatukan"; bisa juga dua keranjang yang isinya dicurahkan |
| `IDR-MTK-A-K1-B.4-KM02-I01` | Kalimat matematika penjumlahan | Ekspresi "a + b = __" ditulis besar di tengah; kotak kosong atau garis sebagai tempat jawaban | hasil ≤20 | 4:3 L | Ukuran font ekspresi matematika harus dominan; simbol operasi (+, =) jelas terbaca |
| `IDR-MTK-A-K1-B.4-KM03-I01` | Kalimat matematika + number bond | Ekspresi penjumlahan di atas; number bond dengan kedua bilangan penjumlahan pada lingkaran bagian dan lingkaran jumlah di atas dibiarkan kosong | hasil ≤20 | 4:3 L | Hubungan antara number bond dan ekspresi harus terlihat; jangan isi total karena itulah hasil yang ditanyakan |
| `IDR-MTK-A-K1-B.5-KM01-I01` | Ilustrasi kumpulan dengan benda dicoret | Kumpulan benda dalam satu kelompok; sebagian benda diberi tanda silang (×) merah menandakan yang diambil; benda tersisa terlihat jelas | bilangan awal ≤20 | 4:3 L | Pastikan jumlah benda yang dicoret dan yang tersisa keduanya dapat dihitung; warna silang kontras |
| `IDR-MTK-A-K1-B.5-KM02-I01` | Kalimat matematika pengurangan | Ekspresi "a − b = __" ditulis besar di tengah | a ≤20 | 4:3 L | Gunakan tanda minus (−) bukan tanda hubung; ukuran konsisten dengan soal penjumlahan |
| `IDR-MTK-A-K1-B.5-KM03-I01` | Kalimat matematika + number bond | Ekspresi pengurangan di atas; number bond dengan bilangan awal pada lingkaran utuh, bilangan yang dikurangi pada satu lingkaran bagian, dan lingkaran bagian lainnya kosong | a ≤20 | 4:3 L | Jangan isi bagian yang kosong karena nilainya adalah hasil pengurangan yang ditanyakan |
| `IDR-MTK-A-K1-B.6-KM01-I01` | Teks cerita saja | Teks narasi lengkap 2–3 kalimat dalam font 16–18pt; tanpa gambar atau teks tambahan | angka ≤20 | 4:3 L | Teks harus ditampilkan utuh dan dapat dibacakan orang tua; jangan memotongnya atau menambahkan ilustrasi yang mengubah label stimulus menjadi Kombinasi |
| `IDR-MTK-A-K1-B.6-KM02-I01` | Teks cerita saja | Teks narasi lengkap 2–3 kalimat dalam font 16–18pt; tanpa gambar atau teks tambahan | angka ≤20 | 4:3 L | Tampilkan seluruh informasi cerita, tanpa pertanyaan dan tanpa ilustrasi konteks |
| `IDR-MTK-A-K1-B.7-KM01-I01` | Teks cerita saja | Stimulus berupa narasi penjumlahan yang menyebut dua bilangan diketahui dan kejadian penggabungan. Pertanyaan terpisah meminta anak menuliskan kalimat matematika dengan satu kotak kosong pada posisi hasil; anak tidak diminta menghitung hasil penjumlahan | hasil ≤20 | 4:3 L | Stimulus tidak memuat pertanyaan atau ekspresi matematika. Rubrik menilai dua bilangan yang diketahui, tanda penjumlahan (+), tanda sama dengan (=), dan satu bilangan belum diketahui pada posisi hasil (___) |
| `IDR-MTK-A-K1-B.7-KM02-I01` | Teks cerita + kalimat matematika berkotak kosong | Stimulus menampilkan cerita penjumlahan dan ekspresi "a + ___ = c" atau "___ + b = c" sebagai dua bagian terpisah. Pertanyaan hanya menanyakan nilai yang belum diketahui, tanpa mengulang cerita atau ekspresi | hasil ≤20 | 4:3 L | Cerita berbentuk pernyataan, bukan pertanyaan; ekspresi ditampilkan terpisah dari pertanyaan; tepat satu bilangan belum diketahui dan posisi kosong bervariasi |
| `IDR-MTK-A-K1-B.7-KM03-I01` | Teks cerita saja | Stimulus berupa narasi pengurangan yang menyebut bilangan awal dan jumlah yang diambil/diberikan. Pertanyaan terpisah meminta anak menuliskan kalimat matematika dengan satu kotak kosong pada posisi hasil; anak tidak diminta menghitung hasil pengurangan | bilangan awal ≤20 | 4:3 L | Stimulus tidak memuat pertanyaan atau ekspresi matematika. Rubrik menilai bilangan awal, bilangan yang diambil, tanda pengurangan (−), tanda sama dengan (=), dan satu bilangan belum diketahui pada posisi hasil (___) |
| `IDR-MTK-A-K1-B.7-KM04-I01` | Teks cerita + kalimat matematika berkotak kosong | Stimulus menampilkan cerita pengurangan dan ekspresi "a − ___ = c" atau "___ − b = c" sebagai dua bagian terpisah. Pertanyaan hanya menanyakan nilai yang belum diketahui, tanpa mengulang cerita atau ekspresi | bilangan awal ≤20 | 4:3 L | Cerita berbentuk pernyataan, bukan pertanyaan; ekspresi ditampilkan terpisah dari pertanyaan; tepat satu bilangan belum diketahui dan posisi kosong bervariasi |
| `IDR-MTK-A-K1-B.8-KM01-I01` | Benda utuh dibagi dua | Objek berbentuk bulat/lonjong/persegi panjang (pizza, kue, coklat, roti) dibagi dua dengan garis pemisah; bagian yang diarsir mengikuti `bagian_diarsir` pada soal (kiri atau kanan). Kesamaan bagian mengikuti `sama_besar` pada soal | — | 1:1 S | Bila `sama_besar` benar, garis pembagi tepat di tengah dan kedua bagian terlihat sama besar; bila salah, garis pembagi **sengaja tidak di tengah** sehingga ketidaksamaannya terlihat jelas — justru itu yang harus dikenali anak |
| `IDR-MTK-A-K1-B.8-KM02-I01` | Kumpulan benda dalam dua kelompok | Kumpulan benda (jumlah genap) dibagi rata ke dalam dua kotak/lingkaran yang bersebelahan; masing-masing kelompok sama banyak | 2–10 benda (genap) | 4:3 L | Label "½" opsional tergantung soal; pastikan jumlah per kelompok mudah dihitung |
| `IDR-MTK-A-K1-B.8-KM03-I01` | Benda utuh dibagi empat | Objek (pizza, kue persegi, apel) dibagi empat dengan dua garis saling tegak lurus; bagian yang diarsir mengikuti `bagian_diarsir` pada soal (kiri atas, kanan atas, kiri bawah, atau kanan bawah). Kesamaan bagian mengikuti `sama_besar` pada soal | — | 1:1 S | Arsir menggunakan warna yang kontras. Bila `sama_besar` benar, keempat bagian tampak sama besar; bila salah, pembagiannya **sengaja tidak sama besar**. Lihat catatan B.8-KM01 K1 |
| `IDR-MTK-A-K1-B.8-KM04-I01` | Kumpulan benda dalam empat kelompok | Kumpulan benda (kelipatan 4) dibagi rata ke dalam empat kotak/lingkaran susunan 2×2 | 4–16 benda (kelipatan 4) | 4:3 L | Lihat catatan B.8-KM02 K1 |
| `IDR-MTK-A-K1-A.3-KM01-I01` | Contoh satu unit pola + tiga susunan pilihan | Contoh satu unit pola di bagian atas, diberi label "contoh"; di bawahnya tiga susunan lengkap berjajar sebagai pilihan a, b, dan c, seluruhnya berpanjang sama dan tidak ada posisi yang dikosongkan. Urutan setiap pilihan mengikuti isi pilihan pada soal | — | 4:3 L | Indikator ini menguji **menyusun** urutan sesuai contoh, bukan melanjutkan pola, sehingga tidak boleh ada kotak tanda tanya. Ketiga susunan wajib dibuat sama rapi: yang membedakan hanya ketaatannya pada aturan, bukan kualitas gambarnya. Satu pengecoh menyimpang di posisi tengah dan satu di posisi akhir, jadi seluruh posisi harus terlihat jelas |
| `IDR-MTK-A-K1-A.3-KM02-I01` | Kumpulan benda campuran | Berbagai benda dengan 2–3 atribut berbeda (bentuk, warna, ukuran) tersebar acak; anak memilih kelompok yang benar | — | 4:3 L | Gunakan atribut yang terlihat jelas; perbedaan atribut harus kontras |
| `IDR-MTK-A-K1-A.3-KM03-I01` | Pola visual lengkap | Deret pola visual 6–8 elemen lengkap tanpa kotak kosong; anak menjelaskan aturannya secara lisan | — | 4:3 L | Pilih pola yang memiliki aturan jelas dan dapat diverbalisasi anak kelas 1 |
| `IDR-MTK-A-K1-A.1-KM01-I01` | Neraca dua sisi dengan benda/angka | Gambar neraca dua sisi; sisi kiri dan kanan masing-masing berisi gambar benda atau angka. Kedudukan lengan mengikuti soal: horizontal bila kedua nilai sama, miring ke sisi bernilai lebih besar bila kedua nilai berbeda | ≤20 | 4:3 L | Kedudukan lengan adalah bagian dari informasi soal, bukan hiasan: soal bernilai sama wajib digambar horizontal, soal bernilai berbeda wajib digambar miring. Label nilai opsional |
| `IDR-MTK-A-K1-A.1-KM02-I01` | Neraca dua sisi dengan ekspresi penjumlahan | Neraca dua sisi; sisi kiri berisi ekspresi "a + b"; sisi kanan berisi "c". Lengan horizontal bila a + b setara dengan c, miring ke sisi bernilai lebih besar bila tidak setara | ≤20 | 4:3 L | Lihat catatan A.1-KM01 K1 |
| `IDR-MTK-A-K1-A.1-KM03-I01` | Neraca dua sisi dengan ekspresi pengurangan | Neraca dua sisi; sisi kiri berisi ekspresi "a − b"; sisi kanan berisi "c". Lengan horizontal bila a − b setara dengan c, miring ke sisi bernilai lebih besar bila tidak setara | ≤20 | 4:3 L | Lihat catatan A.1-KM01 K1 |
| `IDR-MTK-A-K1-G.1-KM01-I01` | Grid bangun datar | 4 bangun datar berbeda (segitiga, persegi, persegi panjang, lingkaran) dalam susunan 2×2 atau sebaris; masing-masing berukuran cukup, berwarna solid berbeda | — | 1:1 S | Variasikan ukuran dan orientasi masing-masing bangun antar soal; warna tidak menjadi petunjuk utama |
| `IDR-MTK-A-K1-G.1-KM02-I01` | Ilustrasi benda sehari-hari berbentuk bangun datar | Gambar satu atau lebih benda sehari-hari (ubin persegi, bingkai foto persegi panjang, roda lingkaran, atap segitiga) | — | 4:3 L | Benda harus dikenal anak; bentuk geometris harus dominan dan jelas |
| `IDR-MTK-A-K1-G.1-KM03-I01` | Bangun datar tunggal, penandaan menurut ciri | Satu bangun datar jelas; penandaannya mengikuti `ciri_ditanya` pada soal: **bentuk** → bangun tampak utuh tanpa penekanan; **sisi** → setiap sisi diberi huruf label (a, b, c…) dan ditebalkan; **sudut** → setiap sudut diberi busur penanda | — | 1:1 S | Penandaan mengikuti ciri yang ditanyakan, bukan selalu seluruhnya: menandai sisi pada soal yang menanyakan sudut akan mengalihkan perhatian anak. Label harus cukup besar |
| `IDR-MTK-A-K1-P.1-KM01-I01` | Dua benda berdampingan langsung | Dua benda panjang (pensil, penggaris, tongkat, ular mainan) berdiri atau rebah berdampingan dengan ujung bawah/kiri sejajar | — | 4:3 L | Ujung acuan (baseline) harus sejajar; perbedaan panjang harus jelas terlihat |
| `IDR-MTK-A-K1-P.1-KM02-I01` | Dua benda + acuan bersama | Tiga benda: benda A, benda B, dan satu benda acuan (penjepit kertas, jengkal) di antara atau di bawah keduanya; A dan B masing-masing dibandingkan dengan acuan yang sama | — | 4:3 L | Acuan harus berukuran tetap sama; relasi A-acuan dan B-acuan harus dapat dibaca dari gambar |
| `IDR-MTK-A-K1-P.2-KM01-I01` | Pengukuran tidak baku: cara mengukur | Tiga panel berlabel a, b, dan c; tiap panel menunjukkan benda dan jumlah unit pengukur yang sama dengan susunan sesuai pilihan jawabannya | — | 4:3 L | Gambar menunjukkan cara mengukur, bukan hanya hasil; tiap satuan harus tampak jelas; jangan menandai panel yang benar |
| `IDR-MTK-A-K1-P.2-KM02-I01` | Pengukuran tidak baku: hitung satuan | Benda panjang dengan satuan tidak baku (klip/kubus) tersusun rapi sepanjang benda dari ujung ke ujung; setiap satuan terhitung | 2–10 satuan | 4:3 L | Satuan tidak boleh bertumpang tindih atau ada celah; mudah dihitung |
| `IDR-MTK-A-K1-P.3-KM01-I01` | Neraca miring dengan dua benda | Neraca dua sisi dengan satu benda di masing-masing sisi; lengan neraca miring menunjukkan sisi lebih berat | — | 4:3 L | Kemiringan neraca harus jelas; benda di kedua sisi berbeda (jenis atau ukuran) |
| `IDR-MTK-A-K1-P.3-KM02-I01` | Dua neraca terpisah + acuan sama | Dua neraca bersebelahan: neraca 1 (benda A vs acuan X), neraca 2 (benda B vs acuan X); masing-masing miring; anak menyimpulkan A vs B | — | 4:3 L | Acuan X harus identik di kedua neraca (benda, warna, ukuran sama); label A, B, X |

---

#### 2.2 Kelas 2

| ID Indikator | Jenis Visual | Deskripsi Konten | Parameter | Format | Catatan |
|---|---|---|---|---|---|
| `IDR-MTK-A-K2-B.2-KM01-I01` | Kartu angka dua digit | Satu angka dua digit ditulis tebal besar di kartu putih dengan tepi berwarna | 0–100 | 1:1 S | Perhatikan angka yang sering tertukar (61/16, 89/98); variasikan soal untuk melatih diskriminasi |
| `IDR-MTK-A-K2-B.2-KM02-I01` | Kartu nama bilangan dua digit | Kata nama bilangan dua kata (misalnya "tujuh puluh enam") ditulis besar di kartu horizontal | 0–100 | 4:3 L | Pastikan nama bilangan tidak terpotong; font harus terbaca di layar kecil |
| `IDR-MTK-A-K2-B.2-KM02-I02` | Kartu lambang bilangan dua digit | Angka dua digit besar di kartu; anak menuliskan nama bilangannya | 0–100 | 1:1 S | Lihat catatan B.2-KM01 K2 |
| `IDR-MTK-A-K2-B.3-KM01-I01` | Diagram blok nilai tempat 0–100 | Blok puluhan (batang 10) dan satuan (kotak 1) tersusun rapi; label kolom "puluhan" dan "satuan"; satu kelompok blok mewakili satu bilangan | 10–100 | 4:3 L | Untuk bilangan ≥50, blok puluhan bisa disusun dua baris agar tidak terlalu lebar |
| `IDR-MTK-A-K2-B.3-KM02-I01` | Number bond bilangan 0–100 | Lingkaran bilangan dengan cabang ke bagian-bagiannya; satu cabang kosong | 10–100 | 4:3 L | Lihat catatan B.2-KM03 K1 |
| `IDR-MTK-A-K2-B.3-KM03-I01` | Tabel nilai tempat tiga kolom | Tabel **Puluhan \| Satuan** (atau **Ratusan \| Puluhan \| Satuan** untuk ≥100), seluruh sel terisi; isi sel mengikuti `sajian` pada soal: angka untuk **lambang**, blok puluhan dan satuan untuk **gambar** | 10–100 | 3:4 P | Tambahkan baris "Ratusan" meski nilainya 0 untuk bilangan 10–99, agar struktur konsisten. Lihat catatan B.2-KM04 K1 mengenai sel yang tidak dikosongkan |
| `IDR-MTK-A-K2-B.10-KM01-I01` | Dua kartu angka + simbol perbandingan | Dua angka dua digit di kiri dan kanan; kotak kosong di tengah untuk diisi <, >, atau = | 0–100 | 4:3 L | Pilih pasangan bilangan yang nilai tempatnya kontras (misalnya 47 vs 74) untuk variasi |
| `IDR-MTK-A-K2-B.10-KM02-I01` | Deret kartu angka acak | 4–5 kartu angka dua digit tersebar acak; anak mengurutkan | 0–100 | 4:3 L | Lihat catatan B.2-KM01 K1 |
| `IDR-MTK-A-K2-B.4-KM01-I01` | Kalimat matematika penjumlahan K2 | Ekspresi "a + b = __" dengan kotak kosong | a, b < 20; hasil ≤20 | 4:3 L | Lihat catatan B.4-KM02 K1 |
| `IDR-MTK-A-K2-B.4-KM02-I01` | Kalimat matematika kotak kosong K2 | Ekspresi "__ + b = c" atau "a + __ = c" | ≤20 | 4:3 L | Lihat catatan B.7-KM02 K1 |
| `IDR-MTK-A-K2-B.5-KM01-I01` | Kalimat matematika pengurangan K2 | Ekspresi "a − b = __" | a ≤20 | 4:3 L | Lihat catatan B.5-KM02 K1 |
| `IDR-MTK-A-K2-B.5-KM02-I01` | Kalimat matematika kotak kosong pengurangan | Ekspresi "a − __ = c" atau "__ − b = c" | ≤20 | 4:3 L | Lihat catatan B.7-KM02 K1 |
| `IDR-MTK-A-K2-B.5-KM03-I01` | Kalimat matematika + pilihan bersesuaian | Satu kalimat mat. (tambah atau kurang) di atas; tiga pilihan kalimat mat. lain di bawah sebagai opsi (a/b/c) | ≤20 | 3:4 P | Pengecoh harus kalimat matematika nyata yang tidak bersesuaian; bukan angka acak |
| `IDR-MTK-A-K2-B.6-KM01-I01` | Teks cerita + ilustrasi konteks | Teks narasi masalah rutin 2–3 kalimat; ilustrasi konteks kecil di sudut (tidak mengungkapkan jawaban) | ≤20 | 4:3 L | Lihat catatan B.6-KM01 K1 |
| `IDR-MTK-A-K2-B.6-KM02-I01` | Teks + diagram bantu masalah nonrutin | Teks narasi masalah tidak rutin; diagram bantu (tabel, garis bilangan, atau gambar situasi) untuk memudahkan pemahaman | ≤20 | 4:3 L | Diagram bantu tidak boleh mengungkapkan strategi; hanya memperjelas situasi |
| `IDR-MTK-A-K2-B.9-KM01-I01` | Benda utuh dibagi 2 atau 4 | Lingkaran/pizza/coklat dibagi 2 atau 4 bagian sama besar; bagian yang diarsir mengikuti `bagian_diarsir` pada soal; label nama pecahan opsional | — | 1:1 S | Pembagian di indikator ini selalu sama besar, karena yang ditanyakan adalah pecahan mana yang diwakili bagian terarsir. Lihat catatan B.8-KM01 K1 dan B.8-KM03 K1 |
| `IDR-MTK-A-K2-B.9-KM01-I02` | Kumpulan benda dalam 2 atau 4 kelompok | Kumpulan benda (jumlah genap atau kelipatan 4) dibagi rata ke dalam 2 atau 4 lingkaran/kotak bersebelahan | 2–16 benda | 4:3 L | Lihat catatan B.8-KM02 K1 |
| `IDR-MTK-A-K2-B.9-KM02-I01` | Teks nama pecahan + gambar pecahan | Mengikuti `sumber` dan `wadah` pada soal: **nama** → kata "setengah" atau "seperempat" ditampilkan sebagai teks yang jelas bersama gambar benda utuh atau kumpulan; **gambar** → gambar benda utuh dibagi 2 atau 4 bagian sama besar atau kumpulan dibagi menjadi 2 atau 4 kelompok sama banyak. Selalu disediakan ruang kosong untuk anak menuliskan simbol | — | 4:3 L | Jika `sumber` nama, nama pecahan wajib terlihat sebagai teks; orang tua boleh membacakannya tanpa menutupi teks. Jika `sumber` gambar, nama pecahan tidak ditulis dan jawaban ditentukan dari gambar |
| `IDR-MTK-A-K2-B.8-KM01-I01` | Teks + gambar pecahan benda utuh | Teks narasi masalah pecahan; gambar benda utuh terbagi sebagai pendukung | — | 4:3 L | Gambar pendukung tidak boleh langsung menunjukkan jawaban; ia hanya memperjelas konteks |
| `IDR-MTK-A-K2-B.8-KM02-I01` | Teks + gambar kumpulan terbagi | Teks narasi masalah pecahan kumpulan; gambar kumpulan benda dalam kelompok | 2–16 benda | 4:3 L | Lihat catatan B.8-KM01 K2 |
| `IDR-MTK-A-K2-A.3-KM01-I01` | Contoh satu unit pola + tiga susunan pilihan | Contoh satu unit pola di bagian atas, diberi label "contoh"; di bawahnya tiga susunan lengkap berjajar sebagai pilihan a, b, dan c. Bentuknya mengikuti `ragam` pada soal: **berulang** → deret; **bertumbuh** → kelompok-kelompok yang dipisahkan garis dengan jumlah anggota bertambah satu demi satu. Unsurnya mengikuti `jenis_unsur`: ikon gambar atau kotak berwarna | — | 4:3 L | Lihat catatan A.3-KM01 K1. Pada ragam bertumbuh, pemisah antarkelompok wajib terlihat pada ketiga pilihan agar aturan pertumbuhannya dapat dibandingkan |
| `IDR-MTK-A-K2-A.3-KM02-I01` | Pola berderet dengan posisi kosong di akhir | Mengikuti `ragam` pada soal: **berulang** → 4–6 unsur pola + satu posisi kosong di akhir; **bertumbuh** → tiga sampai empat kelompok bertambah + satu kelompok kosong di akhir. Unsurnya mengikuti `jenis_unsur` | — | 4:3 L | Lihat catatan A.3-KM01 K2; unsur yang dipakai hanya ikon gambar dan kotak berwarna, karena jenis stimulus indikator ini adalah Gambar |
| `IDR-MTK-A-K2-A.3-KM03-I01` | Teks aturan pola + kotak bahan + area kosong untuk disusun sendiri | Aturan pola ditampilkan sebagai teks yang jelas pada kotak instruksi; kotak "bahan" berisi unsur yang tersedia menurut `unsur_tersedia` pada soal di sisi kiri atau bawah, dan area kosong di sisi lain: `panjang_target` posisi berderet untuk ragam berulang, atau `jumlah_kelompok` area kelompok kosong berurutan dari yang terkecil untuk ragam bertumbuh | — | 4:3 L | **Pola yang diharapkan tidak boleh ditampilkan sama sekali.** Aturan wajib tersedia sebagai teks; orang tua boleh membacakannya sambil teks tetap terlihat. Kotak bahan memuat satu unsur di luar aturan agar anak benar-benar memilih |
| `IDR-MTK-A-K2-A.4-KM01-I01` | Susunan benda berpola atribut, lengkap | Deret atau kelompok benda dengan atribut berubah teratur sesuai `ragam` pada soal; pola ditampilkan lengkap tanpa posisi kosong. Atribut yang membedakan mengikuti `jenis_unsur` pada soal (warna, bentuk, atau ukuran) | — | 4:3 L | Hanya atribut yang sedang dipakai boleh berbeda antarunsur; atribut lain dibuat sama agar aturannya tunggal dan dapat diverbalisasi |
| `IDR-MTK-A-K2-A.4-KM02-I01` | Susunan berpola atribut + posisi kosong | Deret atau kelompok benda berpola atribut dengan satu posisi atau satu kelompok kosong di akhir, sesuai `ragam` pada soal | — | 4:3 L | Lihat catatan A.4-KM01 K2 |
| `IDR-MTK-A-K2-G.2-KM01-I01` | Bangun datar atau benda sehari-hari | Satu atau beberapa bangun datar/benda sehari-hari dengan bentuk geometris jelas (ubin, cermin bundar, daun segitiga) | — | 1:1 S | Variasikan antara bangun abstrak dan benda kontekstual |
| `IDR-MTK-A-K2-G.2-KM02-I01` | Bangun datar tunggal (K2), penandaan menurut ciri | Satu bangun datar berukuran besar di tengah; mencakup segiempat di luar persegi (jajar genjang, trapesium, layang-layang, belah ketupat) dan segi banyak sederhana (segi lima sampai segi delapan). Penandaan mengikuti `ciri_ditanya` pada soal: **batas** → seluruh tepi ditebalkan; **sisi** → setiap sisi diberi huruf label; **titik sudut** → setiap titik sudut diberi titik tebal bernomor; **panjang sisi** → sisi yang sama panjang diberi tanda garis kecil yang sama | — | 1:1 S | Bangun berbatas lengkung (lingkaran) digambar tanpa label sisi maupun simbol sudut. Varian warna, ukuran, orientasi, dan proporsi pada soal wajib diikuti karena indikator menguji bahwa ciri tetap dikenali meski tampilannya berubah. Lihat catatan G.1-KM03 K1 |
| `IDR-MTK-A-K2-G.2-KM03-I01` | Koleksi bangun datar beragam | 8–12 bangun datar berbeda jenis, ukuran, dan orientasi tersebar acak dalam satu area | — | 4:3 L | Pastikan ada keseimbangan jumlah per kategori; bangun berbeda orientasi (miring) tetap dapat diidentifikasi |
| `IDR-MTK-A-K2-G.3-KM01-I01` | Keping bangun datar terpisah | 2–4 keping bangun datar dengan bentuk, jumlah, ukuran, warna, dan orientasi sesuai data soal; keping ditampilkan terpisah, tetapi sisi-sisinya dapat disatukan untuk membentuk bangun hasil | — | 4:3 L | Jangan tampilkan bangun hasil, garis bentuk sasaran, atau label nama hasil karena murid diminta menentukan bangun yang terbentuk |
| `IDR-MTK-A-K2-G.3-KM02-I01` | Bangun datar dengan garis pengurai | Satu bangun besar; garis putus-putus di dalamnya menunjukkan cara memotongnya menjadi bangun-bangun lebih kecil | — | 1:1 S | Garis putus-putus harus kontras; cara pembagian harus unik dan jelas |
| `IDR-MTK-A-K2-G.4-KM01-I01` | Grid bangun ruang | 4 bangun ruang berbeda (kubus, balok, kerucut, bola) dalam susunan 2×2 atau sebaris; perspektif 3D sederhana | — | 4:3 L | Gunakan perspektif isometrik atau oblique yang konsisten; warna solid berbeda per bangun |
| `IDR-MTK-A-K2-G.4-KM02-I01` | Satu bangun ruang atau benda sehari-hari | Satu bangun ruang jelas atau benda sehari-hari (kaleng = silinder, kotak = kubus/balok, cone es krim = kerucut) | — | 1:1 S | Benda sehari-hari dipilih dari konteks anak Indonesia; bentuk geometris harus dominan |
| `IDR-MTK-A-K2-G.4-KM03-I01` | Bangun ruang tanpa label jumlah | Satu kubus, balok, kerucut, atau bola sesuai data soal dalam perspektif 3D yang jelas; permukaan, rusuk, dan titik sudut yang dimiliki bangun tampak tegas | — | 4:3 L | Jangan menuliskan atau memberi label jumlah permukaan, rusuk, atau titik sudut karena jumlah atau keberadaannya ditanyakan kepada murid |
| `IDR-MTK-A-K2-G.5-KM01-I01` | Teks deskripsi ciri + 3 ilustrasi bangun | Teks deskripsi ciri geometris bangun di atas; tiga ilustrasi bangun ruang sebagai pilihan (a/b/c) di bawah | — | 3:4 P | Deskripsi harus cukup spesifik untuk memilih satu dari tiga; bangun pilihan harus realistis |
| `IDR-MTK-A-K2-G.5-KM02-I01` | Bangun ruang detail | Satu kubus, balok, kerucut, atau bola digambar dengan bentuk geometris akurat dan batas yang jelas; rincian visual mengikuti unsur yang ditanyakan dan hanya menampilkan bagian yang benar-benar dimiliki bangun tersebut | — | 3:4 P | Jangan menambahkan unsur yang tidak dimiliki bangun (misalnya permukaan lengkung pada kubus) atau menuliskan/menandai jumlah unsur yang ditanyakan |
| `IDR-MTK-A-K2-G.5-KM03-I01` | Koleksi bangun ruang beragam | 6–8 bangun ruang berbeda jenis tersebar; anak klasifikasikan berdasarkan ciri (punya permukaan datar/tidak, jumlah permukaan, dsb.) | — | 4:3 L | Lihat catatan G.2-KM03 K2 untuk prinsip keragaman koleksi |
| `IDR-MTK-A-K2-G.6-KM01-I01` | Ilustrasi situasi dengan posisi relatif objek | Gambar ruangan atau situasi dengan objek yang ditanyakan dan objek acuan berada pada posisi sesuai data soal; sudut pandang pengamat ditetapkan dengan jelas | — | 4:3 L | Hubungan posisi harus dapat dijelaskan dengan kata di atas/di bawah/di kiri/di kanan/di depan/di belakang; objek pengalih tidak wajib ditambahkan |
| `IDR-MTK-A-K2-P.4-KM01-I01` | Dua panel aktivitas + indikator durasi | Dua gambar berdampingan: aktivitas A (misalnya mandi) dan aktivitas B (makan); masing-masing dilengkapi representasi durasi (gambar jam, bilah waktu, atau teks durasi) | — | 4:3 L | Indikator durasi harus dapat dibandingkan langsung; konteks aktivitas akrab bagi anak |
| `IDR-MTK-A-K2-P.5-KM01-I01` | Neraca dengan satuan tidak baku | Neraca dua sisi: sisi kiri benda yang diukur, sisi kanan tumpukan satuan tidak baku (batu, kelereng); neraca seimbang; hitung unit di sisi kanan | 2–10 satuan | 4:3 L | Unit tidak baku harus terlihat dapat dihitung; ukuran unit konsisten |
| `IDR-MTK-A-K2-P.5-KM02-I01` | Benda + satu satuan acuan panjang | Benda panjang (pensil, tali) di atas; satu satuan acuan (klip, kubus) di bawah sebagai referensi; anak memperkirakan berapa satuan | — | 4:3 L | Satuan acuan harus berukuran konsisten; perbedaan antara benda dan satuan harus jelas |
| `IDR-MTK-A-K2-P.5-KM03-I01` | Benda + satuan acuan berat | Dua gambar berdampingan: benda yang akan diperkirakan beratnya dan satu unit acuan berat (kelereng, koin); anak memperkirakan berapa unit acuan diperlukan | — | 4:3 L | Unit acuan harus konkret dan dikenal anak; konteks berat harus akrab |
| `IDR-MTK-A-K2-G.7-KM01-I01` | Denah petak sederhana | Petak 4×4 atau 5×5 tanpa label koordinat baris-kolom; titik awal ditandai bintang; tiga ikon tempat ditampilkan pada petak dan menjadi pilihan jawaban; petunjuk arah atau jumlah langkah disajikan sebagai teks | — | 1:1 S | Setiap langkah berpindah satu petak; ikon tempat harus berbeda dan terbaca; tidak memakai label A1, B2, dan sejenisnya; tidak meminta pembandingan rute atau pencarian rute terpendek |
| `IDR-MTK-A-K2-D.1-KM01-I01` | Turus atau piktogram 2–4 kategori | Tabel turus atau piktogram dengan 2–4 baris kategori; label kategori dan jumlah masing-masing harus tepat sesuai data soal | 2–4 kategori; 1–10 per kategori | 3:4 P | Turus tegak mewakili satu benda; kelompok lima memakai empat garis tegak yang disilang garis kelima. Piktogram memakai ikon yang sama dan keterangan nilai satu ikon (pada generator saat ini: 1 ikon = 1 benda) |
| `IDR-MTK-A-K2-D.2-KM01-I01` | Koleksi benda acak, dasar pengelompokan bervariasi | 8–16 benda tersebar acak di satu area, dapat dikelompokkan menurut `dasar` pada soal — jenis benda, warna, ukuran, atau bentuk — ke dalam kelompok berlabel; satu benda ditandai untuk dikelompokkan | 3–4 kategori; 2–4 benda per kategori | 4:3 L | Benda antar kategori harus berbeda jelas pada dasar yang sedang dipakai; tidak ada benda yang bisa masuk dua kategori. Pada dasar warna atau ukuran, benda boleh berjenis sama agar hanya atribut itu yang membedakan |
| `IDR-MTK-A-K2-D.3-KM01-I01` | Tabel data mentah | Tabel sederhana dua kolom (Kategori \| Jumlah) dengan 4 baris; anak membuat turus berdasarkan data ini | 4 kategori; jumlah 1–10 | 3:4 P | Tabel harus bersih dan mudah dibaca; tidak ada turus yang sudah jadi; anak mengisi sendiri |
| `IDR-MTK-A-K2-D.3-KM02-I01` | Tabel data mentah (untuk piktogram) | Sama dengan D.3-KM01; anak membuat piktogram berdasarkan data ini | 4 kategori; jumlah 1–10 | 3:4 P | Lihat catatan D.3-KM01 K2 |

---

### 3. Batas penggunaan lampiran ini

Lampiran ini adalah batas desain yang diturunkan dari rumusan indikator dalam [dokumen hierarki](#peta-cp-atp-tp-km-indikator). Jika rumusan indikator berubah, batas-batas ini perlu ditinjau ulang. Lampiran ini tidak memuat spesifikasi gambar soal yang final: spesifikasi itu ditetapkan per soal pada saat soal disusun, di dalam batas yang tercantum di sini. Spesifikasi ini tidak menggantikan keputusan desainer grafis; ia hanya membatasi ruang variasi agar gambar yang dihasilkan tetap relevan dan terukur secara matematis.

## Lampiran C — Keputusan Arsitektur dan Desain

*Materi ini digabung dari dokumen sumber **Keputusan Arsitektur dan Desain**. Penomoran bagian internal dipertahankan; rujukan bagian dalam lampiran mengacu pada penomoran tersebut.*

### Keterangan lampiran

- **Cakupan Bank Soal:** Kelas 1–6, Fase A–C. Fase A mencakup MTK, BI, PAI, dan PPKn; Fase B mencakup seluruh mapel Fase A ditambah Bing dan IPAS; Fase C mencakup mapel yang sama dengan Fase B.
- **Lingkup keputusan dalam dokumen ini:** Matematika Fase A, Kelas 1 dan Kelas 2; keputusan yang relevan dirancang sebagai fondasi untuk pengembangan berikutnya.
- **Fokus pengerjaan saat ini:** menyelesaikan mapel Matematika Fase A Kelas 1 dan Kelas 2.
- **Fungsi lampiran:** catatan keputusan yang bersifat mengikat; setiap perubahan keputusan harus dicatat di sini beserta alasannya.
- **Tanggal penetapan awal:** 28 November 2026; diperbarui pada 29 November 2026.

### 1. Metode Penilaian

**Keputusan:** Setiap soal menggunakan tepat **satu** metode penilaian — tidak ada metode "keduanya". Metode dicatat per soal. Metode dasar indikator berlaku pada Kategori I/II; soal Kategori III dinilai Orang tua menggunakan rubrik ceklis.

| Metode | Definisi | Jumlah indikator (Fase A) |
|---|---|---|
| **Otomatis** | Anak memilih tepat satu jawaban dari tiga pilihan berlabel a, b, dan c; stimulus dan tugas memungkinkan jawaban objektif yang dicocokkan sistem dengan kunci | Metode dasar 66 indikator |
| **Orang tua** | Orang tua menilai respons atau proses yang tidak dapat dinilai secara memadai dengan memilih satu dari tiga pilihan, menggunakan rubrik ceklis | Metode dasar 21 indikator; seluruh soal Kategori III |

**Alasan:** Satu soal tidak menggunakan dua metode penilaian sekaligus. Metode ditetapkan berdasarkan bukti respons yang diminta dan cara stimulus serta tugas memunculkan bukti itu: respons pilihan dengan satu kunci objektif dinilai Otomatis; respons atau proses yang memerlukan pengamatan terhadap kriteria dinilai Orang tua. Kategori I/II tidak dengan sendirinya menentukan metode. Kategori III memakai metode Orang tua karena murid perlu menyusun respons atau menunjukkan penalaran, dan memilih jawaban yang tersedia saja tidak cukup.

**Referensi:** [Lampiran A — Audit Stimulus Soal §3.3](#lampiran-a-audit-stimulus-soal)

---

### 2. Arsitektur Gambar

#### 2.1 Keputusan utama

**Gambar soal tidak disimpan sebagai file per soal.** Gambar di-render oleh browser dari parameter JSON saat soal diakses.

**Alasan:** Pre-generating gambar per soal tidak skalabel.
- Fase A Matematika saja: 3.480 soal × ~15 KB = ~52 MB gambar
- Semua fase + semua mapel: estimasi 72.000 soal = ~1 GB gambar
- Angka ini terus bertambah setiap fase baru ditambahkan; penyimpanan statis tidak layak jangka panjang

#### 2.2 Dua kategori gambar dan penanganannya

| Kategori | Proporsi | Contoh | Pendekatan |
|---|---|---|---|
| **Diagram parametrik** | ~70% soal | Kartu angka, kalimat matematika, number bond, tabel nilai tempat, pola visual, neraca, pecahan, denah grid | Canvas API di browser — di-render dari parameter JSON, tidak ada file gambar |
| **Ilustrasi konteks** | ~30% soal | Benda sehari-hari untuk konteks cerita, bangun ruang 3D | Sprite aset WebP (bukan PNG), disimpan sebagai library bersama |

#### 2.3 Estimasi penyimpanan dengan arsitektur ini

| Komponen | Ukuran | Keterangan |
|---|---|---|
| Sprite aset (Blender → WebP) | ~200–400 MB | Shared lintas semua soal, semua fase, semua mapel |
| Data soal (JSON) | ~100 MB | 72.000 soal × ~1,5 KB/soal |
| Kode aplikasi | ~5 MB | HTML/JS/CSS |
| **Total** | **~300–500 MB** | Tidak bertambah dengan jumlah soal baru |

---

### 3. Teknologi Generate Gambar

#### 3.1 Blender (dijalankan oleh developer, sekali jalan)

**Peran:** Generate library sprite aset 3D — objek benda sehari-hari, bangun ruang, neraca.

**Output:** PNG transparan → dikonversi ke WebP untuk produksi.

**Prinsip:** Satu file sprite (misalnya `apel.webp`) dipakai oleh ribuan soal. Blender tidak dijalankan saat pengguna mengakses soal.

**Kapan dijalankan ulang:** Hanya jika ada penambahan jenis objek baru ke library.

#### 3.2 Python Pillow (dijalankan oleh developer, untuk QA dan preview)

**Peran:** Prototyping template gambar dan quality assurance lokal. Tidak dipakai di produksi.

**Alasan tidak dipakai di produksi:** Pillow membutuhkan backend Python yang berjalan per request. Ini tidak skalabel dan menambah biaya server untuk aplikasi yang melayani banyak orang tua.

#### 3.3 Canvas API / SVG (berjalan di browser orang tua)

**Peran:** Render semua gambar diagram parametrik langsung di browser, dari parameter JSON soal.

**Investasi:** ~40–60 fungsi renderer JavaScript, masing-masing untuk satu jenis template visual. Estimasi pengembangan untuk Fase A: 1–2 minggu.

**Keuntungan:** Nol penyimpanan gambar per soal; renderer yang sama berlaku untuk semua fase dan mapel berikutnya.

**Referensi:** [Lampiran B — Spesifikasi Gambar Soal](#lampiran-b-spesifikasi-gambar-soal) — daftar lengkap jenis template yang mengikat gambar setiap soal, dikelompokkan per indikator.

---

### 4. Distribusi Aplikasi

**Keputusan:** Aplikasi didistribusikan sebagai **Progressive Web App (PWA) berbasis static hosting**.

| Aspek | Keputusan | Alasan |
|---|---|---|
| **Platform** | Web browser (tidak perlu install) | Orang tua cukup buka link; tidak ada hambatan instalasi |
| **Hosting** | Static CDN (Cloudflare Pages, Vercel, atau setara) | Gratis atau murah; skalabel tanpa biaya per pengguna |
| **Offline** | PWA dengan service worker untuk aset statis | Soal dan gambar bisa diakses tanpa internet setelah pertama kali dibuka; login dan sinkronisasi progres butuh koneksi |
| **Format gambar** | WebP (bukan PNG) | 30–50% lebih kecil dari PNG dengan kualitas yang sama |
| **Backend** | Tidak ada backend untuk generate gambar | Semua rendering dilakukan di browser |

**Catatan:** Backend untuk auth dan penyimpanan progres menggunakan Supabase (OTP via SMS + database). Lihat §6.1.

---

### 5. Desain UX Sesi Pengerjaan Soal

#### 5.1 Alur layar (8 layar)

| # | Layar | Fungsi utama |
|---|---|---|
| 0 | **Login / Daftar** | Masuk dengan nomor HP + OTP; orang tua daftar satu kali |
| 1 | **Beranda** | Orang tua melihat skor sesi-sesi sebelumnya dan memilih topik hari ini |
| 2 | **Panduan Sesi** | Briefing singkat sebelum mulai: 10 soal, ±5–8 menit |
| 3 | **Soal — Orang Tua** | Stimulus + panduan lipat + rubrik ceklis |
| 4 | **Soal — Otomatis** | Stimulus + tiga pilihan jawaban, anak ketuk langsung |
| 5 | **Umpan Balik Benar** | Respons positif + saran kalimat orang tua ke anak |
| 6 | **Umpan Balik Salah** | Nada tidak menghukum + jawaban benar ditampilkan |
| 7 | **Ringkasan Sesi** | Skor ditampilkan apa adanya + saran jenis soal berikutnya (PGT/PYN/CU) |

**Referensi:** Prototipe interaktif [Alur Layar Bank Soal](https://claude.ai/artifact/HDB3ngUonnMJuB9tp2Gn8u) — artifact pribadi, hanya dapat dibuka oleh pemilik akun.

#### 5.2 Prinsip UX yang mengikat

| Prinsip | Implementasi |
|---|---|
| **Panduan padat** | Panduan orang tua memuat empat slot wajib (bagian 1), paling banyak 90 kata; konkret, bukan abstrak |
| **Layar untuk dua orang** | Stimulus besar agar orang tua dan anak bisa melihat bersama |
| **Anak yang mengetuk** | Tombol pilihan berukuran besar, dirancang untuk jari anak |
| **Rubrik sederhana** | Ceklis Ya/Belum per kriteria; bukan skala 1–5 |
| **Nada hangat** | Umpan balik tidak menggunakan kata "salah"; gunakan "hampir benar" atau "coba lagi" |
| **Sesi pendek** | 10 soal per sesi, ±5–8 menit; ada progress bar yang terlihat |
| **Panduan orang tua bisa dilipat** | Agar tidak menghalangi anak melihat gambar stimulus |

#### 5.3 Risiko yang harus dihindari

- Jika pengalaman terasa **seperti ujian** → orang tua dan anak akan menghindarinya.
- Jika panduan terlalu panjang → orang tua akan skip → tujuan soal tidak tercapai. Batas 90 kata menahan risiko ini.
- Jika panduan hanya mengulang apa yang sudah terlihat di kartu soal → orang tua tidak memperoleh apa pun → ia menuntun dengan membocorkan jawaban. Empat slot wajib menahan risiko ini.
- Jika rubrik terlalu rumit → orang tua menilai tidak akurat atau malas mengisi.
- Jika butir rubrik ditambahkan tanpa menimbang semantik "seluruh kriteria harus terpenuhi" → standar kelulusan soal naik tanpa disengaja.

---

### 6. Autentikasi, Skor, dan Alur Soal (Ditetapkan 28 November 2026)

#### 6.1 Autentikasi dan penyimpanan progres

**Keputusan:** Orang tua **wajib login** menggunakan akun sederhana (nomor HP + OTP). Progres anak disimpan di cloud menggunakan **Supabase**.

**Alasan:** Memastikan data progres tidak hilang jika ganti HP atau hapus browser. Nomor HP dipilih karena lebih umum dipakai orang tua dibanding email. Supabase dipilih karena menyediakan auth (OTP via SMS) dan database dalam satu platform, dengan free tier yang cukup untuk pilot.

#### 6.2 Skor penguasaan indikator

**Keputusan:** Aplikasi **menampilkan skor apa adanya** — tidak ada label "lulus/tidak lulus" atau ambang batas penguasaan. Orang tua dan guru menafsirkan sendiri skor yang ditampilkan.

**Alasan:** Menghindari label yang bisa membebani anak secara psikologis. Data skor tetap tersimpan untuk referensi orang tua.

#### 6.3 Urutan soal adaptif

**Keputusan:** Urutan soal ditentukan **adaptif otomatis** berdasarkan hasil DIA:

| Hasil DIA | Jenis soal berikutnya |
|---|---|
| **100% benar** | PYN (Pengayaan) |
| **< 100% benar** | PGT (Penguatan) |

Setelah PGT atau PYN selesai, dilanjutkan ke CU (Cek Ulang). Orang tua tidak perlu memilih jenis soal secara manual.

**Alasan:** DIA yang sempurna berarti anak sudah menguasai materi dasar, sehingga layak mendapat tantangan lebih. Satu soal pun salah mengindikasikan masih ada celah yang perlu diperkuat.

#### 6.4 Aksesibilitas ABK

**Keputusan:** Kebutuhan anak berkebutuhan khusus (ABK) **ditunda sepenuhnya**. Tidak dikaji pada fase ini.

**Alasan:** Fokus pada pilot dengan populasi mayoritas terlebih dahulu. Akan direvisit setelah pilot selesai dan ada data nyata dari lapangan.

---

### 7. Jenis Stimulus (Ditetapkan 29 November 2026)

**Keputusan:** Modalitas stimulus hanya ada **dua** — **teks/kalimat** dan **gambar**. Tidak ada modalitas lain: tidak ada bunyi, gerakan, video, maupun bahan yang menuntut alat di luar layar dan cetakan.

Delapan label jenis stimulus pada [Lampiran A — Audit Stimulus Soal](#lampiran-a-audit-stimulus-soal) bagian 3.1 mengelompokkan bentuk penyajian dan diwujudkan dengan satu atau gabungan kedua modalitas tersebut:

| Label jenis stimulus | Modalitas | Ind. Fase A | Soal Fase A | Fase |
|---|---|---:|---:|---|
| Gambar | Gambar | 48 | 1.920 | A |
| Kombinasi | Teks/kalimat + gambar | 16 | 640 | A |
| Kalimat matematika | Teks/kalimat | 9 | 360 | A |
| Lambang bilangan | Teks/kalimat | 8 | 320 | A |
| Teks cerita | Teks/kalimat | 4 | 160 | A |
| Data | Teks/kalimat (turus, piktogram) | 2 | 80 | A |
| Diagram | Gambar (diagram batang, diagram gambar, piktogram) | 0 | 0 | B/C |
| Tabel | Teks/kalimat + gambar (tabel data, tabel frekuensi, tabel rasio) | 0 | 0 | B/C |
| **Total Fase A** | | **87** | **3.480** | |

**Alasan:** Bank soal ini disajikan melalui layar dan cetakan, lalu dinilai otomatis oleh sistem atau oleh orang tua dengan rubrik ceklis. Stimulus bunyi menuntut pemutar audio dan jawaban yang tidak dapat disajikan sebagai pilihan a/b/c; stimulus gerakan menuntut peragaan yang tidak dapat ditampilkan ulang secara seragam. Keduanya di luar lingkup.

**Konsekuensi yang mengikat:**

1. Rumusan KM maupun indikator tidak boleh menyebut modalitas di luar teks dan gambar, dan tidak boleh memakai frasa penutup terbuka seperti "atau jenis unsur lainnya" pada daftar modalitas — frasa itu adalah pintu masuk modalitas di luar lingkup.
2. Penambahan jenis stimulus baru adalah perubahan keputusan arsitektur: wajib dicatat pada Lampiran C dalam dokumen ini beserta alasannya, dan menuntut peninjauan metode penilaian indikator yang terdampak.

**Referensi:** [Lampiran A — Audit Stimulus Soal](#lampiran-a-audit-stimulus-soal) bagian 3.1 · [dokumen hierarki](#peta-cp-atp-tp-km-indikator) bagian 1 dan 3.5

---

### 8. Batas penggunaan lampiran ini

Lampiran ini mencatat keputusan yang telah disepakati beserta alasannya. Jika ada keputusan yang diubah, catat keputusan baru sebagai entri pada Lampiran C dengan tanggal dan alasan perubahan — jangan hapus keputusan lama, cukup tandai sebagai "direvisi". Ini penting agar tim pengembangan memahami mengapa suatu pendekatan dipilih dan apa konsekuensinya jika diubah.

## 7. Riwayat revisi

### 28 November 2026 — hasil audit ketertelusuran CP → ATP → TP → KM → Indikator

Revisi berikut **menyentuh rumusan TP dan KM** dan karena itu belum berlaku final sampai diratifikasi pihak berwenang (bagian 4 aturan 8). Rumusan CP tidak diubah sama sekali, karena CP adalah rumusan resmi pemerintah.

| No | Tingkat | Perubahan | Alasan |
|---|---|---|---|
| 1 | CP | Ditambahkan tabel pemetaan CP → TP beserta definisi huruf kode TP (`B`/`A`/`P`/`G`/`D`) pada bagian 3.1 | Sambungan TP → CP sebelumnya hanya tersirat lewat konvensi huruf yang tidak pernah didefinisikan, padahal bagian 4 aturan 7 menuntut identitas CP konsisten di seluruh rantai |
| 2 | CP | Ditambahkan 5 catatan verifikasi pemetaan (`B.7`, `G.7`, elemen 1.5, kode `A.2`, istilah estimasi) | Keempat hal itu menyimpang dari rumusan CP tetapi tidak dapat diperbaiki dengan mengubah CP; deviasinya dibuat eksplisit agar dapat diaudit |
| 3 | TP | `D.1` — "Mengurutkan data…" menjadi "**Membandingkan dan** mengurutkan data…" | CP 1.5 mencantumkan "membandingkan", tetapi kompetensi itu hilang di TP dan KM lalu muncul kembali di indikator — melanggar bagian 3.5 |
| 4 | TP | `D.2` — "menjadi empat kategori" menjadi "menjadi **paling banyak** empat kategori" | CP 1.5 menyatakan "sampai empat kategori"; TP sebelumnya menuntut tepat empat |
| 5 | KM | `K2-D.1-01` — ditambahkan langkah membandingkan sebelum mengurutkan | Mengikuti perubahan TP `D.1` agar indikatornya kembali tercakup |
| 6 | KM | `K2-D.2-01` — "menjadi paling banyak empat kategori" | Mengikuti perubahan TP `D.2` |
| 7 | KM | `K2-B.10-01`, `K2-B.10-02`, `K2-P.5-01`, `K2-P.5-02`, `K2-P.5-03`, `K2-D.3-01`, `K2-D.3-02` — `nama_km` diperpendek dan `isi_km` dijadikan operasional | Pada tujuh baris ini `isi_km` hanya mengulang `nama_km` sehingga tidak memuat rumusan apa pun. `isi_km` baru diturunkan dari indikator yang berlaku dengan klausa stimulus dilepas, sehingga indikator tetap mencakup KM dan tetap lebih spesifik |
| 8 | KM | `K2-G.2-01/02/03` — cakupan bangun datar disebutkan eksplisit (segitiga, segiempat, segi banyak sederhana, lingkaran) | Pada Kelas 1 cakupan bangun dipatok di tingkat KM (`K1-G.1`), sedangkan pada Kelas 2 sebelumnya baru muncul di tingkat indikator |
| 9 | KM | `K2-B.9-02` — notasi pecahan ditulis ulang dari bentuk LaTeX menjadi karakter `½` dan `¼` | Notasi LaTeX tidak dirender di dalam blok `text` dan tidak seragam dengan indikatornya |
| 10 | Indikator | `K2-D.2-KM01-I01` — "menjadi paling banyak empat kategori" | Mengikuti perubahan TP dan KM `D.2` |
| 11 | Indikator | `K2-P.5-KM02-I01`, `K2-P.5-KM03-I01` — "Memperkirakan" menjadi "Mengestimasi" | Satu kompetensi sebelumnya memakai tiga istilah berbeda sepanjang rantai CP → TP → KM → indikator |
| 12 | Struktur | Format identitas soal dipindahkan dari bagian 3.5 (Indikator) ke bagian 3.7 (Jenis Soal) | Soal adalah tingkat tersendiri dalam hierarki, tetapi format identitasnya terselip di bagian milik tingkat di atasnya |
| 13 | Struktur | Lampiran 6.1 diberi legenda kolom, dan 41 baris KM Kelas 1 diseragamkan ke format 4 kolom seperti Kelas 2 | Lampiran memuat dua format kolom berbeda dalam satu blok, dan penanda `**` tampil sebagai karakter mentah di dalam blok `text` |

### 28 November 2026 — koreksi konseptual: pemilik stimulus

| No | Berkas | Perubahan | Alasan |
|---|---|---|---|
| 14 | hierarki | Bagian 1 — stimulus ditetapkan sebagai **atribut soal**, sejajar dengan metode penilaian dan panduan orang tua; dinyatakan bahwa indikator tidak memiliki stimulus dan hanya menentukan jenisnya | Dokumen sebelumnya memperlakukan stimulus sebagai milik indikator, sehingga tidak terlihat bahwa setiap soal menyajikan stimulusnya sendiri |
| 15 | hierarki | Bagian 3.5 — ditambahkan bahwa rumusan indikator menentukan jenis stimulus dan metode penilaian soal, bukan memilikinya | Menutup celah tafsir di tingkat indikator |
| 16 | hierarki | Bagian 3.7 aturan anti-duplikasi butir 3 — variasi antarsoal dinyatakan terletak pada stimulus masing-masing soal | Menjelaskan mengapa stimulus wajib berbeda antarsoal padahal jenisnya sama |
| 17 | audit | Judul, sifat berkas, bagian 1, 2, 3, 4, dan 5 direformulasi: kesimpulan berpindah dari "87 indikator membutuhkan stimulus" ke "3.480 soal wajib menyajikan stimulus"; kepala tabel menjadi "Jenis Stimulus Soal" dan "Mensyaratkan stimulus" | Premis berkas semula menempatkan stimulus sebagai properti indikator |
| 18 | spesifikasi | Bagian 1 — gambar dinyatakan sebagai stimulus milik satu soal, dan spesifikasi dinyatakan sebagai template yang mengikat 40 soal, bukan deskripsi satu gambar | Frasa lama "satu set gambar per indikator (bukan per soal)" menyiratkan stimulus milik indikator |

| 19 | audit | Berkas `audit_stimulus_indikator.md` diganti nama menjadi **`audit_stimulus_soal.md`**, dan 8 rujukan di tiga berkas lain diperbarui | Nama berkas lama menyatakan "stimulus indikator", bertentangan dengan prinsip bahwa stimulus adalah atribut soal |

| 20 | spesifikasi | Judul, sifat berkas, bagian 1, 1.1, 1.2, 2, dan 3 direformulasi: gambar **beserta spesifikasinya** dinyatakan atribut soal; tiap baris dinyatakan sebagai batas yang mengikat 40 soal, bukan deskripsi satu gambar; dinyatakan bahwa spesifikasi final ditetapkan per soal saat soal disusun | Berkas sebelumnya menempatkan spesifikasi gambar sebagai milik indikator |
| 21 | spesifikasi | Berkas `spesifikasi_gambar_indikator.md` diganti nama menjadi **`spesifikasi_gambar_soal.md`**; 6 rujukan di tiga berkas markdown, 1 di `soal_generator/generator.py`, dan 720 di 18 berkas `soal/*.json` diperbarui | Nama berkas lama menyatakan "gambar indikator", bertentangan dengan prinsip bahwa gambar adalah atribut soal |

| 22 | audit + config | `IDR-MTK-A-K2-B.6-KM02-I01` — metode penilaian dikoreksi dari **Otomatis** menjadi **Orang tua** di `audit_stimulus_soal.md` dan `soal_generator/config.json`; rekap ikut diperbarui menjadi Otomatis 66 (75,9%) dan Orang tua 21 (24,1%), termasuk tabel di `keputusan_arsitektur.md` §1 | Soal indikator ini meminta anak **menuliskan** kalimat matematika dan dinilai dengan rubrik, tanpa pilihan jawaban. Menurut definisi pada audit bagian 3.3, output berupa tulisan tangan termasuk metode Orang tua. Kategori kecakapan berpikirnya juga III |

Koreksi ini tidak mengubah satu pun rumusan CP, TP, KM, atau indikator, dan tidak mengubah angka rekapitulasi mana pun; yang berubah adalah pernyataan tentang **tingkat mana yang memiliki stimulus**.

### 28 November 2026 — skema awalan identitas dan jaminan keunikan global

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 23 | semua | Awalan id indikator diganti dari `IND-` menjadi **`IDR-`**: 265 rujukan di 4 dokumen, 87 kunci `config.json`, 348 kunci `registry.json`, 87 `indikator_id` dalam data, 89 nama berkas (87 JSON + 2 HTML), dan isi 2 berkas HTML | `IND` berisiko bertabrakan bila suatu saat dipakai sebagai kode mata pelajaran; `IDR` membebaskan kode itu |
| 24 | generator + data | Awalan id soal menjadi **`SOA-`** sesuai format pada bagian 3.7. Ditambahkan satu fungsi `soal_id()` di `soal_generator/generator.py`, dan 36 titik pembentukan id dialihkan ke sana | Sebelumnya id soal mewarisi awalan indikator, sehingga 3.480 id soal berawalan `IND-` dan bertentangan dengan format yang didokumentasikan. Kini awalan punya satu sumber tunggal |
| 25 | generator + data | Ditambahkan fungsi `seed_base()`; 35 titik seed pengacak dipangkalkan pada jalur identitas **tanpa** awalan tingkat (`reg_key` dikecualikan karena ia kunci identitas, bukan seed) | Seed sebelumnya memuat id indikator utuh, sehingga pergantian awalan mengubah pilihan kombinasi parameter dan **mengubah isi 3.381 soal**. Sesudah perubahan ini, isi soal tidak lagi terpengaruh perubahan skema awalan id. Isi soal berubah satu kali pada revisi ini, lalu stabil |
| 26 | hierarki | Ditambahkan bagian **3.9 Awalan identitas dan jaminan keunikan global** (glosarium keempat awalan, jaminan keunikan, dan tiga syarat yang wajib dijaga) serta **aturan 9, 10, dan 11** pada bagian 4 | Arti awalan `IDR`/`SOA` tidak pernah tertulis, dan keunikan global belum pernah dinyatakan sebagai jaminan beserta syaratnya. Keunikan diuji pada simulasi 6 mapel × 3 fase × 2 kelas: 720 id indikator dan 28.800 id soal, nol duplikat, nol irisan |
| 27 | hierarki | Ditambahkan **format identitas ATP** (§3.2) dan **format identitas TP** (§3.3); glosarium §3.9 diperluas dari 4 awalan menjadi **6 awalan** (`CP-`, `ATP-`, `TP-`, `KM-`, `IDR-`, `SOA-`) lengkap dengan segmen; jaminan keunikan global diperluas ke seluruh enam tingkat; catatan §3.9 dikoreksi — pembeda jenis entitas adalah **awalan**, bukan jumlah segmen; aturan 10 diperbarui menambahkan `CP`, `ATP`, `TP` ke daftar kata terpesan | Dua dari enam tingkat — ATP dan TP — sama sekali tidak mempunyai format identitas. Tanpa format itu, kode TP bare (misal `B.2`) tidak ambigu hanya di dalam satu mapel-fase-kelas; tujuh kode dipakai ulang di Kelas 1 dan Kelas 2 dengan isi berbeda. Format `TP-{mapel}-{fase}-K{kelas}-{kode_tp}` menjamin id TP unik secara global. Keunikan diuji pada simulasi 6 mapel × 3 fase × 2 kelas: 36 ATP, 180 TP — nol duplikat |

**Belum diselesaikan dan masih menunggu keputusan:** urutan ATP Kelas 1 menempatkan `B.3` (urutan, komposisi, dekomposisi, nilai tempat sampai 20) pada posisi 2, sebelum `B.2` (membaca dan menulis bilangan sampai 20) pada posisi 3. Bagian 3.2 melisensikan urutan kode TP yang tidak naik secara numerik, sehingga ini sah secara aturan, tetapi perlu dipastikan memang dikehendaki secara pedagogis.

### 28 November 2026 — audit generator soal dan perbaikannya

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 28 | generator + data | `build_bangun_berlabel` kini menuliskan `orientasi` ke soal dan ke deskripsi gambar | Varian ke-3 pada kombinasi parameter di-unpack lalu dibuang, sehingga sepuluh kombinasi berbeda runtuh menjadi satu soal yang sama. Akibatnya **63 soal identik di dalam jenis yang sama** pada `G.1-KM03` dan `G.2-KM02`, melanggar aturan anti-duplikasi bagian 3.7. Sesudah perbaikan: nol |
| 29 | generator + data | `build_sortir_atribut` ditulis ulang dan `space_sortir` memisahkan kategori dari benda konteks; kelompok dijaga minimal tiga | Pertanyaan menanyakan benda tetapi pilihan berisi nama kelompok, sehingga soal tidak terjawab; benda konteks ikut terbaca sebagai kategori ("Kelompok bola"); dan **42 soal hanya berpilihan dua**, bukan a/b/c seperti definisi metode Otomatis |
| 30 | generator + data | `atribut_lanjut` dialihkan dari `space_sortir`/`build_sortir_atribut` ke `space_pola`/`build_pola_visual` | Indikator `A.4-KM02` berbunyi "menentukan unsur **berikutnya** dari pola", dan `spesifikasi_gambar_soal.md` sudah menuliskan "Deret benda berpola 4–6 elemen + 1–2 kotak kosong di akhir". Generator justru menghasilkan soal pengelompokan. Dokumen yang benar, generator yang menyimpang |
| 31 | generator + data | `space_pola` menghormati parameter `atribut` melalui tabel `_ATRIBUT_POOL` yang baru | Indikator `A.4-KM01` dan `A.4-KM02` memberi atribut bentuk, ukuran, atau campuran, tetapi ruang parameter selalu memakai warna |
| 32 | generator + data | `tambah_penjelasan` memisahkan PGT (menerima `penjelasan_konsep`) dari PYN (menerima `penerapan_nyata`) | Bagian 3.7 menetapkan PGT didahului penjelasan konsep dan PYN menerima perluasan sesudahnya, dan docstring kedua fungsi penghasilnya sudah menyatakan pembagian itu. Kenyataannya kedua jenis menerima kedua field dari fungsi yang sama, sehingga **683 dari 870 pasangan bernomor sama berisi penjelasan identik**. Sesudah perbaikan: nol |
| 33 | generator | Catatan anti-duplikasi di registry selalu direset per indikator, tidak lagi hanya saat `--force` | Registry menyimpan seluruh kombinasi terpakai, sedangkan keempat puluh soal satu indikator selalu dibentuk ulang sekaligus. Menjalankan `generate_all.py` tanpa `--force` sesudah satu berkas hilang menghasilkan **19 pasangan indikator-jenis tanpa soal sama sekali** dan 13 pasangan berisi 1–9 soal. Diuji ulang sesudah perbaikan: berkas yang dihapus dibentuk kembali identik |
| 34 | generator + data | `save_soal_json` menuliskan `metode_penilaian` pada tiap berkas soal | Bagian 1 menetapkan metode penilaian sebagai salah satu dari tiga atribut soal, tetapi field `penilaian` di `config.json` tidak pernah dibaca generator dan tidak pernah sampai ke data. Metode hanya tersirat dari ada atau tidaknya `pilihan` dan `rubrik` |
| 35 | generator | `save_registry` mengurutkan kunci dan isinya | Seluruh 348 daftar berubah urutan setiap kali generator dijalankan karena dibentuk dari himpunan, sehingga `registry.json` selalu tampak berubah walau isinya sama |
| 36 | generator + data | Lima masukan yang diterima lalu dibuang kini dipakai: `teks` (kalimat matematika) di `build_dua_kumpulan_operasi`, `nama_fraksi` di `build_teks_pecahan`, `panjang` di `build_pola_lengkap`, `variasi` di `build_nama_bilangan`, dan docstring salah tempat di `make_pilihan_angka` dibetulkan | `nama_fraksi` paling berdampak: TP `B.8` justru tentang istilah "setengah" dan "seperempat", tetapi istilah itu dihitung lalu dibuang sehingga tidak pernah muncul di soal cerita. `variasi: lambang_ke_nama` pada `B.2-KM02-I02` juga tidak pernah dihormati, sehingga arah bacanya terbalik |
| 37 | spesifikasi | Baris `A.1-KM01`, `A.1-KM02`, dan `A.1-KM03` pada `spesifikasi_gambar_soal.md` diubah dari mewajibkan neraca selalu seimbang menjadi menetapkan kedudukan lengan **mengikuti soal**: horizontal bila kedua nilai sama, miring bila berbeda | Spesifikasi lama berbunyi "Neraca harus tampak seimbang (lengan horizontal, bukan miring)", sedangkan 24 dari 40 soal `A.1-KM01` bergambar neraca miring. Neraca miring justru diperlukan untuk mengajarkan makna tanda `=`: anak harus melihat keadaan tidak setara untuk mengenali keadaan setara. Data terbukti konsisten — seimbang tepat ketika nilai kiri sama dengan nilai kanan, nol pelanggaran — sehingga spesifikasinya yang dikoreksi, bukan datanya |

Seluruh 3.480 soal dibentuk ulang sesudah perbaikan 28–36. Determinisme diuji kembali: 87 dari 87 indikator menghasilkan isi yang identik pada pembentukan berulang. Isi soal untuk jenis DIA dan CU pada indikator yang tidak disasar tetap identik bita per bita, dan PGT serta PYN hanya berbeda pada field yang sengaja dipindahkan.

**Belum diselesaikan dan masih menunggu keputusan:**

1. `build_pengukuran` menerima `soal_type` lalu membuangnya, sehingga enam indikator pengukuran memakai satu pertanyaan yang sama, "Berapa panjang {benda} dalam satuan {satuan}?". Hanya `P.2-KM02` yang memang menanyakan itu. `P.5-KM01` dan `P.5-KM03` berbunyi **berat**, `P.5-KM02` dan `P.5-KM03` meminta **estimasi**, dan `P.2-KM01` meminta **cara mengukur**, sedangkan `P.1-KM02` meminta perbandingan dua benda terhadap acuan yang sama. Terdampak 200 soal pada 5 indikator.
2. `space_neraca_miring`, `space_dua_neraca`, dan `space_simpel` mengabaikan `jenis_params`, sehingga keempat jenis soal memakai ruang parameter yang sama dan CU tidak lebih kompleks daripada DIA seperti disyaratkan bagian 3.7.
3. Sisa 109 soal berisi duplikat, 38 di antaranya karena `config.json` memberi `G.1-KM03` (Kelas 1) dan `G.2-KM02` (Kelas 2) parameter DIA, PGT, dan PYN yang identik.
4. Kategori kecakapan berpikir (17 Kategori I, 60 Kategori II, 10 Kategori III) hanya tercatat di `audit_stimulus_soal.md`, tidak ada di `config.json` maupun di data soal, sehingga data tidak dapat diperiksa atau disaring per kategori.
5. Tujuh ratus dua puluh soal pada 18 indikator Kelas 2 masih berupa rangka dengan catatan "TODO: implementasi konten lengkap".
6. Dua berkas HTML di `soal/` memuat salinan data soalnya sendiri yang sudah usang sejak sebelum audit ini — `IDR-MTK-A-K1-B.1-KM01-I01-futuristik-fixed.html` memuat `benda: apel, n: 3` untuk soal DIA-01 sedangkan datanya `kelereng, 5`.

### 28 November 2026 — pengisian 18 indikator Kelas 2 yang masih berupa rangka

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 38 | generator + data | Ditulis 18 pasang fungsi ruang parameter dan pembangun soal untuk `kalimat_bersesuaian`, `pecahan_gambar_tulis`, `bangun_koleksi`, `bangun_susun`, `bangun_bagi`, `bangun_ruang_grid`, `bangun_ruang_benda`, `bangun_ruang_berlabel`, `bangun_ruang_ciri`, `bangun_ruang_detail`, `bangun_ruang_koleksi`, `posisi_relatif`, `denah_grid`, `durasi_aktivitas`, `turus_piktogram`, `sortir_kategori`, `data_turus`, dan `data_piktogram`, beserta entri deskripsi gambar, penjelasan konsep PGT, dan penerapan nyata PYN untuk masing-masing | Delapan belas jenis soal ini tidak pernah terdaftar pada dispatch, sehingga jatuh ke `space_simpel`/`build_simpel` dan menghasilkan **720 soal berupa rangka** bertanda "TODO: implementasi konten lengkap" — 21 persen dari seluruh bank soal. Setiap soal baru diturunkan dari tiga acuan sekaligus: bunyi indikator pada bagian 6.2, baris spesifikasi gambarnya, dan `jenis_params` pada `config.json`. Sesudah perbaikan: nol soal rangka; soal berpilihan menjadi 2.640 (tepat 66 indikator Otomatis × 40) dan soal berubrik menjadi 840 (tepat 21 indikator Orang tua × 40) |
| 39 | generator | Empat koreksi yang ditemukan saat pengujian hasil nomor 38: urutan arah pada `denah_grid` dibangun ulang memakai hasil kali Kartesius dengan penyaring tanpa langkah berbalik dan titik akhir wajib berbeda dari titik awal; ruang parameter `bangun_susun`, `bangun_bagi`, dan `durasi_aktivitas` diperluas dengan sumbu orientasi dan pergeseran durasi; `posisi_relatif` memisahkan benda beralas untuk relasi *di atas* dan *di bawah*; rubrik `bangun_ruang_detail` menangani unsur bernilai nol secara tersendiri | Cara pertama membangun urutan arah hanya menghasilkan putaran penuh, sehingga untuk empat langkah rute selalu kembali ke titik awal dan soal menjadi hampa (*"mulai A4, ke atas, ke bawah"* berhenti di A4). Tiga ruang parameter hanya memuat 4–5 kombinasi padahal dibutuhkan 10. `posisi_relatif` menghasilkan susunan tidak wajar seperti "topi di atas jendela". Rubrik `bangun_ruang_detail` meminta anak menunjuk permukaan lengkung pada kubus yang tidak memilikinya |

Sesudah nomor 38 dan 39, seluruh 348 pasangan indikator-jenis memiliki sekurang-kurangnya sepuluh kombinasi parameter dan nol kombinasi ganda di dalam ruangnya, sehingga generator tidak pernah mencetak peringatan kekurangan kombinasi. Determinisme diuji kembali: 87 dari 87 indikator menghasilkan isi identik pada pembentukan berulang. Stimulus seluruh 3.480 soal tetap cocok dengan `audit_stimulus_soal.md`, dan metode penilaian cocok pada ketiga sumber — data, `config.json`, dan dokumen audit.

**Catatan untuk spesifikasi gambar:** baris `B.5-KM03` dan `G.5-KM01` pada `spesifikasi_gambar_soal.md` menyebut empat pilihan `(a/b/c/d)`, sedangkan definisi metode Otomatis pada bagian 1 berkas ini, pada `audit_stimulus_soal.md` bagian 3.3, dan pada `keputusan_arsitektur.md` bagian 1 seluruhnya menyebut tiga pilihan `(a/b/c)`. Soal dibentuk dengan tiga pilihan mengikuti ketiga definisi tersebut; kedua baris spesifikasi itu perlu diselaraskan.

### 28 November 2026 — indikator pengukuran dan parameter jenis yang terabaikan

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 40 | generator + data | `build_pengukuran` dipecah menjadi lima pembangun tersendiri — `build_pengukuran_hitung`, `build_pengukuran_cara`, `build_pengukuran_acuan`, `build_neraca_satuan`, dan `build_perkiraan` — beserta ruang parameter baru `space_pengukuran_acuan`, serta entri deskripsi gambar, penjelasan konsep, dan penerapan nyata tersendiri untuk masing-masing | Fungsi lama menerima `soal_type` lalu membuangnya, sehingga **enam indikator memakai satu pertanyaan yang sama**, "Berapa panjang {benda} dalam satuan {satuan}?". Hanya `P.2-KM02` yang memang menanyakan itu. `P.5-KM01` dan `P.5-KM03` berbunyi **berat** tetapi ditanya panjang; `P.5-KM02` dan `P.5-KM03` meminta **estimasi** tetapi ditanya nilai pasti; `P.2-KM01` meminta **cara mengukur** tetapi ditanya hasilnya; dan `P.1-KM02` meminta perbandingan **dua** benda terhadap acuan yang sama tetapi hanya ditanya satu benda. Terdampak 200 soal pada lima indikator. Spesifikasi gambar untuk keenam indikator itu sejak awal sudah benar — generatornya yang menyimpang |
| 41 | generator + data | `space_neraca_miring` dan `space_dua_neraca` kini membaca `jenis_params`; ditambahkan `space_perbandingan_benda` untuk `perbandingan_panjang`; `build_perbandingan_panjang`, `build_neraca_miring`, dan `build_dua_neraca` kini memakai kombinasi parameter yang diberikan | Ketiga ruang parameter itu mengabaikan `jenis_params` sepenuhnya, sehingga `selisih` (jelas, sedang, kecil) pada `P.1-KM01` dan `P.3-KM01` serta `relasi` (A>B, A<B, mixed_transitif) pada `P.3-KM02` tidak pernah berpengaruh, dan keempat jenis soal memakai ruang yang sama sehingga CU tidak lebih kompleks daripada DIA seperti disyaratkan bagian 3.7. Lebih jauh, `build_perbandingan_panjang` dan `build_neraca_miring` membuang kombinasi yang diberikan dan membangkitkan nilainya sendiri dengan pengacak terpisah berbasis nomor soal, sehingga catatan anti-duplikasi di registry tidak berpengaruh apa pun pada keduanya. `build_dua_neraca` juga selalu menetapkan rantai "A lebih berat dari X lebih berat dari B" dan menanyakan benda **paling** berat, padahal indikatornya meminta hubungan berat antara **dua** benda melalui acuan yang sama |
| 42 | generator + data | `make_pilihan_angka` menerima batas bawah `n_min`; kelima pembangun pengukuran memakai `n_min=1` | Pengecoh bernilai nol muncul pada soal pengukuran, misalnya pilihan "0" untuk pertanyaan berapa satuan panjang sebuah pensil — panjang atau berat sebanyak nol satuan tidak masuk akal. Batas bawah tidak dipasang menyeluruh karena nol adalah jawaban yang sah pada 26 soal aritmetika, dan batasnya dijaga agar tidak pernah menyingkirkan jawaban benar |
| 43 | generator | Dibersihkan sisa masukan yang tidak terpakai: parameter `pembagi` pada `build_pecahan_benda`, `build_pecahan_kumpulan`, dan `build_teks_pecahan` (nilainya sudah dibawa kombinasi parameter), variabel `pembagi` pada `build_soal`, serta tiga variabel lokal menganggur pada `_penjelasan_pgt`, `_penerapan_nyata_pyn`, dan `_deskripsi_gambar`; berat kedua benda kini ikut ditulis pada `build_neraca_miring` | Audit dengan penelusuran sintaks pertama kali hanya memeriksa variabel yang di-assign, bukan parameter yang diterima, sehingga kelas galat seperti `soal_type` yang dibuang pada nomor 40 lolos dari pemeriksaan. Sesudah pemeriksaan diperbaiki, nol fungsi menyisakan parameter atau variabel yang tidak terbaca |

Seluruh 3.480 soal dibentuk ulang. Sesudah nomor 40 sampai 43: nol soal rangka, nol duplikat di dalam jenis yang sama, nol soal berpilihan selain a/b/c, nol jawaban di luar pilihannya, stimulus seluruh soal tetap cocok dengan `audit_stimulus_soal.md`, dan metode penilaian cocok pada ketiga sumber. Sebaran posisi jawaban benar tetap berimbang pada 879, 908, dan 853 untuk pilihan a, b, dan c. Determinisme diuji kembali: 87 dari 87 indikator menghasilkan isi identik pada pembentukan berulang.

**Belum diselesaikan dan masih menunggu keputusan:**

1. Delapan puluh enam soal masih berisi duplikat, seluruhnya lintas jenis atau lintas indikator dan nol di dalam satu jenis. Penyebabnya ada pada `config.json`, bukan pada generator: rentang `jenis_params` antar jenis saling tumpang tindih, dan `G.1-KM03` Kelas 1 diberi parameter DIA, PGT, serta PYN yang identik dengan `G.2-KM02` Kelas 2.
2. Pengecoh bernilai nol masih mungkin muncul di luar konteks pengukuran, misalnya pada soal membilang benda yang tampak di gambar. Nilai nol di sana lemah sebagai pengecoh meskipun tidak salah secara matematis.
3. Kategori kecakapan berpikir (17 Kategori I, 60 Kategori II, 10 Kategori III) masih hanya tercatat di `audit_stimulus_soal.md`.
4. Dua baris spesifikasi yang menyebut empat pilihan, sebagaimana dicatat di atas.
5. Dua berkas HTML usang di `soal/` sebagaimana dicatat pada revisi sebelumnya; keduanya telah dihapus pengguna pada 28 November 2026 bersama seluruh berkas JSON, lalu berkas JSON dibentuk kembali oleh generator sedangkan kedua HTML tidak, karena bukan keluaran generator.

### 28 November 2026 — duplikasi antar jenis dan antar indikator

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 44 | generator | Catatan anti-duplikasi diganti: `alokasi_kombinasi()` membagikan kombinasi parameter sekali saja untuk seluruh bank soal, dikunci per **keluarga isi** (`keluarga_isi()`) dan dibagikan dengan pencarian jalur penambah (`_pasangkan()`) | Kunci lama `{indikator}:{jenis}` hanya mencegah duplikat **di dalam** satu pasangan indikator-jenis, sehingga duplikasi antar jenis dan antar indikator — yang justru dilarang bagian 3.7 aturan 1 — tidak pernah tercegah. Kuncinya juga tidak boleh berupa `soal_type`, karena beberapa soal_type berbagi satu pembangun: `pola_salin`, `pola_lanjut`, dan `atribut_lanjut` seluruhnya memakai `build_pola_visual`, sehingga kombinasi yang sama menghasilkan soal yang sama meski soal_type-nya tertulis berbeda. Pengambilan berurutan juga tidak cukup: pasangan yang dilayani terakhir kehabisan pilihan padahal keluarganya masih punya kombinasi bebas, dan pengujian menunjukkan 200 soal gagal terbentuk dengan cara itu sedangkan pencarian jalur penambah menutup seluruh 348 pasangan |
| 45 | generator + config | Ruang parameter enam keluarga diperlebar dengan sumbu yang diambil dari rumusan indikatornya sendiri: `bangun_berlabel` memakai **ciri yang ditanyakan** (`_CIRI_BANGUN`, daftar terpisah untuk Kelas 1 dan Kelas 2); `kartu_angka_tersebar` memasukkan **arah urutan** ke kombinasi; `subitasi` memasukkan **susunan** (pola dadu, sebaris, acak); `pecahan_benda` memasukkan **bagian yang diarsir**; `pecahan_gambar_tulis` memasukkan **sumber** (nama atau gambar) dan **wadah** (benda utuh atau kumpulan benda) | Keenam keluarga tidak memiliki cukup kombinasi untuk jumlah soal yang dimintanya — kurang 72 kombinasi seluruhnya, terbesar 41 pada `bangun_berlabel` yang hanya punya 39 kombinasi untuk 80 soal. Setiap sumbu baru sudah tertulis di rumusan indikatornya dan sebelumnya tidak pernah dipakai: `B.3-KM01` menyebut pengurutan "dari bilangan terkecil ke terbesar **atau** dari bilangan terbesar ke terkecil" tetapi arah turun tidak pernah ditanyakan karena templat pertanyaan dipilih dari **nomor soal**, bukan dari kombinasi, sehingga catatan anti-duplikasi tidak mengendalikannya; `G.1-KM03` dan `G.2-KM02` menyebut beberapa ciri sekaligus beserta frasa "sesuai dengan ciri yang ditanyakan"; `B.9-KM02` menyebut dua sumber dan dua wadah |
| 46 | generator + config | Lima indikator yang ruang gabungan empat jenisnya kurang dari 40 diperlebar: `angka_tunggal` Kelas 1 memakai **media** tempat lambang ditulis; `nama_bilangan` Kelas 1 memakai **cara penyajian** nama; `nilai_tempat_blok` pada `B.3-KM02` memakai **bagian-bagian bilangan** yang digabungkan beserta cara penyajiannya, dengan pembangun tersendiri `_build_komposisi_bilangan`; `tabel_nilai_tempat` menambah pertanyaan **nilai yang diwakili** suatu angka menurut tempatnya; `sortir_kategori` memakai **dasar pengelompokan** (`_DASAR_SORTIR`: jenis benda, warna, ukuran, bentuk) | Syarat kecukupan bukan hanya pada tingkat keluarga tetapi juga pada tingkat indikator: empat jenis satu indikator membutuhkan 40 kombinasi berbeda dari ruang gabungannya sendiri. `B.3-KM02` adalah kasus terburuk — keempat jenisnya diberi `jenis_params` yang **identik**, sehingga ruang gabungannya hanya 10 kombinasi untuk 40 soal, dan CU sama sekali tidak lebih kompleks daripada DIA. Dua perluasan sekaligus menutup kekosongan isi: `B.3-KM02` menanyakan "penggabungan bagian-bagian bilangan" tetapi bagian-bagiannya tidak pernah masuk kombinasi, dan `B.3-KM04` beserta `B.3-KM03` meminta anak "menentukan nilai yang diwakili setiap angka berdasarkan posisi tempatnya" tetapi pertanyaan itu tidak pernah dibentuk — yang ditanyakan hanya angkanya, bukan nilainya |
| 47 | generator + config | Lima indikator pola Kelas 2 memakai sumbu **ragam** (pola berulang dan pola bertumbuh) dan **jenis unsur**; ditambahkan `_deret_pola()` dan `_UNSUR_POLA`; `build_pola_visual` menanyakan banyaknya unsur pada kelompok berikutnya untuk pola bertumbuh | Seluruh rumusan A.3 dan A.4 Kelas 2 menutup keduanya — "baik berupa pola berulang **maupun pola visual bertumbuh sederhana**" — sedangkan rumusan Kelas 1 hanya menyebut pola berulang. Pola bertumbuh sebelumnya tidak pernah dibentuk sama sekali. Tanpa pembeda ini, `A.3-KM01` Kelas 1 beserta `A.3-KM01` dan `A.3-KM02` Kelas 2 diberi `jenis_params` yang identik, sehingga ketiganya berebut ruang yang sama dan 30 soal DIA harus diambil dari 20 kombinasi. Ragam ditetapkan per jenis, bukan dicampur dalam satu jenis, karena bagian 3.7 meminta kompleksitas DIA "seragam di antara kesepuluh soal"; CU dibuat bertumbuh agar lebih kompleks daripada DIA |
| 48 | config | `G.2-KM02` Kelas 2 tidak lagi memakai persegi, persegi panjang, dan segitiga seperti Kelas 1, melainkan empat kelompok bangun yang menanjak: bangun dasar dengan ciri Kelas 2, keluarga **segiempat** di luar persegi (jajar genjang, trapesium, layang-layang, belah ketupat), **segi banyak sederhana** (segi lima sampai segi delapan), dan campurannya | Rumusan `G.2-KM02` mencakup "segitiga, **segiempat, segi banyak sederhana**, dan lingkaran", sedangkan rumusan `G.1-KM03` Kelas 1 hanya mencakup segitiga, persegi, persegi panjang, dan lingkaran. Config memberi keduanya parameter DIA, PGT, dan PYN yang identik, sehingga Kelas 2 mengerjakan bahan Kelas 1 dan 73 soal kedua indikator itu identik. Daftar ciri yang terpisah untuk kedua kelas sekaligus membuat soal keduanya tidak mungkin bertabrakan meskipun bangunnya sama |
| 49 | generator + config | Unsur **suara** dan **gerakan** tidak dipakai pada pola Kelas 2, hanya gambar dan warna | Rumusan A.3 Kelas 2 memang menyebut unsur "gambar, warna, suara, gerakan", tetapi jenis stimulus indikator-indikator itu adalah **Gambar**, dan bagian 3.7 menetapkan jenis stimulus sama di seluruh 40 soal turunan satu indikator. Pola bunyi tidak dapat disajikan sebagai gambar, sehingga memakainya akan melanggar aturan stimulus. Bila unsur suara dan gerakan hendak dipakai, jenis stimulus indikatornya perlu diputuskan lebih dahulu |
| 50 | generator + data | **Kategori kecakapan berpikir** masuk ke `config.json` untuk seluruh 87 indikator dan ditulis sebagai `kategori_kecakapan` pada setiap berkas soal | Sebelumnya kategori hanya ada di dokumen, sehingga data tidak dapat diperiksa atau disaring per kategori. Catatan terbuka sebelumnya menyebut kategori hanya tercatat di `audit_stimulus_soal.md`; pemeriksaan ulang menunjukkan kategori ada di **kedua** dokumen — bagian 6.2 berkas ini dan `audit_stimulus_soal.md` — dan keduanya sepakat pada seluruh 87 indikator dengan sebaran 17, 60, dan 10. Nilai di config diambil dari bagian 6.2 berkas ini dan diuji sama dengan dokumen audit. Kategori dicatat satu kali per berkas, bukan per soal, karena bagian 3.7 menetapkan kategori tetap sama di seluruh 40 soal |
| 51 | spesifikasi | Baris `B.5-KM03` dan `G.5-KM01` pada `spesifikasi_gambar_soal.md` diselaraskan dari empat pilihan `(a/b/c/d)` menjadi tiga pilihan `(a/b/c)` | Definisi metode Otomatis pada bagian 1 berkas ini, pada `audit_stimulus_soal.md` bagian 3.3, dan pada `keputusan_arsitektur.md` bagian 1 seluruhnya menyebut tiga pilihan, dan soal kedua indikator itu memang dibentuk dengan tiga pilihan. Kedua baris spesifikasi adalah satu-satunya tempat yang menyebut empat |
| 52 | spesifikasi | Tujuh belas baris `spesifikasi_gambar_soal.md` diselaraskan dengan sumbu kombinasi yang baru, masing-masing menyebut field soal yang menentukan isi gambarnya | Spesifikasi gambar adalah kontrak bagi yang menggambar; bila sumbu baru tidak tercantum, gambar yang dibuat tidak akan sesuai soalnya. Tiga baris sebelumnya juga menyesatkan: `B.3-KM02` masih menyebut diagram nilai tempat padahal soalnya kini tentang penggabungan bagian; `B.3-KM04` dan `B.3-KM03` menyebut "satu sel kosong sebagai jawaban" padahal kedua sel selalu terisi; dan baris pecahan tidak menyatakan bahwa pembagian yang **tidak** sama besar wajib digambar tidak sama besar, padahal justru ketidaksamaan itu yang harus dikenali anak |
| 53 | generator + data | `build_subitasi` dan `build_kumpulan_kartu` memakai `n_min=1` pada `make_pilihan_angka` | Pengecoh bernilai nol muncul pada soal yang menanyakan banyaknya benda yang tampak di gambar. Nol bukan pengecoh yang masuk akal ketika bendanya terlihat. Batas bawah tidak dipasang pada soal aritmetika, nilai tempat, maupun koleksi bangun, karena di sana nol adalah nilai yang sah |
| 54 | generator | Koreksi yang ditemukan saat membaca hasil pembentukan: rubrik `build_bangun_berlabel` ditulis ulang agar berpredikat ("bangun ini **memiliki** 4 sisi", bukan "bangun ini 4 sisi") dan menangani bangun berbatas lengkung secara tersendiri; `_build_komposisi_bilangan` tidak lagi meminta lambang bilangan dituliskan berdampingan; pertanyaan nilai yang diwakili tidak lagi menyebutkan angkanya; `space_pola` menetralkan tipe pola pada ragam bertumbuh; `_deskripsi_gambar` diperbaiki untuk delapan jenis soal; `_ANGGOTA_DATA` yang tidak lagi terpakai dihapus | Kalimat tanpa predikat terbaca janggal bagi orang tua yang membacakannya. Lingkaran diminta ditampilkan "dengan sisi dan sudut terlihat jelas" dan diminta dibandingkan panjang sisinya, padahal tidak memiliki keduanya. Menuliskan "8" dan "9" berdampingan terbaca sebagai 89, bukan sebagai dua bagian yang harus digabungkan. Pertanyaan "Angka 4 berada di kolom Satuan, berapa nilai yang diwakili angka itu?" menjawab dirinya sendiri. Pada ragam bertumbuh, tipe AB dan AABB menghasilkan deret yang sama persis sehingga dua kombinasi berbeda menjadi dua soal yang identik. Deskripsi gambar `B.3-KM02` membaca field lama dan berbunyi "**0** batang puluhan dan **0** kubus satuan" untuk seluruh 40 soalnya |

Seluruh 3.480 soal dibentuk ulang. Sesudah nomor 44 sampai 54, diukur pada data proyek: **nol soal berisi duplikat** — tidak di dalam satu jenis, tidak antar jenis dalam satu indikator, dan tidak antar indikator — dari sebelumnya 317 soal dalam 144 kelompok. Seluruh 348 pasangan indikator-jenis menerima sepuluh kombinasi berbeda sehingga generator tidak mencetak peringatan kekurangan kombinasi. Nol soal rangka, nol soal berpilihan selain a/b/c, nol jawaban di luar pilihannya, nol soal berpilihan yang sekaligus berubrik, dan nol pengecoh bernilai nol pada soal pengukuran maupun soal membilang benda. Stimulus seluruh soal tetap cocok dengan `audit_stimulus_soal.md` dan metode penilaian cocok pada ketiga sumber. Kategori kecakapan berpikir pada data cocok dengan kedua dokumen pada seluruh 87 indikator. Sebaran posisi jawaban benar tetap berimbang pada 885, 885, dan 870 untuk pilihan a, b, dan c. Determinisme diuji kembali: 87 dari 87 indikator menghasilkan isi identik pada pembentukan berulang, dan penyemaian tetap tidak bergantung pada awalan id.

**Keputusan pengguna:** kedua berkas HTML usang di `soal/` tidak dibuat ulang. Tampilan soal akan dikerjakan di aplikasi, bukan sebagai berkas HTML lepas, sehingga butir ini ditutup.

**Belum diselesaikan dan masih menunggu keputusan:**

1. `pola_salin` pada `A.3-KM01` Kelas 2 dan `pola_visual` pada `A.3-KM01` Kelas 1 keduanya meminta anak **menyusun kembali** pola yang dicontohkan, tetapi keduanya memakai `build_pola_visual` yang menanyakan unsur pengisi kotak kosong — tugas melanjutkan pola, yaitu tugas `A.3-KM02`. Memisahkannya berarti menambah pembangun tersendiri untuk tugas menyalin.
2. `pola_buat` pada `A.3-KM03` Kelas 2 meminta anak **menghasilkan** pola berdasarkan aturan, tetapi memakai `build_pola_lengkap` yang meminta anak **mendeskripsikan** aturan pola — tugas `A.4-KM01`.
3. Urutan ATP Kelas 1 menempatkan `B.3` sebelum `B.2`.
4. `space_simpel` masih menyisakan parameter `jenis_p` yang tidak terpakai sebagai jalur cadangan, sekarang seluruh jenis soal sudah terdaftar pada dispatch.

### 29 November 2026 — tugas pola yang tertukar antar indikator

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 55 | generator | Ditambahkan `build_pola_susun` beserta pembantunya `_unit_dasar()` dan `_rusak_deret()`; `pola_visual` (`A.3-KM01` Kelas 1) dan `pola_salin` (`A.3-KM01` Kelas 2) dialihkan ke sana dari `build_pola_visual` | Kedua indikator meminta anak **menyusun** urutan sesuai pola yang dicontohkan — Kelas 1 "menempatkan setiap benda pada posisi yang sesuai dengan keteraturan pola tersebut", Kelas 2 "menghasilkan unsur dan urutan yang sesuai dengan contoh secara tepat". Yang dibentuk generator justru pertanyaan "Elemen apa yang mengisi kotak kosong pada pola ini?", yaitu tugas **melanjutkan** pola, milik `A.3-KM02`. Bentuk yang sekarang: contoh satu unit pola disajikan, lalu anak memilih satu dari tiga susunan lengkap yang mengikuti contoh itu, tanpa posisi yang dikosongkan. Pengecohnya dibangkitkan dari beberapa cara perusakan lalu diambil dua yang benar-benar berbeda, karena satu cara saja tidak selalu menghasilkan susunan yang berbeda — menukar dua unsur terakhir pada pola AABB, misalnya, mengembalikan susunan yang semula. Satu pengecoh menyimpang di posisi tengah dan satu di posisi akhir, supaya anak harus memeriksa seluruh susunan dan bukan hanya posisi terakhirnya. Terdampak 80 soal pada dua indikator |
| 56 | generator + spesifikasi | Ditambahkan `build_pola_buat` beserta pembantunya `_rumus_aturan()`; `pola_buat` (`A.3-KM03` Kelas 2) dialihkan ke sana dari `build_pola_lengkap`. Baris spesifikasi indikator itu dipulihkan agar polanya tidak ditampilkan | Indikatornya meminta anak "menerapkan aturan keteraturan secara konsisten untuk **menghasilkan** pola ... berdasarkan unsur yang tersedia", sedangkan `build_pola_lengkap` menampilkan polanya lalu meminta anak **mendeskripsikan** aturannya — tugas `A.4-KM01`. Keduanya bahkan bertolak belakang pada stimulusnya: untuk menghasilkan pola, polanya justru tidak boleh tampak. Sekarang yang disediakan hanya aturannya, dibacakan orang tua, beserta kotak bahan berisi unsur yang tersedia dan area kosong untuk disusun; satu unsur di luar aturan disertakan agar anak benar-benar memilih. Baris spesifikasi `A.3-KM03` Kelas 2 sebelum nomor 52 sudah benar menyebut "kotak bahan" dan "area kosong untuk anak menyusun polanya sendiri" — nomor 52 yang menimpanya mengikuti perilaku generator yang salah, dan kekeliruan itu dipulihkan di sini. Terdampak 40 soal |

Seluruh 3.480 soal dibentuk ulang. Pemisahan ini juga memecah satu keluarga anti-duplikasi menjadi empat yang sejalan dengan tugasnya: `pola_susun` (menyusun), `pola_lanjut` (melanjutkan), `pola_lengkap` (mendeskripsikan), dan `pola_buat` (menghasilkan). Penjelasan konsep PGT dan penerapan nyata PYN untuk keempatnya dipisahkan pula, karena naskah yang lama seluruhnya berbunyi "kita bisa menebak elemen berikutnya" — tepat hanya untuk tugas melanjutkan. Tiga baris spesifikasi gambar diselaraskan.

Sesudah nomor 55 dan 56, diukur pada data proyek: 87 berkas, 3.480 soal, 3.480 id unik, nol duplikat isi, nol soal rangka, nol soal berpilihan selain a/b/c, nol jawaban di luar pilihannya, dan nol soal berpilihan yang sekaligus berubrik. Seluruh 348 pasangan indikator-jenis tetap menerima sepuluh kombinasi berbeda. Stimulus seluruh soal tetap cocok dengan `audit_stimulus_soal.md`, metode penilaian cocok pada ketiga sumber, dan kategori kecakapan berpikir cocok dengan kedua dokumen. Sebaran posisi jawaban benar 888, 884, dan 868 untuk pilihan a, b, dan c. Determinisme diuji kembali: 87 dari 87 indikator menghasilkan isi identik pada pembentukan berulang. Penelusuran sintaks tidak menemukan temuan baru — 48 temuan sebelum dan sesudah, seluruhnya parameter `cfg` pada tanda tangan seragam fungsi ruang parameter, yang lima di antaranya memang memakai parameter itu.

**Belum diselesaikan dan masih menunggu keputusan:**

1. Urutan ATP Kelas 1 menempatkan `B.3` sebelum `B.2`.
2. `space_simpel` masih menyisakan parameter `jenis_p` yang tidak terpakai sebagai jalur cadangan, sekarang seluruh jenis soal sudah terdaftar pada dispatch.
3. Unsur suara dan gerakan pada pola Kelas 2 belum dipakai karena jenis stimulus indikatornya adalah Gambar, sebagaimana dicatat pada nomor 49.

### 29 November 2026 — keputusan atas urutan ATP Kelas 1

**Keputusan pengguna:** urutan ATP Kelas 1 yang menempatkan `B.3` (urutan, komposisi, dekomposisi, nilai tempat sampai 20) pada posisi 2, sebelum `B.2` (membaca dan menulis bilangan sampai 20) pada posisi 3, **diterima sebagaimana adanya**. Urutan itu memang dikehendaki; tidak ada perubahan pada dokumen, `config.json`, maupun data. Bagian 3.2 sejak awal melisensikan urutan kode TP yang tidak naik secara numerik, sehingga butir ini ditutup tanpa tindakan.

**Belum diselesaikan dan masih menunggu keputusan:**

1. `space_simpel` dan `build_simpel` kini tidak terjangkau dari `config.json` mana pun — seluruh 63 `soal_type` yang dipakai sudah terdaftar pada kedua dispatch. Keduanya tinggal sebagai jalur cadangan yang, bila suatu saat ada `soal_type` baru ditambahkan ke config tanpa didaftarkan, akan menghasilkan 40 soal bertanda "TODO" secara diam-diam alih-alih menggagalkan pembentukan. Yang perlu diputuskan: jalur itu dipertahankan, atau diganti menjadi galat yang menghentikan generator agar salah konfigurasi langsung terlihat.
2. Unsur suara dan gerakan pada pola Kelas 2 belum dipakai, sebagaimana dicatat pada nomor 49. Kedelapan jenis stimulus yang dikenal proyek — Gambar, Kombinasi, Kalimat matematika, Lambang bilangan, Teks cerita, Data, Diagram, dan Tabel — seluruhnya visual, sehingga tidak ada jenis stimulus yang dapat menampung pola bunyi maupun pola gerakan. Memakainya menuntut penambahan jenis stimulus baru pada Lampiran A bagian 3.1 beserta baris panduan orang tua yang terdampak.

### 29 November 2026 — rumusan indikator A.3 Kelas 2 diselaraskan dengan KM-nya

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 57 | hierarki + audit + generator | Kata **gerakan** dihapus dari rumusan ketiga indikator `A.3` Kelas 2 (`A.3-KM01-I01`, `A.3-KM02-I01`, `A.3-KM03-I01`), sehingga ketiganya berbunyi "gambar, warna, suara, atau jenis unsur lainnya". Kutipan kata kunci pada `audit_stimulus_soal.md` untuk `A.3-KM01-I01` dan `A.3-KM02-I01` diganti dari "...gambar, warna, suara, gerakan..." menjadi "baik berupa pola berulang maupun pola visual bertumbuh sederhana". Kumpulan unsur `gerakan` dihapus dari `_UNSUR_POLA` di generator | Bagian 3.5 menetapkan seluruh indikator satu KM harus "bersama-sama mencakup KM **tanpa menambah kompetensi di luar KM**". Ketiga KM induknya — `KM-MTK-A-K2-A.3-01`, `-02`, dan `-03` — hanya menyebut "gambar, warna, **suara**, atau jenis pola lainnya"; kata "gerakan" tidak ada pada KM mana pun, tidak pada TP `A.3` Kelas 2, dan tidak pada CP. Jadi ketiga indikator menambah satu unsur di luar KM-nya, melanggar bagian 3.5. Penghapusan ini memulihkan keselarasan, bukan mengubah cakupan, sehingga tidak menyentuh CP maupun TP. Kutipan kata kunci di dokumen audit juga menyesatkan: ia mengutip justru frasa yang menyebut suara dan gerakan sebagai dasar menetapkan stimulus **Gambar** — padahal yang benar-benar mendasari adalah frasa lain pada rumusan yang sama, "pola **visual** bertumbuh sederhana" |

**Keputusan pengguna** (bagian 4 aturan 8 — perubahan rumusan kompetensi final menuntut keputusan yang berwenang): penghapusan kata "gerakan" dari ketiga rumusan indikator di atas disetujui. Dipertimbangkan pula, lalu **tidak** diambil, dua bentuk revisi lain: menuliskan jenis stimulus ke dalam rumusan indikator — ditolak karena bagian 1 dan bagian 3.5 menyatakan "stimulus adalah atribut soal, bukan atribut indikator" dan indikator hanya menentukan *jenis* stimulus; serta mempersempit rumusan menjadi unsur visual saja — ditolak karena indikator lalu tidak lagi mencakup KM-nya, sehingga revisinya harus naik ke KM dan seterusnya ke TP dan CP.

Tidak ada soal yang dibentuk ulang: generator tidak pernah memakai unsur gerakan, dan `config.json` hanya memakai `["gambar", "warna"]`. Diuji setelah perubahan: 87 dari 87 indikator menghasilkan isi yang identik dengan data di disk, seluruh 348 pasangan indikator-jenis tetap menerima sepuluh kombinasi berbeda, dan tidak ada tabel atau konstanta yang menjadi mati di generator. Keempat dokumen tetap utuh: nol baris tabel salah kolom.

**Belum diselesaikan dan masih menunggu keputusan:**

1. `space_simpel` dan `build_simpel` tidak terjangkau dari `config.json` mana pun — seluruh 63 `soal_type` yang dipakai sudah terdaftar pada kedua dispatch. Keduanya tinggal sebagai jalur cadangan yang, bila suatu saat ada `soal_type` baru ditambahkan ke config tanpa didaftarkan, akan menghasilkan 40 soal bertanda "TODO" secara diam-diam alih-alih menggagalkan pembentukan. Yang perlu diputuskan: jalur itu dipertahankan, atau diganti menjadi galat yang menghentikan generator agar salah konfigurasi langsung terlihat.
2. Unsur **suara** pada ketiga indikator `A.3` Kelas 2 belum dipakai. Unsur ini sah — disebut KM maupun rumusan indikator — tetapi keenam jenis stimulus yang dikenal proyek (Gambar, Kombinasi, Kalimat matematika, Lambang bilangan, Teks cerita, Data) seluruhnya visual, sehingga tidak ada jenis stimulus yang dapat menampung pola bunyi. Memakainya menuntut penambahan jenis stimulus baru pada `audit_stimulus_soal.md` bagian 3.1 beserta baris panduan orang tua yang terdampak, dan untuk `A.3-KM01` serta `A.3-KM02` juga perubahan metode penilaian dari Otomatis menjadi Orang tua, karena pola bunyi tidak dapat disajikan sebagai tiga pilihan. Butir "gerakan" pada catatan nomor 49 dan daftar terbuka sesudahnya menjadi tidak berlaku lagi setelah nomor 57.

### 29 November 2026 — jenis stimulus ditetapkan dua, daftar modalitas ditutup

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 58 | keputusan + hierarki + generator | Ditetapkan di `keputusan_arsitektur.md` bagian 7 bahwa stimulus soal hanya ada **dua jenis** — teks/kalimat dan gambar — beserta pemetaan keenam label pada `audit_stimulus_soal.md` bagian 3.1 ke kedua jenis itu. Kata **suara** dan frasa penutup **"atau jenis pola/unsur lainnya"** dihapus dari tiga rumusan KM `A.3-01/02/03` dan tiga rumusan indikator `A.3-KM01/02/03` Kelas 2, sehingga keenamnya berbunyi "gambar atau warna". Kumpulan unsur `suara` dihapus dari `_UNSUR_POLA` di generator, menyisakan `warna` dan `gambar` | Lingkup bank soal adalah stimulus teks/kalimat dan gambar saja. Pemeriksaan data menegaskan lingkup itu memang sudah berjalan: seluruh 3.480 soal memakai salah satu dari enam label stimulus, dan keenamnya ternyata turunan teks atau gambar — nol soal di luar lingkup. Yang belum selaras adalah rumusannya: tiga KM dan tiga indikator masih menjanjikan unsur **suara**, yang permanen tidak dapat ditepati. Frasa penutup "atau jenis pola lainnya" dan "atau jenis unsur lainnya" juga dihapus karena justru lewat frasa itulah modalitas di luar lingkup dapat masuk kembali di kemudian hari — "gerakan" pada nomor 57 masuk persis dengan cara itu. Penghapusan tidak bertentangan dengan CP: `CP-MTK-A-1.2` Aljabar hanya menyebut "pola nonbilangan", tanpa modalitas apa pun, sehingga "suara" adalah tambahan yang muncul di tingkat KM dan bukan tuntutan CP |

**Keputusan pengguna** (bagian 4 aturan 8 — perubahan rumusan kompetensi final menuntut keputusan yang berwenang): penghapusan "suara", "gerakan", dan frasa penutup terbuka dari rumusan KM maupun indikator disetujui, dengan alasan stimulus hanya ada dua jenis yaitu teks/kalimat dan gambar. Karena "suara" terdapat pada KM maupun indikator, penghapusan dilakukan pada **kedua** tingkat agar indikator tetap mencakup KM-nya sebagaimana disyaratkan bagian 3.5.

Tidak ada soal yang dibentuk ulang: generator tidak pernah memakai unsur suara maupun gerakan, dan `config.json` hanya memakai `["gambar", "warna"]`. Diuji setelah perubahan: 87 dari 87 indikator menghasilkan isi yang identik dengan data di disk, seluruh 348 pasangan indikator-jenis tetap menerima sepuluh kombinasi berbeda, ketiga indikator `A.3` Kelas 2 tidak lagi memuat unsur yang melampaui KM-nya, tidak ada tabel maupun konstanta yang menjadi mati di generator, dan keempat dokumen tetap utuh dengan nol baris tabel salah kolom.

Butir "unsur suara belum dipakai" pada daftar terbuka nomor 57, serta butir "suara dan gerakan" pada nomor 49, tidak berlaku lagi: keduanya kini berada di luar lingkup yang ditetapkan.

**Belum diselesaikan dan masih menunggu keputusan:**

1. `space_simpel` dan `build_simpel` tidak terjangkau dari `config.json` mana pun — seluruh 63 `soal_type` yang dipakai sudah terdaftar pada kedua dispatch. Keduanya tinggal sebagai jalur cadangan yang, bila suatu saat ada `soal_type` baru ditambahkan ke config tanpa didaftarkan, akan menghasilkan 40 soal bertanda "TODO" secara diam-diam alih-alih menggagalkan pembentukan. Yang perlu diputuskan: jalur itu dipertahankan, atau diganti menjadi galat yang menghentikan generator agar salah konfigurasi langsung terlihat.

### 29 November 2026 — generator menolak menulis data yang tidak terbukti benar

Dikerjakan menjelang pemakaian generator ini pada mata pelajaran dan fase lain. Sasarannya bukan menutup satu lubang, melainkan menghilangkan cara lubang itu bisa tidak terlihat.

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 59 | generator | `space_simpel` dan `build_simpel` **dihapus**. Kedua posisi cabang penampung — di `get_param_space` dan di `build_soal` — kini mengangkat galat bernama `SoalTypeTidakTerdaftar` yang menyebut `soal_type` dan indikator penyebabnya | Keduanya sisa perancah dari masa generator masih dibangun: ketika sebuah `soal_type` belum punya pembangun, cabang penampung mengisinya dengan 40 soal bertanda "TODO" lalu melapor berhasil. Itulah yang menghasilkan **720 soal rangka** di 18 indikator — 21 persen bank soal — tanpa satu pun peringatan. Posisi cabangnya tidak dapat dibiarkan kosong: tanpa `else`, `get_param_space` akan mengembalikan `None` yang baru meledak jauh di tempat lain, dan `build_soal` akan gagal dengan `UnboundLocalError` yang menunjuk variabel, bukan penyebabnya. Karena itu yang ditinggalkan di posisi itu adalah galat yang menamai penyebabnya |
| 60 | pemeriksaan | Ditambahkan `soal_generator/periksa.py`: sebelas invarian yang dijalankan generator sendiri, terbagi dua tahap — `periksa_config()` memeriksa config terhadap kode sebelum satu soal pun dibentuk, `periksa_hasil()` memeriksa invarian pada hasil sebelum satu berkas pun ditulis. Seluruhnya agnostik mata pelajaran dan fase: tidak ada kode mapel, nama fase, jumlah indikator, maupun kosakata bahasa yang dipatok | Seluruh cacat yang pernah ditemukan pada bank soal ini lolos karena yang diperiksa adalah **bentuk** data, bukan **kesetiaannya** pada rumusan indikator: format id benar, jumlah soal benar, pilihan a/b/c benar, sementara enam indikator pengukuran menanyakan hal yang keliru dan 63 soal identik. Semuanya baru tertangkap oleh pembacaan manusia. Dua invarian menyasar kelas cacat yang paling sering muncul secara langsung: **dua kombinasi berbeda wajib menghasilkan soal berbeda** (menangkap pembangun yang menerima kombinasi lalu membuangnya), dan **kombinasi yang sama wajib menghasilkan isi yang sama pada nomor soal berapa pun** (menangkap pembangun yang mengundi sesuatu dari nomor soal, sehingga aspek itu lepas dari kendali catatan anti-duplikasi) |
| 61 | generator + data | `generate_all.py` disusun ulang menjadi empat tahap: periksa config, bentuk seluruh soal di memori, periksa hasil, baru tulis. Berkas tidak ditulis sama sekali bila ada tahap yang bermasalah, dan proses berakhir dengan kode keluar bukan nol. Pemeriksaan lintas indikator dilengkapi dari berkas yang sudah ada bila hanya sebagian indikator dibentuk | Sebelumnya setiap indikator ditulis seketika setelah dibentuk, sehingga cacat hanya dapat dilaporkan **sesudah** data berada di cakram — dan data yang sudah tertulis akan dipakai. Keunikan isi soal juga hanya dapat diperiksa bila seluruh bank soal sudah di tangan, sehingga penulisan harus ditunda sampai pemeriksaan itu mungkin dilakukan. Tersedia `--abaikan-periksa` untuk penyelidikan, dan `--periksa` untuk menjalankan pemeriksaan tanpa membentuk apa pun |
| 62 | generator + data | `space_urutan_angka` kini menyajikan angka dalam urutan yang **sudah teracak** dan memasukkan **arah yang diminta** ke dalam kombinasi; `build_urutan_angka` memakai arah dari kombinasi itu dan membentuk pengecoh ketiga dengan menukar dua unsur pada jawaban yang benar, bukan dengan pengacakan | Ditemukan oleh invarian baru nomor 60, bukan oleh pembacaan. Tiga cacat sekaligus pada satu indikator. Pertama, ruang parameter mengembalikan angka yang **sudah tersusun** rapi, sehingga **20 dari 40 soal** `B.10-KM02` menampilkan angka tepat dalam urutan yang ditanyakan — anak cukup memilih pilihan yang sama dengan yang tampak di layar. Kedua, arah urutan diundi dari nomor soal, padahal rumusan indikatornya menyebut "sesuai arah yang diminta" dan baris spesifikasinya menyebut "kartu angka tersebar acak" — dokumen benar, generator menyimpang. Ketiga, pengecoh dibentuk dengan pengacakan yang dapat kebetulan menghasilkan urutan yang sama dengan pilihan lain, dan itu benar-benar terjadi: satu soal tampil dengan **dua pilihan yang isinya identik**. Sesudah perbaikan: nol soal yang jawabannya sama dengan urutan yang tampak, nol stimulus yang sudah tersusun, nol pilihan kembar |
| 63 | generator + data | `space_bangun_datar` memasukkan **bangun yang ditanyakan** ke kombinasi; `space_pengukuran_cara` ditambahkan dan memasukkan **pasangan cara keliru** yang dipakai sebagai pengecoh ke kombinasi. Kedua pembangunnya tidak lagi memakai pengacak berbasis nomor soal | Keduanya ditemukan oleh invarian nomor 60. Pada `bangun_datar_grid`, bangun mana yang ditanyakan diundi dari nomor soal; pada `pengukuran_cara`, dua cara keliru yang disandingkan dipilih dengan `(no - 1) % len(salah)`. Keduanya menentukan apa yang diuji, jadi keduanya isi soal — dan selama diundi dari nomor soal, keduanya lepas dari kendali catatan anti-duplikasi |

Seluruh 3.480 soal dibentuk ulang melalui alur empat tahap yang baru. Penolakannya diuji dengan merusak config secara sengaja, dua kali: satu indikator diberi `soal_type` yang tidak terdaftar — persis kekeliruan yang dulu menghasilkan 720 soal rangka — dan dua indikator diberi `jenis_params` identik — persis kekeliruan yang dulu menghasilkan 73 soal identik. Pada kedua uji, generator menyebut penyebabnya, membatalkan tanpa membentuk satu soal pun, berakhir dengan kode keluar 1, dan berkas soal yang ada tetap utuh.

Diukur sesudah nomor 59 sampai 63: 87 berkas, 3.480 soal, 3.480 id unik; pemeriksaan config bersih; pemeriksaan data bersih; nol duplikat isi; nol soal rangka; seluruh 348 pasangan indikator-jenis menerima sepuluh kombinasi berbeda; determinisme 87 dari 87; dan keempat dokumen tetap utuh dengan nol baris tabel salah kolom. Penelusuran sintaks turun dari 48 ke 46 temuan, keduanya hilang bersama `space_simpel`; sisanya adalah parameter `cfg` pada tanda tangan seragam fungsi ruang parameter, yang lima di antaranya memang memakai parameter itu.

**Belum diselesaikan dan masih menunggu keputusan:**

1. `registry.json` tetap ditulis oleh `generate_indicator` meskipun tahap pemeriksaan kemudian membatalkan penulisan berkas soal. Isinya turunan murni dari config sehingga tidak dapat menyesatkan, tetapi belum mengikuti prinsip "tidak menulis apa pun sebelum terbukti benar".
2. Tiga invarian pada nomor 60 memeriksa kesetiaan secara struktural, bukan secara makna: belum ada pemeriksaan yang membandingkan kata kunci rumusan indikator dengan isi soalnya, misalnya memastikan indikator yang berbunyi "berat" tidak menghasilkan pertanyaan tentang "panjang". Cacat jenis itu — yang pernah terjadi pada keluarga pengukuran — masih menuntut pembacaan manusia.

### 29 November 2026 — batas stimulus ditulis ke dalam definisi TP, KM, dan Indikator

Dikerjakan dari hulu: batasnya ditulis di tempat kompetensi didefinisikan, seluruh rumusan yang ada disisir, lalu generator dan datanya diselaraskan.

| No | Lingkup | Perubahan | Alasan |
|---|---|---|---|
| 64 | hierarki | Batas stimulus ditulis ke dalam **bagian 1** sebagai aturan induk, lalu ditegaskan di definisi **3.3 TP**, **3.4 KM** (butir 9 baru), dan **3.5 Indikator**. Ketiganya menyatakan rumusan tidak boleh menuntut stimulus di luar teks dan gambar, dan 3.5 melarang frasa penutup terbuka pada daftar modalitas. Dinyatakan pula secara tegas bahwa batas ini mengikat **stimulus**, bukan cara anak menjawab | Sebelum ini batas tersebut hanya ada di `keputusan_arsitektur.md` bagian 7 — di luar berkas tempat kompetensi dirumuskan. Akibatnya rumusan baru dapat memuat modalitas di luar lingkup tanpa melanggar apa pun yang tertulis di tempatnya sendiri, dan itu memang terjadi tiga kali: "suara" masuk di tingkat KM, "gerakan" di tingkat indikator, dan "benda konkret" di tingkat TP. Menutup lubangnya di tingkat definisi, bukan menambalnya satu per satu, adalah syarat agar mata pelajaran dan fase lain tidak mengulanginya |
| 65 | hierarki | Rumusan TP **`B.4`** dan **`B.5`** Kelas 1 diubah dari "Penjumlahan/Pengurangan sampai 20 **dengan benda konkret**" menjadi "...**dengan bantuan gambar kumpulan benda**" | Ditemukan oleh penyisiran seluruh 35 TP, 85 KM, dan 87 indikator. Kedua TP menuntut benda fisik, yang tidak dapat disajikan bank soal berbasis layar dan cetakan. Penggantinya tidak mengubah cakupan: `CP-MTK-A-1.1` hanya menyebut "penjumlahan dan pengurangan sampai 20" tanpa menyebut benda konkret, sehingga frasa itu tambahan di tingkat TP dan bukan tuntutan CP. Keenam KM di bawah kedua TP itu pun sudah berbunyi "kumpulan benda" — dapat digambar — dan keenam indikatornya memang sudah dibentuk dengan stimulus gambar. Jadi yang menyimpang hanya rumusan TP-nya. Sesudah perbaikan: nol rumusan pada ketiga tingkat yang menuntut modalitas di luar teks dan gambar |
| 66 | generator + data | `build_pola_buat` tidak lagi menyuruh orang tua **menyediakan** unsur sebagai benda fisik; kotak bahan kini **ditampilkan** pada gambar beserta posisi yang masih kosong, dan anak menunjuk atau menuliskan unsurnya. Rubriknya ikut diselaraskan | Penyisiran 3.480 soal menemukan tepat satu pelanggaran, dan seluruhnya pada jenis soal ini: panduan berbunyi "Sediakan unsur: bintang, daun, hati", menuntut orang tua menyiapkan kartu fisik. Terdampak 40 soal. Cacat ini masuk bersama nomor 56 pada hari yang sama — dibuat sebelum batas stimulus ditulis ke dalam definisi, dan justru karena itulah penulisan batas di tingkat definisi diperlukan |
| 67 | pemeriksaan | Ditambahkan invarian **D8** pada `soal_generator/periksa.py`: tidak satu pun teks yang sampai ke orang tua atau anak — pertanyaan, panduan, deskripsi gambar, penjelasan konsep, penerapan nyata, dan rubrik — boleh menuntut penyediaan benda fisik, pemutaran bunyi, atau peragaan gerakan | Aturan yang hanya tertulis di dokumen akan dilanggar lagi; nomor 66 adalah buktinya, dilakukan oleh pihak yang menulis aturannya sendiri. Invarian ini menjadikan batas pada definisi dapat ditegakkan mesin, dan dijalankan pada tahap yang membatalkan penulisan berkas. Diuji dengan menyisipkan satu panduan yang berbunyi "Sediakan 5 kelereng asli": invarian menolaknya dan menyebut kata pemicunya |

Seluruh 3.480 soal dibentuk ulang melalui alur empat tahap. Diukur sesudah nomor 64 sampai 67: nol rumusan TP, KM, maupun indikator yang menuntut modalitas di luar teks dan gambar, dari 35 + 85 + 87 rumusan yang disisir; nol soal yang teksnya menuntut bahan di luar lingkup, dari 3.480 soal yang disisir; pemeriksaan config bersih; pemeriksaan data bersih; determinisme 87 dari 87; dan keempat dokumen tetap utuh dengan nol baris tabel salah kolom. Enam label jenis stimulus pada data tetap seperti sebelumnya — Gambar 2.000, Kombinasi 480, Kalimat matematika 360, Lambang bilangan 320, Teks cerita 240, Data 80 — karena keenamnya memang penamaan khusus di bawah teks dan gambar, bukan jenis tambahan.

**Keputusan pengguna** (bagian 4 aturan 8): penulisan batas stimulus ke dalam definisi TP, KM, dan Indikator, serta perubahan rumusan TP `B.4` dan `B.5` Kelas 1, disetujui dengan alasan stimulus hanya ada dua jenis yaitu teks/kalimat dan gambar.


### 29 November 2026 — definisi CP, TP, dan ATP diselaraskan dengan sumber resmi

| Lingkup | Perubahan | Sumber/dasar |
|---|---|---|
| hierarki | Definisi CP, TP, dan ATP diperbarui dengan rujukan Kemendikdasmen; hubungan perencanaan diperjelas menjadi CP → perumusan TP → penyusunan ATP. ATP dijelaskan sebagai alur tuntas satu fase. Daftar per kelas dan ID ATP berakhiran kelas dinyatakan sebagai pengelompokan internal, bukan ATP fase lengkap. | [Pengertian CP, Rumah Pendidikan Kemendikdasmen](https://pusatinformasi.rumahpendidikan.kemendikdasmen.go.id/hc/id/articles/52513313951257-Pengertian-Capaian-Pembelajaran-CP); [Permendikdasmen Nomor 1 Tahun 2026, Pasal 6](https://kurikulum.kemendikdasmen.go.id/file/1768297742_manage_file.pdf); [Pedoman perumusan TP dan penyusunan ATP, Rumah Pendidikan Kemendikdasmen](https://pusatinformasi.rumahpendidikan.kemendikdasmen.go.id/hc/id/articles/52513306767897-Perumusan-Tujuan-Pembelajaran-TP-dan-Penyusunan-Alur-Tujuan-Pembelajaran-ATP) |

**Catatan tindak lanjut:** susun dan tinjau urutan gabungan 35 TP Matematika Fase A sebagai satu ATP fase yang tuntas; daftar TP Kelas 1 dan Kelas 2 yang ada sekarang tetap berguna sebagai tampilan/pengelompokan kerja per kelas.


### 29 November 2026 — definisi Kompetensi Mikro diperjelas

Definisi KM pada bagian 3.4 diperbarui agar menyatakan satu kemampuan utama yang spesifik dan dapat diamati serta dinilai, menjelaskan fungsinya sebagai dasar indikator, dan menegaskan batas cakupannya terhadap TP induk. Definisi ini dinyatakan sebagai penggunaan istilah KM di dalam struktur internal Bank Soal.


### 29 November 2026 — definisi indikator diperjelas

Definisi indikator pada bagian 3.5 diperbarui untuk menjelaskan indikator sebagai bukti unjuk kemampuan yang dapat diamati dan dinilai. Rumusan kini menyebut tindakan/hasil murid, konten/objek, kriteria keberhasilan yang dapat diperiksa, serta kondisi atau konteks bila diperlukan. Cakupan seluruh indikator dalam satu KM tetap harus mewakili KM tanpa menambah atau mengubah kompetensinya.


### 29 November 2026 — definisi soal ditambahkan

Definisi soal ditambahkan pada bagian 3.7 untuk menetapkan soal sebagai pertanyaan atau tugas konkret yang memunculkan bukti kemampuan sesuai satu indikator. Definisi merangkum stimulus, respons, satu metode penilaian, panduan orang tua, keselarasan dengan indikator, serta hubungan empat jenis soal dengan indikator yang sama.


### 29 November 2026 — definisi indikator diselaraskan dengan batas stimulus

Bagian 3.5 diperjelas untuk menyatakan bahwa indikator menetapkan jenis stimulus dan metode penilaian bagi soal turunannya, sementara stimulus konkret adalah atribut soal. Jenis stimulus dibatasi secara eksplisit pada teks/kalimat dan gambar; suara/bunyi, gerakan, video, benda fisik, serta modalitas lain di luar dua jenis tersebut dilarang. Ketentuan yang sebelumnya tersebar di dua paragraf dirapikan agar hubungan dan batasnya jelas.


### 29 November 2026 — panduan orang tua dipisahkan dari penjelasan konsep

Definisi panduan orang tua diperjelas sebagai instruksi bagi orang tua tentang penyajian stimulus, penyampaian tugas, dan pendampingan respons. Untuk PGT, isi penjelasan konsep ditegaskan sebagai komponen tersendiri, bukan bagian dari panduan. Definisi PGT dan audit stimulus diselaraskan dengan pemisahan ini.


### 29 November 2026 — definisi deskripsi gambar diperjelas

Definisi deskripsi gambar ditambahkan pada bagian 1 sebagai uraian tekstual per soal yang menentukan objek/bentuk, jumlah/nilai, susunan/posisi, hubungan antarobjek, dan penanda visual yang diperlukan. Definisi membedakan uraian tersebut dari gambar stimulus yang benar-benar ditampilkan kepada murid. `spesifikasi_gambar_soal.md` diselaraskan untuk membedakan batas konten per indikator dari deskripsi konkret per soal.


### 29 November 2026 — audit konsistensi dan koherensi dokumen gabungan

Status dokumen diperjelas untuk membedakan CP resmi pemerintah dari TP, KM, dan indikator internal Bank Soal; blok KM dan indikator ditandai sebagai salinan verbatim rumusan kerja, dengan status ratifikasi tetap dinyatakan. Bahasa pada Lampiran A–C diselaraskan agar merujuk pada lampiran dalam satu dokumen, bukan berkas terpisah. Uraian metode penilaian orang tua diperjelas untuk mencakup ucapan, tulisan, gambar, atau proses yang diamati; persentase metode penilaian diseragamkan menjadi 75,9% dan 24,1%. Pemeriksaan silang menemukan 85 KM, 87 indikator, 41 indikator Kelas 1, 46 indikator Kelas 2, dan 3.480 soal yang tersirat; seluruh indikator terhubung ke KM yang tercantum.

### 29 November 2026 — klarifikasi isu pemetaan `B.7`

Catatan pemetaan bagian 3.1 diperjelas bahwa `B.7` adalah TP Kelas 1 Fase A dan `B` berarti elemen Bilangan, bukan Fase B. Dicatat bahwa pencarian bilangan yang belum diketahui muncul secara eksplisit pada CP Aljabar Fase B, sedangkan penempatannya di Fase A merupakan pengembangan internal yang status cakupan dan pembenarannya masih perlu diputuskan. Tidak ada kode atau rumusan kompetensi yang diubah. Rujukan CP diperiksa terhadap Keputusan Kepala BSKAP Nomor 046/H/KR/2025 dan Panduan Mata Pelajaran Matematika 2025.

### 29 November 2026 — kode TP B.2 dan B.3 Kelas 1 ditukar

Kode TP Kelas 1 ditukar tanpa mengubah isi atau urutan pedagogisnya: `B.2` kini menunjuk urutan, komposisi, dekomposisi, dan nilai tempat sampai 20; `B.3` kini menunjuk membaca dan menulis bilangan sampai 20. Semua ID turunan KM, indikator, dan soal diperbarui, termasuk konfigurasi, registry, nama berkas data, serta rujukan spesifikasi/generator. Kode `B.2` dan `B.3` Kelas 2 tidak berubah. Catatan riwayat sebelum entri ini tetap menggambarkan pemetaan yang berlaku saat catatan tersebut dibuat.

### 29 November 2026 — redaksi 35 TP diperjelas

Ringkasan TP Kelas 1 dan Kelas 2 diperbarui menjadi rumusan kerja yang menyatakan kemampuan murid beserta konten atau ruang lingkup materi sesuai definisi TP pada bagian 3.3. Kode TP, urutan, dan cakupan kompetensi dalam KM turunannya dipertahankan. Catatan pemetaan CP pada bagian 3.1, termasuk isu `B.7` dan `G.7`, tetap terbuka; redaksi baru tidak dianggap sebagai keputusan atas isu keselarasan tersebut. Rumusan kerja menunggu ratifikasi sesuai bagian Status dan aturan 8.


### 29 November 2026 — ATP Matematika Fase B dan C ditambahkan sebagai referensi pemerintah

Bagian 3.3.1 ditambahkan berisi 19 TP contoh ATP Fase B dan 38 TP contoh ATP Fase C yang disalin verbatim dari *Panduan Mata Pelajaran Matematika Fase A–F dan Fase F Tingkat Lanjut* terbitan BSKAP/Pusat Kurikulum dan Pembelajaran (2025), halaman cetak 257–260. Nomor/kode sumber dan pembagian kelas dipertahankan serta dibedakan secara eksplisit dari ID internal Bank Soal; TP referensi tidak dimasukkan ke dalam hitungan operasional 35 TP, 85 KM, 87 indikator, dan 3.480 soal. Catatan pemetaan bagian 3.1 diperbarui berdasarkan sumber yang sama: B.7 tetap di Fase A Kelas I, G.7 tetap di Fase A Kelas II, sedangkan lokasi pada peta bersistem petak tercantum sebagai G4 Fase C. Tidak ada ID atau data soal yang dipindahkan.


### 29 November 2026 — batas cakupan TP `B.7` dan `G.7` diperjelas

Rumusan kerja `B.7` diperbarui untuk membatasi soal pada penjumlahan berhasil sampai 20 atau pengurangan berbilangan awal sampai 20, tepat satu bilangan tidak diketahui, serta tindakan menuliskan kalimat matematika dan menentukan nilai yang hilang. Batasnya terhadap B.6 dan A.1 dijelaskan pada catatan pemetaan. Rumusan kerja `G.7`, KM, indikator, spesifikasi gambar, dan soal diperjelas untuk menguji petunjuk arah/jarak/langkah sederhana dari titik awal melalui gambar atau denah, tanpa koordinat baris-kolom, membandingkan beberapa rute, atau mencari rute terpendek. KM dan indikator B.7 ditegaskan menggunakan tepat satu bilangan tidak diketahui; soal hitung-kotak kini juga memuat konteks cerita. Baris audit stimulus diperbarui agar sesuai dengan indikator. Kode TP dan ID turunannya tidak berubah. Generator, konfigurasi, registry, dan 200 berkas soal turunan (160 soal B.7 dan 40 soal G.7) diperbarui. Soal G.7 kini memakai petak tanpa label koordinat, titik awal berbintang, dan ikon tempat sebagai pilihan jawaban.


### 29 November 2026 — stimulus lisan diganti dengan teks yang terlihat

Pada `B.3-KM02` Kelas 1, `B.9-KM02` Kelas 2, dan `A.3-KM03` Kelas 2, informasi yang sebelumnya hanya disampaikan melalui ucapan kini wajib tampil sebagai teks. Variasi nama bilangan pada `B.2-KM02-I01` Kelas 2 juga diperbarui karena memakai pembangun soal yang sama dan memiliki variasi stimulus lisan yang sama. Berkas `B.2-KM02-I02` Kelas 2 turut dibentuk ulang agar parameter sajian pada datanya sesuai dengan pilihan sajian generator yang berlaku. Orang tua tetap boleh membacakan teks selama teks tersebut tetap terlihat. Metode penilaian dan kemampuan yang diuji tidak berubah.

Stimulus `B.9-KM02` dan `A.3-KM03` diklasifikasikan sebagai **Kombinasi** karena soal memadukan teks dan gambar; rekap jenis stimulus disesuaikan dari 50 menjadi 48 indikator Gambar dan dari 12 menjadi 14 indikator Kombinasi. Generator, deskripsi gambar, panduan orang tua, rubrik, spesifikasi stimulus, tabel audit, dan 200 soal terkait (40 per indikator pada lima indikator terdampak) diperbarui. Pada `A.3-KM03`, pola yang harus dibuat tetap tidak ditampilkan; aturan tertulis dan bahan visual ditampilkan bersama.


### 29 November 2026 — pertanyaan B.7 KM01 dan KM03 diselaraskan dengan indikator

Stimulus, tugas murid, panduan orang tua, dan rubrik dipisahkan secara tegas pada soal `B.7-KM01` dan `B.7-KM03`. Stimulus hanya menyajikan cerita; pertanyaan meminta murid menuliskan kalimat matematika dengan satu bilangan belum diketahui pada posisi hasil, tanpa menghitung hasil operasi. Panduan orang tua menerangkan cara menyajikan stimulus dan menilai respons; rubrik secara eksplisit menyebut bilangan yang diketahui, tanda penjumlahan (+) atau pengurangan (−), tanda sama dengan (=), dan penanda bilangan belum diketahui (___). Perubahan diterapkan pada generator, spesifikasi gambar, dan 80 soal turunan (40 per indikator). Penghitungan nilai tetap diuji pada `B.7-KM02` dan `B.7-KM04`.


### 29 November 2026 — stimulus dan pertanyaan B.7 KM02 dan KM04 dipisahkan

Pada `B.7-KM02` dan `B.7-KM04`, cerita dan kalimat matematika berkotak kosong ditampilkan sebagai dua bagian stimulus yang terpisah. Pertanyaan hanya meminta nilai bilangan yang belum diketahui dan tidak mengulang cerita atau kalimat matematika. Panduan orang tua menjelaskan cara menyajikan kedua bagian stimulus dan menyampaikan pertanyaan. Jenis stimulus kedua indikator ditetapkan sebagai **Kombinasi**. Generator, konfigurasi, tabel audit, spesifikasi gambar, dan 80 soal turunan (40 per indikator) diperbarui.


### 29 November 2026 — ATP Matematika Fase A disajikan sebagai satu alur lengkap

Atas persetujuan pengguna, 35 TP Matematika Fase A disusun dalam satu tabel dengan urutan fase berkesinambungan 1–35: 14 TP yang dialokasikan ke Kelas 1 diikuti 21 TP yang dialokasikan ke Kelas 2. Urutan relatif TP dalam masing-masing kelas dipertahankan, termasuk urutan Kelas 1 yang telah disetujui. Kolom kelas dan ID ATP internal menandai penempatan/pengelompokan kerja. Semua ID ATP kelas serta ID TP, KM, indikator, dan soal tetap dipertahankan tanpa penggabungan atau perubahan.


### 29 November 2026 — definisi stimulus, penjelasan konsep, dan metode penilaian diperjelas

Atas persetujuan pengguna, definisi membedakan modalitas stimulus (teks/kalimat dan gambar) dari enam label jenis stimulus; stimulus dan pertanyaan/tugas dinyatakan sebagai komponen berbeda yang boleh tampil pada layar yang sama; penjelasan konsep didefinisikan sebagai materi belajar anak yang terpisah dari panduan orang tua; metode Otomatis dipertegas sebagai memilih tepat satu dari pilihan a, b, dan c; serta definisi rubrik ceklis menetapkan kriteria teramati yang diturunkan dari indikator dan aturan bahwa jawaban benar mensyaratkan seluruh kriteria terpenuhi. Definisi yang berulang pada Lampiran A dan Lampiran C diselaraskan dengan bagian 1.


### 29 November 2026 — kategori kecakapan berpikir ditetapkan per soal

Hubungan bertahap dan definisi Kategori I, II, dan III diperbarui sesuai persetujuan pengguna. Kategori ditetapkan berdasarkan tuntutan berpikir tertinggi pada setiap soal; jumlah soal tetap 10 untuk setiap jenis DIA, PGT, PYN, dan CU, sedangkan sebaran kategori di dalam setiap kelompok 10 soal fleksibel. Alokasi eksplisit per nomor soal dicatat di `config.json` dan `kategori_kecakapan` disimpan pada setiap soal.


### 29 November 2026 — definisi metode penilaian diselaraskan dengan stimulus dan tugas

Definisi Otomatis diperjelas bahwa stimulus dan tugas harus menyediakan informasi serta kondisi yang cukup untuk menghasilkan jawaban objektif yang dapat dicocokkan dengan kunci a/b/c. Definisi Orang tua mencakup respons atau proses yang tidak dapat dinilai secara memadai melalui pilihan tersebut dan dinilai menggunakan rubrik ceklis. Penetapan metode didasarkan pada bukti respons serta fungsi stimulus dan tugas, bukan kategori kecakapan berpikir. Ketentuan bagian 3.5 dan Lampiran C diselaraskan; dalam rancangan saat ini satu metode berlaku bagi seluruh 40 soal turunan dalam satu indikator.


### 29 November 2026 — kategori per soal dan pemisahan stimulus dari pertanyaan diterapkan

Alokasi kategori kecakapan berpikir dipindahkan dari tingkat indikator ke setiap soal pada 87 indikator. Konfigurasi kini memuat kategori I, II, atau III untuk setiap nomor pada masing-masing jenis DIA, PGT, PYN, dan CU; setiap soal JSON menyimpan `kategori_kecakapan`, dan nilai kategori lama pada tingkat berkas dihapus. Pengelompokan kategori mengikuti tuntutan respons: tugas menjelaskan hubungan atau menyelesaikan masalah dengan sasaran jelas masuk Kategori II, sedangkan menyusun representasi atau pola baru dengan respons terbuka masuk Kategori III. Tabel indikator bagian 6.2 tidak lagi memuat klasifikasi kategori per indikator.

Stimulus cerita penjumlahan/pengurangan pada `B.6-KM01` dan `B.6-KM02` Kelas 1 serta `B.6-KM01` Kelas 2, stimulus persamaan berkotak pada `B.4-KM02` dan `B.5-KM02` Kelas 2, dan stimulus pecahan pada `B.8-KM01` dan `B.8-KM02` Kelas 2 dipisahkan dari pertanyaan. Teks stimulus kini hanya menyajikan konteks atau informasi; field pertanyaan menyatakan tugasnya secara terpisah, dan panduan orang tua mengarahkan penyajian keduanya. Generator dan 280 soal terdampak diperbarui.


### 29 November 2026 — generator mengaitkan kategori dengan varian tugas

Generator diperbarui agar kategori per soal dapat memilih varian tugas yang sesuai, bukan hanya menambahkan label setelah soal dibentuk. Pada `B.6-KM02` Kelas 2, soal Kategori I mengambil informasi langsung dari stimulus, Kategori II menyelesaikan masalah dua langkah, dan Kategori III menyusun strategi serta memberi alasan. Keempat kelompok DIA, PGT, PYN, dan CU memiliki alokasi kategori per nomor yang fleksibel; metode penilaian indikator tetap Orang tua. Tabel rincian indikator bagian 4 tidak lagi menempatkan kategori pada tingkat indikator.


### 29 November 2026 — kategori III mengaktifkan penilaian per soal

Atas persetujuan pengguna, metode penilaian kini dicatat pada setiap soal. Untuk indikator bermetode dasar Otomatis, soal Kategori III diubah menjadi respons terbuka yang meminta murid menyampaikan jawaban dengan caranya sendiri serta menjelaskan bagaimana ia menemukannya; pilihan a/b/c dihapus dan rubrik ceklis digunakan oleh orang tua. Soal Kategori I/II tetap memakai metode dasar indikator. Generator menerapkan varian Kategori III pada semua 87 indikator. Dari 3.480 soal, 2.110 dinilai Otomatis dan 1.370 oleh orang tua; sebaran kategorinya I=552, II=2.033, III=895. Ringkasan berkas menjadi `Bervariasi` jika metode pada soal turunannya berbeda. Validator memeriksa metode, pilihan, kunci, dan rubrik pada tingkat soal.


### 29 November 2026 — pertanyaan dipisahkan dari panduan orang tua

Semua soal kini wajib memiliki field `pertanyaan` yang berisi tugas untuk murid. Panduan orang tua hanya memuat petunjuk penyajian stimulus dan pengamatan/penilaian respons, tanpa mengulang teks pertanyaan. Perubahan generator melengkapi 720 soal yang sebelumnya hanya menyimpan tugas di panduan serta menghapus pengulangan pertanyaan pada panduan soal lainnya. Validator menolak soal tanpa pertanyaan atau yang masih mengulang pertanyaan di panduan. Pemeriksaan ulang 87 berkas menemukan 3.480 pertanyaan terisi, nol pertanyaan berulang pada panduan, dan rubrik hadir pada seluruh 1.370 soal Orang tua.


### 29 November 2026 — audit deskripsi gambar pada seluruh soal

Definisi `deskripsi_gambar` diperjelas agar hanya memuat spesifikasi visual per soal, termasuk isi dan label setiap panel/pilihan serta teks yang tampil secara utuh, tanpa elipsis, tugas untuk murid, panduan orang tua, atau label yang membocorkan jawaban. Generator diperbaiki untuk menampilkan teks cerita B.6 dan B.8 secara lengkap, menghapus elipsis dari representasi pola, menuliskan rincian setiap pilihan pola/pengukuran/kalimat/bangun ruang, tidak mengulang instruksi rute G.7 di gambar, dan menghilangkan label jumlah rusuk/titik sudut yang menjawab pertanyaan G.4-KM03. Diagram number bond B.4-KM03 dan B.5-KM03 tidak lagi menampilkan hasil yang ditanyakan. G.3-KM01 menampilkan keping terpisah tanpa bentuk sasaran; gambar G.5-KM02 mengikuti sifat geometris bangun dan tidak menambahkan unsur yang tidak dimilikinya; serta cara menyajikan turus/piktogram diperinci. Instruksi waktu tampil untuk subitasi tetap berada di panduan orang tua, bukan deskripsi gambar. Validator menolak deskripsi gambar kosong, terpotong dengan elipsis, atau memuat tugas murid. Pemeriksaan seluruh 87 berkas (3.480 soal) menemukan deskripsi lengkap, tanpa elipsis, instruksi murid, pengulangan pertanyaan, teks cerita yang hilang, atau deskripsi cadangan; validator menyatakan data bersih.


### 29 November 2026 — hasil Cek Ulang dilaporkan sebagai persentase

Definisi Cek Ulang dan laporan akhir diperjelas: hasil CU dilaporkan apa adanya sebagai persentase jawaban benar, tanpa ambang nilai atau label kategoris "tercapai/belum tercapai" untuk indikator. Ambang 100% pada DIA hanya menentukan lintasan berikutnya (PYN atau PGT), bukan status ketercapaian akhir.


### 29 November 2026 — keselarasan komponen soal ditegaskan

Definisi soal ditambahkan pemeriksaan operasional yang mengaitkan stimulus, pertanyaan/tugas, respons dan penilaiannya, panduan orang tua, deskripsi gambar, serta penjelasan konsep (jika disertakan) dengan indikator. Penegasan ini mempertahankan fungsi khusus masing-masing komponen dan melarang komponen soal menuntut kemampuan di luar indikator.


### 29 November 2026 — audit keselarasan seluruh soal

> **Sebagian entri ini dicabut** oleh revisi 5 Desember 2026: larangan kunci jawaban pada panduan dan penambahan otomatis tuntutan alasan Kategori III sebagai butir rubrik tidak lagi berlaku. Lihat entri *5 Desember 2026 — field didaktis ditetapkan sebagai bahan ajar, bukan parafrase data*.

Generator dan validator diperbarui berdasarkan audit isi seluruh 3.480 soal pada 87 indikator. Panduan orang tua kini tidak memuat kunci jawaban, tidak mengulang instruksi tugas, dan diarahkan untuk menyampaikan pertanyaan/tugas dari field tersendiri. Pertanyaan perbandingan dua kumpulan sejenis menyebut posisi kiri/kanan secara eksplisit. Panduan untuk `bangun_susun` dan `bangun_ruang_berlabel` diselaraskan dengan `deskripsi_gambar`, sehingga tidak meminta gambar sasaran atau label yang justru dilarang oleh spesifikasi visual. Pada soal perhitungan dan perbandingan tertentu, pertanyaan diringkas agar merujuk pada stimulus tanpa menyalin kembali nilai atau konteks yang sudah ditampilkan. Tuntutan alasan Kategori III yang dibentuk otomatis dibuat lebih teramati: murid menyebutkan informasi relevan pada stimulus dan menghubungkannya dengan jawaban. Validator kini memeriksa kebocoran kunci pada panduan, arahan tugas tambahan, dua pertanyaan kumpulan sejenis yang tidak dibedakan, serta dua konflik panduan-deskripsi gambar yang ditemukan dalam audit. Seluruh 87 berkas dibentuk ulang; pemeriksaan config dan data menyatakan bersih.


### 29 November 2026 — kategori berpikir diperiksa terhadap tuntutan tugas

Sebanyak 383 soal yang sebelumnya berlabel Kategori I pada enam jenis (`nama_bilangan`, `pecahan_benda`, `pecahan_kumpulan`, `bangun_datar_grid`, `benda_bangun_datar`, dan `bangun_ruang_benda`) dipindahkan ke Kategori II. Tugas-tugas tersebut meminta murid menghubungkan dua representasi, memeriksa kesetaraan bagian, atau mengklasifikasikan bentuk; tuntutannya menggunakan konsep atau relasi, bukan hanya mengambil informasi secara langsung. Alokasi kategori tetap fleksibel. Setelah pembentukan ulang, sebaran kategori adalah I=169, II=2.416, dan III=895.


### 29 November 2026 — pipeline ceklis soal dan gambar mulai diimplementasikan

Implementasi lokal menambahkan empat tahap: ceklis kelayakan soal dengan status **LOLOS**, **PERLU_DITINJAU**, atau **GAGAL**; penyusunan spesifikasi visual terstruktur dari field soal yang diizinkan; renderer SVG parametrik untuk pratinjau; serta ceklis kelayakan gambar. Persetujuan terikat pada hash soal dan versi skema/renderer, sehingga perubahan sumber membatalkan persetujuan sebelumnya. Brief aset ilustrasi bersama dibuat provider-neutral dan tetap menunggu tinjauan sebelum digunakan. Renderer SVG yang tersedia saat ini adalah prototipe QA lokal untuk 63 template, belum integrasi renderer produksi di aplikasi web. Status ceklis semantik dan visual memerlukan tinjauan manusia; validasi struktur atau teknis saja tidak menghasilkan status **LOLOS**.

### 29 November 2026 — generator raster Pillow dan aset Blender dibuat

Generator gambar lokal ditambahkan dengan Pillow sebagai penyusun tata letak raster dan Blender sebagai pembuat aset ilustrasi transparan yang dapat digunakan ulang. Pillow merender langsung beberapa keluarga gambar dan merasterkan primitif template SVG untuk keluarga lainnya; cakupan teknis awal telah dijalankan pada 63 dari 63 keluarga template. Sebagai contoh, Blender merender satu aset kelereng, lalu Pillow menyusun lima aset sesuai jumlah pada soal `SOA-MTK-A-K1-B.1-KM01-I01-DIA-01`. Hasil PNG dan manifestnya berstatus **PERLU_DITINJAU**. Belum ada render massal seluruh soal atau integrasi ke aplikasi web produksi.

### 29 November 2026 — spesifikasi visual ditambahkan pada setiap soal

Atribut turunan `spesifikasi_visual` ditambahkan ke setiap objek soal. Generator dan validator memakai satu pembangun spesifikasi serta satu daftar field visual yang diizinkan untuk masing-masing 63 template. Atribut memuat template, data visual terpilih, deskripsi gambar, larangan visual, versi skema, dan hash sumber; kunci, rubrik, panduan orang tua, metode penilaian, dan kategori kecakapan tidak disertakan sebagai data renderer. Validator memastikan atribut sesuai dengan data soal sumber. Seluruh 87 berkas (3.480 soal) dibentuk ulang dan lolos pemeriksaan config serta data.

### 29 November 2026 — media pada gambar angka tunggal dirender sesuai spesifikasi

Renderer Pillow untuk template `angka_tunggal` diperbarui agar membedakan media buku, kartu angka, stiker, dan papan tulis. Soal B.3 yang memakai media buku sekarang menampilkan angka pada halaman buku terbuka, sesuai field `media` dan `deskripsi_gambar` pada `spesifikasi_visual`. Versi renderer dinaikkan agar hash/pratinjau lama tidak dianggap sebagai hasil versi terbaru.


### 4 Desember 2026 — dua label jenis stimulus baru ditambahkan untuk Fase B/C

**Keputusan pengguna:** dua label jenis stimulus baru ditetapkan untuk mengakomodasi konten ATP Fase B dan Fase C yang tidak dapat ditampung oleh label yang sudah ada:

- **Diagram** — stimulus yang berupa representasi data visual terstruktur: diagram batang, diagram gambar, piktogram yang dirender sebagai gambar. Modalitas: Gambar. Berbeda dari label "Gambar" karena objek utama adalah nilai terukur yang dikodekan secara visual, bukan gambar situasi atau benda.
- **Tabel** — stimulus yang berupa representasi data tabular: tabel data satu satuan, tabel frekuensi, tabel rasio. Modalitas: Teks/kalimat + gambar (tata letak tabel baris-kolom). Berbeda dari label "Data" Fase A yang hanya mencakup turus dan piktogram sederhana.

**Alasan:** ATP Fase B TP 18–19 dan ATP Fase C TP 36 secara eksplisit menyebut diagram batang, diagram gambar, tabel, dan tabel frekuensi sebagai bentuk penyajian data. Memasukkan semua ini ke label "Data" lama akan membuat label tersebut terlalu luas dan tidak deskriptif, sehingga panduan orang tua dan spesifikasi gambar tidak dapat diturunkan secara presisi.

**Perubahan pada dokumen ini:**
- Bagian 1: daftar label diperluas dari 6 menjadi 8.
- Lampiran A §3.1: tabel rekapitulasi ditambah dua baris "Diagram" dan "Tabel" dengan 0 indikator Fase A; total tetap 87.
- Lampiran C §7: tabel label diperluas; "Enam label" diubah menjadi "Delapan label".

### 5 Desember 2026 — field didaktis ditetapkan sebagai bahan ajar, bukan parafrase data

**Sebab:** evaluasi pengguna atas bank soal Fase B/C yang sudah terbentuk menemukan bahwa empat field didaktis diisi dengan parafrase data yang sudah ada pada soal, tanpa lapisan pedagogis. Bukti terukur pada 6.920 soal saat evaluasi:

| Temuan | Jumlah |
|---|---|
| `panduan` memuat frasa boilerplate "Sampaikan pertanyaan/tugas yang tercantum pada soal" | 6.920 (100%) |
| `panduan` melebihi batas "≤ 2 kalimat" yang berlaku saat itu | 6.880 (99%) |
| `panduan` memuat kunci jawaban, yang saat itu dilarang bagian 1 | 6.670 (96%) |
| `panduan` memuat perintah menilai lebih dari sekali | 1.770 (25%) |
| `panduan` menyuruh menilai sebelum pertanyaan disampaikan | 6.110 (88%) |
| `panduan` memuat saran bila anak macet, pertanyaan pancingan, atau antisipasi miskonsepsi | 0 (0%) |
| Butir rubrik berupa kalimat generik yang sama di banyak soal | 5.950 dari 13.420 butir (44%) |
| `penerapan_nyata` memuat ajakan melakukan sesuatu | 0 dari 49 teks unik (0%) |
| `penjelasan_konsep` unik per soal (10 soal PGT satu indikator) | 1 teks untuk 10 soal, pada 143 indikator |

Dokumen induk karena itu tidak berfungsi sebagai kompas: ketentuannya dilanggar di hampir seluruh soal dan tidak ada mekanisme yang menegakkannya.

**Keputusan pengguna:**

1. **Kunci jawaban pada panduan adalah by design.** Larangan lama pada bagian 1 dicabut; pencantuman `Jawaban yang diharapkan: <kunci>` ditetapkan wajib pada kalimat penutup panduan.
2. **Pembaca panduan adalah orang tua yang belum tentu memahami materi soal.** Panduan berhasil bila orang tua yang semula tidak paham menjadi paham dan mampu menuntun anak tanpa membocorkan jawaban.
3. **Batas "≤ 2 kalimat" diganti** dengan empat slot wajib dan batas paling banyak 90 kata.
4. **Butir rubrik generik dicabut**, termasuk penambahan otomatis tuntutan agar anak menyebutkan dasar jawabannya — karena semantik "seluruh kriteria harus terpenuhi" membuat butir itu menaikkan standar kelulusan tanpa disengaja.
5. **`periksa.py` menegakkan ketentuan ini dengan menggagalkan build** (exit code bukan 0), sehingga dokumen ini menjadi kompas yang mengikat, bukan acuan yang dapat disalip kode.

**Yang tidak diubah:** semantik penilaian "satu soal dinilai benar hanya jika seluruh kriteria rubrik terpenuhi" (bagian 1) dan perhitungan persentase yang bersandar padanya tetap berlaku. Usulan awal berupa "butir inti" dan ambang keputusan per soal **ditolak** karena akan merusak kedua ketentuan itu; kebutuhan yang mendasarinya — orang tua tahu apa yang harus dilakukan sesudah menilai — dipenuhi oleh slot 4 panduan.

**Perubahan pada dokumen ini:**
- Bagian 1: definisi panduan orang tua diganti — larangan kunci jawaban dicabut, empat slot wajib dan batas 90 kata ditetapkan, larangan panduan yang hanya mengulang isi kartu soal ditambahkan.
- Bagian 1: definisi `penjelasan_konsep` ditambah ketentuan keterikatan pada stimulus konkret tiap soal, dan larangan definisi umum selayaknya entri kamus.
- Bagian 1: `penerapan_nyata` ditetapkan sebagai satu tugas penerapan bertiga unsur, bukan keterangan bahwa konsep itu berguna.
- Bagian 3.5 (jenis soal): definisi PYN dan tabel karakteristik isi soal diselaraskan dengan `penerapan_nyata` sebagai tugas.
- Bagian 3.5 (rubrik ceklis): empat ketentuan baru — butir harus dapat dicentang, butir pertama menyatakan ulang jawaban yang diharapkan, butir generik dilarang, miskonsepsi tidak menjadi butir.
- Bagian 3.5 (pemeriksaan keselarasan soal): rujukan empat slot dan kunci penutup menggantikan larangan kunci jawaban.
- Lampiran C §2: ditambahkan rujukan ke struktur panduan pada bagian 1.
- Lampiran C §5.2: prinsip "Panduan ringkas ≤ 2 kalimat" menjadi "Panduan padat — empat slot wajib, paling banyak 90 kata".
- Lampiran C §5.3: dua risiko baru dicatat — panduan yang hanya mengulang kartu soal, dan butir rubrik yang menaikkan standar tanpa disengaja.

**Konsekuensi yang mengikat:**
1. Indikator Fase B/C yang memakai diagram atau tabel sebagai stimulus wajib menggunakan salah satu dari dua label baru ini — bukan "Data", "Gambar", atau "Kombinasi".
2. Generator harus menyediakan field spesifikasi visual yang sesuai untuk masing-masing label baru sebelum soal dapat dibuat.
3. ChatGPT Work menggunakan `prompt_gambar` seperti biasa; label "Diagram" dan "Tabel" hanya mempengaruhi field spesifikasi dan panduan orang tua, bukan alur SVG.
