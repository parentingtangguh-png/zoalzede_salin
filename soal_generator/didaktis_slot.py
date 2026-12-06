"""Isi `penjelasan_konsep` (PGT) dan `penerapan_nyata` (PYN) per keluarga tugas.

Dokumen induk bagian 1 (revisi 5 Desember 2026) menetapkan dua hal yang
membedakan kedua field ini dari panduan orang tua:

- **`penjelasan_konsep` dibacakan kepada ANAK** sebelum ia mengerjakan soal
  PGT. Ia harus terikat pada angka, objek, atau konteks soal itu sendiri;
  definisi umum yang berlaku bagi seluruh soal satu indikator tidak memenuhi
  ketentuan, sebab anak tidak memperoleh jembatan ke tugas di hadapannya.
- **`penerapan_nyata` memuat satu TUGAS** yang dapat dikerjakan anak bersama
  orang tua sesudah soal PYN selesai - bukan keterangan bahwa konsepnya
  berguna. Tugas itu memuat tiga unsur: situasi nyata yang dekat dengan anak,
  tindakan konkret memakai angka soal dan benda yang ada di rumah, serta
  jawaban atau rentang jawaban yang diharapkan agar orang tua dapat
  memeriksanya.

Keduanya dikunci pada keluarga tugas yang sama dengan panduan berslot,
memakai `panduan_slot.slot_untuk()` sebagai penentu. Registrinya dipisahkan
ke berkas ini agar 125 fungsi slot panduan yang sudah ada tidak perlu
disentuh, dan agar keluarga yang belum ditulis dapat dikenali: fungsinya
mengembalikan None dan teks lama dipertahankan, sehingga migrasi terbaca
pada butir B2, B3, C2, dan C3 di `ukur_ceklis.py`.

Larangan yang mengikat `penerapan_nyata` (TARGET_AKHIR.md butir C5):
tanpa tanda seru, tanpa pujian kepada anak, dan tanpa penyebutan profesi
sebagai pengganti penerapan - sebab tak satu pun dari ketiganya menuntut
anak melakukan apa pun.
"""
import re

import panduan_slot as PS


def _angka(n):
    try:
        return f"{int(n):,}".replace(',', '.')
    except (TypeError, ValueError):
        return str(n)


# ── keluarga tugas: bilangan dan nilai tempat ───────────────────────────────

def _nama_tempat(soal):
    desimal = soal.get('desimal')
    if desimal:
        return {
            'anak': (f"Pada {desimal}, mulailah dari koma dan bergerak ke kanan. "
                     "Tempat pertama adalah persepuluhan dan tempat kedua "
                     "perseratusan. Ikuti urutan itu sampai angka bertanda."),
            'terapan': (f"Coba tulis {desimal} sebagai ukuran dalam meter pada "
                        "secarik kertas. Tunjuk kedua angka setelah koma secara "
                        "berurutan. Orang tua memeriksa bahwa angka pertama "
                        "disebut persepuluhan dan angka kedua perseratusan."),
        }
    n = soal.get('n')
    angka = soal.get('angka_ditanya', soal.get('angka'))
    posisi = soal.get('posisi') or soal.get('tempat')
    return {
        'anak': (f"Setiap angka dalam sebuah bilangan berdiri di tempatnya "
                 f"sendiri, dan tempat itu punya nama. Kita menghitungnya dari "
                 f"kanan: satuan, puluhan, ratusan, lalu ribuan. Pada "
                 f"{_angka(n)}, hitung langkah dari satuan sampai angka yang "
                 f"ditandai ({angka}). "
                 f"Nama tempat berbeda dengan nilainya - nama menyebut "
                 f"posisinya, nilai menyebut besarnya."),
        'terapan': (f"Coba tulis {_angka(n)} besar-besar di kertas, lalu tunjuk "
                    f"tiap angkanya satu per satu dari kanan sambil menyebut "
                    f"nama tempatnya, termasuk tempat {posisi}. Setelah itu cari bilangan sepanjang itu "
                    f"di rumah, misalnya nomor rumah, dan ulangi. Minta orang "
                    f"tuamu memeriksa urutan penyebutanmu."),
    }


def _nilai_tempat(soal):
    n = soal.get('n')
    posisi = soal.get('posisi') or soal.get('tempat')
    desimal = soal.get('desimal')
    if desimal and posisi in PS.TEMPAT_DESIMAL:
        idx = PS.TEMPAT_DESIMAL.index(posisi)
        pembagi = 10 ** (idx + 1)
        return {
            'anak': (f"Pada {desimal}, mulai dari koma lalu cari tempat "
                     f"{posisi}. Setiap satu bagian di tempat itu adalah "
                     f"1 dari {pembagi} bagian yang sama besar. Gunakan "
                     "angka di tempat itu untuk menghitung banyak bagiannya."),
            'terapan': (f"Coba buat label panjang {desimal} meter untuk pita "
                        f"di rumah. Pada label, lingkari tempat {posisi} dan "
                        f"tulis angka itu sebagai pembilang dengan penyebut "
                        f"{pembagi}. Orang tua memeriksa pembilangnya sama "
                        "dengan angka yang dilingkari."),
        }
    return {
        'anak': (f"Nilai sebuah angka bergantung pada tempatnya berdiri. Angka "
                 f"yang sama bernilai berbeda bila tempatnya berbeda: pada "
                 f"{_angka(n)}, angka di tempat {posisi} tidak bernilai "
                 f"angkanya sendiri, melainkan angka itu dikalikan nilai "
                 f"tempatnya. Satuan bernilai 1, puluhan 10, ratusan 100, "
                 f"ribuan 1.000."),
        'terapan': (f"Coba tulis {_angka(n)} sebagai harga pada label kertas, "
                    f"lingkari angka di tempat {posisi}, lalu tulis nilai tiap "
                    f"angkanya di bawahnya - bukan angkanya, melainkan nilainya "
                    f"di tempat itu. Jumlahkan seluruh nilai yang kamu tulis; "
                    f"hasilnya harus kembali menjadi {_angka(n)}."),
    }


def _nama_bilangan(soal):
    n = soal.get('n')
    return {
        'anak': (f"Bilangan dapat ditulis dengan angka dan dibaca dengan kata. "
                 f"Membacanya dimulai dari kelompok terbesar: sebut ribuannya "
                 f"dahulu, lalu ratusan, puluhan, dan satuan yang tersisa. "
                 f"Bilangan {_angka(n)} dibaca mengikuti urutan itu. Angka nol "
                 f"tidak ikut dibaca, tetapi tetap menahan tempat angka lain."),
        'terapan': (f"Coba cari angka pada kemasan makanan di dapur, misalnya "
                    f"berat dalam gram. Bacakan angka itu dengan kata kepada "
                    f"orang tuamu, lalu minta mereka menuliskannya kembali "
                    f"sebagai angka. Bila tulisan mereka sama dengan kemasannya, "
                    f"bacaanmu sudah tepat."),
    }


def _lambang_bilangan(soal):
    n = soal.get('n')
    return {
        'anak': (f"Nama bilangan dapat diubah kembali menjadi angka. Caranya "
                 f"menuliskan nilai tiap kelompok lalu menggabungkannya: "
                 f"ribuan dahulu, baru ratusan, puluhan, dan satuan. Tempat "
                 f"yang tidak disebut diisi nol, bukan dikosongkan - itulah "
                 f"yang menjaga angka lain tetap di tempatnya, seperti pada "
                 f"{_angka(n)}."),
        'terapan': (f"Coba minta orang tuamu menyebutkan satu bilangan dengan "
                    f"kata, misalnya harga belanja hari ini. Tuliskan bilangan "
                    f"itu sebagai angka, lalu bandingkan dengan yang mereka "
                    f"maksud. Jumlah angkanya harus sama persis."),
    }


def _uraikan_nilai_tempat(soal):
    n = soal.get('n')
    s = str(abs(int(n))) if n is not None else ''
    bagian = [_angka(int(d) * 10 ** (len(s) - i - 1))
              for i, d in enumerate(s) if d != '0']
    return {
        'anak': (f"Setiap bilangan dapat diuraikan menjadi jumlah nilai "
                 f"tempatnya. Caranya mengambil tiap angka yang bukan nol, "
                 f"mengalikannya dengan nilai tempatnya, lalu menjumlahkan "
                 f"semuanya. Bilangan {_angka(n)} terurai menjadi "
                 f"{' + '.join(bagian) if bagian else 'nol'}."),
        'terapan': (f"Coba ambil satu harga dari struk belanja di rumah. Urai "
                    f"harga itu menjadi jumlah nilai tempatnya di selembar "
                    f"kertas. Minta orang tuamu menjumlahkan kembali uraianmu - "
                    f"hasilnya harus sama persis dengan harga semula."),
    }


def _bilangan_terbentuk(soal):
    bagian = [f"{_angka(soal[k] * p)}"
              for k, p in (('ribuan', 1000), ('ratusan', 100),
                           ('puluhan', 10), ('satuan', 1)) if soal.get(k)]
    return {
        'anak': (f"Uraian nilai tempat dapat digabungkan kembali menjadi satu "
                 f"bilangan utuh. Caranya menjumlahkan seluruh sukunya: "
                 f"{' + '.join(bagian) if bagian else 'seluruh suku'}. Tempat "
                 f"yang tidak muncul bernilai nol, dan nol itu tetap ditulis "
                 f"agar angka lain tidak bergeser."),
        'terapan': (f"Coba minta orang tuamu menyebutkan sebuah bilangan "
                    f"sebagai uraian, misalnya dua ribu tambah lima ratus. "
                    f"Tuliskan bilangan utuhnya, lalu minta mereka memeriksa. "
                    f"Bilanganmu benar bila diuraikan lagi hasilnya sama."),
    }


def _banding_simbol(soal):
    kiri, kanan = soal.get('a'), soal.get('b')
    if kiri is None or kanan is None:
        cocok = re.match(r'\s*(.+?)\s*_{2,}\s*(.+?)\s*$', str(soal.get('teks') or ''))
        kiri, kanan = (cocok.group(1), cocok.group(2)) if cocok else ('', '')
    desimal = ',' in f'{kiri}{kanan}'
    inti = ('Pada bilangan desimal, banyaknya angka di belakang koma tidak '
            'menentukan besarnya. Samakan dahulu jumlah angka di belakang koma '
            'dengan menambah nol, baru bandingkan.'
            if desimal else
            'Membandingkan bilangan dimulai dari tempat tertinggi. Angka '
            'pertama yang berbeda menentukan mana yang lebih besar.')
    return {
        'anak': (f"{inti} Simbol < berarti lebih kecil, > berarti lebih besar, "
                 f"dan = berarti sama. Simbolnya selalu menganga ke arah "
                 f"bilangan yang lebih besar. Di sini yang dibandingkan "
                 f"{kiri} dengan {kanan}."),
        'terapan': (f"Coba tulis {kiri} dan {kanan} pada dua kertas terpisah, "
                    f"lalu letakkan di meja dengan simbol yang tepat di "
                    f"antaranya. Cari juga dua kemasan di dapur yang beratnya "
                    f"berhubungan serupa. Minta orang tuamu memeriksa arah "
                    f"simbolmu: ia menganga ke yang lebih besar."),
    }


def _urut_bilangan(soal):
    teks = str(soal.get('teks') or '')
    isi = teks.split(':', 1)[1].strip() if ':' in teks else teks
    arah = str(soal.get('pertanyaan') or '').lower()
    diminta = ('dari terbesar ke terkecil' if 'terbesar ke terkecil' in arah
               else 'dari terkecil ke terbesar')
    return {
        'anak': (f"Mengurutkan bilangan berarti menyusunnya dari yang terkecil "
                 f"ke terbesar, atau sebaliknya. Caranya membandingkan dua-dua "
                 f"mulai dari tempat tertinggi. Bilangan yang angkanya lebih "
                 f"banyak memang lebih besar, tetapi bila banyaknya sama, "
                 f"bandingkan dari kiri. Yang diurutkan di sini: {isi}."),
        'terapan': (f"Coba tulis bilangan {isi} pada kertas terpisah, lalu "
                    f"susun berjajar di meja {diminta}. "
                    f"Minta orang tuamu membacakan urutanmu dari kiri; "
                    f"angkanya harus naik atau turun tanpa terputus."),
    }


# ── keluarga tugas: operasi hitung ──────────────────────────────────────────

