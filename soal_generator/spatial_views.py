"""Sumber geometri tampak bangun T10; hanya data/prompt, bukan renderer SVG."""
from itertools import permutations
import hashlib
import random

ARAH = ('depan', 'atas', 'samping')


def ruang_tampak(views):
    if not views or any(v not in ARAH for v in views):
        raise ValueError(f'Arah tampak tidak valid: {views}')
    # Setiap ukuran 3D hanya sekali. Tidak ada variasi dekorasi/ID untuk
    # menyamarkan soal kembar; setiap combo mengubah geometri stimulus.
    return [('identifikasi_tampak', ukuran, views[i % len(views)])
            for i, ukuran in enumerate(permutations(range(2, 7), 3))]


def panel_untuk(panjang, lebar, tinggi, seed):
    if len({panjang, lebar, tinggi}) != 3 or min(panjang, lebar, tinggi) < 1:
        raise ValueError('Tampak memerlukan tiga ukuran positif yang berbeda')
    bidang = [(panjang, tinggi), (panjang, lebar), (lebar, tinggi)]
    rng = random.Random(int(hashlib.sha256(seed.encode()).hexdigest(), 16))
    rng.shuffle(bidang)
    return [{'label': label, 'mendatar': w, 'tegak': h}
            for label, (w, h) in zip('ABC', bidang)]


def bidang_target(soal):
    p, l, t = (soal[k] for k in ('panjang_kubus', 'lebar_kubus', 'tinggi_kubus'))
    return {'depan': (p, t), 'atas': (p, l), 'samping': (l, t)}[soal['arah_tampak']]


def teks_panel(panel):
    return (f"panel {panel['label']} ({panel['mendatar']} petak mendatar "
            f"dan {panel['tegak']} petak tegak)")


def deskripsi_tampak(soal):
    p, l, t = (soal[k] for k in ('panjang_kubus', 'lebar_kubus', 'tinggi_kubus'))
    panels = '; '.join(
        f"panel {o['label']} berisi persegi panjang {o['mendatar']} petak "
        f"mendatar dan {o['tegak']} petak tegak" for o in soal['panel_tampak'])
    return (
        "Bagian atas gambar menampilkan satu susunan kubus satuan rapat "
        f"berbentuk balok penuh: panjang {p} kubus dari kiri ke kanan, "
        f"kedalaman {l} kubus dari depan ke belakang, dan tinggi {t} kubus "
        "dari bawah ke atas. Semua kubus sama besar; tidak ada rongga atau "
        "kubus yang dihilangkan. Pandangan miring memperlihatkan bidang depan, "
        "kanan, dan atas dengan garis kisi satuan yang jelas pada ketiganya. "
        "Panah berlabel 'Depan' berada di depan balok dan mengarah ke belakang; "
        "panah berlabel 'Samping' berada di kanan balok dan mengarah ke kiri. "
        "Kedua panah mengarah mendatar menuju balok. Di bawahnya ada tiga "
        f"panel 2D berjajar dari kiri ke kanan: {panels}. Semua petak persegi "
        "sama ukuran, terisi warna yang sama, bergaris kisi tegas, dan tiap "
        "panel mempunyai ruang tepi terpisah. Pada proyeksi dari atas, sisi "
        "depan berada di bawah; pada proyeksi dari samping kanan, sisi depan "
        "berada di kiri. "
        "Tulisan yang tampil hanya 'Depan', 'Samping', dan label 'A', 'B', 'C' "
        "pada panel masing-masing. Jangan menuliskan ukuran, nama arah pada "
        "panel 2D, atau tanda panel benar."
    )
