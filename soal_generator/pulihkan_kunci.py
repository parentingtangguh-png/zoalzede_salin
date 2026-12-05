"""Pulihkan kunci jawaban yang tertinggal berupa label a/b/c.

Soal bermetode Orang tua tidak menampilkan pilihan ganda, sehingga pilihannya
dibuang. Pada indikator yang metode dasarnya sudah 'Orang tua', penerjemahan
kunci dari label menjadi teks dulu dilewati, sehingga `jawaban` tertinggal
berupa label yang tak lagi menunjuk apa pun dan jawaban sebenarnya hilang dari
bank soal. Celahnya sudah ditutup di `generator.py`; skrip ini memulihkan data
yang sudah tersimpan.

Tambalan bedah, bukan regenerasi: soal dibentuk ulang di memori, lalu HANYA
`jawaban`, `panduan`, dan `rubrik` yang disalin ke berkas tersimpan. Seluruh
field visual dipertahankan apa adanya, sehingga SVG yang sudah disetujui tetap
terikat pada prompt-nya.

Tiga penjaga dijalankan lebih dahulu untuk setiap indikator. Bila salah satu
gagal, tidak satu berkas pun ditulis:

1. Himpunan id soal tersimpan dan hasil bentukan ulang harus sama.
2. `teks` (stimulus) setiap soal harus identik - bila bergeser, SVG yang sudah
   ada tidak lagi menggambarkan soalnya.
3. `prompt_gambar_hash` harus identik - inilah yang mengikat SVG ke promptnya.

Usage:
  python soal_generator/pulihkan_kunci.py --periksa   -- laporkan, tanpa tulis
  python soal_generator/pulihkan_kunci.py             -- pulihkan
"""
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import generator as G  # noqa: E402

SOAL_DIR = pathlib.Path(__file__).parent.parent / 'soal'
FIELD_DIPULIHKAN = ('jawaban', 'panduan', 'rubrik', 'spesifikasi_visual')
LABEL = {'a', 'b', 'c'}

# `spesifikasi_visual` ikut dipulihkan karena `source_hash`-nya mengikat spec ke
# field sumber soal, dan `jawaban` termasuk di dalamnya. Membiarkannya membuat
# periksa.py menolak 620 soal. Yang boleh bergeser HANYA kunci ini; isi
# visualnya — template, data, deskripsi_gambar, rasio, larangan — wajib tetap,
# dan dijaga oleh _spec_hanya_hash(). Ikatan SVG sendiri memakai
# prompt_gambar_hash, yang tidak disentuh sama sekali.
SPEC_BOLEH_BERGESER = {'source_hash'}


def perlu_dipulihkan(soal):
    """Soal yang kuncinya tidak dapat dipakai orang tua apa adanya.

    Dua keadaan. Pertama, `jawaban` tertinggal berupa label pilihan sementara
    pilihannya sudah dibuang, sehingga jawaban sebenarnya tidak ada di mana pun.
    Kedua, kalimat kunci bukan kalimat penutup panduan - dokumen induk
    mensyaratkan posisi itu, dan kalimat yang menyusul membuat kuncinya terbaca
    bersambung dengan instruksi lain.
    """
    if str(soal.get('jawaban', '')).strip() in LABEL and not soal.get('pilihan'):
        return True
    panduan = (soal.get('panduan') or '').strip()
    if 'Jawaban yang diharapkan' not in panduan:
        return False
    kalimat = [k for k in re.split(r'(?<=[.!?])\s+', panduan) if k.strip()]
    return 'Jawaban yang diharapkan' not in kalimat[-1]


def cari_indikator():
    """Indikator yang punya minimal satu soal berkunci label tanpa pilihan."""
    hasil = []
    for p in sorted(SOAL_DIR.glob('*.json')):
        data = json.loads(p.read_text(encoding='utf-8'))
        n = sum(1 for s in data.get('soal', []) if perlu_dipulihkan(s))
        if n:
            hasil.append((p, data.get('indikator_id') or p.stem, n))
    return hasil


