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

TEMPAT_DESIMAL = ['persepuluhan', 'perseratusan', 'perseribuan']


def _desimal_dari_teks(soal):
    """Nilai desimal pada stimulus, atau None bila soalnya bukan desimal."""
    cocok = re.search(r'(\d+,\d+)', str(soal.get('teks') or ''))
    return cocok.group(1) if cocok else None


def _slot_nama_tempat(soal):
    desimal = _desimal_dari_teks(soal)
    if desimal:
        posisi = soal.get('posisi') or soal.get('tempat')
        angka = soal.get('angka_ditanya', soal.get('angka'))
        belakang = desimal.split(',')[1]
        runut = ', '.join(TEMPAT_DESIMAL[:len(belakang)])
        return {
            'ditanyakan': 'nama tempat angka yang ditandai pada bilangan desimal',
            'memastikan': f'hitung dari koma ke kanan - {runut}. Angka {angka} '
                          f'berdiri di tempat {posisi}',
            'menuntun': 'minta anak menunjuk koma, lalu bergeser satu angka ke '
                        'kanan sambil menyebut nama tempatnya',
            'miskonsepsi': 'Di belakang koma urutannya dibaca dari koma ke kanan, '
                           'kebalikan dari bilangan bulat yang dibaca dari kanan.',
        }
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
    desimal = _desimal_dari_teks(soal)
    # Soal desimal menyimpan nama tempat pada `tempat`, soal bilangan bulat
    # pada `posisi`. Keduanya dibaca agar satu slot melayani kedua bentuk.
    posisi = soal.get('posisi') or soal.get('tempat')
    if desimal and posisi in TEMPAT_DESIMAL:
        belakang = desimal.split(',')[1]
        idx = TEMPAT_DESIMAL.index(posisi)
        angka = int(belakang[idx]) if idx < len(belakang) else 0
        satuan = '0,' + '0' * idx + '1'
        return {
            'ditanyakan': f'nilai angka di tempat {posisi}, bukan angkanya sendiri',
            'memastikan': f'di tempat {posisi} berdiri angka {angka}, dan satu '
                          f'satuan di tempat itu bernilai {satuan}',
            'menuntun': 'minta anak menyebut angka itu, lalu bertanya "satu bagian '
                        'di tempat ini bernilai berapa?"',
            'miskonsepsi': f'{angka} adalah angkanya; nilainya mengecil mengikuti '
                           f'tempatnya di belakang koma.',
        }
    n = soal.get('n')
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
        cocok = re.match(r'\s*(.+?)\s*_{2,}\s*(.+?)\s*$', str(soal.get('teks') or ''))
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


def _pecahan_dari_teks(soal):
    """Ambil dua ruas dan operatornya dari teks "A op B = ___"."""
    cocok = re.match(r'\s*(\S+)\s*([+\-−x×÷:/])\s*(\S+)\s*=',
                     str(soal.get('teks') or ''))
    if not cocok:
        raise ValueError('ruas operasi tidak terbaca dari teks')
    return cocok.group(1), cocok.group(2), cocok.group(3)


def _slot_hasil_operasi(soal):
    """Dua tugas berbeda memakai pertanyaan "Berapa hasilnya?".

    Yang satu hitungan langsung dengan field `operasi`, `a`, dan `b`. Yang lain
    soal cerita KPK yang seluruh datanya hanya ada di stimulus. Keduanya
    dibedakan di sini, sebab panduannya tidak boleh tertukar.
    """
    a, b, operasi = soal.get('a'), soal.get('b'), soal.get('operasi')
    if operasi and a is not None and b is not None:
        if operasi == 'penj':
            return {
                'ditanyakan': f'hasil {_angka(a)} ditambah {_angka(b)}',
                'memastikan': 'jumlahkan kolom per kolom mulai dari satuan; '
                              'bila satu kolom lebih dari 9, simpan 1 ke kolom kiri',
                'menuntun': 'minta anak menulis kedua bilangan bertingkat lurus '
                            'menurut nilai tempat, lalu mengerjakan dari kanan',
                'miskonsepsi': 'Simpanan paling sering terlupa - periksa ulang '
                               'kolom yang hasilnya dua angka.',
            }
        return {
            'ditanyakan': f'hasil {_angka(a)} dikurangi {_angka(b)}',
            'memastikan': 'kurangi kolom per kolom mulai dari satuan; bila tidak '
                          'cukup, pinjam satu dari kolom kiri',
            'menuntun': 'minta anak menulis kedua bilangan bertingkat lurus '
                        'menurut nilai tempat, lalu mengerjakan dari kanan',
            'miskonsepsi': 'Sesudah meminjam, angka di kolom kiri harus berkurang '
                           'satu - langkah itu sering dilewati.',
        }

    menit = re.findall(r'setiap\s+(\d+)\s+menit', str(soal.get('teks') or ''))
    if len(menit) == 2:
        x, y = menit
        return {
            'ditanyakan': 'kapan kedua kejadian bertemu lagi pertama kali, '
                          'yaitu KPK-nya',
            'memastikan': f'sebut kelipatan {x} dan kelipatan {y}, lalu cari '
                          f'bilangan terkecil yang muncul di kedua daftar',
            'menuntun': 'minta anak menulis dua baris kelipatan sejajar, lalu '
                        'menunjuk angka pertama yang sama',
            'miskonsepsi': f'Mengalikan {x} dengan {y} belum tentu yang terkecil; '
                           f'yang dicari pertemuan paling awal.',
        }
    kelompok = re.search(r'(\d+)\D+?(\d+)\D+?kelompok sama rata',
                         str(soal.get('teks') or ''))
    if kelompok:
        x, y = kelompok.group(1), kelompok.group(2)
        return {
            'ditanyakan': 'kelompok terbanyak yang bisa dibentuk sama rata, '
                          'yaitu FPB-nya',
            'memastikan': f'daftar pembagi {x} dan pembagi {y}, lalu ambil yang '
                          f'terbesar dan muncul di kedua daftar',
            'menuntun': 'minta anak mencari pembagi bersama satu per satu, mulai '
                        'dari yang kecil, lalu memilih yang terbesar',
            'miskonsepsi': 'Yang dicari pembagi bersama terbesar, bukan hasil '
                           'kali atau selisih kedua bilangan.',
        }
    raise ValueError('bentuk tugas "Berapa hasilnya?" tidak dikenali')


def _slot_kotak_kosong(soal):
    kiri, op, kanan = None, None, None
    cocok = re.match(r'\s*(\S+)\s*([+\-−x×:÷])\s*(\S+)\s*=\s*(\S+)',
                     str(soal.get('teks') or ''))
    if cocok:
        kiri, op, kanan, hasil = cocok.groups()
    else:
        raise ValueError('kalimat matematika tidak terbaca')
    kotak_di_hasil = '_' in hasil
    diketahui = kiri if '_' in kanan else kanan
    if op == '+':
        cara = ('kurangi hasilnya dengan suku yang diketahui'
                if not kotak_di_hasil else 'jumlahkan kedua suku yang diketahui')
    elif op in ('-', '−'):
        cara = ('kurangi kedua bilangan yang diketahui' if not kotak_di_hasil
                else 'kurangi bilangan pertama dengan bilangan kedua')
    elif op in ('x', '×'):
        cara = ('bagi hasilnya dengan faktor yang diketahui'
                if not kotak_di_hasil else 'kalikan kedua faktor yang diketahui')
    else:
        cara = ('bagi bilangan pertama dengan hasilnya' if not kotak_di_hasil
                else 'bagi bilangan pertama dengan pembaginya')
    return {
        'ditanyakan': 'bilangan yang membuat kalimat matematika itu benar',
        'memastikan': cara + ', lalu uji dengan memasukkannya kembali',
        'menuntun': 'minta anak menutup kotak dengan jari dan bertanya "berapa '
                    'lagi yang dibutuhkan agar sama?"',
        'miskonsepsi': f'Kotak pada a {op} ___ = b tidak dicari dengan operasi '
                       f'yang sama seperti tanda yang terlihat; periksa ulang '
                       f'dengan memasukkan jawabannya.',
    }


def _slot_luas_bangun(soal):
    teks = str(soal.get('teks') or '')
    angka = [int(x) for x in re.findall(r'(\d+)\s*cm', teks)]
    if not angka:
        raise ValueError('ukuran bangun tidak terbaca')
    if teks.lower().startswith('persegi:') and len(angka) == 1:
        sisi = angka[0]
        return {
            'ditanyakan': 'luas persegi itu, bukan kelilingnya',
            'memastikan': f'seluruh sisi persegi sama panjang, jadi luas = sisi x '
                          f'sisi, yaitu {sisi} x {sisi}',
            'menuntun': 'minta anak menyebut panjang satu sisi, lalu bertanya '
                        '"berapa petak satuan muat per baris, dan ada berapa baris?"',
            'miskonsepsi': f'Mengalikan sisi dengan 4 menghasilkan keliling, '
                           f'bukan luas.',
        }
    if len(angka) < 2:
        raise ValueError('ukuran bangun tidak terbaca')
    if teks.lower().startswith('segitiga'):
        alas, tinggi = angka[0], angka[1]
        return {
            'ditanyakan': 'luas segitiga itu, bukan kelilingnya',
            'memastikan': f'luas segitiga = alas x tinggi : 2, yaitu '
                          f'{alas} x {tinggi} : 2',
            'menuntun': 'minta anak menunjuk mana alas dan mana tinggi lebih '
                        'dahulu, baru menghitung',
            'miskonsepsi': 'Pembagian dua paling sering terlupa; tinggi juga '
                           'harus tegak lurus pada alas, bukan sisi miringnya.',
        }
    p, l = angka[0], angka[1]
    return {
        'ditanyakan': 'luas bangun itu, bukan kelilingnya',
        'memastikan': f'luas = panjang x lebar, yaitu {p} x {l}',
        'menuntun': 'minta anak membayangkan bangun itu ditutup petak satuan, '
                    'lalu menghitung banyak petak per baris dikali jumlah baris',
        'miskonsepsi': 'Menjumlahkan sisi menghasilkan keliling, bukan luas.',
    }


def _slot_perkiraan_luas(soal):
    total = soal.get('total_grid')
    return {
        'ditanyakan': 'perkiraan luas bidang, bukan hitungan yang tepat',
        'memastikan': f'hitung petak yang penuh, lalu pasangkan petak-petak '
                      f'separuh menjadi petak utuh; seluruh grid {total} petak',
        'menuntun': 'minta anak menandai petak penuh lebih dahulu, baru menimbang '
                    'petak yang terpotong',
        'miskonsepsi': 'Perkiraan yang dekat sudah benar; petak separuh tidak '
                       'dihitung utuh dan tidak pula diabaikan.',
    }


def _slot_kelipatan_uji(soal):
    n, uji = soal.get('n'), soal.get('uji')
    return {
        'ditanyakan': f'apakah {uji} termasuk kelipatan {n}',
        'memastikan': f'bagi {uji} dengan {n}; bila tidak bersisa, ia kelipatan',
        'menuntun': f'minta anak menyebut {n}, lalu menambah {n} berulang sampai '
                    f'melewati {uji}, dan melihat apakah {uji} terucap',
        'miskonsepsi': f'Kelipatan {n} selalu {n} atau lebih besar - jangan '
                       f'tertukar dengan faktor, yang justru membagi habis.',
    }


def _slot_faktor_uji(soal):
    n, uji = soal.get('n'), soal.get('uji')
    return {
        'ditanyakan': f'apakah {uji} membagi {n} tanpa sisa',
        'memastikan': f'bagi {n} dengan {uji}; bila sisanya nol, ia faktor',
        'menuntun': f'minta anak mencari pasangan: "{uji} dikali berapa hasilnya '
                    f'{n}?" Bila tidak ada bilangan bulat, bukan faktor',
        'miskonsepsi': f'Faktor {n} tidak pernah lebih besar daripada {n} - '
                       f'jangan tertukar dengan kelipatan.',
    }


def _slot_jenis_sudut(soal):
    besar = soal.get('besar_sudut')
    return {
        'ditanyakan': f'jenis sudut {besar} derajat, bukan besarnya',
        'memastikan': 'kurang dari 90 lancip, tepat 90 siku-siku, antara 90 dan '
                      '180 tumpul, tepat 180 lurus',
        'menuntun': 'minta anak membandingkan sudut itu dengan pojok kertas, '
                    'yang besarnya tepat 90 derajat',
        'miskonsepsi': 'Sudut yang digambar panjang kakinya tidak menjadi lebih '
                       'besar; yang menentukan hanya bukaannya.',
    }


def _slot_pecahan_tambah(soal):
    kiri, _, kanan = _pecahan_dari_teks(soal)
    return {
        'ditanyakan': f'hasil {kiri} ditambah {kanan}',
        'memastikan': 'samakan penyebutnya lebih dahulu, lalu jumlahkan '
                      'pembilangnya saja; penyebut tidak dijumlahkan',
        'menuntun': 'minta anak mencari penyebut yang sama, lalu mengubah kedua '
                    'pecahan sebelum menjumlahkan',
        'miskonsepsi': 'Menjumlahkan penyebut adalah kekeliruan paling sering: '
                       '1/2 + 1/4 bukan 2/6.',
    }