def _hasil_operasi(soal):
    a, b, operasi = soal.get('a'), soal.get('b'), soal.get('operasi')
    teks = str(soal.get('teks') or '')
    pertanyaan = str(soal.get('pertanyaan') or '')
    # Soal cerita KPK/FPB tidak menyimpan operator tambah/kurang. Jangan
    # menjelaskannya seolah-olah operasi kolom biasa.
    if ('bersamaan' in (teks + ' ' + pertanyaan).lower()
            or 'kpk' in pertanyaan.lower() or 'fpb' in pertanyaan.lower()):
        return {
            'anak': (f"Untuk kejadian yang berulang, tulis kelipatan setiap "
                     f"selang lalu cari kelipatan persekutuan pertama; untuk "
                     f"membagi benda ke kelompok sama besar, cari faktor "
                     f"persekutuan terbesar. Konteks soal ini: {teks}"),
            'terapan': (f"Catat dua kegiatan berulang di rumah beserta selangnya "
                        f"{_angka(a) if a is not None else ''} dan "
                        f"{_angka(b) if b is not None else ''} menit. Tulis "
                        f"kelipatan masing-masing sampai bertemu, lalu periksa "
                        f"hasilnya dengan kalender atau jam rumah."),
        }
    if operasi == 'penj':
        inti = ('Menjumlahkan bilangan besar dikerjakan kolom per kolom mulai '
                'dari satuan. Bila satu kolom hasilnya lebih dari sembilan, '
                'satu disimpan ke kolom di kirinya.')
        tugas = ('Coba catat harga dua barang yang dibeli keluargamu hari ini, '
                 'lalu jumlahkan keduanya di kertas dengan cara bertingkat.')
    else:
        inti = ('Mengurangi bilangan besar dikerjakan kolom per kolom mulai '
                'dari satuan. Bila satu kolom tidak cukup, pinjam satu dari '
                'kolom di kirinya, dan kolom itu berkurang satu.')
        tugas = ('Coba catat uang yang dibawa keluargamu berbelanja dan total '
                 'belanjanya, lalu hitung sisanya di kertas dengan cara '
                 'bertingkat.')
    pasangan = (f" Di sini yang dihitung {_angka(a)} dan {_angka(b)}."
                if a is not None and b is not None else "")
    return {
        'anak': inti + pasangan + (" Menulis bilangan bertingkat lurus menurut "
                                   "nilai tempat membuat tiap kolom mudah "
                                   "dikerjakan."),
        'terapan': (f"{tugas} Kerjakan juga {_angka(a)} dan {_angka(b)} dari "
                    f"soal ini dengan cara yang sama. Minta orang tuamu "
                    f"memeriksa dengan kalkulator; bila berbeda, periksa kolom "
                    f"yang menyimpan atau meminjam."),
    }


def _kotak_kosong(soal):
    teks = str(soal.get('teks') or '')
    return {
        'anak': (f"Kotak kosong dalam kalimat matematika mewakili satu bilangan "
                 f"yang belum diketahui. Mencarinya memakai hubungan kebalikan: "
                 f"bila kalimatnya penjumlahan, kotaknya dicari dengan "
                 f"pengurangan; bila perkalian, dengan pembagian. Kalimat yang "
                 f"dihadapi sekarang: {teks}. Jawabannya dapat diuji dengan "
                 f"memasukkannya kembali."),
        'terapan': (f"Coba susun kalimat {teks} memakai sendok di meja: letakkan "
                    f"sesuai bilangan yang diketahui, dan biarkan tempat kotak "
                    f"kosong. Hitung berapa sendok yang harus mengisinya. "
                    f"Periksa dengan memasukkan jawabanmu kembali ke kalimat "
                    f"itu - kedua ruasnya harus sama."),
    }


def _kalimat_perkalian(soal):
    a, b = soal.get('a'), soal.get('b')
    return {
        'anak': (f"Perkalian adalah cara singkat menghitung kelompok yang "
                 f"isinya sama banyak. Kalimatnya ditulis banyak kelompok "
                 f"dahulu, baru isi tiap kelompok. Gambar ini menunjukkan {a} "
                 f"kelompok yang masing-masing berisi {b}, jadi ditulis "
                 f"{a} x {b}. Menukar urutannya mengubah arti gambarnya."),
        'terapan': (f"Coba susun sendok di meja menjadi {a} tumpukan, tiap "
                    f"tumpukan berisi {b} sendok. Tulis kalimat perkaliannya, "
                    f"lalu hitung seluruh sendok satu per satu. Hasil "
                    f"hitunganmu harus sama dengan hasil perkaliannya."),
    }


def _kalimat_pembagian(soal):
    c, b = soal.get('c'), soal.get('b')
    return {
        'anak': (f"Pembagian adalah membagi sejumlah benda ke dalam beberapa "
                 f"kelompok sama banyak. Kalimatnya ditulis jumlah seluruhnya "
                 f"dahulu, baru banyak kelompoknya. Gambar ini menunjukkan {c} "
                 f"benda dibagi ke {b} kelompok, jadi ditulis {c} : {b}."),
        'terapan': (f"Coba ambil {c} butir kacang atau kelereng, lalu bagikan "
                    f"rata ke {b} piring. Tulis kalimat pembagiannya, lalu "
                    f"hitung isi satu piring. Isi tiap piring harus sama "
                    f"banyak; bila ada sisa, pembagiannya belum rata."),
    }


# ── keluarga tugas: pecahan ─────────────────────────────────────────────────

def _pecahan_kali(soal):
    try:
        kiri, _, kanan = PS._pecahan_dari_teks(soal)
    except Exception:
        kiri = kanan = ''
    return {
        'anak': (f"Mengalikan pecahan tidak menuntut penyebut disamakan - "
                 f"aturan itu hanya untuk penjumlahan dan pengurangan. "
                 f"Caranya mengalikan pembilang dengan pembilang, dan penyebut "
                 f"dengan penyebut. Bilangan bulat dianggap berpenyebut satu. "
                 f"Yang dihitung sekarang {kiri} dikali {kanan}."),
        'terapan': (f"Coba hitung {kiri} dikali {kanan} memakai gelas takar di "
                    f"dapur: tuang air sebanyak pecahan pertama, lalu ambil "
                    f"bagian sebanyak pecahan kedua. Tandai tinggi airnya dan "
                    f"bandingkan dengan hasil hitunganmu di kertas."),
    }


def _urut_pecahan(soal):
    teks = str(soal.get('teks') or '')
    daftar = ', '.join(re.findall(r'\d+/\d+', teks))
    return {
        'anak': (f"Pecahan dibandingkan dengan menyamakan penyebutnya dahulu, "
                 f"lalu membandingkan pembilangnya. Bila pembilangnya sama, "
                 f"penyebut yang lebih kecil justru berarti pecahannya lebih "
                 f"besar - sebab kuenya dipotong lebih sedikit, jadi tiap "
                 f"potong lebih besar. Yang dibandingkan: {daftar}."),
        'terapan': (f"Coba potong beberapa lembar kertas sama besar menurut "
                    f"penyebut tiap pecahan pada soal ini: {daftar}. Ambil "
                    f"bagian sebanyak pembilangnya, lalu susun potongan itu "
                    f"berjajar dari yang terkecil. Urutannya harus sama dengan "
                    f"jawabanmu di kertas."),
    }


def _pecahan_senilai(soal):
    p, q, f = soal.get('p'), soal.get('q'), soal.get('faktor')
    return {
        'anak': (f"Pecahan senilai adalah pecahan berbeda tulisan yang besarnya "
                 f"sama. Diperoleh dengan mengalikan pembilang DAN penyebut "
                 f"dengan bilangan yang sama. Mengalikan salah satunya saja "
                 f"akan mengubah nilainya. Di sini {p}/{q} dikalikan {f}."),
        'terapan': (f"Coba potong selembar kertas menjadi {q} bagian sama besar "
                    f"dan warnai {p} bagian. Lalu potong tiap bagian menjadi "
                    f"{f} bagian lagi. Hitung bagian berwarna dan seluruh "
                    f"bagian sekarang - luas warnanya tidak berubah."),
    }


def _pecahan_tambah(soal):
    try:
        kiri, _, kanan = PS._pecahan_dari_teks(soal)
    except Exception:
        kiri = kanan = ''
    return {
        'anak': (f"Menjumlahkan pecahan menuntut penyebutnya sama lebih dahulu, "
                 f"sebab potongannya harus sama besar agar dapat dijumlahkan. "
                 f"Sesudah penyebut sama, yang dijumlahkan hanya pembilangnya; "
                 f"penyebut tetap. Yang dihitung sekarang {kiri} ditambah "
                 f"{kanan}."),
        'terapan': (f"Coba ambil gelas takar di dapur. Tuang air setengah gelas, "
                    f"lalu tambahkan seperempat gelas. Tandai tinggi airnya, "
                    f"lalu hitung di kertas berapa bagian gelas seluruhnya. "
                    f"Hitunganmu harus cocok dengan tanda pada gelas."),
    }


def _pecahan_kurang(soal):
    try:
        kiri, _, kanan = PS._pecahan_dari_teks(soal)
    except Exception:
        kiri = kanan = ''
    return {
        'anak': (f"Mengurangi pecahan juga menuntut penyebut yang sama lebih "
                 f"dahulu. Sesudah sama, yang dikurangi hanya pembilangnya dan "
                 f"penyebutnya tetap. Yang dihitung sekarang {kiri} dikurangi "
                 f"{kanan}."),
        'terapan': (f"Coba potong roti atau buah menjadi beberapa bagian sama "
                    f"besar, lalu ambil sebagian. Tulis berapa bagian semula "
                    f"dan berapa yang diambil, lalu hitung sisanya di kertas. "
                    f"Cocokkan hitunganmu dengan sisa yang benar-benar ada."),
    }


# ── keluarga tugas: kelipatan dan faktor ────────────────────────────────────

def _kelipatan_sampai(soal):
    n, batas = soal.get('n'), soal.get('batas')
    teks = str(soal.get('teks') or '')
    return {
        'anak': (f"Kelipatan sebuah bilangan diperoleh dengan menambahkan "
                 f"bilangan itu berulang kali. Kelipatan {n} dimulai dari {n} "
                 f"sendiri, lalu bertambah {n} setiap langkah, sampai melewati "
                 f"batas {batas}. Bilangan itu sendiri selalu termasuk "
                 f"kelipatannya. Pada soal ini: {teks}"),
        'terapan': (f"Coba susun sendok di meja berkelompok, tiap kelompok {n} "
                    f"sendok. Catat jumlah seluruhnya setiap kali kamu menambah "
                    f"satu kelompok, sampai melewati {batas}. Deretan angka "
                    f"yang kamu catat itulah kelipatan {n}."),
    }


def _kelipatan_uji(soal):
    n, uji = soal.get('n'), soal.get('uji')
    return {
        'anak': (f"Sebuah bilangan disebut kelipatan {n} bila habis dibagi {n} "
                 f"tanpa sisa. Kelipatan selalu sama besar atau lebih besar "
                 f"daripada bilangan asalnya - berbeda dengan faktor, yang "
                 f"justru membagi habis dan tidak pernah lebih besar. Yang "
                 f"diuji sekarang {uji}."),
        'terapan': (f"Coba ambil {uji} butir kacang, lalu kelompokkan {n} butir "
                    f"sekaligus sampai habis. Bila tidak ada yang tersisa, {uji} "
                    f"memang kelipatan {n}. Bila tersisa, berarti bukan."),
    }


def _faktor(soal):
    n = soal.get('n')
    return {
        'anak': (f"Faktor sebuah bilangan adalah bilangan yang membaginya tanpa "
                 f"sisa. Mencarinya dengan mencoba 1, 2, 3, dan seterusnya; "
                 f"setiap kali habis, pembaginya dan hasilnya sama-sama faktor. "
                 f"Angka 1 dan bilangan itu sendiri selalu termasuk faktor "
                 f"{n}, dan keduanya sering terlupa."),
        'terapan': (f"Coba ambil {n} butir kacang dan susun menjadi persegi "
                    f"panjang di meja, serapat mungkin tanpa sisa. Catat berapa "
                    f"baris dan berapa per baris setiap kali berhasil. Semua "
                    f"angka yang kamu catat adalah faktor {n}."),
    }


def _faktor_uji(soal):
    n, uji = soal.get('n'), soal.get('uji')
    return {
        'anak': (f"Sebuah bilangan disebut faktor {n} bila membagi {n} tanpa "
                 f"sisa. Faktor tidak pernah lebih besar daripada bilangan yang "
                 f"dibaginya. Cara memeriksanya mencari pasangan: ada tidak "
                 f"bilangan bulat yang bila dikalikan {uji} hasilnya {n}."),
        'terapan': (f"Coba ambil {n} butir kacang dan bagikan rata ke {uji} "
                    f"wadah. Bila setiap wadah berisi sama banyak dan tidak ada "
                    f"sisa, {uji} memang faktor {n}. Bila ada sisa, berarti "
                    f"bukan."),
    }


# ── keluarga tugas: geometri dan pengukuran ─────────────────────────────────

def _luas_bangun(soal):
    teks = str(soal.get('teks') or '')
    bentuk = teks.split(':', 1)[0].strip().lower()
    segitiga = bentuk.startswith('segitiga')
    inti = ('Luas segitiga adalah setengah dari alas dikali tinggi. '
            'Pembagian dua itu sering terlupa. Tingginya harus tegak lurus '
            'pada alas, bukan sisi miringnya.'
            if segitiga else
            'Luas adalah banyak petak satuan yang menutupi bangun. Pada '
            'persegi panjang, luas diperoleh dengan mengalikan panjang dan '
            'lebar - yaitu banyak petak per baris dikali jumlah barisnya.')
    return {
        'anak': (f"{inti} Menjumlahkan sisi akan menghasilkan keliling, bukan "
                 f"luas. Ukuran yang dipakai sekarang: "
                 f"{teks.split(':', 1)[1].strip().rstrip('.') if ':' in teks else teks}."),
        'terapan': (f"Coba gambar bangun berukuran {teks.split(':', 1)[1].strip().rstrip('.') if ':' in teks else teks} "
                    f"pada kertas berpetak, satu petak mewakili satu sentimeter. "
                    f"Hitung petak yang tertutup, lalu bandingkan dengan hasil "
                    f"rumusmu. Keduanya harus sama."),
    }


