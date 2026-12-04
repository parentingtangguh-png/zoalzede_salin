# Pipeline Kelayakan Soal dan Gambar

Pipeline ini memisahkan pemeriksaan kelayakan soal, pembentukan spesifikasi
visual, render pratinjau, dan pemeriksaan gambar. Semua laporan memakai ID soal
serta `source_hash`; perubahan apa pun pada soal atau versi renderer membuat
persetujuan lama tidak berlaku.

## Perintah

Jalankan dari folder `soal_generator`:

```powershell
python visual_pipeline.py --audit-soal
python visual_pipeline.py --buat-spesifikasi
python visual_pipeline.py --buat-prompt-aset
python visual_pipeline.py --render SOA-MTK-A-K1-B.1-KM01-I01-DIA-01
python visual_pipeline.py --audit-gambar
```

Laporan dan spesifikasi ditulis ke folder `visual_review` di root proyek.
Render menghasilkan satu SVG pratinjau per perintah, bukan membuat 6.160+
gambar statis (proyeksi minimal Fase B/C: 154 KM × 40 soal). SVG dapat dibuka di browser untuk tinjauan visual.

## Status ceklis

- **GAGAL** — pemeriksaan otomatis menemukan cacat keras, atau peninjau menandai
  satu kriteria sebagai gagal.
- **PERLU_DITINJAU** — belum semua cek semantik atau visual disetujui. Nilai ini
  juga digunakan bila pemeriksaan otomatis bersih tetapi tinjauan manusia belum
  dilakukan.
- **LOLOS** — pemeriksaan otomatis bersih dan seluruh cek manusia lulus untuk
  hash sumber yang sama.

Laporan `kelayakan_soal.jsonl` memuat cek otomatis dan enam cek semantik yang
harus ditinjau. Laporan `kelayakan_gambar.jsonl` memuat validasi teknis SVG dan
enam cek visual. Hasil otomatis bersih tidak otomatis menandai isi atau gambar
LOLOS.

## Persetujuan manusia

Simpan persetujuan dalam `visual_review/review_soal.json`, sebagai objek yang
dipetakan menurut ID soal. Salin `source_hash` dari baris laporan terkini.

```json
{
  "SOA-MTK-A-K1-B.1-KM01-I01-DIA-01": {
    "source_hash": "SALIN_HASH_DARI_LAPORAN",
    "cek": {
      "stimulus_memuat_informasi_yang_diperlukan": true,
      "pertanyaan_mengukur_indikator": true,
      "kunci_atau_rubrik_menilai_bukti_yang_tepat": true,
      "panduan_orang_tua_tidak_mengubah_tugas": true,
      "deskripsi_gambar_mewakili_stimulus_dengan_tepat": true,
      "tidak_menuntut_kemampuan_di_luar_indikator": true
    }
  }
}
```

Simpan cek gambar di `visual_review/review_gambar.json` dengan ID dan hash yang
sama, serta `gambar_dirender: true` setelah memeriksa SVG pratinjau:

```json
{
  "SOA-MTK-A-K1-B.1-KM01-I01-DIA-01": {
    "source_hash": "SALIN_HASH_DARI_LAPORAN",
    "gambar_dirender": true,
    "cek": {
      "objek_dan_jumlah_sesuai_spesifikasi": true,
      "angka_dan_teks_tertulis_tepat": true,
      "susunan_dan_hubungan_visual_tepat": true,
      "tata_letak_terbaca_di_ukuran_tampilan": true,
      "tidak_membocorkan_jawaban": true,
      "gambar_mendukung_tugas_dan_indikator": true
    }
  }
}
```

Sesudah mengubah berkas persetujuan, jalankan lagi `--audit-soal` dan
`--audit-gambar` untuk memperbarui status.

## Jalur kebenaran gambar

Untuk soal baru, generator menetapkan `status_visual: "MENUNGGU_CHATGPT_SITES"`.
Jalur produksi yang ditetapkan:

```text
field isi soal → deskripsi_gambar → prompt_gambar → ChatGPT Sites → ilustrasi_svg
  → tinjauan manusia → DISETUJUI_CHATGPT_SITES → GitHub Pages → browser
```

`deskripsi_gambar` menetapkan adegan yang dimaksud. `prompt_gambar` adalah
instruksi turunan dari deskripsi dan aturan gaya; ChatGPT Sites membuat gambar.
Simpan SVG hasilnya di `ilustrasi_svg`, ikat dengan
`ilustrasi_svg_source_hash` yang sama dengan `prompt_gambar_hash`, lalu tandai
`PERLU_DITINJAU`. Setelah ditinjau, tandai
`DISETUJUI_CHATGPT_SITES`.