def _slot_pecahan_kurang(soal):
    kiri, _, kanan = _pecahan_dari_teks(soal)
    return {
        'ditanyakan': f'hasil {kiri} dikurangi {kanan}',
        'memastikan': 'samakan penyebutnya lebih dahulu, lalu kurangi '
                      'pembilangnya saja; penyebut tidak dikurangi',
        'menuntun': 'minta anak menggambar dua batang sama panjang yang dibagi '
                    'menurut penyebutnya, lalu mencoret bagian yang diambil',
        'miskonsepsi': 'Penyebut tetap, hanya pembilang yang berkurang.',
    }


def _slot_pecahan_kali(soal):
    kiri, _, kanan = _pecahan_dari_teks(soal)
    return {
        'ditanyakan': f'hasil {kiri} dikali {kanan}',
        'memastikan': 'kalikan pembilang dengan pembilang dan penyebut dengan '
                      'penyebut; bilangan bulat dianggap berpenyebut 1',
        'menuntun': f'minta anak membaca {kiri} dikali {kanan} sebagai "sebanyak '
                    f'{kanan} kali {kiri}", lalu menyederhanakannya',
        'miskonsepsi': 'Perkalian pecahan tidak menuntut penyebut disamakan - '
                       'aturan itu hanya untuk penjumlahan dan pengurangan.',
    }


def _slot_pecahan_bagi(soal):
    kiri, _, kanan = _pecahan_dari_teks(soal)
    return {
        'ditanyakan': f'hasil {kiri} dibagi {kanan}',
        'memastikan': f'membagi dengan {kanan} sama dengan mengali kebalikannya, '
                      f'lalu sederhanakan',
        'menuntun': f'minta anak membacanya sebagai "{kiri} dibagi rata menjadi '
                    f'{kanan} bagian, berapa satu bagiannya?"',
        'miskonsepsi': 'Kebalikan hanya diambil pada bilangan pembagi, bukan '
                       'pada keduanya.',
    }


def _slot_urut_pecahan(soal):
    teks = str(soal.get('teks') or '')
    daftar = ', '.join(re.findall(r'\d+/\d+', teks))
    turun = 'terbesar ke' in str(soal.get('pertanyaan') or '')
    arah = 'terbesar lebih dahulu' if turun else 'terkecil lebih dahulu'
    return {
        'ditanyakan': f'mengurutkan {daftar}, {arah}',
        'memastikan': 'samakan penyebutnya, lalu bandingkan pembilangnya; bila '
                      'pembilangnya sama, penyebut lebih kecil berarti lebih besar',
        'menuntun': 'minta anak membayangkan satu kue yang dipotong sebanyak '
                    'penyebutnya, lalu membandingkan besar potongannya',
        'miskonsepsi': 'Penyebut lebih besar tidak berarti pecahannya lebih '
                       'besar: 1/4 lebih kecil daripada 1/3.',
    }


def _slot_kalender(soal):
    if soal.get('banyak_bulan'):
        return {
            'ditanyakan': 'jumlah hari seluruh rentang bulan itu',
            'memastikan': 'baca jumlah hari tiap bulan pada tabel, lalu '
                          'jumlahkan hanya bulan yang termasuk rentangnya',
            'menuntun': 'minta anak menunjuk baris pertama rentang, lalu '
                        'menjumlahkan menurun sambil menyebut angkanya',
            'miskonsepsi': 'Setiap bulan tidak sama panjang; menaksir 30 hari '
                           'untuk semua bulan akan meleset.',
        }
    nama = soal.get('bulan_mulai')
    return {
        'ditanyakan': 'berapa bulan penuh dan berapa sisa harinya',
        'memastikan': f'kurangi durasinya dengan panjang {nama}, lalu bulan '
                      f'berikutnya, sampai sisanya kurang dari panjang bulan '
                      f'berikutnya',
        'menuntun': 'minta anak mencoret bulan demi bulan pada tabel sambil '
                    'mencatat sisa harinya',
        'miskonsepsi': 'Panjang bulan berbeda-beda, jadi tidak bisa dibagi 30 '
                       'begitu saja; ikuti angka pada tabel.',
    }


def _slot_hari_minggu_sisa(soal):
    cocok = re.search(r'(\d+)\s*hari', str(soal.get('teks') or ''))
    if not cocok:
        raise ValueError('jumlah hari tidak terbaca')
    n = int(cocok.group(1))
    return {
        'ditanyakan': f'{n} hari dinyatakan sebagai minggu penuh beserta sisa harinya',
        'memastikan': f'bagi {n} dengan 7: hasil baginya jumlah minggu, sisanya '
                      f'jumlah hari',
        'menuntun': f'minta anak menghitung mundur 7-7 dari {n} sambil mencatat '
                    f'berapa kali, lalu melihat sisa yang kurang dari 7',
        'miskonsepsi': 'Sisa harus lebih kecil dari 7; bila masih 7 atau lebih, '
                       'berarti masih ada satu minggu penuh yang belum dihitung.',
    }


def _slot_pola_aturan(soal):
    objek, unit = soal.get('objek'), soal.get('unit')
    return {
        'ditanyakan': 'aturan yang mendasari pola, bukan jumlah seluruh objeknya',
        'memastikan': f'lihat dari kiri, hitung berapa {objek} muncul sebelum '
                      f'susunannya mengulang dari awal - di sini {unit}',
        'menuntun': 'minta anak menutup bagian kanan dengan tangan, lalu bertanya '
                    '"potongan sekecil apa yang kalau diulang jadi seperti ini?"',
        'miskonsepsi': 'Menyebut jumlah total berarti anak menghitung, belum '
                       'melihat pola - tanyakan bagian mana yang muncul lagi.',
    }


def _slot_pola_lengkapi(soal):
    objek, unit = soal.get('objek'), soal.get('unit')
    return {
        'ditanyakan': f'objek apa yang seharusnya mengisi posisi kosong',
        'memastikan': f'setiap kelompok berisi {unit} {objek}; hitung posisi '
                      f'kosong itu jatuh di urutan keberapa dalam kelompoknya',
        'menuntun': 'minta anak menelusuri dari posisi pertama sambil menyebut '
                    'urutannya, sampai tiba di tempat yang kosong',
        'miskonsepsi': 'Posisi kosong ditentukan aturan pola, bukan oleh objek '
                       'yang kebetulan ada di sebelahnya.',
    }


def _slot_pola_operasi(soal):
    operasi, step = soal.get('operasi'), soal.get('step')
    nama = 'penjumlahan' if operasi == 'penj' else 'pengurangan'
    arah = 'bertambah' if operasi == 'penj' else 'berkurang'
    return {
        'ditanyakan': f'operasi beserta besar perubahannya, bukan suku berikutnya',
        'memastikan': f'kurangkan dua suku berurutan; selisihnya tetap {step}, '
                      f'dan barisannya {arah}, jadi aturannya {nama} {step}',
        'menuntun': 'minta anak menghitung selisih dua suku pertama, lalu '
                    'memeriksa apakah selisih itu sama pada pasangan berikutnya',
        'miskonsepsi': 'Satu pasang suku belum cukup - aturan baru pasti bila '
                       'selisihnya sama di seluruh barisan.',
    }


def _slot_pola_barisan_baru(soal):
    operasi, step, awal = soal.get('operasi'), soal.get('step'), soal.get('awal_baru')
    nama = 'tambah' if operasi == 'penj' else 'kurangi'
    return {
        'ditanyakan': f'barisan baru mulai dari {awal} dengan aturan yang sama',
        'memastikan': f'aturannya {nama} {step}; mulai dari {awal}, {nama} {step} '
                      f'berulang untuk mendapat suku berikutnya',
        'menuntun': f'minta anak menulis {awal} dahulu, lalu menyebut hasil tiap '
                    f'langkah nyaring sebelum menuliskannya',
        'miskonsepsi': 'Yang berubah hanya suku awalnya; aturannya tetap sama '
                       'dan tidak boleh ikut diubah.',
    }


def _slot_pola_suku_berikut(soal):
    operasi, step = soal.get('operasi'), soal.get('step')
    nama = 'tambah' if operasi == 'penj' else 'kurangi'
    return {
        'ditanyakan': 'satu suku berikutnya, bukan seluruh kelanjutan barisan',
        'memastikan': f'selisih antarsuku tetap {step}, jadi {nama} {step} pada '
                      f'suku terakhir yang terlihat',
        'menuntun': 'minta anak menunjuk dua suku terakhir dan menghitung '
                    'selisihnya sendiri sebelum melanjutkan',
        'miskonsepsi': 'Selisih harus diperiksa pada lebih dari satu pasang suku '
                       'agar tidak salah menebak aturannya.',
    }


def _slot_garis_bilangan_baca(soal):
    low, high = soal.get('low'), soal.get('high')
    return {
        'ditanyakan': 'bilangan yang ditunjuk titik bertanda pada garis',
        'memastikan': f'garis membentang dari {_angka(low)} sampai {_angka(high)}; '
                      f'hitung berapa langkah skala dari ujung kiri ke titik itu',
        'menuntun': 'minta anak menunjuk ujung kiri, lalu menghitung tanda skala '
                    'satu per satu sampai tiba di titik bertanda',
        'miskonsepsi': 'Satu langkah pada garis belum tentu bernilai satu - '
                       'periksa dulu berapa nilai satu skalanya.',
    }


def _slot_garis_bilangan_tandai(soal):
    low, high = soal.get('low'), soal.get('high')
    return {
        'ditanyakan': 'perkiraan letak bilangan itu, bukan titik yang tepat benar',
        'memastikan': f'bagi jarak {_angka(low)} sampai {_angka(high)} menjadi '
                      f'bagian yang sama, lalu perkirakan letaknya di antara itu',
        'menuntun': 'minta anak menandai titik tengah lebih dahulu, baru memutuskan '
                    'bilangan itu di sebelah kiri atau kanan tengah',
        'miskonsepsi': 'Perkiraan yang dekat sudah benar; yang dinilai letaknya '
                       'masuk akal, bukan ketepatan menggambar.',
    }


def _slot_perkiraan_kelompok(soal):
    acuan = soal.get('n_acuan')
    return {
        'ditanyakan': 'perkiraan banyak benda Kelompok B dengan Kelompok A sebagai acuan',
        'memastikan': f'Kelompok A berisi {_angka(acuan)}; bandingkan luas atau '
                      f'kerapatan Kelompok B terhadapnya, lalu kalikan',
        'menuntun': 'minta anak bertanya "kira-kira berapa kali lipat Kelompok B '
                    'dibanding A?" sebelum menyebut angka',
        'miskonsepsi': 'Menghitung satu per satu bukan tujuannya; yang dilatih '
                       'memperkirakan dengan acuan.',
    }


def _slot_pecahan_ke_desimal(soal):
    pembilang, penyebut = soal.get('pembilang'), soal.get('penyebut')
    return {
        'ditanyakan': f'bentuk desimal dari {pembilang}/{penyebut}',
        'memastikan': f'penyebut {penyebut} berarti {len(str(penyebut)) - 1} angka '
                      f'di belakang koma; tulis {pembilang} pada tempat itu',
        'menuntun': 'minta anak menyebut penyebutnya dahulu, lalu bertanya "berapa '
                    'angka di belakang koma yang dibutuhkan?"',
        'miskonsepsi': 'Angka nol di depan pembilang tetap ditulis: 4/100 menjadi '
                       '0,04, bukan 0,4.',
    }


def _slot_desimal_dari_gambar(soal):
    desimal = soal.get('desimal')
    return {
        'ditanyakan': 'lambang desimal yang ditunjukkan bagian yang diarsir',
        'memastikan': 'hitung bagian yang diarsir dan banyak bagian seluruhnya, '
                      f'lalu tulis sebagai desimal - di sini {desimal}',
        'menuntun': 'minta anak menghitung bagian terarsir dahulu, baru menyebut '
                    'dari berapa bagian seluruhnya',
        'miskonsepsi': 'Dari 100 bagian, 2 yang diarsir ditulis 0,02 - bukan 0,2 '
                       'yang berarti 20 bagian.',
    }


def _slot_gambar_model_desimal(soal):
    desimal = soal.get('desimal')
    return {
        'ditanyakan': f'menggambar {desimal} sebagai bagian yang diarsir',
        'memastikan': f'angka di belakang koma menyatakan berapa bagian dari '
                      f'seratus yang diarsir',
        'menuntun': 'minta anak menghitung petak yang harus diwarnai sebelum mulai '
                    'mengarsir, lalu mengarsir berurutan agar mudah diperiksa',
        'miskonsepsi': 'Banyak petak yang diarsir harus sama persis dengan angka '
                       'desimalnya, bukan sekadar kira-kira.',
    }


def _slot_garis_desimal_tepat(soal):
    desimal = soal.get('desimal')
    return {
        'ditanyakan': f'letak tepat {desimal} pada garis bilangan',
        'memastikan': 'lihat kedua ujung garis, hitung berapa bagian di antaranya, '
                      'lalu hitung langkah dari ujung kiri',
        'menuntun': 'minta anak menyebut nilai satu langkah skala lebih dahulu, '
                    'baru menghitung langkahnya',
        'miskonsepsi': 'Pada bilangan desimal satu langkah bisa bernilai 0,01 atau '
                       '0,1 - jangan dianggap selalu satu.',
    }


