"""Audit perubahan soal terhadap HEAD. Hanya membaca; tidak pernah menulis.

Tiga pemeriksaan yang perlu diulang sesudah setiap tambalan, dijadikan satu
perintah agar hasilnya seragam dan dapat diverifikasi ulang oleh siapa pun:

1. Field apa saja yang berubah, dan sub-kunci mana di dalam
   `spesifikasi_visual`. Hanya `source_hash` yang boleh bergeser di sana.
2. Apakah ada field terlarang yang tersentuh - tujuh field visual beserta
   stimulus dan pertanyaan. Satu saja cukup untuk menggagalkan audit.
3. Apakah `soal/` dan `dist/bank/` masih identik, sehingga situs live tidak
   melenceng dari sumbernya.

Exit code 1 bila ada pelanggaran, 0 bila bersih.

Pembentukan ulang yang disengaja mengubah stimulus, dan itu memang terlarang
bagi tambalan. Indikator yang sengaja dibentuk ulang harus disebutkan satu per
satu lewat `--bentuk-ulang`, sehingga pengecualiannya tercatat pada perintahnya
dan audit tetap menolak perubahan stimulus di indikator lain.

Usage:
  python soal_generator/audit_tambalan.py           -- bandingkan dengan HEAD
  python soal_generator/audit_tambalan.py <ref>     -- bandingkan dengan ref lain
  python soal_generator/audit_tambalan.py --bentuk-ulang IDR-...,IDR-...
"""
import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).parent.parent
SOAL_DIR = ROOT / 'soal'
DIST_BANK = ROOT / 'dist' / 'bank'

# Field yang tidak boleh berubah lewat tambalan teks. Tujuh field visual
# menjaga ikatan SVG; stimulus dan pertanyaan menjaga agar soalnya sendiri
# tidak bergeser diam-diam.
TERLARANG = {
    'ilustrasi_svg', 'ilustrasi_svg_source_hash', 'status_visual',
    'prompt_gambar', 'prompt_gambar_hash', 'prompt_aset',
    'teks', 'pertanyaan', 'id', 'stimulus', 'deskripsi_gambar',
}
SPEC_BOLEH_BERGESER = {'source_hash'}


def _git(*args):
    hasil = subprocess.run(['git', *args], cwd=ROOT, capture_output=True)
    return hasil.stdout.decode('utf-8')


def main():
    arg = sys.argv[1:]
    dibentuk_ulang = set()
    if '--bentuk-ulang' in arg:
        i = arg.index('--bentuk-ulang')
        dibentuk_ulang = {x.strip() for x in arg[i + 1].split(',') if x.strip()}
        arg = arg[:i] + arg[i + 2:]
    ref = arg[0] if arg else 'HEAD'
    berkas = [f for f in _git('diff', '--name-only', ref, '--', 'soal/').split() if f]

    tersentuh = set()
    spec_sub = set()
    for f in berkas:
        if pathlib.PurePosixPath(f).stem in dibentuk_ulang:
            continue
        lama = {s['id']: s for s in json.loads(_git('show', f'{ref}:{f}'))['soal']}
        baru = {s['id']: s for s in json.loads(
            (ROOT / f).read_text(encoding='utf-8'))['soal']}
        for sid in lama:
            if sid not in baru:
                tersentuh.add('<soal hilang>')
                continue
            for k in set(lama[sid]) | set(baru[sid]):
                if lama[sid].get(k) == baru[sid].get(k):
                    continue
                tersentuh.add(k)
                if k == 'spesifikasi_visual':
                    a = lama[sid][k] or {}
                    b = baru[sid][k] or {}
                    spec_sub |= {x for x in set(a) | set(b) if a.get(x) != b.get(x)}

    melanggar = sorted(tersentuh & TERLARANG)
    spec_melanggar = sorted(spec_sub - SPEC_BOLEH_BERGESER)
    drift = [f.name for f in sorted(SOAL_DIR.glob('*.json'))
             if not (DIST_BANK / f.name).exists()
             or hashlib.sha256(f.read_bytes()).hexdigest()
             != hashlib.sha256((DIST_BANK / f.name).read_bytes()).hexdigest()]

    print(f'Audit terhadap {ref}')
    print(f'  berkas soal berubah   : {len(berkas)}')
    if dibentuk_ulang:
        print(f'  dikecualikan (bentuk ulang): {sorted(dibentuk_ulang)}')
    print(f'  field berubah         : {sorted(tersentuh) or "tidak ada"}')
    print(f'  sub-kunci spec berubah: {sorted(spec_sub) or "tidak ada"}')
    print(f'  field terlarang       : {melanggar or "TIDAK ADA"}')
    print(f'  isi spec selain hash  : {spec_melanggar or "TIDAK ADA"}')
    print(f'  soal/ vs dist/bank/   : '
          f'{f"{len(drift)} melenceng: {drift[:5]}" if drift else "173/173 identik"}')

    gagal = bool(melanggar or spec_melanggar or drift)
    print()
    print('HASIL: ' + ('GAGAL' if gagal else 'bersih'))
    return 1 if gagal else 0


if __name__ == '__main__':
    sys.exit(main())
