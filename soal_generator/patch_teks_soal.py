"""Patch penjelasan_konsep, penerapan_nyata, dan panduan pada soal yang sudah ada.

Tidak menyentuh: ilustrasi_svg, ilustrasi_svg_source_hash, status_visual,
prompt_gambar, prompt_gambar_hash, spesifikasi_visual, prompt_aset.

Urutan kerja dibuat gagal-dulu-sebelum-menulis, mengikuti `generate_all.py`:
seluruh teks dihitung di memori lebih dahulu, dan bila ada `soal_type` yang
belum punya teks terdaftar, tidak satu berkas pun ditulis.

Alasannya historis. Versi sebelumnya membaca `soal.get('soal_type', '')`,
padahal `soal_type` tidak pernah disimpan pada soal — ia hanya ada di
`config.json` per indikator. Akibatnya `st` selalu `''`, kedua fungsi penyusun
teks jatuh ke ujung dan mengembalikan `None`, dan menjalankan skrip ini akan
menimpa 2.860 field yang sudah terisi dengan `None`. Sekarang `soal_type`
diambil dari config, dan kedua fungsi mengangkat galat alih-alih
mengembalikan `None`.

Usage:
  python soal_generator/patch_teks_soal.py          -- laporkan saja (default)
  python soal_generator/patch_teks_soal.py --tulis  -- tambal berkasnya
"""
import json
import pathlib
import sys
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from generator import (  # noqa: E402
    TeksDidaktisTidakTerdaftar,
    _butir_generik,
    _penjelasan_pgt,
    _penerapan_nyata_pyn,
    _tambahkan_jawaban_ke_panduan,
    terapkan_panduan_berslot,
)
from visual_spec import source_hash  # noqa: E402
import didaktis_slot  # noqa: E402

ROOT = pathlib.Path(__file__).parent.parent
SOAL_DIR = ROOT / 'soal'
CONFIG = pathlib.Path(__file__).parent / 'config.json'

SVG_FIELDS = {
    'ilustrasi_svg', 'ilustrasi_svg_source_hash', 'status_visual',
    'prompt_gambar', 'prompt_gambar_hash', 'spesifikasi_visual', 'prompt_aset',
}


def muat_soal_type():
    """Peta indikator_id -> soal_type dari config; satu-satunya sumbernya."""
    cfg = json.loads(CONFIG.read_text(encoding='utf-8'))
    return {ind: e['soal_type'] for ind, e in cfg['indicators'].items()
            if e.get('soal_type')}


def siapkan(path, peta):
    """Hitung perubahan di memori.

    Kembalikan (data, jumlah_berubah, kurang) dengan `kurang` berupa himpunan
    (soal_type, field) yang belum punya teks terdaftar. Tidak menulis apa pun.
    """
    data = json.loads(path.read_text(encoding='utf-8'))
    ind_id = data.get('indikator_id') or path.stem
    st = peta.get(ind_id)
    kurang = set()

    if st is None:
        kurang.add((f'<indikator {ind_id} tanpa soal_type di config>', '-'))
        return data, 0, kurang

    # Jangan menulis ulang field didaktis pada indikator yang sudah memenuhi
    # keunikan per jenis. Perubahan struktur isi berlaku hanya pada indikator
    # yang memang belum lolos B2/C2.
    semua = data.get('soal', [])
    perlu_unik = {
        'PGT': len({s.get('penjelasan_konsep') for s in semua
                    if s.get('jenis') == 'PGT'}) < 10,
        'PYN': len({s.get('penerapan_nyata') for s in semua
                    if s.get('jenis') == 'PYN'}) < 10,
    }

    berubah = 0
    for soal in data.get('soal', []):
        jenis = soal.get('jenis', '')
        operasi = soal.get('operasi', '')
        kategori = soal.get('kategori_kecakapan', '')
        svg_backup = {k: soal[k] for k in SVG_FIELDS if k in soal}

        if jenis == 'PGT' and perlu_unik['PGT']:
            # Isi berbasis keluarga tugas didahulukan: ia terikat pada stimulus
            # konkret tiap soal, sedangkan teks lama berlaku sama untuk seluruh
            # soal satu soal_type (TARGET_AKHIR.md butir B2, B3, B4).
            berslot = didaktis_slot.penjelasan_untuk(soal)
            if berslot:
                if soal.get('penjelasan_konsep') != berslot:
                    soal['penjelasan_konsep'] = berslot
                    berubah += 1
            else:
                try:
                    baru = _penjelasan_pgt(soal, st, operasi)
                except TeksDidaktisTidakTerdaftar:
                    kurang.add((st, 'penjelasan_konsep'))
                else:
                    if soal.get('penjelasan_konsep') != baru:
                        soal['penjelasan_konsep'] = baru
                        berubah += 1

        if jenis == 'PYN' and perlu_unik['PYN']:
            berslot = didaktis_slot.penerapan_untuk(soal)
            if berslot:
                if soal.get('penerapan_nyata') != berslot:
                    soal['penerapan_nyata'] = berslot
                    berubah += 1
            else:
                try:
                    baru = _penerapan_nyata_pyn(soal, st, operasi)
                except TeksDidaktisTidakTerdaftar:
                    kurang.add((st, 'penerapan_nyata'))
                else:
                    if soal.get('penerapan_nyata') != baru:
                        soal['penerapan_nyata'] = baru
                        berubah += 1

        if kategori in ('II', 'III'):
            panduan_lama = soal.get('panduan', '')
            if 'Jawaban yang diharapkan:' not in (panduan_lama or ''):
                _tambahkan_jawaban_ke_panduan(soal, kategori)
                if soal.get('panduan') != panduan_lama:
                    berubah += 1

        # Panduan disusun ulang berbasis empat slot bila varian pertanyaannya
        # sudah terdaftar. Dilakukan di sini, bukan lewat pembentukan ulang,
        # supaya 4 indikator yang datanya melenceng dari generator (CLAUDE.md
        # catatan terbuka T3) tidak menjadi penghalang.
        panduan_slot_baru = terapkan_panduan_berslot(dict(soal)).get('panduan')
        if panduan_slot_baru and panduan_slot_baru != soal.get('panduan'):
            soal['panduan'] = panduan_slot_baru
            berubah += 1

        rubrik = soal.get('rubrik')
        if isinstance(rubrik, list) and rubrik:
            sisa = [r for r in rubrik if not _butir_generik(r)]
            if len(sisa) != len(rubrik):
                if not sisa:
                    kurang.add((st, 'rubrik akan kosong tanpa butir generik'))
                else:
                    soal['rubrik'] = sisa
                    berubah += 1

        soal.update(svg_backup)
        spec = soal.get('spesifikasi_visual') or {}
        hash_lama = spec.get('source_hash')
        _segarkan_source_hash(soal, ind_id)
        if spec.get('source_hash') != hash_lama:
            berubah += 1

    # Bila ikatan ke stimulus dan instruksi belum cukup membedakan sepuluh
    # butir, tambahkan lensa belajar/tugas yang berbeda dan sesuai keluarga.
    for jenis, field in (('PGT', 'penjelasan_konsep'),
                         ('PYN', 'penerapan_nyata')):
        rows = [s for s in semua if s.get('jenis') == jenis]
        if perlu_unik[jenis] and len({s.get(field) for s in rows}) < 10:
            for soal in rows:
                lensa = didaktis_slot.lensa_unik(soal, st, field)
                if lensa and lensa not in (soal.get(field) or ''):
                    soal[field] = (soal.get(field) or '').rstrip() + ' ' + lensa
                    berubah += 1
                _segarkan_source_hash(soal, ind_id)

    # Lensa belajar ditambahkan sesudah alur tambalan utama; segarkan hash
    # sekali lagi untuk seluruh soal agar tidak meninggalkan spec kedaluwarsa.
    for soal in semua:
        spec = soal.get('spesifikasi_visual') or {}
        lama = spec.get('source_hash')
        _segarkan_source_hash(soal, ind_id)
        if spec.get('source_hash') != lama:
            berubah += 1

    return data, berubah, kurang