def _slot_garis_desimal_perkiraan(soal):
    desimal = soal.get('desimal')
    return {
        'ditanyakan': f'perkiraan letak {desimal}, bukan titik yang tepat benar',
        'memastikan': 'bandingkan dengan titik tengah di antara kedua ujung garis, '
                      'lalu putuskan lebih dekat ke ujung yang mana',
        'menuntun': 'minta anak menandai tengah dahulu, baru memperkirakan ke kiri '
                    'atau ke kanan tengah',
        'miskonsepsi': 'Perkiraan yang masuk akal sudah benar; ketepatan menggambar '
                       'bukan yang dinilai.',
    }


def _slot_kesimpulan_data(soal):
    kategori = soal.get('kategori') or []
    jumlah = soal.get('jumlah') or []
    return {
        'ditanyakan': 'satu kesimpulan dari data, disertai angka pendukungnya',
        'memastikan': f'bandingkan nilai antarkategori - ada {len(kategori)} '
                      f'kategori dengan nilai {", ".join(str(x) for x in jumlah)}',
        'menuntun': 'minta anak menyebut nilai tertinggi dan terendah dahulu, lalu '
                    'merangkainya menjadi satu kalimat',
        'miskonsepsi': 'Kesimpulan tanpa angka pendukung belum lengkap; yang '
                       'disebut harus benar-benar ada pada datanya.',
    }


def _slot_cara_penggaris(soal):
    return {
        'ditanyakan': 'cara meletakkan penggaris yang benar, bukan hasil ukurannya',
        'memastikan': 'ujung benda harus tepat di angka nol dan penggaris sejajar '
                      'benda, tidak miring dan tidak berjarak',
        'menuntun': 'minta anak memeriksa satu hal pada tiap gambar: di mana ujung '
                    'benda bertemu penggaris',
        'miskonsepsi': 'Memulai dari ujung penggaris belum tentu nol - banyak '
                       'penggaris punya tepi kosong sebelum angka nol.',
    }


def _slot_panjang_penggaris(soal):
    awal, panjang = soal.get('awal'), soal.get('panjang')
    return {
        'ditanyakan': 'panjang benda, bukan angka yang ditunjuk ujungnya',
        'memastikan': f'benda mulai di {awal}, jadi panjangnya angka ujung dikurangi '
                      f'{awal}, yaitu {panjang} cm',
        'menuntun': 'minta anak menunjuk kedua ujung benda dan membaca angkanya, '
                    'lalu bertanya "berapa jarak dari sini ke sini?"',
        'miskonsepsi': f'Membaca angka ujung saja keliru bila benda tidak dimulai '
                       f'dari nol - di sini ia mulai dari {awal}.',
    }


def _slot_cara_timbangan(soal):
    return {
        'ditanyakan': 'cara menimbang yang benar, bukan berat bendanya',
        'memastikan': 'jarum harus menunjuk nol sebelum benda diletakkan, dan benda '
                      'diletakkan utuh di tengah wadah',
        'menuntun': 'minta anak memeriksa posisi jarum sebelum menimbang pada tiap '
                    'gambar',
        'miskonsepsi': 'Timbangan yang jarumnya tidak dari nol tetap bergerak, '
                       'tetapi angkanya sudah salah sejak awal.',
    }


def _slot_baca_timbangan(soal):
    berat = soal.get('berat')
    return {
        'ditanyakan': 'berat yang ditunjuk jarum timbangan',
        'memastikan': 'lihat nilai satu garis skala lebih dahulu, lalu hitung dari '
                      f'nol sampai posisi jarum - di sini {berat} gram',
        'menuntun': 'minta anak menyebut dua angka yang mengapit jarum, baru '
                    'menghitung garis kecil di antaranya',
        'miskonsepsi': 'Satu garis kecil jarang bernilai satu; periksa dulu '
                       'loncatan angkanya.',
    }


def _slot_volume_kubus(soal):
    p, l, t = soal.get('panjang'), soal.get('lebar'), soal.get('tinggi')
    return {
        'ditanyakan': 'volume bangun dalam satuan kubus, bukan luas permukaannya',
        'memastikan': f'volume = panjang x lebar x tinggi, yaitu {p} x {l} x {t}',
        'menuntun': 'minta anak menghitung kubus pada satu lapis dahulu, lalu '
                    'bertanya "ada berapa lapis seperti itu?"',
        'miskonsepsi': 'Menghitung kubus yang terlihat saja akan kurang - kubus di '
                       'bagian dalam tetap dihitung.',
    }


def _slot_perkiraan_volume(soal):
    return {
        'ditanyakan': 'perkiraan volume benda dalam satuan pembanding, bukan '
                      'hitungan yang tepat',
        'memastikan': 'bayangkan satuan pembanding disusun mengisi benda itu, '
                      'lalu perkirakan berapa banyak yang muat',
        'menuntun': 'minta anak menaksir berapa satuan muat pada satu lapis '
                    'dahulu, baru memperkirakan jumlah lapisnya',
        'miskonsepsi': 'Perkiraan yang dekat sudah benar; yang dilatih menaksir '
                       'dengan acuan, bukan menghitung tepat.',
    }


def _slot_sifat_benar_salah(soal, nama, cara, salah):
    teks = str(soal.get('teks') or '')
    return {
        'ditanyakan': f'apakah {teks} benar-benar menerapkan sifat {nama}',
        'memastikan': cara,
        'menuntun': 'minta anak menghitung kedua ruas secara terpisah, lalu '
                    'membandingkan hasilnya',
        'miskonsepsi': salah,
    }


def _slot_komutatif_uji(soal):
    return _slot_sifat_benar_salah(
        soal, 'komutatif',
        'sifat komutatif hanya menukar urutan bilangan tanpa mengubah apa pun '
        'yang lain; periksa apakah bilangannya memang sama persis',
        'Menukar urutan sah pada penjumlahan dan perkalian, tetapi tidak pada '
        'pengurangan dan pembagian.')


def _slot_asosiatif_uji(soal):
    return _slot_sifat_benar_salah(
        soal, 'asosiatif',
        'sifat asosiatif hanya memindahkan tanda kurung; urutan bilangannya '
        'tetap sama, hanya pengelompokannya berubah',
        'Bila urutan bilangannya ikut berubah, itu bukan asosiatif melainkan '
        'komutatif.')


def _slot_distributif_uji(soal):
    return _slot_sifat_benar_salah(
        soal, 'distributif',
        'pengali di luar kurung harus dikenakan pada SETIAP suku di dalam '
        'kurung, lalu hasilnya dijumlahkan',
        'Mengalikan hanya pada suku pertama adalah kekeliruan paling sering - '
        'periksa apakah kedua suku sudah dikalikan.')


def _slot_komutatif_tulis(soal):
    teks = str(soal.get('teks') or '')
    return {
        'ditanyakan': f'pasangan komutatif dari {teks}, beserta alasan nilainya sama',
        'memastikan': 'tukar posisi kedua bilangan di ruas kiri; hasilnya tetap '
                      'sama karena urutan tidak mengubah jumlah atau hasil kali',
        'menuntun': 'minta anak menghitung kedua bentuk itu sendiri, lalu '
                    'bertanya "mengapa hasilnya sama?"',
        'miskonsepsi': 'Alasan "karena rumusnya begitu" belum cukup; anak perlu '
                       'menunjukkan kedua hasilnya memang sama.',
    }


def _slot_asosiatif_tulis(soal):
    teks = str(soal.get('teks') or '')
    return {
        'ditanyakan': f'pengelompokan baru untuk {teks} yang mempermudah hitungan',
        'memastikan': 'pindahkan tanda kurung tanpa menukar urutan bilangan, '
                      'pilih pasangan yang hasilnya bulat atau mudah',
        'menuntun': 'minta anak mencari dua bilangan yang enak dijumlahkan atau '
                    'dikalikan lebih dahulu, lalu memberi kurung di situ',
        'miskonsepsi': 'Urutan bilangan tidak boleh ikut berubah - yang berpindah '
                       'hanya kurungnya.',
    }


def _slot_distributif_tulis(soal):
    teks = str(soal.get('teks') or '')
    return {
        'ditanyakan': f'langkah ekspansi {teks} ditulis lengkap beserta hasilnya',
        'memastikan': 'kalikan bilangan di luar kurung dengan tiap suku di dalam '
                      'kurung, tulis sebagai penjumlahan, baru hitung',
        'menuntun': 'minta anak menunjuk pengali di luar kurung, lalu menarik '
                    'garis ke setiap suku yang harus dikalikannya',
        'miskonsepsi': 'Langkahnya harus terlihat; menulis hasil akhir saja belum '
                       'memenuhi yang diminta.',
    }


def _barisan_dari_teks(soal):
    angka = re.findall(r'\d+', str(soal.get('teks') or ''))
    return [int(x) for x in angka]


def _slot_pola_kali_aturan(soal):
    a = _barisan_dari_teks(soal)
    petunjuk = ''
    if len(a) >= 2 and a[1] and a[0] % a[1] == 0:
        petunjuk = f'; {a[0]} dibagi {a[1]} hasilnya {a[0] // a[1]}'
    elif len(a) >= 2 and a[0] and a[1] % a[0] == 0:
        petunjuk = f'; {a[1]} dibagi {a[0]} hasilnya {a[1] // a[0]}'
    return {
        'ditanyakan': 'aturan polanya, yaitu dikali atau dibagi berapa',
        'memastikan': f'bandingkan dua suku berurutan dengan membagi yang besar '
                      f'oleh yang kecil{petunjuk}',
        'menuntun': 'minta anak memeriksa apakah tiap suku berikutnya diperoleh '
                    'dengan mengali atau membagi angka yang sama',
        'miskonsepsi': 'Pada pola perkalian selisih antarsuku berubah-ubah; yang '
                       'tetap adalah hasil bagi atau pengalinya.',
    }


def _slot_pola_kali_lanjut(soal, arah='berikutnya'):
    return {
        'ditanyakan': f'satu bilangan {arah} pada barisan itu',
        'memastikan': 'cari pengali atau pembaginya dengan membandingkan dua suku '
                      f'berurutan, lalu terapkan sekali untuk suku {arah}',
        'menuntun': 'minta anak memeriksa hasil bagi dua pasang suku agar yakin '
                    'aturannya sama, baru melanjutkan',
        'miskonsepsi': 'Menambah selisih yang sama keliru di sini - barisannya '
                       'tumbuh dengan dikali, bukan ditambah.',
    }


def _slot_pola_kali_sebelum(soal):
    return _slot_pola_kali_lanjut(soal, arah='sebelumnya')


def _slot_pola_kali_buat(soal):
    return {
        'ditanyakan': 'menuliskan barisan sesuai aturan yang diberikan',
        'memastikan': 'mulai dari bilangan awal pada stimulus, terapkan aturannya '
                      'berulang sampai jumlah suku yang diminta terpenuhi',
        'menuntun': 'minta anak menuliskan satu suku dahulu, memeriksanya, baru '
                    'melanjutkan ke suku berikutnya',
        'miskonsepsi': 'Aturan dikenakan pada suku terakhir yang baru ditulis, '
                       'bukan selalu pada bilangan awalnya.',
    }


def _slot_biasa_ke_campuran(soal):
    isi = str(soal.get('teks') or '').split(':', 1)[-1].strip()
    return {
        'ditanyakan': f'{isi} ditulis sebagai pecahan campuran',
        'memastikan': 'bagi pembilang dengan penyebut: hasil baginya bilangan '
                      'bulat, sisanya menjadi pembilang baru, penyebut tetap',
        'menuntun': 'minta anak bertanya "berapa kali penyebut muat di pembilang, '
                    'dan berapa sisanya?"',
        'miskonsepsi': 'Penyebut tidak berubah sama sekali; yang berubah hanya '
                       'pembilang dan munculnya bilangan bulat di depan.',
    }


def _slot_campuran_ke_biasa(soal):
    isi = str(soal.get('teks') or '').split(':', 1)[-1].strip()
    return {
        'ditanyakan': f'{isi} ditulis sebagai pecahan biasa',
        'memastikan': 'kalikan bilangan bulatnya dengan penyebut, tambahkan '
                      'pembilang, lalu tulis di atas penyebut yang sama',
        'menuntun': 'minta anak membayangkan tiap bilangan bulat dipotong sebanyak '
                    'penyebutnya, lalu menghitung seluruh potongannya',
        'miskonsepsi': 'Bilangan bulatnya tidak dijumlahkan langsung ke pembilang '
                       'tanpa dikalikan penyebut lebih dahulu.',
    }


def _slot_desimal_ke_pecahan(soal):
    isi = str(soal.get('teks') or '').split(':', 1)[-1].strip()
    return {
        'ditanyakan': f'{isi} ditulis sebagai pecahan paling sederhana',
        'memastikan': 'tulis angka di belakang koma sebagai pembilang dengan '
                      'penyebut 10, 100, atau 1.000, lalu sederhanakan',
        'menuntun': 'minta anak menyebut nama tempat angka terakhir di belakang '
                    'koma - itulah penyebut awalnya',
        'miskonsepsi': 'Belum sederhana bila pembilang dan penyebut masih punya '
                       'pembagi bersama selain satu.',
    }


def _slot_pecahan_ke_persen(soal):
    isi = str(soal.get('teks') or '').split(':', 1)[-1].strip()
    return {
        'ditanyakan': f'{isi} dinyatakan dalam persen',
        'memastikan': 'ubah pecahan menjadi berpenyebut 100; pembilangnya itulah '
                      'angka persennya',
        'menuntun': 'minta anak bertanya "kalau seluruhnya dibagi 100 bagian, '
                    'berapa bagian yang diambil?"',
        'miskonsepsi': 'Persen selalu berarti per seratus - pembilang apa adanya '
                       'bukan angka persennya bila penyebutnya bukan 100.',
    }


