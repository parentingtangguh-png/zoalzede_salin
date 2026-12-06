"""Pembentukan ulang T10 terbatas; tanpa --tulis hanya memeriksa.

Daftar indikator sengaja eksplisit. Jangan menambahkan indikator batch aktif.
Seluruh hasil disiapkan dan diperiksa sebelum satu berkas pun ditulis.
"""
import argparse
import json
from collections import Counter
from pathlib import Path

from generator import generate_indicator, load_config
from visual_spec import build_visual_spec, image_prompt_hash, source_hash

if not __debug__:
    raise RuntimeError('Jangan jalankan patch_t10 dengan -O: pemeriksaan wajib aktif.')

ROOT = Path(__file__).resolve().parents[1]
INDIKATOR = (
    'IDR-MTK-B-K3-B.1-KM03-I01',
    'IDR-MTK-C-K6-P.3-KM01-I01',
    'IDR-MTK-C-K6-P.8-KM01-I01',
    'IDR-MTK-C-K6-G.4-KM01-I01',
    'IDR-MTK-C-K6-G.4-KM02-I01',
    'IDR-MTK-C-K6-G.2-KM01-I01',
)
BOLEH = {'deskripsi_gambar', 'prompt_gambar', 'prompt_gambar_hash',
         'spesifikasi_visual'}


def siapkan(ind):
    path = ROOT / 'soal' / f'{ind}.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    lama = data['soal']
    baru = generate_indicator(ind, force=True, persist_registry=False)
    st = load_config()['indicators'][ind]['soal_type']
    tambahan = ({'tempat_peta', 'kolom_peta', 'baris_peta', 'objek_peta'}
                if st == 'c_grid_map' else set())
    if st == 'c_spatial_views':
        tambahan = {'panjang_kubus', 'lebar_kubus', 'tinggi_kubus',
                    'arah_tampak', 'panel_tampak', 'teks', 'pertanyaan',
                    'jawaban', 'panduan', 'rubrik', 'penjelasan_konsep', 'penerapan_nyata'}
    assert len(lama) == len(baru) == 40, ind
    assert [s['id'] for s in lama] == [s['id'] for s in baru], ind
    perubahan = Counter()
    for a, b in zip(lama, baru):
        sid = a['id']
        assert a['status_visual'] == 'MENUNGGU_CHATGPT_SITES', sid
        assert not a.get('ilustrasi_svg') and not a.get('ilustrasi_svg_source_hash'), sid
        beda = {k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}
        assert beda <= BOLEH | tambahan, (sid, beda - BOLEH - tambahan)
        sa, sb = a['spesifikasi_visual'], b['spesifikasi_visual']
        assert {k for k in sa.keys() | sb.keys() if sa.get(k) != sb.get(k)} <= {
            'deskripsi_gambar', 'source_hash', 'data'}, sid
        assert sb == build_visual_spec(ind, st, b), sid
        assert b['prompt_gambar_hash'] == image_prompt_hash(b), sid
        assert sb['source_hash'] == source_hash(b, ind), sid
        assert sb['deskripsi_gambar'] == b['deskripsi_gambar'], sid
        jaw = b.get('pilihan', {}).get(b['jawaban'], b['jawaban'])
        if st == 'b_number_sense':
            assert f"Kelompok B berisi tepat {b['n_sasaran']} benda" in b['deskripsi_gambar'], sid
            assert str(jaw).replace('.', '') == str(b['n_sasaran']), sid
        elif st == 'c_clock_reading':
            assert jaw == f"pukul {b['jam']:02d}.{b['menit']:02d}", sid
        elif st == 'c_measure_angles':
            assert int(jaw) == b['besar_sudut'], sid
        elif st == 'c_grid_map':
            target = [o for o in b['objek_peta'] if o['tempat'] == b['tempat_peta']]
            assert target == [{'tempat': b['tempat_peta'], 'kolom': b['kolom_peta'],
                               'baris': b['baris_peta']}], sid
            assert len({(o['kolom'], o['baris']) for o in b['objek_peta']}) == 3, sid
            koordinat = f"({b['kolom_peta']},{b['baris_peta']})"
            if 'KM01' in ind:
                assert jaw == b['tempat_peta'] and koordinat in b['pertanyaan'], sid
            else:
                assert jaw == koordinat and b['tempat_peta'] in b['pertanyaan'], sid
        elif st == 'c_spatial_views':
            from spatial_views import bidang_target, teks_panel
            assert len({b[k] for k in ('panjang_kubus', 'lebar_kubus', 'tinggi_kubus')}) == 3, sid
            assert [o['label'] for o in b['panel_tampak']] == list('ABC'), sid
            assert len({(o['mendatar'], o['tegak']) for o in b['panel_tampak']}) == 3, sid
            kunci = [o for o in b['panel_tampak']
                     if (o['mendatar'], o['tegak']) == bidang_target(b)]
            assert len(kunci) == 1 and jaw == teks_panel(kunci[0]), sid
            assert len(a['rubrik']) == len(b['rubrik']) == 1, sid
            assert jaw in b['rubrik'][0] and jaw in b['panduan'], sid
            assert jaw not in b['teks'] and jaw not in b['pertanyaan'], sid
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
