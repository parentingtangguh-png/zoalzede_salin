"""Penyusun panduan orang tua berbasis empat slot wajib.

Dokumen induk bagian 1 (revisi 5 Desember 2026) menetapkan bahwa pembaca
panduan adalah orang tua yang belum tentu memahami materi soal, dan panduan
berhasil bila orang tua itu menjadi paham lalu mampu menuntun anaknya tanpa
membacakan jawaban. Karena itu panduan memuat empat slot berurutan - yang
diminta, cara orang tua memastikan sendiri, kalimat menuntun, miskonsepsi
khas beserta cara meluruskannya - lalu ditutup kalimat kunci, seluruhnya
paling banyak 90 kata.

Slot dikunci pada **varian pertanyaan**, bukan pada `soal_type`. Alasannya
empiris: satu `soal_type` memuat 6 sampai 12 varian tugas yang menuntut
panduan berbeda, sementara varian yang sama berulang di beberapa `soal_type`
("Apa nama tempat angka ... yang ditandai?" muncul pada tiga tipe). Mengunci
pada varian membuat satu slot yang ditulis dipakai lintas tipe, dan membuat
panduan mengikuti apa yang sebenarnya ditanyakan.

Bank soal memuat 441 varian pertanyaan. Varian yang belum terdaftar di sini
tidak disusun ulang: `susun()` mengembalikan None dan panduan lamanya tetap
dipakai, sehingga migrasi dapat dicicil tanpa merusak soal lain. Kemajuannya
terbaca pada butir A1, A4, A5, A6, dan A7 di `ukur_ceklis.py`.
"""
import re

BATAS_KATA = 90

TEMPAT = ['satuan', 'puluhan', 'ratusan', 'ribuan', 'puluh ribuan',
          'ratus ribuan', 'jutaan']


class PanduanTerlaluPanjang(Exception):
    """Diangkat bila panduan tersusun melebihi batas 90 kata.

    Galat, bukan pemotongan diam-diam: panduan yang terpotong kehilangan slot
    dan berhenti memenuhi definisinya.
    """


def pola_pertanyaan(pertanyaan):
    """Normalkan pertanyaan menjadi kunci varian.

    Imbuhan Kategori III dilepas karena ia ditambahkan seragam ke banyak soal
    dan bukan bagian dari tugasnya. Bilangan diganti N agar satu varian
    mencakup seluruh nilai parameternya.
    """
    q = str(pertanyaan or '')
    q = re.sub(r'\s*Sampaikan jawabanmu.*$', '', q)
    q = re.sub(r'[-+]?\d+(?:[.,]\d+)*', 'N', q)
    return re.sub(r'\s+', ' ', q).strip()


def _angka(n):
    """Format bilangan dengan pemisah ribuan gaya Indonesia.

    Nilai kosong mengangkat galat, tidak dicetak sebagai "None": panduan rusak
    yang terbit lebih buruk daripada panduan lama yang dipertahankan.
    """
    if n is None or n == '':
        raise ValueError('nilai kosong tidak dapat diformat')
    try:
        return f"{int(n):,}".replace(',', '.')
    except (TypeError, ValueError):
        return str(n)


def _urut_tempat(n):
    """Daftar nama tempat dari kanan sepanjang digit bilangan."""
    digit = len(str(abs(int(n))))
    return TEMPAT[:digit]


def _angka_pada(n, posisi):
    """Digit yang berdiri pada nama tempat tertentu."""
    if posisi not in TEMPAT:
        return None
    s = str(abs(int(n)))
    idx = TEMPAT.index(posisi)
    return int(s[-(idx + 1)]) if idx < len(s) else 0


# ── slot per varian ─────────────────────────────────────────────────────────

def _slot_nama_tempat(soal):
    n = soal.get('n')
    posisi = soal.get('posisi')
    angka = soal.get('angka_ditanya', soal.get('angka'))
    runut = ', '.join(_urut_tempat(n))
    return {
        'ditanyakan': 'nama tempat angka yang ditandai, bukan nilainya',
        'memastikan': f'hitung posisi dari kanan - {runut}. Angka {angka} '
                      f'berdiri di tempat {posisi}',
        'menuntun': 'minta anak menunjuk angka paling kanan dan menyebut '
                    '"satuan", lalu bergeser ke kiri satu per satu sampai '
                    'tiba di angka bertanda',
        'miskonsepsi': f'Jika anak menyebut nilainya, tanyakan "itu nilainya; '
                       f'kalau nama tempatnya, apa?"',
    }