def _slot_urut_desimal(soal):
    isi = str(soal.get('teks') or '').split(':', 1)[-1].strip()
    return {
        'ditanyakan': f'mengurutkan {isi} dari yang terkecil',
        'memastikan': 'samakan banyak angka di belakang koma dengan menambah '
                      'nol, lalu bandingkan seperti bilangan biasa',
        'menuntun': 'minta anak menyebut angka persepuluhan tiap bilangan '
                    'dahulu, baru melihat angka berikutnya bila sama',
        'miskonsepsi': 'Angka di belakang koma yang lebih banyak tidak berarti '
                       'lebih besar: 0,5 lebih besar daripada 0,30.',
    }


def _slot_tambah_besar(soal):
    a, b = soal.get('a'), soal.get('b')
    return {
        'ditanyakan': f'hasil {_angka(a)} ditambah {_angka(b)}',
        'memastikan': 'jumlahkan kolom per kolom mulai dari satuan; bila satu '
                      'kolom lebih dari 9, simpan 1 ke kolom di kirinya',
        'menuntun': 'minta anak menulis kedua bilangan bertingkat lurus menurut '
                    'nilai tempat, lalu mengerjakan dari kanan',
        'miskonsepsi': 'Pada bilangan besar, kolom yang terlewat atau simpanan '
                       'yang lupa ditambahkan adalah kekeliruan paling sering.',
    }


def _slot_kurang_besar(soal):
    a, b = soal.get('a'), soal.get('b')
    return {
        'ditanyakan': f'hasil {_angka(a)} dikurangi {_angka(b)}',
        'memastikan': 'kurangi kolom per kolom mulai dari satuan; bila tidak '
                      'cukup, pinjam satu dari kolom di kirinya',
        'menuntun': 'minta anak menulis kedua bilangan bertingkat lurus menurut '
                    'nilai tempat, lalu mengerjakan dari kanan',
        'miskonsepsi': 'Sesudah meminjam, angka kolom kiri harus berkurang satu; '
                       'nol yang dilewati ikut berubah menjadi sembilan.',
    }


def _slot_kpk(soal):
    bil = soal.get('bilangan') or []
    daftar = ' dan '.join(str(x) for x in bil)
    return {
        'ditanyakan': f'KPK dari {daftar}, yaitu kelipatan bersama terkecil',
        'memastikan': f'tulis kelipatan {daftar} berdampingan, lalu ambil '
                      f'bilangan terkecil yang muncul di semua daftar',
        'menuntun': 'minta anak menulis dua baris kelipatan sejajar, lalu '
                    'menunjuk angka pertama yang sama',
        'miskonsepsi': 'Mengalikan semua bilangannya belum tentu yang terkecil; '
                       'yang dicari pertemuan paling awal.',
    }


def _slot_fpb(soal):
    bil = soal.get('bilangan') or []
    daftar = ' dan '.join(str(x) for x in bil)
    return {
        'ditanyakan': f'FPB dari {daftar}, yaitu pembagi bersama terbesar',
        'memastikan': f'tulis faktor {daftar}, lalu ambil bilangan terbesar yang '
                      f'muncul di semua daftar',
        'menuntun': 'minta anak mencari pembagi bersama mulai dari yang kecil, '
                    'lalu memilih yang paling besar',
        'miskonsepsi': 'Bila tidak ada pembagi bersama selain 1, maka FPB-nya '
                       'memang 1 - bukan berarti tidak ada.',
    }


def _slot_tabel_rasio(soal):
    return {
        'ditanyakan': 'nilai yang hilang pada tabel rasio',
        'memastikan': 'periksa hubungan tetap antara kedua kolom pada baris yang '
                      'sudah lengkap, lalu terapkan hubungan itu pada baris kosong',
        'menuntun': 'minta anak membandingkan satu baris utuh lebih dahulu: '
                    '"kolom kiri berapa kali kolom kanan?"',
        'miskonsepsi': 'Menambah selisih yang sama keliru di sini - yang tetap '
                       'adalah perbandingannya, bukan selisihnya.',
    }


def _slot_rasio_nilai_pertama(soal):
    return {
        'ditanyakan': 'nilai pertama yang sesuai dengan rasio dasar',
        'memastikan': 'cari berapa kali nilai kedua dibanding angka kedua pada '
                      'rasio dasar, lalu kalikan angka pertamanya sebanyak itu',
        'menuntun': 'minta anak menyebut rasio dasarnya nyaring, lalu bertanya '
                    '"dikali berapa supaya menjadi nilai yang diketahui?"',
        'miskonsepsi': 'Kedua angka rasio harus dikali bilangan yang sama; '
                       'mengubah salah satu saja merusak perbandingannya.',
    }


def _slot_rasio_bagian(soal):
    return {
        'ditanyakan': 'banyaknya satu jenis benda dari keseluruhan, memakai rasio',
        'memastikan': 'jumlahkan kedua angka rasio menjadi banyak bagian, bagi '
                      'total dengan itu untuk mendapat nilai satu bagian, lalu '
                      'kalikan dengan angka rasio yang ditanyakan',
        'menuntun': 'minta anak menggambar kotak sebanyak jumlah bagian, lalu '
                    'membagi total secara merata ke dalamnya',
        'miskonsepsi': 'Total dibagi menurut jumlah seluruh bagian, bukan dibagi '
                       'dua begitu saja.',
    }


def _slot_data_urut(soal):
    return {
        'ditanyakan': 'mengurutkan kategori menurut nilainya, dari terkecil',
        'memastikan': 'baca nilai tiap kategori pada data, lalu susun namanya '
                      'mengikuti urutan nilai itu',
        'menuntun': 'minta anak menunjuk nilai terkecil dan terbesar lebih '
                    'dahulu, baru mengisi yang di antaranya',
        'miskonsepsi': 'Yang diurutkan nama kategorinya mengikuti nilai, bukan '
                       'angkanya saja.',
    }


def _slot_data_terbesar(soal):
    return {
        'ditanyakan': 'kategori dengan nilai terbesar, bukan nilainya',
        'memastikan': 'bandingkan seluruh nilai pada data, lalu sebut nama '
                      'kategori yang memuat nilai tertinggi',
        'menuntun': 'minta anak menunjuk batang tertinggi, lalu membaca label di '
                    'bawahnya',
        'miskonsepsi': 'Jawabannya nama kategori; menyebut angkanya saja belum '
                       'menjawab yang ditanyakan.',
    }


def _slot_data_rerata(soal):
    return {
        'ditanyakan': 'rata-rata seluruh nilai pada data',
        'memastikan': 'jumlahkan semua nilai, lalu bagi dengan banyaknya kategori',
        'menuntun': 'minta anak menjumlahkan dahulu dan menyebut hasilnya, baru '
                    'bertanya "ada berapa data yang dijumlahkan?"',
        'miskonsepsi': 'Pembaginya banyaknya data, bukan nilai terbesar atau '
                       'jumlah kategori yang kebetulan terlihat.',
    }


def _slot_data_temuan(soal):
    return {
        'ditanyakan': 'satu informasi penting dari data, disertai angkanya',
        'memastikan': 'bandingkan nilai antarkategori: mana tertinggi, mana '
                      'terendah, dan adakah yang sama',
        'menuntun': 'minta anak menyebut satu hal yang menonjol, lalu bertanya '
                    '"angka berapa yang menunjukkan itu?"',
        'miskonsepsi': 'Temuan tanpa angka pendukung belum lengkap; angkanya '
                       'harus benar-benar ada pada data.',
    }


def _slot_kemungkinan_pilih(soal):
    return {
        'ditanyakan': 'tingkat kemungkinan situasi itu, bukan jumlah bendanya',
        'memastikan': 'bandingkan banyaknya benda yang diminta dengan seluruh '
                      'isi: makin besar bagiannya, makin besar kemungkinannya',
        'menuntun': 'minta anak menyebut berapa banyak yang diminta dan berapa '
                    'seluruhnya, baru memilih labelnya',
        'miskonsepsi': 'Kemungkinan dinilai dari perbandingan, bukan dari jumlah '
                       'yang kelihatan banyak.',
    }


def _slot_kemungkinan_urut(soal):
    return {
        'ditanyakan': 'mengurutkan kelima label dari yang paling tidak mungkin',
        'memastikan': 'urutannya tetap: tidak mungkin, kecil kemungkinannya, '
                      'mungkin, besar kemungkinannya, pasti',
        'menuntun': 'minta anak menaruh "tidak mungkin" dan "pasti" di kedua '
                    'ujung dahulu, baru mengisi tiga label di antaranya',
        'miskonsepsi': '"Mungkin" berada di tengah, bukan di ujung - ia berarti '
                       'bisa terjadi dan bisa tidak.',
    }


def _jam_dari_teks(soal, urutan=0):
    waktu = re.findall(r'(\d{1,2})[.:](\d{2})', str(soal.get('teks') or ''))
    return waktu[urutan] if urutan < len(waktu) else None


def _slot_peluang_banding(soal):
    return {
        'ditanyakan': 'kantong mana yang peluang bola merahnya lebih besar',
        'memastikan': 'bandingkan bagian bola merah terhadap seluruh isi tiap '
                      'kantong, bukan jumlah merahnya saja',
        'menuntun': 'minta anak menyebut berapa merah dari berapa seluruhnya '
                    'pada tiap kantong, lalu membandingkan kedua bagian itu',
        'miskonsepsi': 'Kantong dengan merah lebih banyak belum tentu berpeluang '
                       'lebih besar bila isinya juga lebih banyak.',
    }


def _slot_panel_tampak(soal):
    from spatial_views import bidang_target
    w, h = bidang_target(soal)
    arah = soal['arah_tampak']
    pasangan = {'depan': 'panjang dan tinggi', 'atas': 'panjang dan kedalaman',
                'samping': 'kedalaman dan tinggi'}[arah]
    return {
        'ditanyakan': f'panel yang cocok dengan tampak {arah} susunan kubus',
        'memastikan': f'ikuti panah orientasi; tampak {arah} memakai {pasangan}, '
                      f'yaitu {w} petak mendatar dan {h} petak tegak; cocokkan panelnya',
        'menuntun': 'tanyakan sisi mana yang menghadap pengamat dan arah mana '
                    'yang tidak terlihat dari posisi itu',
        'miskonsepsi': 'Jangan menjumlah semua kubus; hitung lebar dan tinggi '
                       'bidang yang terlihat. Ukuran dalam kunci hanya acuan '
                       'orang tua; anak cukup mengidentifikasi panel.',
    }


def _slot_tampak_bangun(soal):
    return {
        'ditanyakan': 'dari arah mana bangun itu dilihat, bukan nama bangunnya',
        'memastikan': 'tampak atas memperlihatkan bentuk alas, tampak depan dan '
                      'samping memperlihatkan tinggi dari dua arah berbeda',
        'menuntun': 'minta anak membayangkan dirinya berpindah mengelilingi '
                    'benda itu, lalu menebak dari posisi mana bentuknya begitu',
        'miskonsepsi': 'Tampak samping dan tampak depan sering tertukar - '
                       'bedanya pada sisi mana yang menghadap pengamat.',
    }


def _slot_keliling_bangun(soal):
    teks = str(soal.get('teks') or '')
    bentuk = teks.split(':', 1)[0].strip().lower()
    ukuran = teks.split(':', 1)[1].strip().rstrip('.') if ':' in teks else ''
    return {
        'ditanyakan': f'keliling {bentuk} itu, bukan luasnya',
        'memastikan': f'jumlahkan panjang seluruh sisi yang mengelilinginya; '
                      f'ukurannya {ukuran}',
        'menuntun': 'minta anak menelusuri tepi bangun dengan jari sambil '
                    'menyebut panjang tiap sisi yang dilewatinya',
        'miskonsepsi': 'Mengalikan panjang dengan lebar menghasilkan luas, bukan '
                       'keliling. Sisi yang tidak berlabel tetap ikut dihitung.',
    }


def _slot_keliling_gabungan(soal):
    return {
        'ditanyakan': 'keliling bangun gabungan itu, yaitu seluruh tepi luarnya',
        'memastikan': 'telusuri tepi luar bangun satu putaran penuh dan jumlahkan '
                      'panjangnya; garis sambungan di dalam tidak ikut',
        'menuntun': 'minta anak menebalkan tepi luarnya dengan jari lebih dahulu, '
                    'baru menghitung panjang tiap ruas',
        'miskonsepsi': 'Menjumlahkan keliling kedua bagian terpisah akan '
                       'berlebih, sebab sisi yang berimpit terhitung dua kali.',
    }


def _slot_waktu_atau_durasi(soal):
    return {
        'ditanyakan': 'apakah pertanyaan itu menanyakan saat kejadian atau lamanya',
        'memastikan': '"pukul berapa" menanyakan saat, "berapa lama" menanyakan '
                      'durasi; perhatikan kata tanyanya',
        'menuntun': 'minta anak membacakan pertanyaannya nyaring, lalu bertanya '
                    '"ini menanyakan jam berapa, atau berapa lamanya?"',
        'miskonsepsi': 'Keduanya sama-sama tentang waktu, tetapi jawabannya '
                       'berbeda bentuk: satu berupa pukul, satu berupa lama.',
    }


