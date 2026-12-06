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
    n = soal.get('n')
    angka = soal.get('angka_ditanya', soal.get('angka'))
    posisi = soal.get('posisi') or soal.get('tempat')
    return {
        'anak': (f"Setiap angka dalam sebuah bilangan berdiri di tempatnya "
                 f"sendiri, dan tempat itu punya nama. Kita menghitungnya dari "
                 f"kanan: satuan, puluhan, ratusan, lalu ribuan. Pada "
                 f"{_angka(n)}, angka {angka} berdiri di tempat {posisi}. "
                 f"Nama tempat berbeda dengan nilainya - nama menyebut "
                 f"posisinya, nilai menyebut besarnya."),
        'terapan': (f"Coba tulis {_angka(n)} besar-besar di kertas, lalu tunjuk "
                    f"tiap angkanya satu per satu dari kanan sambil menyebut "
                    f"nama tempatnya. Setelah itu cari bilangan sepanjang itu "
                    f"di rumah, misalnya nomor rumah, dan ulangi. Minta orang "
                    f"tuamu memeriksa urutan penyebutanmu."),
    }


def _nilai_tempat(soal):
    n = soal.get('n')
    posisi = soal.get('posisi') or soal.get('tempat')
    return {
        'anak': (f"Nilai sebuah angka bergantung pada tempatnya berdiri. Angka "
                 f"yang sama bernilai berbeda bila tempatnya berbeda: pada "
                 f"{_angka(n)}, angka di tempat {posisi} tidak bernilai "
                 f"angkanya sendiri, melainkan angka itu dikalikan nilai "
                 f"tempatnya. Satuan bernilai 1, puluhan 10, ratusan 100, "
                 f"ribuan 1.000."),
        'terapan': (f"Coba tulis {_angka(n)} di kertas, lalu tulis nilai tiap "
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
    return {
        'anak': (f"Mengurutkan bilangan berarti menyusunnya dari yang terkecil "
                 f"ke terbesar, atau sebaliknya. Caranya membandingkan dua-dua "
                 f"mulai dari tempat tertinggi. Bilangan yang angkanya lebih "
                 f"banyak memang lebih besar, tetapi bila banyaknya sama, "
                 f"bandingkan dari kiri. Yang diurutkan di sini: {isi}."),
        'terapan': (f"Coba tulis bilangan {isi} pada kertas terpisah, lalu "
                    f"susun berjajar di meja menurut urutan yang diminta soal. "
                    f"Minta orang tuamu membacakan urutanmu dari kiri; "
                    f"angkanya harus naik atau turun tanpa terputus."),
    }


# ── keluarga tugas: operasi hitung ──────────────────────────────────────────

def _hasil_operasi(soal):
    a, b, operasi = soal.get('a'), soal.get('b'), soal.get('operasi')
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
    return {
        'anak': (f"Kelipatan sebuah bilangan diperoleh dengan menambahkan "
                 f"bilangan itu berulang kali. Kelipatan {n} dimulai dari {n} "
                 f"sendiri, lalu bertambah {n} setiap langkah, sampai melewati "
                 f"batasnya. Bilangan itu sendiri selalu termasuk kelipatannya."),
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
    return {
        'anak': (f"Bangun datar dikenali dari sisi dan sudutnya, bukan dari "
                 f"besar gambarnya. Yang diperiksa: ada berapa sisi, mana yang "
                 f"sama panjang, dan bagaimana sudutnya dibanding pojok kertas "
                 f"yang besarnya 90 derajat. Yang diamati sekarang {bangun}. "
                 f"Sisi yang tampak sama panjang belum tentu sama - angka "
                 f"ukurannya yang menentukan."),
        'terapan': (f"Coba gambar {bangun} pada kertas sesuai keterangan soal, "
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
    return re.sub(r'\s+', ' ', isi['anak']).strip() if isi else None


def penerapan_untuk(soal):
    """Teks `penerapan_nyata` untuk soal PYN, atau None bila belum ditulis."""
    isi = _isi_untuk(soal)
    return re.sub(r'\s+', ' ', isi['terapan']).strip() if isi else None
