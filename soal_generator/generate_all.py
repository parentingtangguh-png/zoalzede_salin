"""
Jalankan generasi soal untuk semua indikator yang belum ada file JSON-nya.

Urutan kerja dibuat gagal-dulu-sebelum-menulis:

1. `periksa.periksa_config()` memeriksa config terhadap kode. Bila ada masalah,
   tidak satu soal pun dibentuk.
2. Seluruh soal dibentuk di memori.
3. `periksa.periksa_hasil()` memeriksa invarian pada hasilnya, termasuk yang
   hanya terlihat lintas indikator seperti keunikan isi soal. Bila ada masalah,
   tidak satu berkas pun ditulis.
4. Baru setelah bersih, berkas ditulis.

Alasannya: data yang sudah tertulis akan dipakai, dan cacat yang hanya
dilaporkan sesudah penulisan pernah lolos ke produksi. `--abaikan-periksa`
disediakan untuk penyelidikan, bukan untuk pemakaian normal.

Usage:
  python generate_all.py              -- generate semua yang belum ada
  python generate_all.py --force      -- regenerate semua (timpa yang sudah ada)
  python generate_all.py --kelas 1    -- hanya Kelas 1
  python generate_all.py --kelas 2    -- hanya Kelas 2
  python generate_all.py --dry        -- tampilkan daftar indikator tanpa generate
  python generate_all.py --periksa    -- hanya jalankan pemeriksaan, tanpa generate
  python generate_all.py --abaikan-periksa
                                      -- tulis walau pemeriksaan menemukan masalah
"""
import json
import sys

import periksa
from generator import (load_config, generate_indicator, save_soal_json,
                      save_registry, SOAL_DIR)


def _lengkapi_dari_cakram(data, semua_ids):
    """Sertakan indikator yang tidak dibentuk kali ini, dibaca dari berkasnya.

    Pemeriksaan lintas indikator — terutama keunikan isi soal — hanya sahih
    bila seluruh bank soal disertakan. Menjalankan generate untuk satu kelas
    saja tidak boleh membuat pemeriksaan itu kehilangan separuh datanya.
    """
    for ind_id in semua_ids:
        if ind_id in data:
            continue
        p = SOAL_DIR / f"{ind_id}.json"
        if p.exists():
            data[ind_id] = json.loads(p.read_text(encoding='utf-8')).get('soal', [])
    return data


def main():
    args  = sys.argv[1:]
    force = '--force' in args
    dry   = '--dry' in args
    hanya_periksa = '--periksa' in args
    abaikan = '--abaikan-periksa' in args
    kelas = None
    if '--kelas' in args:
        idx = args.index('--kelas')
        kelas = args[idx + 1] if idx + 1 < len(args) else None

    global_cfg = load_config()
    semua_ids  = list(global_cfg['indicators'].keys())
    all_ids    = semua_ids
    if kelas == '1':
        all_ids = [i for i in all_ids if '-K1-' in i]
    elif kelas == '2':
        all_ids = [i for i in all_ids if '-K2-' in i]

    # ── tahap 1: config terhadap kode ────────────────────────────────────────
    print("Tahap 1 — periksa config terhadap kode")
    masalah = periksa.periksa_config(global_cfg)
    bersih1 = periksa.laporkan(masalah, "config")
    if not bersih1 and not abaikan:
        print("\nDibatalkan: tidak ada soal yang dibentuk selama config bermasalah.")
        print("Jalankan ulang dengan --abaikan-periksa hanya untuk penyelidikan.")
        return 1

    if hanya_periksa:
        print("\nTahap 3 — periksa berkas soal yang tersimpan")
        bersih = periksa.laporkan(periksa.periksa_berkas(global_cfg), "data")
        return 0 if (bersih1 and bersih) else 1

    total = len(all_ids)
    print(f"\nTahap 2 — {'[DRY RUN] ' if dry else ''}bentuk soal untuk {total} indikator")
    print(f"Output dir: {SOAL_DIR}")

    data, skip, errors = {}, 0, []
    for i, ind_id in enumerate(all_ids, 1):
        json_path = SOAL_DIR / f"{ind_id}.json"
        status = "EXISTS" if json_path.exists() else "PENDING"
        prefix = f"[{i:2d}/{total}] {ind_id}"

        if dry:
            print(f"  {status:7s}  {prefix}")
            continue
        if json_path.exists() and not force:
            skip += 1
            continue
        try:
            soal_list = generate_indicator(ind_id, force=True, persist_registry=False)
            if soal_list:
                data[ind_id] = soal_list
            else:
                skip += 1
        except Exception as e:
            errors.append((ind_id, f"{type(e).__name__}: {e}"))
            print(f"  ERROR   {prefix}: {type(e).__name__}: {e}")

    if dry:
        return 0
    print(f"  dibentuk {len(data)}, dilewati {skip}, gagal {len(errors)}")
    if errors:
        for ind_id, msg in errors:
            print(f"    - {ind_id}: {msg}")
        if not abaikan:
            print("\nDibatalkan: tidak ada berkas yang ditulis selama masih ada "
                  "indikator yang gagal dibentuk.")
            return 1

    # ── tahap 3: hasil terhadap invarian, sebelum satu berkas pun ditulis ────
    print("\nTahap 3 — periksa hasil sebelum ditulis")
    lengkap = _lengkapi_dari_cakram(dict(data), semua_ids)
    bersih3 = periksa.laporkan(periksa.periksa_hasil(lengkap, global_cfg), "data")
    if not bersih3 and not abaikan:
        print("\nDibatalkan: tidak ada berkas yang ditulis. Hasil pembentukan "
              "dibuang karena tidak memenuhi invarian.")
        return 1

    # Perbarui registry sekali setelah seluruh soal lolos pemeriksaan.
    save_registry()

    # ── tahap 4: tulis ───────────────────────────────────────────────────────
    print("\nTahap 4 — tulis berkas")
    for ind_id in sorted(data):
        save_soal_json(ind_id, data[ind_id])
    print(f"  {len(data)} berkas ditulis ke {SOAL_DIR}")
    return 0 if (bersih1 and bersih3 and not errors) else 1


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.setrecursionlimit(20000)
    sys.exit(main())