def _slot_durasi_dari_dua_jam(soal):
    mulai = _jam_dari_teks(soal, 0)
    selesai = _jam_dari_teks(soal, 1)
    rinci = (f'dari pukul {mulai[0]}.{mulai[1]} ke pukul {selesai[0]}.{selesai[1]}'
             if mulai and selesai else 'dari waktu mulai ke waktu selesai')
    return {
        'ditanyakan': 'lamanya kegiatan dalam menit, bukan jam selesainya',
        'memastikan': f'hitung selisih {rinci}; setiap satu jam bernilai 60 menit',
        'menuntun': 'minta anak menghitung maju dari waktu mulai, per jam penuh '
                    'dahulu, baru sisa menitnya',
        'miskonsepsi': 'Mengurangi angka jam dan menit secara terpisah keliru '
                       'bila menitnya tidak cukup - satu jam harus dipecah '
                       'menjadi 60 menit lebih dahulu.',
    }


def _slot_baca_jam(soal):
    return {
        'ditanyakan': 'waktu yang ditunjuk kedua jarum, dibaca sebagai pukul',
        'memastikan': 'jarum pendek menunjuk jam, jarum panjang menunjuk menit; '
                      'satu angka pada jam bernilai 5 menit bagi jarum panjang',
        'menuntun': 'minta anak menyebut jarum pendek lebih dahulu, baru '
                    'menghitung menit dengan loncatan lima dari angka 12',
        'miskonsepsi': 'Jarum pendek yang sudah melewati angka tetap dibaca '
                       'angka sebelumnya, bukan angka berikutnya.',
    }


def _slot_selisih_dua_jam(soal):
    return {
        'ditanyakan': 'selisih kedua waktu itu dalam menit',
        'memastikan': 'hitung maju dari waktu yang lebih awal ke yang lebih '
                      'akhir; setiap satu jam bernilai 60 menit',
        'menuntun': 'minta anak menyebut kedua waktu nyaring, lalu menghitung '
                    'maju per lima menit bila selisihnya kecil',
        'miskonsepsi': 'Mengurangi angka menitnya saja keliru bila jamnya '
                       'berbeda - jamnya ikut dihitung sebagai 60 menit.',
    }


def _slot_waktu_mulai(soal):
    return {
        'ditanyakan': 'pukul berapa kegiatan dimulai, bukan lamanya',
        'memastikan': 'hitung mundur dari waktu selesai sebanyak durasi yang '
                      'disebutkan',
        'menuntun': 'minta anak meletakkan jari pada waktu selesai, lalu '
                    'menghitung mundur per lima menit',
        'miskonsepsi': 'Menambahkan durasi akan memberi waktu sesudahnya; di '
                       'sini arahnya mundur, bukan maju.',
    }


def _slot_total_durasi(soal):
    return {
        'ditanyakan': 'jumlah seluruh waktu kegiatan dalam menit',
        'memastikan': 'jumlahkan lama tiap kegiatan yang disebutkan pada cerita',
        'menuntun': 'minta anak menyebut lama tiap kegiatan satu per satu, baru '
                    'menjumlahkannya',
        'miskonsepsi': 'Bila hasilnya lebih dari 60, jawabannya tetap boleh '
                       'ditulis dalam menit - tidak harus diubah ke jam.',
    }


def _slot_sudut_lebih_besar(soal):
    return {
        'ditanyakan': 'sudut mana yang lebih besar bukaannya',
        'memastikan': 'bandingkan angka derajatnya; makin besar derajat, makin '
                      'lebar bukaannya',
        'menuntun': 'minta anak membandingkan bukaan kedua sudut dengan pojok '
                    'kertas yang besarnya 90 derajat',
        'miskonsepsi': 'Kaki sudut yang digambar lebih panjang tidak membuat '
                       'sudutnya lebih besar; yang menentukan hanya bukaannya.',
    }


def _slot_sudut_simbol(soal):
    return {
        'ditanyakan': 'simbol pembanding untuk kedua besar sudut itu',
        'memastikan': 'bandingkan kedua angka derajatnya seperti membandingkan '
                      'bilangan biasa',
        'menuntun': 'minta anak menyebut kedua besar sudut nyaring, lalu memilih '
                    'simbol yang menganga ke yang lebih besar',
        'miskonsepsi': 'Yang dibandingkan besar sudutnya, bukan panjang kaki '
                       'atau posisi gambarnya.',
    }


def _slot_ukur_sudut(soal):
    return {
        'ditanyakan': 'besar sudut yang terbaca pada busur derajat',
        'memastikan': 'baca angka pada busur tepat di tempat kaki kedua '
                      'memotongnya, mulai dari deret yang bernilai nol pada kaki '
                      'pertama',
        'menuntun': 'minta anak menelusuri kaki pertama sampai angka nol, lalu '
                    'membaca deret angka yang sama sampai kaki kedua',
        'miskonsepsi': 'Busur derajat punya dua deret angka; membaca deret yang '
                       'salah menghasilkan selisihnya terhadap 180.',
    }


def _slot_posisi_busur(soal):
    return {
        'ditanyakan': 'posisi busur derajat yang benar, bukan besar sudutnya',
        'memastikan': 'titik pusat busur harus berimpit dengan titik sudut, dan '
                      'garis nol berimpit dengan salah satu kakinya',
        'menuntun': 'minta anak memeriksa dua hal pada tiap gambar: letak titik '
                    'pusat, lalu letak garis nol',
        'miskonsepsi': 'Busur yang tampak rapi tetapi titik pusatnya meleset '
                       'akan memberi angka yang salah.',
    }


def _slot_sudut_ketiga(soal):
    dua = re.findall(r'(\d+)\s*°', str(soal.get('teks') or ''))
    jumlah = ' + '.join(dua) if dua else 'kedua sudut yang diketahui'
    return {
        'ditanyakan': 'besar sudut ketiga pada segitiga itu',
        'memastikan': f'jumlah ketiga sudut segitiga selalu 180 derajat, jadi '
                      f'kurangkan 180 dengan {jumlah}',
        'menuntun': 'minta anak menjumlahkan dua sudut yang diketahui dahulu, '
                    'baru bertanya "berapa lagi supaya genap 180?"',
        'miskonsepsi': 'Jumlahnya selalu 180 berapa pun bentuk segitiganya - '
                       'tidak berubah mengikuti panjang sisinya.',
    }


def _slot_sudut_keempat(soal):
    tiga = re.findall(r'(\d+)\s*°', str(soal.get('teks') or ''))
    jumlah = ' + '.join(tiga) if tiga else 'ketiga sudut yang diketahui'
    return {
        'ditanyakan': 'besar sudut keempat pada segiempat itu',
        'memastikan': f'jumlah keempat sudut segiempat selalu 360 derajat, jadi '
                      f'kurangkan 360 dengan {jumlah}',
        'menuntun': 'minta anak menjumlahkan tiga sudut yang diketahui dahulu, '
                    'baru bertanya "berapa lagi supaya genap 360?"',
        'miskonsepsi': 'Angkanya 360, bukan 180 - segiempat dapat dibagi menjadi '
                       'dua segitiga, sehingga jumlahnya dua kali lipat.',
    }


def _slot_sudut_berpelurus(soal):
    satu = re.search(r'(\d+)\s*°', str(soal.get('teks') or ''))
    nilai = satu.group(1) if satu else 'sudut pertama'
    return {
        'ditanyakan': 'besar sudut pasangannya pada garis lurus',
        'memastikan': f'dua sudut berpelurus selalu berjumlah 180 derajat, jadi '
                      f'kurangkan 180 dengan {nilai}',
        'menuntun': 'minta anak melihat bahwa kedua sudut bersama-sama membentuk '
                    'satu garis lurus, lalu bertanya "berapa lagi sampai 180?"',
        'miskonsepsi': 'Berpelurus berjumlah 180; yang berjumlah 90 adalah '
                       'berpenyiku - keduanya sering tertukar.',
    }


_SLOT = {
    'Jika diambil satu bola, dari kantong mana peluang mendapat bola merah lebih besar?': _slot_peluang_banding,
    'Tampak manakah yang ditunjukkan gambar tersebut?': _slot_tampak_bangun,
    'Panel mana menunjukkan tampak depan susunan kubus tersebut? Jelaskan dasar jawabanmu.': _slot_panel_tampak,
    'Panel mana menunjukkan tampak atas susunan kubus tersebut? Jelaskan dasar jawabanmu.': _slot_panel_tampak,
    'Panel mana menunjukkan tampak samping susunan kubus tersebut? Jelaskan dasar jawabanmu.': _slot_panel_tampak,
    'Tentukan keliling bangun datar tersebut.': _slot_keliling_bangun,
    'Tentukan keliling bangun gabungan tersebut.': _slot_keliling_gabungan,
    'Apakah pertanyaan tersebut menanyakan waktu kejadian atau durasi?': _slot_waktu_atau_durasi,
    'Berapa menit durasi kegiatan tersebut?': _slot_durasi_dari_dua_jam,
    'Berapa menit durasinya?': _slot_durasi_dari_dua_jam,
    'Pukul berapa waktu yang ditunjukkan jarum jam?': _slot_baca_jam,
    'Berapa selisih waktu antara kedua jam tersebut (dalam menit)?': _slot_selisih_dua_jam,
    'Pukul berapa kegiatan tersebut dimulai?': _slot_waktu_mulai,
    'Berapa total menit kegiatan tersebut?': _slot_total_durasi,
    'Sudut manakah yang lebih besar?': _slot_sudut_lebih_besar,
    'Pilih simbol perbandingan yang tepat: <, >, atau =.': _slot_sudut_simbol,
    'Berapa besar sudut yang diukur (dalam derajat)?': _slot_ukur_sudut,
    'Pilih posisi busur derajat yang benar untuk mengukur sudut tersebut.': _slot_posisi_busur,
    'Berapa besar sudut ketiga?': _slot_sudut_ketiga,
    'Berapa besar sudut keempat?': _slot_sudut_keempat,
    'Berapa besar sudut yang belum diketahui?': _slot_sudut_berpelurus,
    'Urutkan bilangan-bilangan desimal tersebut dari yang terkecil.': _slot_urut_desimal,
    'Tentukan hasil penjumlahan tersebut.': _slot_tambah_besar,
    'Tentukan hasil pengurangan tersebut.': _slot_kurang_besar,
    'Tentukan KPK dari bilangan-bilangan tersebut.': _slot_kpk,
    'Tentukan FPB dari bilangan-bilangan tersebut.': _slot_fpb,
    'Tentukan nilai yang hilang pada baris ___:N.': _slot_tabel_rasio,
    'Tentukan nilai pertama yang sesuai.': _slot_rasio_nilai_pertama,
    'Berapa banyak apel?': _slot_rasio_bagian,
    'Urutkan kategori dari data terkecil ke terbesar.': _slot_data_urut,
    'Kategori mana yang memiliki nilai terbesar?': _slot_data_terbesar,
    'Berapa rata-rata nilai data tersebut?': _slot_data_rerata,
    'Analisis data tersebut dan tuliskan satu informasi penting yang kamu temukan.': _slot_data_temuan,
    'Pilih tingkat kemungkinan yang tepat untuk situasi tersebut.': _slot_kemungkinan_pilih,
    'Urutkan kelima label tersebut dari yang paling tidak mungkin ke yang pasti terjadi.': _slot_kemungkinan_urut,
    'Perkirakan volume benda tersebut dalam satuan yang diberikan.': _slot_perkiraan_volume,
    'Apakah persamaan di atas merupakan penerapan sifat komutatif yang benar?': _slot_komutatif_uji,
    'Apakah persamaan di atas merupakan penerapan sifat asosiatif yang benar?': _slot_asosiatif_uji,
    'Apakah persamaan di atas merupakan penerapan sifat distributif yang benar?': _slot_distributif_uji,
    'Tuliskan kalimat matematika pasangan komutatif dari persamaan di atas, lalu jelaskan mengapa nilainya sama.': _slot_komutatif_tulis,
    'Tentukan pengelompokan baru yang menerapkan sifat asosiatif sekaligus mempermudah perhitungan. Jelaskan kesetaraannya.': _slot_asosiatif_tulis,
    'Tuliskan langkah ekspansi distributif secara eksplisit dan tentukan hasilnya.': _slot_distributif_tulis,
    'Apa aturan pola bilangan tersebut?': _slot_pola_kali_aturan,
    'Tentukan bilangan berikutnya dalam barisan tersebut.': _slot_pola_kali_lanjut,
    'Tentukan bilangan selanjutnya dalam barisan tersebut.': _slot_pola_kali_lanjut,
    'Tentukan bilangan sebelumnya dalam barisan tersebut.': _slot_pola_kali_sebelum,
    'Tuliskan barisan N bilangan yang sesuai dengan aturan tersebut.': _slot_pola_kali_buat,
    'Ubah pecahan biasa N/N menjadi pecahan campuran.': _slot_biasa_ke_campuran,
    'Ubah pecahan campuran N N/N menjadi pecahan biasa.': _slot_campuran_ke_biasa,
    'Ubah bilangan desimal tersebut ke bentuk pecahan paling sederhana.': _slot_desimal_ke_pecahan,
    'Ubah pecahan tersebut ke bentuk persen.': _slot_pecahan_ke_persen,
    'Berapa N hari jika dinyatakan dalam minggu dan hari?': _slot_hari_minggu_sisa,
    'Berapa hari seluruhnya dari N sampai N?': _slot_kalender,
    'Apa aturan yang mendasari pola tersebut?': _slot_pola_aturan,
    'Lengkapi posisi yang kosong sesuai aturan pola.': _slot_pola_lengkapi,
    'Apa operasi beserta besar perubahan yang menjadi aturan pola tersebut?': _slot_pola_operasi,
    'Buat barisan bilangan baru yang dimulai dari N dengan aturan yang sama.': _slot_pola_barisan_baru,
    'Tentukan suku berikutnya.': _slot_pola_suku_berikut,
    'Bilangan berapa yang ditunjukkan oleh titik yang ditandai pada garis bilangan?': _slot_garis_bilangan_baca,
    'Tandai perkiraan posisi bilangan N pada garis bilangan tersebut.': _slot_garis_bilangan_tandai,
    'Perkirakan banyaknya benda pada Kelompok B berdasarkan acuan Kelompok A.': _slot_perkiraan_kelompok,
    'Tuliskan bilangan desimal yang setara dengan pecahan tersebut.': _slot_pecahan_ke_desimal,
    'Tuliskan lambang desimal yang ditunjukkan gambar.': _slot_desimal_dari_gambar,
    'Gambar model luas area (kotak N×N) yang menunjukkan bilangan desimal tersebut.': _slot_gambar_model_desimal,
    'Tandai posisi tepat bilangan N pada garis bilangan.': _slot_garis_desimal_tepat,
    'Perkirakan posisi bilangan N pada garis bilangan.': _slot_garis_desimal_perkiraan,
    'Tuliskan satu kesimpulan dari data di atas. Sertakan data spesifik sebagai pendukung.': _slot_kesimpulan_data,
    'Pilih gambar yang menunjukkan cara meletakkan penggaris yang benar.': _slot_cara_penggaris,
    'Berapa panjang benda tersebut dalam sentimeter?': _slot_panjang_penggaris,
    'Pilih gambar yang menunjukkan cara menggunakan timbangan yang benar.': _slot_cara_timbangan,
    'Berapa berat benda yang ditunjukkan timbangan?': _slot_baca_timbangan,
    'Berapa volume bangun ruang tersebut (dalam satuan kubus)?': _slot_volume_kubus,
    'Berapa hasilnya?': _slot_hasil_operasi,
    'Tentukan nilai yang belum diketahui.': _slot_kotak_kosong,
    'Tentukan nilai bilangan yang belum diketahui.': _slot_kotak_kosong,
    'Tentukan luas bangun datar tersebut.': _slot_luas_bangun,
    'Perkirakan luas bidang tersebut dalam satuan persegi.': _slot_perkiraan_luas,
    'Apakah N merupakan kelipatan dari N?': _slot_kelipatan_uji,
    'Apakah N merupakan faktor dari N?': _slot_faktor_uji,
    'Termasuk jenis sudut apakah sudut tersebut?': _slot_jenis_sudut,
    'Tentukan hasil penjumlahan pecahan tersebut.': _slot_pecahan_tambah,
    'Tentukan hasil pengurangan pecahan tersebut.': _slot_pecahan_kurang,
    'Tentukan hasil perkalian tersebut.': _slot_pecahan_kali,
    'Tentukan hasil pembagian tersebut.': _slot_pecahan_bagi,
    'Urutkan pecahan-pecahan tersebut dari yang terkecil ke yang terbesar.': _slot_urut_pecahan,
    'Urutkan pecahan-pecahan tersebut dari terbesar ke terkecil.': _slot_urut_pecahan,
    'Pilih simbol yang tepat: <, >, atau =.': _slot_banding_simbol,
    'Apa nama tempat angka N yang ditandai?': _slot_nama_tempat,
    'Apa nama bilangan tersebut dalam bahasa Indonesia?': _slot_nama_bilangan,
    'Tuliskan lambang bilangan tersebut dengan angka.': _slot_lambang_bilangan,
    'Uraikan bilangan tersebut menurut nilai tempatnya.': _slot_uraikan_nilai_tempat,
    'Bilangan cacah berapa yang terbentuk?': _slot_bilangan_terbentuk,
    'Pilih simbol yang tepat: <, =, atau >.': _slot_banding_simbol,
    'Sebutkan semua kelipatan N sampai N.': _slot_kelipatan_sampai,
    'Tentukan semua faktor positif dari N.': _slot_faktor,
}