def _ciri_bangun(soal):
    teks = str(soal.get('teks') or '')
    bangun = teks.replace('Gambar:', '').split('(')[0].strip()
    keterangan = teks.split('(', 1)[1].rstrip(')') if '(' in teks else teks
    return {
        'anak': (f"Bangun datar dikenali dari sisi dan sudutnya, bukan dari "
                 f"besar gambarnya. Yang diperiksa: ada berapa sisi, mana yang "
                 f"sama panjang, dan bagaimana sudutnya dibanding pojok kertas "
                 f"yang besarnya 90 derajat. Yang diamati sekarang {bangun}. "
                 f"Sisi yang tampak sama panjang belum tentu sama - angka "
                 f"ukurannya yang menentukan. Ukuran yang tercantum: "
                 f"{keterangan}."),
        'terapan': (f"Coba gambar {bangun} pada kertas sesuai ukuran "
                    f"{keterangan}, "
                    f"lalu cari satu benda di rumah yang bentuknya paling "
                    f"mendekati. Hitung sisi benda itu dan periksa sudutnya "
                    f"dengan pojok kertas. Sebutkan kepada orang tuamu apa yang "
                    f"sama dan apa yang berbeda dari gambarmu."),
    }


def _hari_minggu_sisa(soal):
    cocok = re.search(r'(\d+)\s*hari', str(soal.get('teks') or ''))
    n = cocok.group(1) if cocok else ''
    return {
        'anak': (f"Satu minggu selalu berisi tujuh hari. Karena itu sejumlah "
                 f"hari dapat dinyatakan sebagai beberapa minggu penuh beserta "
                 f"sisa harinya: bagi jumlah harinya dengan tujuh, hasil "
                 f"baginya jumlah minggu dan sisanya jumlah hari. Sisa itu "
                 f"selalu kurang dari tujuh. Yang dihitung sekarang {n} hari."),
        'terapan': (f"Coba lihat kalender di rumah dan pilih satu tanggal di "
                    f"bulan depan. Hitung berapa hari dari hari ini sampai "
                    f"tanggal itu, lalu nyatakan sebagai berapa minggu dan "
                    f"berapa hari. Periksa dengan menghitung kotak minggu pada "
                    f"kalender."),
    }


def _jaring_kubus(soal):
    return {
        'anak': (f"Jaring-jaring adalah bangun ruang yang dibuka dan "
                 f"direbahkan menjadi datar. Jaring kubus selalu terdiri atas "
                 f"enam persegi sama besar. Tetapi enam persegi saja belum "
                 f"cukup - susunannya harus memungkinkan semuanya terlipat "
                 f"tanpa ada sisi yang bertumpuk atau bagian yang kosong."),
        'terapan': (f"Coba jiplak jaring-jaring pada soal ini ke kertas, "
                    f"gunting, lalu lipat. Bila terbentuk kotak tertutup tanpa "
                    f"sisi bertumpuk, jaringnya memang sah. Bandingkan juga "
                    f"dengan kardus kecil di rumah yang kamu buka lipatannya."),
    }


def _tulis_rasio(soal):
    teks = str(soal.get('teks') or '')
    return {
        'anak': (f"Rasio membandingkan dua jumlah tanpa menyebut besarnya "
                 f"sendiri. Ditulis dengan titik dua, dan urutannya mengikuti "
                 f"urutan yang ditanyakan. Rasio terhadap keseluruhan memakai "
                 f"jumlah semuanya, bukan jumlah jenis yang lain. Yang "
                 f"dibandingkan sekarang: {teks}"),
        'terapan': (f"Coba susun benda di meja menurut keterangan soal ini: "
                    f"{teks} Tulis rasionya dengan titik dua, lalu tulis juga "
                    f"rasio terhadap keseluruhan. Minta orang tuamu memeriksa "
                    f"bahwa angka kedua pada rasio keseluruhan adalah jumlah "
                    f"semuanya."),
    }



# ── keluarga tugas: data, pola, waktu, desimal ─────────────────────────────

def _data_urut(soal):
    pas = list(zip(soal.get('kategori') or [], soal.get('jumlah') or []))
    rinci = ', '.join(f"{k} {v}" for k, v in pas) or 'data pada stimulus'
    return {
        'anak': (f"Mengurutkan data berarti menyusun nama kategorinya mengikuti "
                 f"besar nilainya, bukan mengurutkan angkanya saja. Bacalah "
                 f"nilai tiap kategori dahulu, lalu susun namanya. Data yang "
                 f"dihadapi sekarang: {rinci}."),
        'terapan': (f"Coba catat berapa kali tiap anggota keluargamu minum air "
                    f"hari ini, lalu urutkan namanya dari yang paling sedikit. "
                    f"Bandingkan caranya dengan mengurutkan data {rinci} pada "
                    f"soal ini. Minta orang tuamu memeriksa kedua urutanmu."),
    }


def _perkiraan_luas(soal):
    total = soal.get('total_grid')
    return {
        'anak': (f"Memperkirakan luas bidang tak beraturan dilakukan dengan "
                 f"menghitung petak yang penuh dahulu, lalu memasangkan "
                 f"petak-petak separuh menjadi petak utuh. Seluruh grid di sini "
                 f"{total} petak. Perkiraan yang dekat sudah benar - yang "
                 f"dilatih menaksir, bukan menghitung tepat."),
        'terapan': (f"Coba letakkan telapak tanganmu di atas kertas berpetak dan "
                    f"jiplak bentuknya. Hitung petak penuh, lalu pasangkan yang "
                    f"separuh. Bandingkan hasilmu dengan perkiraan orang tuamu "
                    f"pada jiplakan yang sama; selisih satu atau dua petak masih "
                    f"wajar."),
    }


def _pola_kali_lanjut(soal):
    deret = str(soal.get('teks') or '').split(':', 1)[-1].strip()
    return {
        'anak': (f"Pada pola perkalian, selisih antarsuku berubah-ubah; yang "
                 f"tetap adalah pengali atau pembaginya. Mencarinya dengan "
                 f"membagi suku yang besar dengan suku di sebelahnya. Barisan "
                 f"yang dihadapi sekarang: {deret}."),
        'terapan': (f"Coba ambil selembar kertas dan lipat menjadi dua, lalu dua "
                    f"lagi, berulang kali. Catat banyak bagian setiap kali "
                    f"melipat. Deretan angkamu adalah pola perkalian - "
                    f"bandingkan aturannya dengan barisan {deret} pada soal."),
    }


def _durasi_dua_jam(soal):
    waktu = re.findall(r'(\d{1,2})[.:](\d{2})', str(soal.get('teks') or ''))
    rinci = (f"pukul {waktu[0][0]}.{waktu[0][1]} sampai pukul {waktu[1][0]}.{waktu[1][1]}"
             if len(waktu) >= 2 else 'waktu mulai sampai selesai')
    return {
        'anak': (f"Lama suatu kegiatan dihitung dari selisih waktu mulai dan "
                 f"waktu selesai. Satu jam bernilai 60 menit, jadi bila menitnya "
                 f"tidak cukup untuk dikurangi, satu jam dipecah dahulu menjadi "
                 f"60 menit. Yang dihitung sekarang {rinci}."),
        'terapan': (f"Coba catat jam saat kamu mulai makan malam dan jam saat "
                    f"selesai. Hitung lamanya dalam menit, lalu hitung juga "
                    f"durasi {rinci} dari soal ini. Minta orang tuamu memeriksa "
                    f"keduanya dengan jam dinding."),
    }


def _jenis_sudut(soal):
    besar = soal.get('besar_sudut')
    return {
        'anak': (f"Sudut digolongkan menurut bukaannya, bukan panjang kakinya. "
                 f"Kurang dari 90 derajat disebut lancip, tepat 90 siku-siku, "
                 f"antara 90 dan 180 tumpul, dan tepat 180 lurus. Pojok kertas "
                 f"besarnya tepat 90 derajat, jadi berguna sebagai pembanding. "
                 f"Sudut pada soal ini {besar} derajat."),
        'terapan': (f"Coba cari lima sudut di rumah: pojok meja, bukaan pintu, "
                    f"jarum jam, dan lainnya. Bandingkan tiap sudut dengan pojok "
                    f"kertas, lalu sebutkan jenisnya. Cari juga satu sudut yang "
                    f"kira-kira sebesar {besar} derajat seperti pada soal."),
    }


def _total_belanja(soal):
    teks = str(soal.get('teks') or '')
    return {
        'anak': (f"Menghitung total belanja dilakukan dua langkah: kalikan harga "
                 f"tiap barang dengan banyaknya, baru jumlahkan seluruh "
                 f"hasilnya. Menjumlahkan harga satuan saja akan melupakan "
                 f"banyak barangnya. Belanja pada soal ini: {teks}"),
        'terapan': (f"Coba temani orang tuamu berbelanja atau lihat struk "
                    f"terakhir. Pilih tiga barang, kalikan harga dengan "
                    f"jumlahnya, lalu jumlahkan ketiganya. Hitung juga total "
                    f"belanja pada soal ini dengan cara yang sama, dan minta "
                    f"orang tuamu memeriksa keduanya."),
    }


def _konversi_bersisa(soal):
    cocok = re.search(r'(\d+)\s*(detik|menit|jam|hari)', str(soal.get('teks') or ''))
    n, asal = (cocok.group(1), cocok.group(2)) if cocok else ('', 'satuan')
    besar = {'detik': 'menit', 'menit': 'jam', 'hari': 'minggu'}.get(asal, 'satuan besar')
    faktor = {'detik': 60, 'menit': 60, 'hari': 7}.get(asal, 60)
    return {
        'anak': (f"Satuan kecil dapat dinyatakan sebagai satuan besar beserta "
                 f"sisanya. Satu {besar} berisi {faktor} {asal}, jadi bagi "
                 f"jumlahnya dengan {faktor}: hasil baginya jumlah {besar}, "
                 f"sisanya tetap dalam {asal}. Sisa selalu kurang dari "
                 f"{faktor}. Yang dihitung sekarang {n} {asal}."),
        'terapan': (f"Coba catat berapa {asal} kamu membantu pekerjaan rumah hari "
                    f"ini, lalu nyatakan sebagai {besar} dan sisa {asal}. "
                    f"Lakukan hal yang sama untuk {n} {asal} pada soal ini. "
                    f"Minta orang tuamu memeriksa bahwa sisanya kurang dari "
                    f"{faktor}."),
    }


def _pecahan_bagi(soal):
    try:
        kiri, _, kanan = PS._pecahan_dari_teks(soal)
    except Exception:
        kiri = kanan = ''
    return {
        'anak': (f"Membagi pecahan berarti membagi sesuatu menjadi beberapa "
                 f"bagian sama besar. Caranya mengalikan dengan kebalikan "
                 f"pembaginya - kebalikan diambil pada pembagi saja, bukan pada "
                 f"keduanya. Yang dihitung sekarang {kiri} dibagi {kanan}."),
        'terapan': (f"Coba ambil roti atau buah, potong sebanyak pembilang dan "
                    f"penyebut {kiri}, lalu bagi bagian itu rata kepada {kanan} "
                    f"orang. Hitung berapa bagian yang diterima satu orang, dan "
                    f"bandingkan dengan hitunganmu di kertas."),
    }


def _banding_unsur_bangun(soal):
    q = str(soal.get('pertanyaan') or '')
    unsur = ('titik sudut' if 'titik_sudut' in q else 'rusuk' if 'rusuk' in q
             else 'sudut' if 'sudut' in q else 'sisi')
    teks = str(soal.get('teks') or '')
    return {
        'anak': (f"Bangun dibandingkan dari unsurnya, bukan dari besar "
                 f"gambarnya. Yang dihitung sekarang jumlah {unsur}. Bangun "
                 f"melengkung seperti bola dan tabung bisa tidak punya {unsur} "
                 f"sama sekali - jumlahnya nol, dan itu tetap sah "
                 f"dibandingkan. {teks}"),
        'terapan': (f"Coba cari dua benda di rumah yang bentuknya seperti pada "
                    f"soal ini, lalu hitung {unsur} masing-masing sambil "
                    f"menyentuhnya satu per satu agar tidak terlewat. Sebutkan "
                    f"kepada orang tuamu mana yang lebih banyak dan berapa "
                    f"selisihnya."),
    }


def _rasio_banyak(soal):
    teks = str(soal.get('teks') or '')
    return {
        'anak': (f"Rasio memberi tahu perbandingan, bukan jumlah sebenarnya. "
                 f"Untuk mencari jumlah satu jenis: jumlahkan kedua angka rasio "
                 f"menjadi banyak bagian, bagi total dengan itu untuk memperoleh "
                 f"nilai satu bagian, lalu kalikan dengan angka rasio yang "
                 f"ditanyakan. Keterangan soal: {teks}"),
        'terapan': (f"Coba ambil kacang atau kelereng sebanyak total pada soal "
                    f"ini, lalu bagi ke dalam kotak sebanyak jumlah bagian "
                    f"rasionya, sama rata. Hitung isi kotak untuk jenis yang "
                    f"ditanyakan. Jumlahnya harus sama dengan hitunganmu di "
                    f"kertas."),
    }