def _spec_hanya_hash(lama, baru):
    """Kembalikan kunci spec yang bergeser selain yang diizinkan.

    Kosong berarti isi visualnya tidak berubah sama sekali, sehingga SVG yang
    sudah disetujui tetap menggambarkan soal yang sama.
    """
    lama = lama or {}
    baru = baru or {}
    return {k for k in set(lama) | set(baru)
            if lama.get(k) != baru.get(k) and k not in SPEC_BOLEH_BERGESER}


def siapkan(path, ind_id):
    """Kembalikan (data, jumlah_dipulihkan, masalah). Tidak menulis apa pun."""
    data = json.loads(path.read_text(encoding='utf-8'))
    tersimpan = {s['id']: s for s in data.get('soal', [])}
    segar = {s['id']: s for s in G.generate_indicator(
        ind_id, force=True, persist_registry=False)}

    masalah = []
    if set(tersimpan) != set(segar):
        hilang = sorted(set(tersimpan) - set(segar))[:3]
        tambah = sorted(set(segar) - set(tersimpan))[:3]
        masalah.append(f'himpunan id berbeda (contoh hilang={hilang}, baru={tambah})')
        return data, 0, masalah

    for sid, s in tersimpan.items():
        if str(s.get('teks')) != str(segar[sid].get('teks')):
            masalah.append(f'{sid}: teks stimulus bergeser')
        if s.get('prompt_gambar_hash') != segar[sid].get('prompt_gambar_hash'):
            masalah.append(f'{sid}: prompt_gambar_hash bergeser')
        if not perlu_dipulihkan(s):
            continue
        beda = _spec_hanya_hash(s.get('spesifikasi_visual'),
                                segar[sid].get('spesifikasi_visual'))
        if beda:
            masalah.append(f'{sid}: isi spesifikasi_visual bergeser pada {sorted(beda)}')
    if masalah:
        return data, 0, masalah

    n = 0
    for sid, s in tersimpan.items():
        if not perlu_dipulihkan(s):
            continue
        for field in FIELD_DIPULIHKAN:
            s[field] = segar[sid].get(field)
        s.pop('pilihan', None)
        n += 1
    return data, n, []


def main():
    hanya_periksa = '--periksa' in sys.argv[1:]
    sasaran = cari_indikator()
    if not sasaran:
        print('Tidak ada soal berkunci label tanpa pilihan. Tidak ada yang dipulihkan.')
        return 0

    rencana = []
    semua_masalah = []
    for path, ind_id, n_perlu in sasaran:
        data, n, masalah = siapkan(path, ind_id)
        if masalah:
            semua_masalah.append((ind_id, masalah))
            continue
        rencana.append((path, ind_id, data, n))

    if semua_masalah:
        print('GAGAL: penjaga tidak lolos. Tidak satu berkas pun ditulis.\n')
        for ind_id, masalah in semua_masalah:
            print(f'  {ind_id}:')
            for m in masalah[:5]:
                print(f'    - {m}')
        return 1

    total = sum(n for _, _, _, n in rencana)
    print(f'{len(rencana)} indikator, {total} soal akan dipulihkan '
          f'(field: {", ".join(FIELD_DIPULIHKAN)}).')
    print('Penjaga lolos: himpunan id, teks stimulus, dan prompt_gambar_hash '
          'identik di seluruh soal.\n')

    if hanya_periksa:
        for _, ind_id, _, n in rencana:
            print(f'  {ind_id}: {n} soal')
        print('\nMode periksa: tidak ada berkas yang ditulis.')
        return 0

    for path, ind_id, data, n in rencana:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2),
                        encoding='utf-8')
        print(f'  {ind_id}: {n} soal dipulihkan')
    print(f'\nTotal: {total} soal dipulihkan di {len(rencana)} berkas.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