def _slot_kalimat_perkalian(soal):
    a, b = soal.get('a'), soal.get('b')
    return {
        'ditanyakan': 'kalimat perkalian yang sesuai gambar, bukan hasilnya saja',
        'memastikan': f'hitung banyak kelompok, lalu isi tiap kelompok: {a} '
                      f'kelompok berisi {b}, jadi ditulis {a} x {b}',
        'menuntun': 'minta anak menunjuk tiap kelompok sambil menghitungnya, '
                    'baru menghitung isi satu kelompok',
        'miskonsepsi': 'Urutan ditulis banyak kelompok dahulu, baru isinya; '
                       'menukar keduanya mengubah arti kalimatnya.',
    }


def _slot_kalimat_pembagian(soal):
    c, b = soal.get('c'), soal.get('b')
    return {
        'ditanyakan': 'kalimat pembagian yang sesuai gambar, bukan hasilnya saja',
        'memastikan': f'hitung seluruh benda, lalu banyak kelompok: {c} benda '
                      f'dibagi {b} kelompok, jadi ditulis {c} : {b}',
        'menuntun': 'minta anak menghitung seluruh benda lebih dahulu, baru '
                    'menghitung ada berapa kelompok',
        'miskonsepsi': 'Yang dibagi adalah jumlah seluruhnya; menuliskan banyak '
                       'kelompok di depan membalik arti kalimatnya.',
    }


def _slot_urut_bilangan(soal):
    teks = str(soal.get('teks') or '')
    isi = teks.split(':', 1)[1].strip() if ':' in teks else teks
    turun = 'terbesar ke' in str(soal.get('pertanyaan') or '')
    arah = 'terbesar lebih dahulu' if turun else 'terkecil lebih dahulu'
    return {
        'ditanyakan': f'mengurutkan {isi}, {arah}',
        'memastikan': 'bandingkan dari nilai tempat tertinggi; angka pertama '
                      'yang berbeda menentukan mana yang lebih besar',
        'menuntun': 'minta anak menunjuk bilangan terbesar dan terkecil lebih '
                    'dahulu, baru menyusun yang di antaranya',
        'miskonsepsi': 'Bilangan dengan angka lebih banyak memang lebih besar, '
                       'tetapi bila banyaknya sama, bandingkan dari kiri.',
    }


def _slot_konversi_bersisa(soal):
    cocok = re.search(r'(\d+)\s*(detik|menit|jam|hari)\s*=\s*_+\s*(\w+)',
                      str(soal.get('teks') or ''))
    if not cocok:
        raise ValueError('bentuk konversi tidak terbaca')
    n, asal, besar = cocok.group(1), cocok.group(2), cocok.group(3)
    per = {'detik': ('menit', 60), 'menit': ('jam', 60), 'hari': ('minggu', 7)}
    satuan, faktor = per.get(asal, (besar, 60))
    return {
        'ditanyakan': f'{n} {asal} dinyatakan sebagai {satuan} penuh beserta sisanya',
        'memastikan': f'bagi {n} dengan {faktor}: hasil baginya jumlah {satuan}, '
                      f'sisanya tetap dalam {asal}',
        'menuntun': f'minta anak mengurangi {faktor} berulang dari {n} sambil '
                    f'mencatat berapa kali, lalu melihat sisanya',
        'miskonsepsi': f'Sisa harus lebih kecil dari {faktor}; bila masih sama '
                       f'atau lebih, berarti ada satu {satuan} yang belum dihitung.',
    }


def _slot_rasio_banyak(soal):
    return {
        'ditanyakan': 'banyaknya satu jenis benda, dihitung dari rasio dan totalnya',
        'memastikan': 'jumlahkan kedua angka rasio menjadi banyak bagian, bagi '
                      'total dengan itu, lalu kalikan dengan angka rasio yang '
                      'ditanyakan',
        'menuntun': 'minta anak menggambar kotak sebanyak jumlah bagian, lalu '
                    'membagi total merata ke dalamnya',
        'miskonsepsi': 'Total dibagi menurut jumlah seluruh bagian, bukan dibagi '
                       'dua begitu saja.',
    }


def _slot_banding_sisi(soal):
    return {
        'ditanyakan': 'bangun mana yang sisinya lebih banyak, bukan yang lebih besar',
        'memastikan': 'hitung sisi tiap bangun satu per satu; nama segi banyak '
                      'menyebutkan jumlah sisinya',
        'menuntun': 'minta anak menelusuri tepi tiap bangun dengan jari sambil '
                    'menghitung setiap ruas lurusnya',
        'miskonsepsi': 'Bangun yang digambar lebih besar belum tentu lebih '
                       'banyak sisinya.',
    }


def _slot_jaring_kubus(soal):
    return {
        'ditanyakan': 'apakah jaring-jaring itu dapat dilipat menjadi kubus',
        'memastikan': 'jaring kubus selalu terdiri atas enam persegi sama besar '
                      'yang bila dilipat tidak ada sisi bertumpuk atau kosong',
        'menuntun': 'minta anak menghitung persegi lebih dahulu, lalu '
                    'membayangkan melipatnya satu per satu dari sisi tengah',
        'miskonsepsi': 'Enam persegi belum menjamin jaring kubus; susunannya '
                       'harus memungkinkan semuanya terlipat tanpa bertumpuk.',
    }


def _slot_pembagi_kelompok(soal):
    n = soal.get('n')
    return {
        'ditanyakan': f'kemungkinan isi tiap kelompok bila {n} dibagi sama rata',
        'memastikan': f'cari semua bilangan yang membagi {n} tanpa sisa; tiap '
                      f'pembagi itu satu kemungkinan isi kelompok',
        'menuntun': f'minta anak mencoba membagi {n} dengan 2, 3, 4, dan '
                    f'seterusnya, lalu mencatat yang tidak bersisa',
        'miskonsepsi': 'Pembagian yang menyisakan benda tidak sah di sini - '
                       'setiap kelompok harus sama banyak.',
    }


def _slot_kelipatan_batas(soal):
    n, batas = soal.get('n'), soal.get('batas')
    return {
        'ditanyakan': f'banyak benda yang habis ditata dalam kelompok {n}',
        'memastikan': f'cari kelipatan {n} yang tidak melewati {batas}; itulah '
                      f'jumlah yang dapat ditata tanpa sisa',
        'menuntun': f'minta anak menambah {n} berulang sambil memeriksa apakah '
                    f'masih di bawah {batas}',
        'miskonsepsi': f'Jumlah yang bukan kelipatan {n} akan menyisakan benda, '
                       f'jadi tidak memenuhi syarat.',
    }


def _slot_konversi_satuan(soal):
    asal, hasil = soal.get('asal'), soal.get('hasil')
    naik = str(soal.get('arah', '')).startswith('m2')
    cara = ('satu meter sama dengan 100 sentimeter, jadi dikalikan 100'
            if naik else 'seratus sentimeter sama dengan satu meter, jadi dibagi 100')
    return {
        'ditanyakan': f'{asal} diubah ke satuan yang diminta',
        'memastikan': cara,
        'menuntun': 'minta anak menyebut mana satuan yang lebih besar lebih '
                    'dahulu, baru memutuskan dikali atau dibagi',
        'miskonsepsi': 'Dari satuan besar ke satuan kecil angkanya bertambah; '
                       'bila hasilnya justru mengecil, arahnya terbalik.',
    }


def _slot_konversi_satuan_waktu(soal):
    cocok = re.search(r'(\d+)\s*(\w+)\s*=\s*_+\s*(\w+)', str(soal.get('teks') or ''))
    if not cocok:
        raise ValueError('bentuk konversi tidak terbaca')
    n, asal, target = cocok.groups()
    faktor = {'hari': 7, 'menit': 60, 'detik': 60, 'jam': 60}.get(asal, 60)
    return {
        'ditanyakan': f'{n} {asal} diubah menjadi {target}',
        'memastikan': f'satu {target} sama dengan {faktor} {asal}, jadi bagi '
                      f'{n} dengan {faktor}',
        'menuntun': f'minta anak mengurangi {faktor} berulang dari {n} sambil '
                    f'menghitung berapa kali',
        'miskonsepsi': f'Dari satuan kecil ke satuan besar angkanya mengecil; '
                       f'bila hasilnya justru membesar, arahnya terbalik.',
    }


def _slot_ke_persen(soal):
    isi = str(soal.get('teks') or '').split(':', 1)[-1].strip()
    return {
        'ditanyakan': f'{isi} dinyatakan dalam persen',
        'memastikan': 'persen berarti per seratus; ubah bilangannya menjadi '
                      'berpenyebut 100, lalu ambil pembilangnya',
        'menuntun': 'minta anak bertanya "kalau seluruhnya seratus bagian, '
                    'berapa bagian yang ini?"',
        'miskonsepsi': '0,2 berarti 20 persen, bukan 2 persen - angka di '
                       'belakang koma dibaca menurut tempatnya.',
    }


def _slot_persen_ke_desimal(soal):
    isi = str(soal.get('teks') or '').split(':', 1)[-1].strip()
    return {
        'ditanyakan': f'{isi} dinyatakan sebagai bilangan desimal',
        'memastikan': 'persen berarti per seratus, jadi bagi angkanya dengan '
                      '100 - komanya bergeser dua tempat ke kiri',
        'menuntun': 'minta anak menulis angkanya di atas 100 lebih dahulu, baru '
                    'mengubahnya menjadi desimal',
        'miskonsepsi': '25% menjadi 0,25 - bukan 2,5; pergeserannya dua tempat, '
                       'bukan satu.',
    }