def _slot_nilai_tempat(soal):
    n = soal.get('n')
    posisi = soal.get('posisi')
    angka = _angka_pada(n, posisi)
    runut = ', '.join(_urut_tempat(n))
    return {
        'ditanyakan': f'nilai angka di tempat {posisi}, bukan angkanya sendiri',
        'memastikan': f'hitung posisi dari kanan - {runut}. Di tempat {posisi} '
                      f'berdiri angka {angka}',
        'menuntun': 'minta anak menutup angka lain dengan jari, lalu tanya '
                    '"angka ini berdiri di tempat apa, dan berapa nilainya di situ?"',
        'miskonsepsi': f'Jika anak menjawab {angka}, itu angkanya, bukan nilainya '
                       f'di tempat {posisi}.',
    }


def _slot_nama_bilangan(soal):
    n = soal.get('n')
    return {
        'ditanyakan': f'cara membaca {_angka(n)} dengan kata, bukan menghitung apa pun',
        'memastikan': 'baca dari kelompok terbesar: sebut ribuannya, lalu '
                      'ratusan, puluhan, dan satuan yang tersisa',
        'menuntun': 'minta anak membacanya nyaring sambil menunjuk tiap '
                    'kelompok angka dari kiri',
        'miskonsepsi': 'Angka nol tidak dibaca, tetapi tetap menahan posisi - '
                       'jangan sampai anak melompati tempatnya.',
    }


def _slot_lambang_bilangan(soal):
    n = soal.get('n')
    return {
        'ditanyakan': 'menuliskan nama bilangan itu menjadi angka',
        'memastikan': f'tulis nilai setiap kelompok lalu gabungkan; {_angka(n)} '
                      f'punya {len(str(abs(int(n))))} angka',
        'menuntun': 'minta anak menyebutkan dulu ada berapa ribuan, ratusan, '
                    'puluhan, dan satuan, baru menuliskannya',
        'miskonsepsi': 'Tempat yang tidak disebut diisi nol, bukan dikosongkan '
                       'atau dilewati.',
    }


def _slot_uraikan_nilai_tempat(soal):
    n = soal.get('n')
    bagian = []
    s = str(abs(int(n)))
    for i, d in enumerate(s):
        if d != '0':
            bagian.append(_angka(int(d) * 10 ** (len(s) - i - 1)))
    return {
        'ditanyakan': f'menguraikan {_angka(n)} menjadi jumlah nilai tempatnya',
        'memastikan': 'ambil tiap angka yang bukan nol, kalikan dengan nilai '
                      f'tempatnya, lalu jumlahkan: {" + ".join(bagian)}',
        'menuntun': 'minta anak menyebut nilai satu angka saja lebih dahulu, '
                    'lalu lanjut ke angka berikutnya',
        'miskonsepsi': 'Tempat bernilai nol tidak ditulis sebagai suku, '
                       'tetapi tetap menentukan posisi angka lainnya.',
    }


def _slot_bilangan_terbentuk(soal):
    bagian = [f"{_angka(soal[k] * p)} ({k})"
              for k, p in (('ribuan', 1000), ('ratusan', 100),
                           ('puluhan', 10), ('satuan', 1))
              if soal.get(k)]
    return {
        'ditanyakan': 'menggabungkan nilai tempat menjadi satu bilangan',
        'memastikan': f'jumlahkan seluruh sukunya: {" + ".join(bagian)}',
        'menuntun': 'minta anak menuliskan sukunya bertingkat lurus menurut '
                    'tempatnya, lalu menjumlahkan dari kanan',
        'miskonsepsi': 'Tempat yang tidak muncul pada stimulus bernilai nol, '
                       'bukan dilewati sehingga bilangannya memendek.',
    }


def _slot_banding_simbol(soal):
    """Dua nilai yang dibandingkan tidak selalu tersimpan sebagai field.

    Pada sebagian indikator keduanya hanya ada di `teks` berbentuk "A ___ B".
    Membaca `a`/`b` saja menghasilkan panduan berbunyi "membandingkan None
    dengan None", jadi `teks` dipakai sebagai sumber kedua. Bila keduanya tidak
    terbaca, galat diangkat agar panduan lamanya dipertahankan, bukan diganti
    dengan teks rusak.
    """
    kiri, kanan = soal.get('a'), soal.get('b')
    if kiri is None or kanan is None:
        cocok = re.match(r'\s*(\S+)\s*_{2,}\s*(\S+)\s*$', str(soal.get('teks') or ''))
        if not cocok:
            raise ValueError('dua nilai yang dibandingkan tidak terbaca')
        kiri, kanan = cocok.group(1), cocok.group(2)

    desimal = ',' in f'{kiri}{kanan}'
    if desimal:
        memastikan = ('samakan banyak angka di belakang koma dengan menambah '
                      'nol, lalu bandingkan seperti bilangan biasa')
        miskonsepsi = ('Angka di belakang koma yang lebih banyak tidak berarti '
                       'lebih besar: 0,5 lebih besar daripada 0,30.')
    else:
        memastikan = ('bandingkan angka dari tempat tertinggi; yang pertama '
                      'berbeda menentukan hasilnya')
        miskonsepsi = ('Simbol selalu menganga ke bilangan yang lebih besar; '
                       'bilangan berangka lebih banyak belum tentu lebih besar.')
    return {
        'ditanyakan': f'membandingkan {_angka(kiri)} dengan {_angka(kanan)}, '
                      f'lalu memilih simbolnya',
        'memastikan': memastikan,
        'menuntun': 'minta anak menyebut kedua bilangan nyaring, lalu bertanya '
                    'mana yang lebih besar sebelum memilih simbol',
        'miskonsepsi': miskonsepsi,
    }