# ── keluarga tugas: pola, garis bilangan, desimal, pengukuran ──────────────

def _pola_objek(soal):
    objek = soal.get('objek') or (soal.get('pola') or {}).get('objek') or 'objek'
    unit = soal.get('unit') or (soal.get('pola') or {}).get('unit') or ''
    return {
        'anak': (f"Pola adalah susunan yang mengulang aturan yang sama. Untuk "
                 f"menemukan aturannya, cari potongan terkecil yang muncul "
                 f"kembali - bukan menghitung seluruh objeknya. Pada susunan "
                 f"ini, setiap kelompok berisi {unit} {objek}, dan kelompok itu "
                 f"berulang persis sama."),
        'terapan': (f"Coba susun sendok atau kancing di meja menjadi beberapa "
                    f"kelompok, tiap kelompok berisi {unit} benda seperti pada "
                    f"soal. Minta orang tuamu menutup sebagian susunan, lalu "
                    f"tebak isi bagian yang tertutup. Jawabanmu benar bila "
                    f"aturannya tetap sama."),
    }


def _pola_bilangan(soal):
    teks = str(soal.get('teks') or '')
    step = soal.get('step')
    operasi = soal.get('operasi')
    arah = 'bertambah' if operasi == 'penj' else 'berkurang'
    return {
        'anak': (f"Pola bilangan mengikuti aturan yang sama di seluruh barisan. "
                 f"Untuk menemukannya, kurangkan dua suku berurutan dan periksa "
                 f"apakah selisihnya tetap pada pasangan berikutnya. Satu pasang "
                 f"saja belum cukup. Barisan ini {arah} {step} tiap langkah: "
                 f"{teks}"),
        'terapan': (f"Coba hitung uang tabunganmu, lalu bayangkan menambah atau "
                    f"mengurangi {step} setiap hari selama lima hari. Tulis "
                    f"deretan angkanya. Minta orang tuamu memeriksa bahwa "
                    f"selisih tiap langkah tetap {step}, sama seperti barisan "
                    f"pada soal."),
    }


def _garis_bilangan(soal):
    low, high = soal.get('low'), soal.get('high')
    return {
        'anak': (f"Garis bilangan menyusun bilangan berurutan dari kiri ke "
                 f"kanan. Satu langkah pada garis belum tentu bernilai satu - "
                 f"periksa dahulu berapa nilai satu skalanya. Garis pada soal "
                 f"ini membentang dari {_angka(low)} sampai {_angka(high)}."),
        'terapan': (f"Coba buat garis bilangan sendiri di kertas panjang, dari "
                    f"{_angka(low)} sampai {_angka(high)} seperti pada soal. "
                    f"Beri tanda berjarak sama dan tulis angkanya. Minta orang "
                    f"tuamu menyebut satu bilangan, lalu tunjuk letaknya."),
    }


def _perkiraan_kelompok(soal):
    acuan = soal.get('n_acuan')
    return {
        'anak': (f"Memperkirakan banyak benda dilakukan dengan memakai kelompok "
                 f"lain sebagai acuan, bukan menghitung satu per satu. Kelompok "
                 f"acuan di sini berisi {_angka(acuan)} benda. Bandingkan luas "
                 f"atau kerapatan kelompok yang ditanya terhadap acuan itu, "
                 f"lalu kalikan."),
        'terapan': (f"Coba hitung tepat {_angka(acuan)} butir beras dan taruh di "
                    f"satu wadah sebagai acuan. Ambil segenggam beras di wadah "
                    f"lain, lalu perkirakan jumlahnya dengan membandingkan. "
                    f"Hitung sesudahnya untuk melihat seberapa dekat "
                    f"perkiraanmu."),
    }


def _kelipatan_batas(soal):
    n, batas = soal.get('n'), soal.get('batas')
    return {
        'anak': (f"Benda dapat ditata habis dalam kelompok berisi {n} hanya bila "
                 f"jumlahnya kelipatan {n}. Jumlah yang bukan kelipatan akan "
                 f"menyisakan benda yang tidak cukup membentuk satu kelompok "
                 f"penuh. Batas pada soal ini {batas}."),
        'terapan': (f"Coba ambil beberapa kancing, lalu tata berkelompok {n} "
                    f"sampai tidak cukup lagi. Catat berapa yang tertata habis "
                    f"dan berapa yang tersisa. Ulangi dengan jumlah berbeda "
                    f"sampai kamu menemukan jumlah terbesar di bawah {batas} "
                    f"yang tidak bersisa."),
    }


def _pembagi_kelompok(soal):
    n = soal.get('n')
    return {
        'anak': (f"Membagi {n} benda sama rata hanya mungkin dengan bilangan "
                 f"yang membagi {n} tanpa sisa. Setiap pembagi itu memberi satu "
                 f"kemungkinan isi kelompok. Pembagian yang menyisakan benda "
                 f"tidak sah, sebab kelompoknya tidak lagi sama banyak."),
        'terapan': (f"Coba ambil {n} butir kacang, lalu bagi ke dalam 2 wadah, "
                    f"3 wadah, 4 wadah, dan seterusnya. Catat pembagian mana "
                    f"yang tidak bersisa. Semua angka yang kamu catat adalah "
                    f"kemungkinan jawabannya."),
    }


def _desimal_pecahan(soal):
    teks = str(soal.get('teks') or '')
    isi = teks.split(':', 1)[1].strip() if ':' in teks else teks
    return {
        'anak': (f"Pecahan berpenyebut 10 atau 100 dapat ditulis sebagai "
                 f"desimal. Penyebut 10 memberi satu angka di belakang koma, "
                 f"penyebut 100 memberi dua angka. Nol di depan pembilang tetap "
                 f"ditulis: 4 dari 100 menjadi 0,04 - bukan 0,4. Yang diubah "
                 f"sekarang {isi}."),
        'terapan': (f"Coba ambil kertas berpetak 10 kali 10, lalu warnai bagian "
                    f"sebanyak {isi}. Tulis bagian berwarna itu sebagai pecahan "
                    f"dan sebagai desimal. Minta orang tuamu memeriksa bahwa "
                    f"jumlah petak berwarna cocok dengan kedua tulisanmu."),
    }


def _garis_desimal(soal):
    desimal = soal.get('desimal')
    return {
        'anak': (f"Bilangan desimal juga punya tempatnya sendiri pada garis "
                 f"bilangan, di antara dua bilangan bulat. Periksa dahulu nilai "
                 f"satu langkah skalanya - pada garis desimal satu langkah bisa "
                 f"bernilai 0,01 atau 0,1, bukan selalu satu. Yang dicari "
                 f"letaknya sekarang {desimal}."),
        'terapan': (f"Coba gambar garis lurus di kertas, beri angka 0 di kiri dan "
                    f"1 di kanan, lalu bagi menjadi sepuluh bagian sama. Tandai "
                    f"letak {desimal} pada garis itu. Minta orang tuamu "
                    f"memeriksa dengan mengukur jaraknya memakai penggaris."),
    }


def _banding_kategori(soal):
    pas = list(zip(soal.get('kategori') or [], soal.get('jumlah') or []))
    rinci = ', '.join(f"{k} {v}" for k, v in pas) or 'data pada stimulus'
    return {
        'anak': (f"Membandingkan dua kategori pada data dilakukan dengan membaca "
                 f"nilai keduanya, lalu memakai simbol yang tepat. Bila kedua "
                 f"nilainya sama, simbolnya adalah sama dengan - bukan harus "
                 f"memilih salah satu yang lebih besar. Data sekarang: {rinci}."),
        'terapan': (f"Coba catat berapa lama tiap anggota keluargamu membaca hari "
                    f"ini. Pilih dua orang, lalu tulis perbandingannya dengan "
                    f"simbol. Lakukan juga untuk dua kategori pada data {rinci}. "
                    f"Minta orang tuamu memeriksa arah simbolmu."),
    }


def _sajikan_data(soal):
    pas = list(zip(soal.get('kategori') or [], soal.get('jumlah') or []))
    rinci = ', '.join(f"{k} {v}" for k, v in pas) or 'data pada stimulus'
    return {
        'anak': (f"Menyajikan data berarti memindahkannya ke bentuk yang mudah "
                 f"dibaca tanpa mengubah angkanya. Setiap kategori harus muncul "
                 f"beserta nilainya, dan tiap batang atau baris diberi label. "
                 f"Tanpa label, pembacanya tidak tahu angka itu milik siapa. "
                 f"Data yang disajikan: {rinci}."),
        'terapan': (f"Coba catat berapa gelas air diminum tiap anggota keluargamu "
                    f"hari ini, lalu buat diagram batangnya di kertas berpetak. "
                    f"Buat juga diagram untuk data {rinci} pada soal. Minta "
                    f"orang tuamu memeriksa bahwa tiap batang berlabel."),
    }


def _kesimpulan_data(soal):
    pas = list(zip(soal.get('kategori') or [], soal.get('jumlah') or []))
    rinci = ', '.join(f"{k} {v}" for k, v in pas) or 'data pada stimulus'
    return {
        'anak': (f"Kesimpulan dari data adalah satu kalimat tentang apa yang "
                 f"terlihat, disertai angka pendukungnya. Tanpa angka, "
                 f"kesimpulannya belum lengkap. Yang dapat dibandingkan: nilai "
                 f"tertinggi, terendah, atau yang sama. Data sekarang: {rinci}."),
        'terapan': (f"Coba catat cuaca selama satu minggu di rumahmu, lalu tulis "
                    f"satu kesimpulan beserta angkanya. Tulis juga satu "
                    f"kesimpulan dari data {rinci} pada soal. Minta orang tuamu "
                    f"memeriksa bahwa angkamu memang ada pada datanya."),
    }


def _susun_bangun(soal):
    keping = str(soal.get('teks') or '').split(':', 1)[-1].split('(')[0].strip()
    return {
        'anak': (f"Beberapa bangun datar dapat digabung menjadi bangun baru. "
                 f"Syaratnya seluruh keping terpakai, saling berimpit rapat "
                 f"tanpa celah dan tanpa tumpang tindih. Keping boleh diputar "
                 f"dan dibalik. Keping yang tersedia: {keping}."),
        'terapan': (f"Coba gunting kertas menjadi keping seperti pada soal: "
                    f"{keping}. Susun keping itu menjadi satu bangun tanpa "
                    f"celah. Gambar hasilnya, lalu minta orang tuamu memeriksa "
                    f"bahwa semua keping terpakai."),
    }


def _cara_ukur(soal):
    teks = str(soal.get('teks') or '')
    penggaris = 'penggaris' in teks
    alat = 'penggaris' if penggaris else 'timbangan'
    inti = ('ujung benda harus tepat di angka nol dan penggaris sejajar benda'
            if penggaris else
            'jarum harus menunjuk nol sebelum benda diletakkan, dan benda '
            'diletakkan utuh di tengah piringan')
    return {
        'anak': (f"Hasil pengukuran hanya benar bila caranya benar. Memakai "
                 f"{alat}, {inti}. Alat yang dipakai dengan cara keliru tetap "
                 f"menunjukkan angka, tetapi angkanya sudah salah sejak awal."),
        'terapan': (f"Coba ukur panjang pensilmu dengan {alat} yang ada di rumah, "
                    f"sekali dengan cara benar dan sekali dengan sengaja salah. "
                    f"Catat kedua angkanya, lalu tunjukkan kepada orang tuamu "
                    f"mengapa keduanya berbeda."),
    }


def _baca_ukur(soal):
    awal = soal.get('awal')
    berat = soal.get('berat')
    if berat is not None:
        return {
            'anak': (f"Membaca timbangan dimulai dari memeriksa nilai satu garis "
                     f"skalanya; satu garis jarang bernilai satu. Sesudah itu "
                     f"hitung dari nol sampai posisi jarum. Berat pada soal ini "
                     f"{berat} gram."),
            'terapan': (f"Coba timbang beberapa benda di rumah dengan timbangan "
                        f"dapur. Sebelum membaca, sebutkan dahulu berapa nilai "
                        f"satu garis skalanya. Cari satu benda yang beratnya "
                        f"mendekati {berat} gram seperti pada soal."),
        }
    return {
        'anak': (f"Panjang benda adalah jarak antara kedua ujungnya, bukan angka "
                 f"yang ditunjuk ujung kanannya. Bila benda tidak dimulai dari "
                 f"nol, panjangnya angka ujung dikurangi angka awal. Benda pada "
                 f"soal ini mulai di angka {awal}."),
        'terapan': (f"Coba ukur beberapa benda di rumah dengan penggaris, tetapi "
                    f"sengaja mulai dari angka {awal}, bukan nol. Hitung "
                    f"panjangnya dengan mengurangi. Ukur ulang dari nol untuk "
                    f"memastikan hasilnya sama."),
    }


def _konversi_panjang(soal):
    asal = soal.get('asal')
    naik = str(soal.get('arah', '')).startswith('m2')
    return {
        'anak': (f"Satu meter sama dengan 100 sentimeter. Dari satuan besar ke "
                 f"satuan kecil angkanya bertambah, jadi dikalikan; dari kecil "
                 f"ke besar angkanya mengecil, jadi dibagi. Bila hasilnya "
                 f"bergerak ke arah sebaliknya, berarti operasinya terbalik. "
                 f"Yang diubah sekarang {asal}."),
        'terapan': (f"Coba ukur tinggi badanmu dalam sentimeter, lalu ubah ke "
                    f"meter. Ukur juga panjang satu ruangan dalam meter dan ubah "
                    f"ke sentimeter. Minta orang tuamu memeriksa bahwa angka "
                    f"dalam sentimeter selalu lebih besar."),
    }