def _slot_pecahan_senilai(soal):
    p, q, f = soal.get('p'), soal.get('q'), soal.get('faktor')
    return {
        'ditanyakan': f'pecahan senilai dengan {p}/{q} bila dikalikan {f}',
        'memastikan': f'kalikan pembilang DAN penyebut dengan bilangan yang '
                      f'sama: {p} x {f} di atas, {q} x {f} di bawah',
        'menuntun': 'minta anak membayangkan kue yang sama dipotong lebih '
                    'banyak - bagiannya bertambah, besarnya tetap',
        'miskonsepsi': 'Mengalikan pembilang saja mengubah nilainya; keduanya '
                       'harus dikali bilangan yang sama.',
    }


def _slot_makna_rasio(soal):
    teks = str(soal.get('teks') or '')
    cocok = re.search(r'(\d+)\s*:\s*(\d+)', teks)
    a, b = (cocok.group(1), cocok.group(2)) if cocok else ('bagian pertama',
                                                           'bagian kedua')
    return {
        'ditanyakan': f'arti rasio {a}:{b} itu dalam kata-kata, bukan jumlahnya',
        'memastikan': f'rasio {a}:{b} berarti setiap {a} benda jenis pertama '
                      f'berpasangan dengan {b} benda jenis kedua',
        'menuntun': 'minta anak menggambar satu kelompok berisi perbandingan '
                    'itu, lalu menyebutkannya dengan kalimat sendiri',
        'miskonsepsi': 'Rasio bukan jumlah sebenarnya - ia perbandingan yang '
                       'tetap walau jumlah bendanya dilipatgandakan.',
    }


def _slot_tulis_rasio(soal):
    teks = str(soal.get('teks') or '')
    angka = re.findall(r'(\d+)', teks)
    ke_seluruh = 'keseluruhan' in str(soal.get('pertanyaan') or '')
    if ke_seluruh:
        total = sum(int(x) for x in angka) if angka else None
        cara = (f'bandingkan jumlah jenis yang ditanya dengan seluruh benda; '
                f'seluruhnya ada {total}' if total else
                'bandingkan jumlah jenis yang ditanya dengan seluruh benda')
        salah = ('Rasio terhadap keseluruhan memakai total, bukan jumlah jenis '
                 'yang lain.')
    else:
        cara = 'hitung tiap jenis, lalu tulis jumlahnya berurutan dipisah titik dua'
        salah = ('Urutan mengikuti urutan yang ditanyakan; menukarnya mengubah '
                 'arti rasionya.')
    return {
        'ditanyakan': 'rasio dalam bentuk a:b, bukan jumlah bendanya',
        'memastikan': cara,
        'menuntun': 'minta anak menghitung tiap kelompok satu per satu dan '
                    'menyebut angkanya sebelum menulis rasionya',
        'miskonsepsi': salah,
    }


def _slot_banding_unsur_bangun(soal):
    q = str(soal.get('pertanyaan') or '')
    unsur = ('titik sudut' if 'titik_sudut' in q else
             'rusuk' if 'rusuk' in q else
             'sudut' if 'sudut' in q else 'sisi')
    return {
        'ditanyakan': f'bangun mana yang {unsur}-nya lebih banyak',
        'memastikan': f'hitung {unsur} tiap bangun satu per satu, termasuk yang '
                      f'tersembunyi di belakang pada gambar bangun ruang',
        'menuntun': f'minta anak menelusuri bangun sambil menandai setiap '
                    f'{unsur} yang sudah dihitung agar tidak terlewat',
        'miskonsepsi': f'Bangun melengkung seperti bola dan tabung bisa tidak '
                       f'punya {unsur} sama sekali - jumlahnya nol, bukan '
                       f'berarti tidak dapat dibandingkan.',
    }


def _slot_koordinat_peta(soal):
    tempat = str(soal.get('teks') or '').replace('Peta berpetak dengan',
                                                 '').replace('ditampilkan.', '').strip()
    return {
        'ditanyakan': f'koordinat petak tempat {tempat} berada',
        'memastikan': 'baca huruf pada tepi mendatar lebih dahulu, lalu angka '
                      'pada tepi tegak, dan gabungkan keduanya',
        'menuntun': 'minta anak menelusuri dengan satu jari ke bawah dari huruf '
                    'dan satu jari ke samping dari angka sampai bertemu',
        'miskonsepsi': 'Urutannya huruf dahulu baru angka; menukarnya menunjuk '
                       'petak yang berbeda.',
    }


def _slot_total_data(soal):
    jumlah = soal.get('jumlah') or []
    rinci = ' + '.join(str(x) for x in jumlah) if jumlah else 'seluruh nilai'
    return {
        'ditanyakan': 'jumlah seluruh nilai pada data',
        'memastikan': f'jumlahkan nilai setiap kategori: {rinci}',
        'menuntun': 'minta anak menyebut nilai tiap kategori sambil menjumlahkan '
                    'bertahap, bukan sekaligus',
        'miskonsepsi': 'Yang dijumlahkan nilainya, bukan banyaknya kategori.',
    }


def _slot_sajikan_data(soal):
    q = str(soal.get('pertanyaan') or '')
    bentuk = 'diagram batang' if 'diagram batang' in q else 'tabel'
    pas = list(zip(soal.get('kategori') or [], soal.get('jumlah') or []))
    rinci = '; '.join(f'{k}: {v}' for k, v in pas) or 'seluruh data'
    return {
        'ditanyakan': f'menyajikan data itu sebagai {bentuk} yang lengkap',
        'memastikan': f'setiap kategori harus muncul dengan nilainya tepat: {rinci}',
        'menuntun': 'minta anak menyalin satu kategori dahulu beserta nilainya, '
                    'lalu memeriksanya sebelum lanjut',
        'miskonsepsi': f'{bentuk.capitalize()} belum lengkap tanpa label '
                       f'kategori; nilai saja tidak cukup.',
    }


def _slot_pola_objek_baru(soal):
    objek = soal.get('objek') or 'objek'
    unit = soal.get('unit')
    return {
        'ditanyakan': f'barisan {objek} baru dengan aturan yang sama, dimulai '
                      f'dari unit berbeda',
        'memastikan': f'aturannya tetap {unit} {objek} per kelompok; yang boleh '
                      f'berubah hanya titik mulainya',
        'menuntun': f'minta anak menyusun satu kelompok berisi {unit} {objek} '
                    f'dahulu, lalu mengulanginya persis sama',
        'miskonsepsi': 'Mengubah jumlah per kelompok berarti mengganti '
                       'aturannya, bukan memulai dari unit yang berbeda.',
    }


def _slot_proporsi_hasil(soal):
    teks = str(soal.get('teks') or '')
    return {
        'ditanyakan': 'hasil untuk jumlah baru, memakai perbandingan yang sama',
        'memastikan': 'cari dahulu hasil untuk satu satuan, lalu kalikan dengan '
                      'jumlah yang ditanyakan',
        'menuntun': 'minta anak bertanya "kalau satu saja menghasilkan berapa?" '
                    'sebelum menghitung yang diminta',
        'miskonsepsi': 'Menambahkan selisih keliru di sini - yang tetap adalah '
                       'perbandingannya, jadi dikalikan.',
    }


def _slot_total_belanja(soal):
    return {
        'ditanyakan': 'total yang harus dibayar untuk seluruh barang',
        'memastikan': 'kalikan harga tiap barang dengan banyaknya, lalu '
                      'jumlahkan seluruh hasilnya',
        'menuntun': 'minta anak menghitung satu jenis barang sampai selesai, '
                    'menuliskannya, baru beralih ke jenis berikutnya',
        'miskonsepsi': 'Menjumlahkan harga satuan saja melupakan banyaknya '
                       'barang - tiap harga harus dikalikan jumlahnya dahulu.',
    }


def _slot_tempat_di_koordinat(soal):
    cocok = re.search(r'\(([A-Z]),\s*(\d+)\)', str(soal.get('teks') or ''))
    titik = f'({cocok.group(1)},{cocok.group(2)})' if cocok else 'koordinat itu'
    return {
        'ditanyakan': f'tempat apa yang berada di petak {titik}',
        'memastikan': 'telusuri huruf pada tepi mendatar, lalu angka pada tepi '
                      'tegak, dan lihat ikon di petak pertemuannya',
        'menuntun': 'minta anak menaruh satu jari pada huruf dan satu jari pada '
                    'angka, lalu menggerakkan keduanya sampai bertemu',
        'miskonsepsi': 'Huruf dibaca lebih dahulu, baru angka; menukarnya '
                       'menunjuk petak yang berbeda.',
    }


def _slot_banding_kategori_simbol(soal):
    q = str(soal.get('pertanyaan') or '')
    dua = re.match(r'(\w+)\s*_+\s*(\w+)', q)
    pasangan = f'{dua.group(1)} dengan {dua.group(2)}' if dua else 'kedua kategori'
    return {
        'ditanyakan': f'simbol pembanding untuk {pasangan} berdasarkan datanya',
        'memastikan': 'baca nilai kedua kategori pada data, lalu bandingkan '
                      'seperti membandingkan bilangan biasa',
        'menuntun': 'minta anak menyebut kedua nilai nyaring sebelum memilih '
                    'simbolnya',
        'miskonsepsi': 'Bila kedua nilainya sama, simbolnya "=" - bukan harus '
                       'memilih salah satu yang lebih besar.',
    }


def _slot_ciri_bangun(soal):
    teks = str(soal.get('teks') or '')
    bangun = teks.replace('Gambar:', '').split('(')[0].strip()
    rinci = teks.split('(', 1)[1].rstrip(') ') if '(' in teks else ''
    return {
        'ditanyakan': f'ciri {bangun} pada gambar, bukan namanya',
        'memastikan': f'hitung sisi dan sudutnya, lalu bandingkan panjang antar '
                      f'sisi; keterangan gambar menyebut {rinci}',
        'menuntun': 'minta anak menelusuri tepi bangun sambil menghitung sisi, '
                    'baru memeriksa mana yang sama panjang',
        'miskonsepsi': 'Sisi yang tampak sama panjang pada gambar belum tentu '
                       'sama - periksa angka ukurannya.',
    }


def _slot_susun_bangun(soal):
    keping = str(soal.get('teks') or '').split(':', 1)[-1].split('(')[0].strip()
    return {
        'ditanyakan': f'menyusun {keping} menjadi satu bangun baru',
        'memastikan': 'seluruh keping harus terpakai, saling berimpit rapat '
                      'tanpa celah dan tanpa tumpang tindih',
        'menuntun': 'minta anak mencocokkan sisi yang sama panjang lebih dahulu, '
                    'sebab di situlah keping dapat dirapatkan',
        'miskonsepsi': 'Keping boleh diputar dan dibalik; yang tidak boleh '
                       'hanyalah menyisakan keping atau membiarkan celah.',
    }


def _slot_urai_bangun(soal):
    bangun = str(soal.get('teks') or '').replace('Gambar:', '').split('(')[0].strip()
    return {
        'ditanyakan': f'cara menguraikan {bangun} menjadi bangun yang lebih kecil',
        'memastikan': 'seluruh bagian harus menutupi bangun semula tanpa celah '
                      'dan tanpa tumpang tindih',
        'menuntun': 'minta anak menarik satu garis lurus dahulu dan melihat dua '
                    'bangun apa yang terbentuk, baru melanjutkan',
        'miskonsepsi': 'Potongan yang tersisa di luar bangun semula tidak sah - '
                       'uraian harus pas menutupi seluruhnya.',
    }


def _slot_ciri_sudut_bangun(soal):
    teks = str(soal.get('teks') or '')
    bangun = teks.replace('Gambar:', '').split('(')[0].strip()
    rinci = teks.split('(', 1)[1].rstrip(') ') if '(' in teks else ''
    return {
        'ditanyakan': f'ciri sudut {bangun} pada gambar, bukan besar tiap sudutnya',
        'memastikan': f'bandingkan tiap sudut dengan pojok kertas yang besarnya '
                      f'90 derajat; keterangan gambar menyebut {rinci}',
        'menuntun': 'minta anak menempelkan pojok kertas pada tiap sudut dan '
                    'menyebut lebih sempit, pas, atau lebih lebar',
        'miskonsepsi': 'Satu sudut saja tidak menentukan jenis segitiganya - '
                       'ketiga sudut harus diperiksa.',
    }


def _slot_segi_banyak(soal):
    teks = str(soal.get('teks') or '')
    bangun = teks.replace('Gambar:', '').split('(')[0].strip()
    return {
        'ditanyakan': f'jumlah sisi dan sudut {bangun}, beserta jenisnya',
        'memastikan': 'hitung ruas lurus pada tepinya; pada segi banyak jumlah '
                      'sudut selalu sama dengan jumlah sisi',
        'menuntun': 'minta anak menandai titik awal lalu menelusuri tepi sekali '
                    'putaran sambil menghitung tiap ruas',
        'miskonsepsi': 'Menghitung dua kali pada titik awal membuat jumlahnya '
                       'berlebih satu - tandai titik mulainya.',
    }