def _segarkan_source_hash(soal, ind_id):
    """Hitung ulang `spesifikasi_visual.source_hash` sesudah field sumber berubah.

    `source_hash` dihitung atas seluruh field soal kecuali field turunan visual,
    jadi ia ikut basi begitu `panduan`, `rubrik`, `penjelasan_konsep`, atau
    `penerapan_nyata` ditambal. Membiarkannya basi membuat `periksa.py` menolak
    soalnya. Hanya kunci ini yang disentuh; isi visual spec tidak diubah,
    sehingga SVG yang sudah disetujui tetap terikat - ikatan itu memakai
    `prompt_gambar_hash`, yang tidak termasuk perhitungan ini.
    """
    spec = soal.get('spesifikasi_visual')
    if isinstance(spec, dict) and 'source_hash' in spec:
        spec['source_hash'] = source_hash(soal, ind_id)


def main():
    # Default gagal-aman: tanpa argumen skrip ini hanya melaporkan. Menulis
    # 6.920 soal menuntut `--tulis` yang disengaja. Sebelumnya kebalikannya,
    # dan itu default yang salah arah untuk skrip sebesar ini - terlebih sejak
    # menjalankannya tidak lagi memunculkan dialog izin.
    hanya_periksa = '--tulis' not in sys.argv[1:]
    peta = muat_soal_type()
    berkas = sorted(SOAL_DIR.glob('*.json'))

    rencana = []
    kurang_semua = defaultdict(set)
    for p in berkas:
        data, berubah, kurang = siapkan(p, peta)
        for st, field in kurang:
            kurang_semua[st].add(field)
        if berubah:
            rencana.append((p, data, berubah))

    if kurang_semua:
        print('GAGAL: ada soal_type tanpa teks didaktis terdaftar. '
              'Tidak satu berkas pun ditulis.\n')
        for st in sorted(kurang_semua):
            print(f'  {st}: {", ".join(sorted(kurang_semua[st]))}')
        print(f'\n{len(kurang_semua)} soal_type perlu dilengkapi lebih dahulu '
              f'di generator.py (_penjelasan_pgt / _penerapan_nyata_pyn).')
        return 1

    total = sum(n for _, _, n in rencana)
    if hanya_periksa:
        print(f'Laporan saja: {total} soal akan berubah di {len(rencana)} berkas. '
              f'Tambahkan --tulis untuk menerapkannya.')
        return 0

    for p, data, n in rencana:
        p.write_text(json.dumps(data, ensure_ascii=False, indent=2),
                     encoding='utf-8')
        print(f'  {p.name}: {n} soal diperbarui')
    print(f'\nTotal: {total} soal diperbarui di {len(rencana)} dari '
          f'{len(berkas)} berkas.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