def _slot_kelipatan_sampai(soal):
    # Kuncinya berupa daftar panjang - pada batas 40 saja sudah 20 bilangan -
    # sehingga slotnya harus sangat padat agar seluruh panduan tetap <= 90 kata.
    n, batas = soal.get('n'), soal.get('batas')
    return {
        'ditanyakan': f'kelipatan {n} sampai {batas}, bukan faktornya',
        'memastikan': f'mulai {n}, tambah {n} berulang, berhenti setelah melewati {batas}',
        'menuntun': 'minta anak menambah sendiri selangkah demi selangkah, nyaring',
        'miskonsepsi': f'{n} sendiri ikut, dan {batas} ikut bila habis dibagi {n}.',
    }


def _slot_faktor(soal):
    n = soal.get('n')
    return {
        'ditanyakan': f'semua bilangan yang membagi {n} tanpa sisa',
        'memastikan': f'coba 1, 2, 3, dan seterusnya; setiap kali habis, '
                      f'pembaginya dan hasilnya sama-sama faktor {n}',
        'menuntun': 'minta anak mencari pasangan: "berapa dikali berapa '
                    f'hasilnya {n}?"',
        'miskonsepsi': f'1 dan {n} selalu termasuk faktor, dan sering terlupa.',
    }


_SLOT = {
    'Apa nama tempat angka N yang ditandai?': _slot_nama_tempat,
    'Apa nama bilangan tersebut dalam bahasa Indonesia?': _slot_nama_bilangan,
    'Tuliskan lambang bilangan tersebut dengan angka.': _slot_lambang_bilangan,
    'Uraikan bilangan tersebut menurut nilai tempatnya.': _slot_uraikan_nilai_tempat,
    'Bilangan cacah berapa yang terbentuk?': _slot_bilangan_terbentuk,
    'Pilih simbol yang tepat: <, =, atau >.': _slot_banding_simbol,
    'Sebutkan semua kelipatan N sampai N.': _slot_kelipatan_sampai,
    'Tentukan semua faktor positif dari N.': _slot_faktor,
}

# Varian "Berapa nilai angka pada tempat <nama>?" berbeda kata per nama tempat,
# tetapi panduannya satu bentuk; didaftarkan lewat pola agar tidak diulang.
_SLOT_POLA = [
    (re.compile(r'^Berapa nilai angka pada tempat [a-z ]+\?$'), _slot_nilai_tempat),
]


def slot_untuk(soal):
    """Kembalikan fungsi slot untuk varian pertanyaan soal, atau None."""
    pola = pola_pertanyaan(soal.get('pertanyaan'))
    fn = _SLOT.get(pola)
    if fn:
        return fn
    for rx, kandidat in _SLOT_POLA:
        if rx.match(pola):
            return kandidat
    return None


def susun(soal, kunci_teks):
    """Susun panduan berslot, atau None bila varian pertanyaannya belum terdaftar.

    Urutan slot tetap dan kalimat kunci selalu terakhir, sehingga panduan tidak
    lagi dirakit dengan tempel-menempel yang membuat urutannya kacau.
    """
    fn = slot_untuk(soal)
    if fn is None:
        return None
    try:
        slot = fn(soal)
    except (KeyError, TypeError, ValueError):
        return None

    bagian = [
        f"Yang diminta: {slot['ditanyakan']}.",
        f"Cara memastikan: {slot['memastikan']}.",
        f"Menuntun: {slot['menuntun']}.",
        slot['miskonsepsi'].strip(),
    ]
    isi_slot = re.sub(r'\s+', ' ', ' '.join(bagian)).strip().replace('..', '.')

    # Batas 90 kata mengikat keempat slot saja. Kalimat kunci dikecualikan:
    # panjangnya ditentukan jawaban soal, bukan panduannya - jawaban berupa
    # daftar seperti seluruh kelipatan 2 sampai 100 memuat 50 bilangan dan akan
    # menghabiskan batas itu sendirian.
    if len(isi_slot.split()) > BATAS_KATA:
        raise PanduanTerlaluPanjang(
            f"Soal {soal.get('id')}: empat slot {len(isi_slot.split())} kata, "
            f"melebihi batas {BATAS_KATA}. Padatkan slotnya; jangan dipotong.")

    if kunci_teks in (None, ''):
        return isi_slot
    return f"{isi_slot} Jawaban yang diharapkan: {kunci_teks}."