def _slot_laju_satuan(soal):
    return {
        'ditanyakan': 'nilai untuk satu satuan, bukan untuk seluruhnya',
        'memastikan': 'bagi nilai seluruhnya dengan banyak satuannya',
        'menuntun': 'minta anak bertanya "kalau sebanyak itu seharga sekian, '
                    'satu saja berapa?"',
        'miskonsepsi': 'Laju satuan selalu per satu; mengalikan akan memberi '
                       'nilai untuk lebih dari satu.',
    }


def _slot_gambar_sudut(soal):
    jenis = str(soal.get('teks') or '').split(':', 1)[-1].strip().rstrip('.')
    return {
        'ditanyakan': f'menggambar sudut {jenis}',
        'memastikan': 'sudut lancip lebih sempit dari pojok kertas, siku-siku '
                      'tepat sama, tumpul lebih lebar, lurus membentuk garis',
        'menuntun': 'minta anak menggunakan pojok kertas sebagai pembanding '
                    'sebelum menarik kaki kedua',
        'miskonsepsi': 'Panjang kaki yang digambar tidak mengubah jenis sudut; '
                       'yang menentukan hanya bukaannya.',
    }


def _slot_tampak_spasial(soal):
    return {
        'ditanyakan': 'bentuk bangun itu bila dilihat dari arah yang diminta',
        'memastikan': 'tampak atas memperlihatkan bentuk alas, tampak depan dan '
                      'samping memperlihatkan tinggi dari dua arah berbeda',
        'menuntun': 'minta anak memegang benda serupa dan memutarnya, lalu '
                    'menyebut bentuk yang terlihat dari tiap arah',
        'miskonsepsi': 'Yang digambar bentuk datar yang terlihat, bukan bangun '
                       'ruangnya lagi.',
    }


def _slot_kembalian(soal):
    return {
        'ditanyakan': 'uang kembalian, bukan total belanjanya',
        'memastikan': 'jumlahkan harga seluruh barang dahulu, lalu kurangkan '
                      'dari uang yang dibayarkan',
        'menuntun': 'minta anak menghitung total belanja dan menuliskannya, '
                    'baru bertanya "dibayar berapa?"',
        'miskonsepsi': 'Menjawab dengan total belanja adalah kekeliruan paling '
                       'sering - yang diminta sisanya, bukan jumlahnya.',
    }


def _slot_selisih_data(soal):
    dua = re.findall(r'jumlah (\w+) dan (\w+)', str(soal.get('pertanyaan') or ''))
    pasangan = f'{dua[0][0]} dan {dua[0][1]}' if dua else 'kedua kategori'
    return {
        'ditanyakan': f'selisih nilai {pasangan}, bukan jumlahnya',
        'memastikan': 'baca kedua nilai pada data, lalu kurangkan yang kecil '
                      'dari yang besar',
        'menuntun': 'minta anak menyebut kedua nilai nyaring, lalu bertanya '
                    '"berapa bedanya?"',
        'miskonsepsi': 'Selisih selalu tidak negatif - kurangkan yang kecil '
                       'dari yang besar, bukan mengikuti urutan pertanyaannya.',
    }


def _slot_garis_pembagi(soal):
    bangun = str(soal.get('teks') or '').replace('Gambar:', '').split('(')[0].strip()
    return {
        'ditanyakan': f'garis pembagi pada {bangun} sehingga terbentuk bangun '
                      f'yang lebih kecil',
        'memastikan': 'garis ditarik lurus dari satu titik tepi ke titik tepi '
                      'lain; seluruh bagian harus menutupi bangun semula',
        'menuntun': 'minta anak menghubungkan dua sudut yang berseberangan '
                    'dahulu, lalu melihat bangun apa yang terbentuk',
        'miskonsepsi': 'Garis yang berhenti di tengah tidak membagi bangun - '
                       'ia harus mencapai tepi di kedua ujungnya.',
    }


def _slot_gambar_jaring(soal):
    bangun = str(soal.get('teks') or '').replace('Gambar', '').replace(
        'ditampilkan.', '').strip()
    return {
        'ditanyakan': f'jaring-jaring yang bila dilipat membentuk {bangun}',
        'memastikan': f'hitung seluruh sisi {bangun}, lalu gambar tiap sisi '
                      f'mendatar sehingga semuanya bersambung pada tepinya',
        'menuntun': 'minta anak membayangkan membuka bangun itu seperti kardus, '
                    'satu sisi tetap di tempat dan sisanya direbahkan',
        'miskonsepsi': 'Jumlah bidang pada jaring harus sama persis dengan '
                       'jumlah sisi bangunnya - tidak boleh kurang atau lebih.',
    }


def _slot_unsur_bangun_ruang(soal):
    q = str(soal.get('pertanyaan') or '')
    unsur = ('titik sudut' if 'titik_sudut' in q or 'titik sudut' in q else
             'rusuk' if 'rusuk' in q else 'sisi')
    bangun = str(soal.get('teks') or '').replace('Gambar', '').strip(' .')
    arti = {
        'sisi': 'sisi adalah permukaan yang membatasi bangun, datar maupun lengkung',
        'rusuk': 'rusuk adalah garis pertemuan dua sisi',
        'titik sudut': 'titik sudut adalah tempat bertemunya beberapa rusuk',
    }[unsur]
    return {
        'ditanyakan': f'jumlah {unsur} pada {bangun}',
        'memastikan': f'{arti}; hitung termasuk yang tersembunyi di balik gambar',
        'menuntun': f'minta anak memegang benda berbentuk serupa dan meraba '
                    f'tiap {unsur} sambil menghitungnya',
        'miskonsepsi': f'Bangun melengkung seperti bola dan kerucut bisa tidak '
                       f'punya {unsur} sama sekali; jumlahnya nol, dan bagian '
                       f'yang tidak terlihat pada gambar tetap dihitung.',
    }


# Ekor varian berisi banyak parafrase untuk tugas yang sama - "Tuliskan kalimat
# perkalian ...", "Nyatakan model gambar ini ...", "Bagaimana kalimat perkalian
# ..." adalah satu tugas dengan empat rumusan. Pencocokan berpola menangkap
# keluarga tugasnya sekaligus, alih-alih menuntut satu entri per rumusan.
_SLOT_POLA = [
    (re.compile(r'^Berapa nilai angka pada tempat [a-z ]+\?$'), _slot_nilai_tempat),
    (re.compile(r'kalimat (matematika )?perkalian|sebagai kalimat perkalian',
                re.I), _slot_kalimat_perkalian),
    (re.compile(r'kalimat (matematika )?pembagian|sebagai kalimat pembagian',
                re.I), _slot_kalimat_pembagian),
    (re.compile(r'^Urutkan bilangan.*(terkecil|terbesar)', re.I), _slot_urut_bilangan),
    (re.compile(r'^Urutkan pecahan.*(terkecil|terbesar)', re.I), _slot_urut_pecahan),
    (re.compile(r'^Berapa N (menit|detik|jam|hari) jika dinyatakan dalam', re.I),
     _slot_konversi_bersisa),
    (re.compile(r'^Berapa banyak (merah|biru|apel|jeruk|anak|bola)\?$', re.I),
     _slot_rasio_banyak),
    (re.compile(r'lebih banyak sisi', re.I), _slot_banding_sisi),
    (re.compile(r'jaring ini adalah (kubus|balok)', re.I), _slot_jaring_kubus),
    (re.compile(r'kemungkinan jumlah \w+ per kelompok', re.I), _slot_pembagi_kelompok),
    (re.compile(r'ditata dalam kelipatan N tanpa sisa', re.I), _slot_kelipatan_batas),
    (re.compile(r'^Berapa N (m|cm|kg|g|km) dalam satuan', re.I), _slot_konversi_satuan),
    (re.compile(r'sebagai persen|ke bentuk persen', re.I), _slot_ke_persen),
    (re.compile(r'persen.*sebagai bilangan desimal|persen ke.*desimal', re.I),
     _slot_persen_ke_desimal),
    (re.compile(r'senilai dengan N/N|pembilang dan penyebut', re.I),
     _slot_pecahan_senilai),
    (re.compile(r'^Urutkan kategori.*(terkecil|terbesar)', re.I), _slot_data_urut),
    (re.compile(r'makna rasio', re.I), _slot_makna_rasio),
    (re.compile(r'^Nyatakan rasio', re.I), _slot_tulis_rasio),
    (re.compile(r'lebih banyak (sisi|sudut|rusuk|titik_sudut)', re.I),
     _slot_banding_unsur_bangun),
    (re.compile(r'koordinat dari \w+ pada peta', re.I), _slot_koordinat_peta),
    (re.compile(r'jumlah total semua data', re.I), _slot_total_data),
    (re.compile(r'^Sajikan data di atas', re.I), _slot_sajikan_data),
    (re.compile(r'(jaring|dilipat).*(kubus|balok)|membentuk kubus', re.I),
     _slot_jaring_kubus),
    (re.compile(r'hasil perkalian pecahan|Hitung hasil perkalian', re.I),
     _slot_pecahan_kali),
    (re.compile(r'N% sebagai bilangan desimal', re.I), _slot_persen_ke_desimal),
    (re.compile(r'^Berapa nilai N \w+ jika dikonversi ke', re.I),
     _slot_konversi_satuan_waktu),
    (re.compile(r'hari seluruhnya dari|bulan penuh dan berapa sisa hari', re.I),
     _slot_kalender),
    (re.compile(r'^Buat barisan \w+ baru mulai dari unit', re.I), _slot_pola_objek_baru),
    (re.compile(r'berapa (kue|rupiah|km|liter|buah) yang dihasilkan|'
                r'^Berapa banyak \w+ yang dihasilkan', re.I), _slot_proporsi_hasil),
    (re.compile(r'total (uang|biaya)|uang yang (harus dibayar|perlu disiapkan)|'
                r'rupiah yang harus dikeluarkan', re.I), _slot_total_belanja),
    (re.compile(r'Tempat apa yang berada di koordinat', re.I),
     _slot_tempat_di_koordinat),
    (re.compile(r'_+\s*\w+\s*\(berdasarkan jumlah data\)', re.I),
     _slot_banding_kategori_simbol),
    (re.compile(r'ciri sisi|sifat sisi|sifat sudut|jumlah sisi dan hubungan|'
                r'banyak sisi dan sudut|Deskripsikan sisi, sudut', re.I),
     _slot_ciri_bangun),
    (re.compile(r'(Selesaikan|Apa hasil dari) (operasi )?perkalian', re.I),
     _slot_pecahan_kali),
    (re.compile(r'(Susun|Gabungkan|Rangkai).*(bangun|potongan)', re.I),
     _slot_susun_bangun),
    (re.compile(r'(menguraikan|Uraikan|membagi) bangun', re.I), _slot_urai_bangun),
    (re.compile(r'(ciri|besar|sifat) sudut.*segitiga|sudut-sudut segitiga', re.I),
     _slot_ciri_sudut_bangun),
    (re.compile(r'segi banyak|jumlah sisi dan sudut|jumlah sisinya dan jumlah',
                re.I), _slot_segi_banyak),
    (re.compile(r'hubungan panjang sisi', re.I), _slot_ciri_bangun),
    (re.compile(r'Jenis sudut yang diminta|[Gg]ambarkan sudut', re.I),
     _slot_gambar_sudut),
    (re.compile(r'tampak (depan|atas|samping)|[Gg]ambarkan tampak', re.I),
     _slot_tampak_spasial),
    (re.compile(r'(harga|nilai) per satu|per satuan|^Berapa .* per ', re.I),
     _slot_laju_satuan),
    (re.compile(r'uang kembalian', re.I), _slot_kembalian),
    (re.compile(r'selisih jumlah \w+ dan \w+', re.I), _slot_selisih_data),
    (re.compile(r'garis pembagi|[Pp]otong bangun', re.I), _slot_garis_pembagi),
    (re.compile(r'ciri-ciri bangun datar|termasuk sisi, sudut', re.I),
     _slot_ciri_bangun),
    (re.compile(r'menyusun semua bangun|dari semua potongan', re.I),
     _slot_susun_bangun),
    (re.compile(r'^Berapa banyak \w+\?$', re.I), _slot_rasio_banyak),
    (re.compile(r'harga (satu|per)|nilai satuan|untuk membeli satu', re.I),
     _slot_laju_satuan),
    (re.compile(r'jaring-jaring|pola lipatan', re.I), _slot_gambar_jaring),
    (re.compile(r'sudut (lancip|tumpul|siku-siku|lurus)|'
                r'(berjenis|termasuk|jenisnya adalah) (lancip|tumpul|siku-siku|lurus)',
                re.I), _slot_gambar_sudut),
    (re.compile(r'(sisi|rusuk|titik_sudut|titik sudut).*(bangun|tersebut)|'
                r'jumlah (sisi|rusuk|titik_sudut) pada', re.I),
     _slot_unsur_bangun_ruang),
]


def slot_untuk(soal):
    """Kembalikan fungsi slot untuk varian pertanyaan soal, atau None."""
    pola = pola_pertanyaan(soal.get('pertanyaan'))
    fn = _SLOT.get(pola)
    if fn:
        return fn
    for rx, kandidat in _SLOT_POLA:
        # `search`, bukan `match`: pola keluarga tugas sengaja tidak berjangkar
        # di awal, sebab satu tugas yang sama muncul dengan banyak rumusan
        # pembuka ("Tuliskan ...", "Nyatakan ...", "Bagaimana ...").
        if rx.search(pola):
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
