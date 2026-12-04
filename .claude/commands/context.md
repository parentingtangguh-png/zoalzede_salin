# /context — Konteks Proyek zoalzede_salin

**Diperbarui:** 2026-12-04 (sesi 3)

---

## Proyek

Bank Soal Matematika Fase B (Kelas 3–4) dan Fase C (Kelas 5–6) SD Indonesia, dibangun di folder `zoalzede_salin`. Jangan menyentuh folder `zoalzede` (Fase A) dari sini.

## Hierarki

```
CP → TP → KM → Indikator → Soal
```

Setiap indikator menghasilkan **40 soal**: 10 Diagnostik (DIA), 10 Penguatan (PGT), 10 Pengayaan (PYN), 10 Cek Ulang (CU).

## Status indikator (FINAL)

| Fase | TP | KM | Indikator | Soal minimum |
|---|---:|---:|---:|---:|
| Fase B | 19 | 59 | 68 | 2.720 |
| Fase C | 38 | 95 | 105 | 4.200 |
| **Total** | **57** | **154** | **173** | **6.920** |

**Indikator: LULUS FINAL** — audit 9 putaran (Codex + ChatGPT R4), 2026-12-04.  
Semua 173 indikator sudah dikunci. Tidak ada MAYOR atau MINOR terbuka.

## File indikator final

| File | Isi |
|---|---|
| `INDIKATOR_FINAL_FASE_B.md` | 68 indikator Fase B — LULUS FINAL putaran 9 |
| `INDIKATOR_FINAL_FASE_C.md` | 105 indikator Fase C — LULUS FINAL putaran 9 |

## Status soal_type (2026-12-04)

**6 soal_type sudah diimplementasi** di `generator.py` (sesi 3):

| soal_type | Indikator | Fase |
|---|---:|---|
| `b_place_value` | 8 | B |
| `b_decimal_sense` | 8 | B |
| `c_place_value_1000000` | 6 | C |
| `b_patterns_add_sub_100` | 6 | B |
| `b_multiples_factors` | 6 | B |
| `c_operation_properties` | 6 | C |

**40 indikator** memiliki `jenis_params` dan `kategori_per_jenis` terisi penuh.  
**133 indikator** memiliki `kategori_per_jenis` placeholder (`["III"×10]` semua jenis) dan `jenis_params` placeholder (`subtype: TODO`).

**51 soal_type masih stub** di `_FASE_BC_TYPES`. Validator `periksa.py` saat ini: **exit code 1** (629 error config dari stub soal_type, 251 error data berkas soal belum dibuat). Ini kondisi normal selama soal_type belum semua diimplementasi.

### Konversi nilai penilaian
Nilai `penilaian` yang sah: `"Otomatis"` atau `"Orang tua"` (bukan `"ORANG_TUA"`).

### Prioritas batch berikutnya (soal_type paling banyak KM)
`b_mult_div_100` (4), `b_fraction_compare` (4), `b_data_analyze` (4), `b_shape_properties` (4), `b_measure_standard` (4), `b_area_volume` (4), `c_unknown_operations` (4), `c_fraction_conversion` (4), `c_fraction_add_sub` (4), `c_four_operations_100000` (4), `c_compose_decompose_3d` (4).

## Dokumen kunci

| Dokumen | Fungsi |
|---|---|
| `hierarki_CP_ATP_TP_KM_Indikator.md` | Sumber kebenaran — definisi, aturan, label stimulus (bagian 3.5), TP Fase B/C (bagian 3.3.1) |
| `AUDIT_KM_DRAFT.md` | 154 KM baseline dengan ketentuan bersyarat (referensi) |
| `INDIKATOR_FINAL_FASE_B.md` | 68 indikator final Fase B |
| `INDIKATOR_FINAL_FASE_C.md` | 105 indikator final Fase C |
| `soal_generator/generator.py` | Implementasi `soal_type` — 6 terimplementasi, 51 masih stub |
| `soal_generator/config.json` | 173 indikator; 40 punya jenis_params lengkap, 133 masih placeholder |

## Pembagian tanggung jawab

- **Claude Code** — penggabungan dokumen, pengisian config, implementasi `soal_type`, audit dan validasi
- **ChatGPT Work** — membuat SVG per soal dari `prompt_gambar`
- **Codex** — orkestrasi, diff, integrasi SVG, penerbitan

## Perintah validator

```
python soal_generator/periksa.py
python soal_generator/generate_all.py
python soal_generator/build_pages.py
```

---

*Perbarui file ini setiap kali pengguna menyatakan pekerjaan akan dilanjutkan di sesi baru.*