def _volume_kubus(soal):
    p_, l_, t_ = soal.get('panjang'), soal.get('lebar'), soal.get('tinggi')
    return {
        'anak': (f"Volume adalah banyak kubus satuan yang mengisi sebuah ruang. "
                 f"Menghitungnya dengan mengalikan panjang, lebar, dan tinggi. "
                 f"Kubus di bagian dalam tetap dihitung walau tidak terlihat "
                 f"pada gambar. Susunan pada soal ini {p_} kali {l_} kali {t_}."),
        'terapan': (f"Coba susun kotak korek api atau dadu menjadi balok "
                    f"berukuran {p_} kali {l_} kali {t_}. Hitung seluruhnya satu "
                    f"per satu, lalu bandingkan dengan hasil perkalianmu. "
                    f"Keduanya harus sama."),
    }


def _perkiraan_volume(soal):
    return {
        'anak': (f"Memperkirakan volume dilakukan dengan membayangkan satuan "
                 f"pembanding disusun mengisi benda itu. Hitung dahulu berapa "
                 f"yang muat pada satu lapis, lalu perkirakan jumlah lapisnya. "
                 f"Perkiraan yang dekat sudah benar."),
        'terapan': (f"Coba ambil gelas dan sendok makan di dapur. Perkirakan "
                    f"berapa sendok air yang memenuhi gelas itu, lalu buktikan "
                    f"dengan menuangnya satu per satu sambil menghitung. "
                    f"Bandingkan perkiraanmu dengan hasil sebenarnya."),
    }


def _sifat_operasi(soal):
    teks = str(soal.get('teks') or '')
    q = str(soal.get('pertanyaan') or '')
    nama = ('asosiatif' if 'asosiatif' in q else
            'distributif' if 'distributif' in q else 'komutatif')
    inti = {
        'komutatif': ('Sifat komutatif berarti menukar urutan bilangan tidak '
                      'mengubah hasilnya. Berlaku pada penjumlahan dan '
                      'perkalian, tetapi tidak pada pengurangan dan pembagian.'),
        'asosiatif': ('Sifat asosiatif berarti memindahkan tanda kurung tidak '
                      'mengubah hasilnya. Urutan bilangannya tetap sama; yang '
                      'berpindah hanya pengelompokannya.'),
        'distributif': ('Sifat distributif berarti pengali di luar kurung '
                        'dikenakan pada SETIAP suku di dalam kurung, lalu '
                        'hasilnya dijumlahkan.'),
    }[nama]
    return {
        'anak': f"{inti} Persamaan yang diperiksa sekarang: {teks}",
        'terapan': (f"Coba buktikan sifat {nama} dengan kancing di meja. Susun "
                    f"sesuai persamaan {teks}, hitung kedua ruas secara "
                    f"terpisah, lalu bandingkan. Bila hasilnya sama, sifat itu "
                    f"memang berlaku."),
    }


# ── keluarga tugas: pola kali, bentuk pecahan, rasio, data, peluang ───────

def _pola_kali(soal):
    teks = str(soal.get('teks') or '')
    return {
        'anak': (f"Pada pola perkalian, tiap suku diperoleh dengan mengali atau "
                 f"membagi dengan bilangan yang sama. Selisih antarsuku "
                 f"berubah-ubah, jadi menambah selisih yang sama akan keliru di "
                 f"sini. Untuk menemukan aturannya, bagi suku yang besar dengan "
                 f"suku di sebelahnya. Yang dihadapi: {teks}"),
        'terapan': (f"Coba mulai dari satu butir kacang, lalu gandakan terus "
                    f"menjadi dua, empat, delapan, dan seterusnya sampai meja "
                    f"penuh. Catat deretan angkanya. Bandingkan cara "
                    f"tumbuhnya dengan barisan pada soal ini."),
    }


def _bentuk_pecahan(soal):
    teks = str(soal.get('teks') or '')
    isi = teks.split(':', 1)[1].strip() if ':' in teks else teks
    q = str(soal.get('pertanyaan') or '')
    if 'campuran' in q and 'biasa' in q and q.find('campuran') < q.find('biasa'):
        inti = ('Pecahan campuran diubah menjadi pecahan biasa dengan '
                'mengalikan bilangan bulatnya dengan penyebut, lalu menambahkan '
                'pembilang. Bilangan bulat tidak boleh dijumlahkan langsung ke '
                'pembilang tanpa dikalikan penyebut dahulu.')
        tugas = ('potong beberapa buah utuh menjadi bagian sama besar, lalu '
                 'hitung seluruh potongannya')
    elif 'persen' in q:
        inti = ('Persen berarti per seratus. Pecahan diubah ke persen dengan '
                'menjadikannya berpenyebut 100; pembilangnya itulah angka '
                'persennya.')
        tugas = ('cari label diskon atau kadar gizi di kemasan, lalu ubah '
                 'angkanya menjadi pecahan berpenyebut 100')
    elif 'desimal' in q and 'pecahan' in q:
        inti = ('Bilangan desimal diubah ke pecahan dengan menulis angka di '
                'belakang koma sebagai pembilang, dengan penyebut 10, 100, atau '
                '1.000 mengikuti nama tempat angka terakhirnya, lalu '
                'disederhanakan.')
        tugas = ('ukur tinggi badanmu dalam meter, lalu ubah angka desimalnya '
                 'menjadi pecahan sederhana')
    else:
        inti = ('Pecahan biasa yang pembilangnya lebih besar daripada penyebut '
                'dapat ditulis sebagai pecahan campuran: bagi pembilang dengan '
                'penyebut, hasil baginya menjadi bilangan bulat dan sisanya '
                'menjadi pembilang baru. Penyebutnya tidak berubah.')
        tugas = ('ambil beberapa potong roti berukuran sama, lalu hitung '
                 'berapa roti utuh dan berapa sisa potongannya')
    return {
        'anak': f"{inti} Yang diubah sekarang {isi}.",
        'terapan': (f"Coba {tugas}. Tulis hasilnya dalam kedua bentuk, lalu "
                    f"kerjakan juga {isi} dari soal ini. Minta orang tuamu "
                    f"memeriksa bahwa kedua bentuknya bernilai sama."),
    }


def _urut_desimal(soal):
    teks = str(soal.get('teks') or '')
    isi = teks.split(':', 1)[1].strip() if ':' in teks else teks
    return {
        'anak': (f"Mengurutkan bilangan desimal dimulai dengan menyamakan "
                 f"banyaknya angka di belakang koma, dengan menambah nol. "
                 f"Sesudah itu bandingkan seperti bilangan biasa. Angka di "
                 f"belakang koma yang lebih banyak tidak berarti lebih besar: "
                 f"0,5 lebih besar daripada 0,30. Yang diurutkan: {isi}."),
        'terapan': (f"Coba timbang tiga benda di rumah dengan timbangan dapur "
                    f"yang menunjukkan angka desimal. Urutkan dari yang paling "
                    f"ringan. Urutkan juga {isi} dari soal ini, lalu minta orang "
                    f"tuamu memeriksa keduanya."),
    }


def _operasi_besar(soal):
    a, b = soal.get('a'), soal.get('b')
    kurang = 'kurang' in str(soal.get('pertanyaan') or '').lower()
    inti = ('Mengurangi bilangan besar dikerjakan kolom per kolom dari satuan. '
            'Bila satu kolom tidak cukup, pinjam satu dari kolom kiri, dan '
            'kolom itu berkurang satu. Nol yang dilewati berubah menjadi '
            'sembilan.'
            if kurang else
            'Menjumlahkan bilangan besar dikerjakan kolom per kolom dari '
            'satuan. Bila satu kolom hasilnya lebih dari sembilan, satu '
            'disimpan ke kolom di kirinya.')
    return {
        'anak': (f"{inti} Menulis bilangan bertingkat lurus menurut nilai tempat "
                 f"membuat tiap kolom mudah dikerjakan. Yang dihitung sekarang "
                 f"{_angka(a)} dan {_angka(b)}."),
        'terapan': (f"Coba catat harga dua barang mahal dari struk belanja di "
                    f"rumah, lalu hitung di kertas dengan cara bertingkat. "
                    f"Kerjakan juga {_angka(a)} dan {_angka(b)} dari soal ini. "
                    f"Minta orang tuamu memeriksa dengan kalkulator."),
    }


def _kpk_fpb(soal):
    bil = soal.get('bilangan') or []
    daftar = ' dan '.join(str(x) for x in bil)
    fpb = 'FPB' in str(soal.get('pertanyaan') or '')
    if fpb:
        inti = (f"FPB adalah pembagi bersama terbesar. Dicari dengan menulis "
                f"faktor tiap bilangan, lalu mengambil yang terbesar dan muncul "
                f"di semua daftar. Bila tidak ada pembagi bersama selain satu, "
                f"FPB-nya memang 1 - bukan berarti tidak ada.")
        tugas = (f"bagikan {daftar} butir kacang ke dalam wadah sebanyak-"
                 f"banyaknya sehingga tiap wadah berisi sama banyak untuk kedua "
                 f"jenis")
    else:
        inti = (f"KPK adalah kelipatan bersama terkecil. Dicari dengan menulis "
                f"kelipatan tiap bilangan berdampingan, lalu mengambil yang "
                f"terkecil dan muncul di semua daftar. Mengalikan semua "
                f"bilangannya belum tentu yang terkecil.")
        tugas = (f"bertepuk tangan setiap {daftar} hitungan bersama orang tuamu, "
                 f"lalu catat pada hitungan keberapa kalian bertepuk bersamaan "
                 f"untuk pertama kali")
    return {
        'anak': f"{inti} Bilangan pada soal ini {daftar}.",
        'terapan': (f"Coba {tugas}. Bandingkan hasilnya dengan hitunganmu di "
                    f"kertas untuk {daftar}. Keduanya harus sama."),
    }


def _rasio_lanjut(soal):
    teks = str(soal.get('teks') or '')
    q = str(soal.get('pertanyaan') or '')
    if 'makna' in q:
        inti = ('Rasio menyatakan perbandingan, bukan jumlah sebenarnya. Rasio '
                'yang sama tetap berlaku walau jumlah bendanya dilipatgandakan.')
    elif 'hilang' in q or 'pertama' in q:
        inti = ('Pada tabel rasio, hubungan antara kedua kolom tetap di setiap '
                'baris. Menambah selisih yang sama keliru di sini - yang tetap '
                'adalah perbandingannya, jadi kedua angka dikali bilangan yang '
                'sama.')
    else:
        inti = ('Laju satuan adalah nilai untuk satu satuan. Dicari dengan '
                'membagi nilai seluruhnya dengan banyak satuannya.')
    return {
        'anak': f"{inti} Keterangan pada soal ini: {teks}",
        'terapan': (f"Coba bandingkan dua kemasan di dapur dengan isi berbeda "
                    f"tetapi barang sama. Hitung harga per satuan masing-masing "
                    f"untuk melihat mana yang lebih hemat. Kerjakan juga "
                    f"keterangan soal ini dengan cara yang sama."),
    }


def _proporsi_hasil(soal):
    teks = str(soal.get('teks') or '')
    return {
        'anak': (f"Pada perbandingan senilai, bila satu hal bertambah maka "
                 f"hal lain bertambah menurut perbandingan yang sama. Cara "
                 f"termudah mencari nilai untuk satu satuan dahulu, lalu "
                 f"mengalikannya dengan jumlah yang ditanyakan. Keterangan "
                 f"soal: {teks}"),
        'terapan': (f"Coba lihat resep masakan di rumah dan catat takaran untuk "
                    f"jumlah orang tertentu. Hitung takarannya bila dibuat untuk "
                    f"dua kali lipat orang. Kerjakan juga keterangan pada soal "
                    f"ini, lalu minta orang tuamu memeriksa."),
    }


def _data_lanjut(soal):
    pas = list(zip(soal.get('kategori') or [], soal.get('jumlah') or []))
    rinci = ', '.join(f"{k} {v}" for k, v in pas) or 'data pada stimulus'
    q = str(soal.get('pertanyaan') or '')
    if 'rata-rata' in q:
        inti = ('Rata-rata diperoleh dengan menjumlahkan seluruh nilai lalu '
                'membaginya dengan banyaknya data. Pembaginya banyaknya data, '
                'bukan nilai terbesar.')
    elif 'terbesar' in q:
        inti = ('Mencari kategori dengan nilai terbesar berarti membandingkan '
                'seluruh nilai, lalu menyebut NAMA kategorinya - bukan '
                'angkanya.')
    else:
        inti = ('Temuan dari data adalah satu hal yang menonjol, disertai angka '
                'pendukungnya. Tanpa angka, temuannya belum lengkap.')
    return {
        'anak': f"{inti} Data sekarang: {rinci}.",
        'terapan': (f"Coba catat berapa menit tiap anggota keluargamu memakai "
                    f"telepon hari ini. Kerjakan pertanyaan yang sama pada "
                    f"catatanmu itu, lalu pada data {rinci} dari soal. Minta "
                    f"orang tuamu memeriksa keduanya."),
    }


