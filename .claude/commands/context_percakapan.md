# /context — Konteks Proyek zoalzede_salin

**Diperbarui:** 2026-12-05 (sesi 4, update 2)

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

## Status generator (2026-12-05)

**Semua soal_type sudah diimplementasi** — commit `b40725a`, 173 indikator, 6.920 soal ter-generate.  
`python soal_generator/periksa.py` lulus exit code 0 (dikonfirmasi Codex).

### Perbaikan bug selesai (Codex, sesi 4)

| Indikator | soal_type | Perbaikan | Commit sumber |
|---|---|---|---|
| `IDR-MTK-B-K3-B.1-KM01-I01` | `b_number_sense` | `teks` kini menyertakan `titik ditandai pada <n>` | `f197a93` |
| `IDR-MTK-B-K3-A.2-KM03-I01` | `b_patterns_add_sub_100` | `teks` kini menetapkan 4 kelompok, jumlah posisi, dan 1 posisi kosong deterministik | `f197a93` |

SHA sumber sebelumnya: `b40725a` → SHA sumber aktif: `f197a93`.  
`periksa.py` lulus exit code 0. Kedua indikator disertakan dalam Batch 01.

## Status Batch SVG

**Batch 01: SVG sedang dibuat oleh ChatGPT Work.**

- Branch preflight: `codex/batch01-preflight`
- Commit preflight: `90da12a`
- Manifest: [`MANIFEST_BATCH_01.json`](https://github.com/parentingtangguh-png/zoalzede_salin/blob/codex/batch01-preflight/visual_review/MANIFEST_BATCH_01.json)
- Total: 10 indikator, 400 SVG yang diharapkan

**Yang belum boleh dilakukan:** mengubah sumber batch aktif atau menerbitkan sebelum ada persetujuan pengguna atas preview.

**Tugas Claude Code berikutnya** (setelah SVG dari ChatGPT Work tersedia): audit gambar SVG — verifikasi hanya tiga field yang berubah (`ilustrasi_svg`, `ilustrasi_svg_source_hash`, `status_visual`), semua ID dan hash cocok, laporkan temuan kepada pengguna.

## Dokumen kunci

| Dokumen | Fungsi |
|---|---|
| `hierarki_CP_ATP_TP_KM_Indikator.md` | Sumber kebenaran — definisi, aturan, label stimulus (bagian 3.5), TP Fase B/C (bagian 3.3.1) |
| `AUDIT_KM_DRAFT.md` | 154 KM baseline dengan ketentuan bersyarat (referensi) |
| `INDIKATOR_FINAL_FASE_B.md` | 68 indikator final Fase B |
| `INDIKATOR_FINAL_FASE_C.md` | 105 indikator final Fase C |
| `soal_generator/generator.py` | Semua soal_type terimplementasi; dua fungsi menunggu perbaikan Codex |
| `soal_generator/config.json` | 173 indikator lengkap |

## Pembagian tanggung jawab

- **Claude Code** — implementasi `soal_type`, perbaikan config, audit, validasi, prompt kontekstual untuk Codex
- **ChatGPT Work** — membuat SVG per soal dari `prompt_gambar`
- **Codex** — orkestrasi, perbaikan generator, diff, integrasi SVG, penerbitan

## Perintah validator

```
python soal_generator/periksa.py
python soal_generator/generate_all.py
python soal_generator/build_pages.py
```

---

*Perbarui file ini setiap kali pengguna menyatakan pekerjaan akan dilanjutkan di sesi baru.*
