"""Pembentukan ulang T10 terbatas; tanpa --tulis hanya memeriksa.

Daftar indikator sengaja eksplisit. Jangan menambahkan indikator batch aktif.
Seluruh hasil disiapkan dan diperiksa sebelum satu berkas pun ditulis.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

from generator import generate_indicator
from visual_spec import image_prompt_hash, source_hash

ROOT = Path(__file__).resolve().parents[1]
INDIKATOR = ('IDR-MTK-B-K3-B.1-KM03-I01',)
BOLEH = {'deskripsi_gambar', 'prompt_gambar', 'prompt_gambar_hash',
         'spesifikasi_visual'}


def siapkan(ind):
    path = ROOT / 'soal' / f'{ind}.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    lama = data['soal']
    baru = generate_indicator(ind, force=True, persist_registry=False)
    assert len(lama) == len(baru) == 40, ind
    assert [s['id'] for s in lama] == [s['id'] for s in baru], ind
    perubahan = Counter()
    for a, b in zip(lama, baru):
        sid = a['id']
        assert a['status_visual'] == 'MENUNGGU_CHATGPT_SITES', sid
        assert not a.get('ilustrasi_svg') and not a.get('ilustrasi_svg_source_hash'), sid
        beda = {k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}
        assert beda <= BOLEH, (sid, beda - BOLEH)
        sa, sb = a['spesifikasi_visual'], b['spesifikasi_visual']
        assert {k for k in sa.keys() | sb.keys() if sa.get(k) != sb.get(k)} <= {
            'deskripsi_gambar', 'source_hash'}, sid
        assert b['prompt_gambar_hash'] == image_prompt_hash(b), sid
        assert sb['source_hash'] == source_hash(b, ind), sid
        assert sb['deskripsi_gambar'] == b['deskripsi_gambar'], sid
        assert f"Kelompok B berisi tepat {b['n_sasaran']} benda" in b['deskripsi_gambar'], sid
        jaw = b.get('pilihan', {}).get(b['jawaban'], b['jawaban'])
        assert str(jaw).replace('.', '') == str(b['n_sasaran']), sid
        perubahan.update(beda)
    assert len({s['prompt_gambar'] for s in baru}) == 40, ind
    print(ind, dict(perubahan))
    print('  prompt unik:', len({s['prompt_gambar'] for s in lama}), '-> 40')
    data['soal'] = baru
    return path, json.dumps(data, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tulis', action='store_true')
    args = parser.parse_args()
    hasil = [siapkan(ind) for ind in INDIKATOR]
    if args.tulis:
        for path, isi in hasil:
            path.write_text(isi, encoding='utf-8')
        print('Ditulis:', len(hasil), 'indikator')
    else:
        print('Pemeriksaan saja; gunakan --tulis untuk menyimpan.')