def _peluang(soal):
    teks = str(soal.get('teks') or '')
    q = str(soal.get('pertanyaan') or '')
    if 'Urutkan' in q:
        inti = ('Skala kemungkinan tersusun tetap: tidak mungkin, kecil '
                'kemungkinannya, mungkin, besar kemungkinannya, pasti. '
                '"Mungkin" berada di tengah, bukan di ujung - ia berarti bisa '
                'terjadi dan bisa tidak.')
        tugas = ('tulis lima kejadian di rumah pada kertas terpisah, lalu susun '
                 'dari yang paling tidak mungkin sampai yang pasti terjadi')
    else:
        inti = ('Kemungkinan dinilai dari perbandingan bagian yang diminta '
                'terhadap seluruh isi, bukan dari jumlah yang kelihatan banyak. '
                'Makin besar bagiannya, makin besar kemungkinannya.')
        tugas = ('masukkan kancing dua warna ke dalam kantong dengan jumlah '
                 'seperti pada soal, lalu ambil satu tanpa melihat sebanyak '
                 'dua puluh kali dan catat warnanya')
    return {
        'anak': f"{inti} Keterangan soal: {teks}",
        'terapan': (f"Coba {tugas}. Bandingkan hasilnya dengan perkiraanmu. "
                    f"Warna yang lebih banyak di kantong seharusnya lebih sering "
                    f"terambil, walau tidak selalu."),
    }


def _panel_tampak(soal):
    from spatial_views import bidang_target
    p, l, t = (soal[k] for k in ('panjang_kubus', 'lebar_kubus', 'tinggi_kubus'))
    arah = soal['arah_tampak']
    w, h = bidang_target(soal)
    return {
        'anak': (f"Susunan kubus ini panjangnya {p}, kedalamannya {l}, dan "
                 f"tingginya {t} kubus. Tampak {arah} berarti melihat lurus "
                 "dari satu arah, bukan melihat miring seperti gambar 3D. "
                 "Panah Depan dan Samping menetapkan orientasinya. Dua ukuran "
                 "akan terlihat sebagai bidang datar; ukuran yang menjauh "
                 "dari pengamat tidak dijumlahkan. Cocokkan bidang itu dengan "
                 "petak pada setiap panel."),
        'terapan': (f"Coba rancang kotak penyimpanan kecil di kertas dengan "
                    f"panjang {p} cm, kedalaman {l} cm, dan tinggi {t} cm. "
                    f"Gunakan penggaris untuk menggambar tampak {arah} kotak "
                    "itu. Orang tua memeriksa bahwa gambar berupa persegi "
                    f"panjang {w} cm mendatar dan {h} cm tegak. Bandingkan "
                    "dengan panel yang kamu tentukan pada soal."),
    }


def _tampak_bangun(soal):
    return {
        'anak': (f"Sebuah bangun ruang terlihat berbeda dari arah berbeda. "
                 f"Tampak atas memperlihatkan bentuk alasnya, sedangkan tampak "
                 f"depan dan samping memperlihatkan tingginya dari dua arah. "
                 f"Yang digambar adalah bentuk datar yang terlihat, bukan "
                 f"bangun ruangnya lagi."),
        'terapan': (f"Coba letakkan sebuah kotak atau gelas di meja. Lihat dari "
                    f"atas, dari depan, dan dari samping, lalu gambar ketiga "
                    f"bentuk datar yang kamu lihat. Minta orang tuamu menebak "
                    f"benda apa itu hanya dari ketiga gambarmu."),
    }


def _peta_koordinat(soal):
    return {
        'anak': (f"Peta berpetak memakai huruf di tepi mendatar dan angka di "
                 f"tepi tegak. Letak sebuah tempat disebut dengan koordinat: "
                 f"huruf dahulu, baru angka. Menukar urutannya akan menunjuk "
                 f"petak yang berbeda."),
        'terapan': (f"Coba gambar denah kamarmu di kertas berpetak, beri huruf "
                    f"di tepi atas dan angka di tepi kiri. Tulis koordinat "
                    f"tempat tidur, lemari, dan pintu. Minta orang tuamu "
                    f"menyebut satu koordinat, lalu tunjuk benda di petak itu."),
    }


def _keliling(soal):
    teks = str(soal.get('teks') or '')
    gabungan = 'gabungan' in teks.lower()
    inti = ('Keliling bangun gabungan adalah panjang seluruh tepi luarnya. '
            'Garis sambungan di dalam tidak ikut dihitung, dan menjumlahkan '
            'keliling kedua bagian terpisah akan berlebih sebab sisi yang '
            'berimpit terhitung dua kali.'
            if gabungan else
            'Keliling adalah jumlah panjang seluruh sisi yang mengelilingi '
            'bangun. Mengalikan panjang dengan lebar menghasilkan luas, bukan '
            'keliling. Sisi yang tidak berlabel tetap ikut dihitung.')
    return {
        'anak': f"{inti} Ukuran pada soal ini: {teks}",
        'terapan': (f"Coba ukur keliling meja atau buku di rumah dengan "
                    f"penggaris, dengan mengukur tiap sisi lalu menjumlahkannya. "
                    f"Periksa dengan melingkarkan tali mengelilingi benda itu "
                    f"lalu mengukur panjang talinya. Kedua hasilnya harus "
                    f"mendekati sama."),
    }


def _waktu_konsep(soal):
    q = str(soal.get('pertanyaan') or '')
    if 'menanyakan waktu kejadian atau durasi' in q:
        inti = ('Pertanyaan tentang waktu ada dua macam. "Pukul berapa" '
                'menanyakan saat kejadian, jawabannya berupa pukul. "Berapa '
                'lama" menanyakan durasi, jawabannya berupa lamanya. Perhatikan '
                'kata tanyanya.')
        tugas = ('tulis lima pertanyaan tentang kegiatan keluargamu hari ini, '
                 'lalu kelompokkan mana yang menanyakan saat dan mana yang '
                 'menanyakan lama')
    else:
        inti = ('Jarum pendek pada jam menunjuk jam, jarum panjang menunjuk '
                'menit. Bagi jarum panjang, satu angka pada jam bernilai lima '
                'menit. Jarum pendek yang sudah melewati sebuah angka tetap '
                'dibaca angka sebelumnya.')
        tugas = ('baca jam dinding di rumah setiap satu jam sekali sepanjang '
                 'sore, dan catat waktunya')
    return {
        'anak': inti,
        'terapan': (f"Coba {tugas}. Minta orang tuamu memeriksa catatanmu, lalu "
                    f"bandingkan dengan jawabanmu pada soal ini."),
    }


# ── keluarga tugas penutup: sudut, jaring, bangun, kembalian ──────────────

def _sudut_lanjut(soal):
    teks = str(soal.get('teks') or '')
    q = str(soal.get('pertanyaan') or '')
    if 'ketiga' in q:
        inti = ('Jumlah ketiga sudut segitiga selalu 180 derajat, berapa pun '
                'bentuknya. Sudut yang belum diketahui dicari dengan '
                'mengurangkan 180 dengan jumlah dua sudut yang diketahui.')
        tugas = ('gunting segitiga dari kertas, sobek ketiga sudutnya, lalu '
                 'susun ketiganya berdampingan - ketiganya akan membentuk satu '
                 'garis lurus')
    elif 'keempat' in q:
        inti = ('Jumlah keempat sudut segiempat selalu 360 derajat. Angkanya '
                'dua kali lipat segitiga, sebab segiempat dapat dibagi menjadi '
                'dua segitiga.')
        tugas = ('gunting segiempat dari kertas, lalu potong menjadi dua '
                 'segitiga dengan satu garis dari sudut ke sudut')
    elif 'belum diketahui' in q:
        inti = ('Dua sudut berpelurus bersama-sama membentuk garis lurus, jadi '
                'jumlahnya selalu 180 derajat. Yang berjumlah 90 derajat '
                'disebut berpenyiku - keduanya sering tertukar.')
        tugas = ('buka pintu sedikit demi sedikit dan perhatikan dua sudut yang '
                 'terbentuk di kedua sisinya; keduanya selalu berjumlah sama')
    elif 'diukur' in q or 'busur' in q:
        inti = ('Busur derajat punya dua deret angka. Mulailah membaca dari '
                'deret yang bernilai nol pada salah satu kaki sudut; membaca '
                'deret yang salah akan memberi selisihnya terhadap 180.')
        tugas = ('ukur beberapa sudut di rumah dengan busur derajat, dan tiap '
                 'kali sebutkan dahulu deret angka mana yang kamu pakai')
    elif 'Gambarlah' in q or 'jenis' in q.lower():
        inti = ('Jenis sudut ditentukan bukaannya, bukan panjang kakinya. '
                'Kurang dari 90 derajat lancip, tepat 90 siku-siku, antara 90 '
                'dan 180 tumpul, tepat 180 lurus.')
        tugas = ('gambar keempat jenis sudut di kertas dengan panjang kaki yang '
                 'sengaja berbeda-beda, lalu periksa dengan pojok kertas')
    else:
        inti = ('Sudut dibandingkan dari bukaannya. Kaki yang digambar lebih '
                'panjang tidak membuat sudutnya lebih besar. Pojok kertas yang '
                'besarnya 90 derajat berguna sebagai pembanding.')
        tugas = ('bandingkan bukaan gunting, buku terbuka, dan pintu di rumah, '
                 'lalu urutkan dari yang paling sempit')
    return {
        'anak': f"{inti} Keterangan pada soal ini: {teks}",
        'terapan': (f"Coba {tugas}. Bandingkan temuanmu dengan jawabanmu pada "
                    f"soal ini, lalu minta orang tuamu memeriksa keduanya."),
    }


def _konversi_waktu_turun(soal):
    cocok = re.search(r'(\d+)\s*(\w+)\s*=\s*_+\s*(\w+)', str(soal.get('teks') or ''))
    n, asal, target = cocok.groups() if cocok else ('', 'satuan kecil', 'satuan besar')
    faktor = {'hari': 7, 'menit': 60, 'detik': 60, 'jam': 24}.get(asal, 60)
    return {
        'anak': (f"Satu {target} berisi {faktor} {asal}. Mengubah dari satuan "
                 f"kecil ke satuan besar membuat angkanya mengecil, jadi "
                 f"dibagi. Bila hasilnya justru membesar, berarti arah "
                 f"operasinya terbalik. Yang diubah sekarang {n} {asal}."),
        'terapan': (f"Coba catat lama tidurmu semalam dalam {asal}, lalu ubah "
                    f"menjadi {target}. Kerjakan juga {n} {asal} dari soal ini. "
                    f"Minta orang tuamu memeriksa bahwa angka dalam {target} "
                    f"selalu lebih kecil."),
    }


def _gambar_jaring(soal):
    bangun = str(soal.get('teks') or '').replace('Gambar', '').replace(
        'ditampilkan.', '').strip()
    return {
        'anak': (f"Jaring-jaring adalah bangun ruang yang dibuka dan "
                 f"direbahkan menjadi datar. Jumlah bidang pada jaring harus "
                 f"sama persis dengan jumlah sisi bangunnya - tidak boleh "
                 f"kurang atau lebih. Bangun yang dibuka sekarang {bangun}."),
        'terapan': (f"Coba ambil kemasan berbentuk {bangun} di rumah, misalnya "
                    f"kaleng atau kotak, lalu buka lipatannya sampai datar. "
                    f"Jiplak bentuknya di kertas, gunting, dan lipat kembali "
                    f"untuk memastikan terbentuk bangun semula."),
    }


def _unsur_bangun_datar(soal):
    teks = str(soal.get('teks') or '')
    q = str(soal.get('pertanyaan') or '')
    if 'lebih banyak' in q:
        inti = ('Bangun dibandingkan dari jumlah unsurnya, bukan dari besar '
                'gambarnya. Hitung satu per satu sambil menandai yang sudah '
                'dihitung agar tidak terlewat.')
    elif 'sudut' in q:
        inti = ('Jenis segitiga ditentukan oleh ketiga sudutnya, bukan satu '
                'sudut saja. Bandingkan tiap sudut dengan pojok kertas yang '
                'besarnya 90 derajat.')
    else:
        inti = ('Pada segi banyak, jumlah sudut selalu sama dengan jumlah '
                'sisinya. Menghitung dua kali pada titik awal akan membuat '
                'jumlahnya berlebih satu, jadi tandai titik mulainya.')
    return {
        'anak': f"{inti} Bangun pada soal ini: {teks}",
        'terapan': (f"Coba cari tiga benda berbentuk bangun datar di rumah, "
                    f"misalnya ubin, buku, dan tatakan gelas. Hitung sisi dan "
                    f"sudut tiap benda sambil menandai titik mulaimu. Sebutkan "
                    f"hasilnya kepada orang tuamu beserta alasannya."),
    }


