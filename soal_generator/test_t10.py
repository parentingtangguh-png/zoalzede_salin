"""Regresi semantik T10; tidak membuat SVG atau mengubah berkas soal."""
import re
import unittest
import copy
import json
from unittest.mock import patch

from generator import _data_peta_t10, _deskripsi_fase_bc
from spatial_views import ruang_tampak, panel_untuk, bidang_target
import patch_t10


class KontrakVisualT10(unittest.TestCase):
    def test_penjaga_menolak_kunci_atau_data_visual_yang_bergeser(self):
        ind = 'IDR-MTK-C-K6-P.3-KM01-I01'
        path = patch_t10.ROOT / 'soal' / f'{ind}.json'
        isi = path.read_bytes()
        sumber = json.loads(isi)['soal']
        for jenis in ('kunci', 'data_visual'):
            hasil = copy.deepcopy(sumber)
            if jenis == 'kunci':
                hasil[0]['jawaban'] = 'pukul 12.00'
            else:
                hasil[0]['spesifikasi_visual']['data']['jam'] = -1
            with patch.object(patch_t10, 'generate_indicator', return_value=hasil):
                with self.assertRaises(AssertionError):
                    patch_t10.siapkan(ind)
            self.assertEqual(path.read_bytes(), isi)

    def test_proyeksi_kubus_memberi_tepat_satu_panel_benar(self):
        ruang = ruang_tampak(['depan', 'atas', 'samping'])
        self.assertGreaterEqual(len(ruang), 40)
        self.assertEqual(len({c[1] for c in ruang}), len(ruang))
        for _, (p, l, t), _ in ruang:
            # Proyeksi independen: hilangkan sumbu pandang dari setiap kubus,
            # lalu hitung koordinat petak unik, bukan memanggil rumus builder.
            kubus = [(x, y, z) for x in range(p) for y in range(l) for z in range(t)]
            for arah, sumbu in [('depan', (0, 2)), ('atas', (0, 1)), ('samping', (1, 2))]:
                proyeksi = {(v[sumbu[0]], v[sumbu[1]]) for v in kubus}
                w = max(x for x, y in proyeksi) + 1
                h = max(y for x, y in proyeksi) + 1
                self.assertEqual(len(proyeksi), w * h)
                s = {'panjang_kubus': p, 'lebar_kubus': l, 'tinggi_kubus': t, 'arah_tampak': arah}
                self.assertEqual(bidang_target(s), (w, h))
                panels = panel_untuk(p, l, t, f'{p}:{l}:{t}:{arah}')
                self.assertEqual(sum((o['mendatar'], o['tegak']) == (w, h) for o in panels), 1)
        with self.assertRaises(ValueError):
            panel_untuk(3, 3, 3, 'kubus simetris')

    def test_jarum_dapat_dibaca_kembali_termasuk_pergeseran_jam(self):
        for jam in range(1, 13):
            for menit in range(60):
                d = _deskripsi_fase_bc({'jam': jam, 'menit': menit}, 'c_clock_reading')
                panjang, pendek = [float(v) for v in re.findall(r'berputar ([\d.]+) derajat', d)]
                self.assertEqual(panjang / 6, menit)
                self.assertEqual(int(pendek // 30) or 12, jam)
                self.assertEqual((pendek % 30) * 2, menit)
                self.assertNotIn(f'{jam:02d}.{menit:02d}', d)

    def test_busur_menyebut_bukaan_dan_kedua_skala(self):
        for sudut in range(5, 180):
            d = _deskripsi_fase_bc({'teks': 'Lihat busur derajat.',
                                   'besar_sudut': sudut}, 'c_measure_angles')
            self.assertEqual(int(re.search(r'bukaan (\d+) derajat', d)[1]), sudut)
            self.assertIn('berlawanan arah jarum jam', d)
            self.assertIn('0 di kanan ke 180 di kiri', d)
            self.assertIn('0 di kiri ke 180 di kanan', d)
            self.assertIn('setiap 1 derajat', d)

    def test_peta_sumbu_tidak_tertukar_dan_ikon_tidak_bertumpuk(self):
        for kolom in 'ABCDE':
            for baris in range(1, 6):
                for tempat in ('sekolah', 'pasar'):
                    s = _data_peta_t10(tempat, kolom, baris)
                    d = _deskripsi_fase_bc(s, 'c_grid_map')
                    self.assertIn(f"ikon {tempat} berlabel '{tempat}' di kolom {kolom} baris {baris}", d)
                    self.assertEqual(len({(o['kolom'], o['baris']) for o in s['objek_peta']}), 3)
                    self.assertNotIn(f'({kolom},{baris})', d)
        with self.assertRaises(ValueError):
            _data_peta_t10('sekolah', 'F', 1)


if __name__ == '__main__':
    unittest.main()
