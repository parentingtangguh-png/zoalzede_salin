"""Regresi semantik T10; tidak membuat SVG atau mengubah berkas soal."""
import re
import unittest

from generator import _data_peta_t10, _deskripsi_fase_bc


class KontrakVisualT10(unittest.TestCase):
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