def _kembalian(soal):
    teks = str(soal.get('teks') or '')
    return {
        'anak': (f"Uang kembalian adalah sisa uang sesudah belanja dibayar. "
                 f"Menghitungnya dua langkah: jumlahkan harga seluruh barang "
                 f"dahulu, baru kurangkan dari uang yang dibayarkan. Menjawab "
                 f"dengan total belanja adalah kekeliruan yang sering terjadi. "
                 f"Belanja pada soal ini: {teks}"),
        'terapan': (f"Coba bermain toko-tokoan dengan orang tuamu memakai uang "
                    f"mainan atau kertas bertulis angka. Beli dua barang, bayar "
                    f"dengan uang lebih besar, lalu hitung kembaliannya. "
                    f"Kerjakan juga belanja pada soal ini dengan cara yang sama."),
    }


def _garis_pembagi(soal):
    bangun = str(soal.get('teks') or '').replace('Gambar:', '').split('(')[0].strip()
    return {
        'anak': (f"Sebuah bangun datar dapat dibagi menjadi bangun yang lebih "
                 f"kecil dengan menarik garis lurus dari satu titik tepi ke "
                 f"titik tepi lain. Garis yang berhenti di tengah tidak membagi "
                 f"bangun. Seluruh bagian harus menutupi bangun semula tanpa "
                 f"celah. Bangun sekarang {bangun}."),
        'terapan': (f"Coba gunting {bangun} dari kertas, lalu potong dengan satu "
                    f"garis lurus. Sebutkan dua bangun apa yang terbentuk. "
                    f"Susun kembali potongannya untuk memastikan keduanya pas "
                    f"menutupi bangun semula."),
    }


def _kalender(soal):
    if soal.get('banyak_bulan'):
        teks = str(soal.get('teks') or '')
        pertanyaan = str(soal.get('pertanyaan') or '')
        return {
            'anak': ("Panjang bulan tidak sama: ada yang 31 hari, 30 hari, dan "
                     "Februari 28 hari. Karena itu lama beberapa bulan tidak "
                     "dapat ditaksir dengan mengalikan 30. Bacalah jumlah hari "
                     "tiap bulan pada tabel, lalu jumlahkan bulan-bulan yang "
                     f"termasuk rentangnya. Gunakan tabel dan rentang khusus "
                     f"soal ini: {teks} {pertanyaan}"),
            'terapan': ("Coba lihat kalender di rumah dan pilih tiga bulan "
                        "berurutan. Hitung jumlah harinya dari kalender itu, "
                        "lalu bandingkan dengan jawabanmu pada soal. Minta "
                        "orang tuamu memeriksa bahwa kamu memakai angka "
                        "sebenarnya, bukan 30 untuk semua bulan."),
        }
    nama = soal.get('bulan_mulai')
    return {
        'anak': (f"Durasi dalam hari dapat dinyatakan sebagai beberapa bulan "
                 f"penuh beserta sisa harinya. Karena panjang bulan "
                 f"berbeda-beda, hitungnya bulan demi bulan dari titik awal: "
                 f"kurangi panjang {nama}, lalu bulan berikutnya, sampai "
                 f"sisanya tidak cukup untuk satu bulan lagi."),
        'terapan': (f"Coba tandai tanggal hari ini di kalender rumah, lalu "
                    f"hitung maju sejumlah hari yang kamu pilih sendiri. "
                    f"Nyatakan hasilnya sebagai berapa bulan penuh dan berapa "
                    f"sisa hari. Periksa dengan menghitung kotak tanggal pada "
                    f"kalender."),
    }


_ISI = {
    '_slot_nama_tempat': _nama_tempat,
    '_slot_nilai_tempat': _nilai_tempat,
    '_slot_nama_bilangan': _nama_bilangan,
    '_slot_lambang_bilangan': _lambang_bilangan,
    '_slot_uraikan_nilai_tempat': _uraikan_nilai_tempat,
    '_slot_bilangan_terbentuk': _bilangan_terbentuk,
    '_slot_banding_simbol': _banding_simbol,
    '_slot_urut_bilangan': _urut_bilangan,
    '_slot_hasil_operasi': _hasil_operasi,
    '_slot_kotak_kosong': _kotak_kosong,
    '_slot_kalimat_perkalian': _kalimat_perkalian,
    '_slot_kalimat_pembagian': _kalimat_pembagian,
    '_slot_pecahan_kali': _pecahan_kali,
    '_slot_pecahan_tambah': _pecahan_tambah,
    '_slot_pecahan_kurang': _pecahan_kurang,
    '_slot_urut_pecahan': _urut_pecahan,
    '_slot_pecahan_senilai': _pecahan_senilai,
    '_slot_kelipatan_sampai': _kelipatan_sampai,
    '_slot_kelipatan_uji': _kelipatan_uji,
    '_slot_faktor': _faktor,
    '_slot_faktor_uji': _faktor_uji,
    '_slot_luas_bangun': _luas_bangun,
    '_slot_ciri_bangun': _ciri_bangun,
    '_slot_hari_minggu_sisa': _hari_minggu_sisa,
    '_slot_kalender': _kalender,
    '_slot_jaring_kubus': _jaring_kubus,
    '_slot_tulis_rasio': _tulis_rasio,
    '_slot_data_urut': _data_urut,
    '_slot_perkiraan_luas': _perkiraan_luas,
    '_slot_pola_kali_lanjut': _pola_kali_lanjut,
    '_slot_pola_kali_sebelum': _pola_kali_lanjut,
    '_slot_durasi_dari_dua_jam': _durasi_dua_jam,
    '_slot_jenis_sudut': _jenis_sudut,
    '_slot_total_belanja': _total_belanja,
    '_slot_konversi_bersisa': _konversi_bersisa,
    '_slot_pecahan_bagi': _pecahan_bagi,
    '_slot_banding_unsur_bangun': _banding_unsur_bangun,
    '_slot_unsur_bangun_ruang': _banding_unsur_bangun,
    '_slot_rasio_banyak': _rasio_banyak,
    '_slot_rasio_bagian': _rasio_banyak,
    '_slot_pola_aturan': _pola_objek,
    '_slot_pola_objek_baru': _pola_objek,
    '_slot_pola_lengkapi': _pola_objek,
    '_slot_pola_operasi': _pola_bilangan,
    '_slot_pola_barisan_baru': _pola_bilangan,
    '_slot_pola_suku_berikut': _pola_bilangan,
    '_slot_garis_bilangan_baca': _garis_bilangan,
    '_slot_garis_bilangan_tandai': _garis_bilangan,
    '_slot_perkiraan_kelompok': _perkiraan_kelompok,
    '_slot_kelipatan_batas': _kelipatan_batas,
    '_slot_pembagi_kelompok': _pembagi_kelompok,
    '_slot_pecahan_ke_desimal': _desimal_pecahan,
    '_slot_desimal_dari_gambar': _desimal_pecahan,
    '_slot_gambar_model_desimal': _desimal_pecahan,
    '_slot_garis_desimal_tepat': _garis_desimal,
    '_slot_garis_desimal_perkiraan': _garis_desimal,
    '_slot_banding_kategori_simbol': _banding_kategori,
    '_slot_sajikan_data': _sajikan_data,
    '_slot_kesimpulan_data': _kesimpulan_data,
    '_slot_susun_bangun': _susun_bangun,
    '_slot_urai_bangun': _susun_bangun,
    '_slot_cara_penggaris': _cara_ukur,
    '_slot_cara_timbangan': _cara_ukur,
    '_slot_panjang_penggaris': _baca_ukur,
    '_slot_baca_timbangan': _baca_ukur,
    '_slot_konversi_satuan': _konversi_panjang,
    '_slot_volume_kubus': _volume_kubus,
    '_slot_perkiraan_volume': _perkiraan_volume,
    '_slot_komutatif_uji': _sifat_operasi,
    '_slot_asosiatif_uji': _sifat_operasi,
    '_slot_distributif_uji': _sifat_operasi,
    '_slot_komutatif_tulis': _sifat_operasi,
    '_slot_asosiatif_tulis': _sifat_operasi,
    '_slot_distributif_tulis': _sifat_operasi,
    '_slot_pola_kali_aturan': _pola_kali,
    '_slot_pola_kali_buat': _pola_kali,
    '_slot_biasa_ke_campuran': _bentuk_pecahan,
    '_slot_campuran_ke_biasa': _bentuk_pecahan,
    '_slot_desimal_ke_pecahan': _bentuk_pecahan,
    '_slot_pecahan_ke_persen': _bentuk_pecahan,
    '_slot_ke_persen': _bentuk_pecahan,
    '_slot_persen_ke_desimal': _bentuk_pecahan,
    '_slot_urut_desimal': _urut_desimal,
    '_slot_tambah_besar': _operasi_besar,
    '_slot_kurang_besar': _operasi_besar,
    '_slot_kpk': _kpk_fpb,
    '_slot_fpb': _kpk_fpb,
    '_slot_makna_rasio': _rasio_lanjut,
    '_slot_tabel_rasio': _rasio_lanjut,
    '_slot_rasio_nilai_pertama': _rasio_lanjut,
    '_slot_laju_satuan': _rasio_lanjut,
    '_slot_proporsi_hasil': _proporsi_hasil,
    '_slot_data_terbesar': _data_lanjut,
    '_slot_data_rerata': _data_lanjut,
    '_slot_data_temuan': _data_lanjut,
    '_slot_total_data': _data_lanjut,
    '_slot_selisih_data': _data_lanjut,
    '_slot_kemungkinan_pilih': _peluang,
    '_slot_kemungkinan_urut': _peluang,
    '_slot_peluang_banding': _peluang,
    '_slot_tampak_bangun': _tampak_bangun,
    '_slot_panel_tampak': _panel_tampak,
    '_slot_tampak_spasial': _tampak_bangun,
    '_slot_tempat_di_koordinat': _peta_koordinat,
    '_slot_koordinat_peta': _peta_koordinat,
    '_slot_keliling_bangun': _keliling,
    '_slot_keliling_gabungan': _keliling,
    '_slot_waktu_atau_durasi': _waktu_konsep,
    '_slot_baca_jam': _waktu_konsep,
    '_slot_selisih_dua_jam': _waktu_konsep,
    '_slot_waktu_mulai': _waktu_konsep,
    '_slot_total_durasi': _waktu_konsep,
    '_slot_sudut_lebih_besar': _sudut_lanjut,
    '_slot_sudut_simbol': _sudut_lanjut,
    '_slot_gambar_sudut': _sudut_lanjut,
    '_slot_ukur_sudut': _sudut_lanjut,
    '_slot_posisi_busur': _sudut_lanjut,
    '_slot_sudut_ketiga': _sudut_lanjut,
    '_slot_sudut_keempat': _sudut_lanjut,
    '_slot_sudut_berpelurus': _sudut_lanjut,
    '_slot_ciri_sudut_bangun': _unsur_bangun_datar,
    '_slot_banding_sisi': _unsur_bangun_datar,
    '_slot_segi_banyak': _unsur_bangun_datar,
    '_slot_konversi_satuan_waktu': _konversi_waktu_turun,
    '_slot_gambar_jaring': _gambar_jaring,
    '_slot_kembalian': _kembalian,
    '_slot_garis_pembagi': _garis_pembagi,
}


def _isi_untuk(soal):
    fn = PS.slot_untuk(soal)
    if fn is None:
        return None
    pembuat = _ISI.get(fn.__name__)
    if pembuat is None:
        return None
    try:
        return pembuat(soal)
    except (KeyError, TypeError, ValueError, AttributeError):
        return None


def penjelasan_untuk(soal):
    """Teks `penjelasan_konsep` untuk soal PGT, atau None bila belum ditulis."""
    isi = _isi_untuk(soal)
    if not isi:
        return None
    teks = re.sub(r'\s+', ' ', str(soal.get('teks') or '')).strip()
    anak = re.sub(r'\s+', ' ', isi['anak']).strip()
    if teks and teks not in anak:
        anak += f" Gunakan informasi pada stimulus ini saat menerapkan konsep: {teks}."
    pertanyaan = re.sub(r'\s+', ' ', str(soal.get('pertanyaan') or '')).strip()
    if pertanyaan and pertanyaan not in anak:
        anak += f" Pertanyaan khusus yang dijawab dengan konsep ini: {pertanyaan}"
    return anak


def penerapan_untuk(soal):
    """Teks `penerapan_nyata` untuk soal PYN, atau None bila belum ditulis."""
    isi = _isi_untuk(soal)
    if not isi:
        return None
    teks = re.sub(r'\s+', ' ', str(soal.get('teks') or '')).strip()
    terapan = re.sub(r'\s+', ' ', isi['terapan']).strip()
    if teks and teks not in terapan:
        terapan += f" Gunakan data konkret dari soal ini: {teks}."
    jawaban = soal.get('jawaban')
    pilihan = soal.get('pilihan')
    if isinstance(pilihan, dict) and str(jawaban) in pilihan:
        jawaban = pilihan[str(jawaban)]
    elif isinstance(pilihan, list) and isinstance(jawaban, int) and 0 <= jawaban < len(pilihan):
        jawaban = pilihan[jawaban]
    if jawaban is not None:
        hasil = re.sub(r'\s+', ' ', str(jawaban)).strip()
        if hasil and hasil not in terapan:
            terapan += f" Hasil yang diharapkan untuk diperiksa: {hasil}."
    return terapan