Builder memvalidasi XML/SVG, rasio 4:3, larangan skrip dan rujukan eksternal,
serta hash sumber. Builder menyalin persis SVG yang disetujui menjadi
`dist/visuals/<id-soal>.svg`. Browser memuat aset itu; ia tidak membuat ulang
atau menggantinya dengan renderer lain. Gambar yang menunggu atau belum
disetujui tidak masuk ke aset produksi.

`spesifikasi_visual` mengikat gambar ke data soal dan mendeteksi perubahan
sumber; ia bukan jalur gambar produksi untuk soal baru. Data lama tanpa
`status_visual` sementara masih memakai renderer lama selama migrasi.

## Catatan spesifikasi visual dan renderer lama

Keterangan berikut hanya menjelaskan jalur migrasi soal yang belum memiliki
`status_visual`; ini bukan aturan untuk soal baru.

Setiap soal JSON sekarang menyimpan atribut turunan `spesifikasi_visual`, yang
dibentuk dari field data visual yang diizinkan per `soal_type`; field kunci,
rubrik, panduan, metode, dan kategori tidak dikirim sebagai data gambar.
`spesifikasi_visual.jsonl` adalah ekspor audit dari atribut tersebut.
Setiap soal juga menyimpan `prompt_gambar`, yaitu prompt lengkap berdasarkan
deskripsi gambar soal, serta `prompt_aset`, yaitu daftar prompt aset pakai ulang
yang relevan dengan objek pada soal. Keduanya merupakan atribut turunan, bukan
data renderer. `prompt_aset.jsonl` tetap menjadi katalog prompt aset unik yang
diringkas dari atribut per soal.
`deskripsi_gambar` tetap tercatat untuk peninjauan, tetapi renderer tidak
menafsirkannya sebagai kode atau memaparkannya sebagai teks aksesibilitas,
karena uraian teknis dapat menyebut isi yang menjawab soal. Validator membangun
ulang spesifikasi dan memastikan atribut itu cocok dengan data sumber.

`renderer_svg.py` menghasilkan SVG parametrik untuk 63 jenis template yang
terdaftar. Pemeriksaan teknis SVG tidak menggantikan pemeriksaan tampilan
manusia. `prompt_aset.jsonl` berisi brief provider-neutral untuk aset ilustrasi
bersama; semua brief mulai berstatus `PERLU_DITINJAU`, tidak memicu layanan
generatif secara otomatis, dan harus diperiksa sebelum aset digunakan.

## Alat pratinjau lama: Pillow dan Blender

`gambar_generator.py` dapat menghasilkan PNG dari spesifikasi visual soal. Pillow
menata objek, teks, kartu, dan komponen gambar secara deterministik. Untuk
keluarga template lainnya, primitif dari template SVG dirasterkan oleh Pillow;
semua 63 keluarga template sudah berhasil menghasilkan kanvas PNG pada uji
cakupan. Cakupan teknis ini belum menggantikan pemeriksaan kesesuaian visual.

`blender_asset.py` membuat aset ilustrasi 3D transparan yang dapat dipakai ulang.
Contoh aset kelereng dibuat satu kali dengan Blender dan kemudian dapat
digandakan oleh Pillow sesuai jumlah yang tercantum dalam data soal. Renderer
tidak meminta Blender membuat ulang tata letak atau jumlah, sehingga detail
terukur tetap dikendalikan oleh field soal.

Contoh alur dari root repositori:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' -b --python soal_generator\blender_asset.py -- --name kelereng --output visual_review\assets\kelereng.png
python soal_generator\gambar_generator.py --id SOA-MTK-A-K1-B.1-KM01-I01-DIA-01
```

PNG dan manifest per soal disimpan di `visual_review/pillow_blender/`. Status
kelayakannya tetap `PERLU_DITINJAU` sampai ceklis visual diisi. Implementasi
ini belum merender ulang seluruh 6.160+ soal (proyeksi Fase B/C) dan belum terintegrasi ke aplikasi
web produksi.

Pillow, Blender, dan renderer SVG parametrik hanya untuk pratinjau atau
penyelidikan. Hasilnya bukan aset produksi baru dan tidak menggantikan SVG
ChatGPT Sites yang telah disetujui.

