"""Patch penjelasan_konsep, penerapan_nyata, dan panduan pada soal yang sudah ada.

Tidak menyentuh: ilustrasi_svg, ilustrasi_svg_source_hash, status_visual,
prompt_gambar, prompt_gambar_hash, atau field lain.
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from generator import (
    _penjelasan_pgt,
    _penerapan_nyata_pyn,
    _tambahkan_jawaban_ke_panduan,
)

SOAL_DIR = pathlib.Path(__file__).parent.parent / 'soal'
SVG_FIELDS = {
    'ilustrasi_svg', 'ilustrasi_svg_source_hash', 'status_visual',
    'prompt_gambar', 'prompt_gambar_hash', 'spesifikasi_visual', 'prompt_aset',
}


def patch_file(path):
    data = json.loads(path.read_text(encoding='utf-8'))
    changed = 0
    for soal in data.get('soal', []):
        st = soal.get('soal_type', '')
        jenis = soal.get('jenis', '')
        operasi = soal.get('operasi', '')
        kategori = soal.get('kategori_kecakapan', '')

        # Simpan SVG fields
        svg_backup = {k: soal[k] for k in SVG_FIELDS if k in soal}

        # Patch penjelasan_konsep (PGT)
        if jenis == 'PGT':
            teks_baru = _penjelasan_pgt(soal, st, operasi)
            if soal.get('penjelasan_konsep') != teks_baru:
                soal['penjelasan_konsep'] = teks_baru
                changed += 1

        # Patch penerapan_nyata (PYN)
        if jenis == 'PYN':
            teks_baru = _penerapan_nyata_pyn(soal, st, operasi)
            if soal.get('penerapan_nyata') != teks_baru:
                soal['penerapan_nyata'] = teks_baru
                changed += 1

        # Patch panduan (Kategori II dan III)
        if kategori in ('II', 'III'):
            panduan_lama = soal.get('panduan', '')
            if 'Jawaban yang diharapkan:' not in (panduan_lama or ''):
                _tambahkan_jawaban_ke_panduan(soal, kategori)
                if soal.get('panduan') != panduan_lama:
                    changed += 1

        # Pastikan SVG fields tidak berubah
        soal.update(svg_backup)

    if changed:
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8'
        )
    return changed


def main():
    files = sorted(SOAL_DIR.glob('*.json'))
    total = 0
    for f in files:
        n = patch_file(f)
        if n:
            print(f'  {f.name}: {n} soal diperbarui')
            total += n
    print(f'\nTotal: {total} soal diperbarui di {len(files)} file.')


if __name__ == '__main__':
    main()