def lensa_unik(soal, soal_type, field):
    """Tambahan penjelasan/tugas khusus untuk stimulus berulang dalam satu indikator.

    Variasinya memberi langkah belajar atau latihan nyata yang berbeda, bukan
    nomor soal. Dipanggil hanya bila indikator belum lolos B2/C2.
    """
    no = int(soal.get('no') or 1) - 1
    teks = str(soal.get('teks') or '').lower()
    q = str(soal.get('pertanyaan') or '').lower()

    if soal_type == 'c_clock_reading':
        anak = [
            'Mulai dari membedakan panjang kedua jarum sebelum membaca angkanya.',
            'Baca jarum panjang lebih dahulu, lalu lanjutkan ke jarum pendek.',
            'Gunakan tanda menit di sekeliling lingkaran, bukan perkiraan arah saja.',
            'Hitung lima menit untuk setiap jarak dari satu angka ke angka berikutnya.',
            'Periksa apakah jarum pendek sudah melewati angka jam atau masih di antaranya.',
            'Jangan membaca jarum pendek sebagai menit; panjang jarum menentukan tugasnya.',
            'Baca lingkaran searah putaran jarum, dimulai dari angka dua belas.',
            'Pisahkan pembacaan jam dan menit agar kedua nilai tidak tertukar.',
            'Cocokkan panjang jarum dengan fungsinya sebelum menamai waktunya.',
            'Setelah membaca menit, periksa kembali posisi jarum pendek untuk jamnya.',
        ]
        terapan = [
            'Di rumah, tunjukkan jarum pendek pada jam dinding lalu jelaskan tugasnya.',
            'Latih membaca jam dinding dengan menyebut menit lebih dahulu.',
            'Pilih jam di rumah dan hitung tanda menitnya mulai dari angka dua belas.',
            'Buat catatan lima menit untuk tiap jarak antarangka pada gambar jam.',
            'Amati kapan jarum pendek berada di antara dua angka dan jelaskan cara membacanya.',
            'Bandingkan jarum pendek dan panjang pada jam rumah; sebutkan fungsi masing-masing.',
            'Telusuri arah putaran jarum pada jam rumah dengan pensil sebagai penunjuk.',
            'Bacakan jam rumah dalam dua bagian: jam dahulu, lalu menit.',
            'Minta orang tua menunjuk satu jarum dan jelaskan apakah itu jarum jam atau menit.',
            'Periksa kembali bacaanmu dengan melihat kedua jarum secara terpisah.',
        ]
    elif soal_type == 'c_measure_angles':
        anak = [
            'Letakkan pusat busur tepat pada titik sudut sebelum membaca skala.',
            'Sejajarkan salah satu kaki sudut dengan garis dasar busur.',
            'Pilih deret angka yang dimulai dari nol pada kaki awal sudut.',
            'Perkirakan dahulu lancip atau tumpul untuk memilih skala yang masuk akal.',
            'Ikuti kaki sudut kedua sampai menyentuh salah satu deret angka.',
            'Periksa lagi titik pusat busur agar tidak bergeser dari titik sudut.',
            'Baca skala dari sisi nol yang sama dengan arah kaki awal.',
            'Jangan tertukar antara dua angka pada garis busur yang sama.',
            'Bandingkan bukaannya dengan siku-siku sebagai pemeriksaan perkiraan.',
            'Pastikan kaki awal tetap pada garis dasar sebelum menentukan bacaan.',
        ]
        terapan = [
            'Ukur sudut buku terbuka dan pastikan titik pusat busur tepat di engselnya.',
            'Letakkan busur pada sudut meja lalu sejajarkan satu sisinya dengan garis dasar.',
            'Pilih sudut pada buku dan tunjuk angka nol yang berada di kaki awal.',
            'Perkirakan sudut siku-siku pada pojok kertas sebelum memakai busur.',
            'Ukur sudut antara dua sisi kotak dan ikuti kaki kedua pada skala.',
            'Ulangi pengukuran dengan menjaga pusat busur tetap pada pojok sudut.',
            'Coba membaca skala dari sisi nol yang tepat pada sebuah sudut di rumah.',
            'Tandai kedua kaki sudut di kertas, lalu periksa deret angka yang digunakan.',
            'Bandingkan sudut buku dengan pojok kertas untuk memeriksa perkiraan bacaan.',
            'Minta orang tua memeriksa apakah garis dasar busur sejajar dengan salah satu kaki.',
        ]
    elif soal_type == 'c_grid_map':
        anak = [
            'Baca huruf pada sumbu mendatar dahulu, lalu angka pada sumbu tegak.',
            'Telusuri kolom dari huruf tepi sebelum bergerak ke baris bernomor.',
            'Koordinat menyebut kolom lebih dahulu; jangan membalik urutannya.',
            'Mulai dari tepi peta dan ikuti satu garis kolom serta satu garis baris.',
            'Pastikan huruf dan angka bertemu pada petak yang sama.',
            'Bedakan label kolom di bawah peta dari label baris di sampingnya.',
            'Tunjuk perpotongan garis, bukan garis tepi petak yang bersebelahan.',
            'Periksa urutan pasangan koordinat sebelum menentukan letak petak.',
            'Gunakan huruf untuk bergerak mendatar dan angka untuk bergerak tegak.',
            'Cocokkan kedua label tepi pada satu petak sebelum menyebut posisinya.',
        ]
        terapan = [
            'Gambar petak kecil di kertas dan beri huruf pada kolom serta angka pada baris.',
            'Tandai satu benda di rumah pada denah sederhana dengan huruf lalu angka.',
            'Buat kisi-kisi kamar dan baca posisi kolom sebelum baris.',
            'Letakkan dua benda di petak berbeda dan jelaskan cara menamai tiap petak.',
            'Tulis huruf kolom dan angka baris pada denah rumah buatanmu.',
            'Minta orang tua memilih petak pada kisi-kisi, lalu temukan perpotongannya.',
            'Buat peta sederhana meja belajar dengan label mendatar dan tegak.',
            'Pindahkan satu benda pada denah dan tulis koordinat barunya.',
            'Periksa koordinat benda di denah dengan menelusuri kolom lalu baris.',
            'Susun kisi-kisi di kertas dan jelaskan mengapa huruf ditulis lebih dahulu.',
        ]
    elif soal_type == 'b_measure_standard':
        jenis = str(soal.get('jenis_kesalahan') or '')
        penggaris = 'penggaris' in teks or 'panjang' in q or 'mengukur' in teks
        peta_salah = {'miring': 'penggaris tidak sejajar dengan benda',
                      'tidak_nol': 'ujung benda tidak dimulai dari angka nol',
                      'terbalik': 'skala dibaca dari arah yang keliru',
                      'melebihi': 'jarum melewati batas skala'}
        fokus = peta_salah.get(jenis, 'posisi alat ukur tidak tepat')
        if penggaris:
            anak = [
                'Cek titik awal, kesejajaran batang, lalu ujung benda.',
                'Pastikan garis ukur mengikuti panjang benda, bukan arahnya yang miring.',
                'Ujung benda harus berimpit dengan nol atau titik awal yang diketahui.',
                'Bandingkan posisi kedua ujung benda pada skala yang sama.',
                'Gunakan satuan pada garis skala dan baca kedua ujung dengan teliti.',
                'Jangan mengukur dari tepi penggaris jika tanda nol berada di tempat lain.',
                'Luruskan benda dan alat agar jarak yang dibaca tidak bertambah.',
                'Baca angka pada ujung akhir setelah menetapkan titik awalnya.',
                'Periksa apakah benda sejajar dan tidak melampaui ujung alat ukur.',
                'Ulangi pembacaan dari titik awal untuk mengecek hasil pengukuran.',
            ]
            terapan = [
                'Ukur pensil dari nol dengan penggaris, lalu ulangi dengan pita ukur.',
                'Letakkan penghapus sejajar penggaris dan baca kedua ujungnya.',
                'Ukur buku mulai dari tanda nol, bukan dari pinggir plastik penggaris.',
                'Bandingkan panjang dua benda setelah menyamakan titik awal pengukuran.',
                'Ukur pita dengan penggaris dan pastikan garisnya tidak miring.',
                'Coba ukur pensil dari angka selain nol lalu kurangi titik awalnya.',
                'Ukur paku dengan hati-hati dan pastikan ujungnya tidak melewati skala.',
                'Catat panjang benda dan satuannya setelah membaca ujung akhir.',
                'Minta orang tua memeriksa apakah penggaris sejajar dengan benda.',
                'Ulangi pengukuran benda yang sama dari titik awal yang benar.',
            ]
        else:
            anak = [
                'Pastikan jarum kembali ke nol sebelum benda diletakkan.',
                'Letakkan benda di tengah piringan agar timbangannya seimbang.',
                'Tunggu jarum berhenti sebelum membaca garis skala.',
                'Periksa satuan pada skala sebelum menyebut hasil timbangan.',
                'Benda harus ditimbang utuh, tidak tergantung di tepi piringan.',
                'Baca posisi jarum dari pusat skala dengan pandangan tegak.',
                'Perhatikan apakah beban berada tepat di tengah timbangan.',
                'Bandingkan posisi jarum terhadap garis angka terdekat.',
                'Nol adalah titik awal pembacaan berat, bukan angka hiasan.',
                'Ulangi pembacaan setelah memastikan timbangan berada di permukaan rata.',
            ]
            terapan = [
                'Timbang apel di tengah piringan dan tunggu jarum berhenti.',
                'Letakkan buku di timbangan dapur setelah memeriksa angka nol.',
                'Timbang tomat lalu baca satuan yang tercetak pada skala.',
                'Bandingkan berat dua buah setelah meletakkan masing-masing di tengah.',
                'Timbang batu kecil dan pastikan jarum tidak melewati batas skala.',
                'Ulangi penimbangan jeruk setelah mengosongkan piringan.',
                'Minta orang tua memeriksa apakah timbangan rata dan jarum stabil.',
                'Catat berat benda rumah tangga setelah membaca posisi jarum dengan teliti.',
                'Timbang buku dan benda lain satu per satu, bukan sekaligus.',
                'Periksa kembali titik nol sebelum menimbang benda berikutnya.',
            ]
        if field == 'penjelasan_konsep':
            return f"Periksa kemungkinan kesalahan berupa {fokus}; bandingkan dengan aturan ukur yang benar: {anak[no % 10]}"
        return terapan[no % 10]
    elif soal_type == 'b_number_sense' and soal.get('n_acuan') is not None:
        anak = [
            'Bandingkan kerapatan benda sebelum menyimpulkan perbandingan banyaknya.',
            'Gunakan kelompok acuan sebagai satu unit mental, lalu perkirakan berapa unit tampak.',
            'Lihat luas susunan dan jarak antarobjek, bukan banyaknya ruang kosong di tepi.',
            'Buat batas bawah dan atas dari perbandingan visual sebelum memperkirakan.',
            'Periksa apakah dua gambar memakai ukuran benda yang sama sebagai pembanding.',
            'Amati beberapa bagian kecil yang mewakili seluruh kelompok.',
            'Hindari menghitung satu per satu; cocokkan susunan dengan kelompok acuan.',
            'Tanyakan apakah kelompok sasaran kira-kira satu, dua, atau lebih kelompok acuan.',
            'Bandingkan baris dan kepadatan objek pada kedua susunan.',
            'Gunakan perbandingan ukuran kelompok, bukan angka acuan saja.',
        ]
        terapan = [
            'Pakai sekumpulan beras sebagai acuan lalu bandingkan dengan wadah kedua.',
            'Buat dua kelompok kancing dan perkirakan banyaknya dengan membandingkan kepadatan.',
            'Bandingkan dua susunan kacang dengan ukuran butir yang sama.',
            'Ambil kelompok pembanding di rumah lalu perkirakan kelompok lain tanpa menghitung satu-satu.',
            'Susun benda dalam baris dan gunakan satu kelompok sebagai ukuran acuan.',
            'Bandingkan luas dua susunan benda yang sama sebelum memperkirakan jumlah.',
            'Coba memperkirakan isi dua wadah dengan memakai satu wadah sebagai acuan.',
            'Periksa perkiraan dengan menghitung hanya satu bagian kecil dari kelompok.',
            'Gunakan benda seukuran untuk membandingkan rapat atau renggangnya dua kelompok.',
            'Ceritakan perkiraanmu dengan menyebut berapa kali kelompok acuan terlihat.',
        ]
        return anak[no % 10] if field == 'penjelasan_konsep' else terapan[no % 10]

    # Keluarga yang tersisa memakai strategi berbeda yang tetap terikat pada
    # data dan tindakan soal; bukan penanda nomor atau kalimat pengisi.
    umum = [
        'Tunjuk data yang dipakai, lalu jelaskan hubungan data itu dengan tugas.',
        'Susun informasi dari soal dalam urutan sebelum menerapkan langkah hitung.',
        'Periksa satuan atau label sebelum membandingkan dua nilai.',
        'Cek kembali hasil dengan cara kebalikan atau representasi lain.',
        'Pisahkan informasi yang diketahui dari hal yang diminta.',
        'Gunakan gambar atau benda untuk menjelaskan hubungan, bukan menebak.',
        'Pastikan setiap bagian data sudah dipakai tepat satu kali.',
        'Bandingkan hasil dengan perkiraan awal untuk menemukan kekeliruan.',
        'Jelaskan alasan memilih operasi sebelum menuliskan hasilnya.',
        'Ceritakan kembali langkahmu dengan menunjuk bagian stimulus yang mendukungnya.',
    ]
    return umum[no % 10]
