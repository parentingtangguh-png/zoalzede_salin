"""
Generator soal untuk Bank Soal Zoalzede — Fase B dan C
Disalin dari generator Fase A dengan perbaikan arsitektur:
  - Gap 1: field hierarki (cp_id, tp_id, km_id, km_rumusan, indikator_rumusan)
            kini tersimpan di config.json dan disertakan di setiap soal.
  - 59 soal_type Fase B/C ditambahkan sebagai stub (tandai TODO).
  - Fase A space_* dan build_* dipertahankan sebagai referensi pola.

Mencegah duplikasi dengan mengalokasikan kombinasi parameter sekali saja untuk
seluruh bank soal: lihat alokasi_kombinasi() dan keluarga_isi().
"""
import json, random, hashlib, re
from pathlib import Path
from visual_spec import build_asset_prompts, build_image_prompt, build_visual_spec, image_prompt_hash

BASE_DIR = Path(__file__).parent.parent
SOAL_DIR = BASE_DIR / "soal"
GEN_DIR = Path(__file__).parent
CONFIG_PATH = GEN_DIR / "config.json"
REGISTRY_PATH = GEN_DIR / "registry.json"

JENIS_SOAL = ['DIA', 'PGT', 'PYN', 'CU']


import panduan_slot


class SoalTypeTidakTerdaftar(Exception):
    """Diangkat bila `soal_type` pada config tidak punya ruang parameter
    atau pembangun soal yang terdaftar.

    Sengaja berupa galat, bukan jalur cadangan yang mengisi. Generator yang
    mengisi sendiri kekosongan mengubah pekerjaan yang belum selesai menjadi
    pekerjaan yang tidak terlihat: itulah yang dulu menghasilkan 720 soal
    rangka tanpa satu pun peringatan. Pemakaian generator ini pada mata
    pelajaran atau fase lain menuntut kekeliruan konfigurasi tampak seketika.
    """


class KunciTidakTerterjemahkan(Exception):
    """Diangkat bila kunci jawaban tidak dapat diterjemahkan dari label pilihan
    menjadi teks sebelum pilihannya dibuang.

    Soal bermetode Orang tua tidak menampilkan pilihan, sehingga label `a`/`b`/`c`
    tidak lagi menunjuk apa pun. Bila penerjemahan dilewati, jawaban sebenarnya
    hilang dari bank soal: orang tua diberi tahu "jawabannya b" untuk soal
    terbuka tanpa pilihan, dan tidak ada tempat lain yang menyimpan jawaban itu.
    Galat ini menutup celah tersebut agar kegagalan tampak saat pembentukan,
    bukan menjadi 640 soal yang tak dapat dinilai.
    """


class DeskripsiGambarTidakTerdaftar(Exception):
    """Diangkat bila `soal_type` tidak punya `deskripsi_gambar` terdaftar.

    Sebelumnya ada cadangan generik berbunyi "Gambar stimulus untuk soal
    <soal_type>; lihat dokumen hierarki, Lampiran B, untuk detail." Cadangan itu
    mengisi 5.720 soal (82%) tanpa suara, sehingga prompt ke pembuat gambar
    identik untuk seluruh 40 soal satu indikator dan tidak memuat kekhususan
    soal apa pun. Dari situ lahir soal kembar dan penandaan angka yang ambigu.
    Sekarang kekosongan itu menjadi galat, seperti SoalTypeTidakTerdaftar.
    """


class TeksDidaktisTidakTerdaftar(Exception):
    """Diangkat bila `soal_type` tidak punya teks `penjelasan_konsep` (PGT)
    atau `penerapan_nyata` (PYN) yang terdaftar.

    Alasannya sama dengan `SoalTypeTidakTerdaftar`: galat, bukan jalur cadangan
    yang mengisi. Sebelumnya kedua fungsi penyusun teks punya cadangan generik,
    tetapi cadangan itu ditulis di dalam blok `if` terakhir sesudah `return`-nya
    sehingga tak pernah tercapai — fungsi jatuh ke ujung dan mengembalikan
    `None`. Akibatnya 600 soal tersimpan dengan field didaktis kosong tanpa satu
    pun peringatan. Cadangan generik itu juga kini dilarang dokumen induk, sebab
    teks yang berlaku sama bagi semua soal tidak memenuhi syarat keterikatan
    pada stimulus konkret (lihat TARGET_AKHIR.md butir B3, B4, C3, C4).
    """

# ── bilangan Indonesia ───────────────────────────────────────────────────────
_SATUAN = ["nol","satu","dua","tiga","empat","lima","enam","tujuh","delapan",
           "sembilan","sepuluh","sebelas","dua belas","tiga belas","empat belas",
           "lima belas","enam belas","tujuh belas","delapan belas","sembilan belas"]

def bilangan_ke_kata(n):
    if 0 <= n < 20:
        return _SATUAN[n]
    if n < 100:
        puluhan = n // 10
        satuan  = n % 10
        base = ("dua puluh","tiga puluh","empat puluh","lima puluh","enam puluh",
                "tujuh puluh","delapan puluh","sembilan puluh")[puluhan-2]
        return base if satuan == 0 else f"{base} {_SATUAN[satuan]}"
    return str(n)

# ── load / save ──────────────────────────────────────────────────────────────
_config  = None
_registry = None

def load_config():
    global _config
    if _config is None:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            _config = json.load(f)
    return _config

def load_registry():
    global _registry
    if _registry is None:
        if REGISTRY_PATH.exists():
            with open(REGISTRY_PATH, 'r', encoding='utf-8') as f:
                _registry = json.load(f)
        else:
            _registry = {}
    return _registry

def save_registry():
    load_registry()   # pastikan _registry bukan None
    # Diurutkan agar berkas tidak berubah hanya karena urutan iterasi himpunan.
    rapi = {k: sorted(_registry[k]) for k in sorted(_registry)}
    with open(REGISTRY_PATH, 'w', encoding='utf-8') as f:
        json.dump(rapi, f, ensure_ascii=False, indent=2)

# ── utility ──────────────────────────────────────────────────────────────────
def seed_base(ind_id):
    """Pangkal seed pengacak: jalur identitas TANPA awalan tingkat.

    Awalan tingkat (IDR-) sengaja dilepas agar isi soal tidak bergeser bila
    skema awalan id suatu saat diubah. Yang menentukan isi soal adalah jalur
    kompetensinya (mapel-fase-kelas-TP-KM-indikator), bukan awalan id-nya.
    """
    return ind_id.split('-', 1)[1] if '-' in ind_id else ind_id

def soal_id(ind_id, jenis, no):
    """Bentuk id soal dari id indikator.

    Setiap tingkat hierarki memakai awalannya sendiri: CP- (Capaian Pembelajaran),
    KM- (Kompetensi Mikro), IDR- (Indikator), SOA- (Soal). Karena itu awalan IDR-
    ditukar menjadi SOA- saat id soal dibentuk, bukan diwarisi apa adanya.
    """
    return f"{ind_id.replace('IDR-', 'SOA-', 1)}-{jenis}-{no:02d}"

def seeded_shuffle(lst, seed_str):
    seed = int(hashlib.md5(seed_str.encode()).hexdigest(), 16) % (2**32)
    rng  = random.Random(seed)
    out  = list(lst)
    rng.shuffle(out)
    return out

def get_pool(config, key):
    """Ambil list pool dari config global (key bisa string nama atau list)."""
    if isinstance(key, list):
        return key
    return config.get(key, [])

def make_pilihan_angka(benar, seed_str, n_max=None, n_min=0):
    """3 pilihan angka dengan posisi benar bervariasi.

    n_min=1 dipakai pada konteks pengukuran, karena panjang atau berat
    sebanyak nol satuan bukan pengecoh yang masuk akal.
    """
    if n_max is None:
        n_max = max(benar + 5, 20)
    # Nilai jawaban dapat melebihi batas tetap yang diberikan pemanggil
    # (misalnya konversi meter ke sentimeter). Tetap sediakan ruang untuk
    # dua pengecoh di sekitar jawaban agar kandidat tidak kosong.
    n_max = max(n_max, benar + 3)
    rng = random.Random(int(hashlib.md5(seed_str.encode()).hexdigest(), 16) % 2**32)
    # Buat 2 pengecoh berbeda dari benar
    batas_bawah = min(n_min, benar)      # jangan pernah menyingkirkan jawaban benar
    candidates = list(range(max(batas_bawah, benar-3), min(n_max+1, benar+4)))
    candidates = [c for c in candidates if c != benar]
    rng.shuffle(candidates)
    w1, w2 = candidates[0], candidates[1]
    choices = [benar, w1, w2]
    rng.shuffle(choices)
    labels   = ['a', 'b', 'c']
    pilihan  = {labels[i]: choices[i] for i in range(3)}
    jawaban  = labels[choices.index(benar)]
    return pilihan, jawaban

def make_pilihan_teks(benar_idx, options, seed_str):
    """3 pilihan teks, posisi benar bervariasi."""
    rng = random.Random(int(hashlib.md5(seed_str.encode()).hexdigest(), 16) % 2**32)
    choices = list(options)
    rng.shuffle(choices)
    labels  = ['a', 'b', 'c']
    pilihan = {labels[i]: choices[i] for i in range(len(choices))}
    jawaban = labels[choices.index(options[benar_idx])]
    return pilihan, jawaban


def angka_ke_kata(n):
    """Bilangan cacah 0–1.000.000 ke kata Indonesia."""
    if n == 0:
        return "nol"
    _ratus_pfx = ["", "seratus", "dua ratus", "tiga ratus", "empat ratus",
                  "lima ratus", "enam ratus", "tujuh ratus", "delapan ratus",
                  "sembilan ratus"]
    parts = []
    if n >= 1_000_000:
        juta = n // 1_000_000
        parts.append(("satu" if juta == 1 else angka_ke_kata(juta)) + " juta")
        n %= 1_000_000
    if n >= 1_000:
        ribu = n // 1_000
        pfx = "se" if ribu == 1 else angka_ke_kata(ribu) + " "
        parts.append(pfx + "ribu")
        n %= 1_000
    if n >= 100:
        parts.append(_ratus_pfx[n // 100])
        n %= 100
    if n > 0:
        parts.append(bilangan_ke_kata(n))
    return " ".join(p for p in parts if p)


_POSISI_EXP = {
    "satuan": 1, "puluhan": 10, "ratusan": 100, "ribuan": 1_000,
    "puluh ribuan": 10_000, "ratus ribuan": 100_000, "jutaan": 1_000_000,
}
_NAMA_TEMPAT_B = ["satuan", "puluhan", "ratusan", "ribuan"]
_NAMA_TEMPAT_C = ["satuan", "puluhan", "ratusan", "ribuan",
                  "puluh ribuan", "ratus ribuan", "jutaan"]


def _digit_at(n, posisi):
    exp = _POSISI_EXP.get(posisi, 1)
    return (n // exp) % 10


def _nilai_at(n, posisi):
    exp = _POSISI_EXP.get(posisi, 1)
    return _digit_at(n, posisi) * exp


def _fmt(n):
    """Format bilangan dengan titik sebagai pemisah ribuan (Indonesia)."""
    s = f"{n:,}".replace(",", ".")
    return s


def _pilihan_bilangan_dekat(n, seed_str, n_min, n_max, delta=500):
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed_str.encode()).hexdigest(), 16) % 2**32)
    cands = [c for c in range(max(n_min, n - delta), min(n_max + 1, n + delta + 1))
             if c != n]
    rng.shuffle(cands)
    if len(cands) < 2:
        cands = [n + 1 if n < n_max else n - 1,
                 n + 2 if n + 2 <= n_max else n - 2]
    return cands[:2]


def _make_pilihan_teks3(opsi, benar, seed_str):
    """Buat pilihan 3 opsi teks. opsi[0] harus = benar (index 0)."""
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed_str.encode()).hexdigest(), 16) % 2**32)
    choices = list(opsi[:3])
    rng.shuffle(choices)
    labels = ["a", "b", "c"]
    pilihan = {labels[i]: choices[i] for i in range(3)}
    jawaban = labels[choices.index(benar)]
    return pilihan, jawaban

# ── parameter space per soal_type ────────────────────────────────────────────

def space_kumpulan_benda(cfg, jenis_p, benda_pool):
    n_min, n_max = jenis_p['n_min'], jenis_p['n_max']
    return [(b, n) for b in benda_pool for n in range(n_min, n_max+1)]

def space_subitasi(cfg, jenis_p, benda_pool):
    n_min, n_max = jenis_p['n_min'], jenis_p['n_max']
    # (benda, n, susunan)
    # Susunan ikut menentukan soal. Mengenali banyaknya benda sekilas, tanpa
    # menghitung satu per satu, justru bergantung pada bagaimana benda itu
    # tertata: susunan dadu dikenali lebih cepat daripada sebaran acak. Satu
    # jumlah yang sama dengan susunan berbeda karena itu adalah soal berbeda.
    susunan = ['pola dadu', 'acak', 'sebaris']
    return [(b, n, s) for b in benda_pool for n in range(n_min, n_max+1) for s in susunan]

def space_perbandingan(cfg, jenis_p, benda_pool):
    combos = []
    sel_min = jenis_p.get('selisih_min', 0)
    sel_max = jenis_p.get('selisih_max', 10)
    n_min   = jenis_p.get('n_min', 1)
    n_max   = jenis_p.get('n_max', 10)
    for bl in benda_pool:
        for br in benda_pool:
            for nl in range(n_min, n_max+1):
                for nr in range(n_min, n_max+1):
                    if nl == nr and sel_min > 0:
                        continue
                    s = abs(nl - nr)
                    if s < sel_min or s > sel_max:
                        continue
                    combos.append((bl, nl, br, nr))
    return combos

# Media tempat lambang bilangan dituliskan. Bagian 3.7 aturan 3 menyebut
# "objek yang digunakan" sebagai variasi antarsoal yang sah, dan indikator
# B.3-KM01 Kelas 1 hanya mencakup bilangan sampai 20 — dua puluh satu lambang
# saja — sehingga tanpa sumbu kedua empat puluh soal yang berbeda tidak mungkin
# dibentuk tanpa melanggar aturan anti-duplikasi.
_MEDIA_LAMBANG = ['kartu angka', 'papan tulis', 'buku', 'stiker']

# Cara nama bilangan disampaikan kepada anak. Rumusan B.3-KM02 Kelas 1 menyebut
# nama bilangan "yang diberikan melalui sistem", tanpa membatasi caranya.
_SAJIAN_NAMA = ['balon kata', 'tertulis', 'dalam kalimat']

def space_angka_tunggal(cfg, jenis_p):
    return [(n, m) for n in range(jenis_p['n_min'], jenis_p['n_max']+1)
            for m in _MEDIA_LAMBANG]

def space_nama_bilangan(cfg, jenis_p):
    return [(n, s) for n in range(jenis_p['n_min'], jenis_p['n_max']+1)
            for s in _SAJIAN_NAMA]

def space_kumpulan_kartu(cfg, jenis_p, benda_pool):
    n_min, n_max = jenis_p['n_min'], jenis_p['n_max']
    return [(b, n) for b in benda_pool for n in range(n_min, n_max+1)]

def space_kartu_angka_tersebar(cfg, jenis_p):
    n_min  = jenis_p['n_min']
    n_max  = jenis_p['n_max']
    jumlah = jenis_p.get('jumlah_kartu', 5)
    # (angka_tengah, jumlah_kartu, nomor_pertanyaan)
    # Arah urutan dan posisi yang ditanyakan ikut masuk kombinasi, bukan diambil
    # dari nomor soal, karena rumusan B.2-KM01 menutup kedua arah: "dari bilangan
    # terkecil ke terbesar atau dari bilangan terbesar ke terkecil". Satu susunan
    # kartu yang sama dengan arah berbeda adalah soal yang berbeda, dan catatan
    # anti-duplikasi hanya dapat bekerja bila arahnya tercatat di kombinasi.
    n_tpl = len(_URUTAN_TEMPLATES) if jumlah >= 3 else 2
    return [(n, jumlah, t) for n in range(n_min, n_max+1) for t in range(n_tpl)]

def _bagian_bilangan(n, tipe):
    """Cara memecah n menjadi bagian-bagian yang digabungkan kembali.

    Dipakai indikator komposisi (B.2-KM02 Kelas 1), yang menanyakan bilangan
    hasil "penggabungan bagian-bagian bilangan". Bagian-bagian itu adalah
    informasi soal: 10 + 4 dan 7 + 7 menghasilkan bilangan yang sama tetapi
    merupakan dua soal yang berbeda, dengan tingkat kesulitan berbeda pula.
    """
    if tipe == 'puluhan_satuan':
        return [(10, n - 10)] if n > 10 else []
    if tipe == 'dua_bagian':
        return [(a, n - a) for a in range(2, n // 2 + 1) if a < 10 and n - a < 10]
    if tipe == 'tiga_bagian':
        return [(a, b, n - a - b)
                for a in range(1, n) for b in range(a, n)
                if a <= b <= n - a - b <= 9]
    hasil = []
    for t in ('puluhan_satuan', 'dua_bagian', 'tiga_bagian'):
        hasil.extend(_bagian_bilangan(n, t))
    return hasil

def space_nilai_tempat_blok(cfg, jenis_p):
    # (n, pertanyaan_tipe): 'nilai' atau 'puluhan' atau 'satuan'
    # tipe_only: list of allowed tipes — if set, restricts to those types only
    n_min, n_max = jenis_p['n_min'], jenis_p['n_max']
    tipe_only = jenis_p.get('tipe_only', None)

    bagian_tipe = jenis_p.get('bagian')
    if bagian_tipe:
        # Indikator komposisi: (n, tipe, sajian, bagian). Rumusan B.2-KM02
        # menyebut bagian-bagian itu "disajikan melalui gambar atau lambang
        # bilangan", jadi cara penyajiannya pun bagian dari soal.
        return [(n, 'nilai', sajian, bagian)
                for n in range(n_min, n_max+1)
                for bagian in _bagian_bilangan(n, bagian_tipe)
                for sajian in ('gambar', 'lambang')]

    combos = []
    for n in range(n_min, n_max+1):
        if tipe_only is None or 'nilai' in tipe_only:
            combos.append((n, 'nilai'))
        if tipe_only is None or 'satuan' in tipe_only:
            combos.append((n, 'satuan'))
        if n >= 10 and (tipe_only is None or 'puluhan' in tipe_only):
            combos.append((n, 'puluhan'))
    return combos

def space_number_bond(cfg, jenis_p):
    total_min = jenis_p['total_min']
    total_max = jenis_p['total_max']
    combos = []
    for total in range(total_min, total_max+1):
        for a in range(1, total):
            b = total - a
            if b >= 1 and a <= b:   # hindari (a,b) == (b,a)
                combos.append((total, a, b))
    return combos

def space_tabel_nilai_tempat(cfg, jenis_p):
    """(n, tipe, sajian)

    Rumusan B.2-KM04 Kelas 1 dan B.3-KM03 Kelas 2 memuat dua tugas berurutan:
    "mengidentifikasi angka pada tempat puluhan dan satuan", lalu "menentukan
    nilai yang diwakili setiap angka berdasarkan posisi tempatnya". Keduanya
    pertanyaan yang berbeda — angka di tempat puluhan pada 14 adalah 1,
    sedangkan nilai yang diwakilinya adalah 10 — jadi keduanya masuk sebagai
    tipe yang terpisah. Sajian mengikuti "melalui lambang bilangan atau gambar".
    """
    n_min, n_max = jenis_p['n_min'], jenis_p['n_max']
    combos = []
    for n in range(n_min, n_max+1):
        tipe = ['nilai', 'satuan']
        if n >= 10:
            tipe += ['puluhan', 'nilai_puluhan']
        if n % 10 != 0:
            tipe.append('nilai_satuan')
        for t in tipe:
            for sajian in ('lambang', 'gambar'):
                combos.append((n, t, sajian))
    return combos

def space_operasi(cfg, jenis_p, operasi):
    a_min    = jenis_p.get('a_min', 1)
    a_max    = jenis_p['a_max']
    b_min    = jenis_p.get('b_min', 1)
    b_max    = jenis_p['b_max']
    h_max    = jenis_p.get('hasil_max', 20)
    h_min    = jenis_p.get('hasil_min', 0)
    sisa_max = jenis_p.get('sisa_max', 20)
    combos   = []
    for a in range(a_min, a_max+1):
        for b in range(b_min, b_max+1):
            if operasi == 'penj':
                h = a + b
                if h <= h_max and h >= h_min:
                    combos.append((a, b, h))
            else:  # kur
                if a >= b:
                    h = a - b
                    if h >= 0 and h <= sisa_max:
                        combos.append((a, b, h))
    return combos

def space_dua_kumpulan(cfg, jenis_p, benda_pool, operasi):
    base = space_operasi(cfg, jenis_p, operasi)
    return [(bl, br, a, b, h)
            for bl in benda_pool
            for br in benda_pool
            for (a, b, h) in base
            if bl != br]

def space_kalimat_nb(cfg, jenis_p, operasi):
    return space_operasi(cfg, jenis_p, operasi)

def space_kumpulan_coret(cfg, jenis_p, benda_pool):
    return [(b, a, k, a-k)
            for b in benda_pool
            for a in range(jenis_p['a_min'], jenis_p['a_max']+1)
            for k in range(jenis_p['b_min'], min(jenis_p['b_max']+1, a))]

def space_teks_cerita(cfg, jenis_p, benda_pool, tokoh_pool, operasi):
    if operasi == 'campuran':
        base_penj = space_operasi(cfg, jenis_p, 'penj')
        base_kur  = space_operasi(cfg, jenis_p, 'kur')
        base = [('penj', a, b, h) for (a, b, h) in base_penj] + \
               [('kur',  a, b, h) for (a, b, h) in base_kur]
        return [(tokoh, benda, op, a, b, h)
                for tokoh in tokoh_pool
                for benda in benda_pool
                for (op, a, b, h) in base]
    base = space_operasi(cfg, jenis_p, operasi)
    return [(tokoh, benda, a, b, h)
            for tokoh in tokoh_pool
            for benda in benda_pool
            for (a, b, h) in base]

def space_teks_cerita_tulis(cfg, jenis_p, benda_pool, tokoh_pool, operasi):
    return space_teks_cerita(cfg, jenis_p, benda_pool, tokoh_pool, operasi)

def space_teks_cerita_nonrutin(cfg, jenis_p, benda_pool, tokoh_pool):
    """Masalah dua langkah: kuantitas bertambah, lalu sebagian diberikan."""
    awal = range(jenis_p['awal_min'], jenis_p['awal_max'] + 1)
    tambah = range(jenis_p['tambah_min'], jenis_p['tambah_max'] + 1)
    diberikan = range(jenis_p['diberikan_min'], jenis_p['diberikan_max'] + 1)
    batas = jenis_p.get('hasil_max', 20)
    combos = []
    for tokoh in tokoh_pool:
        for benda in benda_pool:
            for a in awal:
                for b in tambah:
                    for c in diberikan:
                        hasil = a + b - c
                        if 0 <= hasil <= batas:
                            combos.append((tokoh, benda, a, b, c, hasil))
    return combos

def space_kalimat_kotak(cfg, jenis_p, operasi):
    # posisi kotak: 'pertama' (__ op b = c) atau 'kedua' (a op __ = c)
    combos = []
    if operasi == 'penj':
        c_min = jenis_p.get('c_min', 2)
        c_max = jenis_p.get('c_max', 20)
        dk_max = jenis_p.get('diketahui_max', 15)
        for c in range(c_min, c_max+1):
            for b in range(1, min(c, dk_max+1)):
                a = c - b
                if a >= 1:
                    combos.append(('kedua', a, b, c))   # a + __ = c
                    combos.append(('pertama', a, b, c)) # __ + b = c
    else:  # kur: a - __ = c atau __ - b = c
        a_min = jenis_p.get('a_min', 2)
        a_max = jenis_p.get('a_max', 20)
        dk_max = jenis_p.get('diketahui_max', 15)
        for a in range(a_min, a_max+1):
            for b in range(1, min(a, dk_max+1)):
                c = a - b
                if c >= 0:
                    combos.append(('b', a, b, c))  # a - __ = c
                    combos.append(('a', a, b, c))  # __ - b = c
    return combos

# Letak bagian yang diarsir. Rumusan keluarga B.8 dan B.9 meminta anak
# "menunjukkan satu bagian" tertentu, jadi bagian mana yang diarsir termasuk
# informasi soal: setengah di sebelah kiri dan setengah di sebelah kanan adalah
# dua gambar berbeda yang harus dijawab sama.
_BAGIAN_DIARSIR = {
    2: ['kiri', 'kanan'],
    4: ['kiri atas', 'kanan atas', 'kiri bawah', 'kanan bawah'],
}

def space_pecahan_benda(cfg, jenis_p, benda_pool, pembagi):
    bentuk_list = jenis_p.get('bentuk', ['bulat'])
    p = jenis_p.get('pembagi', pembagi)
    if p == 'campuran_24':
        p_list = [2, 4]
    else:
        p_list = [p] if isinstance(p, int) else [pembagi]
    combos = []
    for pb in p_list:
        for b in benda_pool:
            for bentuk in bentuk_list:
                for bagian in _BAGIAN_DIARSIR.get(pb, ['kiri']):
                    # (benda, bentuk, pembagi, sama_besar, bagian_diarsir)
                    # sama_besar True = pembagian benar, False = tidak sama besar
                    combos.append((b, bentuk, pb, True, bagian))
                    combos.append((b, bentuk, pb, False, bagian))
    return combos

def space_pecahan_kumpulan(cfg, jenis_p, benda_pool, pembagi):
    n_values = jenis_p.get('n_values', [2, 4, 6, 8])
    p = jenis_p.get('pembagi', pembagi)
    if p == 'campuran_24':
        p_list = [2, 4]
    else:
        p_list = [p] if isinstance(p, int) else [pembagi]
    combos = []
    for pb in p_list:
        for n in n_values:
            if n % pb == 0:
                for b in benda_pool:
                    # (benda, n, pembagi, bagian_per_kelompok, sama_banyak)
                    combos.append((b, n, pb, n // pb, True))   # kelompok sama banyak → benar
                    combos.append((b, n, pb, n // pb, False))  # kelompok tidak sama → salah
    return combos

_ATRIBUT_POOL = {
    'warna':  ['merah', 'biru', 'kuning', 'hijau', 'ungu', 'oranye', 'putih', 'hitam'],
    'bentuk': ['bulat', 'kotak', 'segitiga', 'bintang', 'oval', 'berlian', 'hati', 'bulan sabit'],
    'ukuran': ['sangat besar', 'besar', 'sedang', 'kecil', 'sangat kecil'],
    'mixed':  ['merah', 'biru', 'bulat', 'kotak', 'besar', 'kecil', 'kuning', 'segitiga'],
}

# Jenis unsur penyusun pola — hanya dua, keduanya visual. Stimulus bank soal ini
# terbatas pada teks/kalimat dan gambar (lihat dokumen hierarki, Lampiran C bagian 7),
# sehingga unsur bunyi maupun gerakan tidak disediakan; rumusan KM dan indikator
# A.3 Kelas 2 kini berbunyi "gambar atau warna" tanpa frasa penutup terbuka.
# Jenis unsur menjadi sumbu kombinasi untuk Kelas 2, dan tetap satu nilai untuk
# Kelas 1 yang rumusannya hanya menyebut pola visual.
_UNSUR_POLA = {
    'warna':   ['merah', 'biru', 'kuning', 'hijau', 'ungu'],
    'gambar':  ['bintang', 'hati', 'bulan', 'awan', 'daun'],
}

def space_pola(cfg, jenis_p):
    """(unsur, panjang, ragam, jenis_unsur, tipe)

    Ragam membedakan pola berulang dari pola bertumbuh. Seluruh rumusan A.3 dan
    A.4 Kelas 2 menutup keduanya — "baik berupa pola berulang maupun pola visual
    bertumbuh sederhana" — sementara rumusan Kelas 1 hanya menyebut pola
    berulang, jadi Kelas 1 tidak diberi ragam bertumbuh.
    """
    tipe    = jenis_p.get('tipe_pola', 'AB')
    panjang = jenis_p.get('panjang', 6)

    # Indikator berbasis atribut menentukan sendiri kumpulan unsurnya;
    # indikator pola murni memakai jenis unsur yang ditentukan config.
    if 'atribut' in jenis_p:
        sumber = {jenis_p['atribut']: _ATRIBUT_POOL[jenis_p['atribut']][:5]}
    else:
        ju = jenis_p.get('unsur_jenis', 'warna')
        sumber = {u: _UNSUR_POLA[u] for u in ([ju] if isinstance(ju, str) else ju)}

    ragam = jenis_p.get('ragam', 'berulang')
    ragam_list = ['berulang', 'bertumbuh'] if ragam == 'mixed' else [ragam]
    tipe_list  = ['AB', 'ABC'] if tipe == 'mixed' else [tipe]

    combos = []
    for nama_unsur, pool in sumber.items():
        for t in tipe_list:
            if t == 'ABC':
                unsur_list = [(a, b, c) for a in pool for b in pool for c in pool
                              if len({a, b, c}) == 3]
            else:
                unsur_list = [(a, b) for a in pool for b in pool if a != b]
            for unsur in unsur_list:
                for r in ragam_list:
                    # Pada pola bertumbuh, yang menentukan deret adalah banyaknya
                    # unsur yang bergiliran, bukan tipe polanya: AB dan AABB
                    # menghasilkan deret yang sama. Tipe karena itu dinetralkan
                    # agar dua kombinasi yang berbeda tidak menjadi soal yang sama.
                    combos.append((unsur, panjang, r, nama_unsur,
                                   '-' if r == 'bertumbuh' else t))
    # Normalisasi di atas dapat menghasilkan kombinasi kembar; sisakan satu.
    unik, terlihat = [], set()
    for c in combos:
        if c not in terlihat:
            terlihat.add(c)
            unik.append(c)
    return unik

def _deret_pola(unsur, panjang, tipe, ragam):
    """Deret yang ditampilkan kepada anak.

    Pola berulang dikembalikan sebagai daftar unsur; pola bertumbuh sebagai
    daftar kelompok yang jumlah unsurnya bertambah satu demi satu.
    """
    if ragam == 'bertumbuh':
        n_kelompok = 3 if panjang <= 6 else 4
        return [[unsur[k % len(unsur)]] * (k + 1) for k in range(n_kelompok)]
    dasar = [unsur[0], unsur[0], unsur[1], unsur[1]] if tipe == 'AABB' else list(unsur)
    return [dasar[i % len(dasar)] for i in range(panjang)]

def _tulis_pola(deret, ragam):
    if ragam == 'bertumbuh':
        return ' | '.join(' '.join(k) for k in deret)
    return ','.join(deret)

def space_sortir(cfg, jenis_p):
    atribut = jenis_p.get('atribut', 'warna')
    # "mixed" means that different questions may sort by different attributes.
    # It must not mix dimensions inside one question (for example color, shape,
    # and size labels together), because a marked object can then belong to
    # more than one group. Store the selected dimension in each combination so
    # the JSON, visual prompt, and illustration all describe the same task.
    if atribut == 'mixed':
        atribut_list = ('warna', 'bentuk', 'ukuran')
    elif atribut in ('warna', 'bentuk', 'ukuran'):
        atribut_list = (atribut,)
    else:
        raise ValueError(f"atribut sortir tidak didukung: {atribut!r}")

    # Minimal tiga kelompok agar soal selalu punya tiga pilihan (a/b/c).
    jk = max(jenis_p.get('jumlah_kategori', 2), 3)
    from itertools import combinations
    benda_konteks = ['bola', 'blok', 'kartu', 'kancing', 'manik']
    combos = []
    for dimensi in atribut_list:
        pool = _ATRIBUT_POOL[dimensi]
        kategori = combinations(pool, min(jk, len(pool)))
        # A generic shape tile can take every shape label. Named objects such
        # as a ball cannot truthfully be square or triangular.
        benda_list = ['keping'] if dimensi == 'bentuk' else benda_konteks
        combos.extend((tuple(k), benda, dimensi)
                      for k in kategori for benda in benda_list)
    return combos

def space_neraca_seimbang(cfg, jenis_p):
    n_min, n_max = jenis_p['n_min'], jenis_p['n_max']
    # (n_kiri, n_kanan, seimbang): separuh kasus seimbang, separuh tidak
    combos = []
    for n in range(n_min, n_max + 1):
        combos.append((n, n, True))           # seimbang
        # tidak seimbang: sisi kanan berbeda (n+1 atau n-1)
        n_salah = n + 1 if n < n_max else n - 1
        combos.append((n, n_salah, False))
    return combos

def space_neraca_operasi(cfg, jenis_p, operasi):
    # (a, b, h, kanan, setara): setara=True → kanan==h; setara=False → kanan≠h
    base = space_operasi(cfg, jenis_p, operasi)
    combos = []
    for (a, b, h) in base:
        combos.append((a, b, h, h, True))                      # setara
        kanan_salah = h + 1 if h < jenis_p.get('hasil_max', 20) else h - 1
        combos.append((a, b, h, kanan_salah, False))            # tidak setara
    return combos

def space_bangun_datar(cfg, jenis_p):
    """(susunan_bangun, tata_letak, bangun_yang_ditanyakan)

    Bangun mana yang ditanyakan adalah bagian soal, bukan hiasan: satu grid
    yang sama dengan pertanyaan tentang bangun berbeda adalah soal berbeda.
    Sebelumnya bangun itu diundi dari nomor soal, sehingga lepas dari kendali
    catatan anti-duplikasi.
    """
    susunan = jenis_p.get('susunan', '2x2')
    jml = jenis_p.get('jumlah_bangun', 4)
    bangun = ['segitiga', 'persegi', 'persegi panjang', 'lingkaran']
    from itertools import permutations
    return [(p, susunan, ditanya)
            for p in permutations(bangun, min(jml, 4))
            for ditanya in p]

def space_benda_bangun(cfg, jenis_p):
    bangun = jenis_p.get('bangun', 'persegi')
    benda_map = {
        'persegi': ['ubin', 'kotak tisu', 'roti tawar', 'papan catur', 'bantal', 'cermin', 'stempel', 'kertas origami', 'kue kotak', 'lantai'],
        'persegi panjang': ['buku', 'pintu', 'penggaris', 'kartu nama', 'layar TV', 'bendera', 'amplop', 'kertas HVS', 'papan tulis', 'bantal sofa'],
        'lingkaran': ['roda', 'piring', 'koin', 'jam dinding', 'tutup botol', 'balon', 'gelang', 'pizza', 'stiker bundar', 'cermin bundar'],
        'segitiga': ['atap rumah', 'layar perahu', 'tanda jalan', 'pizza sepotong', 'topi ulang tahun', 'tanda peringatan', 'hiasan pohon natal', 'potongan semangka', 'nasi tumpeng', 'bendera segitiga']
    }
    benda = benda_map.get(bangun, ['benda'])
    return [(bangun, b) for b in benda]

# Ciri bangun datar yang boleh ditanyakan. Dua indikator memakai daftar yang
# berbeda karena rumusannya berbeda: Kelas 1 (G.1-KM03) menyebut "bentuk, jumlah
# atau karakteristik sisi, maupun jumlah atau karakteristik sudut"; Kelas 2
# (G.2-KM02) menyebut "bentuk batas, jumlah atau karakteristik sisi, jumlah titik
# sudut, atau hubungan panjang sisi". Daftar yang terpisah sekaligus membuat soal
# kedua indikator tidak mungkin bertabrakan meski bangunnya sama.
_CIRI_BANGUN = {
    'k1': ['bentuk', 'sisi', 'sudut'],
    'k2': ['batas', 'sisi', 'titik sudut', 'panjang sisi'],
}

# Bentuk bangun datar beserta jumlah sisinya dan hubungan panjang sisi yang
# dapat diamati anak. Dipakai untuk menyusun rubrik per ciri.
_SISI_BANGUN = {
    'segitiga':        (3, 'tiga sisi, panjangnya bergantung jenis segitiga'),
    'persegi':         (4, 'keempat sisinya sama panjang'),
    'persegi panjang': (4, 'sisi yang berhadapan sama panjang'),
    'lingkaran':       (0, 'tidak punya sisi lurus'),
    'jajar genjang':   (4, 'sisi yang berhadapan sama panjang dan sejajar'),
    'trapesium':       (4, 'hanya satu pasang sisi yang sejajar'),
    'layang-layang':   (4, 'dua pasang sisi berdampingan sama panjang'),
    'belah ketupat':   (4, 'keempat sisinya sama panjang'),
    'segi lima':       (5, 'kelima sisinya sama panjang bila beraturan'),
    'segi enam':       (6, 'keenam sisinya sama panjang bila beraturan'),
    'segi tujuh':      (7, 'ketujuh sisinya sama panjang bila beraturan'),
    'segi delapan':    (8, 'kedelapan sisinya sama panjang bila beraturan'),
}

_VARIAN_BANGUN = {
    'mixed': [
        ('segitiga', 'sama sisi'), ('segitiga', 'sama kaki'), ('segitiga', 'siku-siku'),
        ('persegi', 'kecil'), ('persegi', 'besar'), ('persegi', 'sedang'),
        ('persegi panjang', 'horizontal'), ('persegi panjang', 'vertikal'),
        ('lingkaran', 'kecil'), ('lingkaran', 'besar'),
    ],
    'segitiga': [('segitiga', v) for v in
        ['sama sisi', 'sama kaki', 'siku-siku', 'sembarang', 'lancip',
         'tumpul', 'kecil', 'besar', 'miring kiri', 'miring kanan']],
    'persegi': [('persegi', v) for v in
        ['kecil', 'sedang', 'besar', 'sangat kecil', 'sangat besar',
         'warna biru', 'warna merah', 'warna hijau', 'warna kuning', 'warna ungu']],
    'persegi panjang': [('persegi panjang', v) for v in
        ['horizontal lebar', 'horizontal sempit', 'vertikal tinggi', 'vertikal pendek',
         'hampir persegi', 'sangat lebar', 'sangat tinggi', 'kecil', 'sedang', 'besar']],
    # Kelas 2: empat bangun yang sudah dikenal, tetapi divariasikan pada warna,
    # ukuran, orientasi, dan proporsi seperti yang diminta rumusan G.2-KM02.
    'dasar_k2': [
        ('segitiga', 'miring'), ('segitiga', 'terbalik'),
        ('persegi', 'miring 45 derajat'), ('persegi', 'berwarna berbeda'),
        ('persegi panjang', 'miring'), ('persegi panjang', 'proporsi memanjang'),
        ('persegi panjang', 'proporsi hampir persegi'),
        ('lingkaran', 'proporsi normal'), ('lingkaran', 'berwarna berbeda'),
        ('lingkaran', 'sangat besar'),
    ],
    # Kelas 2: keluarga segiempat di luar persegi dan persegi panjang.
    'segiempat': [
        ('persegi', 'tegak'), ('persegi panjang', 'tegak'),
        ('jajar genjang', 'miring kanan'), ('jajar genjang', 'miring kiri'),
        ('jajar genjang', 'rendah'),
        ('trapesium', 'siku-siku'), ('trapesium', 'sama kaki'), ('trapesium', 'sembarang'),
        ('layang-layang', 'tinggi'), ('layang-layang', 'lebar'),
        ('belah ketupat', 'tegak'), ('belah ketupat', 'miring'),
    ],
    # Kelas 2: segi banyak sederhana.
    'segi_banyak': [
        ('segi lima', 'beraturan'), ('segi lima', 'tidak beraturan'), ('segi lima', 'tegak'),
        ('segi enam', 'beraturan'), ('segi enam', 'tidak beraturan'), ('segi enam', 'memanjang'),
        ('segi tujuh', 'beraturan'), ('segi tujuh', 'tidak beraturan'),
        ('segi delapan', 'beraturan'), ('segi delapan', 'tidak beraturan'),
    ],
    # Kelas 2: campuran seluruh keluarga, termasuk pembanding bangun lengkung.
    'mixed_k2': [
        ('segitiga', 'siku-siku terbalik'), ('segitiga', 'sembarang condong'),
        ('persegi', 'miring sedikit'), ('persegi panjang', 'proporsi lebar'),
        ('lingkaran', 'batas lengkung penuh'),
        ('jajar genjang', 'tegak lurus alas'), ('trapesium', 'terbalik'),
        ('belah ketupat', 'lebar'), ('segi lima', 'memanjang'), ('segi enam', 'tegak'),
    ],
}

def space_bangun_berlabel(cfg, jenis_p):
    """(nama_bangun, jumlah_sisi, varian, ciri_yang_ditanyakan)

    Ciri yang ditanyakan adalah bagian dari soal, bukan hiasan: rumusan kedua
    indikator menutup beberapa ciri sekaligus dan menyebut "sesuai dengan ciri
    yang ditanyakan", sehingga satu gambar yang sama dengan ciri berbeda adalah
    soal yang berbeda.
    """
    bangun = jenis_p.get('bangun', 'persegi')
    varian = _VARIAN_BANGUN.get(bangun, [(bangun, 'normal')])
    ciri_pool = _CIRI_BANGUN[jenis_p.get('ciri_set', 'k1')]
    return [(nama, _SISI_BANGUN.get(nama, (4, ''))[0], v, c)
            for (nama, v) in varian for c in ciri_pool]

def space_pengukuran(cfg, jenis_p, benda_pool, satuan_pool):
    n_values = jenis_p.get('n_satuan') or list(range(jenis_p['n_min'], jenis_p['n_max']+1))
    return [(b, s, n) for b in benda_pool for s in satuan_pool for n in n_values]

_SELISIH_MAG = {'jelas': [4, 5, 6], 'sedang': [2, 3], 'kecil': [1],
                'mixed': [1, 2, 3, 4, 5, 6]}

def _delta_selisih(jenis_p):
    """Beda ukuran yang dibolehkan, termasuk nol agar jawaban 'sama' terjangkau."""
    mag = _SELISIH_MAG.get(jenis_p.get('selisih', 'mixed'), _SELISIH_MAG['mixed'])
    return [0] + [d for m in mag for d in (m, -m)]

def space_pengukuran_cara(cfg, jenis_p, benda_pool, satuan_pool):
    """(benda, satuan, n, pasangan_pengecoh)

    Pasangan cara keliru yang dibandingkan ikut masuk kombinasi. Rumusan
    P.2-KM01 menguji *cara* mengukur, sehingga kekeliruan mana yang
    disandingkan dengan cara yang benar adalah isi soal — bukan hiasan yang
    boleh diundi dari nomor soal.
    """
    from itertools import combinations
    n_salah = sum(1 for _, sah in _CARA_UKUR if not sah)
    pasangan = list(combinations(range(n_salah), 2))
    return [(b, s, n, p)
            for (b, s, n) in space_pengukuran(cfg, jenis_p, benda_pool, satuan_pool)
            for p in pasangan]

def space_perbandingan_benda(cfg, jenis_p, benda_pool):
    """Dua benda dibandingkan langsung; selisih ukuran diatur jenis_params."""
    return [(b1, b2, base, delta)
            for i, b1 in enumerate(benda_pool)
            for j, b2 in enumerate(benda_pool) if i != j
            for base in (8, 10, 12)
            for delta in _delta_selisih(jenis_p)]

def space_neraca_miring(cfg, jenis_p, benda_pool):
    return [(b1, b2, base, delta)
            for i, b1 in enumerate(benda_pool)
            for j, b2 in enumerate(benda_pool) if i != j
            for base in (8, 10, 12)
            for delta in _delta_selisih(jenis_p)]

def space_dua_neraca(cfg, jenis_p, benda_pool):
    """Dua benda dibandingkan lewat satu acuan bersama; relasi diatur jenis_params."""
    relasi = jenis_p.get('relasi', 'mixed')
    combos = []
    for i, a in enumerate(benda_pool):
        for j, b in enumerate(benda_pool):
            for k, x in enumerate(benda_pool):
                if len({i, j, k}) != 3:
                    continue
                for wx in (5, 7):
                    for wa in range(wx - 3, wx + 4):
                        for wb in range(wx - 3, wx + 4):
                            if wa < 1 or wb < 1 or wa == wx or wb == wx:
                                continue
                            if relasi == 'A>B' and not wa > wb:
                                continue
                            if relasi == 'A<B' and not wa < wb:
                                continue
                            # kedua benda di sisi acuan yang sama: butuh penalaran transitif
                            if relasi == 'mixed_transitif' and (wa > wx) != (wb > wx):
                                continue
                            combos.append((a, b, x, wa, wb, wx))
    return combos

def space_pengukuran_acuan(cfg, jenis_p, benda_pool, satuan_pool):
    """Dua benda, masing-masing diukur dengan satuan acuan yang sama."""
    n_values = jenis_p.get('n_satuan') or list(range(jenis_p['n_min'], jenis_p['n_max'] + 1))
    return [(ba, bb, s, na, nb)
            for i, ba in enumerate(benda_pool)
            for j, bb in enumerate(benda_pool) if i != j
            for s in satuan_pool
            for na in n_values
            for nb in n_values]

def space_teks_pecahan(cfg, jenis_p, benda_pool, tokoh_pool, pembagi):
    n_total_list = jenis_p.get('n_total', [4, 8])
    return [(t, b, n, pembagi, n//pembagi)
            for t in tokoh_pool for b in benda_pool
            for n in n_total_list if n % pembagi == 0]

def space_perbandingan_angka(cfg, jenis_p):
    n_min    = jenis_p.get('n_min', 0)
    n_max    = jenis_p.get('n_max', 100)
    sel_min  = jenis_p.get('selisih_min', 0)
    # Always include a==b combos: indikator requires "lebih besar, lebih kecil, atau sama"
    combos = []
    for a in range(n_min, n_max+1):
        for b in range(n_min, n_max+1):
            if abs(a-b) >= sel_min or a == b:
                combos.append((a, b))
    return combos

def space_urutan_angka(cfg, jenis_p):
    """(angka_tersebar, arah)

    Angka disajikan dalam urutan yang sudah teracak, bukan tersusun rapi:
    rumusan B.10-KM02 meminta anak *mengurutkan*, dan baris spesifikasinya
    menyebut "kartu angka tersebar acak". Sajian yang sudah tersusun membuat
    separuh soal dapat dijawab dengan menyalin apa yang tampak di layar.

    Arah yang diminta ikut masuk kombinasi karena rumusannya menyebut
    "sesuai arah yang diminta": satu himpunan angka dengan arah berbeda
    adalah dua soal yang berbeda. Hanya dengan masuk kombinasi, arah itu
    dikendalikan catatan anti-duplikasi dan bukan diundi dari nomor soal.
    """
    n_min = jenis_p.get('n_min', 0)
    n_max = jenis_p.get('n_max', 100)
    jml   = jenis_p.get('jumlah', 5)
    sample = list(range(n_min, n_max + 1))
    if len(sample) < jml:
        return []
    rng = random.Random(42)      # tetap, agar ruang parameter deterministik
    combos, terlihat = [], set()
    for _ in range(600):
        pilih = rng.sample(sample, jml)
        if pilih == sorted(pilih) or pilih == sorted(pilih, reverse=True):
            continue                 # sajian tidak boleh sudah tersusun
        for arah in ('naik', 'turun'):
            c = (tuple(pilih), arah)
            if c not in terlihat:
                terlihat.add(c)
                combos.append(c)
    return combos

def space_kalimat_bersesuaian(cfg, jenis_p):
    a_max    = jenis_p.get('a_max', 15)
    b_max    = jenis_p.get('b_max', 9)
    h_max    = jenis_p.get('hasil_max', 20)
    combos = []
    for a in range(1, a_max+1):
        for b in range(1, b_max+1):
            h = a + b
            if h <= h_max:
                combos.append((a, b, h))
            if a >= b:
                combos.append((a, b, a-b))
    return combos

# ── pustaka Kelas 2: geometri ruang, data, posisi, dan waktu ─────────────────

_VARIAN = ['merah', 'biru', 'kuning', 'hijau', 'besar', 'kecil', 'sedang', 'polos']

# (bangun, sisi_datar, permukaan_lengkung, rusuk, titik_sudut, titik_puncak)
_CIRI_RUANG = {
    'kubus':   {'datar': 6, 'lengkung': 0, 'rusuk': 12, 'sudut': 8, 'puncak': 0,
                'bentuk_sisi': 'persegi'},
    'balok':   {'datar': 6, 'lengkung': 0, 'rusuk': 12, 'sudut': 8, 'puncak': 0,
                'bentuk_sisi': 'persegi panjang'},
    'kerucut': {'datar': 1, 'lengkung': 1, 'rusuk': 1,  'sudut': 0, 'puncak': 1,
                'bentuk_sisi': 'lingkaran'},
    'bola':    {'datar': 0, 'lengkung': 1, 'rusuk': 0,  'sudut': 0, 'puncak': 0,
                'bentuk_sisi': 'tidak ada'},
}

_BENDA_RUANG = {
    'kubus':   ['dadu', 'kubus rubik', 'kotak kado berbentuk kubus'],
    'balok':   ['kotak sepatu', 'batu bata', 'kotak pasta gigi', 'buku tebal'],
    'kerucut': ['topi ulang tahun', 'cone es krim', 'terompet kertas'],
    'bola':    ['bola sepak', 'kelereng', 'jeruk', 'bola basket'],
}

# kriteria pengelompokan bangun datar: (label, fungsi penyaring tak langsung lewat nama)
_KRITERIA_DATAR = [
    ('bersisi tiga',            ['segitiga']),
    ('bersisi empat',           ['persegi', 'persegi panjang', 'jajar genjang', 'trapesium']),
    ('tidak bersudut',          ['lingkaran']),
    ('bersisi lebih dari empat',['segi lima', 'segi enam']),
]

_KRITERIA_RUANG = [
    ('punya permukaan lengkung',  ['kerucut', 'bola']),
    ('semua permukaannya datar',  ['kubus', 'balok']),
    ('punya titik sudut',         ['kubus', 'balok']),
    ('tidak punya rusuk',         ['bola']),
]

# penguraian bangun datar: (bangun_awal, jumlah_bagian, bangun_hasil)
_BAGI_DATAR = [
    ('persegi panjang', 2, 'persegi'),
    ('persegi panjang', 2, 'segitiga'),
    ('persegi panjang', 2, 'persegi panjang'),
    ('persegi',         4, 'persegi'),
    ('persegi',         4, 'segitiga'),
    ('persegi',         2, 'segitiga'),
    ('persegi panjang', 3, 'persegi panjang'),
    ('segitiga',        2, 'segitiga'),
    ('trapesium',       2, 'segitiga'),
    ('trapesium',       3, 'segitiga'),
]

# penyusunan bangun datar: (bangun_komponen, jumlah, bangun_hasil)
_SUSUN_DATAR = [
    ('segitiga siku-siku', 2, 'persegi panjang'),
    ('persegi',            2, 'persegi panjang'),
    ('segitiga sama kaki', 2, 'persegi'),
    ('segitiga siku-siku', 4, 'persegi'),
    ('persegi',            4, 'persegi'),
    ('segitiga sama sisi', 3, 'trapesium'),
    ('trapesium',          2, 'persegi panjang'),
    ('segitiga siku-siku', 3, 'trapesium'),
    ('persegi',            3, 'persegi panjang'),
    ('segitiga sama kaki', 4, 'persegi'),
]

_BENDA_POSISI = ['meja', 'kursi', 'rak buku', 'pintu', 'jendela', 'lemari', 'tempat tidur']
# hanya benda beralas yang wajar dipakai untuk relasi di atas / di bawah
_BENDA_ALAS   = ['meja', 'kursi', 'rak buku', 'lemari', 'tempat tidur']
_BENDA_TARUH  = ['buku', 'tas', 'bola', 'topi', 'botol minum', 'kotak pensil', 'sepatu']

# durasi wajar dalam menit untuk aktivitas sehari-hari
_DURASI = {
    'mandi': 10, 'makan': 20, 'belajar': 45, 'bermain': 60, 'tidur': 480,
    'jalan kaki': 15, 'menggosok gigi': 3, 'menonton televisi': 30,
}

_KATEGORI_DATA = ['buah', 'hewan', 'alat tulis', 'mainan', 'kendaraan', 'bunga']

def _ambil(lst, n):
    """n unsur pertama, diulang bila pool lebih pendek."""
    return [lst[i % len(lst)] for i in range(n)]

# ── ruang parameter Kelas 2 ──────────────────────────────────────────────────

def space_pecahan_gambar_tulis(cfg, jenis_p, benda_pool):
    """(bentuk, pembagi, benda, sumber, wadah)

    Rumusan B.9-KM02 Kelas 2 menutup dua sumber dan dua wadah sekaligus:
    simbol dituliskan "berdasarkan nama pecahan yang diberikan atau
    representasi gambar", pada "satu benda utuh maupun ... suatu kumpulan
    benda". Keduanya menjadi sumbu kombinasi karena menentukan apa yang
    dilihat anak dan apa yang ditanyakan.
    """
    pb_cfg = jenis_p.get('pembagi', 2)
    pembagi = [2, 4] if pb_cfg == 'campuran_24' else [pb_cfg]
    bentuk  = jenis_p.get('bentuk', ['bulat'])
    return [(b, pb, bd, sumber, wadah)
            for b in bentuk for pb in pembagi for bd in benda_pool
            for sumber in ['nama', 'gambar']
            for wadah in ['benda utuh', 'kumpulan benda']]

def space_bangun_koleksi(cfg, jenis_p):
    jumlah = jenis_p.get('jumlah', 8)
    return [(kr, n, jumlah, v)
            for kr, _ in _KRITERIA_DATAR
            for n in range(1, min(5, jumlah))
            for v in _VARIAN[:3]]

def space_bangun_susun(cfg, jenis_p):
    target = jenis_p.get('bangun_target', 'persegi panjang')
    komp   = jenis_p.get('komponen', 2)
    pilih  = [t for t in _SUSUN_DATAR
              if (target == 'mixed' or t[2] == target) and (komp == 'mixed' or t[1] == komp)]
    if not pilih:
        pilih = list(_SUSUN_DATAR)
    return [(kb, n, hasil, v, o)
            for (kb, n, hasil) in pilih for v in _VARIAN for o in ('mendatar', 'tegak')]

def space_bangun_bagi(cfg, jenis_p):
    bangun = jenis_p.get('bangun', 'persegi panjang')
    bagi   = jenis_p.get('pembagian', 2)
    pilih  = [t for t in _BAGI_DATAR
              if (bangun == 'mixed' or t[0] == bangun) and (bagi == 'mixed' or t[1] == bagi)]
    if not pilih:
        pilih = list(_BAGI_DATAR)
    return [(ba, n, hasil, v, o)
            for (ba, n, hasil) in pilih for v in _VARIAN for o in ('mendatar', 'tegak')]

def space_bangun_ruang_grid(cfg, jenis_p, ruang_pool):
    jumlah  = jenis_p.get('jumlah', 4)
    susunan = jenis_p.get('susunan', '2x2')
    sus     = ['2x2', 'deret', 'acak'] if susunan == 'mixed' else [susunan]
    return [(b, pos, s, jumlah)
            for b in ruang_pool
            for pos in range(1, jumlah + 1)
            for s in sus]

def space_bangun_ruang_benda(cfg, jenis_p, ruang_pool):
    bangun = jenis_p.get('bangun', 'kubus')
    daftar = ruang_pool if bangun == 'mixed' else [bangun]
    return [(bd, b, v) for b in daftar for bd in _BENDA_RUANG[b] for v in _VARIAN[:4]]

def space_bangun_ruang_berlabel(cfg, jenis_p, ruang_pool):
    bangun = jenis_p.get('bangun', 'kubus')
    daftar = ruang_pool if bangun == 'mixed' else [bangun]
    aspek  = ['bentuk keseluruhan', 'permukaan', 'titik sudut dan rusuk']
    return [(b, a, v) for b in daftar for a in aspek for v in _VARIAN[:4]]

def space_bangun_ruang_ciri(cfg, jenis_p, ruang_pool):
    bangun = jenis_p.get('bangun', 'kubus')
    daftar = ruang_pool if bangun == 'mixed' else [bangun]
    unsur  = ['datar', 'lengkung', 'rusuk', 'sudut']
    return [(b, u, v) for b in daftar for u in unsur for v in _VARIAN[:4]]

def space_bangun_ruang_detail(cfg, jenis_p, ruang_pool):
    bangun = jenis_p.get('bangun', 'kubus')
    daftar = ruang_pool if bangun == 'mixed' else [bangun]
    unsur  = ['permukaan datar', 'permukaan lengkung', 'rusuk', 'titik sudut']
    return [(b, u, v) for b in daftar for u in unsur for v in _VARIAN[:4]]

def space_bangun_ruang_koleksi(cfg, jenis_p):
    jumlah = jenis_p.get('jumlah', 6)
    return [(kr, n, jumlah, v)
            for kr, _ in _KRITERIA_RUANG
            for n in range(1, min(5, jumlah))
            for v in _VARIAN[:3]]

def space_posisi_relatif(cfg, jenis_p):
    rel_cfg = jenis_p.get('relasi', ['di atas', 'di bawah'])
    relasi  = (['di atas', 'di bawah', 'di kiri', 'di kanan', 'di depan', 'di belakang']
               if rel_cfg == 'semua' else list(rel_cfg))
    jb = jenis_p.get('jumlah_benda', 3)
    return [(bt, ba, r, jb)
            for r in relasi
            for ba in (_BENDA_ALAS if r in ('di atas', 'di bawah') else _BENDA_POSISI)
            for bt in _BENDA_TARUH
            if bt != ba]

def space_denah_grid(cfg, jenis_p):
    ukuran = jenis_p.get('ukuran', '4x4')
    n      = 5 if ukuran.startswith('5') else 4
    lang   = jenis_p.get('langkah', 2)
    langkah = [2, 3, 4] if lang == 'mixed' else [lang]
    from itertools import product
    arah_pool = ['kanan', 'kiri', 'atas', 'bawah']
    balik = {'kanan': 'kiri', 'kiri': 'kanan', 'atas': 'bawah', 'bawah': 'atas'}
    geser = {'kanan': (1, 0), 'kiri': (-1, 0), 'atas': (0, -1), 'bawah': (0, 1)}
    combos = []
    for k in langkah:
        urutan = [u for u in product(arah_pool, repeat=k)
                  if all(balik[u[i]] != u[i+1] for i in range(k-1))]
        for kol in range(n):
            for bar in range(n):
                for urut in urutan:
                    c, r = kol, bar
                    sah = True
                    for a in urut:
                        dc, dr = geser[a]
                        c, r = c + dc, r + dr
                        if not (0 <= c < n and 0 <= r < n):
                            sah = False
                            break
                    # rute yang kembali ke titik awal tidak menguji apa pun
                    if sah and (c, r) != (kol, bar):
                        combos.append((n, kol, bar, urut))
    return combos

def space_durasi_aktivitas(cfg, jenis_p):
    aa = jenis_p.get('aktivitas_a', 'mandi')
    ab = jenis_p.get('aktivitas_b', 'makan')
    selisih = jenis_p.get('selisih', 'jelas')
    nama = list(_DURASI)
    pasang = ([(x, y) for x in nama for y in nama if x != y]
              if aa == 'mixed' or ab == 'mixed' else [(aa, ab)])
    sel = ['jelas', 'sedang', 'kecil'] if selisih == 'mixed' else [selisih]
    faktor = {'jelas': 3, 'sedang': 2, 'kecil': 1}
    combos = []
    for x, y in pasang:
        for s in sel:
            for geser_a in (0, 1, 2, 3):
                for geser_b in (0, 1, 2, 'sama'):
                    combos.append((x, y, s, geser_a, geser_b, faktor[s]))
    return combos

def space_turus_piktogram(cfg, jenis_p):
    nk   = jenis_p.get('kategori', 2)
    maks = jenis_p.get('maks_per_kategori', 5)
    from itertools import product
    kategori = tuple(_ambil(_KATEGORI_DATA, nk))
    return [(kategori, jml, mode)
            for jml in product(range(1, maks + 1), repeat=nk)
            for mode in ('turus', 'piktogram')]

# Dasar pengelompokan beserta kategori dan contoh anggotanya. Rumusan D.2-KM01
# membolehkan pengelompokan "berdasarkan atribut warna, ukuran, bentuk, sifat,
# atau kriteria lainnya yang relevan", sedangkan generator sebelumnya hanya
# pernah memakai jenis benda.
_DASAR_SORTIR = {
    'jenis benda': [('buah', 'apel'), ('hewan', 'kucing'), ('alat tulis', 'pensil'),
                    ('mainan', 'bola'), ('kendaraan', 'mobil'), ('bunga', 'melati')],
    'warna':       [('merah', 'bola merah'), ('biru', 'topi biru'),
                    ('kuning', 'payung kuning'), ('hijau', 'daun hijau'),
                    ('ungu', 'balon ungu')],
    'ukuran':      [('besar', 'kotak besar'), ('sedang', 'kotak sedang'),
                    ('kecil', 'kotak kecil'), ('sangat kecil', 'kancing kecil')],
    'bentuk':      [('bulat', 'koin'), ('kotak', 'dadu'),
                    ('segitiga', 'penggaris segitiga'), ('bintang', 'stiker bintang')],
}

def space_sortir_kategori(cfg, jenis_p):
    """(dasar, kategori, target, anggota, benda_per_kategori)"""
    nk  = max(jenis_p.get('kategori', 2), 3)
    bpk = jenis_p.get('benda_per_kategori', 3)
    combos = []
    for dasar, daftar in _DASAR_SORTIR.items():
        n = len(daftar)
        if nk > n:
            continue
        for mulai in range(n):
            pilih = [daftar[(mulai + i) % n] for i in range(nk)]
            kategori = tuple(k for k, _ in pilih)
            for target, anggota in pilih:
                combos.append((dasar, kategori, target, anggota, bpk))
    return combos

def space_data_tabel(cfg, jenis_p):
    nk   = jenis_p.get('kategori', 3)
    maks = jenis_p.get('maks', 5)
    from itertools import product
    kategori = tuple(_ambil(_KATEGORI_DATA, nk))
    return [(kategori, jml) for jml in product(range(1, maks + 1), repeat=nk)]

# ── soal builders ────────────────────────────────────────────────────────────

def build_kumpulan_benda(ind_id, jenis, no, combo):
    benda, n = combo
    kata_n = bilangan_ke_kata(n)
    pertanyaan = f"Ada berapa {benda} pada gambar?"
    panduan_tpl = {
        'DIA': ("Tampilkan gambar kepada anak. Amati cara anak membilang dan menunjuk "
                "benda, lalu catat responsnya untuk dinilai dengan rubrik."),
        'PGT': ("Tampilkan gambar. Perhatikan apakah proses membilang dilakukan satu per satu "
                "tanpa ada benda yang terlewat atau dihitung dua kali."),
        'PYN': ("Tampilkan gambar. Amati strategi yang digunakan anak saat membilang, "
                "termasuk apakah ia menghitung lanjut atau mulai dari satu."),
        'CU':  ("Tampilkan gambar. Amati proses membilang; jika anak memerlukan bantuan, "
                "arahkan perhatian pada setiap benda tanpa menyebutkan jumlahnya.")
    }
    rubrik = [
        f"Anak menyebut angka {n} ({kata_n}) dengan benar",
        f"Anak menghitung {benda} satu per satu tanpa melewatkan atau mengulang"
    ]
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda": benda,
        "n": n,
        "pertanyaan": pertanyaan,
        "panduan": panduan_tpl[jenis],
        "rubrik": rubrik
    }

def build_subitasi(ind_id, jenis, no, combo, global_cfg):
    benda, n, susunan = combo
    if susunan == 'pola dadu':
        pola_nama = global_cfg.get('pola_dadu', {}).get(str(n), 'acak')
    elif susunan == 'sebaris':
        pola_nama = 'sebaris'
    else:
        pola_nama = 'acak'
    pertanyaan = f"Ada berapa {benda} yang kamu lihat?"
    # n_min=1: gambarnya memuat benda yang terlihat, jadi "nol" bukan pengecoh
    # yang masuk akal bagi anak.
    pilihan, jawaban = make_pilihan_angka(
        n, f"{seed_base(ind_id)}:{jenis}:{n}:{benda}:{susunan}", n_max=5, n_min=1)
    panduan_tpl = {
        'DIA': (f"Tampilkan gambar ini sebentar (2–3 detik) lalu tutup. Tanya: "
                f"'Ada berapa {benda}?' tanpa membiarkan anak menghitung satu per satu. "
                f"Jawaban benar: {n}."),
        'PGT': (f"Tampilkan gambar sebentar (1–2 detik). Minta anak menyebut jumlah {benda} "
                f"tanpa menghitung. Jawaban benar: {n}."),
        'PYN': (f"Tampilkan gambar sangat sebentar (≤ 1 detik). Tanya berapa {benda} yang terlihat. "
                f"Jawaban benar: {n}."),
        'CU':  (f"Tampilkan gambar sebentar. Minta anak menyebut jumlah {benda} sekilas. "
                f"Jawaban benar: {n}.")
    }
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda": benda,
        "n": n,
        "susunan": susunan,
        "pola": pola_nama,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": panduan_tpl[jenis]
    }

def build_perbandingan(ind_id, jenis, no, combo):
    bl, nl, br, nr = combo
    if nl > nr:
        jawaban = "a"
    elif nr > nl:
        jawaban = "b"
    else:
        jawaban = "c"
    # Sebut sisi kumpulan secara eksplisit. Jika jenis bendanya sama, redaksi
    # "bebek atau bebek" tidak membedakan dua kumpulan yang dibandingkan.
    pertanyaan = f"Mana yang lebih banyak, kumpulan kiri ({bl}) atau kumpulan kanan ({br})?"
    pilihan = {"a": f"Kiri ({bl}) lebih banyak",
               "b": f"Kanan ({br}) lebih banyak",
               "c": "Sama banyak"}
    if nl > nr:
        ket = f"Kiri lebih banyak: {nl} {bl} > {nr} {br}"
    elif nr > nl:
        ket = f"Kanan lebih banyak: {nr} {br} > {nl} {bl}"
    else:
        ket = f"Sama banyak: {nl} = {nr}"
    panduan = (f"Tampilkan gambar ini. Tanya: '{pertanyaan}' "
               f"Jawaban: {ket}.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda_kiri": bl,
        "n_kiri": nl,
        "benda_kanan": br,
        "n_kanan": nr,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": panduan
    }

_SEBUT_MEDIA = {
    'kartu angka': ('pada kartu ini', 'Tampilkan kartu angka'),
    'papan tulis': ('di papan tulis', 'Tuliskan di papan tulis angka'),
    'buku':        ('pada halaman buku ini', 'Buka buku pada halaman bertuliskan angka'),
    'stiker':      ('pada stiker ini', 'Tempelkan stiker bertuliskan angka'),
}

def build_angka_tunggal(ind_id, jenis, no, combo):
    n, media = combo
    letak, perintah = _SEBUT_MEDIA.get(media, ('pada kartu ini', 'Tampilkan kartu angka'))
    pilihan, jawaban = make_pilihan_angka(n, f"{seed_base(ind_id)}:{jenis}:{n}:{media}")
    pertanyaan = f"Angka berapa yang tertulis {letak}?"
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "n": n,
        "media": media,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"{perintah} {n}. Tanya: '{pertanyaan}' Jawaban: {n}."
    }

def build_nama_bilangan(ind_id, jenis, no, combo, variasi=None):
    n, sajian = combo
    kata = bilangan_ke_kata(n)
    if variasi == 'lambang_ke_nama':
        _cara = {
            'balon kata':    f"Tampilkan balon kata bertuliskan angka '{n}'",
            'tertulis':      f"Tampilkan kartu bertuliskan angka '{n}'",
            'dalam kalimat': f"Tampilkan kalimat tertulis 'Ada {n} benda di meja'",
        }
        rubrik = [
            f"Anak membaca lambang bilangan {n} dan menyebut '{kata}' dengan benar",
            f"Anak menuliskan nama bilangan '{kata}' dengan ejaan yang benar"
        ]
        pertanyaan = "Sebutkan atau tuliskan nama bilangan yang ditampilkan."
        panduan = (f"{_cara[sajian]}. Jika teks diperlukan untuk dibaca, bacakan teks yang "
                   "tetap terlihat. Catat respons dan nilai sesuai rubrik.")
    else:
        _cara = {
            'balon kata':    f"Tampilkan balon kata bertuliskan nama bilangan '{kata}'",
            'tertulis':      f"Tampilkan kartu bertuliskan '{kata}'",
            'dalam kalimat': f"Tampilkan kalimat tertulis 'Ibu membeli {kata} buah jeruk'",
        }
        rubrik = [
            f"Anak mengenali nama bilangan '{kata}' yang diberikan",
            f"Anak menulis lambang bilangan {n} dengan benar (tidak terbalik)"
        ]
        pertanyaan = "Tuliskan lambang bilangan yang sesuai dengan nama bilangan yang ditampilkan."
        panduan = (f"{_cara[sajian]}. Bila diperlukan, bacakan teks yang sama sambil "
                   "tetap menampilkan tulisannya. Amati tulisan anak dan nilai sesuai rubrik.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "n": n,
        "nama": kata,
        "sajian": sajian,
        "arah_baca": variasi or 'nama_ke_lambang',
        "pertanyaan": pertanyaan,
        "panduan": panduan,
        "rubrik": rubrik
    }

def build_kumpulan_kartu(ind_id, jenis, no, combo):
    benda, n = combo
    pilihan, jawaban = make_pilihan_angka(
        n, f"{seed_base(ind_id)}:{jenis}:{n}:{benda}", n_min=1)
    # KM B.3-KM03: memadankan lambang bilangan dengan banyak benda (korespondensi satu-satu)
    pertanyaan = f"Lambang bilangan mana yang cocok dengan banyak {benda} dalam gambar ini?"
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda": benda,
        "n": n,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan gambar {n} {benda}. {pertanyaan} Jawaban: {n}. (Minta anak mencocokkan satu-satu setiap benda dengan angka.)"
    }

_URUTAN_TEMPLATES = [
    # (template_pertanyaan, fn_jawaban, label_jawaban)
    ("Jika kartu-kartu ini diurutkan dari terkecil ke terbesar, bilangan mana yang berada di urutan pertama?",
     lambda k: min(k), "bilangan terkecil"),
    ("Jika kartu-kartu ini diurutkan dari terbesar ke terkecil, bilangan mana yang berada di urutan pertama?",
     lambda k: max(k), "bilangan terbesar"),
    ("Jika kartu-kartu ini diurutkan dari terkecil ke terbesar, bilangan mana yang berada di urutan kedua?",
     lambda k: sorted(k)[1], "bilangan terkecil kedua"),
    ("Jika kartu-kartu ini diurutkan dari terbesar ke terkecil, bilangan mana yang berada di urutan kedua?",
     lambda k: sorted(k, reverse=True)[1], "bilangan terbesar kedua"),
]

def build_kartu_angka_tersebar(ind_id, jenis, no, combo):
    n_tengah, jml, tpl_idx = combo
    rng = random.Random(int(hashlib.md5(f"{seed_base(ind_id)}:{jenis}:{n_tengah}".encode()).hexdigest(), 16) % 2**32)
    rentang = list(range(max(1, n_tengah-5), min(201, n_tengah+6)))
    rentang = [x for x in rentang if x != n_tengah]
    rng.shuffle(rentang)
    kartu = sorted([n_tengah] + rentang[:jml-1])
    # Urutan kedua hanya dapat ditanyakan bila kartunya cukup.
    if tpl_idx in (2, 3) and len(kartu) < 3:
        tpl_idx = tpl_idx % 2
    pertanyaan_tpl, fn_jwb, label = _URUTAN_TEMPLATES[tpl_idx]
    jawaban_benar = fn_jwb(kartu)
    pertanyaan = pertanyaan_tpl
    pengecoh = [k for k in kartu if k != jawaban_benar]
    rng.shuffle(pengecoh)
    opts = [jawaban_benar] + pengecoh[:2]
    pilihan, jawaban = make_pilihan_teks(0, [str(o) for o in opts], f"{seed_base(ind_id)}:{jenis}:{n_tengah}:{tpl_idx}")
    # Konversi pilihan ke int
    pilihan = {k: int(v) for k, v in pilihan.items()}
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "kartu": kartu,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan kartu angka: {kartu} (tersebar acak). {pertanyaan} Jawaban: {jawaban_benar} ({label})."
    }

def _build_komposisi_bilangan(ind_id, jenis, no, combo):
    """Bilangan yang terbentuk dari penggabungan bagian-bagiannya (B.2-KM02 K1)."""
    n, _tipe, sajian, bagian = combo
    bagian = list(bagian)
    def _rangkai(bagian_teks):
        if len(bagian_teks) <= 2:
            return " dan ".join(bagian_teks)
        return ", ".join(bagian_teks[:-1]) + ", dan " + bagian_teks[-1]

    if sajian == 'gambar':
        gugus = _rangkai([f"{b} blok" for b in bagian])
        sajian_teks = (f"Tampilkan {len(bagian)} kelompok blok yang terpisah jelas: "
                       f"{gugus}")
    else:
        # Lambang bilangan harus berada pada kartu terpisah. Menuliskannya
        # berdampingan akan terbaca sebagai satu bilangan, bukan sebagai
        # bagian-bagian yang harus digabungkan.
        gugus = _rangkai([str(b) for b in bagian])
        sajian_teks = (f"Tuliskan lambang bilangan {gugus} pada "
                       f"{len(bagian)} kartu terpisah")
    pertanyaan = ("Berapa bilangan yang terbentuk jika seluruh bagian ini "
                  "digabungkan menjadi satu?")
    pilihan, jawaban = make_pilihan_angka(
        n, f"{seed_base(ind_id)}:{jenis}:{n}:{sajian}:{bagian}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "n": n,
        "bagian": bagian,
        "sajian": sajian,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": (f"{sajian_teks}. {pertanyaan} "
                    f"Jawaban: {n} ({' + '.join(str(b) for b in bagian)} = {n}).")
    }

def build_nilai_tempat_blok(ind_id, jenis, no, combo):
    if isinstance(combo, tuple) and len(combo) == 4:
        return _build_komposisi_bilangan(ind_id, jenis, no, combo)
    n, tipe = combo if isinstance(combo, tuple) else (combo, 'nilai')
    puluhan = n // 10
    satuan  = n % 10
    if tipe == 'puluhan':
        jwb = puluhan
        pertanyaan = "Berapa banyak batang puluhan dalam gambar ini?"
    elif tipe == 'satuan':
        jwb = satuan
        pertanyaan = "Berapa banyak kubus satuan dalam gambar ini?"
    else:
        jwb = n
        pertanyaan = "Berapa bilangan yang ditunjukkan oleh blok-blok ini?"
    pilihan, jawaban = make_pilihan_angka(jwb, f"{seed_base(ind_id)}:{jenis}:{n}:{tipe}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "n": n,
        "puluhan": puluhan,
        "satuan": satuan,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan blok: {puluhan} puluhan + {satuan} satuan. {pertanyaan} Jawaban: {jwb}."
    }

def build_number_bond(ind_id, jenis, no, combo):
    total, a, b = combo
    # Kotak kosong = b (bagian kedua)
    pilihan, jawaban = make_pilihan_angka(b, f"{seed_base(ind_id)}:{jenis}:{total}:{a}")
    pertanyaan = f"Bagian yang kosong dari number bond ini adalah?"
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "total": total,
        "bagian_a": a,
        "bagian_b_kosong": b,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan number bond: {total} → {a} dan ___. {pertanyaan} Jawaban: {b}."
    }

def build_tabel_nilai_tempat(ind_id, jenis, no, combo):
    if isinstance(combo, tuple) and len(combo) == 3:
        n, tipe, sajian = combo
    else:
        n, tipe = combo if isinstance(combo, tuple) else (combo, 'nilai')
        sajian = 'lambang'
    puluhan = n // 10
    satuan  = n % 10
    if tipe == 'puluhan':
        jwb = puluhan
        pertanyaan = "Berapa angka di kolom Puluhan pada tabel ini?"
    elif tipe == 'satuan':
        jwb = satuan
        pertanyaan = "Berapa angka di kolom Satuan pada tabel ini?"
    elif tipe == 'nilai_puluhan':
        # Angkanya tidak disebutkan di pertanyaan: menyebutkannya akan membuat
        # soal menjawab dirinya sendiri, padahal yang diuji adalah bahwa angka
        # di tempat puluhan mewakili nilai sepuluh kali lipat.
        jwb = puluhan * 10
        pertanyaan = "Angka di kolom Puluhan pada tabel ini mewakili nilai berapa?"
    elif tipe == 'nilai_satuan':
        jwb = satuan
        pertanyaan = "Angka di kolom Satuan pada tabel ini mewakili nilai berapa?"
    else:
        jwb = n
        pertanyaan = "Berapa bilangan yang ditunjukkan tabel nilai tempat ini?"
    pilihan, jawaban = make_pilihan_angka(
        jwb, f"{seed_base(ind_id)}:{jenis}:{n}:{tipe}:{sajian}")
    if sajian == 'gambar':
        sajian_teks = (f"Tampilkan tabel nilai tempat berisi gambar blok: "
                       f"{puluhan} batang puluhan di kolom Puluhan dan "
                       f"{satuan} kubus satuan di kolom Satuan")
    else:
        sajian_teks = f"Tampilkan tabel nilai tempat: Puluhan={puluhan}, Satuan={satuan}"
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "n": n,
        "puluhan": puluhan,
        "satuan": satuan,
        "tipe": tipe,
        "sajian": sajian,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"{sajian_teks}. {pertanyaan} Jawaban: {jwb}."
    }

def build_kalimat_operasi(ind_id, jenis, no, combo, operasi, strategi=None):
    # combo can be (a, b, h) or (a, b, h, orient) where orient='kanan'/'kiri'
    if len(combo) == 4:
        a, b, h, orient = combo
    else:
        a, b, h = combo
        orient = 'kanan'
    if operasi == 'penj':
        if orient == 'kiri':
            teks = f"___ = {a} + {b}"
            pertanyaan = f"Berapa angka yang harus mengisi ___ agar kalimat ini benar: ___ = {a} + {b}?"
        else:
            teks = f"{a} + {b} = ___"
            if strategi == 'menghitung_lanjut':
                pertanyaan = f"Mulai dari {a}, hitung maju {b} langkah. Berapa hasilnya?"
            else:
                pertanyaan = f"Berapa hasil dari {teks}?"
    else:
        if orient == 'kiri':
            teks = f"___ = {a} − {b}"
            pertanyaan = f"Berapa angka yang harus mengisi ___ agar kalimat ini benar: ___ = {a} − {b}?"
        else:
            teks = f"{a} − {b} = ___"
            if strategi == 'menghitung_mundur':
                pertanyaan = f"Mulai dari {a}, hitung mundur {b} langkah. Berapa hasilnya?"
            else:
                pertanyaan = f"Berapa hasil dari {teks}?"
    # Nilai dan operasi sudah tampak pada stimulus; pertanyaan hanya memberi
    # tugas untuk melengkapinya. Strategi hitung lanjut/mundur tetap disebut
    # karena itulah kemampuan yang diuji pada indikator tertentu.
    if strategi == 'menghitung_lanjut':
        pertanyaan = ("Mulai dari bilangan pertama pada kalimat matematika. "
                      "Hitung maju sesuai bilangan berikutnya. Berapa hasilnya?")
    elif strategi == 'menghitung_mundur':
        pertanyaan = ("Mulai dari bilangan pertama pada kalimat matematika. "
                      "Hitung mundur sesuai bilangan pengurangnya. Berapa hasilnya?")
    else:
        pertanyaan = "Nilai berapa yang melengkapi kalimat matematika pada gambar?"
    pilihan, jawaban = make_pilihan_angka(h, f"{seed_base(ind_id)}:{jenis}:{a}:{b}:{orient}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "a": a,
        "b": b,
        "hasil": h,
        "operasi": operasi,
        "orientasi": orient,
        "kalimat": teks,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan kalimat matematika: {teks}. {pertanyaan} Jawaban: {h}."
    }

def build_dua_kumpulan_operasi(ind_id, jenis, no, combo, operasi):
    bl, br, a, b, h = combo
    if operasi == 'penj':
        pertanyaan = "Berapa jumlah seluruh benda pada gambar?"
        teks = f"{a} + {b} = ___"
    else:
        pertanyaan = "Berapa banyak benda yang tersisa pada gambar?"
        teks = f"{a} − {b} = ___"
    pilihan, jawaban = make_pilihan_angka(h, f"{seed_base(ind_id)}:{jenis}:{a}:{b}:{bl}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda_kiri": bl,
        "benda_kanan": br,
        "a": a,
        "b": b,
        "hasil": h,
        "operasi": operasi,
        "teks": teks,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan gambar. {pertanyaan} Jawaban: {h}."
    }

def build_kalimat_nb_operasi(ind_id, jenis, no, combo, operasi):
    soal = build_kalimat_operasi(ind_id, jenis, no, combo, operasi)
    a, b, h = combo
    # Number bond tambahan
    if operasi == 'penj':
        soal['nb_total'] = h
        soal['nb_a'] = a
        soal['nb_b'] = b
    else:
        soal['nb_a'] = a
        soal['nb_b'] = b
        soal['nb_sisa'] = h
    return soal

def build_kumpulan_coret(ind_id, jenis, no, combo):
    benda, a, k, sisa = combo
    pertanyaan = "Berapa banyak benda yang tersisa pada gambar?"
    pilihan, jawaban = make_pilihan_angka(sisa, f"{seed_base(ind_id)}:{jenis}:{a}:{k}:{benda}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda": benda,
        "jumlah_awal": a,
        "jumlah_coret": k,
        "sisa": sisa,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan gambar {a} {benda} dengan {k} disilang. {pertanyaan} Jawaban: {sisa}."
    }

_TEMPLATE_PENJ = [
    "{tokoh} mempunyai {a} {benda}. Ibu memberi {tokoh} {b} {benda} lagi. Ada berapa {benda} {tokoh} sekarang?",
    "{tokoh} membawa {a} {benda} dari rumah. Di sekolah, guru memberi {b} {benda} lagi. Berapa jumlah {benda} {tokoh}?",
    "Di meja ada {a} {benda}. {tokoh} meletakkan {b} {benda} lagi. Ada berapa {benda} di meja?",
    "{tokoh} punya {a} {benda}. Adik memberi {b} {benda}. Berapa {benda} {tokoh} sekarang?",
]
_TEMPLATE_KUR = [
    "{tokoh} punya {a} {benda}. {b} {benda} diberikan kepada temannya. Berapa sisa {benda} {tokoh}?",
    "Ada {a} {benda} di meja. {tokoh} mengambil {b} {benda}. Berapa {benda} yang tersisa?",
    "{tokoh} membawa {a} {benda}. {b} {benda} jatuh di jalan. Berapa {benda} yang masih dibawa {tokoh}?",
    "Ibu punya {a} {benda}. {tokoh} memakan {b} {benda}. Berapa {benda} ibu yang tersisa?",
]

# Stimulus cerita B.7-KM01/KM03 hanya menyajikan informasi konteks.
# Pertanyaan terpisah meminta murid menuliskan model kalimat matematika,
# tanpa menghitung hasilnya; penghitungan nilai yang hilang diuji di KM02/KM04.
_TEMPLATE_PENJ_MODEL = [
    "{tokoh} mempunyai {a} {benda}. Ibu memberi {tokoh} {b} {benda} lagi.",
    "{tokoh} membawa {a} {benda} dari rumah. Di sekolah, guru memberi {b} {benda} lagi.",
    "Di meja ada {a} {benda}. {tokoh} meletakkan {b} {benda} lagi.",
    "{tokoh} punya {a} {benda}. Adik memberi {b} {benda}.",
]
_TEMPLATE_KUR_MODEL = [
    "{tokoh} punya {a} {benda}. {b} {benda} diberikan kepada temannya.",
    "Ada {a} {benda} di meja. {tokoh} mengambil {b} {benda}.",
    "{tokoh} membawa {a} {benda}. {b} {benda} jatuh di jalan.",
    "Ibu punya {a} {benda}. {tokoh} memakan {b} {benda}.",
]

def build_teks_cerita(ind_id, jenis, no, combo, operasi):
    if operasi == 'campuran':
        tokoh, benda, operasi_actual, a, b, h = combo
    else:
        tokoh, benda, a, b, h = combo
        operasi_actual = operasi
    rng = random.Random(int(hashlib.md5(f"{seed_base(ind_id)}:{jenis}:{tokoh}:{benda}:{a}:{b}".encode()).hexdigest(), 16) % 2**32)
    operasi = operasi_actual
    if operasi == 'penj':
        tpl = rng.choice(_TEMPLATE_PENJ_MODEL)
    else:
        tpl = rng.choice(_TEMPLATE_KUR_MODEL)
    teks = tpl.format(tokoh=tokoh, a=a, b=b, benda=benda)
    pilihan, jawaban = make_pilihan_angka(h, f"{seed_base(ind_id)}:{jenis}:{tokoh}:{a}:{b}")
    pertanyaan = (f"Berapa jumlah {benda} sekarang?" if operasi == 'penj'
                  else f"Berapa {benda} yang masih ada?")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "tokoh": tokoh,
        "benda": benda,
        "a": a,
        "b": b,
        "hasil": h,
        "operasi": operasi,
        "teks": teks,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": (f"Tampilkan stimulus cerita: '{teks}'. Sampaikan pertanyaan: "
                    f"'{pertanyaan}' Jawaban: {h}.")
    }

def build_teks_cerita_tulis(ind_id, jenis, no, combo, operasi):
    if operasi == 'campuran':
        tokoh, benda, operasi, a, b, h = combo
    else:
        tokoh, benda, a, b, h = combo
    rng = random.Random(int(hashlib.md5(f"{seed_base(ind_id)}:{jenis}:{tokoh}:{benda}:{a}:{b}".encode()).hexdigest(), 16) % 2**32)
    if operasi == 'penj':
        tpl = rng.choice(_TEMPLATE_PENJ_MODEL)
        kalimat_kosong = f"{a} + {b} = ___"
        pertanyaan = ("Tuliskan kalimat matematika penjumlahan yang menggambarkan stimulus. "
                      "Gunakan satu bilangan belum diketahui pada posisi hasil.")
        rubrik = [
            (f"Memuat dua bilangan yang diketahui ({a} dan {b}), tanda penjumlahan (+) dan "
             f"sama dengan (=), serta satu bilangan belum diketahui pada posisi hasil "
             f"(contoh: {kalimat_kosong}).")
        ]
    else:
        tpl = rng.choice(_TEMPLATE_KUR_MODEL)
        kalimat_kosong = f"{a} − {b} = ___"
        pertanyaan = ("Tuliskan kalimat matematika pengurangan yang menggambarkan stimulus. "
                      "Gunakan satu bilangan belum diketahui pada posisi hasil.")
        rubrik = [
            (f"Memuat bilangan awal ({a}) dan bilangan yang diambil ({b}), tanda pengurangan (−) "
             f"dan sama dengan (=), serta satu bilangan belum diketahui pada posisi hasil "
             f"(contoh: {kalimat_kosong}).")
        ]
    teks = tpl.format(tokoh=tokoh, a=a, b=b, benda=benda)
    panduan = (f"Sajikan stimulus cerita berikut kepada anak: '{teks}' "
               f"Lalu sampaikan tugas: '{pertanyaan}' "
               f"Contoh kalimat matematika yang sesuai: {kalimat_kosong}. "
               "Nilai kalimat matematika sesuai kriteria rubrik; nilai hasil operasi tidak dinilai.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "tokoh": tokoh,
        "benda": benda,
        "a": a,
        "b": b,
        "hasil": h,
        "operasi": operasi,
        "teks": teks,
        "pertanyaan": pertanyaan,
        "panduan": panduan,
        "rubrik": rubrik
    }

def build_teks_cerita_nonrutin(ind_id, jenis, no, combo, kategori):
    """Bangun tuntutan tugas menurut kategori berpikir pada tiap butir.

    Ketiga varian tetap berada dalam kompetensi pemecahan masalah cerita:
    mengambil informasi, menyelesaikan masalah dua langkah, atau menyusun
    strategi dan memberi alasan.
    """
    tokoh, benda, awal, tambah, diberikan, hasil = combo
    teks = (f"{tokoh} memiliki {awal} {benda}. "
            f"{tokoh} mendapatkan {tambah} {benda} lagi. "
            f"Setelah itu, {tokoh} memberikan {diberikan} {benda} kepada temannya.")

    if kategori == 'I':
        varian = 'ambil_informasi'
        pertanyaan = "Sebutkan bilangan-bilangan yang diketahui dalam cerita."
        rubrik = [
            f"Anak menyebut jumlah awal dengan benar: {awal}.",
            f"Anak menyebut jumlah yang didapatkan dengan benar: {tambah}.",
            f"Anak menyebut jumlah yang diberikan dengan benar: {diberikan}."
        ]
        jawaban_ringkas = f"Bilangan yang diketahui: {awal}, {tambah}, dan {diberikan}."
    elif kategori == 'II':
        varian = 'selesaikan_masalah'
        pertanyaan = ("Selesaikan masalah pada cerita dengan operasi yang sesuai. "
                      "Nyatakan banyak benda yang tersisa.")
        rubrik = [
            "Anak menggunakan penjumlahan untuk jumlah awal dan benda yang didapatkan, lalu pengurangan untuk benda yang diberikan.",
            f"Anak menyatakan hasil akhir dengan benar: {hasil} {benda}."
        ]
        jawaban_ringkas = f"{awal} + {tambah} − {diberikan} = {hasil} {benda}."
    elif kategori == 'III':
        varian = 'susun_strategi_dan_alasan'
        pertanyaan = ("Susun cara penyelesaianmu dengan kalimat matematika, lalu "
                      "jelaskan mengapa urutan operasi itu sesuai dengan cerita.")
        persamaan = f"{awal} + {tambah} − {diberikan} = {hasil}"
        rubrik = [
            f"Anak menyusun model yang sesuai, misalnya {persamaan}.",
            "Anak menerapkan urutan operasi sesuai perubahan pada cerita dan memperoleh hasil akhir yang benar.",
            "Anak memberi alasan bahwa jumlah awal bertambah dahulu, kemudian berkurang karena sebagian diberikan."
        ]
        jawaban_ringkas = f"Contoh strategi: {persamaan}; jumlah bertambah dahulu, lalu berkurang."
    else:
        raise ValueError(f"kategori berpikir tidak didukung: {kategori!r}")

    panduan = (f"Tampilkan stimulus cerita: '{teks}'. "
               f"Sampaikan tugas: '{pertanyaan}' "
               f"Nilai respons sesuai seluruh kriteria rubrik.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "tokoh": tokoh,
        "benda": benda,
        "jumlah_awal": awal,
        "jumlah_didapatkan": tambah,
        "jumlah_diberikan": diberikan,
        "hasil": hasil,
        "teks": teks,
        "pertanyaan": pertanyaan,
        "varian_tugas": varian,
        "kategori_kecakapan": kategori,
        "jawaban": jawaban_ringkas,
        "panduan": panduan,
        "rubrik": rubrik
    }


def _tambahkan_jawaban_ke_panduan(soal, kategori):
    """Sisipkan kalimat Jawaban yang diharapkan ke panduan orang tua.

    Kunci diambil dari field `jawaban`; bila soal masih berpilihan, dari teks
    pilihan yang ditunjuk kunci. Kalimat tidak ditambahkan jika sudah ada atau
    jawaban tidak tersedia.

    Kategori III dulu menambang kunci dari baris rubrik pertama dengan regex
    `kunci[:\\s]+(.+?)[.]?$`. Itu menjadikan prosa rubrik sebagai pengangkut
    data, padahal `jawaban` sudah menyimpannya: kunci diubah ke prosa lalu
    ditambang kembali. Perjalanan bolak-balik itu yang membuat baris seperti
    "Contoh barisan yang benar: 3, 5, 7, 9, 11" bisa nyelip ke daftar kriteria
    dan terbaca sebagai kunci. Penambangan itu dicabut.
    """
    panduan = soal.get('panduan', '') or ''
    if 'Jawaban yang diharapkan:' in panduan:
        return
    pilihan = soal.get('pilihan')
    kunci = soal.get('jawaban')
    if isinstance(pilihan, dict) and kunci in pilihan:
        jawaban_teks = str(pilihan[kunci])
    elif kunci not in (None, ''):
        jawaban_teks = str(kunci)
    else:
        jawaban_teks = None
    if jawaban_teks:
        soal['panduan'] = (panduan.rstrip() + f' Jawaban yang diharapkan: {jawaban_teks}.').strip()


def _kunci_teks(soal):
    """Kunci jawaban sebagai teks: teks pilihan bila berpilihan, selain itu `jawaban`."""
    pilihan = soal.get('pilihan')
    kunci = soal.get('jawaban')
    if isinstance(pilihan, dict) and kunci in pilihan:
        return str(pilihan[kunci])
    return '' if kunci in (None, '') else str(kunci)


def terapkan_panduan_berslot(soal):
    """Ganti panduan dengan susunan empat slot bila variannya sudah terdaftar.

    Varian yang belum terdaftar dibiarkan memakai panduan lamanya, sehingga
    migrasi 441 varian dapat dicicil tanpa merusak soal lain. Lihat
    `panduan_slot.py` untuk alasan slot dikunci pada varian pertanyaan.
    """
    baru = panduan_slot.susun(soal, _kunci_teks(soal))
    if baru:
        soal['panduan'] = baru
    return soal


def terapkan_kategori_dan_penilaian(soal, kategori, metode_dasar, soal_type=None):
    """Pastikan tuntutan Kategori III berupa respons terbuka dan dinilai rubrik.

    Soal kategori I/II mempertahankan format serta metode dasarnya. Kategori III
    mengubah butir pilihan ganda menjadi jawaban yang disusun murid dan alasan
    yang dapat diamati orang tua.
    """
    soal['kategori_kecakapan'] = kategori
    soal['metode_penilaian'] = metode_dasar
    soal = pisahkan_pertanyaan_dari_panduan(soal)

    if kategori == 'III' and soal.get('varian_tugas') not in {
            'ambil_informasi', 'selesaikan_masalah', 'susun_strategi_dan_alasan'}:
        tugas_sudah_menghasilkan = soal_type in {
            'teks_cerita_tulis', 'pecahan_gambar_tulis', 'pola_buat',
            'pola_lengkap', 'atribut_pola', 'data_turus', 'data_piktogram'
        }
        if metode_dasar == 'Otomatis':
            pilihan = soal.pop('pilihan', {})
            kunci = soal.get('jawaban')
            jawaban_acuan = pilihan.get(kunci) if isinstance(pilihan, dict) else None
            if jawaban_acuan is None:
                # Soal sudah berformat open-response (tidak ada pilihan, jawaban adalah teks).
                jawaban_acuan = soal.get('jawaban', '')
                if not jawaban_acuan:
                    raise ValueError(
                        f"Soal {soal.get('id')} kategori III tidak memiliki pilihan/kunci "
                        "yang dapat diubah menjadi respons terbuka")
            soal['jawaban'] = jawaban_acuan
            soal['rubrik'] = [
                f"Anak menghasilkan jawaban yang sesuai dengan kunci: {jawaban_acuan}."
            ]
            soal['metode_penilaian'] = 'Orang tua'

        q = (soal.get('pertanyaan') or '').strip()
        minta_alasan = metode_dasar == 'Otomatis' or not tugas_sudah_menghasilkan
        if (minta_alasan and q and not any(k in q.lower()
                for k in ('jelaskan', 'mengapa'))):
            if q[-1] not in '.!?':
                q += '.'
            soal['pertanyaan'] = (
                f"{q} Sampaikan jawabanmu dengan kata-katamu sendiri, lalu "
                "sebutkan informasi pada stimulus yang menjadi dasar jawabanmu."
            )
        if not isinstance(soal.get('rubrik'), list):
            soal['rubrik'] = []
        # Tuntutan agar anak menyebutkan dasar jawabannya DULU ditempelkan di
        # sini sebagai butir rubrik tambahan. Penempelan itu dicabut atas
        # keputusan pengguna 5 Desember 2026. Alasannya: satu butir yang tidak
        # terpenuhi membuat soal dinilai belum benar, sehingga butir itu
        # diam-diam menaikkan standar — anak yang jawabannya benar tetapi tidak
        # menjelaskan dasarnya dinilai belum benar. Butir itu juga berbunyi sama
        # kata demi kata pada 5.950 dari 13.420 butir, sehingga tidak menilai
        # bukti kemampuan soal yang bersangkutan dan kini dilarang dokumen induk
        # (TARGET_AKHIR.md butir D4).
        panduan = soal.get('panduan', '').strip()
        if minta_alasan:
            instruksi_respons = (
                "Amati apakah anak menyebutkan informasi yang relevan pada stimulus "
                "dan menghubungkannya dengan jawaban. "
                "Nilai respons menggunakan seluruh kriteria rubrik."
            )
        else:
            instruksi_respons = "Amati hasil jawaban atau representasi anak. " \
                                "Nilai respons menggunakan seluruh kriteria rubrik."
        sudah_mengarahkan = (('penjelasan' in panduan.lower() or 'alasan' in panduan.lower()
                              or 'langkah' in panduan.lower()) if minta_alasan else
                             ('hasil susunan' in panduan.lower() or 'rubrik' in panduan.lower()))
        if instruksi_respons not in panduan and not sudah_mengarahkan:
            soal['panduan'] = (panduan + ' ' + instruksi_respons).strip()
        soal['metode_penilaian'] = 'Orang tua'
        soal['varian_tugas'] = 'respons_terbuka_kategori_III'
    elif kategori == 'III':
        soal.setdefault('metode_penilaian', 'Orang tua')
    else:
        soal.setdefault('varian_tugas', f"kategori_{kategori}")
    # Orang tua soal tidak boleh memiliki pilihan ganda. Kunci wajib
    # diterjemahkan ke teks SEBELUM pilihannya dibuang: kalau tidak, `jawaban`
    # tertinggal berupa label a/b/c yang tak lagi menunjuk apa pun, dan jawaban
    # sebenarnya hilang dari bank soal. Penerjemahan dulu hanya dilakukan pada
    # cabang `metode_dasar == 'Otomatis'`, sedangkan pembuangan pilihan di sini
    # berlaku untuk semua soal Orang tua — celah itu membuat 640 soal pada 16
    # indikator Fase C tersimpan tanpa jawaban yang dapat diketahui siapa pun.
    if soal.get('metode_penilaian') == 'Orang tua':
        pilihan = soal.pop('pilihan', None)
        kunci = soal.get('jawaban')
        if isinstance(pilihan, dict) and pilihan:
            if kunci not in pilihan:
                raise KunciTidakTerterjemahkan(
                    f"Soal {soal.get('id')}: kunci {kunci!r} tidak ada di antara "
                    f"pilihan {sorted(pilihan)}, sehingga jawaban tidak dapat "
                    f"diterjemahkan sebelum pilihan dibuang.")
            soal['jawaban'] = pilihan[kunci]
        elif isinstance(kunci, str) and kunci.strip() in ('a', 'b', 'c'):
            raise KunciTidakTerterjemahkan(
                f"Soal {soal.get('id')}: jawaban masih berupa label {kunci!r} "
                f"tetapi pilihannya tidak tersedia untuk diterjemahkan. "
                f"Jawaban sebenarnya tidak akan ada di bank soal.")
        _pastikan_rubrik_menilai_jawaban(soal)
    _tambahkan_jawaban_ke_panduan(soal, kategori)
    return soal


def _pastikan_rubrik_menilai_jawaban(soal):
    """Sisipkan kriteria kunci bila rubrik tidak menilai jawaban sama sekali.

    Kriteria kunci dulu hanya dibentuk di dalam cabang `metode_dasar ==
    'Otomatis'`. Pada indikator yang metode dasarnya sudah 'Orang tua' dan
    buildernya tidak menyusun rubrik sendiri, rubrik berisi butir generik saja —
    sehingga penilaian tidak pernah memeriksa benar atau salahnya jawaban.

    Penyisipan sengaja dibuat sempit: hanya bila rubrik kosong atau seluruh
    butirnya generik. Rubrik yang sudah menilai jawaban secara substantif tidak
    disentuh, walau tidak memuat nilai `jawaban` kata demi kata — misalnya
    "Anak menghasilkan barisan baru ... dengan aturan yang sama (3 segitiga)".
    Menambahkan kriteria kunci pada rubrik seperti itu hanya akan menduplikasi
    tuntutan yang sama, dan setiap butir tambahan menaikkan standar kelulusan.
    """
    rubrik = soal.get('rubrik')
    if not isinstance(rubrik, list):
        rubrik = []
        soal['rubrik'] = rubrik
    jawaban = soal.get('jawaban')
    if jawaban in (None, ''):
        return
    if any(not _butir_generik(r) for r in rubrik):
        return
    rubrik.insert(0, f"Anak menghasilkan jawaban yang sesuai dengan kunci: {jawaban}.")


def _butir_generik(butir):
    """Benar bila butir rubrik tidak menilai bukti kemampuan soal itu sendiri."""
    return 'menyebutkan informasi yang relevan pada stimulus' in str(butir).lower()


def pisahkan_pertanyaan_dari_panduan(soal):
    """Pindahkan teks tugas ke field pertanyaan, tanpa mengulanginya di panduan."""
    q = (soal.get('pertanyaan') or '').strip()
    panduan = soal.get('panduan')
    if not q or not isinstance(panduan, str) or q not in panduan:
        return soal

    diganti = False
    for awalan in ("Tanya: '", "Tanyakan: '", "Sampaikan pertanyaan: '",
                   'Tanya: "', 'Tanyakan: "', 'Sampaikan pertanyaan: "'):
        target = awalan + q + ("'" if awalan.endswith("'") else '"')
        if target in panduan:
            panduan = panduan.replace(target, "Bacakan pertanyaan yang tercantum pada soal.")
            diganti = True
    if not diganti:
        panduan = panduan.replace(q, "pertanyaan yang tercantum pada soal")
    soal['panduan'] = panduan
    return soal


def rapikan_panduan(soal):
    """Jaga panduan tetap berupa tindakan orang tua, bukan salinan soal/kunci.

    Fungsi ini yang terakhir menyentuh panduan, dan ia memindahkan kalimat
    "Sampaikan pertanyaan/tugas ..." ke akhir. Pemindahan itu menggeser kalimat
    kunci yang sudah lebih dulu disisipkan, padahal dokumen induk mensyaratkan
    kunci berada pada kalimat penutup. Karena itu kalimat kunci dilepas di awal
    dan dipasang kembali paling belakang.
    """
    panduan = str(soal.get('panduan') or '').strip()
    kunci_kalimat = ''
    cocok = re.search(r'\s*Jawaban yang diharapkan:[^.!?]*[.!?]', panduan)
    if cocok:
        kunci_kalimat = cocok.group(0).strip()
        panduan = (panduan[:cocok.start()] + ' ' + panduan[cocok.end():]).strip()
    panduan = panduan.replace(
        "Amati penjelasan anak tentang cara memperoleh jawaban dari gambar atau informasi yang ditampilkan.",
        "Amati apakah anak menyebutkan informasi yang relevan pada stimulus dan menghubungkannya dengan jawaban.")
    # Tugas dan kunci sudah tersedia pada field terpisah. Mengulang kunci di
    # panduan berisiko membocorkannya ketika panduan tampil di dekat soal.
    panduan = re.sub(
        r'\s*(?:Jawaban(?:\s+benar)?(?:\s*\([^)]*\))?|✅)\s*:\s*[^.!?]*(?:[.!?]|$)',
        ' ', panduan, flags=re.I)
    panduan = re.sub(
        r'\s*Contoh kalimat matematika yang sesuai\s*:\s*[^.!?]*(?:[.!?]|$)',
        ' ', panduan, flags=re.I)
    # Redaksi tugas tetap hanya berada pada field pertanyaan. Panduan memberi
    # tahu orang tua untuk menyampaikan tugas itu, tanpa mengubahnya.
    panduan = re.sub(
        r"\s*(?:Tanya|Tanyakan|Sampaikan pertanyaan|Sampaikan tugas)\s*:\s*['\"].*?['\"]",
        ' Sampaikan pertanyaan/tugas yang tercantum pada soal.', panduan, flags=re.I)
    panduan = re.sub(
        r'\s*pertanyaan yang tercantum pada soal\b',
        ' ', panduan, flags=re.I)
    panduan = re.sub(
        r'\s*(?:Sampaikan|Bacakan)\s+pertanyaan(?:/tugas)?\s+yang tercantum pada soal\.?',
        ' ', panduan, flags=re.I)
    # Arahan prosedur menjawab (misalnya menghitung atau menempatkan objek)
    # adalah tuntutan tugas; jangan tambahkan arahan lain lewat panduan.
    panduan = re.sub(r'\s*\(?Minta anak\b[^.!?]*[.!?]?\)?', ' ', panduan, flags=re.I)
    panduan = re.sub(r'\s*✅[^.!?]*[.!?]?', ' ', panduan)
    panduan = re.sub(r'\s+', ' ', panduan).strip(' ;,.')
    panduan = re.sub(r'\s+([,.;:!?])', r'\1', panduan)
    panduan = re.sub(r'([.!?])\s*([A-Z])', r'\1 \2', panduan)

    panduan = (panduan + '. ' if panduan else '') + \
              'Sampaikan pertanyaan/tugas yang tercantum pada soal.'
    if soal.get('metode_penilaian') == 'Orang tua' and not re.search(
            r'\b(?:rubrik|ceklis)\b', panduan, re.I):
        panduan += ' Amati respons dan nilai sesuai rubrik ceklis.'
    if kunci_kalimat:
        panduan = panduan.strip() + ' ' + kunci_kalimat
    soal['panduan'] = panduan.strip()
    return soal

def build_kalimat_kotak(ind_id, jenis, no, combo, operasi, konteks_cerita=False):
    posisi, a, b, c = combo
    if operasi == 'penj':
        if posisi == 'kedua':
            teks = f"{a} + ___ = {c}"
            jawaban_benar = b
        else:
            teks = f"___ + {b} = {c}"
            jawaban_benar = a
    else:  # kur
        if posisi == 'b':
            teks = f"{a} − ___ = {c}"
            jawaban_benar = b
        else:
            teks = f"___ − {b} = {c}"
            jawaban_benar = a
    pilihan, jawaban = make_pilihan_angka(jawaban_benar, f"{seed_base(ind_id)}:{jenis}:{teks}")
    cerita = None
    if konteks_cerita:
        tokoh, benda = 'Dina', 'apel'
        if operasi == 'penj' and posisi == 'kedua':
            cerita = (f"{tokoh} memiliki {a} {benda}. Ia menerima beberapa {benda} lagi sehingga jumlahnya "
                      f"menjadi {c}.")
            pertanyaan = (f"Berapa {benda} yang diterima {tokoh}? "
                          "Tentukan nilai bilangan yang belum diketahui.")
        elif operasi == 'penj':
            cerita = (f"{tokoh} memiliki sejumlah {benda}. Ia menerima {b} {benda} lagi sehingga jumlahnya "
                      f"menjadi {c}.")
            pertanyaan = (f"Berapa {benda} yang dimiliki {tokoh} mula-mula? "
                          "Tentukan nilai bilangan yang belum diketahui.")
        elif posisi == 'b':
            cerita = (f"{tokoh} memiliki {a} {benda}. Setelah memberikan beberapa {benda}, sisanya {c}.")
            pertanyaan = (f"Berapa {benda} yang diberikan {tokoh}? "
                          "Tentukan nilai bilangan yang belum diketahui.")
        else:
            cerita = (f"{tokoh} memiliki sejumlah {benda}. Setelah memberikan {b} {benda}, sisanya {c}.")
            pertanyaan = (f"Berapa {benda} yang dimiliki {tokoh} mula-mula? "
                          "Tentukan nilai bilangan yang belum diketahui.")
        panduan = (f"Sajikan stimulus cerita: '{cerita}' dan kalimat matematika: '{teks}' "
                   "sebagai dua bagian stimulus yang terpisah. Sampaikan pertanyaan kepada anak: "
                   f"'{pertanyaan}' Jawaban: {jawaban_benar}.")
    else:
        pertanyaan = "Tentukan nilai bilangan yang belum diketahui."
        panduan = (f"Tampilkan kalimat matematika sebagai stimulus: {teks}. "
                   f"Sampaikan pertanyaan: '{pertanyaan}' Jawaban: {jawaban_benar}.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "teks": teks,
        **({"cerita": cerita} if cerita else {}),
        "posisi_kotak": posisi,
        "a": a,
        "b": b,
        "c": c,
        "operasi": operasi,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": panduan
    }

def build_pecahan_benda(ind_id, jenis, no, combo, mode=None):
    benda, bentuk, pb, sama_besar, bagian = combo
    nama_pecahan = "setengah" if pb == 2 else "seperempat"
    if mode == 'identifikasi':
        # K2-B.9: selalu tunjukkan pembagian sama besar, tanya berapa pecahannya
        nama_lain = "seperempat" if pb == 2 else "setengah"
        pertanyaan = f"Bagian yang diarsir pada gambar {benda} ini mewakili berapa bagian dari keseluruhannya?"
        opts = [nama_pecahan, nama_lain, "seluruhnya"]
        pilihan, jawaban = make_pilihan_teks(
            0, opts, f"{seed_base(ind_id)}:{jenis}:{benda}:{bentuk}:{pb}:{bagian}:identifikasi")
        panduan = (f"Tampilkan {benda} bentuk {bentuk} dibagi {pb} bagian sama besar, "
                   f"bagian {bagian} diarsir. "
                   f"Tanya: 'Bagian yang diarsir mewakili berapa bagian?' ✅ Jawaban: {nama_pecahan}.")
        return {
            "id": soal_id(ind_id, jenis, no),
            "jenis": jenis,
            "no": no,
            "benda": benda,
            "bentuk": bentuk,
            "pembagi": pb,
            "bagian_diarsir": bagian,
            "pertanyaan": pertanyaan,
            "pilihan": pilihan,
            "jawaban": jawaban,
            "panduan": panduan
        }
    pertanyaan = f"Apakah gambar ini menunjukkan {nama_pecahan} dari {benda} dengan benar?"
    if sama_besar:
        # Pembagian sama besar: ini adalah setengah/seperempat yang benar
        opts = ["Ya, bagiannya sama besar", "Tidak, bagiannya tidak sama besar", "Tidak bisa ditentukan"]
        pilihan, jawaban = make_pilihan_teks(
            0, opts, f"{seed_base(ind_id)}:{jenis}:{benda}:{bentuk}:{pb}:{bagian}:sama")
        panduan = (f"Tampilkan {benda} bentuk {bentuk} dibagi {pb} bagian SAMA BESAR, "
                   f"bagian {bagian} diarsir. "
                   f"Tanya: 'Apakah ini {nama_pecahan}?' ✅ Anak menjawab ya karena bagian-bagiannya sama besar.")
    else:
        # Pembagian tidak sama besar: bukan setengah/seperempat
        opts = ["Tidak, bagiannya tidak sama besar", "Ya, bagiannya sama besar", "Tidak bisa ditentukan"]
        pilihan, jawaban = make_pilihan_teks(
            0, opts, f"{seed_base(ind_id)}:{jenis}:{benda}:{bentuk}:{pb}:{bagian}:tidak")
        panduan = (f"Tampilkan {benda} bentuk {bentuk} dibagi {pb} bagian TIDAK SAMA BESAR, "
                   f"bagian {bagian} diarsir. "
                   f"Tanya: 'Apakah ini {nama_pecahan}?' ✅ Anak menjawab tidak karena bagian-bagiannya tidak sama besar.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda": benda,
        "bentuk": bentuk,
        "pembagi": pb,
        "sama_besar": sama_besar,
        "bagian_diarsir": bagian,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": panduan
    }

def build_pecahan_kumpulan(ind_id, jenis, no, combo, mode=None):
    benda, n, pb, bagian, sama_banyak = combo
    nama_pecahan = "setengah" if pb == 2 else "seperempat"
    if mode == 'identifikasi':
        # K2-B.9: selalu tunjukkan pembagian sama banyak, tanya berapa pecahannya
        nama_lain = "seperempat" if pb == 2 else "setengah"
        pertanyaan = "Satu kelompok pada gambar mewakili berapa bagian dari seluruh kumpulan?"
        opts = [nama_pecahan, nama_lain, "seluruhnya"]
        pilihan, jawaban = make_pilihan_teks(0, opts, f"{seed_base(ind_id)}:{jenis}:{benda}:{n}:{pb}:identifikasi")
        panduan = (f"Tampilkan {n} {benda} dibagi ke {pb} kelompok sama banyak ({bagian} tiap kelompok). "
                   f"Tanya: 'Satu kelompok mewakili berapa bagian?' ✅ Jawaban: {nama_pecahan}.")
        return {
            "id": soal_id(ind_id, jenis, no),
            "jenis": jenis,
            "no": no,
            "benda": benda,
            "n": n,
            "pembagi": pb,
            "bagian_per_kelompok": bagian,
            "pertanyaan": pertanyaan,
            "pilihan": pilihan,
            "jawaban": jawaban,
            "panduan": panduan
        }
    if sama_banyak:
        pertanyaan = f"Apakah setiap kelompok pada gambar menunjukkan {nama_pecahan} dari seluruh kumpulan?"
        opts = [f"Ya, setiap kelompok sama banyak ({bagian} {benda})", f"Tidak, kelompoknya tidak sama banyak", "Tidak bisa ditentukan"]
        pilihan, jawaban = make_pilihan_teks(0, opts, f"{seed_base(ind_id)}:{jenis}:{benda}:{n}:{pb}:sama")
        panduan = (f"Tampilkan {n} {benda} dibagi ke {pb} kelompok SAMA BANYAK ({bagian} tiap kelompok). "
                   f"Tanya: 'Apakah setiap kelompok adalah {nama_pecahan}?' ✅ Anak menjawab ya karena kelompoknya sama banyak.")
    else:
        pertanyaan = f"Apakah pembagian pada gambar menunjukkan {nama_pecahan} yang benar?"
        opts = [f"Tidak, kelompoknya tidak sama banyak", f"Ya, setiap kelompok sama banyak", "Tidak bisa ditentukan"]
        pilihan, jawaban = make_pilihan_teks(0, opts, f"{seed_base(ind_id)}:{jenis}:{benda}:{n}:{pb}:tidak")
        panduan = (f"Tampilkan {n} {benda} dibagi ke {pb} kelompok TIDAK SAMA BANYAK. "
                   f"Tanya: 'Apakah pembagian ini menunjukkan {nama_pecahan}?' ✅ Anak menjawab tidak karena kelompoknya tidak sama banyak.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda": benda,
        "n": n,
        "pembagi": pb,
        "bagian_per_kelompok": bagian,
        "sama_banyak": sama_banyak,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": panduan
    }

_WARNA_POOL = ['merah', 'biru', 'kuning', 'hijau', 'ungu', 'oranye', 'putih', 'hitam']

def build_pola_visual(ind_id, jenis, no, combo):
    unsur, panjang, ragam, jenis_unsur, tipe = combo
    deret = _deret_pola(unsur, panjang, tipe, ragam)

    if ragam == 'bertumbuh':
        # Yang diuji adalah aturan pertumbuhannya, jadi yang ditanyakan adalah
        # banyaknya unsur pada kelompok berikutnya, bukan unsur mana.
        k = len(deret)
        unsur_berikut = unsur[k % len(unsur)]
        jwb = k + 1
        pola_str = _tulis_pola(deret, ragam) + ' | ___'
        pertanyaan = (f"Kelompok berikutnya pada pola ini berisi berapa banyak "
                      f"{unsur_berikut}?")
        pilihan, jawaban = make_pilihan_angka(
            jwb, f"{seed_base(ind_id)}:{jenis}:{pola_str}", n_max=jwb + 2, n_min=1)
        jawaban_benar = str(jwb)
    else:
        jawaban_benar = deret[-1]
        tampil = deret[:-1] + ['___']
        pola_str = _tulis_pola(tampil, ragam)
        pertanyaan = "Elemen apa yang mengisi kotak kosong pada pola ini?"
        lain = [u for u in unsur if u != jawaban_benar]
        extra = next((u for u in _UNSUR_POLA.get(jenis_unsur, _WARNA_POOL)
                      if u not in unsur), None)
        p_opts = ([jawaban_benar] + lain + ([extra] if extra else []))[:3]
        pilihan, jawaban = make_pilihan_teks(
            0, p_opts, f"{seed_base(ind_id)}:{jenis}:{pola_str}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "pola": pola_str,
        "ragam": ragam,
        "jenis_unsur": jenis_unsur,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan pola: {pola_str}. {pertanyaan} Jawaban: {jawaban_benar}."
    }

def build_pola_lengkap(ind_id, jenis, no, combo):
    unsur, panjang, ragam, jenis_unsur, tipe = combo
    deret = _deret_pola(unsur, panjang, tipe, ragam)
    pola_str = _tulis_pola(deret, ragam)

    if ragam == 'bertumbuh':
        k = len(deret)
        aturan = (f"setiap kelompok berikutnya bertambah satu, dan unsurnya "
                  f"bergiliran {' lalu '.join(unsur)}")
        rubrik = [
            f"Anak menyebutkan aturan pertumbuhannya: {aturan}",
            f"Anak menyatakan kelompok berikutnya berisi {k + 1} "
            f"{unsur[k % len(unsur)]}"
        ]
        pertanyaan = ("Jelaskan aturan pertumbuhan pola ini, lalu tentukan banyaknya unsur "
                      "pada kelompok berikutnya.")
    else:
        dasar = [unsur[0], unsur[0], unsur[1], unsur[1]] if tipe == 'AABB' else list(unsur)
        aturan = f"{'-'.join(dasar)} berulang"
        rubrik = [
            f"Anak dapat menyebutkan pola yang ada: {aturan}",
            f"Anak dapat menentukan unsur berikutnya dengan benar: "
            f"{dasar[panjang % len(dasar)]}"
        ]
        pertanyaan = "Jelaskan aturan pola yang terlihat, lalu tentukan unsur berikutnya."
    panduan = (f"Tampilkan pola {jenis_unsur}: {pola_str}. "
               "Catat penjelasan dan jawaban anak, lalu nilai sesuai rubrik.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "pola": pola_str,
        "ragam": ragam,
        "jenis_unsur": jenis_unsur,
        "pertanyaan": pertanyaan,
        "panduan": panduan,
        "rubrik": rubrik
    }

def _unit_dasar(unsur, tipe, ragam):
    """Satu unit pola yang dicontohkan kepada anak."""
    if ragam == 'bertumbuh':
        return [[unsur[0]], [unsur[1 % len(unsur)]] * 2]
    return [unsur[0], unsur[0], unsur[1], unsur[1]] if tipe == 'AABB' else list(unsur)

def _rumus_aturan(unsur, tipe, ragam):
    """Aturan pola dalam bahasa yang dapat dibacakan orang tua."""
    if ragam == 'bertumbuh':
        return (f"kelompok pertama berisi satu, setiap kelompok berikutnya bertambah "
                f"satu, dan unsurnya bergiliran {' lalu '.join(unsur)}")
    dasar = _unit_dasar(unsur, tipe, ragam)
    return f"{', '.join(dasar)}, lalu berulang dari awal"

def _rusak_deret(deret, unsur, ragam):
    """Dua susunan yang melanggar aturan pola, untuk dipakai sebagai pengecoh.

    Dibangkitkan dari beberapa cara perusakan lalu diambil dua yang pertama
    benar-benar berbeda dari susunan yang benar dan dari satu sama lain, karena
    satu cara saja tidak selalu menghasilkan susunan yang berbeda — menukar dua
    unsur terakhir pada pola AABB, misalnya, mengembalikan susunan yang sama.
    """
    calon = []
    if ragam == 'bertumbuh':
        k = len(deret)
        # kelompok terakhir tidak bertambah
        c = [list(g) for g in deret]
        if len(c[-1]) > 1:
            c[-1] = c[-1][:-1]
            calon.append(c)
        # unsur kelompok terakhir tidak bergiliran
        c = [list(g) for g in deret]
        if len(unsur) > 1 and k >= 2:
            c[-1] = [deret[-2][0]] * len(deret[-1])
            calon.append(c)
        # dua kelompok tertukar
        if k >= 3:
            c = [list(g) for g in deret]
            c[-1], c[-2] = c[-2], c[-1]
            calon.append(c)
        # satu unsur berlebih pada kelompok terakhir
        c = [list(g) for g in deret]
        c[-1] = c[-1] + [c[-1][0]]
        calon.append(c)
    else:
        # Satu pengecoh menyimpang di ekor dan satu di tengah, supaya anak harus
        # memeriksa seluruh susunan — bukan cukup melihat posisi terakhir.
        lain = [u for u in unsur if u != deret[-1]]
        if lain:                                    # unsur terakhir keliru
            calon.append(deret[:-1] + [lain[0]])
        if len(deret) >= 4:                         # satu unsur di tengah keliru
            c = list(deret)
            tengah = len(c) // 2
            alt = [u for u in unsur if u != c[tengah]]
            if alt:
                c[tengah] = alt[0]
                calon.append(c)
        if len(deret) >= 2:                         # dua unsur terakhir tertukar
            calon.append(deret[:-2] + [deret[-1], deret[-2]])
        calon.append(deret[1:] + [deret[0]])        # seluruh susunan bergeser
        for i in range(len(deret) - 1):             # cadangan: tiap posisi diganti
            alt = [u for u in unsur if u != deret[i]]
            if alt:
                c = list(deret)
                c[i] = alt[0]
                calon.append(c)
    hasil = []
    for c in calon:
        if c != deret and c not in hasil:
            hasil.append(c)
        if len(hasil) == 2:
            break
    return hasil

def build_pola_susun(ind_id, jenis, no, combo):
    """Menyusun urutan sesuai pola yang dicontohkan (A.3-KM01 Kelas 1 dan Kelas 2).

    Indikatornya meminta anak *menempatkan setiap benda pada posisi yang sesuai*
    dengan pola yang dicontohkan — bukan menebak unsur berikutnya, yang merupakan
    tugas A.3-KM02. Bentuk yang dapat dinilai otomatis: contoh satu unit pola
    disajikan, lalu anak memilih susunan lengkap yang mengikuti contoh itu.
    """
    unsur, panjang, ragam, jenis_unsur, tipe = combo
    deret  = _deret_pola(unsur, panjang, tipe, ragam)
    contoh = _tulis_pola(_unit_dasar(unsur, tipe, ragam), ragam)
    benar  = _tulis_pola(deret, ragam)
    salah  = [_tulis_pola(d, ragam) for d in _rusak_deret(deret, unsur, ragam)]

    pertanyaan = "Susunan mana yang mengikuti contoh pola itu dengan tepat?"
    pilihan, jawaban = make_pilihan_teks(
        0, [benar] + salah, f"{seed_base(ind_id)}:{jenis}:susun:{benar}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "contoh_pola": contoh,
        "pola": benar,
        "ragam": ragam,
        "jenis_unsur": jenis_unsur,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": (f"Tampilkan contoh satu unit pola: {contoh}. Di bawahnya tampilkan "
                    f"tiga susunan lengkap sebagai pilihan. {pertanyaan} "
                    f"Jawaban: {benar}."),
    }

def build_pola_buat(ind_id, jenis, no, combo):
    """Menghasilkan pola dari aturan yang diberikan (A.3-KM03 Kelas 2).

    Indikatornya meminta anak *menerapkan aturan untuk menghasilkan* pola, jadi
    polanya justru tidak boleh ditampilkan — yang disediakan adalah aturannya
    beserta unsur yang tersedia. Mendeskripsikan aturan dari pola yang sudah
    tampak adalah tugas A.4-KM01, bukan indikator ini.
    """
    unsur, panjang, ragam, jenis_unsur, tipe = combo
    deret   = _deret_pola(unsur, panjang, tipe, ragam)
    aturan  = _rumus_aturan(unsur, tipe, ragam)
    benar   = _tulis_pola(deret, ragam)
    # Satu unsur pengalih di luar aturan, agar anak benar-benar memilih.
    pengalih = next((u for u in _UNSUR_POLA.get(jenis_unsur, _WARNA_POOL)
                     if u not in unsur), None)
    tersedia = list(unsur) + ([pengalih] if pengalih else [])
    if ragam == 'bertumbuh':
        target = f"{len(deret)} kelompok"
        ukur   = f"kelompok ke-{len(deret)} berisi {len(deret)} unsur"
    else:
        target = f"{panjang} posisi"
        ukur   = f"seluruh {panjang} posisi terisi tanpa yang terlewat"
    jumlah_kelompok = len(deret) if ragam == 'bertumbuh' else None
    rubrik = [
        f"Anak mengisi {target} mengikuti aturan yang diberikan: {aturan}",
        f"Anak menerapkan aturan itu secara konsisten sampai akhir ({ukur}) "
        f"dan tidak memakai unsur di luar aturan",
    ]
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "aturan": aturan,
        "unsur_tersedia": tersedia,
        "panjang_target": panjang,
        "jumlah_kelompok": jumlah_kelompok,
        "pola_diharapkan": benar,
        "ragam": ragam,
        "jenis_unsur": jenis_unsur,
        "pertanyaan": (f"Buat pola pada {target} mengikuti aturan tertulis. Isi semua posisi "
                       "menggunakan unsur yang tersedia."),
        # Bahan ditampilkan pada gambar, bukan disediakan orang tua sebagai
        # benda fisik: stimulus bank soal ini terbatas pada teks dan gambar
        # (lihat hierarki bagian 1 dan Lampiran C bagian 7).
        "panduan": (f"Tampilkan aturan tertulis: '{aturan}', kotak bahan berisi "
                    f"{', '.join(tersedia)}, serta {target} yang masih kosong. "
                    "Jangan tampilkan pola yang diharapkan. Bila diperlukan, bacakan aturan "
                    "yang tetap terlihat tersebut. Amati hasil susunan anak dan nilai sesuai rubrik."),
        "rubrik": rubrik,
    }

_ATRIBUT_FRASA = {
    'warna': 'berwarna', 'bentuk': 'berbentuk', 'ukuran': 'berukuran', 'mixed': 'berciri',
}

def build_sortir_atribut(ind_id, jenis, no, combo):
    kategori, benda, atribut = list(combo[0]), combo[1], combo[2]
    frasa  = _ATRIBUT_FRASA.get(atribut, 'berciri')
    target = kategori[0]
    opts   = [f"Kelompok {k}" for k in kategori[:3]]
    pertanyaan = "Benda yang ditandai masuk kelompok mana?"
    pilihan, jawaban = make_pilihan_teks(
        0, opts, f"{seed_base(ind_id)}:{jenis}:{'-'.join(kategori)}:{benda}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "atribut": atribut,
        "benda": benda,
        "kategori": kategori,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": (f"Tampilkan {len(kategori)} kotak kelompok berlabel "
                    f"{', '.join(kategori)}, lalu satu {benda} {frasa} {target}. "
                    f"Minta anak menempatkannya pada kelompok yang sesuai. "
                    f"✅ Anak memilih kelompok {target}.")
    }

def build_neraca_seimbang(ind_id, jenis, no, combo):
    n_kiri, n_kanan, seimbang = combo
    pertanyaan = ("Apakah tanda sama dengan sesuai untuk menunjukkan hubungan pada neraca? "
                  "Jelaskan jawabanmu.")
    if seimbang:
        rubrik = [
            f"Anak menyatakan kedua sisi SAMA karena {n_kiri} = {n_kanan}",
            f"Anak menjelaskan bahwa tanda '=' tepat digunakan karena nilainya sama"
        ]
        panduan = (f"Tampilkan diagram neraca dengan nilai {n_kiri} di kiri dan {n_kanan} di kanan. "
                   "Catat jawaban dan penjelasan anak, lalu nilai sesuai rubrik.")
    else:
        rubrik = [
            f"Anak menyatakan kedua sisi TIDAK SAMA karena {n_kiri} ≠ {n_kanan}",
            f"Anak menjelaskan bahwa tanda '=' tidak tepat digunakan karena nilainya berbeda"
        ]
        panduan = (f"Tampilkan diagram neraca dengan nilai {n_kiri} di kiri dan {n_kanan} di kanan (tidak seimbang). "
                   "Catat jawaban dan penjelasan anak, lalu nilai sesuai rubrik.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "nilai_kiri": n_kiri,
        "nilai_kanan": n_kanan,
        "seimbang": seimbang,
        "pertanyaan": pertanyaan,
        "panduan": panduan,
        "rubrik": rubrik
    }

def build_neraca_operasi(ind_id, jenis, no, combo, operasi):
    a, b, h, kanan, setara = combo
    if operasi == 'penj':
        kiri = f"{a} + {b}"
    else:
        kiri = f"{a} − {b}"
    pertanyaan = "Apakah persamaan pada gambar benar? Jelaskan alasanmu."
    if setara:
        rubrik = [
            f"Anak menyatakan bahwa {kiri} = {kanan} adalah BENAR karena {kiri} = {h}",
            f"Anak menjelaskan bahwa tanda '=' tepat karena kedua sisi bernilai sama"
        ]
        panduan = (f"Tampilkan diagram neraca: sisi kiri = {kiri}, sisi kanan = {kanan}. "
                   "Catat jawaban dan alasan anak, lalu nilai sesuai rubrik.")
    else:
        rubrik = [
            f"Anak menyatakan bahwa {kiri} = {kanan} adalah SALAH karena {kiri} = {h}, bukan {kanan}",
            f"Anak menjelaskan bahwa tanda '=' tidak tepat karena kedua sisi nilainya berbeda"
        ]
        panduan = (f"Tampilkan diagram neraca miring: sisi kiri = {kiri}, sisi kanan = {kanan} (tidak setara). "
                   "Catat jawaban dan alasan anak, lalu nilai sesuai rubrik.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "kiri": kiri,
        "kanan": kanan,
        "a": a,
        "b": b,
        "hasil": h,
        "setara": setara,
        "operasi": operasi,
        "pertanyaan": pertanyaan,
        "panduan": panduan,
        "rubrik": rubrik
    }

_SEMUA_BANGUN = ['segitiga', 'persegi', 'persegi panjang', 'lingkaran',
                 'trapesium', 'jajar genjang', 'belah ketupat', 'layang-layang']

def build_bangun_datar(ind_id, jenis, no, combo):
    bangun_tuple, susunan, benar = combo
    bangun_list = list(bangun_tuple)
    # Pengecoh adalah bangun yang TIDAK ada di gambar. Urutannya ditentukan
    # kombinasi, bukan nomor soal, agar isi soal tidak bergantung pada nomor.
    tidak_ada = seeded_shuffle(
        [b for b in _SEMUA_BANGUN if b not in bangun_list],
        f"{seed_base(ind_id)}:{jenis}:{'-'.join(bangun_list)}:{benar}")
    opts = [benar] + tidak_ada[:2]
    pilihan, jawaban = make_pilihan_teks(
        0, opts,
        f"{seed_base(ind_id)}:{jenis}:{'-'.join(bangun_list)}:{benar}")
    pertanyaan = f"Bangun datar mana yang ADA dalam gambar ini?"
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "bangun": bangun_list,
        "susunan": susunan,
        "bangun_benar": benar,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan grid bangun: {', '.join(bangun_list)}. {pertanyaan} Jawaban: {benar}."
    }

def build_benda_bangun(ind_id, jenis, no, combo):
    bangun, benda = combo
    pertanyaan = f"Benda ini berbentuk bangun datar apa?"
    opts = ['segitiga', 'persegi', 'persegi panjang', 'lingkaran']
    opts_set = [bangun] + [o for o in opts if o != bangun][:2]
    pilihan, jawaban = make_pilihan_teks(0, opts_set[:3], f"{seed_base(ind_id)}:{jenis}:{benda}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "benda": benda,
        "bangun": bangun,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan gambar {benda}. {pertanyaan} Jawaban: {bangun}."
    }

def build_bangun_berlabel(ind_id, jenis, no, combo):
    bangun, jumlah_sisi = combo[0], combo[1]
    orientasi = combo[2] if len(combo) > 2 else 'normal'
    ciri      = combo[3] if len(combo) > 3 else 'bentuk'
    lengkung  = jumlah_sisi == 0
    hub_sisi  = _SISI_BANGUN.get(bangun, (4, 'sisinya dapat diamati'))[1]

    if ciri == 'bentuk':
        pertanyaan  = "Apa nama bangun ini?"
        rubrik = [f"Anak menyebut nama bangun dengan benar: {bangun}",
                  f"Anak tidak terkecoh oleh ukuran atau posisi gambar ({orientasi})"]
    elif ciri == 'sisi':
        jwb = "tidak memiliki sisi lurus" if lengkung else f"memiliki {jumlah_sisi} sisi"
        pertanyaan  = "Berapa sisi yang dimiliki bangun ini?"
        rubrik = [f"Anak menyatakan bahwa bangun ini {jwb}",
                  "Anak menunjuk tepi bangun sambil menghitung, tanpa mengulang"]
    elif ciri == 'sudut':
        jwb = "tidak memiliki sudut" if lengkung else f"memiliki {jumlah_sisi} sudut"
        pertanyaan  = "Berapa sudut yang dimiliki bangun ini?"
        rubrik = [f"Anak menyatakan bahwa bangun ini {jwb}",
                  "Anak menunjuk letak sudut pada gambar, bukan hanya menyebut angka"]
    elif ciri == 'titik sudut':
        jwb = ("tidak memiliki titik sudut" if lengkung
               else f"memiliki {jumlah_sisi} titik sudut")
        pertanyaan  = "Hitung titik sudut bangun ini. Berapa jumlahnya?"
        rubrik = [f"Anak menyatakan bahwa bangun ini {jwb}",
                  "Anak membedakan titik sudut dari sisi"]
    elif ciri == 'batas':
        jwb = "lengkung" if lengkung else "lurus"
        pertanyaan  = "Apakah batas bangun ini lurus atau lengkung?"
        rubrik = [f"Anak menyatakan bahwa batas bangun ini {jwb}",
                  "Anak menjelaskan alasannya dengan menunjuk tepi gambar"]
    else:   # panjang sisi
        if lengkung:
            pertanyaan  = (f"Jelaskan mengapa panjang sisi {bangun} "
                           "tidak dapat dibandingkan.")
            rubrik = [f"Anak menyatakan bahwa {bangun} {hub_sisi}",
                      "Anak menjelaskan bahwa batasnya satu garis lengkung, bukan beberapa sisi"]
        else:
            pertanyaan  = "Bandingkan panjang sisi-sisi bangun ini."
            rubrik = [f"Anak menyatakan bahwa pada {bangun}, {hub_sisi}",
                      "Anak menunjukkan pasangan sisi yang dibandingkan pada gambar"]

    tampak = "batas lengkungnya terlihat jelas" if lengkung \
             else "sisi dan sudutnya terlihat jelas"
    panduan = (f"Tampilkan gambar {bangun} ({orientasi}) dengan {tampak}. "
               "Amati respons anak dan nilai sesuai rubrik.")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "bangun": bangun,
        "jumlah_sisi": jumlah_sisi,
        "orientasi": orientasi,
        "ciri_ditanya": ciri,
        "pertanyaan": pertanyaan,
        "panduan": panduan,
        "rubrik": rubrik
    }

def build_perbandingan_panjang(ind_id, jenis, no, combo):
    b1, b2, base, delta = combo
    panjang_b1, panjang_b2 = base, base + delta
    if delta < 0:
        jwb_teks = f"{b1} lebih panjang"
    elif delta > 0:
        jwb_teks = f"{b2} lebih panjang"
    else:
        jwb_teks = "Sama panjang"
    pertanyaan = f"Mana yang lebih panjang, {b1} atau {b2}?"
    opts = [f"{b1} lebih panjang", f"{b2} lebih panjang", "Sama panjang"]
    pilihan, jawaban = make_pilihan_teks(
        opts.index(jwb_teks), opts,
        f"{seed_base(ind_id)}:{jenis}:{b1}:{b2}:{base}:{delta}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda_a": b1, "panjang_a": panjang_b1,
        "benda_b": b2, "panjang_b": panjang_b2,
        "selisih": abs(delta),
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {b1} (panjang {panjang_b1}) berdampingan {b2} "
                    f"(panjang {panjang_b2}) dengan ujung bawah sejajar. "
                    f"{pertanyaan} Jawaban: {jwb_teks}."),
    }

def build_pengukuran_hitung(ind_id, jenis, no, combo):
    benda, satuan, n = combo
    pertanyaan = f"Berapa panjang {benda} dalam satuan {satuan}?"
    pilihan, jawaban = make_pilihan_angka(
        n, f"{seed_base(ind_id)}:{jenis}:{benda}:{satuan}:{n}", n_max=15, n_min=1)
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda": benda, "satuan": satuan, "n_satuan": n,
        "dimensi": "panjang",
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {benda} dengan {n} {satuan} tersusun rapat dari ujung ke ujung. "
                    f"{pertanyaan} Jawaban: {n} {satuan}."),
    }


def build_neraca_satuan(ind_id, jenis, no, combo):
    benda, satuan, n = combo
    pertanyaan = f"Berapa berat {benda} dalam satuan {satuan}?"
    pilihan, jawaban = make_pilihan_angka(
        n, f"{seed_base(ind_id)}:{jenis}:{benda}:{satuan}:{n}", n_max=15, n_min=1)
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda": benda, "satuan": satuan, "n_satuan": n,
        "dimensi": "berat",
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan neraca seimbang: {benda} di sisi kiri dan {n} {satuan} di sisi kanan. "
                    f"Minta anak menghitung satuan di sisi kanan. {pertanyaan} Jawaban: {n} {satuan}."),
    }


def build_perkiraan(ind_id, jenis, no, combo, dimensi):
    benda, satuan, n = combo
    pertanyaan = f"Kira-kira berapa {satuan} {dimensi} {benda}?"
    pilihan, jawaban = make_pilihan_angka(
        n, f"{seed_base(ind_id)}:{jenis}:{benda}:{satuan}:{n}", n_max=15, n_min=1)
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda": benda, "satuan": satuan, "n_satuan": n,
        "dimensi": dimensi,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {benda} dan satu {satuan} sebagai acuan, tanpa satuan lain "
                    f"yang tersusun lengkap. Minta anak memperkirakan, bukan menghitung satu per satu. "
                    f"{pertanyaan} Jawaban: kira-kira {n} {satuan}."),
    }


_CARA_UKUR = [
    ("disusun rapat dari ujung ke ujung tanpa celah", True),
    ("disusun berjarak-jarak dengan celah di antaranya", False),
    ("disusun bertumpang tindih saling menimpa", False),
    ("disusun dengan satuan berukuran berbeda-beda", False),
    ("disusun mulai dari tengah benda, bukan dari ujungnya", False),
]

def build_pengukuran_cara(ind_id, jenis, no, combo):
    benda, satuan, n, pasangan = combo
    salah = [c for c, sah in _CARA_UKUR if not sah]
    benar = _CARA_UKUR[0][0]
    # Pasangan cara keliru yang dipakai sebagai pengecoh datang dari
    # kombinasi, bukan dari nomor soal: cara keliru mana yang dibandingkan
    # menentukan apa yang diuji, jadi ia bagian dari soal.
    opsi_salah = [salah[pasangan[0]], salah[pasangan[1]]]
    pertanyaan = f"Cara mana yang benar untuk mengukur panjang {benda} dengan {satuan}?"
    pilihan, jawaban = make_pilihan_teks(
        0, [benar] + opsi_salah,
        f"{seed_base(ind_id)}:{jenis}:{benda}:{satuan}:{n}:{pasangan}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda": benda, "satuan": satuan, "n_satuan": n,
        "dimensi": "panjang", "cara_benar": benar,
        "cara_pembanding": opsi_salah,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {benda} dengan {n} {satuan} di bawahnya, satu susunan benar dan "
                    f"dua susunan keliru sebagai pembanding. {pertanyaan} Jawaban: {benar}."),
    }


def build_pengukuran_acuan(ind_id, jenis, no, combo):
    benda_a, benda_b, satuan, na, nb = combo
    if na > nb:
        benar = f"{benda_a} lebih panjang"
    elif na < nb:
        benar = f"{benda_b} lebih panjang"
    else:
        benar = "Sama panjang"
    opts = [f"{benda_a} lebih panjang", f"{benda_b} lebih panjang", "Sama panjang"]
    pertanyaan = "Benda mana yang lebih panjang berdasarkan gambar?"
    pilihan, jawaban = make_pilihan_teks(
        opts.index(benar), opts,
        f"{seed_base(ind_id)}:{jenis}:{benda_a}:{benda_b}:{satuan}:{na}:{nb}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda_a": benda_a, "benda_b": benda_b, "acuan": satuan,
        "n_satuan_a": na, "n_satuan_b": nb, "dimensi": "panjang",
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {benda_a} diukur {na} {satuan} dan {benda_b} diukur {nb} {satuan}, "
                    f"dengan {satuan} sebagai acuan yang sama di kedua pengukuran. "
                    f"{pertanyaan} Jawaban: {benar}."),
    }

def build_neraca_miring(ind_id, jenis, no, combo):
    b1, b2, base, delta = combo
    berat_b1, berat_b2 = base, base + delta
    if delta < 0:
        b_berat, b_ringan, jwb_teks = b1, b2, f"{b1} lebih berat"
        posisi = f"miring ke sisi {b1}"
    elif delta > 0:
        b_berat, b_ringan, jwb_teks = b2, b1, f"{b2} lebih berat"
        posisi = f"miring ke sisi {b2}"
    else:
        b_berat = b_ringan = None
        jwb_teks = "Sama berat"
        posisi = "seimbang (lengan horizontal)"
    pertanyaan = f"Mana yang lebih berat, {b1} atau {b2}?"
    opts = [f"{b1} lebih berat", f"{b2} lebih berat", "Sama berat"]
    pilihan, jawaban = make_pilihan_teks(
        opts.index(jwb_teks), opts,
        f"{seed_base(ind_id)}:{jenis}:{b1}:{b2}:{base}:{delta}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda_a": b1, "berat_a": berat_b1,
        "benda_b": b2, "berat_b": berat_b2,
        "benda_berat": b_berat, "benda_ringan": b_ringan,
        "selisih": abs(delta), "posisi_lengan": posisi,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan neraca {posisi}: {b1} di kiri dan {b2} di kanan. "
                    f"{pertanyaan} Jawaban: {jwb_teks}."),
    }

def build_dua_neraca(ind_id, jenis, no, combo):
    a, b, x, wa, wb, wx = combo
    rel_a = "lebih berat dari" if wa > wx else "lebih ringan dari"
    rel_b = "lebih berat dari" if wb > wx else "lebih ringan dari"
    if wa > wb:
        jwb_teks = f"{a} lebih berat"
    elif wa < wb:
        jwb_teks = f"{b} lebih berat"
    else:
        jwb_teks = "Sama berat"
    opts = [f"{a} lebih berat", f"{b} lebih berat", "Sama berat"]
    pertanyaan = (f"Neraca 1 menunjukkan {a} {rel_a} {x}. Neraca 2 menunjukkan {b} {rel_b} {x}. "
                  f"Mana yang lebih berat, {a} atau {b}?")
    pilihan, jawaban = make_pilihan_teks(
        opts.index(jwb_teks), opts,
        f"{seed_base(ind_id)}:{jenis}:{a}:{b}:{x}:{wa}:{wb}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda_a": a, "benda_b": b, "acuan": x,
        "berat_a": wa, "berat_b": wb, "berat_acuan": wx,
        "relasi_a": rel_a, "relasi_b": rel_b,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan dua neraca bersebelahan dengan acuan {x} yang identik: "
                    f"neraca 1 memperlihatkan {a} {rel_a} {x}, neraca 2 memperlihatkan {b} {rel_b} {x}. "
                    f"{pertanyaan} Jawaban: {jwb_teks}."),
    }

def build_teks_pecahan(ind_id, jenis, no, combo):
    tokoh, benda, n, pb, bagian = combo
    if pb == 2:
        nama_fraksi = "setengah"
    else:
        nama_fraksi = "seperempat"
    teks = (f"{tokoh} punya {n} {benda}. "
            f"{tokoh} membaginya sama rata menjadi {pb} bagian.")
    pertanyaan = f"Berapa {benda} di setiap bagian?"
    pilihan, jawaban = make_pilihan_angka(bagian, f"{seed_base(ind_id)}:{jenis}:{tokoh}:{benda}:{n}:{pb}")
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "tokoh": tokoh,
        "benda": benda,
        "n_total": n,
        "pembagi": pb,
        "nama_fraksi": nama_fraksi,
        "bagian": bagian,
        "teks": teks,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": (f"Tampilkan stimulus cerita: '{teks}'. Sampaikan pertanyaan: "
                    f"'{pertanyaan}' Jawaban: {bagian}.")
    }

def build_perbandingan_angka(ind_id, jenis, no, combo):
    a, b = combo
    if a > b:
        sim, jawaban = ">", "a"
    elif a < b:
        sim, jawaban = "<", "b"
    else:
        sim, jawaban = "=", "c"
    pertanyaan = "Apa simbol yang tepat untuk membandingkan bilangan pada gambar?"
    pilihan = {"a": ">", "b": "<", "c": "="}
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "a": a,
        "b": b,
        "simbol_benar": sim,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan {a} ___ {b}. Jawaban: {sim}."
    }

def build_urutan_angka(ind_id, jenis, no, combo):
    angka, arah = combo
    angka = list(angka)
    terurut_naik  = sorted(angka)
    terurut_turun = sorted(angka, reverse=True)
    jawaban_urutan = terurut_naik if arah == 'naik' else terurut_turun
    lawan          = terurut_turun if arah == 'naik' else terurut_naik
    # Pengecoh ketiga dibentuk dengan menukar dua unsur pada jawaban yang
    # benar, bukan dengan pengacakan: pengacakan dapat kebetulan
    # menghasilkan urutan yang sama dengan pilihan lain, dan itu pernah
    # terjadi — satu soal tampil dengan dua pilihan yang isinya identik.
    ketiga = list(jawaban_urutan)
    ketiga[0], ketiga[1] = ketiga[1], ketiga[0]
    if ketiga == lawan and len(ketiga) >= 3:
        ketiga = list(jawaban_urutan)
        ketiga[-1], ketiga[-2] = ketiga[-2], ketiga[-1]
    opts = [str(jawaban_urutan), str(lawan), str(ketiga)]
    assert len(set(opts)) == 3, f'pilihan kembar pada {angka} arah {arah}'
    pilihan, jawaban = make_pilihan_teks(
        0, opts, f"{seed_base(ind_id)}:{jenis}:{'-'.join(map(str, angka))}:{arah}")
    pertanyaan = f"Urutkan bilangan pada kartu dari {'terkecil ke terbesar' if arah=='naik' else 'terbesar ke terkecil'}."
    return {
        "id": soal_id(ind_id, jenis, no),
        "jenis": jenis,
        "no": no,
        "angka": angka,
        "arah": arah,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan,
        "jawaban": jawaban,
        "panduan": f"Tampilkan kartu: {angka}. Jawaban ({arah}): {jawaban_urutan}."
    }

# ── builders Kelas 2 ─────────────────────────────────────────────────────────

def build_kalimat_bersesuaian(ind_id, jenis, no, combo):
    a, b, h = combo
    if h == a + b:
        diberi  = f"{a} + {b} = {h}"
        benar   = f"{h} − {b} = {a}"
        salah   = [f"{h} + {b} = {a}", f"{a} − {b} = {h}"]
    else:
        diberi  = f"{a} − {b} = {h}"
        benar   = f"{h} + {b} = {a}"
        salah   = [f"{h} − {b} = {a}", f"{a} + {b} = {h}"]
    pertanyaan = "Kalimat matematika mana yang setara dengan kalimat pada gambar?"
    pilihan, jawaban = make_pilihan_teks(
        0, [benar] + salah, f"{seed_base(ind_id)}:{jenis}:{a}:{b}:{h}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "a": a, "b": b, "hasil": h,
        "kalimat": diberi,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan '{diberi}' di atas dan ketiga pilihan di bawahnya. "
                    f"{pertanyaan} Jawaban: {benar}."),
    }


def build_pecahan_gambar_tulis(ind_id, jenis, no, combo):
    bentuk, pb, benda, sumber, wadah = combo
    simbol = "1/2" if pb == 2 else "1/4"
    nama   = "setengah" if pb == 2 else "seperempat"

    if wadah == 'kumpulan benda':
        n = pb * 2
        sajian = (f"kumpulan {n} {benda} yang dikelompokkan menjadi {pb} kelompok "
                  f"sama banyak, satu kelompok ditandai")
        acuan  = f"satu dari {pb} kelompok sama banyak"
    else:
        sajian = (f"gambar {benda} berbentuk {bentuk} yang dibagi {pb} bagian "
                  f"sama besar, satu bagian diarsir")
        acuan  = f"satu dari {pb} bagian sama besar"

    if sumber == 'nama':
        pertanyaan = "Tuliskan lambang pecahan yang sesuai dengan nama pecahan yang ditampilkan."
        panduan = (f"Tampilkan kata '{nama}' sebagai teks bersama {sajian}. "
                   "Bila diperlukan, bacakan kata yang sama sambil teksnya tetap terlihat. "
                   "Amati tulisan anak dan nilai sesuai rubrik.")
        rubrik = [
            f"Anak menuliskan simbol {simbol} berdasarkan kata '{nama}' yang terlihat pada teks",
            f"Anak menuliskan simbol dengan susunan yang benar (angka 1 di atas, {pb} di bawah)",
        ]
    else:
        pertanyaan = "Tuliskan lambang pecahan yang ditunjukkan oleh gambar."
        panduan = (f"Tampilkan {sajian}, tanpa menyebut nama pecahannya. "
                   "Amati tulisan anak dan nilai sesuai rubrik.")
        rubrik = [
            f"Anak mengenali bahwa gambar menunjukkan {acuan}, yaitu {nama}",
            f"Anak menuliskan simbol {simbol} dengan susunan yang benar (angka 1 di atas, {pb} di bawah)",
        ]
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "bentuk": bentuk, "pembagi": pb, "benda": benda,
        "sumber": sumber, "wadah": wadah,
        "nama_fraksi": nama, "simbol": simbol,
        "pertanyaan": pertanyaan,
        "panduan": panduan,
        "rubrik": rubrik,
    }


def build_bangun_koleksi(ind_id, jenis, no, combo):
    kriteria, n_target, jumlah, varian = combo
    anggota = dict(_KRITERIA_DATAR)[kriteria]
    pertanyaan = f"Pada kumpulan bangun ini, ada berapa bangun yang {kriteria}?"
    pilihan, jawaban = make_pilihan_angka(
        n_target, f"{seed_base(ind_id)}:{jenis}:{kriteria}:{n_target}:{varian}", n_max=jumlah)
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "kriteria": kriteria, "n_target": n_target, "jumlah": jumlah, "varian": varian,
        "contoh_anggota": anggota,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {jumlah} bangun datar beragam, {n_target} di antaranya {kriteria} "
                    f"(misalnya {', '.join(anggota[:2])}). {pertanyaan} Jawaban: {n_target}."),
    }


def build_bangun_susun(ind_id, jenis, no, combo):
    komponen, n, hasil, varian, orientasi = combo
    lain = [b for b in _SEMUA_BANGUN if b != hasil][:2]
    pertanyaan = f"Bangun apa yang terbentuk bila {n} {komponen} digabungkan?"
    pilihan, jawaban = make_pilihan_teks(
        0, [hasil] + lain,
        f"{seed_base(ind_id)}:{jenis}:{komponen}:{n}:{hasil}:{varian}:{orientasi}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "bangun_komponen": komponen, "jumlah_komponen": n,
        "bangun_hasil": hasil, "varian": varian, "orientasi": orientasi,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {n} keping {komponen} ({varian}, tersusun {orientasi}) "
                    "sesuai deskripsi gambar. Sampaikan pertanyaan yang tercantum pada soal."),
    }


def build_bangun_bagi(ind_id, jenis, no, combo):
    bangun, n, hasil, varian, orientasi = combo
    lain = [b for b in _SEMUA_BANGUN if b != hasil][:2]
    pertanyaan = "Bangun apa bentuk setiap bagian pada gambar?"
    pilihan, jawaban = make_pilihan_teks(
        0, [hasil] + lain,
        f"{seed_base(ind_id)}:{jenis}:{bangun}:{n}:{hasil}:{varian}:{orientasi}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "bangun_awal": bangun, "jumlah_bagian": n,
        "bangun_hasil": hasil, "varian": varian, "orientasi": orientasi,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan satu {bangun} ({varian}) dengan garis potong {orientasi} yang "
                    f"membaginya menjadi {n} bagian. {pertanyaan} Jawaban: {hasil}."),
    }


def build_bangun_ruang_grid(ind_id, jenis, no, combo):
    bangun, posisi, susunan, jumlah = combo
    lain = [b for b in _CIRI_RUANG if b != bangun][:2]
    semua_bangun = ['kubus', 'balok', 'kerucut', 'bola']
    lainnya = [b for b in semua_bangun if b != bangun]
    urutan_bangun = list(lainnya)
    urutan_bangun.insert(max(0, min(posisi - 1, len(urutan_bangun))), bangun)
    pertanyaan = f"Bangun ke-{posisi} pada gambar berbentuk apa?"
    pilihan, jawaban = make_pilihan_teks(
        0, [bangun] + lain, f"{seed_base(ind_id)}:{jenis}:{bangun}:{posisi}:{susunan}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "bangun": bangun, "posisi": posisi, "susunan": susunan, "jumlah": jumlah,
        "urutan_bangun": urutan_bangun,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {jumlah} bangun ruang dalam susunan {susunan}; bangun ke-{posisi} "
                    f"adalah {bangun}. {pertanyaan} Jawaban: {bangun}."),
    }


def build_bangun_ruang_benda(ind_id, jenis, no, combo):
    benda, bangun, varian = combo
    lain = [b for b in _CIRI_RUANG if b != bangun][:2]
    pertanyaan = f"{benda.capitalize()} ini berbentuk bangun ruang apa?"
    pilihan, jawaban = make_pilihan_teks(
        0, [bangun] + lain, f"{seed_base(ind_id)}:{jenis}:{benda}:{bangun}:{varian}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda": benda, "bangun": bangun, "varian": varian,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan gambar {benda} ({varian}) dengan bentuk yang jelas. "
                    f"{pertanyaan} Jawaban: {bangun}."),
    }


def build_bangun_ruang_berlabel(ind_id, jenis, no, combo):
    bangun, aspek, varian = combo
    c = _CIRI_RUANG[bangun]
    if aspek == 'bentuk keseluruhan':
        pertanyaan = "Apa nama bangun ruang ini? Jelaskan bentuk keseluruhannya."
        rubrik = [f"Anak menyebut nama bangun dengan benar: {bangun}",
                  f"Anak menyebut bentuk keseluruhannya, bukan hanya satu sisinya"]
    elif aspek == 'permukaan':
        pertanyaan = (f"Berapa permukaan datar yang dimiliki bangun ini? "
                      "Apakah bangun ini memiliki permukaan lengkung?")
        rubrik = [f"Anak menyebut jumlah permukaan datar: {c['datar']}",
                  f"Anak menyatakan ada atau tidaknya permukaan lengkung "
                  f"({'ada' if c['lengkung'] else 'tidak ada'})"]
    else:
        pertanyaan = "Berapa rusuk dan titik sudut yang dimiliki bangun ruang ini?"
        rubrik = [f"Anak menyebut jumlah rusuk: {c['rusuk']}",
                  f"Anak menyebut jumlah titik sudut: {c['sudut']}"
                  + (f" dan adanya titik puncak" if c['puncak'] else "")]
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "bangun": bangun, "aspek": aspek, "varian": varian,
        "permukaan_datar": c['datar'], "permukaan_lengkung": c['lengkung'],
        "rusuk": c['rusuk'], "titik_sudut": c['sudut'],
        "pertanyaan": pertanyaan,
        "panduan": (f"Tampilkan {bangun} ({varian}) dengan permukaan, rusuk, dan titik sudut terlihat jelas. "
                    "Catat deskripsi anak dan nilai sesuai rubrik."),
        "rubrik": rubrik,
    }


def build_bangun_ruang_ciri(ind_id, jenis, no, combo):
    bangun, unsur, varian = combo
    c = _CIRI_RUANG[bangun]
    frasa = {
        'datar':    (f"punya {c['datar']} permukaan datar" if c['datar']
                     else "tidak punya permukaan datar"),
        'lengkung': ("punya permukaan lengkung" if c['lengkung']
                     else "tidak punya permukaan lengkung"),
        'rusuk':    (f"punya {c['rusuk']} rusuk" if c['rusuk'] else "tidak punya rusuk"),
        'sudut':    (f"punya {c['sudut']} titik sudut" if c['sudut']
                     else ("punya satu titik puncak" if c['puncak'] else "tidak punya titik sudut")),
    }[unsur]
    lain = [b for b in _CIRI_RUANG if b != bangun][:2]
    pertanyaan = "Bangun ruang mana yang memiliki ciri tertulis pada gambar?"
    pilihan, jawaban = make_pilihan_teks(
        0, [bangun] + lain, f"{seed_base(ind_id)}:{jenis}:{bangun}:{unsur}:{varian}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "bangun": bangun, "unsur": unsur, "ciri": frasa, "varian": varian,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": ("Tampilkan teks ciri dan ketiga ilustrasi bangun ruang sesuai deskripsi gambar. "
                    "Sampaikan pertanyaan yang tercantum pada soal."),
    }


def build_bangun_ruang_detail(ind_id, jenis, no, combo):
    bangun, unsur, varian = combo
    c = _CIRI_RUANG[bangun]
    nilai = {'permukaan datar': c['datar'], 'permukaan lengkung': c['lengkung'],
             'rusuk': c['rusuk'], 'titik sudut': c['sudut']}[unsur]
    pertanyaan = (f"Apakah {bangun} memiliki {unsur}? Tunjukkan alasanmu pada gambar."
                  if nilai == 0 else
                  f"Berapa {unsur} yang dimiliki {bangun}? Tunjukkan bagian-bagiannya pada gambar.")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "bangun": bangun, "unsur": unsur, "nilai": nilai, "varian": varian,
        "bentuk_sisi": c['bentuk_sisi'],
        "pertanyaan": pertanyaan,
        "panduan": (f"Tampilkan {bangun} ({varian}) dengan permukaan diberi arsir sesuai jenisnya, "
                    f"titik sudut ditandai titik, dan rusuk digaris tebal. "
                    "Amati respons dan penunjukan anak, lalu nilai sesuai rubrik."),
        "rubrik": (
            [f"Anak menyatakan bahwa {bangun} tidak punya {unsur}",
             f"Anak menunjukkan alasannya pada gambar, bukan hanya menjawab 'tidak ada'"]
            if nilai == 0 else
            [f"Anak menyatakan banyaknya {unsur} dengan benar: {nilai}",
             f"Anak menunjuk {unsur} pada gambar, bukan hanya menyebut angkanya"]
        ),
    }


def build_bangun_ruang_koleksi(ind_id, jenis, no, combo):
    kriteria, n_target, jumlah, varian = combo
    anggota = dict(_KRITERIA_RUANG)[kriteria]
    pertanyaan = f"Pada kumpulan bangun ruang ini, ada berapa bangun yang {kriteria}?"
    pilihan, jawaban = make_pilihan_angka(
        n_target, f"{seed_base(ind_id)}:{jenis}:{kriteria}:{n_target}:{varian}", n_max=jumlah)
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "kriteria": kriteria, "n_target": n_target, "jumlah": jumlah, "varian": varian,
        "contoh_anggota": anggota,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {jumlah} bangun ruang beragam, {n_target} di antaranya {kriteria} "
                    f"(misalnya {', '.join(anggota[:2])}). {pertanyaan} Jawaban: {n_target}."),
    }


def build_posisi_relatif(ind_id, jenis, no, combo):
    benda, acuan, relasi, jumlah = combo
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "benda": benda, "acuan": acuan, "relasi": relasi, "jumlah_benda": jumlah,
        "pertanyaan": f"Di mana posisi {benda} terhadap {acuan}?",
        "panduan": (f"Tampilkan ilustrasi ruangan dengan {jumlah} benda; letakkan {benda} "
                    f"{relasi} {acuan}. Catat jawaban anak dan nilai sesuai rubrik."),
        "rubrik": [
            f"Anak menyatakan posisi {benda} dengan kata yang tepat: {relasi}",
            f"Anak menyebut {acuan} sebagai acuan posisinya, bukan benda lain",
        ],
    }


_PENANDA_LOKASI = [
    'pohon', 'rumah', 'taman', 'sekolah', 'kolam', 'lapangan',
    'perpustakaan', 'ayunan', 'kebun', 'halte', 'kantin', 'air mancur',
]

def build_denah_grid(ind_id, jenis, no, combo):
    n, kol, bar, urut = combo
    c, r = kol, bar
    for a in urut:
        if a == 'kanan':  c += 1
        elif a == 'kiri': c -= 1
        elif a == 'atas': r -= 1
        else:             r += 1
    awal_sel = bar * n + kol
    akhir_sel = r * n + c
    langkah = ', '.join(f"satu kotak ke {a}" for a in urut)
    rng = random.Random(int(hashlib.md5(
        f"{seed_base(ind_id)}:{jenis}:landmark:{n}:{kol}:{bar}:{'-'.join(urut)}".encode()
    ).hexdigest(), 16) % 2**32)
    lokasi = rng.sample(_PENANDA_LOKASI, 3)
    lokasi_benar = lokasi[0]
    sel_bebas = [i for i in range(n * n) if i not in (awal_sel, akhir_sel)]
    rng.shuffle(sel_bebas)
    posisi_penanda = [
        {"lokasi": lokasi_benar, "sel": akhir_sel},
        {"lokasi": lokasi[1], "sel": sel_bebas[0]},
        {"lokasi": lokasi[2], "sel": sel_bebas[1]},
    ]
    pertanyaan = f"Mulai dari bintang. Bergerak {langkah}. Ikon tempat apa yang dicapai?"
    pilihan, jawaban = make_pilihan_teks(
        0, lokasi, f"{seed_base(ind_id)}:{jenis}:{awal_sel}:{'-'.join(urut)}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "ukuran": f"{n}x{n}", "awal_sel": awal_sel, "tujuan": lokasi_benar,
        "penanda_lokasi": posisi_penanda, "arah": list(urut),
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan petak {n}×{n} tanpa label baris-kolom. Tandai titik mulai dengan bintang "
                    f"dan tampilkan ikon tempat di petak yang ditentukan. {pertanyaan} Jawaban: {lokasi_benar}."),
    }


def build_durasi_aktivitas(ind_id, jenis, no, combo):
    akt_a, akt_b, selisih, geser_a, geser_b, faktor = combo
    dur_a = max(1, _DURASI[akt_a] + geser_a * faktor)
    if geser_b == 'sama':
        dur_b = dur_a
        benar = "Sama lama"
    else:
        dur_b = max(1, _DURASI[akt_b] + geser_b * faktor)
        if dur_b == dur_a:
            dur_b += faktor
        benar = f"{akt_a.capitalize()} lebih lama" if dur_a > dur_b else f"{akt_b.capitalize()} lebih lama"
    opts = [f"{akt_a.capitalize()} lebih lama", f"{akt_b.capitalize()} lebih lama", "Sama lama"]
    pertanyaan = "Aktivitas mana yang berlangsung lebih lama berdasarkan gambar?"
    pilihan, jawaban = make_pilihan_teks(
        opts.index(benar), opts, f"{seed_base(ind_id)}:{jenis}:{akt_a}:{akt_b}:{dur_a}:{dur_b}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "aktivitas_a": akt_a, "durasi_a": dur_a,
        "aktivitas_b": akt_b, "durasi_b": dur_b, "selisih": selisih,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan dua panel berdampingan: {akt_a} dengan bilah waktu {dur_a} menit "
                    f"dan {akt_b} dengan bilah waktu {dur_b} menit. {pertanyaan} Jawaban: {benar}."),
    }


def build_turus_piktogram(ind_id, jenis, no, combo):
    kategori, jml, mode = combo
    pasang = list(zip(kategori, jml))
    tertinggi = max(jml)
    menang = [k for k, v in pasang if v == tertinggi]
    if len(kategori) == 2:
        opts = [f"{kategori[0].capitalize()}", f"{kategori[1].capitalize()}", "Sama banyak"]
        benar = "Sama banyak" if jml[0] == jml[1] else f"{menang[0].capitalize()}"
        pertanyaan = f"Berdasarkan {mode} ini, kategori mana yang lebih banyak?"
    else:
        opts = [k.capitalize() for k in kategori[:3]]
        benar = menang[0].capitalize()
        if benar not in opts:
            opts = [benar] + opts[:2]
        pertanyaan = f"Berdasarkan {mode} ini, kategori mana yang paling banyak?"
    pilihan, jawaban = make_pilihan_teks(
        opts.index(benar), opts, f"{seed_base(ind_id)}:{jenis}:{'-'.join(kategori)}:{jml}:{mode}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "mode": mode, "kategori": list(kategori), "jumlah": list(jml),
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {mode} dengan baris "
                    + "; ".join(f"{k}: {v}" for k, v in pasang)
                    + f". {pertanyaan} Jawaban: {benar}."),
    }


def build_sortir_kategori(ind_id, jenis, no, combo):
    dasar, kategori, target, anggota, bpk = combo
    benar = target.capitalize()
    opts = [k.capitalize() for k in kategori[:3]]
    if benar not in opts:
        opts = [benar] + opts[:2]
    pertanyaan = f"{anggota.capitalize()} masuk kelompok mana?"
    pilihan, jawaban = make_pilihan_teks(
        opts.index(benar), opts,
        f"{seed_base(ind_id)}:{jenis}:{dasar}:{'-'.join(kategori)}:{target}")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "dasar": dasar,
        "kategori": list(kategori), "target": target, "anggota": anggota,
        "benda_per_kategori": bpk,
        "pertanyaan": pertanyaan,
        "pilihan": pilihan, "jawaban": jawaban,
        "panduan": (f"Tampilkan {bpk * len(kategori)} benda acak yang dapat dikelompokkan "
                    f"menurut {dasar} ke dalam kelompok {', '.join(kategori)}, "
                    f"lalu tandai satu {anggota}. {pertanyaan} Jawaban: {benar}."),
    }


def build_data_tabel(ind_id, jenis, no, combo, mode):
    kategori, jml = combo
    pasang = list(zip(kategori, jml))
    simbol = "turus (IIII dicoret untuk lima)" if mode == 'turus' else "satu gambar untuk satu benda"
    pertanyaan = ("Sajikan data pada tabel dalam bentuk turus. Kelompokkan setiap lima turus "
                  "dengan satu garis menyilang." if mode == 'turus' else
                  "Sajikan data pada tabel dalam bentuk piktogram. Gunakan satu gambar "
                  "untuk mewakili satu benda.")
    return {
        "id": soal_id(ind_id, jenis, no), "jenis": jenis, "no": no,
        "mode": mode, "kategori": list(kategori), "jumlah": list(jml),
        "total": sum(jml),
        "pertanyaan": pertanyaan,
        "panduan": (f"Tampilkan tabel data dua kolom: "
                    + "; ".join(f"{k} = {v}" for k, v in pasang)
                    + f". Contoh cara mencatat: {simbol}. Pastikan ruang jawaban pada halaman "
                    "cukup untuk setiap kategori. Amati penyajian anak dan nilai sesuai rubrik."),
        "rubrik": [
            f"Anak membuat {mode} untuk seluruh {len(kategori)} kategori tanpa ada yang terlewat",
            f"Banyaknya tanda pada setiap kategori sesuai datanya ("
            + ", ".join(f"{k}={v}" for k, v in pasang) + ")",
            f"Anak memberi label kategori pada setiap baris {mode}",
        ],
    }


# ── penjelasan_konsep (PGT) dan penerapan_nyata (PYN) ───────────────────────

def _penjelasan_pgt(soal, st, operasi):
    """Teks penjelasan_konsep yang orang tua bacakan SEBELUM anak mengerjakan soal PGT."""
    benda  = soal.get('benda', 'benda')
    a      = soal.get('a', '')
    b      = soal.get('b', '')

    if st == 'kumpulan_benda':
        return (f"Menghitung benda artinya menyebut satu angka untuk setiap benda, mulai dari 1 "
                f"dan naik satu langkah setiap kali menunjuk benda baru. "
                f"Angka terakhir yang kita sebut adalah jumlah semua benda.")
    if st == 'subitasi':
        return (f"Ada angka yang bisa langsung kita kenali tanpa menghitung satu per satu—"
                f"seperti titik-titik pada dadu. Coba lihat sebentar dan langsung katakan berapa banyaknya, "
                f"tanpa menghitung satu per satu.")
    if st == 'angka_tunggal':
        return (f"Setiap bilangan punya lambang (simbol) tersendiri. "
                f"Lambang inilah yang kita baca dan tulis. "
                f"Coba lihat kartu ini dan katakan angka berapa yang tertulis.")
    if st == 'nama_bilangan':
        return (f"Bilangan punya dua cara penulisan: nama (misalnya 'lima') dan lambang (misalnya '5'). "
                f"Keduanya mewakili nilai yang sama. "
                f"Coba baca kartu ini lalu tuliskan lambang bilangannya.")
    if st == 'kumpulan_kartu':
        return (f"Mencocokkan lambang bilangan dengan banyak benda disebut korespondensi satu-satu: "
                f"setiap benda mendapat tepat satu angka, tidak lebih dan tidak kurang. "
                f"Hitung {benda} dalam gambar, lalu pilih lambang bilangan yang sesuai.")
    if st == 'kartu_angka_tersebar':
        return (f"Bilangan-bilangan bisa diurutkan dari terkecil ke terbesar (naik) atau sebaliknya (turun). "
                f"Bilangan yang lebih kecil nilainya selalu ada di kiri saat diurutkan naik. "
                f"Coba lihat kartu-kartu angka ini dan tentukan urutannya.")
    if st in ('nilai_tempat_blok', 'tabel_nilai_tempat'):
        return (f"Angka dua digit punya dua bagian: puluhan dan satuan. "
                f"Contoh: 23 artinya 2 puluhan (20) dan 3 satuan (3). "
                f"Lihat blok-blok ini dan tentukan bilangan yang ditunjukkannya.")
    if st == 'number_bond':
        return (f"Number bond menunjukkan bahwa satu bilangan bisa diuraikan menjadi dua bagian. "
                f"Jika total adalah {soal.get('total','...')}, "
                f"bagian pertama adalah {soal.get('bagian_a','...')}, berapakah bagian keduanya?")
    if st == 'kalimat_operasi':
        if operasi == 'penj':
            return (f"Penjumlahan artinya menggabungkan dua kelompok menjadi satu. "
                    f"Kita tulis dengan tanda '+' dan hasilnya ada di sebelah tanda '='. "
                    f"Coba hitung {a} + {b} dengan cara menghitung lanjut dari {a}.")
        return (f"Pengurangan artinya mengambil sebagian dari satu kelompok. "
                f"Kita mulai dari bilangan yang lebih besar ({a}), "
                f"lalu hitung mundur sebanyak {b} langkah.")
    if st in ('dua_kumpulan_operasi', 'kalimat_nb_operasi'):
        if operasi == 'penj':
            bl = soal.get('benda_kiri', 'benda pertama')
            br = soal.get('benda_kanan', 'benda kedua')
            return (f"Ketika dua kelompok benda digabungkan, kita gunakan penjumlahan. "
                    f"Ada {a} {bl} dan {b} {br}—kita gabungkan semuanya untuk mencari jumlah totalnya.")
        bl = soal.get('benda_kiri', benda)
        return (f"Ketika sebagian benda diambil atau berkurang, kita gunakan pengurangan. "
                f"Ada {a} {bl}, lalu {b} diambil—berapa yang tersisa?")
    if st == 'kumpulan_coret':
        jml   = soal.get('jumlah_awal', a)
        coret = soal.get('jumlah_coret', b)
        return (f"Cara mudah menghitung pengurangan adalah dengan gambar: "
                f"gambar semua {benda}, lalu silang sebanyak yang diambil. "
                f"Ada {jml} {benda}, kita coret {coret}—benda yang tidak tercoret itulah sisanya.")
    if st == 'teks_cerita_nonrutin':
        return ("Masalah ini memiliki dua perubahan. Catat jumlah awal, lalu "
                "perhatikan apa yang bertambah dan apa yang diberikan. Susun "
                "langkah sesuai urutan cerita, kemudian periksa jumlah akhirnya.")
    if st in ('teks_cerita', 'teks_cerita_tulis'):
        op = soal.get('operasi', operasi)
        if op == 'penj':
            return (f"Soal cerita penjumlahan menceritakan situasi di mana ada sesuatu yang bertambah—"
                    f"diberi, dikumpulkan, atau bergabung. "
                    f"Dengarkan ceritanya, temukan angka-angkanya, lalu tambahkan.")
        return (f"Soal cerita pengurangan menceritakan situasi di mana ada sesuatu yang berkurang—"
                f"diambil, dimakan, diberikan, atau hilang. "
                f"Dengarkan ceritanya, temukan angka-angkanya, lalu kurangkan.")
    if st == 'kalimat_kotak':
        op = soal.get('operasi', operasi)
        if op == 'penj':
            return (f"Ketika satu angka dalam kalimat matematika tidak diketahui, "
                    f"kita taruh kotak kosong (___). "
                    f"Tugas kita adalah mencari angka yang tepat agar kalimat penjumlahannya menjadi benar.")
        return (f"Ketika satu angka dalam kalimat matematika tidak diketahui, "
                f"kita taruh kotak kosong (___). "
                f"Tugas kita adalah mencari angka yang tepat agar kalimat pengurangannya menjadi benar.")
    if st in ('pecahan_benda', 'pecahan_kumpulan'):
        pb = soal.get('pembagi', 2)
        nama = "setengah" if pb == 2 else "seperempat"
        bagian = "dua" if pb == 2 else "empat"
        return (f"{nama.capitalize()} artinya satu benda (atau kumpulan) dibagi menjadi {bagian} bagian "
                f"yang SAMA BESAR (atau sama banyak). "
                f"Jika bagian-bagiannya tidak sama, itu bukan {nama}.")
    if st in ('pola_visual', 'pola_salin'):
        return (f"Pola adalah urutan yang mengikuti aturan tertentu. "
                f"Menyusun pola berarti menempatkan setiap unsur pada posisi yang "
                f"sesuai aturan itu, dari posisi pertama sampai terakhir. "
                f"Perhatikan contohnya dahulu, lalu periksa susunan mana yang "
                f"mengikuti contoh itu di seluruh posisinya.")
    if st == 'pola_buat':
        return (f"Pola adalah urutan yang mengikuti aturan tertentu. "
                f"Jika aturannya sudah diketahui, kita dapat membuat polanya sendiri. "
                f"Terapkan aturan itu satu posisi demi satu posisi, dan jangan "
                f"berganti aturan di tengah jalan.")
    if st in ('pola_lanjut', 'atribut_lanjut'):
        return (f"Pola adalah urutan yang berulang mengikuti aturan tertentu. "
                f"Jika kita tahu aturannya, kita bisa menebak elemen berikutnya. "
                f"Coba temukan aturan pola ini terlebih dahulu, baru tentukan jawabannya.")
    if st in ('pola_lengkap', 'atribut_pola'):
        return (f"Pola adalah urutan yang mengikuti aturan tertentu. "
                f"Menjelaskan pola berarti menyebutkan aturannya dengan kata-kata, "
                f"misalnya 'merah lalu biru, berulang'. "
                f"Perhatikan unsur mana yang kembali muncul dan pada urutan keberapa.")
    if st == 'sortir_atribut':
        return (f"Mengelompokkan benda berarti menemukan persamaan cirinya. "
                f"Benda yang punya ciri yang sama dimasukkan ke kelompok yang sama. "
                f"Coba perhatikan warna, bentuk, atau ukuran benda-benda ini.")
    if st == 'neraca_seimbang':
        return (f"Tanda '=' dalam matematika artinya SAMA NILAINYA. "
                f"Neraca seimbang ketika kedua sisinya bernilai sama—tidak ada yang lebih berat. "
                f"Lihat neraca ini: apakah kedua sisinya sama?")
    if st == 'neraca_operasi':
        return (f"Kita bisa mengecek kebenaran kalimat matematika dengan neraca: "
                f"sisi kiri adalah kalimat operasinya, sisi kanan adalah hasilnya. "
                f"Jika neraca seimbang, kalimatnya benar.")
    if st in ('bangun_datar_grid', 'benda_bangun_datar', 'bangun_berlabel'):
        return (f"Bangun datar adalah bentuk yang punya panjang dan lebar. "
                f"Segitiga punya 3 sisi, persegi punya 4 sisi sama panjang, "
                f"persegi panjang punya 4 sisi, dan lingkaran tidak punya sisi lurus. "
                f"Coba kenali bangun datar dalam gambar ini.")
    if st in ('perbandingan_panjang', 'neraca_miring'):
        return (f"Kita bisa membandingkan panjang atau berat benda: lebih panjang/berat, lebih pendek/ringan, "
                f"atau sama. Untuk membandingkan panjang, sejajarkan ujung awalnya. "
                f"Untuk berat, gunakan neraca atau rasakan beratnya.")
    if st == 'pengukuran_hitung':
        sat = soal.get('satuan', 'satuan')
        return (f"Mengukur artinya mengetahui berapa banyak satuan yang muat dari ujung ke ujung benda. "
                f"Kita susun {sat} rapat-rapat di sepanjang benda, lalu hitung berapa banyaknya.")
    if st == 'pengukuran_cara':
        sat = soal.get('satuan', 'satuan')
        return (f"Hasil pengukuran hanya benar bila caranya benar. Semua {sat} harus berukuran sama, "
                f"disusun mulai dari ujung benda, rapat tanpa celah, dan tidak saling menimpa. "
                f"Kalau ada celah hasilnya terlalu sedikit, kalau menimpa hasilnya terlalu banyak.")
    if st == 'pengukuran_acuan':
        sat = soal.get('acuan', 'satuan')
        return (f"Dua benda bisa dibandingkan tanpa didekatkan, asalkan keduanya diukur dengan "
                f"satuan acuan yang sama. Benda yang membutuhkan lebih banyak {sat} berarti lebih panjang. "
                f"Bandingkan kedua bilangan hasil pengukurannya.")
    if st == 'neraca_satuan':
        sat = soal.get('satuan', 'satuan')
        return (f"Berat benda bisa dinyatakan dengan satuan tidak baku memakai neraca. "
                f"Ketika neraca seimbang, berat benda sama dengan berat seluruh {sat} di sisi lain. "
                f"Hitung banyaknya {sat} di sisi yang seimbang itu.")
    if st in ('perkiraan_panjang', 'perkiraan_berat'):
        sat = soal.get('satuan', 'satuan')
        dim = soal.get('dimensi', 'ukuran')
        return (f"Mengestimasi berarti menduga dengan beralasan, bukan menebak sembarangan. "
                f"Lihat satu {sat} sebagai acuan, lalu bayangkan berapa kali {sat} itu "
                f"memenuhi {dim} bendanya. Perkiraan yang dekat sudah sangat baik.")
    if st == 'dua_neraca':
        return (f"Kita bisa membandingkan benda secara tidak langsung menggunakan acuan. "
                f"Jika A lebih berat dari X, dan X lebih berat dari B, maka A pasti lebih berat dari B. "
                f"Ini disebut sifat transitif.")
    if st == 'teks_pecahan':
        pb   = soal.get('pembagi', 2)
        nama = "setengah" if pb == 2 else "seperempat"
        bgn  = "dua" if pb == 2 else "empat"
        return (f"Ketika kita membagi rata sejumlah benda menjadi {bgn} kelompok sama banyak, "
                f"setiap kelompok adalah {nama} dari seluruhnya. "
                f"Dengarkan ceritanya dan hitung berapa isi setiap bagian.")
    if st == 'perbandingan_angka':
        return (f"Kita bisa membandingkan dua bilangan dengan simbol: "
                f"'>' artinya lebih besar, '<' artinya lebih kecil, '=' artinya sama. "
                f"Bayangkan simbol '>' dan '<' seperti mulut buaya yang selalu 'memakan' bilangan yang lebih besar.")
    if st == 'urutan_angka':
        return (f"Mengurutkan bilangan artinya menyusunnya dari terkecil ke terbesar atau sebaliknya. "
                f"Bandingkan setiap pasang bilangan untuk menentukan mana yang lebih kecil. "
                f"Coba urutkan bilangan-bilangan ini dengan benar.")
    if st == 'kalimat_kotak':
        return (f"Kotak kosong mewakili tepat satu bilangan yang belum diketahui. Gunakan hubungan "
                f"penjumlahan atau pengurangan pada cerita untuk menemukan bilangan yang membuat "
                f"kalimat matematika itu benar.")
    if st == 'perbandingan':
        bl = soal.get('benda_kiri', 'kiri')
        br = soal.get('benda_kanan', 'kanan')
        return (f"Kita bisa membandingkan dua kumpulan benda: mana yang lebih banyak, lebih sedikit, atau sama. "
                f"Hitung {bl} dan {br} satu per satu, lalu bandingkan hasilnya.")
    if st == 'kalimat_bersesuaian':
        return (f"Penjumlahan dan pengurangan adalah dua operasi yang berkebalikan. "
                f"Kalau 3 + 5 = 8, maka 8 − 5 = 3. Bilangan yang sama hanya berpindah tempat. "
                f"Cari kalimat yang memakai ketiga bilangan yang sama dengan operasi kebalikannya.")
    if st == 'pecahan_gambar_tulis':
        return (f"Simbol pecahan ditulis dengan dua angka: angka bawah menyatakan benda dibagi "
                f"menjadi berapa bagian sama besar, angka atas menyatakan berapa bagian yang diambil. "
                f"Satu dari dua bagian ditulis 1/2, satu dari empat bagian ditulis 1/4.")
    if st in ('bangun_koleksi', 'bangun_ruang_koleksi'):
        return (f"Mengelompokkan bangun berarti memeriksa satu ciri pada setiap bangun, lalu "
                f"menghitung berapa bangun yang punya ciri itu. "
                f"Periksa satu per satu dan jangan terkecoh oleh warna atau ukurannya.")
    if st == 'bangun_susun':
        return (f"Beberapa bangun datar bisa digabung menjadi bangun baru. "
                f"Dua segitiga siku-siku yang sama bisa menjadi persegi panjang. "
                f"Bayangkan kepingnya digeser dan dirapatkan tanpa celah.")
    if st == 'bangun_bagi':
        return (f"Satu bangun datar bisa diuraikan menjadi beberapa bangun yang lebih kecil. "
                f"Seluruh bagian harus menutupi bangun semula tanpa celah dan tanpa tumpang tindih. "
                f"Perhatikan garis putus-putusnya sebagai tempat memotong.")
    if st in ('bangun_ruang_grid', 'bangun_ruang_benda'):
        return (f"Bangun ruang punya bentuk tiga dimensi: kubus seperti dadu, balok seperti kotak "
                f"sepatu, kerucut seperti topi ulang tahun, dan bola seperti bola sepak. "
                f"Warna dan ukuran boleh berbeda, bentuk keseluruhannya yang menentukan namanya.")
    if st in ('bangun_ruang_berlabel', 'bangun_ruang_detail', 'bangun_ruang_ciri'):
        return (f"Bangun ruang dikenali dari unsurnya: permukaan datar atau lengkung, rusuk sebagai "
                f"garis pertemuan dua permukaan, dan titik sudut sebagai pertemuan beberapa rusuk. "
                f"Kubus punya 6 permukaan datar, 12 rusuk, dan 8 titik sudut; bola tidak punya "
                f"rusuk maupun titik sudut.")
    if st == 'posisi_relatif':
        return (f"Posisi suatu benda selalu dinyatakan terhadap benda lain sebagai acuan. "
                f"Benda yang sama bisa disebut 'di kiri' atau 'di kanan' tergantung acuannya. "
                f"Tentukan dulu acuannya, baru sebutkan posisinya.")
    if st == 'denah_grid':
        return (f"Petak membantu kita melihat perpindahan. Mulailah dari tanda bintang, lalu ikuti setiap "
                f"petunjuk arah satu petak demi satu petak. Perhatikan ikon tempat untuk mengetahui "
                f"lokasi akhir; huruf atau nomor koordinat tidak diperlukan.")
    if st == 'durasi_aktivitas':
        return (f"Lama suatu kegiatan diukur dengan satuan waktu seperti menit. "
                f"Semakin besar angka menitnya, semakin lama kegiatan itu berlangsung. "
                f"Bandingkan kedua angkanya untuk menentukan mana yang lebih lama.")
    if st == 'turus_piktogram':
        return (f"Turus dan piktogram adalah cara menyajikan data agar mudah dibaca. "
                f"Pada turus, setiap benda ditandai satu garis dan lima garis dikelompokkan. "
                f"Pada piktogram, setiap benda digambar satu gambar. Hitung tiap baris lalu bandingkan.")
    if st == 'sortir_kategori':
        return (f"Menyortir data berarti menempatkan setiap benda ke kategori yang sesuai sifatnya. "
                f"Apel masuk kategori buah, pensil masuk kategori alat tulis. "
                f"Tanyakan pada diri sendiri: benda ini termasuk jenis apa?")
    if st in ('data_turus', 'data_piktogram'):
        return (f"Data dalam tabel bisa diubah menjadi turus atau piktogram tanpa mengubah jumlahnya. "
                f"Banyaknya tanda yang kamu gambar harus sama dengan angka pada tabel, "
                f"dan setiap baris harus diberi label kategorinya.")
    # ── Fase B/C ────────────────────────────────────────────────────────────
    if st == 'b_unknown_add_sub_100':
        return ("Kalimat matematika dengan kotak kosong berarti ada satu bilangan yang "
                "belum diketahui. Gunakan hubungan penjumlahan atau pengurangan: "
                "jika a + ___ = b, maka ___ = b - a.")
    if st == 'b_place_value':
        return ("Setiap angka dalam bilangan punya nilai tergantung posisinya. "
                "Ratusan bernilai paling besar, lalu puluhan, lalu satuan. "
                "Contoh: 357 = 3 ratusan + 5 puluhan + 7 satuan.")
    if st == 'b_decimal_sense':
        return ("Bilangan desimal ditulis dengan koma. Angka di kanan koma menyatakan "
                "bagian dari satu: tempat pertama adalah persepuluhan (0,1), "
                "tempat kedua adalah perseratusan (0,01).")
    if st == 'c_place_value_1000000':
        return ("Bilangan besar dibaca dan ditulis dengan nilai tempat: jutaan, ratusan ribu, "
                "puluhan ribu, ribuan, ratusan, puluhan, satuan. "
                "Setiap posisi bernilai sepuluh kali posisi di sebelah kanannya.")
    if st == 'b_patterns_add_sub_100':
        return ("Pola bilangan mengikuti aturan yang sama terus-menerus. "
                "Temukan selisih antara dua bilangan berurutan - itu adalah aturan polanya. "
                "Terapkan aturan itu untuk melanjutkan atau melengkapi pola.")
    if st == 'b_multiples_factors':
        return ("Kelipatan suatu bilangan didapat dengan mengalikannya: kelipatan 4 adalah "
                "4, 8, 12, 16, ... Faktor adalah bilangan yang membagi habis: "
                "faktor 12 adalah 1, 2, 3, 4, 6, 12.")
    if st == 'c_operation_properties':
        return ("Sifat operasi membantu berhitung lebih cepat. Komutatif: urutan tidak "
                "mengubah hasil (a + b = b + a). Asosiatif: pengelompokan tidak mengubah "
                "hasil. Distributif: a x (b + c) = a*b + a*c.")
    if st == 'b_add_sub_1000':
        return ("Penjumlahan dan pengurangan bilangan tiga digit dikerjakan kolom per kolom: "
                "satuan dulu, lalu puluhan, lalu ratusan. "
                "Jika satuan lebih dari 9, simpan 1 ke puluhan; jika tidak cukup, pinjam dari puluhan.")
    if st == 'b_number_sense':
        return ("Membandingkan bilangan dimulai dari nilai tempat tertinggi. "
                "Jika ratusan sama, bandingkan puluhan; jika puluhan sama, bandingkan satuan. "
                "Gunakan simbol > (lebih besar), < (lebih kecil), atau = (sama).")
    if st == 'b_mult_div_100':
        return ("Perkalian adalah penjumlahan berulang: 4 x 3 = 4 + 4 + 4 = 12. "
                "Pembagian adalah kebalikannya: 12 / 4 = 3 karena 4 x 3 = 12. "
                "Hafal fakta dasar perkalian untuk mempercepat perhitungan.")
    if st == 'b_fraction_compare':
        return ("Membandingkan pecahan: jika penyebut sama, bandingkan pembilangnya. "
                "Jika pembilang sama, penyebut lebih kecil berarti pecahan lebih besar. "
                "Gunakan garis bilangan atau model luas area untuk membantu.")
    if st == 'b_data_analyze':
        return ("Membaca data berarti menemukan informasi dari tabel, diagram batang, "
                "atau piktogram. Perhatikan judul, label, dan skala. "
                "Bandingkan antar kategori untuk menjawab pertanyaan.")
    if st == 'b_shape_properties':
        return ("Bangun datar dikenali dari sisi dan sudutnya. "
                "Persegi: 4 sisi sama panjang, 4 sudut siku-siku. "
                "Segitiga: 3 sisi, 3 sudut. Lingkaran: tidak bersisi, tidak bersudut.")
    if st == 'b_compose_decompose_shapes':
        return ("Bangun datar bisa digabung menjadi bangun baru atau diurai menjadi bagian-bagian. "
                "Dua segitiga siku-siku yang sama bisa membentuk persegi panjang. "
                "Bayangkan potongan-potongannya digeser dan dirapatkan.")
    if st == 'b_measure_standard':
        return ("Panjang diukur dengan cm atau m; berat dengan gram atau kg; "
                "waktu dengan detik, menit, atau jam. "
                "Pilih satuan yang sesuai: gunakan cm untuk buku, m untuk ruangan.")
    if st == 'b_area_volume':
        return ("Luas adalah banyak petak satuan yang menutupi suatu bidang. "
                "Volume adalah banyak kubus satuan yang mengisi suatu ruang. "
                "Hitung dengan menjumlahkan atau mengalikan baris dan kolom.")
    if st == 'b_tenths_hundredths_percent':
        return ("Persepuluhan, perseratusan, dan persen adalah cara menyatakan bagian dari satu. "
                "0,1 = 1/10 = 10%; 0,01 = 1/100 = 1%. "
                "Persen artinya per seratus - 25% berarti 25 dari 100 bagian.")
    if st == 'b_equivalent_fractions':
        return ("Pecahan senilai menunjukkan bagian yang sama besar dengan lambang berbeda. "
                "1/2 = 2/4 = 3/6 = 4/8. "
                "Kalikan atau bagi pembilang dan penyebut dengan bilangan yang sama.")
    if st == 'b_money_thousands':
        return ("Uang digunakan untuk membeli dan menjual. Hitung total belanja dengan "
                "menjumlahkan harga semua barang. Uang kembalian = uang yang dibayarkan - total belanja.")
    if st == 'b_data_construct':
        return ("Membuat diagram berarti menggambar data dengan skala yang benar. "
                "Tentukan skala terlebih dahulu, lalu gambar batang atau simbol setinggi/sebanyak nilainya. "
                "Setiap kategori harus diberi label.")
    if st == 'b_unit_conversion':
        return ("Konversi satuan berarti mengubah dari satu satuan ke satuan lain dalam kelompok yang sama. "
                "1 m = 100 cm; 1 kg = 1.000 g; 1 jam = 60 menit. "
                "Kalikan saat turun satuan, bagi saat naik satuan.")
    if st == 'c_read_write_1000000':
        return ("Bilangan sampai satu juta ditulis dan dibaca berdasarkan nilai tempat. "
                "1.000.000 dibaca satu juta. Perhatikan titik pemisah ribuan. "
                "Nol penyisip tetap ditulis meski tidak ada nilainya di posisi tersebut.")
    if st == 'c_four_operations_100000':
        return ("Penjumlahan dan pengurangan bilangan besar dikerjakan kolom per kolom dari kanan. "
                "Perkalian dan pembagian dapat menggunakan cara bersusun. "
                "Periksa kembali dengan operasi kebalikannya.")
    if st == 'c_unknown_operations':
        return ("Mencari bilangan yang tidak diketahui menggunakan hubungan kebalikan operasi. "
                "Jika n + 45 = 120, maka n = 120 - 45. "
                "Jika n x 6 = 48, maka n = 48 / 6.")
    if st == 'c_multiples_factors':
        return ("Kelipatan persekutuan terkecil (KPK) adalah kelipatan terkecil yang sama untuk dua bilangan. "
                "Faktor persekutuan terbesar (FPB) adalah faktor terbesar yang sama. "
                "Gunakan pohon faktor atau daftar kelipatan/faktor untuk menemukannya.")
    if st == 'c_lcm_gcf':
        return ("KPK dan FPB ditemukan dengan cara faktorisasi prima. "
                "KPK: ambil semua faktor prima dengan pangkat tertinggi lalu kalikan. "
                "FPB: ambil faktor prima yang sama dengan pangkat terendah lalu kalikan.")
    if st == 'c_lcm_gcf_problems':
        return ("Soal cerita KPK: kapan dua kejadian bertemu lagi? Gunakan KPK. "
                "Soal cerita FPB: membagi menjadi kelompok sama besar? Gunakan FPB. "
                "Kenali kata kunci untuk memilih KPK atau FPB.")
    if st == 'c_fraction_compare':
        return ("Membandingkan pecahan paling mudah jika penyebutnya disamakan. "
                "Gunakan KPK penyebut sebagai penyebut bersama, lalu samakan penyebut. "
                "Setelah penyebut sama, bandingkan pembilangnya.")
    if st == 'c_fraction_add_sub':
        return ("Menjumlahkan dan mengurangkan pecahan: samakan penyebut terlebih dahulu. "
                "Jika penyebut sudah sama, jumlahkan atau kurangkan pembilangnya saja. "
                "Sederhanakan hasilnya jika bisa.")
    if st == 'c_fraction_mult_div':
        return ("Mengalikan pecahan: kalikan pembilang dengan pembilang, penyebut dengan penyebut. "
                "Membagi pecahan: kalikan dengan kebalikan pembagi (flip and multiply). "
                "Sederhanakan hasilnya.")
    if st == 'c_fraction_conversion':
        return ("Pecahan campuran diubah ke pecahan biasa: (penyebut x bagian bulat + pembilang) / penyebut. "
                "Desimal diubah ke pecahan: 0,25 = 25/100 = 1/4. "
                "Persen diubah ke desimal: 75% = 0,75.")
    if st == 'c_decimal_compare':
        return ("Membandingkan desimal: samakan jumlah angka di belakang koma dengan menambahkan nol. "
                "0,3 = 0,30; bandingkan 0,30 dengan 0,25 maka 30 > 25 maka 0,30 > 0,25. "
                "Angka di belakang koma tidak berarti lebih besar hanya karena lebih banyak digit.")
    if st == 'c_money':
        return ("Hitung total belanja dengan menjumlahkan semua harga. "
                "Diskon dikurangi dari harga asli. Kembalian = uang dibayar - total belanja. "
                "Periksa apakah uang yang dibayarkan cukup sebelum menghitung kembalian.")
    if st == 'c_multiplicative_patterns':
        return ("Pola perkalian bertumbuh dengan cara mengalikan. Cari rasio antara dua suku berurutan. "
                "Jika 2, 6, 18, 54 maka setiap suku dikali 3. "
                "Terapkan rasio yang sama untuk melanjutkan pola.")
    if st == 'c_pattern_neighbors':
        return ("Dalam barisan bilangan, setiap suku berhubungan dengan suku sebelum dan sesudahnya. "
                "Temukan aturan: selisih tetap (aritmetika) atau rasio tetap (geometri). "
                "Gunakan aturan itu untuk menemukan suku yang hilang.")
    if st == 'c_perimeter_area':
        return ("Keliling adalah jumlah panjang semua sisi bangun. "
                "Luas persegi panjang = panjang x lebar. Luas segitiga = 1/2 x alas x tinggi. "
                "Keliling dalam satuan panjang, luas dalam satuan kuadrat.")
    if st == 'c_time_conversion':
        return ("Konversi waktu: 1 jam = 60 menit; 1 menit = 60 detik; 1 hari = 24 jam. "
                "1 minggu = 7 hari; 1 bulan kira-kira 30 hari; 1 tahun = 12 bulan = 365 hari. "
                "Kalikan saat turun satuan, bagi saat naik satuan.")
    if st == 'c_clock_reading':
        return ("Jarum pendek menunjukkan jam, jarum panjang menunjukkan menit. "
                "Satu putaran penuh jarum panjang = 60 menit = 1 jam. "
                "Setiap angka pada jam mewakili 5 menit untuk jarum panjang.")
    if st == 'c_duration_concept':
        return ("Durasi adalah selang waktu antara waktu mulai dan waktu selesai. "
                "Durasi = waktu selesai - waktu mulai. "
                "Jika melewati tengah malam, tambahkan 24 jam pada waktu selesai.")
    if st == 'c_duration_problems':
        return ("Soal durasi: temukan waktu mulai, waktu selesai, atau lama kegiatan. "
                "Gunakan garis waktu untuk membantu. "
                "Waktu selesai = waktu mulai + durasi; waktu mulai = waktu selesai - durasi.")
    if st == 'c_angle_concept':
        return ("Sudut adalah bukaan antara dua garis yang bertemu di satu titik. "
                "Semakin besar bukaannya, semakin besar sudutnya. "
                "Sudut diukur dalam derajat; satu putaran penuh = 360 derajat.")
    if st == 'c_angle_types':
        return ("Sudut lancip kurang dari 90 derajat. Sudut siku-siku = 90 derajat. "
                "Sudut tumpul antara 90 dan 180 derajat. Sudut lurus = 180 derajat. "
                "Kenali jenis sudut dari besar bukaannya.")
    if st == 'c_measure_angles':
        return ("Busur derajat digunakan untuk mengukur sudut. "
                "Letakkan titik pusat busur di titik sudut, arahkan garis dasar ke satu kaki sudut. "
                "Baca derajat di mana kaki sudut yang lain memotong busur.")
    if st == 'c_unknown_angles':
        return ("Jumlah sudut dalam segitiga = 180 derajat. Jumlah sudut dalam segiempat = 360 derajat. "
                "Sudut yang saling berpelurus berjumlah 180 derajat. "
                "Gunakan hubungan ini untuk mencari sudut yang belum diketahui.")
    if st == 'c_angle_draw':
        return ("Menggambar sudut: buat satu garis sebagai kaki pertama, letakkan busur, "
                "tandai titik sesuai besar sudut yang diminta, lalu tarik garis ke titik tersebut. "
                "Beri label besar sudutnya.")
    if st == 'c_compose_decompose_3d':
        return ("Bangun ruang terdiri dari permukaan datar (sisi), rusuk, dan titik sudut. "
                "Kubus: 6 sisi, 12 rusuk, 8 titik sudut. Balok: serupa kubus tapi sisinya persegi panjang. "
                "Bangun ruang bisa diurai menjadi jaring-jaring.")
    if st == 'c_shape_characteristics':
        return ("Bangun datar dikelompokkan berdasarkan sisi sejajar, panjang sisi, dan jenis sudut. "
                "Jajar genjang: 2 pasang sisi sejajar. Trapesium: tepat 1 pasang sisi sejajar. "
                "Belah ketupat: 4 sisi sama panjang tapi sudut tidak harus siku-siku.")
    if st == 'c_spatial_views':
        return ("Bangun yang sama dapat terlihat berbeda dari arah pandang yang berbeda. "
                "Pandang dari depan, samping, dan atas memberikan tiga tampak yang berbeda. "
                "Bayangkan dirimu berada di posisi pengamat untuk menentukan tampak yang benar.")
    if st == 'c_grid_map':
        return ("Koordinat pada peta grid menunjukkan posisi: kolom (kanan-kiri) dulu, "
                "lalu baris (atas-bawah). Titik (3,2) berarti kolom 3, baris 2. "
                "Perpindahan ke kanan menambah kolom; ke atas menambah baris.")
    if st == 'c_data_analysis':
        return ("Analisis data berarti membaca, membandingkan, dan menafsirkan informasi dari grafik atau tabel. "
                "Perhatikan skala, judul, dan label. Mean (rata-rata) = jumlah semua data dibagi banyak data. "
                "Modus = nilai yang paling sering muncul.")
    if st == 'c_data_construct':
        return ("Membuat grafik: tentukan skala yang sesuai dengan rentang data, "
                "gambar batang atau titik sesuai nilai tiap kategori, beri judul dan label sumbu. "
                "Skala harus konsisten dan mulai dari nol.")
    if st == 'c_probability_scale':
        return ("Peluang menyatakan seberapa mungkin suatu kejadian terjadi. "
                "Skala peluang: mustahil (0) - mungkin (1/2) - pasti (1). "
                "Semakin dekat ke 1, semakin besar kemungkinannya.")
    if st == 'c_probability_compare':
        return ("Membandingkan peluang: hitung banyak cara kejadian bisa terjadi dibagi total kemungkinan. "
                "Jika ada 3 bola merah dari 10 bola, peluang merah = 3/10. "
                "Peluang lebih besar berarti kejadian lebih mungkin terjadi.")
    if st == 'c_ratio_language':
        return ("Rasio menyatakan perbandingan dua besaran. "
                "Rasio 3:5 dibaca tiga berbanding lima. "
                "Rasio bisa ditulis sebagai pecahan: 3/5.")
    if st == 'c_equivalent_ratio_table':
        return ("Rasio senilai seperti pecahan senilai: kalikan atau bagi kedua suku dengan bilangan yang sama. "
                "3:5 = 6:10 = 9:15. Tabel rasio membantu melihat pola perbandingan yang tetap.")
    if st == 'c_part_part_whole_ratio':
        return ("Rasio bagian-bagian-keseluruhan: jika bagian A : bagian B = 2:3, "
                "maka dari 5 bagian keseluruhan, A mendapat 2 dan B mendapat 3. "
                "Total bagian = jumlah suku rasio.")
    if st == 'c_ratio_word_problems':
        return ("Soal cerita rasio: temukan nilai satu bagian dulu. "
                "Total dibagi jumlah suku = nilai satu bagian. "
                "Kalikan nilai satu bagian dengan suku masing-masing untuk mendapat jawaban.")
    if st == 'c_proportion':
        return ("Proporsi adalah dua rasio yang senilai: a/b = c/d. "
                "Jika tiga nilai diketahui, cari yang keempat dengan perkalian silang: a x d = b x c. "
                "Periksa hasilnya dengan memastikan kedua rasio senilai.")
    if st == 'c_unit_rate':
        return ("Laju satuan menyatakan nilai per satu unit. "
                "Jika 5 buku seharga Rp25.000, harga per buku = Rp25.000 / 5 = Rp5.000. "
                "Gunakan laju satuan untuk membandingkan harga atau kecepatan.")
    raise TeksDidaktisTidakTerdaftar(
        f"soal_type {st!r} tidak punya penjelasan_konsep terdaftar. "
        f"Tambahkan cabangnya di _penjelasan_pgt(); jangan memakai teks generik, "
        f"sebab penjelasan konsep wajib terikat pada stimulus konkret soal "
        f"(TARGET_AKHIR.md butir B3, B4).")


def _penerapan_nyata_pyn(soal, st, operasi):
    """Teks penerapan_nyata yang anak terima SETELAH menjawab soal PYN."""
    a      = soal.get('a', '')
    b      = soal.get('b', '')

    if st == 'kumpulan_benda':
        return (f"Angka terakhir saat menghitung bukan hanya untuk benda terakhir—ia mewakili SEMUA benda. "
                f"Ini disebut prinsip kardinal. "
                f"Coba hitung benda-benda di sekitarmu dan ingat: angka terakhirmu adalah jawabannya!")
    if st == 'subitasi':
        return (f"Kemampuan mengenali jumlah benda sekaligus tanpa menghitung disebut subitasi. "
                f"Semakin sering berlatih, otak kita makin cepat mengenali pola. "
                f"Ahli matematika bisa subitasi sampai 7 benda sekaligus!")
    if st == 'angka_tunggal':
        return (f"Lambang angka yang kita pakai (0–9) disebut angka Hindu-Arab dan dipakai di seluruh dunia. "
                f"Di manapun kamu pergi, orang akan mengenal lambang-lambang angka ini!")
    if st == 'nama_bilangan':
        return (f"Nama bilangan berbeda-beda di setiap bahasa, tapi lambangnya sama di seluruh dunia. "
                f"'Lima' dalam bahasa Indonesia = 'five' dalam bahasa Inggris = '5' dalam lambang bilangan.")
    if st == 'kumpulan_kartu':
        return (f"Korespondensi satu-satu ada di kehidupan sehari-hari: "
                f"satu kursi untuk satu orang, satu nomor untuk satu rumah, satu nama untuk satu anak. "
                f"Ini adalah dasar dari semua pengkodean dan sistem penomoran!")
    if st == 'kartu_angka_tersebar':
        return (f"Mengurutkan bilangan berguna dalam kehidupan: nomor halaman buku, nomor antrian, "
                f"nomor rumah di jalan—semuanya pakai urutan bilangan. "
                f"Dapatkah kamu menemukan contoh urutan bilangan lain di sekitarmu?")
    if st in ('nilai_tempat_blok', 'tabel_nilai_tempat'):
        return (f"Nilai tempat sangat penting! Angka yang sama di posisi berbeda punya nilai berbeda: "
                f"angka '2' di posisi puluhan bernilai 20, tapi di posisi satuan bernilai 2. "
                f"Itulah kenapa kita harus hati-hati menulis angka di kolom yang tepat.")
    if st == 'number_bond':
        return (f"Number bond menunjukkan hubungan tiga bilangan sekaligus. "
                f"Jika kamu tahu total = {soal.get('total','...')}, "
                f"bagian_a = {soal.get('bagian_a','...')}, dan bagian_b = {soal.get('bagian_b_kosong','...')}, "
                f"maka kamu juga tahu {soal.get('bagian_a','')} + {soal.get('bagian_b_kosong','')} = {soal.get('total','')} "
                f"dan {soal.get('total','')} − {soal.get('bagian_a','')} = {soal.get('bagian_b_kosong','')}!")
    if st == 'kalimat_operasi':
        if operasi == 'penj':
            return (f"Penjumlahan bisa dilakukan dari kiri ke kanan ATAU kanan ke kiri—hasilnya sama! "
                    f"{a} + {b} = {soal.get('hasil','')} dan {b} + {a} = {soal.get('hasil','')} juga. "
                    f"Ini disebut sifat komutatif penjumlahan.")
        return (f"Berbeda dari penjumlahan, pengurangan tidak bisa dibalik. "
                f"{a} − {b} = {soal.get('hasil','')} tapi {b} − {a} tidak sama dengan itu. "
                f"Itulah kenapa urutan angka dalam pengurangan sangat penting!")
    if st in ('dua_kumpulan_operasi', 'kalimat_nb_operasi'):
        op = soal.get('operasi', operasi)
        if op == 'penj':
            return (f"Penjumlahan ada di mana-mana! Ketika kamu kumpulkan mainan, hitung teman yang hadir, "
                    f"atau tambahkan uang jajanmu—kamu sedang melakukan penjumlahan.")
        return (f"Pengurangan juga ada di mana-mana! Ketika kamu memakan sebagian cemilanmu, "
                f"memberikan sebagian pensilmu, atau menghitung berapa yang tersisa dari uang sakumu.")
    if st == 'kumpulan_coret':
        return (f"Model coretan membantu kita 'melihat' pengurangan. "
                f"Nanti kamu akan bisa menghitung pengurangan di kepala tanpa perlu menggambar—"
                f"ini disebut hitung mental. Latihan terus agar semakin mahir!")
    if st == 'teks_cerita_nonrutin':
        return ("Masalah dua langkah dapat diselesaikan dengan mengikuti perubahan "
                "secara berurutan. Tandai jumlah awal, tambahkan benda yang "
                "didapatkan, lalu kurangi benda yang diberikan. Strategi yang "
                "kamu susun membantu memeriksa bahwa hasilnya sesuai cerita.")
    if st in ('teks_cerita', 'teks_cerita_tulis'):
        return (f"Matematika ada di mana-mana dalam cerita kehidupan! "
                f"Ketika menghitung uang jajan, menghitung teman yang datang, atau berbagi makanan—"
                f"kamu sedang menggunakan operasi hitung. "
                f"Coba buat cerita sendiri yang melibatkan angka-angka!")
    if st == 'kalimat_kotak':
        return (f"Mencari angka yang tidak diketahui adalah dasar aljabar yang akan kamu pelajari nanti. "
                f"Di sekolah menengah, kotak kosong ini akan menjadi huruf 'x' atau 'n'. "
                f"Kamu sudah mulai berpikir seperti ahli matematika!")
    if st in ('pecahan_benda', 'pecahan_kumpulan'):
        pb   = soal.get('pembagi', 2)
        nama = "setengah" if pb == 2 else "seperempat"
        return (f"Pecahan ada di kehidupan sehari-hari! "
                f"{nama.capitalize()} roti, {nama} gelas air, {nama} jam—semuanya adalah pecahan. "
                f"Kunci utamanya selalu sama: bagian-bagiannya HARUS sama besar.")
    if st == 'pola_buat':
        return (f"Membuat pola sendiri adalah pekerjaan perancang! Perancang kain batik, "
                f"pemasang ubin, dan penata taman semuanya menetapkan aturan lebih dahulu, "
                f"lalu menerapkannya berulang-ulang. "
                f"Cobalah membuat aturan polamu sendiri, lalu minta orang lain menebaknya.")
    if st in ('pola_visual', 'pola_salin', 'pola_lanjut', 'pola_lengkap',
              'atribut_pola', 'atribut_lanjut'):
        return (f"Pola ada di alam dan seni! Motif batik, susunan bata dinding, ritme lagu, "
                f"pergantian siang dan malam—semuanya adalah pola. "
                f"Otak kita sangat pandai mengenali pola, dan itu adalah kekuatan matematika!")
    if st == 'sortir_atribut':
        return (f"Mengelompokkan sangat berguna dalam kehidupan! "
                f"Di supermarket, semua buah di satu tempat dan semua susu di tempat lain—"
                f"itu adalah pengelompokan berdasarkan atribut. "
                f"Dapatkah kamu menemukan contoh pengelompokan lain di sekitarmu?")
    if st == 'neraca_seimbang':
        return (f"Tanda '=' disebut tanda kesamaan dan berarti 'sama nilainya'. "
                f"Kita pakai konsep kesamaan saat membagi sesuatu secara adil atau menukar barang "
                f"dengan nilai yang setara. Kesamaan adalah dasar dari keadilan!")
    if st == 'neraca_operasi':
        return (f"Kalimat matematika adalah pernyataan kebenaran. "
                f"Kita bisa mengecek kebenarannya seperti neraca: "
                f"jika kedua sisi seimbang, kalimatnya benar. "
                f"Ini adalah cara berpikir logis yang sangat berguna!")
    if st in ('bangun_datar_grid', 'benda_bangun_datar', 'bangun_berlabel'):
        return (f"Bangun datar ada di sekitar kita! Roda = lingkaran, pintu = persegi panjang, "
                f"atap rumah = segitiga, ubin lantai = persegi. "
                f"Dapatkah kamu menemukan bangun datar lain di sekitarmu?")
    if st in ('perbandingan_panjang', 'neraca_miring'):
        return (f"Membandingkan panjang dan berat adalah dasar pengukuran. "
                f"Nanti kita akan pakai penggaris dan timbangan untuk mendapatkan angka pastinya. "
                f"Ketika kita punya angka pastinya, kita bisa membandingkan benda yang tidak ada di depan kita!")
    if st in ('pengukuran_hitung', 'pengukuran_acuan'):
        return (f"Itulah kenapa kita butuh satuan baku seperti meter dan kilogram: "
                f"agar pengukuran bisa dibandingkan antar orang. "
                f"Jengkal setiap orang berbeda-beda, tapi 1 meter sama untuk semua orang di seluruh dunia!")
    if st == 'pengukuran_cara':
        return (f"Cara mengukur yang cermat menentukan segalanya. Tukang kayu yang menyisakan celah "
                f"saat mengukur akan memotong papan terlalu pendek, dan penjahit yang menimpakan "
                f"meteran akan membuat baju kekecilan. Ketelitian cara sama pentingnya dengan hitungannya!")
    if st == 'neraca_satuan':
        return (f"Neraca dua sisi adalah alat timbang tertua di dunia, dipakai pedagang ribuan tahun "
                f"sebelum ada timbangan digital. Prinsipnya tetap sama sampai hari ini: "
                f"seimbang berarti sama berat.")
    if st in ('perkiraan_panjang', 'perkiraan_berat'):
        return (f"Mengestimasi adalah keterampilan yang dipakai setiap hari: menakar apakah lemari "
                f"muat di sudut ruangan, atau apakah tas masih sanggup dibawa. "
                f"Insinyur pun memulai setiap rancangan dengan perkiraan sebelum menghitung tepat!")
    if st == 'dua_neraca':
        return (f"Membandingkan secara tidak langsung menggunakan acuan disebut sifat transitif. "
                f"'Jika A > B dan B > C, maka A > C.' "
                f"Prinsip ini dipakai dalam matematika, logika, dan bahkan dalam kehidupan sehari-hari!")
    if st == 'teks_pecahan':
        return (f"Membagi rata adalah matematika keadilan! "
                f"Ketika membagi kue dengan adil kepada teman-temanmu, "
                f"kamu sedang menggunakan konsep pecahan. "
                f"Pastikan setiap bagian sama banyaknya agar semua senang!")
    if st == 'perbandingan_angka':
        return (f"Simbol >, <, = dipakai setiap hari tanpa disadari! "
                f"'Harga di toko A lebih murah (<)' atau 'jumlahnya sama (=)'—"
                f"semuanya adalah perbandingan bilangan. "
                f"Dapatkah kamu menemukan contoh perbandingan lain di sekitarmu?")
    if st == 'urutan_angka':
        return (f"Mengurutkan sangat berguna dalam kehidupan: nomor halaman buku, nomor antrian, "
                f"nomor rumah di jalan—semuanya pakai urutan bilangan. "
                f"Komputer pun bekerja dengan mengurutkan data agar bisa dicari dengan cepat!")
    if st == 'perbandingan':
        return (f"Membandingkan banyaknya benda adalah dasar dari berpikir kritis. "
                f"Ketika berbelanja ('mana yang lebih banyak?'), membagi makanan ('sudah sama?'), "
                f"atau bermain ('siapa yang punya lebih banyak?')—kamu menggunakan perbandingan!")
    if st == 'kalimat_bersesuaian':
        return (f"Hubungan kebalikan ini dipakai setiap hari! Saat kamu membayar Rp8.000 dengan "
                f"uang Rp10.000, kamu memakai 10 − 8 = 2 untuk tahu kembaliannya. "
                f"Kasir pun memakai hubungan yang sama untuk memeriksa hitungannya.")
    if st == 'pecahan_gambar_tulis':
        return (f"Simbol pecahan ada di mana-mana: resep kue menulis 1/2 gelas gula, "
                f"papan jalan menulis 1/4 kilometer. "
                f"Sekali kamu bisa menuliskannya, kamu bisa membaca resep dan petunjuk apa pun!")
    if st in ('bangun_koleksi', 'bangun_ruang_koleksi'):
        return (f"Mengelompokkan benda menurut bentuknya dipakai di toko bangunan, pabrik, dan "
                f"bahkan di dapur saat menata wadah. "
                f"Komputer pun mengenali bentuk dengan cara yang mirip ketika membaca foto!")
    if st == 'bangun_susun':
        return (f"Menyusun bangun adalah dasar dari ubin lantai, motif batik, dan permainan tangram. "
                f"Tukang memasang keramik dengan prinsip yang sama: keping-keping kecil "
                f"disatukan rapat hingga menutup seluruh ruangan.")
    if st == 'bangun_bagi':
        return (f"Menguraikan bangun berguna saat membagi kue, memotong kertas, atau menghitung "
                f"luas ruangan yang bentuknya tidak biasa—dipecah dulu menjadi bentuk sederhana. "
                f"Arsitek memakai cara ini setiap hari.")
    if st in ('bangun_ruang_grid', 'bangun_ruang_benda'):
        return (f"Bangun ruang ada di seluruh rumahmu: kaleng, kotak sereal, topi pesta, bola. "
                f"Pabrik memilih bentuk tertentu dengan alasan—kotak mudah ditumpuk, "
                f"bola mudah menggelinding. Bentuk selalu punya guna!")
    if st in ('bangun_ruang_berlabel', 'bangun_ruang_detail', 'bangun_ruang_ciri'):
        return (f"Mengenali unsur bangun ruang dipakai insinyur saat merancang kemasan: "
                f"berapa permukaan yang harus dicetak, berapa rusuk yang harus dilipat. "
                f"Kardus yang kamu buka hari ini dirancang dengan hitungan seperti itu!")
    if st == 'posisi_relatif':
        return (f"Menjelaskan posisi adalah keterampilan sehari-hari: menunjukkan jalan kepada tamu, "
                f"menyebutkan letak barang yang dicari ibu, atau membaca peta. "
                f"Pilot dan nahkoda pun bekerja dengan acuan posisi yang jelas.")
    if st == 'denah_grid':
        return (f"Petunjuk arah dan langkah dipakai saat membaca denah sederhana, mengikuti peta taman, "
                f"atau mencari tempat di lingkungan sekitar. Kita mulai dari satu lokasi, lalu mengikuti "
                f"arah dengan teliti sampai tiba di tujuan.")
    if st == 'durasi_aktivitas':
        return (f"Membandingkan lama kegiatan menolongmu mengatur hari: mana yang dikerjakan dulu, "
                f"cukupkah waktu sebelum berangkat sekolah. "
                f"Inilah awal dari keterampilan mengatur waktu yang dipakai sepanjang hidup.")
    if st == 'turus_piktogram':
        return (f"Turus dipakai petugas yang menghitung penonton atau kendaraan yang lewat, "
                f"dan piktogram dipakai koran serta buku untuk menyajikan angka agar mudah dibaca. "
                f"Grafik di berita yang kamu lihat lahir dari gagasan sederhana ini!")
    if st == 'sortir_kategori':
        return (f"Menyortir data adalah pekerjaan nyata: perpustakaan menata buku menurut jenisnya, "
                f"supermarket menata barang per rak, dan surel memisahkan pesan penting. "
                f"Semuanya memakai pengelompokan menurut kategori!")
    if st in ('data_turus', 'data_piktogram'):
        return (f"Menyajikan data adalah inti pekerjaan peneliti dan jurnalis. "
                f"Angka yang berbaris panjang sulit dipahami, tetapi begitu digambar, "
                f"polanya langsung terlihat. Itulah kekuatan menyajikan data dengan baik!")
    # ── Fase B/C ────────────────────────────────────────────────────────────
    if st == 'b_unknown_add_sub_100':
        return ("Mencari bilangan yang tidak diketahui adalah dasar aljabar. "
                "Di toko, kita sering berpikir: uang saya Rp50.000, harganya Rp29.000, "
                "kembalian saya berapa? - itu persis cara kerja kalimat ___ + 29 = 50!")
    if st == 'b_place_value':
        return ("Nilai tempat dipakai setiap hari: nomor rumah, nomor halaman, harga barang. "
                "Angka 3 di harga Rp300 dan Rp30 punya arti yang sangat berbeda karena posisinya!")
    if st == 'b_decimal_sense':
        return ("Desimal ada di mana-mana: harga Rp12.500 berarti 12 ribu lebih setengah ribu. "
                "Suhu 36,5 derajat, berat 2,3 kg, tinggi 1,25 m - semuanya memakai desimal. "
                "Kamu sudah bisa membaca angka-angka penting dalam kehidupan nyata!")
    if st == 'c_place_value_1000000':
        return ("Bilangan besar dipakai untuk menyebut jarak (km), penduduk kota, atau harga rumah. "
                "Jakarta berpenduduk sekitar 10 juta jiwa - kamu sudah bisa membaca angka itu! "
                "Nilai tempat adalah kunci membaca semua bilangan, sebesar apapun.")
    if st == 'b_patterns_add_sub_100':
        return ("Pola bilangan ada di tabel perkalian, jadwal bus, atau tagihan listrik bulanan. "
                "Kalender juga adalah pola: tanggal bertambah 7 setiap minggu. "
                "Otak yang terlatih mengenali pola bisa memperkirakan hal-hal dengan lebih cepat!")
    if st == 'b_multiples_factors':
        return ("Kelipatan dan faktor berguna dalam kehidupan nyata: "
                "membagi kue sama rata, mengatur jadwal yang bertemu, mengemas barang dalam kotak. "
                "FPB dan KPK adalah alat untuk menyelesaikan masalah pembagian adil dan penjadwalan!")
    if st == 'c_operation_properties':
        return ("Sifat operasi membuat perhitungan lebih cepat. "
                "Di kepala: 25 x 4 = 100 karena 4 x 25 = 100. "
                "Kasir, akuntan, dan programmer semuanya memanfaatkan sifat-sifat ini setiap hari!")
    if st == 'b_add_sub_1000':
        return ("Penjumlahan dan pengurangan ratusan dipakai saat berbelanja, menabung, atau menghitung skor. "
                "Jika kamu punya Rp800 dan membeli sesuatu seharga Rp350, kamu bisa hitung sendiri kembaliannya!")
    if st == 'b_number_sense':
        return ("Memperkirakan dan membandingkan bilangan sangat berguna: "
                "apakah uangku cukup? Mana yang lebih jauh? Produk mana yang lebih berat? "
                "Kepekaan bilangan membuatmu lebih cepat mengambil keputusan sehari-hari.")
    if st == 'b_mult_div_100':
        return ("Perkalian dan pembagian ada di mana-mana: membagi pizza sama rata, "
                "menghitung total jika membeli beberapa buah dengan harga satuan yang sama. "
                "Hafalan fakta perkalian adalah investasi otak yang sangat berguna seumur hidup!")
    if st == 'b_fraction_compare':
        return ("Pecahan ada dalam resep masak, ukuran kain, dan diskon toko. "
                "Diskon setengah lebih besar dari diskon seperempat - kamu sudah bisa membuktikannya! "
                "Memahami pecahan membuatmu lebih pintar berbelanja dan memasak.")
    if st == 'b_data_analyze':
        return ("Membaca data adalah keterampilan abad 21 yang sangat penting. "
                "Grafik cuaca, hasil pemilu, perkembangan ekonomi - semua disajikan dalam grafik. "
                "Orang yang bisa membaca data dengan benar tidak mudah ditipu oleh angka yang menyesatkan!")
    if st == 'b_shape_properties':
        return ("Bangun datar ada di sekitar kita: ubin lantai persegi, atap segitiga, roda lingkaran. "
                "Arsitek dan desainer mempelajari sifat bangun untuk membuat bangunan yang kuat dan indah. "
                "Kamu sudah mulai berpikir seperti seorang arsitek!")
    if st == 'b_compose_decompose_shapes':
        return ("Menggabung dan mengurai bangun adalah dasar dari origami, puzzle, dan desain grafis. "
                "Seniman dan insinyur menguraikan bentuk kompleks menjadi bangun-bangun sederhana. "
                "Tangram, permainan susun bentuk kuno dari China, sepenuhnya tentang konsep ini!")
    if st == 'b_measure_standard':
        return ("Satuan baku memastikan semua orang berbicara dalam bahasa yang sama. "
                "Tanpa satuan baku, resep masak, peta, dan obat tidak bisa dipercaya. "
                "Ilmuwan di seluruh dunia memakai sistem metrik yang sama persis untuk ini!")
    if st == 'b_area_volume':
        return ("Luas dipakai untuk menghitung cat tembok, ubin lantai, atau lahan pertanian. "
                "Volume dipakai untuk menghitung isi aquarium, kotak kemasan, atau tangki air. "
                "Tukang dan arsitek menghitung luas dan volume sebelum mulai bekerja!")
    if st == 'b_tenths_hundredths_percent':
        return ("Persen dipakai hampir di semua bidang: diskon belanja, kadar gizi, bunga tabungan. "
                "50% lebih hemat di papan toko artinya harganya tinggal setengah. "
                "Memahami persen adalah kunci agar tidak tertipu promosi yang menyesatkan!")
    if st == 'b_equivalent_fractions':
        return ("Pecahan senilai dipakai saat menyederhanakan atau menyamakan satuan. "
                "Setengah jam = 30 menit; tiga perempat kg = 750 gram - itu semua pecahan senilai dalam kehidupan nyata. "
                "Resep masak sering mengubah takaran dengan menggunakan prinsip pecahan senilai!")
    if st == 'b_money_thousands':
        return ("Menghitung uang adalah salah satu keterampilan matematika paling praktis. "
                "Setiap kali belanja, kamu menggunakan penjumlahan, pengurangan, dan pembandingan harga. "
                "Anak yang pandai menghitung uang tidak mudah mendapat kembalian yang salah!")
    if st == 'b_data_construct':
        return ("Membuat grafik adalah cara menyampaikan data agar mudah dipahami. "
                "Jurnalis, ilmuwan, dan pengusaha membuat grafik untuk presentasi mereka. "
                "Grafik yang baik bisa mengubah angka membosankan menjadi cerita yang menarik!")
    if st == 'b_unit_conversion':
        return ("Konversi satuan dipakai setiap hari: mengubah resep dari gram ke kg, "
                "jarak dari km ke m, atau waktu dari jam ke menit. "
                "Pilot, koki, dan dokter semuanya sangat teliti dengan konversi satuan!")
    if st == 'c_read_write_1000000':
        return ("Bilangan jutaan ada di berita ekonomi, sensus penduduk, dan anggaran sekolah. "
                "Indonesia berpenduduk sekitar 270 juta jiwa - sekarang kamu bisa membaca angka itu! "
                "Memahami bilangan besar adalah kunci membaca berita dengan lebih cerdas.")
    if st == 'c_four_operations_100000':
        return ("Empat operasi adalah fondasi semua matematika. Komputer pun pada dasarnya "
                "hanya melakukan penjumlahan, pengurangan, perkalian, dan pembagian miliaran kali per detik. "
                "Kamu sedang melatih kemampuan yang sama dengan yang dilakukan mesin terpintar di dunia!")
    if st == 'c_unknown_operations':
        return ("Mencari bilangan yang tidak diketahui adalah inti aljabar - matematika SMP dan SMA. "
                "Di kehidupan nyata: Berapa lama perjalanan jika jarak 240 km dengan kecepatan 60 km/jam? "
                "Kamu sudah berpikir aljabar tanpa sadar!")
    if st == 'c_multiples_factors':
        return ("KPK dan FPB dipakai untuk mengatur jadwal, membagi barang secara adil, dan musik. "
                "Dua lampu lalu lintas yang bergantian setiap 30 dan 45 detik - kapan keduanya hijau serentak? "
                "Jawabannya adalah KPK(30,45)!")
    if st == 'c_lcm_gcf':
        return ("Faktorisasi prima adalah cara memandang bilangan dari bahan pembentuknya. "
                "Seperti resep masak, setiap bilangan punya bahan-bahan prima tersendiri. "
                "Ahli kriptografi (pembuat sandi) memanfaatkan faktorisasi prima untuk mengamankan data internet!")
    if st == 'c_lcm_gcf_problems':
        return ("KPK dan FPB muncul di banyak masalah nyata: "
                "kapan dua peristiwa bertemu lagi, bagaimana membagi barang sama rata, "
                "atau bagaimana mengatur ubin berbeda ukuran agar menutupi lantai tanpa sisa.")
    if st == 'c_fraction_compare':
        return ("Membandingkan pecahan berguna saat memilih penawaran terbaik: "
                "mana lebih banyak, 2/3 pizza atau 3/4 pizza? "
                "Dokter, apoteker, dan koki sangat teliti dalam membandingkan pecahan untuk dosis dan resep.")
    if st == 'c_fraction_add_sub':
        return ("Menjumlahkan dan mengurangkan pecahan ada dalam kehidupan nyata: "
                "tiga perempat jam ditambah setengah jam berapa menit? "
                "Kamu sudah bisa menjawab soal yang dihadapi koki dan insinyur setiap hari!")
    if st == 'c_fraction_mult_div':
        return ("Mengalikan dan membagi pecahan ada dalam skala resep masak: "
                "jika resep untuk 4 orang butuh tiga perempat kg gula, untuk 2 orang butuh setengahnya. "
                "Koki profesional melakukan ini setiap hari!")
    if st == 'c_fraction_conversion':
        return ("Konversi antara pecahan, desimal, dan persen memudahkan perbandingan. "
                "Diskon 25% = 0,25 = 1/4; artinya harga turun seperempatnya. "
                "Memahami ketiganya sekaligus membuatmu jauh lebih cepat menghitung di kepala.")
    if st == 'c_decimal_compare':
        return ("Membandingkan desimal penting dalam pengukuran presisi: kecepatan 9,8 m/s vs 10,2 m/s, "
                "atau nilai 8,75 vs 8,5. "
                "Atlet, ilmuwan, dan insinyur membandingkan desimal untuk menentukan rekor dan standar kualitas.")
    if st == 'c_money':
        return ("Mengelola uang adalah keterampilan hidup yang nyata. "
                "Diskon, pajak, dan harga satuan semuanya membutuhkan operasi yang sudah kamu kuasai. "
                "Anak yang pandai matematika uang tidak mudah tertipu harga yang tampak murah tapi sebenarnya mahal!")
    if st == 'c_multiplicative_patterns':
        return ("Pola perkalian ada dalam bunga majemuk, pertumbuhan bakteri, dan piramida populasi. "
                "Jika uang kamu digandakan setiap tahun, dalam 10 tahun menjadi lebih dari seribu kali lipat! "
                "Ini disebut pertumbuhan eksponensial - salah satu konsep terpenting dalam sains dan ekonomi.")
    if st == 'c_pattern_neighbors':
        return ("Barisan bilangan ada dalam musik (ketukan), arsitektur (pola bata), "
                "dan pemrograman (loop). "
                "Ilmuwan komputer menulis barisan bilangan untuk membuat animasi dan efek visual di film!")
    if st == 'c_perimeter_area':
        return ("Keliling dan luas dipakai saat memagar kebun, menghitung cat tembok, atau membeli karpet. "
                "Arsitek menghitung luas setiap ruangan untuk menentukan bahan yang dibutuhkan. "
                "Sekarang kamu sudah bisa membantu menghitung kebutuhan material rumah!")
    if st == 'c_time_conversion':
        return ("Konversi waktu dipakai dalam jadwal penerbangan, resep masak, dan rekaman musik. "
                "Lagu berdurasi 3 menit 45 detik = 225 detik - kamu sudah bisa menghitungnya! "
                "Sutradara film menghitung setiap detik untuk menyesuaikan durasi iklan.")
    if st == 'c_clock_reading':
        return ("Membaca jam adalah keterampilan dasar hidup mandiri. "
                "Semua jadwal - kereta, sekolah, pertandingan - menggunakan waktu. "
                "Di era digital, memahami jam analog tetap penting karena banyak negara masih menggunakannya.")
    if st == 'c_duration_concept':
        return ("Menghitung durasi berguna untuk merencanakan perjalanan, memasak, dan berolahraga. "
                "Jika berangkat pukul 07.15 dan perjalanan 45 menit, sampai pukul berapa? "
                "Pilot dan masinis menghitung durasi dengan sangat teliti untuk keselamatan penumpang.")
    if st == 'c_duration_problems':
        return ("Masalah durasi ada di setiap jadwal dan rencana. "
                "Event organizer menghitung durasi setiap acara agar tidak mundur. "
                "Dokter menghitung interval obat berdasarkan durasi kerja obat - akurasi waktu bisa menyelamatkan nyawa!")
    if st == 'c_angle_concept':
        return ("Sudut ada di mana-mana: sudut jalan, sudut atap rumah, sudut pandang kamera. "
                "Tukang kayu mengukur sudut untuk memastikan sambungan pas. "
                "Pilot dan navigator menggunakan sudut untuk menentukan arah penerbangan!")
    if st == 'c_angle_types':
        return ("Jenis sudut dipakai dalam desain: sudut lancip untuk atap yang runcing agar hujan mengalir, "
                "sudut siku-siku untuk dinding yang tegak lurus lantai. "
                "Tanpa memahami sudut, bangunan tidak akan berdiri kokoh!")
    if st == 'c_measure_angles':
        return ("Mengukur sudut dengan busur adalah keterampilan teknik yang nyata. "
                "Insinyur, surveyor tanah, dan arsitek mengukur sudut untuk memastikan konstruksi presisi. "
                "Busur derajat adalah alat yang sama yang dipakai arsitek ribuan tahun lalu!")
    if st == 'c_unknown_angles':
        return ("Mencari sudut yang tidak diketahui dipakai dalam desain mekanik dan robotik. "
                "Lengan robot diprogram dengan sudut-sudut yang tepat agar bisa mengambil dan meletakkan benda. "
                "Kamu sedang mempelajari matematika yang sama yang ada di pabrik otomatis!")
    if st == 'c_angle_draw':
        return ("Menggambar sudut adalah keterampilan teknis gambar (drafting). "
                "Sebelum komputer, semua bangunan dan mesin dirancang dengan busur dan penggaris. "
                "Desainer game dan animator masih menggunakan konsep sudut untuk gerakan karakter!")
    if st == 'c_compose_decompose_3d':
        return ("Jaring-jaring bangun ruang adalah dasar desain kemasan produk. "
                "Kotak susu, bungkus coklat, dan dus sepatu semuanya dimulai dari jaring-jaring. "
                "Desainer kemasan menggambar jaring-jaring dulu sebelum mencetak kotak yang kamu pegang!")
    if st == 'c_shape_characteristics':
        return ("Sifat bangun datar dipakai dalam arsitektur dan seni. "
                "Jajar genjang dipakai di atap dan jembatan karena kekuatannya. "
                "Seni Islam (arabesk) dan seni Jawa (batik) penuh dengan bangun-bangun bersifat simetris!")
    if st == 'c_spatial_views':
        return ("Memvisualisasikan dari berbagai sudut pandang adalah keterampilan spasial yang langka. "
                "Arsitek, sculptor, dan perancang 3D sangat mengandalkan kemampuan ini. "
                "Game 3D dan film animasi dibuat oleh orang yang sangat terlatih melihat benda dari berbagai arah!")
    if st == 'c_grid_map':
        return ("Koordinat peta dipakai dalam GPS, game, dan fotografi udara (drone). "
                "Google Maps mengandalkan sistem koordinat untuk menunjukkan lokasi tepat. "
                "Kapten kapal dan pilot navigasi menggunakan koordinat untuk tidak tersesat di lautan!")
    if st == 'c_data_analysis':
        return ("Analisis data adalah keterampilan abad 21 paling dicari. "
                "Data scientist, ekonom, dan dokter membaca data setiap hari untuk mengambil keputusan. "
                "Vaksin disetujui berdasarkan analisis data ribuan pasien - matematika bisa menyelamatkan jutaan nyawa!")
    if st == 'c_data_construct':
        return ("Membuat grafik yang baik adalah cara berbicara dengan data. "
                "Jurnalis data, ilmuwan, dan manajer bisnis membuat grafik untuk meyakinkan orang lain. "
                "Grafik yang menyesatkan bisa memanipulasi - kamu yang bisa membuat grafik benar adalah penjaga kebenaran!")
    if st == 'c_probability_scale':
        return ("Peluang dipakai di cuaca (kemungkinan hujan 70%), asuransi, dan permainan. "
                "Ahli cuaca tidak memprediksi dengan pasti - mereka menghitung peluang berdasarkan data. "
                "Memahami peluang membuatmu tidak mudah percaya jaminan 100% yang tidak mungkin ada!")
    if st == 'c_probability_compare':
        return ("Membandingkan peluang adalah dasar pengambilan keputusan cerdas. "
                "Perusahaan asuransi menghitung peluang kecelakaan untuk menetapkan premi. "
                "Pemain catur dan poker terbaik selalu menghitung peluang sebelum melangkah!")
    if st == 'c_ratio_language':
        return ("Rasio ada dalam resep masak (3 bagian tepung : 1 bagian gula), "
                "campuran beton (semen : pasir : kerikil = 1:2:3), dan peta (skala 1:50.000). "
                "Kamu sudah memahami bahasa yang dipakai arsitek, koki, dan insinyur!")
    if st == 'c_equivalent_ratio_table':
        return ("Tabel rasio dipakai untuk menskala resep, membuat campuran, dan menghitung harga massal. "
                "Jika 2 kg buah seharga Rp10.000, berapa 7 kg? Tabel rasio menjawabnya seketika. "
                "Pemilik toko dan pengusaha katering menggunakan tabel ini setiap hari!")
    if st == 'c_part_part_whole_ratio':
        return ("Rasio bagian-keseluruhan dipakai untuk menghitung porsi, bagi hasil, dan campuran. "
                "Jika keuntungan dibagi dengan rasio 2:3, kamu dapat menghitung bagian masing-masing. "
                "Hukum waris, bagi hasil usaha, dan resep campuran semuanya menggunakan konsep ini!")
    if st == 'c_ratio_word_problems':
        return ("Soal rasio muncul dalam kehidupan nyata: "
                "mencampur cat, membagi warisan, atau menghitung bahan untuk jumlah porsi berbeda. "
                "Ahli gizi menghitung rasio karbohidrat, protein, dan lemak dalam setiap menu makanan!")
    if st == 'c_proportion':
        return ("Proporsi adalah dasar dari penskalaan: membuat miniatur, "
                "memperbesar foto, atau menghitung resep untuk lebih banyak orang. "
                "Peta, maket bangunan, dan model mainan semuanya dibuat dengan proporsi yang tepat!")
    if st == 'c_unit_rate':
        return ("Laju satuan memudahkan perbandingan: mana lebih hemat, beli 3 pcs seharga Rp9.000 "
                "atau 5 pcs seharga Rp14.000? Hitung harga per pcs untuk menjawabnya. "
                "Konsumen cerdas selalu menghitung harga per unit sebelum membeli!")
    raise TeksDidaktisTidakTerdaftar(
        f"soal_type {st!r} tidak punya penerapan_nyata terdaftar. "
        f"Tambahkan cabangnya di _penerapan_nyata_pyn(); jangan memakai teks generik, "
        f"sebab penerapan nyata wajib berupa tugas konkret memakai angka soal "
        f"(TARGET_AKHIR.md butir C3, C4).")


_STIMULUS_TYPE = {
    'kumpulan_benda':    'Gambar',
    'subitasi':          'Gambar',
    'perbandingan':      'Gambar',
    'angka_tunggal':     'Lambang bilangan',
    'nama_bilangan':     'Lambang bilangan',
    'kumpulan_kartu':    'Gambar',
    'kartu_angka_tersebar': 'Lambang bilangan',
    'nilai_tempat_blok': 'Gambar',
    'number_bond':       'Gambar',
    'tabel_nilai_tempat':'Gambar',
    'kalimat_operasi':   'Kalimat matematika',
    'dua_kumpulan_operasi': 'Gambar',
    'kalimat_nb_operasi':'Kalimat matematika',
    'kumpulan_coret':    'Gambar',
    'teks_cerita':       'Teks cerita',
    'teks_cerita_tulis': 'Teks cerita',
    'teks_cerita_nonrutin': 'Teks cerita',
    'kalimat_kotak':     'Kalimat matematika',
    'pecahan_benda':     'Gambar',
    'pecahan_kumpulan':  'Gambar',
    'pecahan_gambar_tulis': 'Kombinasi',
    'pola_visual':       'Gambar',
    'pola_salin':        'Gambar',
    'pola_lanjut':       'Gambar',
    'pola_lengkap':      'Gambar',
    'pola_buat':         'Kombinasi',
    'atribut_pola':      'Gambar',
    'sortir_atribut':    'Gambar',
    'atribut_lanjut':    'Gambar',
    'neraca_seimbang':   'Gambar',
    'neraca_operasi':    'Gambar',
    'bangun_datar_grid': 'Gambar',
    'benda_bangun_datar':'Gambar',
    'bangun_berlabel':   'Gambar',
    'perbandingan_panjang': 'Gambar',
    'pengukuran_cara':   'Gambar',
    'pengukuran_hitung': 'Gambar',
    'pengukuran_acuan':  'Gambar',
    'neraca_satuan':     'Gambar',
    'perkiraan_panjang': 'Gambar',
    'perkiraan_berat':   'Gambar',
    'neraca_miring':     'Gambar',
    'dua_neraca':        'Gambar',
    'teks_pecahan':      'Teks cerita',
    'perbandingan_angka':'Lambang bilangan',
    'urutan_angka':      'Lambang bilangan',
    'kalimat_bersesuaian': 'Kalimat matematika',
}


def _deskripsi_gambar(soal, st):
    """Deskripsi konten visual spesifik yang harus dirender untuk soal ini."""
    benda  = soal.get('benda', '')
    n      = soal.get('n', '')
    a      = soal.get('a', '')
    b      = soal.get('b', '')

    if st == 'kumpulan_benda':
        return f"Ilustrasi kumpulan benda: {n} {benda} tersusun acak dalam satu area kotak; setiap benda terpisah, tidak bertumpang tindih."
    if st == 'subitasi':
        pola    = soal.get('pola', 'acak')
        susunan = soal.get('susunan', 'acak')
        tata = {
            'pola dadu': f"tersusun dalam pola dadu ({pola})",
            'sebaris':   "tersusun sebaris rapat dengan jarak sama",
            'acak':      "tersebar acak tanpa pola, tidak bertumpang tindih",
        }.get(susunan, f"dalam pola {pola}")
        return f"Ilustrasi kumpulan kecil: {n} {benda} {tata}; setiap benda tampak utuh dan tidak bertumpang tindih."
    if st == 'perbandingan':
        bl = soal.get('benda_kiri', '')
        nl = soal.get('n_kiri', '')
        br = soal.get('benda_kanan', '')
        nr = soal.get('n_kanan', '')
        return f"Dua ilustrasi kumpulan berdampingan: {nl} {bl} di kiri dan {nr} {br} di kanan, dipisahkan garis vertikal tipis."
    if st == 'angka_tunggal':
        media = soal.get('media', 'kartu angka')
        latar = {
            'kartu angka': 'di tengah kartu putih dengan tepi berwarna',
            'papan tulis': 'di papan tulis hijau dengan kapur putih',
            'buku':        'di tengah halaman buku yang terbuka',
            'stiker':      'di tengah stiker bundar berwarna yang tertempel',
        }.get(media, 'di tengah kartu putih dengan tepi berwarna')
        return (f"Lambang bilangan pada {media}: angka {n} ditulis tebal besar "
                f"{latar}.")
    if st == 'nama_bilangan':
        nama   = soal.get('nama', bilangan_ke_kata(n) if isinstance(n, int) else '')
        sajian = soal.get('sajian', 'tertulis')
        if soal.get('arah_baca') == 'lambang_ke_nama':
            if sajian == 'dalam kalimat':
                return (f"Kalimat bergambar: 'Ada {n} benda di meja' ditulis besar, "
                        f"lambang bilangan {n} dicetak tebal.")
            if sajian == 'balon kata':
                return (f"Balon kata bergambar berisi lambang bilangan '{n}' yang dicetak tebal; "
                        "terdapat area jawaban kosong di bawahnya.")
            return (f"Kartu lambang bilangan: angka '{n}' ditulis tebal di kartu "
                    f"horizontal.")
        if sajian == 'balon kata':
            return (f"Balon kata bergambar berisi nama bilangan '{nama}' yang dicetak tebal; "
                    "terdapat area jawaban kosong di bawahnya.")
        if sajian == 'dalam kalimat':
            return (f"Kalimat bergambar: 'Ibu membeli {nama} buah jeruk' ditulis besar "
                    f"dengan kata '{nama}' dicetak tebal; tersedia area kosong "
                    f"untuk jawaban.")
        return (f"Kartu nama bilangan: kata '{nama}' ditulis tebal di kartu "
                f"horizontal; terdapat area jawaban kosong di bawahnya.")
    if st == 'kumpulan_kartu':
        pilihan = soal.get('pilihan', {})
        isi_pilihan = '; '.join(f"{label}: {angka}" for label, angka in pilihan.items())
        return (f"Ilustrasi kumpulan {n} {benda} di kiri. Di kanan, tampilkan tiga kartu angka "
                f"berlabel a, b, dan c dengan isi: {isi_pilihan}.")
    if st == 'kartu_angka_tersebar':
        kartu = soal.get('kartu', [])
        return f"Kartu angka tersebar: {len(kartu)} kartu angka ({kartu}) berbentuk persegi panjang tersebar acak dalam satu area; angka ditulis tebal di tengah kartu."
    if st == 'nilai_tempat_blok':
        if 'bagian' in soal:
            # Indikator komposisi: yang digambar adalah bagian-bagian terpisah
            # yang akan digabungkan, bukan diagram nilai tempat.
            bagian = soal['bagian']
            if soal.get('sajian') == 'lambang':
                return (f"{len(bagian)} kartu angka terpisah berisi "
                        f"{', '.join(str(b) for b in bagian)}, diletakkan "
                        f"berjarak dengan tanda '+' di antaranya; satu kartu "
                        f"kosong bertanda tanya untuk hasil penggabungan.")
            return (f"{len(bagian)} kelompok blok terpisah berisi "
                    f"{', '.join(str(b) for b in bagian)} blok, masing-masing "
                    f"dalam kotak bergaris sendiri dan berwarna berbeda; "
                    f"seluruh kelompok tampak utuh dan terpisah satu sama lain.")
        p = soal.get('puluhan', 0)
        s = soal.get('satuan', 0)
        return f"Diagram blok nilai tempat: {p} batang puluhan dan {s} kubus satuan tersusun rapi; label 'Puluhan' dan 'Satuan' di bawah."
    if st == 'number_bond':
        total = soal.get('total', '')
        ba    = soal.get('bagian_a', '')
        return f"Diagram number bond: lingkaran besar berisi {total} di atas; garis ke lingkaran kiri ({ba}) dan lingkaran kanan (kosong/kotak tanya)."
    if st == 'tabel_nilai_tempat':
        p = soal.get('puluhan', 0)
        s = soal.get('satuan', 0)
        if soal.get('sajian') == 'gambar':
            return (f"Tabel nilai tempat dua kolom berisi gambar blok: "
                    f"{p} batang puluhan di kolom Puluhan dan {s} kubus satuan "
                    f"di kolom Satuan; border tebal, judul kolom jelas.")
        return (f"Tabel nilai tempat dua kolom berisi lambang bilangan: "
                f"Puluhan={p}, Satuan={s}; border tebal, judul kolom jelas.")
    if st == 'kalimat_operasi':
        kalimat = soal.get('kalimat', '')
        return f"Kalimat matematika: '{kalimat}' ditulis besar di tengah; simbol operasi dan tanda '=' berukuran dominan."
    if st == 'dua_kumpulan_operasi':
        bl = soal.get('benda_kiri', '')
        br = soal.get('benda_kanan', '')
        op = soal.get('operasi', 'penj')
        if op == 'penj':
            return f"Dua kumpulan + panah gabung: {a} {bl} di kiri dan {b} {br} di kanan; panah/tanda '+' di antara keduanya; kotak kosong di bawah untuk jumlah total."
        return f"Kumpulan benda dengan benda dicoret: {a} {bl}; {b} benda diberi tanda silang merah; benda tersisa terlihat jelas."
    if st == 'kalimat_nb_operasi':
        kalimat = soal.get('kalimat', f"{a} + {b} = ___")
        if soal.get('operasi') == 'kur':
            return (f"Kalimat matematika '{kalimat}' ditulis di bagian atas. Di bawahnya, "
                    f"diagram number bond menampilkan bilangan utuh {soal.get('nb_a', a)} "
                    f"pada lingkaran atas, bagian {soal.get('nb_b', b)} pada lingkaran kiri, "
                    "dan lingkaran kanan kosong; tanpa angka hasil pengurangan.")
        return (f"Kalimat matematika '{kalimat}' ditulis di bagian atas. Di bawahnya, "
                f"diagram number bond menampilkan bagian {soal.get('nb_a', a)} dan "
                f"{soal.get('nb_b', b)} pada dua lingkaran bawah serta lingkaran total "
                "atas kosong; tanpa angka hasil penjumlahan.")
    if st == 'kumpulan_coret':
        jml   = soal.get('jumlah_awal', '')
        coret = soal.get('jumlah_coret', '')
        return f"Ilustrasi kumpulan dengan benda dicoret: {jml} {benda} dalam satu kelompok; {coret} benda diberi tanda silang merah; benda tersisa terlihat jelas."
    if st in ('teks_cerita', 'teks_cerita_tulis', 'teks_cerita_nonrutin'):
        tokoh = soal.get('tokoh', '')
        teks  = soal.get('teks', '')
        if st == 'teks_cerita_tulis':
            return (f"Stimulus teks cerita: '{teks}' ditampilkan utuh dalam font 16–18pt; "
                    "tanpa pertanyaan, ekspresi matematika, atau ilustrasi konteks tambahan.")
        if soal.get('stimulus') == 'Teks cerita':
            return (f"Teks cerita lengkap: '{teks}' ditampilkan utuh dalam font 16–18pt; "
                    "tanpa ilustrasi atau teks tambahan.")
        return (f"Teks cerita lengkap: '{teks}' ditampilkan utuh dalam font 16–18pt; "
                f"disertai ilustrasi kecil {tokoh} dalam konteks cerita tanpa menampilkan "
                "jumlah benda yang disebutkan; tanpa teks tambahan.")
    if st == 'kalimat_kotak':
        teks = soal.get('teks', '')
        cerita = soal.get('cerita')
        if cerita:
            return (f"Teks cerita '{cerita}' ditampilkan di atas kalimat matematika dengan satu kotak kosong: "
                    f"'{teks}'. Kotak kosong mencolok sebagai tempat jawaban.")
        return f"Kalimat matematika dengan kotak kosong: '{teks}' ditulis besar; kotak kosong mencolok sebagai tempat jawaban."
    if st == 'pecahan_benda':
        bentuk   = soal.get('bentuk', 'bulat')
        pembagi  = soal.get('pembagi', 2)
        nama_pec = "dua" if pembagi == 2 else "empat"
        bagian   = soal.get('bagian_diarsir', 'kiri')
        # Soal yang menunjukkan pembagian tidak sama besar wajib digambar
        # tidak sama besar: justru ketidaksamaan itu yang harus dikenali anak.
        sama = soal.get('sama_besar', True)
        rata = ("bagian sama besar dengan garis pemisah tepat di tengah" if sama
                else "bagian yang JELAS TIDAK sama besar, garis pemisah tidak di tengah")
        return (f"Benda utuh dibagi {nama_pec}: {benda} bentuk {bentuk} dibagi "
                f"{pembagi} {rata}; bagian {bagian} diarsir/diwarnai.")
    if st == 'pecahan_kumpulan':
        pembagi = soal.get('pembagi', 2)
        bpk     = soal.get('bagian_per_kelompok', '')
        return f"Kumpulan benda dalam {pembagi} kelompok: {n} {benda} dibagi rata ke dalam {pembagi} kotak/lingkaran bersebelahan ({bpk} per kelompok)."
    if st in ('pola_visual', 'pola_salin', 'pola_lanjut', 'atribut_lanjut',
              'pola_lengkap', 'pola_buat', 'atribut_pola'):
        unsur = soal.get('jenis_unsur', 'warna')
        wujud = {'gambar': 'ikon gambar', 'warna': 'kotak berwarna',
                 'bentuk': 'bangun', 'ukuran': 'kotak dengan ukuran berbeda'}.get(
                     unsur, 'kotak berwarna')
        bertumbuh = soal.get('ragam') == 'bertumbuh'
        # Pola bertumbuh digambar sebagai kelompok-kelompok terpisah yang jumlah
        # anggotanya bertambah satu demi satu, bukan sebagai satu deret.
        bentuk_pola = (f"kelompok {wujud} yang dipisahkan garis, jumlah anggota tiap "
                       f"kelompok bertambah satu" if bertumbuh
                       else f"deret {wujud} yang berulang")

        if st == 'pola_buat':
            # Polanya tidak boleh tampak; aturan disajikan sebagai teks dan
            # bahan/area susun sebagai gambar agar stimulus tetap teks+gambar.
            tersedia = ', '.join(soal.get('unsur_tersedia', []))
            aturan = soal.get('aturan', '')
            wadah = (f"{soal.get('jumlah_kelompok') or 3} area kelompok kosong yang "
                     f"dipisahkan garis, berurutan dari yang terkecil" if bertumbuh
                     else f"{soal.get('panjang_target', 6)} posisi kosong berderet")
            return (f"Teks aturan pola '{aturan}' ditampilkan pada kotak instruksi yang "
                    f"terbaca jelas; kotak bahan berisi {wujud} yang tersedia ({tersedia}) di sisi kiri "
                    f"atau bawah, dan {wadah} kosong di sisi lain; "
                    "pola yang diharapkan TIDAK ditampilkan.")

        if st in ('pola_visual', 'pola_salin'):
            # Yang dinilai adalah ketepatan menyusun, jadi contoh satu unit
            # berada di atas dan tiga susunan lengkap berjajar sebagai pilihan.
            pilihan = soal.get('pilihan', {})
            isi_pilihan = '; '.join(
                f"{label}: {urutan}" for label, urutan in pilihan.items())
            return (f"Contoh satu unit pola berupa {wujud} dengan urutan "
                    f"'{soal.get('contoh_pola', '')}' di bagian atas, diberi label \"contoh\". "
                    f"Di bawahnya tampil tiga susunan lengkap berupa {bentuk_pola}, "
                    f"masing-masing sesuai urutan berikut: {isi_pilihan}. "
                    "Beri label a, b, dan c sesuai urutan tersebut; tidak ada posisi yang dikosongkan.")

        pola = soal.get('pola', '')
        if st in ('pola_lanjut', 'atribut_lanjut'):
            return (f"Pola berupa {bentuk_pola}: '{pola}'; "
                    + ("kelompok terakhir kosong (kotak tanda tanya) untuk diisi."
                       if bertumbuh else
                       "1–2 unit pola lengkap ditampilkan; satu posisi terakhir "
                       "kosong (kotak tanda tanya)."))
        return (f"Pola berupa {bentuk_pola}: urutan lengkap '{pola}', ditampilkan tanpa "
                f"posisi maupun kelompok yang dikosongkan.")
    if st == 'sortir_atribut':
        kategori = soal.get('kategori', [])
        bd       = soal.get('benda', 'benda')
        frasa    = _ATRIBUT_FRASA.get(soal.get('atribut', 'mixed'), 'berciri')
        target   = kategori[0] if kategori else ''
        return (f"Kumpulan {bd} campuran dengan atribut {', '.join(kategori)} tersebar acak di area atas; "
                f"{len(kategori)} kotak kelompok berlabel {', '.join(kategori)} berjajar di bawahnya; "
                    f"satu {bd} {frasa} {target} diberi penanda khusus.")
    if st == 'neraca_seimbang':
        nk = soal.get('nilai_kiri', '')
        nkn = soal.get('nilai_kanan', '')
        sb = soal.get('seimbang', True)
        posisi = "seimbang (lengan horizontal)" if sb else "miring (tidak seimbang)"
        return f"Diagram neraca {posisi}: nilai {nk} di kiri dan {nkn} di kanan; label nilai terlihat jelas."
    if st == 'neraca_operasi':
        kiri  = soal.get('kiri', '')
        kanan = soal.get('kanan', '')
        kiri_nilai = soal.get('hasil', 0)
        kanan_nilai = soal.get('kanan', 0)
        if kiri_nilai == kanan_nilai:
            kemiringan = "lengan neraca horizontal"
        elif kiri_nilai > kanan_nilai:
            kemiringan = "lengan neraca turun ke sisi kiri"
        else:
            kemiringan = "lengan neraca turun ke sisi kanan"
        return (f"Diagram neraca dengan ekspresi '{kiri}' di sisi kiri dan '{kanan}' di sisi kanan; "
                f"{kemiringan}.")
    if st == 'bangun_datar_grid':
        bangun = soal.get('bangun', [])
        return f"Grid bangun datar: {', '.join(bangun) if bangun else '4 bangun berbeda'} dalam susunan 2×2; masing-masing berwarna solid berbeda."
    if st == 'benda_bangun_datar':
        bangun = soal.get('bangun', '')
        return f"Ilustrasi benda sehari-hari: {benda} yang berbentuk {bangun}; bentuk geometris dominan dan jelas."
    if st == 'bangun_berlabel':
        bangun = soal.get('bangun', '')
        sisi   = soal.get('jumlah_sisi', '')
        orient = soal.get('orientasi', 'normal')
        ciri   = soal.get('ciri_ditanya', 'bentuk')
        if sisi == 0:
            # Bangun berbatas lengkung tidak punya sisi maupun sudut untuk dilabeli.
            return (f"Bangun datar tunggal: gambar {bangun} varian {orient}, batas "
                    f"lengkungnya tegas tanpa label sisi atau simbol sudut.")
        tanda = {
            'bentuk':      "seluruh bangun tampak utuh tanpa penekanan pada bagian tertentu",
            'sisi':        "setiap sisi diberi huruf label dan ditebalkan",
            'sudut':       "setiap sudut diberi busur penanda",
            'titik sudut': "setiap titik sudut diberi titik tebal dan nomor",
            'panjang sisi': "sisi yang panjangnya sama diberi tanda garis kecil yang sama",
            'batas':        "seluruh tepi ditebalkan agar terlihat lurus seluruhnya",
        }.get(ciri, "sisi dan sudut diberi label")
        return (f"Bangun datar tunggal berlabel: gambar {bangun} varian {orient} "
                f"dengan {sisi} sisi; {tanda}.")
    if st == 'perbandingan_panjang':
        ba = soal.get('benda_a', '')
        bb = soal.get('benda_b', '')
        pa = soal.get('panjang_a', '')
        pb = soal.get('panjang_b', '')
        return f"Dua benda berdampingan langsung: {ba} (panjang {pa}) dan {bb} (panjang {pb}) dengan ujung bawah sejajar; perbedaan panjang terlihat jelas."
    if st == 'pengukuran_hitung':
        return (f"Gambar pengukuran: {benda} dengan {soal.get('n_satuan', '')} "
                f"{soal.get('satuan', '')} tersusun rapat di sepanjangnya dari ujung ke ujung; "
                f"setiap satuan terhitung jelas.")
    if st == 'pengukuran_cara':
        pembanding = soal.get('cara_pembanding', [])
        cara_benar = soal.get('cara_benar', 'disusun rapat dari ujung ke ujung tanpa celah')
        pilihan = soal.get('pilihan')
        if isinstance(pilihan, dict):
            susunan = '; '.join(
                f"{label}: '{cara}'" for label, cara in pilihan.items())
        else:
            opsi = [cara_benar] + list(pembanding)
            susunan = '; '.join(
                f"{label}: '{cara}'" for label, cara in zip(('a', 'b', 'c'), opsi))
        return (f"Tiga panel berlabel a, b, dan c. Setiap panel menampilkan {benda} dan "
                f"{soal.get('n_satuan', '')} {soal.get('satuan', '')} sebagai satuan ukur. "
                f"Tampilkan susunan pada setiap panel sesuai labelnya: {susunan}. "
                "Jangan memberi tanda yang menunjukkan panel mana yang benar.")
    if st == 'pengukuran_acuan':
        return (f"Tiga benda sejajar: {soal.get('benda_a', '')} terukur "
                f"{soal.get('n_satuan_a', '')} {soal.get('acuan', '')} dan "
                f"{soal.get('benda_b', '')} terukur {soal.get('n_satuan_b', '')} "
                f"{soal.get('acuan', '')}; satuan acuan {soal.get('acuan', '')} digambar identik "
                f"pada kedua pengukuran.")
    if st == 'neraca_satuan':
        return (f"Neraca dua sisi seimbang: {benda} di sisi kiri dan tumpukan "
                f"{soal.get('n_satuan', '')} {soal.get('satuan', '')} di sisi kanan; "
                f"setiap satuan terlihat dapat dihitung dan berukuran konsisten.")
    if st in ('perkiraan_panjang', 'perkiraan_berat'):
        return (f"Dua gambar berdampingan: {benda} di satu sisi dan satu "
                f"{soal.get('satuan', '')} sebagai acuan di sisi lain; satuan acuan hanya satu buah "
                f"yang tampak; tidak ada deretan satuan pengukur lengkap.")
    if st == 'neraca_miring':
        ba = soal.get('benda_a', '')
        bb = soal.get('benda_b', '')
        bb_berat = soal.get('benda_berat', '')
        return f"Neraca miring: {ba} di kiri dan {bb} di kanan; lengan neraca miring ke sisi {bb_berat if bb_berat else 'yang lebih berat'}."
    if st == 'dua_neraca':
        ba  = soal.get('benda_a', '')
        bb  = soal.get('benda_b', '')
        acu = soal.get('acuan', '')
        return f"Dua neraca terpisah berdampingan: neraca 1 ({ba} vs {acu}), neraca 2 ({bb} vs {acu}); acuan {acu} identik di kedua neraca."
    if st == 'teks_pecahan':
        teks    = soal.get('teks', '')
        n_total = soal.get('n_total', '')
        pembagi = soal.get('pembagi', 2)
        return (f"Teks cerita pecahan lengkap: '{teks}' ditampilkan utuh; "
                f"di bawahnya ilustrasi {n_total} {benda} terbagi rata ke dalam "
                f"{pembagi} kelompok yang batasnya terlihat jelas; tanpa teks tambahan.")
    if st == 'perbandingan_angka':
        aa = soal.get('a', '')
        bb = soal.get('b', '')
        return f"Dua kartu angka berdampingan: '{aa}' di kiri dan '{bb}' di kanan; kotak simbol kosong (>, <, atau =) di tengah sebagai jawaban."
    if st == 'urutan_angka':
        angka = soal.get('angka', [])
        return f"Kartu angka tersebar: {len(angka)} kartu ({angka}) berbentuk persegi panjang dan tersebar acak; angka dicetak jelas di tengah setiap kartu."
    if st == 'kalimat_bersesuaian':
        pilihan = soal.get('pilihan', {})
        isi_pilihan = '; '.join(f"{label}: {kalimat}" for label, kalimat in pilihan.items())
        return (f"Kalimat matematika '{soal.get('kalimat', '')}' ditulis besar di bagian atas; "
                f"di bawahnya tampil pilihan kalimat matematika berlabel a, b, dan c: {isi_pilihan}.")
    if st == 'pecahan_gambar_tulis':
        bd  = soal.get('benda', 'benda')
        pb  = soal.get('pembagi', 2)
        if soal.get('wadah') == 'kumpulan benda':
            sajian = (f"Kumpulan {pb * 2} {bd} dikelompokkan menjadi {pb} kelompok "
                      f"sama banyak dalam kotak bersebelahan; satu kelompok "
                      f"ditandai mencolok")
        else:
            sajian = (f"{bd.capitalize()} berbentuk {soal.get('bentuk', '')} dibagi "
                      f"{pb} bagian sama besar dengan garis pemisah tegas; "
                      f"satu bagian diarsir mencolok")
        if soal.get('sumber') == 'nama':
            return (f"{sajian}; teks nama pecahan "
                    f"'{soal.get('nama_fraksi', '')}' ditampilkan dengan jelas pada gambar; "
                    "tersedia ruang jawaban kosong.")
        return (f"{sajian}; tanpa tulisan nama pecahan; tersedia ruang kosong "
                f"untuk jawaban.")
    if st == 'bangun_koleksi':
        return (f"Koleksi {soal.get('jumlah', 8)} bangun datar beragam jenis, ukuran, dan orientasi "
                f"tersebar acak dalam satu area; {soal.get('n_target', '')} di antaranya "
                f"{soal.get('kriteria', '')}.")
    if st == 'bangun_susun':
        return (f"{soal.get('jumlah_komponen', 2)} keping {soal.get('bangun_komponen', '')} "
                f"({soal.get('varian', '')}) berorientasi {soal.get('orientasi', '')}; keping "
                f"ditampilkan terpisah tetapi dapat disatukan tepat pada sisi-sisinya untuk "
                f"membentuk {soal.get('bangun_hasil', '')}. Jangan "
                "menampilkan gabungan, garis bentuk sasaran, atau label nama hasilnya.")
    if st == 'bangun_bagi':
        return (f"Satu {soal.get('bangun_awal', '')} ({soal.get('varian', '')}) berukuran besar; "
                f"garis putus-putus di dalamnya membaginya menjadi "
                f"{soal.get('jumlah_bagian', 2)} bagian sama besar berbentuk "
                f"{soal.get('bangun_hasil', '')}.")
    if st == 'bangun_ruang_grid':
        posisi = soal.get('posisi', 1)
        urutan = soal.get('urutan_bangun')
        if not urutan:
            bangun = soal.get('bangun', '')
            lainnya = [b for b in ('kubus', 'balok', 'kerucut', 'bola') if b != bangun]
            urutan = list(lainnya)
            urutan.insert(max(0, min(posisi - 1, 3)), bangun)
        rincian = '; '.join(f"nomor {i}: {b}" for i, b in enumerate(urutan, 1))
        return (f"{soal.get('jumlah', 4)} bangun ruang dalam susunan {soal.get('susunan', '2x2')}, "
                f"berperspektif 3D sederhana dan bernomor urut dari kiri ke kanan, lalu baris "
                f"berikutnya. Urutan bangun: {rincian}.")
    if st == 'bangun_ruang_benda':
        return (f"Satu gambar {soal.get('benda', '')} ({soal.get('varian', '')}) dengan bentuk "
                f"keseluruhan {soal.get('bangun', '')} yang dominan dan jelas; latar bersih.")
    if st == 'bangun_ruang_berlabel':
        return (f"Satu {soal.get('bangun', '')} ({soal.get('varian', '')}) dalam "
                "perspektif 3D yang jelas; permukaan, rusuk, dan titik sudut tampak "
                "tegas; tanpa label nama bagian atau jumlahnya.")
    if st == 'bangun_ruang_ciri':
        pilihan = soal.get('pilihan', {})
        isi_pilihan = '; '.join(f"{label}: {bentuk}" for label, bentuk in pilihan.items())
        return (f"Teks ciri '{soal.get('ciri', '')}' ditulis di bagian atas; tiga ilustrasi bangun "
                f"ruang berperspektif 3D berjajar di bawahnya sebagai pilihan: {isi_pilihan}.")
    if st == 'bangun_ruang_detail':
        bangun = soal.get('bangun', '')
        unsur = soal.get('unsur', '')
        nilai = soal.get('nilai', 0)
        if nilai == 0:
            return (f"Satu {bangun} ({soal.get('varian', '')}) digambar dengan bentuk geometris "
                    f"yang akurat dan batasnya jelas; bangun ini tidak memiliki {unsur}, jadi "
                    "jangan menambahkan atau menandai unsur tersebut. Tanpa label atau angka.")
        rincian_unsur = {
            'permukaan datar': "permukaan datar yang tampak dipisahkan tegas oleh garis batas",
            'permukaan lengkung': "permukaan lengkung yang tampak halus dan jelas",
            'rusuk': "garis pertemuan permukaan digambar jelas",
            'titik sudut': "titik pertemuan rusuk terlihat jelas",
            'titik puncak': "puncak bangun terlihat jelas",
        }.get(unsur, f"bagian {unsur} terlihat jelas")
        return (f"Satu {bangun} ({soal.get('varian', '')}) digambar dengan bentuk geometris "
                f"yang akurat; {rincian_unsur}. Jangan menuliskan atau menandai jumlahnya.")
    if st == 'bangun_ruang_koleksi':
        return (f"Koleksi {soal.get('jumlah', 6)} bangun ruang berbeda jenis tersebar dalam satu area "
                f"dengan perspektif 3D sederhana; {soal.get('n_target', '')} di antaranya "
                f"{soal.get('kriteria', '')}.")
    if st == 'posisi_relatif':
        return ("Ilustrasi ruangan dengan pengamat berada di sisi depan/bawah gambar dan arah "
                "kedalaman ruang terlihat jelas; "
                f"{soal.get('benda', '')} diletakkan {soal.get('relasi', '')} "
                f"{soal.get('acuan', '')} sebagai acuan.")
    if st == 'denah_grid':
        penanda = soal.get('penanda_lokasi', [])
        rincian = '; '.join(f"ikon {p['lokasi']} pada petak ke-{p['sel'] + 1}" for p in penanda)
        return (f"Petak {soal.get('ukuran', '4x4')} tanpa label koordinat baris-kolom; bintang menandai "
                f"titik mulai pada petak ke-{soal.get('awal_sel', 0) + 1}; {rincian}.")
    if st == 'durasi_aktivitas':
        return (f"Dua panel berdampingan: {soal.get('aktivitas_a', '')} dengan bilah waktu "
                f"{soal.get('durasi_a', '')} menit dan {soal.get('aktivitas_b', '')} dengan bilah "
                f"waktu {soal.get('durasi_b', '')} menit; panjang bilah sebanding dengan durasinya.")
    if st == 'turus_piktogram':
        pas = list(zip(soal.get('kategori', []), soal.get('jumlah', [])))
        mode = soal.get('mode', 'turus')
        data = "; ".join(f"{k}: {v}" for k, v in pas)
        if mode == 'piktogram':
            return (f"Tabel piktogram dengan {len(pas)} baris berlabel dan data {data}. "
                    "Gunakan satu ikon yang sama untuk satu benda dan tampilkan keterangan "
                    "'1 ikon = 1 benda'.")
        return (f"Tabel turus dengan {len(pas)} baris berlabel dan data {data}; "
                "setiap turus tegak mewakili satu benda; untuk jumlah lima atau lebih, "
                "kelompok lima ditunjukkan dengan empat garis tegak yang disilang garis kelima.")
    if st == 'sortir_kategori':
        return (f"{soal.get('benda_per_kategori', 3) * len(soal.get('kategori', []))} benda "
                f"tersebar acak dalam satu area, dapat dikelompokkan menurut "
                f"{soal.get('dasar', 'jenis benda')} ke dalam kelompok berlabel "
                f"{', '.join(soal.get('kategori', []))}; "
                f"satu {soal.get('anggota', '')} ditandai untuk dikelompokkan.")
    if st in ('data_turus', 'data_piktogram'):
        pas = list(zip(soal.get('kategori', []), soal.get('jumlah', [])))
        return (f"Tabel data mentah dua kolom (Kategori dan Jumlah) dengan {len(pas)} baris: "
                + "; ".join(f"{k} = {v}" for k, v in pas)
                + f"; disediakan area kosong bergaris untuk jawaban "
                  f"{soal.get('mode', 'turus')}.")
    if st == 'b_mult_div_100':
        if 'c' in soal:
            return (f"Model pembagian berupa {soal['c']} keping hitung identik yang "
                    f"dibagikan sama rata ke {soal['b']} kelompok; tampilkan semua "
                    "keping dan batas tiap kelompok dengan jelas, tanpa menuliskan "
                    "hasil pembagian.")
        if 'a' in soal and soal.get('teks', '').startswith('Model gambar:'):
            return (f"Model perkalian berupa {soal['a']} kelompok terpisah, masing-masing "
                    f"berisi tepat {soal['b']} keping hitung identik; susun kelompok "
                    "dalam baris rapi dan jangan menuliskan hasil perkalian.")
        return f"Kartu stimulus menampilkan kalimat matematika persis: {soal.get('teks', '')}."
    if st == 'b_multiples_factors':
        n = soal.get('n')
        uji = soal.get('uji')
        batas = soal.get('batas')
        if uji is not None:
            return (f"Dua kartu angka berdampingan: kartu pertama bertuliskan {n}; "
                    f"kartu kedua bertuliskan {uji}. Jangan menampilkan jawaban atau "
                    "daftar faktor/kelipatan.")
        if batas is not None:
            if soal.get('tokoh') and soal.get('benda'):
                return (f"Ilustrasi {soal['tokoh']} dengan benda berupa {soal['benda']}; "
                        f"dua kartu informasi bertuliskan ukuran kelompok {n} dan "
                        f"batas jumlah {batas}. Jangan menggambar susunan kelompok "
                        "atau daftar kelipatan yang mengungkap jawaban.")
            return (f"Dua kartu angka berdampingan: bilangan {n} dan batas {batas}; "
                    "jangan menampilkan daftar kelipatan atau faktor.")
        if soal.get('tokoh') and soal.get('benda'):
            return (f"Ilustrasi {soal['tokoh']} di samping tepat {n} benda berupa "
                    f"{soal['benda']} yang belum dikelompokkan; jangan membagi benda "
                    "menjadi kelompok atau menampilkan faktor/jawaban.")
        return (f"Satu kartu angka besar bertuliskan {n}; jangan menampilkan "
                "daftar faktor atau jawaban.")
    if st == 'b_money_thousands':
        return (f"Tampilan seperti struk belanja sederhana untuk {soal.get('tokoh', '')}: "
                f"baris {soal.get('benda1', '')} berharga Rp{_fmt(soal.get('harga1', 0))}, "
                f"baris {soal.get('benda2', '')} berharga Rp{soal.get('harga2', 0)}, "
                f"dan keterangan pembayaran Rp{_fmt(soal.get('uang', 0))}. "
                "Jangan menampilkan total belanja atau uang kembalian.")
    if st == 'b_tenths_hundredths_percent':
        if 'pembilang' in soal and 'penyebut' in soal:
            return (f"Kartu pecahan menampilkan {soal['pembilang']}/{soal['penyebut']} "
                    "dengan pembilang di atas garis pecahan dan penyebut di bawahnya.")
        return f"Kartu angka menampilkan teks stimulus persis: {soal.get('teks', '')}."
    if st == 'b_equivalent_fractions':
        return (f"Kartu pecahan menampilkan {soal.get('p', '')}/{soal.get('q', '')}, "
                "dengan pembilang di atas garis pecahan dan penyebut di bawahnya; "
                "jangan menampilkan pecahan hasil atau faktor pengali.")
    if st == 'b_fraction_compare':
        return (f"Deret kartu stimulus berisi pecahan persis seperti tertulis: "
                f"{soal.get('teks', '')}. Pertahankan tanda garis kosong sebagai ruang "
                "kosong dan jangan mengisinya dengan simbol perbandingan.")
    if st == 'b_decimal_sense':
        desimal = soal.get('desimal')
        if desimal is not None and soal.get('tempat'):
            tempat = soal['tempat']
            digit_index = 0 if tempat == 'persepuluhan' else 1
            digit = str(desimal).replace(',', '.').split('.')[-1][digit_index]
            posisi = 'digit pertama' if digit_index == 0 else 'digit kedua'
            return (f"Kartu bilangan desimal bertuliskan {desimal}; lingkari hanya angka "
                    f"{digit} pada {posisi} setelah tanda koma. Jangan menambahkan "
                    "nama nilai tempat atau nilai angka.")
        teks = str(soal.get('teks', ''))
        if teks.startswith('Model luas area:'):
            import re as _re
            m = _re.search(r'(\d+) bagian dari 100', teks)
            if not m:
                raise ValueError(f"Data model luas area tidak terbaca pada {soal.get('id')}")
            arsiran = int(m.group(1))
            return (f"Kisi persegi 10×10 berisi tepat 100 petak sama besar; arsir "
                    f"{arsiran} petak secara berurutan dari kiri atas per baris, "
                    "tanpa menampilkan lambang desimal.")
        if teks.startswith('Garis bilangan:'):
            import re as _re
            batas = _re.findall(r'\d+,\d{2}', teks)
            if len(batas) != 2:
                raise ValueError(f"Batas garis bilangan tidak terbaca pada {soal.get('id')}")
            return (f"Garis bilangan mendatar dari {batas[0]} di kiri sampai {batas[1]} "
                    "di kanan, dengan 10 interval sama panjang dan label pada kedua "
                    "ujung; jangan menandai posisi target atau menulis bilangan target.")
        if desimal is not None:
            return (f"Kartu stimulus menampilkan bilangan desimal {desimal} secara utuh; "
                    "jangan menambahkan jawaban atau pilihan jawaban.")
        return (f"Kartu-kartu stimulus menampilkan daftar persis: {teks}; "
                "jangan menambahkan urutan atau simbol jawaban.")
    if st in ('b_data_analyze', 'b_data_construct'):
        pas = list(zip(soal.get('kategori', []), soal.get('jumlah', [])))
        if not pas:
            raise ValueError(f"Data kategori/jumlah kosong pada {soal.get('id')}")
        rincian = '; '.join(f"{kategori}: {jumlah}" for kategori, jumlah in pas)
        return (f"Tabel data dua kolom berjudul Kategori dan Jumlah dengan "
                f"{len(pas)} baris; isi berurutan: {rincian}. Tampilkan hanya data "
                "tersebut, tanpa hasil pengurutan, perbandingan, atau perhitungan.")
    if st == 'b_measure_standard':
        return _deskripsi_b_measure_standard(soal)
    if st in ('b_place_value', 'c_place_value_1000000'):
        hasil = _deskripsi_nilai_tempat(soal)
        if hasil:
            return hasil
    hasil = _deskripsi_fase_bc(soal, st)
    if hasil:
        return hasil
    raise DeskripsiGambarTidakTerdaftar(
        f"soal_type {st!r} tidak punya deskripsi_gambar terdaftar "
        f"(soal {soal.get('id')}). Tambahkan cabangnya di _deskripsi_fase_bc(); "
        f"jangan memakai teks pengganti, sebab pembuat gambar tidak dapat "
        f"menebak isi yang tidak disebutkan (dokumen induk bagian 1).")


_SALAH_PENGGARIS = {
    'miring': 'penggaris dimiringkan terhadap arah panjang benda',
    'tidak_nol': 'angka nol penggaris tidak sejajar dengan ujung benda',
    'terbalik': 'penggaris dipasang terbalik sehingga skala dimulai dari ujung yang salah',
}
_SALAH_TIMBANGAN = {
    'miring': 'benda diletakkan miring dan hampir jatuh dari piringan',
    'tidak_nol': 'jarum belum dikembalikan ke nol sebelum benda diletakkan',
    'melebihi': 'benda melampaui kapasitas timbangan sehingga jarum mentok',
}


def _angka_id(n):
    """Bilangan dengan pemisah ribuan gaya Indonesia; aman untuk nilai kosong."""
    try:
        return f"{int(n):,}".replace(',', '.')
    except (TypeError, ValueError):
        return str(n)


_LARANG_HASIL = "Jangan menuliskan hasil, jawaban, atau penanda benar-salah."


def _deskripsi_fase_bc(soal, st):
    """Isi visual konkret untuk soal_type Fase B/C; None bila belum ditangani.

    Dipisahkan dari rantai Fase A agar penambahan soal_type baru tidak lagi
    jatuh diam-diam ke cadangan generik. Setiap deskripsi menyebut objek,
    jumlah, susunan, serta apa yang justru TIDAK boleh tampak - sebab yang
    membocorkan jawaban lewat gambar paling sering adalah hal yang terlanjur
    ikut digambar.
    """
    teks = str(soal.get('teks') or '').strip()

    if st == 'b_patterns_add_sub_100':
        if teks.startswith('Barisan bilangan:'):
            deret = teks.split(':', 1)[1].strip()
            return (f"Kartu-kartu angka berjajar mendatar dengan jarak sama, "
                    f"berisi berurutan: {deret}. {_LARANG_HASIL}")
        if teks.startswith('Barisan:'):
            deret = teks.split(':', 1)[1].strip().rstrip('. ').replace('...', '')
            return (f"Kartu-kartu angka berjajar mendatar berisi berurutan: "
                    f"{deret.strip().rstrip(',')}, diikuti satu kartu kosong "
                    f"bergaris putus-putus sebagai tempat suku berikutnya. "
                    f"{_LARANG_HASIL}")
        if teks.startswith('Contoh pola:'):
            objek = soal.get('objek', 'objek')
            unit = soal.get('unit', 1)
            return (f"Satu baris contoh pola: {unit} {objek} identik per kelompok, "
                    f"empat kelompok berjajar dengan jarak antarkelompok yang "
                    f"jelas. {_LARANG_HASIL}")
        if teks.startswith('Contoh:'):
            return (f"Kartu keterangan yang memuat persis tulisan: {teks}. "
                    f"{_LARANG_HASIL}")
        if teks.startswith('Susunan pola ') and 'per kelompok' in teks:
            pola = soal.get('pola') or {}
            objek = pola.get('objek', soal.get('objek', 'objek'))
            unit = pola.get('unit', soal.get('unit', 1))
            grup = pola.get('n_grup', 4)
            kosong = ', '.join(f'ke-{x}' for x in pola.get('posisi_kosong', []))
            return (f"{grup} kelompok {objek} identik berjajar mendatar, setiap "
                    f"kelompok berisi {unit} posisi, sehingga seluruhnya "
                    f"{grup * unit} posisi bernomor urut dari kiri. Posisi "
                    f"{kosong} digambar kosong sebagai bingkai putus-putus, "
                    f"posisi lain terisi {objek}. {_LARANG_HASIL}")
        if teks.startswith('Susunan pola:'):
            objek = soal.get('objek', 'objek')
            unit = soal.get('unit', 1)
            return (f"Empat kelompok {objek} identik berjajar mendatar, setiap "
                    f"kelompok berisi tepat {unit} {objek}, dengan jarak "
                    f"antarkelompok lebih lebar daripada jarak antarobjek. "
                    f"{_LARANG_HASIL}")
        return None

    if st == 'c_operation_properties':
        return (f"Satu kartu persamaan besar yang memuat persis tulisan: {teks}. "
                f"Tampilkan persamaan apa adanya, tanpa menghitung ruas mana pun. "
                f"{_LARANG_HASIL}")

    if st in ('c_perimeter_area', 'b_area_volume'):
        if teks.startswith('Bidang tidak teratur'):
            total = soal.get('total_grid')
            return (f"Satu bidang tidak teratur bergaris tepi tegas digambar di "
                    f"atas grid persegi berukuran seragam sebanyak {total} petak. "
                    f"Petak terlihat jelas sampai ke bagian yang tertutup bidang. "
                    f"Jangan mengarsir, menomori, atau menghitung petaknya.")
        if teks.startswith('Susunan kubus satuan'):
            p, l, t = soal.get('panjang'), soal.get('lebar'), soal.get('tinggi')
            return (f"Susunan kubus satuan identik berbentuk balok, {p} kubus ke "
                    f"samping, {l} kubus ke belakang, dan {t} kubus ke atas, "
                    f"digambar miring agar ketiga arah terlihat. "
                    f"Jangan menuliskan jumlah kubus.")
        if teks.startswith('Benda bervolume'):
            return (f"Sebuah benda berongga di samping tumpukan kubus satuan "
                    f"identik sebagai pembanding ukuran. Keduanya digambar pada "
                    f"skala yang sama. {_LARANG_HASIL}")
        if teks.startswith('Bangun gabungan'):
            return (f"Satu bangun gabungan berbentuk huruf L dengan garis tepi "
                    f"tegas; setiap sisi luar diberi label panjangnya sesuai "
                    f"keterangan: {teks}. {_LARANG_HASIL}")
        bentuk = teks.split(':', 1)[0].strip().lower()
        ukuran = teks.split(':', 1)[1].strip().rstrip('.') if ':' in teks else ''
        return (f"Gambar sebuah {bentuk} dengan garis tepi tegas, setiap ukuran "
                f"yang disebutkan diberi label pada sisinya: {ukuran}. "
                f"{_LARANG_HASIL}")

    if st == 'c_time_conversion':
        isi = teks.replace('Konversi:', '').strip()
        return (f"Satu kartu konversi mendatar yang memuat persis tulisan: "
                f"{isi}. Setiap garis bawah digambar sebagai kotak kosong "
                f"bergaris putus-putus. {_LARANG_HASIL}")

    if st == 'b_shape_properties':
        bangun = soal.get('jenis_bangun') or teks.replace('Gambar:', '').split('(')[0].strip()
        rinci = teks.split('(', 1)[1].rstrip(') ') if '(' in teks else ''
        return (f"Gambar sebuah {bangun} dengan garis tepi tegas pada latar "
                f"polos, sesuai keterangan: {rinci}. Tampilkan bangunnya saja, "
                f"tanpa menuliskan jumlah sisi, besar sudut, atau namanya.")

    if st == 'c_unknown_operations':
        return (f"Satu kalimat matematika besar yang memuat persis tulisan: "
                f"{teks}, dengan garis bawah digambar sebagai kotak kosong "
                f"bergaris putus-putus. {_LARANG_HASIL}")

    if st == 'c_fraction_conversion':
        isi = teks.split(':', 1)[1].strip() if ':' in teks else teks
        label = teks.split(':', 1)[0].strip() if ':' in teks else 'Bilangan'
        return (f"Satu kartu bilangan yang memuat persis {label.lower()} {isi}, "
                f"ditulis besar dan jelas. Tampilkan satu bentuk itu saja, tanpa "
                f"bentuk setaranya. {_LARANG_HASIL}")

    if st in ('c_four_operations_100000', 'c_fraction_add_sub',
              'c_fraction_mult_div'):
        return (f"Satu kalimat matematika besar yang memuat persis tulisan: "
                f"{teks}, dengan garis bawah digambar sebagai kotak kosong "
                f"bergaris putus-putus. Tampilkan soalnya saja, tanpa langkah "
                f"pengerjaan. {_LARANG_HASIL}")

    if st == 'c_multiples_factors':
        if 'Bilangan uji' in teks:
            return (f"Dua kartu angka berdampingan dengan label: kartu kiri "
                    f"bertuliskan {soal.get('n')} sebagai bilangan acuan, kartu "
                    f"kanan bertuliskan {soal.get('uji')} sebagai bilangan uji. "
                    f"Jangan menampilkan daftar kelipatan, daftar faktor, atau "
                    f"hasil pembagian.")
        if 'Batas' in teks:
            return (f"Dua kartu angka berdampingan sesuai keterangan: {teks} "
                    f"Jangan menampilkan daftar kelipatannya.")
        return (f"Satu kartu angka besar sesuai keterangan: {teks}. Jangan "
                f"menampilkan daftar faktor atau pasangan pembaginya.")

    if st == 'c_multiplicative_patterns':
        if teks.startswith('Buat barisan'):
            return (f"Kartu keterangan aturan yang memuat persis tulisan: "
                    f"{teks} {_LARANG_HASIL}")
        deret = teks.split(':', 1)[1].strip() if ':' in teks else teks
        kosong = '___' in deret
        rinci = deret.replace('___', '').strip().rstrip(', ')
        ekor = ", diikuti satu kartu kosong bergaris putus-putus" if kosong else ""
        return (f"Kartu-kartu angka berjajar mendatar dengan jarak sama, berisi "
                f"berurutan: {rinci}{ekor}. {_LARANG_HASIL}")

    if st == 'c_compose_decompose_3d':
        if teks.startswith('Jaring-jaring'):
            return ("Satu jaring-jaring bangun ruang terbuka digambar datar "
                    "dengan garis lipat putus-putus dan garis potong tegas. "
                    "Tampilkan jaring-jaringnya saja, tanpa bangun ruang hasil "
                    "lipatannya dan tanpa nama bangun.")
        bangun = teks.replace('Gambar', '').replace('ditampilkan.', '').strip()
        return (f"Gambar sebuah {bangun} tiga dimensi dalam pandangan miring "
                f"sehingga rusuk depan terlihat tegas dan rusuk belakang "
                f"putus-putus. Jangan menuliskan nama bangun, jumlah rusuk, "
                f"sisi, atau titik sudutnya.")

    if st == 'b_number_sense':
        if teks.startswith('Kelompok A'):
            return (f"Dua kelompok benda identik berdampingan berlabel A dan B. "
                    f"Kelompok A berisi tepat {soal.get('n_acuan')} benda "
                    f"tersusun rapi sebagai acuan; Kelompok B berisi tepat "
                    f"{soal['n_sasaran']} benda. Ukuran benda dan jarak "
                    f"antarbenda sama pada kedua kelompok, tanpa tumpang tindih, "
                    f"sehingga luas kelompok sebanding dengan jumlahnya. Jangan "
                    f"menuliskan jumlah benda Kelompok B.")
        # Keterangan `teks` memuat elipsis, yang dilarang muncul di
        # deskripsi_gambar (dokumen induk bagian 1). Nilainya karena itu disusun
        # dari field, bukan disalin dari teks.
        low, high = soal.get('low'), soal.get('high')
        if 'titik ditandai' in teks:
            skala = re.search(r'skala\s*([\d.]+)', teks)
            langkah = skala.group(1) if skala else '1'
            return (f"Garis bilangan mendatar dari {_angka_id(low)} di ujung "
                    f"kiri sampai {_angka_id(high)} di ujung kanan, bertanda "
                    f"skala setiap {langkah} dan setiap tanda diberi angkanya. "
                    f"Satu titik tebal berada tepat pada {_angka_id(soal.get('n'))}. "
                    f"Jangan menuliskan bilangan di bawah titik itu.")
        return (f"Garis bilangan mendatar polos dengan hanya kedua ujungnya "
                f"bernomor: {_angka_id(low)} di kiri dan {_angka_id(high)} di "
                f"kanan. Bagian di antara kedua ujung kosong, tanpa tanda skala "
                f"dan tanpa titik. {_LARANG_HASIL}")

    if st == 'c_data_analysis':
        pas = list(zip(soal.get('kategori') or [], soal.get('jumlah') or []))
        rincian = '; '.join(f"{k}: {v}" for k, v in pas) or teks
        return (f"Diagram batang tegak dengan sumbu mendatar berisi kategori dan "
                f"sumbu tegak berskala seragam, menampilkan {len(pas)} batang "
                f"berurutan: {rincian}. Beri label nama kategori pada setiap "
                f"batang. Jangan menuliskan kesimpulan, urutan, atau "
                f"perbandingan apa pun.")

    if st == 'c_kalender':
        tabel = _tabel_kalender()
        if soal.get('banyak_bulan'):
            return (f"Tabel kalender dua kolom berjudul Bulan dan Jumlah Hari, "
                    f"dua belas baris berurutan: {tabel}. Baris bulan yang "
                    f"termasuk rentang soal diberi latar berbeda, dimulai dari "
                    f"{soal.get('bulan_mulai')}. Jangan menuliskan jumlah hari "
                    f"seluruh rentang.")
        return (f"Tabel kalender dua kolom berjudul Bulan dan Jumlah Hari, dua "
                f"belas baris berurutan: {tabel}. Baris {soal.get('bulan_mulai')} "
                f"diberi tanda panah sebagai titik awal, dan durasi "
                f"{soal.get('durasi_hari')} hari ditulis pada kartu terpisah di "
                f"samping tabel. Jangan menuliskan hasil bulan penuh atau sisa "
                f"harinya.")

    if st == 'c_duration_problems':
        return (f"Kartu cerita disertai gambar jam dinding sederhana, memuat "
                f"persis tulisan: {teks} Gambarkan jam hanya untuk waktu yang "
                f"disebutkan pada cerita. {_LARANG_HASIL}")

    if st == 'c_unknown_angles':
        return (f"Gambar bangun sesuai keterangan: {teks} Setiap sudut yang "
                f"diketahui diberi busur penanda beserta angka derajatnya, dan "
                f"sudut yang ditanyakan diberi busur bertanda tanya. Jangan "
                f"menuliskan besar sudut yang ditanyakan.")

    if st in ('b_unknown_add_sub_100', 'b_add_sub_1000'):
        isi = teks.replace('...', '___')
        return (f"Satu kalimat matematika besar yang memuat persis tulisan: "
                f"{isi}, dengan setiap garis bawah digambar sebagai kotak "
                f"kosong bergaris putus-putus. {_LARANG_HASIL}")

    if st == 'b_compose_decompose_shapes':
        if teks.startswith('Tersedia:'):
            keping = teks.split(':', 1)[1].split('(')[0].strip()
            return (f"Keping-keping bangun datar terpisah tersebar pada latar "
                    f"polos: {keping}. Setiap keping bergaris tepi tegas dan "
                    f"tidak saling bersentuhan. Jangan menampilkan bangun hasil "
                    f"gabungannya.")
        bangun = teks.replace('Gambar:', '').split('(')[0].strip()
        return (f"Gambar sebuah {bangun} utuh dengan garis tepi tegas pada latar "
                f"polos, tanpa garis bantu di dalamnya. Jangan menampilkan cara "
                f"menguraikannya menjadi bangun yang lebih kecil.")

    if st == 'c_pattern_neighbors':
        deret = teks.split(':', 1)[1].strip() if ':' in teks else teks
        depan = deret.lstrip().startswith('___')
        rinci = deret.replace('___', '').strip().strip(',').strip()
        posisi = ("satu kartu kosong bergaris putus-putus di ujung kiri, diikuti"
                  if depan else "diakhiri satu kartu kosong bergaris putus-putus "
                                "sesudah")
        return (f"Kartu-kartu angka berjajar mendatar dengan jarak sama: "
                f"{posisi} kartu berisi berurutan {rinci}. {_LARANG_HASIL}")

    if st == 'c_read_write_1000000':
        if teks.startswith('Nama bilangan'):
            nama = teks.split(':', 1)[1].strip()
            return (f"Satu kartu yang memuat persis nama bilangan dalam huruf: "
                    f"{nama}. Jangan menuliskan lambang angkanya.")
        return (f"Satu kartu bilangan yang memuat persis angka "
                f"{_angka_id(soal.get('n'))}, ditulis besar dan jelas. Jangan "
                f"menuliskan nama bilangannya dalam huruf.")

    # Bentuk daftar dan pembandingan pada nilai tempat tidak punya field `n`
    # tunggal, sehingga _deskripsi_nilai_tempat melewatinya; keduanya ditangani
    # bersama bentuk serupa pada desimal dan KPK/FPB.
    if st in ('c_decimal_compare', 'c_lcm_gcf', 'b_place_value',
              'c_place_value_1000000'):
        if '___' in teks:
            kiri, kanan = [x.strip() for x in teks.split('___', 1)]
            return (f"Dua kartu bilangan berdampingan: {kiri} di kiri dan "
                    f"{kanan} di kanan, dengan satu kotak kosong bergaris "
                    f"putus-putus di antaranya untuk simbol pembanding. "
                    f"{_LARANG_HASIL}")
        isi = teks.split(':', 1)[1].strip() if ':' in teks else teks
        return (f"Kartu-kartu bilangan terpisah berjajar mendatar dalam urutan "
                f"acak seperti tertulis: {isi}. {_LARANG_HASIL}")

    if st == 'c_lcm_gcf_problems':
        return (f"Kartu cerita yang memuat persis tulisan: {teks} Gambarkan "
                f"benda yang disebut cerita dalam jumlah yang disebutkan, tanpa "
                f"mengelompokkannya. {_LARANG_HASIL}")

    if st == 'c_fraction_compare':
        if '___' in teks:
            kiri, kanan = [x.strip() for x in teks.split('___', 1)]
            return (f"Dua kartu pecahan berdampingan: {kiri} di kiri dan {kanan} "
                    f"di kanan, dengan satu kotak kosong bergaris putus-putus di "
                    f"antaranya untuk simbol pembanding. {_LARANG_HASIL}")
        isi = teks.split(':', 1)[1].strip() if ':' in teks else teks
        return (f"Kartu-kartu pecahan terpisah berjajar mendatar dalam urutan "
                f"acak seperti tertulis: {isi}. Setiap pecahan ditulis bertingkat "
                f"dengan garis pecahan mendatar. {_LARANG_HASIL}")

    if st in ('c_ratio_language', 'c_part_part_whole_ratio'):
        return (f"Dua kelompok benda identik berdampingan pada latar polos, "
                f"jumlah masing-masing sesuai keterangan: {teks} Benda disusun "
                f"berbaris rapi agar mudah dihitung satu per satu. "
                f"{_LARANG_HASIL}")

    if st == 'c_equivalent_ratio_table':
        if teks.startswith('Tabel rasio dasar'):
            return (f"Kartu keterangan yang memuat persis tulisan: {teks} "
                    f"{_LARANG_HASIL}")
        baris = [b.strip() for b in teks.split(':', 1)[1].split('\n') if b.strip()]
        return (f"Tabel rasio dua kolom tanpa judul kolom, berisi {len(baris)} "
                f"baris berurutan: {'; '.join(baris)}. Setiap garis bawah "
                f"digambar sebagai sel kosong bergaris putus-putus. "
                f"{_LARANG_HASIL}")

    if st in ('c_ratio_word_problems', 'c_proportion', 'c_unit_rate', 'c_money'):
        return (f"Kartu cerita yang memuat persis tulisan: {teks} Tampilkan "
                f"ceritanya apa adanya tanpa tabel bantu atau langkah "
                f"perhitungan. {_LARANG_HASIL}")

    if st in ('c_probability_scale', 'c_probability_compare'):
        if teks.startswith('Label skala'):
            isi = teks.split(':', 1)[1].strip()
            return (f"Lima kartu label terpisah tersebar pada latar polos dalam "
                    f"urutan acak seperti tertulis: {isi}. Jangan menyusunnya "
                    f"berurutan dan jangan menggambar garis skala.")
        return (f"Gambar sesuai keterangan: {teks} Setiap benda digambar "
                f"terpisah dan mudah dihitung, kelompoknya diberi label. "
                f"{_LARANG_HASIL}")

    if st == 'c_spatial_views':
        if 'panel_tampak' in soal:
            from spatial_views import deskripsi_tampak
            return deskripsi_tampak(soal)
        return (f"Gambar sesuai keterangan: {teks} Bangun digambar dalam "
                f"pandangan miring dengan rusuk belakang putus-putus. Jangan "
                f"menampilkan tampak depan, atas, atau samping sebagai gambar "
                f"terpisah, dan jangan menuliskan nama bangunnya.")

    if st == 'c_shape_characteristics':
        return (f"Dua bangun ruang berdampingan pada latar polos sesuai "
                f"keterangan: {teks} Keduanya digambar miring dengan rusuk "
                f"belakang putus-putus dan diberi label A dan B. Jangan "
                f"menuliskan nama, jumlah sisi, rusuk, atau titik sudutnya.")

    if st == 'c_grid_map':
        isi = '; '.join(
            f"ikon {o['tempat']} berlabel '{o['tempat']}' di kolom "
            f"{o['kolom']} baris {o['baris']}" for o in soal['objek_peta'])
        return ("Peta persegi 5 kolom dan 5 baris. Label kolom A, B, C, D, E "
                "di tepi atas dari kiri ke kanan; label baris 1, 2, 3, 4, 5 "
                "di tepi kiri dari atas ke bawah. Di bawah peta tertulis "
                "'Urutan koordinat: (kolom, baris)'. Isi petak: "
                f"{isi}. Setiap ikon dan label utuh di tengah petaknya; "
                "petak lain kosong. Jangan mencetak pasangan koordinat pada "
                "ikon atau petak dan jangan menandai petak jawaban.")

    if st == 'c_clock_reading' and 'jam' in soal:
        jam, menit = soal['jam'], soal['menit']
        sudut_jam = (jam % 12) * 30 + menit / 2
        return ("Jam analog bundar dengan angka 1 sampai 12 dan 60 tanda menit "
                "berjarak sama; angka 12 di atas, 3 di kanan, 6 di bawah, "
                "dan 9 di kiri. Kedua jarum berpusat pada titik yang sama. "
                f"Jarum panjang berputar {menit * 6} derajat searah jarum jam "
                f"dari angka 12; jarum pendek berputar {sudut_jam:g} derajat "
                "searah jarum jam dari angka 12, dengan posisi pecahan jam "
                "yang tepat. Jarum pendek jelas lebih pendek. Tidak ada jarum "
                "detik, tampilan waktu digital, tulisan besar sudut, atau "
                "penanda tambahan pada angka yang ditunjuk.")

    if st == 'c_measure_angles' and 'busur derajat' in teks:
        return ("Busur derajat setengah lingkaran berada di atas garis mendatar. "
                "Titik pusatnya berimpit dengan titik sudut. Kaki pertama "
                "mengarah mendatar ke kanan, tepat pada 0 derajat skala dalam. "
                f"Kaki kedua membentuk bukaan {soal['besar_sudut']} derajat "
                "berlawanan arah jarum jam dari kaki pertama. Kedua kaki "
                "memanjang melewati tepi busur. Skala dalam naik dari 0 di "
                "kanan ke 180 di kiri; skala luar naik dari 0 di kiri ke 180 "
                "di kanan. Tanda skala setiap 1 derajat, garis lebih panjang "
                "setiap 5 derajat, angka utuh setiap 10 derajat pada kedua "
                "skala. Jangan menambahkan tulisan nilai sudut yang diukur "
                "atau sorotan pada tanda skala jawabannya.")

    if st in ('c_duration_concept', 'c_clock_reading', 'c_measure_angles',
              'c_angle_concept', 'c_angle_types', 'c_angle_draw'):
        if teks.startswith('Jenis sudut yang diminta'):
            return (f"Bidang gambar kosong dengan satu garis mendatar sebagai "
                    f"kaki awal sudut dan satu titik sudut bertanda di ujung "
                    f"kirinya. Kaki kedua belum digambar. Jangan menggambar "
                    f"sudut yang diminta.")
        if 'busur derajat' in teks:
            return (f"Sebuah busur derajat setengah lingkaran berskala terbaca "
                    f"diletakkan tepat pada sebuah sudut, titik pusat busur "
                    f"berimpit dengan titik sudut dan garis nol berimpit dengan "
                    f"salah satu kakinya. Jangan menuliskan besar sudutnya.")
        if teks.startswith('Besar sudut') or teks.startswith('Sudut'):
            return (f"Gambar sudut sesuai keterangan: {teks} Setiap sudut "
                    f"digambar dengan dua kaki lurus dan busur penanda pada "
                    f"bukaannya. Jangan menuliskan besar sudut dalam derajat.")
        if teks.startswith('Lihat gambar jam'):
            return (f"Sebuah jam analog bundar dengan angka 1 sampai 12, jarum "
                    f"pendek dan jarum panjang terlihat jelas berbeda panjang. "
                    f"Jangan menuliskan waktu dalam angka.")
        if teks.startswith('Jam '):
            return (f"Dua jam analog bundar berdampingan berlabel Jam 1 dan Jam "
                    f"2, masing-masing menunjuk waktu sesuai keterangan: {teks} "
                    f"Jangan menuliskan selisih waktunya.")
        return (f"Kartu keterangan waktu yang memuat persis tulisan: {teks} "
                f"{_LARANG_HASIL}")

    if st == 'b_mult_div_100':
        return (f"Model perkalian sesuai keterangan: {teks} Setiap kelompok "
                f"digambar terpisah dengan jarak jelas, isinya keping hitung "
                f"identik yang mudah dihitung. {_LARANG_HASIL}")

    if st in ('b_data_analyze', 'c_data_construct'):
        pas = list(zip(soal.get('kategori') or [], soal.get('jumlah') or []))
        rincian = '; '.join(f"{k}: {v}" for k, v in pas) or teks
        return (f"Tabel data dua kolom berjudul Kategori dan Jumlah dengan "
                f"{len(pas) or 4} baris, isi berurutan: {rincian}. Tampilkan "
                f"hanya tabelnya, tanpa diagram, urutan, atau perhitungan.")

    if st == 'b_unit_conversion':
        isi = teks.replace('...', '___')
        return (f"Satu kartu konversi mendatar yang memuat persis tulisan: "
                f"{isi}, dengan garis bawah digambar sebagai kotak kosong "
                f"bergaris putus-putus. {_LARANG_HASIL}")

    return None


def _deskripsi_nilai_tempat(soal):
    """Isi visual untuk stimulus nilai tempat; None bila bentuknya belum ditangani.

    Penandaan angka WAJIB menyebut tempatnya, bukan hanya nilai angkanya.
    Stimulus "Bilangan: 1.999 - angka 9 ditandai" ambigu karena ada tiga angka
    9, dan pembuat gambar tidak dapat menebak yang mana. Menyebut tempatnya di
    sini tidak membocorkan jawaban: yang dibaca anak hanyalah gambarnya, dan
    tugasnya justru menamai tempat itu sendiri.
    """
    n = soal.get('n')
    posisi = soal.get('posisi') or soal.get('tempat')
    angka = soal.get('angka_ditanya', soal.get('angka'))
    if n is None:
        return None
    tampil = f"{int(n):,}".replace(',', '.')
    if angka is not None and posisi:
        return (f"Kartu bilangan menampilkan {tampil} dalam angka besar. Angka "
                f"{angka} yang berdiri pada tempat {posisi} diberi lingkaran "
                f"penanda; angka lain tidak ditandai. Jangan menuliskan nama "
                f"tempat atau nilai angka mana pun pada gambar.")
    if posisi:
        return (f"Kartu bilangan menampilkan {tampil} dalam angka besar, dengan "
                f"keterangan singkat bahwa yang ditanyakan adalah tempat "
                f"{posisi}. Jangan menuliskan nilai angka pada tempat itu.")
    return (f"Kartu bilangan menampilkan {tampil} dalam angka besar, tanpa "
            f"penanda dan tanpa keterangan tambahan.")


def _deskripsi_b_measure_standard(soal):
    """Isi visual konkret untuk keempat bentuk tugas pengukuran baku."""
    benda = soal.get('benda')
    opsi = soal.get('opsi_benar')
    salah = soal.get('jenis_kesalahan')
    if opsi and salah and 'penggaris' in str(soal.get('teks', '')):
        return (f"Tiga panel berlabel A, B, dan C, masing-masing menampilkan "
                f"sebuah {benda} dan satu penggaris. Panel {opsi} menunjukkan "
                f"peletakan yang benar: penggaris sejajar benda dan angka nol "
                f"tepat di ujung kiri benda. Dua panel lain menunjukkan "
                f"kesalahan, salah satunya {_SALAH_PENGGARIS.get(salah, salah)}. "
                f"Jangan menandai panel mana yang benar dan jangan menuliskan "
                f"hasil pengukuran.")
    if opsi and salah:
        return (f"Tiga panel berlabel A, B, dan C, masing-masing menampilkan "
                f"sebuah timbangan dan {benda} yang akan ditimbang. Panel {opsi} "
                f"menunjukkan prosedur yang benar: jarum mulai dari nol dan benda "
                f"diletakkan utuh di tengah piringan. Dua panel lain menunjukkan "
                f"kesalahan, salah satunya {_SALAH_TIMBANGAN.get(salah, salah)}. "
                f"Jangan menandai panel mana yang benar dan jangan menuliskan "
                f"angka beratnya.")
    if soal.get('awal') is not None:
        awal = soal['awal']
        ujung = awal + soal.get('panjang', 0)
        return (f"Sebuah penggaris sentimeter mendatar dengan skala terbaca. "
                f"Satu benda lurus diletakkan di atasnya, ujung kirinya tepat di "
                f"angka {awal} dan ujung kanannya tepat di angka {ujung}. "
                f"Tampilkan angka pada skala; jangan menuliskan panjang benda.")
    if soal.get('berat') is not None:
        return (f"Sebuah timbangan berjarum dengan skala gram terbaca, jarum "
                f"menunjuk tepat pada {soal['berat']} gram. Tampilkan angka pada "
                f"skala; jangan menuliskan angka berat di luar skala.")
    raise ValueError(
        f"Soal {soal.get('id')}: bentuk b_measure_standard tidak dikenali, "
        f"deskripsi gambar tidak dapat disusun")


def tambah_stimulus_gambar(soal, st, ind_cfg):
    """Tambahkan field stimulus (jenis) dan deskripsi_gambar (konten spesifik) ke setiap soal."""
    soal['stimulus']        = ind_cfg.get('jenis_stimulus', _STIMULUS_TYPE.get(st, 'Gambar'))
    soal['deskripsi_gambar'] = _deskripsi_gambar(soal, st)
    return soal


def tambah_penjelasan(soal, st, jenis, operasi):
    """PGT menerima penjelasan konsep sebelum mengerjakan; PYN menerima perluasan sesudahnya.

    Isi berbasis keluarga tugas (`didaktis_slot`) didahulukan karena ia terikat
    pada stimulus konkret tiap soal. Rantai lama per `soal_type` dipakai hanya
    bila keluarganya belum ditulis; keduanya sama-sama mengangkat galat bila
    tidak ada yang terdaftar, sehingga kekosongan tidak pernah diisi diam-diam.
    """
    import didaktis_slot
    if jenis == 'PGT':
        baru = didaktis_slot.penjelasan_untuk(soal)
        soal['penjelasan_konsep'] = baru or _penjelasan_pgt(soal, st, operasi)
    elif jenis == 'PYN':
        baru = didaktis_slot.penerapan_untuk(soal)
        soal['penerapan_nyata'] = baru or _penerapan_nyata_pyn(soal, st, operasi)
    return soal


# ── dispatch: space & build ──────────────────────────────────────────────────

def get_param_space(ind_id, ind_cfg, jenis, global_cfg):
    st      = ind_cfg['soal_type']
    jp      = ind_cfg['jenis_params'][jenis]
    bp_key  = ind_cfg.get('benda_pool', 'benda_umum')
    benda   = get_pool(global_cfg, bp_key)
    tokoh   = get_pool(global_cfg, ind_cfg.get('tokoh_pool', 'tokoh'))
    satuan  = get_pool(global_cfg, ind_cfg.get('satuan_pool', 'satuan_panjang'))
    operasi = ind_cfg.get('operasi', 'penj')
    pembagi = ind_cfg.get('pembagi', 2)

    if st == 'kumpulan_benda':
        return space_kumpulan_benda(global_cfg, jp, benda)
    elif st == 'subitasi':
        return space_subitasi(global_cfg, jp, benda)
    elif st == 'perbandingan':
        return space_perbandingan(global_cfg, jp, benda)
    elif st == 'angka_tunggal':
        return space_angka_tunggal(global_cfg, jp)
    elif st == 'nama_bilangan':
        return space_nama_bilangan(global_cfg, jp)
    elif st == 'kumpulan_kartu':
        return space_kumpulan_kartu(global_cfg, jp, benda)
    elif st == 'kartu_angka_tersebar':
        return space_kartu_angka_tersebar(global_cfg, jp)
    elif st == 'nilai_tempat_blok':
        return space_nilai_tempat_blok(global_cfg, jp)
    elif st == 'number_bond':
        return space_number_bond(global_cfg, jp)
    elif st == 'tabel_nilai_tempat':
        return space_tabel_nilai_tempat(global_cfg, jp)
    elif st == 'kalimat_operasi':
        base = space_operasi(global_cfg, jp, operasi)
        if ind_cfg.get('orientasi') == 'campuran':
            # Both orientations: "a + b = ___" (kanan) and "___ = a + b" (kiri)
            return [(a, b, h, 'kanan') for (a, b, h) in base] + \
                   [(a, b, h, 'kiri')  for (a, b, h) in base]
        return base
    elif st == 'dua_kumpulan_operasi':
        return space_dua_kumpulan(global_cfg, jp, benda, operasi)
    elif st == 'kalimat_nb_operasi':
        return space_kalimat_nb(global_cfg, jp, operasi)
    elif st == 'kumpulan_coret':
        return space_kumpulan_coret(global_cfg, jp, benda)
    elif st == 'teks_cerita':
        return space_teks_cerita(global_cfg, jp, benda, tokoh, operasi)
    elif st == 'teks_cerita_tulis':
        return space_teks_cerita_tulis(global_cfg, jp, benda, tokoh, operasi)
    elif st in ('teks_cerita_nonrutin',):
        return space_teks_cerita_nonrutin(global_cfg, jp, benda, tokoh)
    elif st == 'kalimat_kotak':
        return space_kalimat_kotak(global_cfg, jp, operasi)
    elif st == 'pecahan_benda':
        combos = space_pecahan_benda(global_cfg, jp, benda, pembagi)
        if ind_cfg.get('mode') == 'identifikasi':
            combos = [c for c in combos if c[3]]
        return combos
    elif st == 'pecahan_kumpulan':
        combos = space_pecahan_kumpulan(global_cfg, jp, benda, pembagi)
        if ind_cfg.get('mode') == 'identifikasi':
            combos = [(b, n, pb, bag, sama) for (b, n, pb, bag, sama) in combos if sama]
        return combos
    elif st in ('pola_visual', 'pola_salin', 'pola_lanjut', 'pola_buat', 'pola_lengkap',
                'atribut_pola', 'atribut_lanjut'):
        return space_pola(global_cfg, jp)
    elif st == 'sortir_atribut':
        return space_sortir(global_cfg, jp)
    elif st == 'neraca_seimbang':
        return space_neraca_seimbang(global_cfg, jp)
    elif st == 'neraca_operasi':
        return space_neraca_operasi(global_cfg, jp, operasi)
    elif st == 'bangun_datar_grid':
        return space_bangun_datar(global_cfg, jp)
    elif st == 'benda_bangun_datar':
        return space_benda_bangun(global_cfg, jp)
    elif st == 'bangun_berlabel':
        return space_bangun_berlabel(global_cfg, jp)
    elif st == 'perbandingan_panjang':
        return space_perbandingan_benda(global_cfg, jp, benda)
    elif st == 'neraca_miring':
        return space_neraca_miring(global_cfg, jp, benda)
    elif st == 'pengukuran_acuan':
        return space_pengukuran_acuan(global_cfg, jp, benda, satuan)
    elif st == 'pengukuran_cara':
        return space_pengukuran_cara(global_cfg, jp, benda, satuan)
    elif st in ('pengukuran_hitung', 'neraca_satuan',
                'perkiraan_panjang', 'perkiraan_berat'):
        return space_pengukuran(global_cfg, jp, benda, satuan)
    elif st == 'dua_neraca':
        return space_dua_neraca(global_cfg, jp, benda)
    elif st == 'teks_pecahan':
        return space_teks_pecahan(global_cfg, jp, benda, tokoh, pembagi)
    elif st == 'perbandingan_angka':
        return space_perbandingan_angka(global_cfg, jp)
    elif st == 'urutan_angka':
        return space_urutan_angka(global_cfg, jp)
    elif st == 'kalimat_bersesuaian':
        return space_kalimat_bersesuaian(global_cfg, jp)
    elif st == 'pecahan_gambar_tulis':
        return space_pecahan_gambar_tulis(global_cfg, jp, get_pool(global_cfg, 'benda_pecahan'))
    elif st == 'bangun_koleksi':
        return space_bangun_koleksi(global_cfg, jp)
    elif st == 'bangun_susun':
        return space_bangun_susun(global_cfg, jp)
    elif st == 'bangun_bagi':
        return space_bangun_bagi(global_cfg, jp)
    elif st == 'bangun_ruang_grid':
        return space_bangun_ruang_grid(global_cfg, jp, get_pool(global_cfg, 'bangun_ruang'))
    elif st == 'bangun_ruang_benda':
        return space_bangun_ruang_benda(global_cfg, jp, get_pool(global_cfg, 'bangun_ruang'))
    elif st == 'bangun_ruang_berlabel':
        return space_bangun_ruang_berlabel(global_cfg, jp, get_pool(global_cfg, 'bangun_ruang'))
    elif st == 'bangun_ruang_ciri':
        return space_bangun_ruang_ciri(global_cfg, jp, get_pool(global_cfg, 'bangun_ruang'))
    elif st == 'bangun_ruang_detail':
        return space_bangun_ruang_detail(global_cfg, jp, get_pool(global_cfg, 'bangun_ruang'))
    elif st == 'bangun_ruang_koleksi':
        return space_bangun_ruang_koleksi(global_cfg, jp)
    elif st == 'posisi_relatif':
        return space_posisi_relatif(global_cfg, jp)
    elif st == 'denah_grid':
        return space_denah_grid(global_cfg, jp)
    elif st == 'durasi_aktivitas':
        return space_durasi_aktivitas(global_cfg, jp)
    elif st == 'turus_piktogram':
        return space_turus_piktogram(global_cfg, jp)
    elif st == 'sortir_kategori':
        return space_sortir_kategori(global_cfg, jp)
    elif st in ('data_turus', 'data_piktogram'):
        return space_data_tabel(global_cfg, jp)

    # ── Fase B implementasi ──────────────────────────────────────────────────
    if st == 'b_unknown_add_sub_100':
        return space_b_unknown_add_sub_100(ind_cfg, jp)

    if st == 'b_place_value':
        return space_b_place_value(ind_id, ind_cfg, jp)
    if st == 'b_decimal_sense':
        return space_b_decimal_sense(ind_id, ind_cfg, jp)
    if st == 'c_place_value_1000000':
        return space_c_place_value_1000000(ind_id, ind_cfg, jp)
    if st == 'b_patterns_add_sub_100':
        return space_b_patterns_add_sub_100(ind_id, ind_cfg, jp)
    if st == 'b_multiples_factors':
        return space_b_multiples_factors(ind_id, ind_cfg, jp)
    if st == 'c_operation_properties':
        return space_c_operation_properties(ind_id, ind_cfg, jp)

    if st == 'b_add_sub_1000':
        return space_b_add_sub_1000(ind_id, ind_cfg, jp)
    if st == 'b_number_sense':
        return space_b_number_sense(ind_id, ind_cfg, jp)
    if st == 'b_mult_div_100':
        return space_b_mult_div_100(ind_id, ind_cfg, jp)
    if st == 'b_fraction_compare':
        return space_b_fraction_compare(ind_id, ind_cfg, jp)
    if st == 'b_data_analyze':
        return space_b_data_analyze(ind_id, ind_cfg, jp)
    if st == 'b_shape_properties':
        return space_b_shape_properties(ind_id, ind_cfg, jp)
    if st == 'b_compose_decompose_shapes':
        return space_b_compose_decompose_shapes(ind_id, ind_cfg, jp)
    if st == 'b_measure_standard':
        return space_b_measure_standard(ind_id, ind_cfg, jp)
    if st == 'b_area_volume':
        return space_b_area_volume(ind_id, ind_cfg, jp)
    if st == 'b_tenths_hundredths_percent':
        return space_b_tenths_hundredths_percent(ind_id, ind_cfg, jp)
    if st == 'b_equivalent_fractions':
        return space_b_equivalent_fractions(ind_id, ind_cfg, jp)
    if st == 'b_money_thousands':
        return space_b_money_thousands(ind_id, ind_cfg, jp)
    if st == 'b_data_construct':
        return space_b_data_construct(ind_id, ind_cfg, jp)
    if st == 'b_unit_conversion':
        return space_b_unit_conversion(ind_id, ind_cfg, jp)

    if st == 'c_read_write_1000000':
        return space_c_read_write_1000000(ind_id, ind_cfg, jp)
    if st == 'c_four_operations_100000':
        return space_c_four_operations_100000(ind_id, ind_cfg, jp)
    if st == 'c_unknown_operations':
        return space_c_unknown_operations(ind_id, ind_cfg, jp)
    if st == 'c_multiples_factors':
        return space_c_multiples_factors(ind_id, ind_cfg, jp)
    if st == 'c_lcm_gcf':
        return space_c_lcm_gcf(ind_id, ind_cfg, jp)
    if st == 'c_lcm_gcf_problems':
        return space_c_lcm_gcf_problems(ind_id, ind_cfg, jp)
    if st == 'c_fraction_compare':
        return space_c_fraction_compare(ind_id, ind_cfg, jp)
    if st == 'c_fraction_add_sub':
        return space_c_fraction_add_sub(ind_id, ind_cfg, jp)
    if st == 'c_fraction_mult_div':
        return space_c_fraction_mult_div(ind_id, ind_cfg, jp)
    if st == 'c_fraction_conversion':
        return space_c_fraction_conversion(ind_id, ind_cfg, jp)
    if st == 'c_decimal_compare':
        return space_c_decimal_compare(ind_id, ind_cfg, jp)
    if st == 'c_money':
        return space_c_money(ind_id, ind_cfg, jp)
    if st == 'c_multiplicative_patterns':
        return space_c_multiplicative_patterns(ind_id, ind_cfg, jp)
    if st == 'c_pattern_neighbors':
        return space_c_pattern_neighbors(ind_id, ind_cfg, jp)
    if st == 'c_perimeter_area':
        return space_c_perimeter_area(ind_id, ind_cfg, jp)
    if st == 'c_kalender':
        return space_c_kalender(ind_id, ind_cfg, jp)
    if st == 'c_time_conversion':
        return space_c_time_conversion(ind_id, ind_cfg, jp)
    if st == 'c_clock_reading':
        return space_c_clock_reading(ind_id, ind_cfg, jp)
    if st == 'c_duration_concept':
        return space_c_duration_concept(ind_id, ind_cfg, jp)
    if st == 'c_duration_problems':
        return space_c_duration_problems(ind_id, ind_cfg, jp)
    if st == 'c_angle_concept':
        return space_c_angle_concept(ind_id, ind_cfg, jp)
    if st == 'c_angle_types':
        return space_c_angle_types(ind_id, ind_cfg, jp)
    if st == 'c_measure_angles':
        return space_c_measure_angles(ind_id, ind_cfg, jp)
    if st == 'c_unknown_angles':
        return space_c_unknown_angles(ind_id, ind_cfg, jp)
    if st == 'c_angle_draw':
        return space_c_angle_draw(ind_id, ind_cfg, jp)
    if st == 'c_compose_decompose_3d':
        return space_c_compose_decompose_3d(ind_id, ind_cfg, jp)
    if st == 'c_shape_characteristics':
        return space_c_shape_characteristics(ind_id, ind_cfg, jp)
    if st == 'c_spatial_views':
        return space_c_spatial_views(ind_id, ind_cfg, jp)
    if st == 'c_grid_map':
        return space_c_grid_map(ind_id, ind_cfg, jp)
    if st == 'c_data_analysis':
        return space_c_data_analysis(ind_id, ind_cfg, jp)
    if st == 'c_data_construct':
        return space_c_data_construct(ind_id, ind_cfg, jp)
    if st == 'c_probability_scale':
        return space_c_probability_scale(ind_id, ind_cfg, jp)
    if st == 'c_probability_compare':
        return space_c_probability_compare(ind_id, ind_cfg, jp)
    if st == 'c_ratio_language':
        return space_c_ratio_language(ind_id, ind_cfg, jp)
    if st == 'c_equivalent_ratio_table':
        return space_c_equivalent_ratio_table(ind_id, ind_cfg, jp)
    if st == 'c_part_part_whole_ratio':
        return space_c_part_part_whole_ratio(ind_id, ind_cfg, jp)
    if st == 'c_ratio_word_problems':
        return space_c_ratio_word_problems(ind_id, ind_cfg, jp)
    if st == 'c_proportion':
        return space_c_proportion(ind_id, ind_cfg, jp)
    if st == 'c_unit_rate':
        return space_c_unit_rate(ind_id, ind_cfg, jp)


    if st in _FASE_BC_TYPES:
        raise SoalTypeTidakTerdaftar(
            f"soal_type '{st}' (Fase B/C) belum diimplementasi — "
            f"tulis space_{st}() lalu daftarkan di get_param_space() (indikator {ind_id})")

    raise SoalTypeTidakTerdaftar(
        f"soal_type '{st}' tidak punya ruang parameter terdaftar "
        f"di get_param_space (indikator {ind_id})")

def _auto_pilihan_fallback(soal, ind_id, jenis, no):
    """Fallback: generate pilihan {a,b,c} when build_* forgot to add it.

    Called only for Otomatis soal that have jawaban but no pilihan.
    If jawaban is int: use make_pilihan_angka.
    If jawaban is str: build text pilihan with original as one option.
    """
    import hashlib as _hlib
    import random as _rnd
    jaw = soal.get('jawaban')
    seed = f"{ind_id}:{jenis}:{no}:autopil"
    if 'urutkan' in (soal.get('pertanyaan') or '').lower() and isinstance(soal.get('bilangan'), list):
        vals = soal['bilangan']
        ascending = 'terkecil ke terbesar' in soal['pertanyaan'].lower()
        benar = sorted(vals, reverse=not ascending)
        import itertools
        distractors = [sorted(vals, reverse=ascending)]
        distractors.extend(p for p in itertools.permutations(vals)
                           if list(p) != benar and list(p) != distractors[0])
        distractors = distractors[:2]
        choices = [', '.join(_fmt(n) for n in opsi) for opsi in [benar, *distractors]]
        if len(set(choices)) != 3:
            raise ValueError(f'Pengecoh urutan tidak unik: {soal.get("id")}')
        pilihan, jawaban = _make_pilihan_teks3(choices, choices[0], seed)
        soal['pilihan'], soal['jawaban'] = pilihan, jawaban
        return soal
    if isinstance(jaw, int):
        pilihan, jawaban = make_pilihan_angka(jaw, seed)
        soal['pilihan'] = pilihan
        soal['jawaban'] = jawaban
    elif isinstance(jaw, float):
        benar = jaw
        candidates_f = [round(benar + d, 2)
                        for d in (-0.1, 0.1, 0.2, -0.2, 0.5, -0.5)
                        if round(benar + d, 2) != benar and round(benar + d, 2) >= 0]
        rng = _rnd.Random(int(_hlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        rng.shuffle(candidates_f)
        w1, w2 = candidates_f[0], candidates_f[1]
        choices = [benar, w1, w2]
        rng.shuffle(choices)
        labels = ['a', 'b', 'c']
        pilihan = {labels[i]: choices[i] for i in range(3)}
        jawaban = labels[choices.index(benar)]
        soal['pilihan'] = pilihan
        soal['jawaban'] = jawaban
    elif isinstance(jaw, str) and jaw:
        if 'urutkan' in (soal.get('pertanyaan') or '').lower() and 'bilangan' in soal:
            vals = soal['bilangan']
            ascending = 'terkecil ke terbesar' in soal['pertanyaan'].lower()
            benar = sorted(vals, reverse=not ascending)
            import itertools
            distractors = [sorted(vals, reverse=ascending)]
            distractors.extend(p for p in itertools.permutations(vals)
                               if list(p) != benar and list(p) != distractors[0])
            distractors = distractors[:2]
            choices = [', '.join(_fmt(n) for n in opsi) for opsi in [benar, *distractors]]
            if len(set(choices)) != 3:
                raise ValueError(f'Pengecoh urutan tidak unik: {soal.get("id")}')
            pilihan, jawaban = _make_pilihan_teks3(choices, choices[0], seed)
            soal['pilihan'] = pilihan
            soal['jawaban'] = jawaban
            return soal
        # String jawaban: keep the correct answer, add generic distractors
        rng = _rnd.Random(int(_hlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        alt1 = jaw + " (pengecoh A)"
        alt2 = jaw + " (pengecoh B)"
        choices = [jaw, alt1, alt2]
        rng.shuffle(choices)
        labels = ['a', 'b', 'c']
        pilihan = {labels[i]: choices[i] for i in range(3)}
        jawaban = labels[choices.index(jaw)]
        soal['pilihan'] = pilihan
        soal['jawaban'] = jawaban
    return soal

def build_soal(ind_id, ind_cfg, jenis, no, combo, global_cfg):
    st       = ind_cfg['soal_type']
    operasi  = ind_cfg.get('operasi', 'penj')
    strategi = ind_cfg.get('strategi', None)

    if st == 'kumpulan_benda':
        soal = build_kumpulan_benda(ind_id, jenis, no, combo)
    elif st == 'subitasi':
        soal = build_subitasi(ind_id, jenis, no, combo, global_cfg)
    elif st == 'perbandingan':
        soal = build_perbandingan(ind_id, jenis, no, combo)
    elif st == 'angka_tunggal':
        soal = build_angka_tunggal(ind_id, jenis, no, combo)
    elif st == 'nama_bilangan':
        soal = build_nama_bilangan(ind_id, jenis, no, combo, variasi=ind_cfg.get('variasi'))
    elif st == 'kumpulan_kartu':
        soal = build_kumpulan_kartu(ind_id, jenis, no, combo)
    elif st == 'kartu_angka_tersebar':
        soal = build_kartu_angka_tersebar(ind_id, jenis, no, combo)
    elif st == 'nilai_tempat_blok':
        soal = build_nilai_tempat_blok(ind_id, jenis, no, combo)
    elif st == 'number_bond':
        soal = build_number_bond(ind_id, jenis, no, combo)
    elif st == 'tabel_nilai_tempat':
        soal = build_tabel_nilai_tempat(ind_id, jenis, no, combo)
    elif st == 'kalimat_operasi':
        soal = build_kalimat_operasi(ind_id, jenis, no, combo, operasi, strategi=strategi)
    elif st == 'dua_kumpulan_operasi':
        soal = build_dua_kumpulan_operasi(ind_id, jenis, no, combo, operasi)
    elif st == 'kalimat_nb_operasi':
        soal = build_kalimat_nb_operasi(ind_id, jenis, no, combo, operasi)
    elif st == 'kumpulan_coret':
        soal = build_kumpulan_coret(ind_id, jenis, no, combo)
    elif st == 'teks_cerita':
        soal = build_teks_cerita(ind_id, jenis, no, combo, operasi)
    elif st == 'teks_cerita_tulis':
        soal = build_teks_cerita_tulis(ind_id, jenis, no, combo, operasi)
    elif st == 'teks_cerita_nonrutin':
        kategori = ind_cfg['kategori_per_jenis'][jenis][no - 1]
        soal = build_teks_cerita_nonrutin(ind_id, jenis, no, combo, kategori)
    elif st == 'kalimat_kotak':
        soal = build_kalimat_kotak(
            ind_id, jenis, no, combo, operasi,
            konteks_cerita=bool(ind_cfg.get('konteks_cerita')))
    elif st == 'pecahan_benda':
        soal = build_pecahan_benda(ind_id, jenis, no, combo, mode=ind_cfg.get('mode'))
    elif st == 'pecahan_kumpulan':
        soal = build_pecahan_kumpulan(ind_id, jenis, no, combo, mode=ind_cfg.get('mode'))
    elif st in ('pola_visual', 'pola_salin'):
        soal = build_pola_susun(ind_id, jenis, no, combo)
    elif st in ('pola_lanjut', 'atribut_lanjut'):
        soal = build_pola_visual(ind_id, jenis, no, combo)
    elif st == 'pola_buat':
        soal = build_pola_buat(ind_id, jenis, no, combo)
    elif st in ('pola_lengkap', 'atribut_pola'):
        soal = build_pola_lengkap(ind_id, jenis, no, combo)
    elif st == 'sortir_atribut':
        soal = build_sortir_atribut(ind_id, jenis, no, combo)
    elif st == 'neraca_seimbang':
        soal = build_neraca_seimbang(ind_id, jenis, no, combo)
    elif st == 'neraca_operasi':
        soal = build_neraca_operasi(ind_id, jenis, no, combo, operasi)
    elif st == 'bangun_datar_grid':
        soal = build_bangun_datar(ind_id, jenis, no, combo)
    elif st == 'benda_bangun_datar':
        soal = build_benda_bangun(ind_id, jenis, no, combo)
    elif st == 'bangun_berlabel':
        soal = build_bangun_berlabel(ind_id, jenis, no, combo)
    elif st == 'perbandingan_panjang':
        soal = build_perbandingan_panjang(ind_id, jenis, no, combo)
    elif st == 'pengukuran_hitung':
        soal = build_pengukuran_hitung(ind_id, jenis, no, combo)
    elif st == 'pengukuran_cara':
        soal = build_pengukuran_cara(ind_id, jenis, no, combo)
    elif st == 'pengukuran_acuan':
        soal = build_pengukuran_acuan(ind_id, jenis, no, combo)
    elif st == 'neraca_satuan':
        soal = build_neraca_satuan(ind_id, jenis, no, combo)
    elif st == 'perkiraan_panjang':
        soal = build_perkiraan(ind_id, jenis, no, combo, 'panjang')
    elif st == 'perkiraan_berat':
        soal = build_perkiraan(ind_id, jenis, no, combo, 'berat')
    elif st == 'neraca_miring':
        soal = build_neraca_miring(ind_id, jenis, no, combo)
    elif st == 'dua_neraca':
        soal = build_dua_neraca(ind_id, jenis, no, combo)
    elif st == 'teks_pecahan':
        soal = build_teks_pecahan(ind_id, jenis, no, combo)
    elif st == 'perbandingan_angka':
        soal = build_perbandingan_angka(ind_id, jenis, no, combo)
    elif st == 'urutan_angka':
        soal = build_urutan_angka(ind_id, jenis, no, combo)
    elif st == 'kalimat_bersesuaian':
        soal = build_kalimat_bersesuaian(ind_id, jenis, no, combo)
    elif st == 'pecahan_gambar_tulis':
        soal = build_pecahan_gambar_tulis(ind_id, jenis, no, combo)
    elif st == 'bangun_koleksi':
        soal = build_bangun_koleksi(ind_id, jenis, no, combo)
    elif st == 'bangun_susun':
        soal = build_bangun_susun(ind_id, jenis, no, combo)
    elif st == 'bangun_bagi':
        soal = build_bangun_bagi(ind_id, jenis, no, combo)
    elif st == 'bangun_ruang_grid':
        soal = build_bangun_ruang_grid(ind_id, jenis, no, combo)
    elif st == 'bangun_ruang_benda':
        soal = build_bangun_ruang_benda(ind_id, jenis, no, combo)
    elif st == 'bangun_ruang_berlabel':
        soal = build_bangun_ruang_berlabel(ind_id, jenis, no, combo)
    elif st == 'bangun_ruang_ciri':
        soal = build_bangun_ruang_ciri(ind_id, jenis, no, combo)
    elif st == 'bangun_ruang_detail':
        soal = build_bangun_ruang_detail(ind_id, jenis, no, combo)
    elif st == 'bangun_ruang_koleksi':
        soal = build_bangun_ruang_koleksi(ind_id, jenis, no, combo)
    elif st == 'posisi_relatif':
        soal = build_posisi_relatif(ind_id, jenis, no, combo)
    elif st == 'denah_grid':
        soal = build_denah_grid(ind_id, jenis, no, combo)
    elif st == 'durasi_aktivitas':
        soal = build_durasi_aktivitas(ind_id, jenis, no, combo)
    elif st == 'turus_piktogram':
        soal = build_turus_piktogram(ind_id, jenis, no, combo)
    elif st == 'sortir_kategori':
        soal = build_sortir_kategori(ind_id, jenis, no, combo)
    elif st in ('data_turus', 'data_piktogram'):
        soal = build_data_tabel(ind_id, jenis, no, combo,
                                'turus' if st == 'data_turus' else 'piktogram')
    elif st == 'b_unknown_add_sub_100':
        soal = build_b_unknown_add_sub_100(ind_id, jenis, no, combo)
    elif st == 'b_place_value':
        soal = build_b_place_value(ind_id, jenis, no, combo)
    elif st == 'b_decimal_sense':
        soal = build_b_decimal_sense(ind_id, jenis, no, combo)
    elif st == 'c_place_value_1000000':
        soal = build_c_place_value_1000000(ind_id, jenis, no, combo)
    elif st == 'b_patterns_add_sub_100':
        soal = build_b_patterns_add_sub_100(ind_id, jenis, no, combo)
    elif st == 'b_multiples_factors':
        soal = build_b_multiples_factors(ind_id, jenis, no, combo)
    elif st == 'c_operation_properties':
        soal = build_c_operation_properties(ind_id, jenis, no, combo)
    elif st == 'b_add_sub_1000':
        soal = build_b_add_sub_1000(ind_id, jenis, no, combo)
    elif st == 'b_number_sense':
        soal = build_b_number_sense(ind_id, jenis, no, combo)
    elif st == 'b_mult_div_100':
        soal = build_b_mult_div_100(ind_id, jenis, no, combo)
    elif st == 'b_fraction_compare':
        soal = build_b_fraction_compare(ind_id, jenis, no, combo)
    elif st == 'b_data_analyze':
        soal = build_b_data_analyze(ind_id, jenis, no, combo)
    elif st == 'b_shape_properties':
        soal = build_b_shape_properties(ind_id, jenis, no, combo)
    elif st == 'b_compose_decompose_shapes':
        soal = build_b_compose_decompose_shapes(ind_id, jenis, no, combo)
    elif st == 'b_measure_standard':
        soal = build_b_measure_standard(ind_id, jenis, no, combo)
    elif st == 'b_area_volume':
        soal = build_b_area_volume(ind_id, jenis, no, combo)
    elif st == 'b_tenths_hundredths_percent':
        soal = build_b_tenths_hundredths_percent(ind_id, jenis, no, combo)
    elif st == 'b_equivalent_fractions':
        soal = build_b_equivalent_fractions(ind_id, jenis, no, combo)
    elif st == 'b_money_thousands':
        soal = build_b_money_thousands(ind_id, jenis, no, combo)
    elif st == 'b_data_construct':
        soal = build_b_data_construct(ind_id, jenis, no, combo)
    elif st == 'b_unit_conversion':
        soal = build_b_unit_conversion(ind_id, jenis, no, combo)

    elif st == 'c_read_write_1000000':
        soal = build_c_read_write_1000000(ind_id, jenis, no, combo)
    elif st == 'c_four_operations_100000':
        soal = build_c_four_operations_100000(ind_id, jenis, no, combo)
    elif st == 'c_unknown_operations':
        soal = build_c_unknown_operations(ind_id, jenis, no, combo)
    elif st == 'c_multiples_factors':
        soal = build_c_multiples_factors(ind_id, jenis, no, combo)
    elif st == 'c_lcm_gcf':
        soal = build_c_lcm_gcf(ind_id, jenis, no, combo)
    elif st == 'c_lcm_gcf_problems':
        soal = build_c_lcm_gcf_problems(ind_id, jenis, no, combo)
    elif st == 'c_fraction_compare':
        soal = build_c_fraction_compare(ind_id, jenis, no, combo)
    elif st == 'c_fraction_add_sub':
        soal = build_c_fraction_add_sub(ind_id, jenis, no, combo)
    elif st == 'c_fraction_mult_div':
        soal = build_c_fraction_mult_div(ind_id, jenis, no, combo)
    elif st == 'c_fraction_conversion':
        soal = build_c_fraction_conversion(ind_id, jenis, no, combo)
    elif st == 'c_decimal_compare':
        soal = build_c_decimal_compare(ind_id, jenis, no, combo)
    elif st == 'c_money':
        soal = build_c_money(ind_id, jenis, no, combo)
    elif st == 'c_multiplicative_patterns':
        soal = build_c_multiplicative_patterns(ind_id, jenis, no, combo)
    elif st == 'c_pattern_neighbors':
        soal = build_c_pattern_neighbors(ind_id, jenis, no, combo)
    elif st == 'c_perimeter_area':
        soal = build_c_perimeter_area(ind_id, jenis, no, combo)
    elif st == 'c_kalender':
        soal = build_c_kalender(ind_id, jenis, no, combo)
    elif st == 'c_time_conversion':
        soal = build_c_time_conversion(ind_id, jenis, no, combo)
    elif st == 'c_clock_reading':
        soal = build_c_clock_reading(ind_id, jenis, no, combo)
    elif st == 'c_duration_concept':
        soal = build_c_duration_concept(ind_id, jenis, no, combo)
    elif st == 'c_duration_problems':
        soal = build_c_duration_problems(ind_id, jenis, no, combo)
    elif st == 'c_angle_concept':
        soal = build_c_angle_concept(ind_id, jenis, no, combo)
    elif st == 'c_angle_types':
        soal = build_c_angle_types(ind_id, jenis, no, combo)
    elif st == 'c_measure_angles':
        soal = build_c_measure_angles(ind_id, jenis, no, combo)
    elif st == 'c_unknown_angles':
        soal = build_c_unknown_angles(ind_id, jenis, no, combo)
    elif st == 'c_angle_draw':
        soal = build_c_angle_draw(ind_id, jenis, no, combo)
    elif st == 'c_compose_decompose_3d':
        soal = build_c_compose_decompose_3d(ind_id, jenis, no, combo)
    elif st == 'c_shape_characteristics':
        soal = build_c_shape_characteristics(ind_id, jenis, no, combo)
    elif st == 'c_spatial_views':
        soal = build_c_spatial_views(ind_id, jenis, no, combo)
    elif st == 'c_grid_map':
        soal = build_c_grid_map(ind_id, jenis, no, combo)
    elif st == 'c_data_analysis':
        soal = build_c_data_analysis(ind_id, jenis, no, combo)
    elif st == 'c_data_construct':
        soal = build_c_data_construct(ind_id, jenis, no, combo)
    elif st == 'c_probability_scale':
        soal = build_c_probability_scale(ind_id, jenis, no, combo)
    elif st == 'c_probability_compare':
        soal = build_c_probability_compare(ind_id, jenis, no, combo)
    elif st == 'c_ratio_language':
        soal = build_c_ratio_language(ind_id, jenis, no, combo)
    elif st == 'c_equivalent_ratio_table':
        soal = build_c_equivalent_ratio_table(ind_id, jenis, no, combo)
    elif st == 'c_part_part_whole_ratio':
        soal = build_c_part_part_whole_ratio(ind_id, jenis, no, combo)
    elif st == 'c_ratio_word_problems':
        soal = build_c_ratio_word_problems(ind_id, jenis, no, combo)
    elif st == 'c_proportion':
        soal = build_c_proportion(ind_id, jenis, no, combo)
    elif st == 'c_unit_rate':
        soal = build_c_unit_rate(ind_id, jenis, no, combo)

    elif st in _FASE_BC_TYPES:
        # ── FASE B/C STUB ────────────────────────────────────────────────────
        # soal_type ini belum diimplementasi. Tulis build_{st}() lalu
        # daftarkan di sini menggantikan raise ini.
        raise SoalTypeTidakTerdaftar(
            f"soal_type '{st}' (Fase B/C) belum diimplementasi — "
            f"tulis build_{st}() lalu daftarkan di build_soal() (indikator {ind_id})")
    else:
        raise SoalTypeTidakTerdaftar(
            f"soal_type '{st}' tidak punya pembangun terdaftar "
            f"di build_soal (indikator {ind_id})")

    tambah_penjelasan(soal, st, jenis, operasi)
    tambah_stimulus_gambar(soal, st, ind_cfg)
    # Fallback: pastikan soal Otomatis punya pilihan sebelum kategori diproses
    if ind_cfg.get('penilaian') == 'Otomatis' and not isinstance(soal.get('pilihan'), dict):
        soal = _auto_pilihan_fallback(soal, ind_id, jenis, no)
    kategori = ind_cfg['kategori_per_jenis'][jenis][no - 1]
    soal = terapkan_kategori_dan_penilaian(
        soal, kategori, ind_cfg['penilaian'], soal_type=st)
    if st == 'c_spatial_views' and 'panel_tampak' in soal and soal['metode_penilaian'] == 'Orang tua':
        # Tetap satu kriteria: identifikasi panel. Ukuran hanya memperjelas
        # acuan orang tua, bukan tuntutan anak menyebutkan ukuran atau alasan.
        soal['rubrik'] = [
            f"Anak menunjuk atau menyebut {soal['jawaban']} sebagai tampak "
            f"{soal['arah_tampak']} susunan dengan panjang {soal['panjang_kubus']}, "
            f"kedalaman {soal['lebar_kubus']}, dan tinggi {soal['tinggi_kubus']} kubus."
        ]
    soal = pisahkan_pertanyaan_dari_panduan(soal)
    soal = rapikan_panduan(soal)
    soal = terapkan_panduan_berslot(soal)
    soal['prompt_gambar'] = build_image_prompt(soal)
    # Gap 1: hash dihitung langsung dari prompt, bukan post-hoc
    soal['prompt_gambar_hash'] = image_prompt_hash(soal)
    soal['prompt_aset'] = build_asset_prompts(soal)
    soal['status_visual'] = 'MENUNGGU_CHATGPT_SITES'
    # Gap 1: sertakan field hierarki lengkap di setiap soal
    soal['cp_id'] = ind_cfg.get('cp_id', '')
    soal['atp_id'] = ind_cfg.get('atp_id', '')
    soal['tp_id'] = ind_cfg.get('tp_id', '')
    soal['tp_rumusan'] = ind_cfg.get('tp_rumusan', '')
    soal['km_id'] = ind_cfg.get('km_id', '')
    soal['km_rumusan'] = ind_cfg.get('km_rumusan', '')
    soal['indikator_rumusan'] = ind_cfg.get('indikator_rumusan', '')
    # Hash spesifikasi mencakup semua field sumber; hitung setelah hierarki
    # lengkap ditambahkan agar validasi ulang menghasilkan hash yang sama.
    soal['spesifikasi_visual'] = build_visual_spec(ind_id, st, soal)
    return soal

# ════════════════════════════════════════════════════════════════════════════
# FASE B — IMPLEMENTASI soal_type
# ════════════════════════════════════════════════════════════════════════════

# ── b_unknown_add_sub_100 ────────────────────────────────────────────────────
# KM-MTK-B-K3-A.1-01 (penjumlahan) dan -02 (pengurangan)
# Kalimat matematika dengan satu bilangan belum diketahui, sampai 100.
# Dibedakan dari kalimat_kotak Fase A oleh rentang angka dan tanpa konteks cerita.

def space_b_unknown_add_sub_100(ind_cfg, jenis_p):
    operasi = ind_cfg.get('operasi', 'penj')
    if operasi == 'penj':
        # combo: (posisi, a, b, c)  — posisi: 'pertama'=___+b=c, 'kedua'=a+___=c
        c_min = jenis_p.get('c_min', 10)
        c_max = jenis_p.get('c_max', 50)
        dk_max = jenis_p.get('diketahui_max', c_max - 1)
        combos = []
        for c in range(c_min, c_max + 1):
            for b in range(1, min(c, dk_max + 1)):
                a = c - b
                if a >= 1:
                    combos.append(('kedua', a, b, c))    # a + ___ = c
                    combos.append(('pertama', a, b, c))  # ___ + b = c
        return combos
    else:  # kur: a - ___ = c  atau  ___ - b = c
        a_min = jenis_p.get('a_min', 10)
        a_max = jenis_p.get('a_max', 50)
        dk_max = jenis_p.get('diketahui_max', a_max - 1)
        combos = []
        for a in range(a_min, a_max + 1):
            for b in range(1, min(a, dk_max + 1)):
                c = a - b
                if c >= 0:
                    combos.append(('b', a, b, c))        # a - ___ = c
                    combos.append(('a', a, b, c))        # ___ - b = c
        return combos


def build_b_unknown_add_sub_100(ind_id, jenis, no, combo):
    posisi, a, b, c = combo
    operasi = 'penj' if posisi in ('pertama', 'kedua') else 'kur'
    if operasi == 'penj':
        if posisi == 'kedua':
            teks = f"{a} + ___ = {c}"
            jawaban_benar = b
        else:
            teks = f"___ + {b} = {c}"
            jawaban_benar = a
    else:
        if posisi == 'b':
            teks = f"{a} − ___ = {c}"
            jawaban_benar = b
        else:
            teks = f"___ − {b} = {c}"
            jawaban_benar = a
    seed = f"{seed_base(ind_id)}:{jenis}:{teks}"
    pilihan, jawaban = make_pilihan_angka(jawaban_benar, seed, n_max=max(jawaban_benar + 10, c + 5))
    pertanyaan = "Tentukan nilai bilangan yang belum diketahui."
    panduan = (f"Tampilkan kalimat matematika sebagai stimulus: {teks}. "
               f"Sampaikan pertanyaan: '{pertanyaan}' "
               f"Jawaban: {jawaban_benar}.")
    return {
        "id":        soal_id(ind_id, jenis, no),
        "jenis":     jenis,
        "no":        no,
        "teks":      teks,
        "posisi_kotak": posisi,
        "a": a, "b": b, "c": c,
        "operasi":   operasi,
        "pertanyaan": pertanyaan,
        "pilihan":   pilihan,
        "jawaban":   jawaban,
        "panduan":   panduan,
    }




# ════════════════════════════════════════════════════════════════════════════
# b_place_value — bilangan cacah s.d. 10.000
# Subtype dikodekan di combo[0]: nfl ldc nt va cmp srt kmp dkp
# ════════════════════════════════════════════════════════════════════════════

def _pv_combos_single(subtype, jp):
    step = jp.get("step", 500)
    return [(subtype, n) for n in range(jp["n_min"], jp["n_max"] + 1, step)]


def _pv_combos_posisi(subtype, jp, nama_tempat_pool):
    step = jp.get("step", 500)
    pool = jp.get("posisi_pool", nama_tempat_pool)
    return [(subtype, n, p)
            for n in range(jp["n_min"], jp["n_max"] + 1, step)
            for p in pool
            if _digit_at(n, p) != 0]


def space_b_place_value(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "nfl")
    if sub in ("nfl", "ldc", "dkp"):
        return _pv_combos_single(sub, jp)
    if sub in ("nt", "va"):
        return _pv_combos_posisi(sub, jp, _NAMA_TEMPAT_B)
    if sub == "cmp":
        step = jp.get("step", 500)
        bil = list(range(jp["n_min"], jp["n_max"] + 1, step))
        combos = []
        for i, a in enumerate(bil):
            for b in bil[i + 1: i + 6]:
                combos += [("cmp", a, b), ("cmp", b, a)]
        return combos
    if sub == "srt":
        step = jp.get("step", 1000)
        bil = list(range(jp["n_min"], jp["n_max"] + 1, step))
        ng = jp.get("n_per_group", 3)
        combos = []
        for i in range(0, len(bil) - ng + 1):
            g = tuple(bil[i: i + ng])
            if len(g) == ng:
                for arah in ("naik", "turun"):
                    combos.append(("srt", g, arah))
        return combos
    if sub == "kmp":
        r_min, r_max = jp.get("r_min", 1), jp.get("r_max", 9)
        hs, ts, ss = jp.get("h_step", 2), jp.get("t_step", 3), jp.get("s_step", 3)
        combos = []
        for r in range(r_min, r_max + 1):
            for h in range(0, 10, hs):
                for t in range(0, 10, ts):
                    for s in range(0, 10, ss):
                        n = r * 1000 + h * 100 + t * 10 + s
                        if jp["n_min"] <= n <= jp["n_max"]:
                            combos.append(("kmp", r, h, t, s))
        return combos
    return _pv_combos_single("nfl", jp)


def build_b_place_value(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)

    if sub == "nfl":
        _, n = combo
        nama = angka_ke_kata(n)
        seed = f"{seed_base(ind_id)}:{jenis}:nfl:{n}"
        w1, w2 = _pilihan_bilangan_dekat(n, seed, 1, 9999)
        opts = [nama, angka_ke_kata(w1), angka_ke_kata(w2)]
        pil, jaw = _make_pilihan_teks3(opts, nama, seed)
        panduan = (f"Tampilkan lambang bilangan {_fmt(n)}. "
                   f"Tanya nama bilangannya. Jawaban: {nama}.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n,
                "teks": f"Bilangan: {_fmt(n)}",
                "pertanyaan": "Apa nama bilangan tersebut dalam bahasa Indonesia?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "ldc":
        _, n = combo
        nama = angka_ke_kata(n)
        rubrik = [f"Anak menuliskan lambang bilangan yang tepat: {n}.",
                  f"Setiap angka pada {n} berada di posisi nilai tempat yang "
                  f"benar, dan jumlah angkanya tepat {len(str(abs(n)))}."]
        panduan = (f"Tampilkan nama bilangan: '{nama}'. "
                   f"Minta anak menuliskan lambangnya. Jawaban: {n}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n,
                "teks": f"Nama bilangan: {nama}",
                "pertanyaan": "Tuliskan lambang bilangan tersebut dengan angka.",
                "jawaban": str(n), "panduan": panduan, "rubrik": rubrik}

    if sub == "nt":
        _, n, posisi = combo
        angka = _digit_at(n, posisi)
        pool_lain = [p for p in _NAMA_TEMPAT_B if p != posisi]
        seed = f"{seed_base(ind_id)}:{jenis}:nt:{n}:{posisi}"
        pil, jaw = _make_pilihan_teks3(
            [posisi, pool_lain[0], pool_lain[1]], posisi, seed)
        panduan = (f"Tampilkan bilangan {_fmt(n)} dengan angka {angka} "
                   f"(posisi {posisi}) ditandai. Jawaban: {posisi}.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n, "posisi": posisi,
                "angka_ditanya": angka,
                "teks": f"Bilangan: {_fmt(n)} — angka {angka} ditandai",
                "pertanyaan": f"Apa nama tempat angka {angka} yang ditandai?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "va":
        _, n, posisi = combo
        nilai = _nilai_at(n, posisi)
        angka = _digit_at(n, posisi)
        exp = _POSISI_EXP[posisi]
        # 2 wrong values: nearby multiples of exp
        import hashlib, random
        rng = random.Random(int(hashlib.md5(
            f"{seed_base(ind_id)}:{jenis}:va:{n}:{posisi}".encode()).hexdigest(), 16) % 2**32)
        cands = [d * exp for d in range(1, 10) if d != angka]
        rng.shuffle(cands)
        pil_list = [nilai, cands[0], cands[1]]
        rng2 = random.Random(int(hashlib.md5(
            f"{seed_base(ind_id)}:{jenis}:va_shuf:{n}:{posisi}".encode()).hexdigest(), 16) % 2**32)
        rng2.shuffle(pil_list)
        labels = ["a", "b", "c"]
        pil = {labels[i]: pil_list[i] for i in range(3)}
        jaw = labels[pil_list.index(nilai)]
        panduan = (f"Tampilkan bilangan {_fmt(n)}, sebutkan posisi {posisi}. "
                   f"Tanya nilai angka tersebut. Jawaban: {nilai}.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n, "posisi": posisi,
                "nilai": nilai,
                "teks": f"Bilangan: {_fmt(n)} — posisi: {posisi}",
                "pertanyaan": f"Berapa nilai angka pada tempat {posisi}?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "srt":
        _, nums, arah = combo
        ascending = arah == 'naik'
        benar = sorted(nums, reverse=not ascending)
        salah_arah = sorted(nums, reverse=ascending)
        import itertools
        digit = next(p for p in itertools.permutations(nums)
                     if list(p) != benar and list(p) != salah_arah)
        choices = [', '.join(_fmt(n) for n in vals)
                   for vals in (benar, salah_arah, digit)]
        if len(set(choices)) != 3:
            raise ValueError(f'Pengecoh urutan tidak unik untuk {sid}: {choices}')
        pil, jaw = _make_pilihan_teks3(choices, choices[0], seed_base(ind_id))
        return {"id": sid, "jenis": jenis, "no": no, "bilangan": list(nums), "arah": arah,
                "teks": f"Bilangan: {', '.join(_fmt(n) for n in nums)}",
                "pertanyaan": f"Urutkan bilangan-bilangan tersebut dari {'terkecil ke terbesar' if ascending else 'terbesar ke terkecil'}.",
                "pilihan": pil, "jawaban": jaw, "panduan": f"Susun bilangan {'menaik' if ascending else 'menurun'} berdasarkan nilai tempat. Jawaban: {choices[0]}."}
    if sub == "cmp":
        _, a, b = combo
        if a < b:
            sym = "<"
        elif a > b:
            sym = ">"
        else:
            sym = "="
        seed = f"{seed_base(ind_id)}:{jenis}:cmp:{a}:{b}"
        import hashlib, random
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        opts = ["<", ">", "="]
        rng.shuffle(opts)
        labels = ["a", "b", "c"]
        pil = {labels[i]: opts[i] for i in range(3)}
        jaw = labels[opts.index(sym)]
        panduan = (f"Tampilkan dua bilangan: {_fmt(a)} dan {_fmt(b)}. "
                   f"Tanya simbol perbandingan. Jawaban: {sym}.")
        return {"id": sid, "jenis": jenis, "no": no, "a": a, "b": b,
                "teks": f"{_fmt(a)} ___ {_fmt(b)}",
                "pertanyaan": "Pilih simbol yang tepat: <, =, atau >.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "srt":
        _, grp, arah = combo
        import hashlib, random
        rng = random.Random(int(hashlib.md5(
            f"{seed_base(ind_id)}:{jenis}:srt:{grp}".encode()).hexdigest(), 16) % 2**32)
        acak = list(grp)
        rng.shuffle(acak)
        if arah == "naik":
            urutan = sorted(grp)
            kata_arah = "terkecil ke terbesar"
        else:
            urutan = sorted(grp, reverse=True)
            kata_arah = "terbesar ke terkecil"
        teks = "Bilangan: " + ", ".join(_fmt(x) for x in acak)
        panduan = (f"Tampilkan bilangan: {', '.join(_fmt(x) for x in acak)}. "
                   f"Minta diurutkan {kata_arah}. Jawaban: {', '.join(_fmt(x) for x in urutan)}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "bilangan": acak, "arah": arah, "urutan_benar": urutan,
                "teks": teks,
                "pertanyaan": f"Urutkan bilangan-bilangan tersebut dari {kata_arah}.",
                "jawaban": ", ".join(_fmt(x) for x in urutan),
                "panduan": panduan}

    if sub == "kmp":
        _, r, h, t, s = combo
        n = r * 1000 + h * 100 + t * 10 + s
        bagian = []
        if r: bagian.append(f"{r * 1000} (ribuan)")
        if h: bagian.append(f"{h * 100} (ratusan)")
        if t: bagian.append(f"{t * 10} (puluhan)")
        if s: bagian.append(f"{s} (satuan)")
        teks = " + ".join(bagian) if bagian else "0"
        seed = f"{seed_base(ind_id)}:{jenis}:kmp:{n}"
        pil, jaw = make_pilihan_angka(n, seed, n_max=9999, n_min=1000)
        panduan = (f"Tampilkan nilai tempat: {teks}. "
                   f"Tanya bilangan yang terbentuk. Jawaban: {_fmt(n)}.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n,
                "ribuan": r, "ratusan": h, "puluhan": t, "satuan": s,
                "teks": teks,
                "pertanyaan": "Bilangan cacah berapa yang terbentuk?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "dkp":
        _, n = combo
        r = (n // 1000) % 10
        h = (n // 100) % 10
        t = (n // 10) % 10
        s = n % 10
        urai = " + ".join(
            x for x in [
                f"{r * 1000}" if r else "",
                f"{h * 100}" if h else "",
                f"{t * 10}" if t else "",
                f"{s}" if s else "",
            ] if x
        ) or "0"
        rubrik = [f"Anak menguraikan {_fmt(n)} menjadi penjumlahan nilai tempat yang benar: {urai}.",
                  f"Uraian anak memuat seluruh suku pada {urai}, tanpa melewatkan "
                  f"tempat mana pun."]
        panduan = (f"Tampilkan bilangan {_fmt(n)}. "
                   f"Minta anak menguraikannya menurut nilai tempat. Jawaban acuan: {urai}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n,
                "teks": f"Bilangan: {_fmt(n)}",
                "pertanyaan": "Uraikan bilangan tersebut menurut nilai tempatnya.",
                "jawaban": urai, "panduan": panduan, "rubrik": rubrik}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?",
            "pertanyaan": "?", "jawaban": "?", "panduan": "?"}


# ════════════════════════════════════════════════════════════════════════════
# b_decimal_sense — desimal s.d. perseratusan
# Subtype: g2l ldc ntd vad pe pp cmpd srtd
# ════════════════════════════════════════════════════════════════════════════

def _dec_sample(jp):
    """Daftar desimal (a, b) → a.b, a=0..9, b=0..9."""
    a_max = jp.get("a_max", 0)   # integer part max (0 for pure 0.xx)
    b_min = jp.get("b_min", 1)
    b_max = jp.get("b_max", 99)
    step  = jp.get("step", 11)   # step over b (1..99 → 9 values with step 11)
    result = []
    for a in range(0, a_max + 1):
        for b in range(b_min, b_max + 1, step):
            result.append((a, b))  # represents a + b/100
    return result


def _dec_fmt(a, b):
    """Format desimal Indonesia: 0,45 (koma)."""
    return f"{a},{b:02d}"


def space_b_decimal_sense(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "g2l")
    pairs = _dec_sample(jp)

    if sub in ("g2l", "l2g"):
        return [(sub, a, b) for (a, b) in pairs]

    if sub == "ntd":
        tempat_pool = jp.get("tempat_pool", ["persepuluhan", "perseratusan"])
        result = []
        for (a, b) in pairs:
            d10 = b // 10   # digit persepuluhan
            d100 = b % 10   # digit perseratusan
            if "persepuluhan" in tempat_pool and d10 != 0:
                result.append(("ntd", a, b, "persepuluhan", d10))
            if "perseratusan" in tempat_pool and d100 != 0:
                result.append(("ntd", a, b, "perseratusan", d100))
        return result

    if sub == "vad":
        tempat_pool = jp.get("tempat_pool", ["persepuluhan", "perseratusan"])
        result = []
        for (a, b) in pairs:
            d10 = b // 10
            d100 = b % 10
            if "persepuluhan" in tempat_pool and d10 != 0:
                v10 = d10 * 10  # nilai dalam format "0,X0"
                result.append(("vad", a, b, "persepuluhan", d10, v10))
            if "perseratusan" in tempat_pool and d100 != 0:
                result.append(("vad", a, b, "perseratusan", d100, d100))
        return result

    if sub in ("pe", "pp"):
        result = []
        for (a, b) in pairs:
            # Rentang 0,10 dengan 10 interval 0,01 agar target jatuh tepat pada tik.
            # ac1 = a,floor(b/10)*10 ; ac2 = ac1 + 0,10
            b10 = (b // 10) * 10
            b10_next = b10 + 10
            ac1 = (a, b10)
            ac2 = (a + 1, 0) if b10_next >= 100 else (a, b10_next)
            result.append((sub, a, b, ac1, ac2))
        return result

    if sub == "cmpd":
        result = []
        for i, (a1, b1) in enumerate(pairs):
            for (a2, b2) in pairs[i + 1: i + 4]:
                result.append(("cmpd", a1, b1, a2, b2))
                result.append(("cmpd", a2, b2, a1, b1))
        return result

    if sub == "srtd":
        result = []
        for arah in ("naik", "turun"):
            for i in range(0, len(pairs) - 2):
                grp = tuple(pairs[i: i + 3])
                if len(grp) == 3:
                    result.append(("srtd", grp, arah))
        return result

    return [(sub, a, b) for (a, b) in pairs]


def build_b_decimal_sense(ind_id, jenis, no, combo):
    import hashlib, random
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)

    if sub == "g2l":
        _, a, b = combo
        dec_str = _dec_fmt(a, b)
        nama = f"{a} koma {b:02d}" if a > 0 else f"nol koma {b:02d}"
        # wrong choices: nearby decimals
        seed = f"{seed_base(ind_id)}:{jenis}:g2l:{a}:{b}"
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        wb = b + (11 if b <= 88 else -11)
        wc = b + (22 if b <= 77 else -22)
        opts = [dec_str, _dec_fmt(a, wb), _dec_fmt(a, wc)]
        pil, jaw = _make_pilihan_teks3(opts, dec_str, seed)
        panduan = (f"Tampilkan model luas area yang menunjukkan {dec_str}. "
                   f"Tanya lambang desimalnya. Jawaban: {dec_str}.")
        return {"id": sid, "jenis": jenis, "no": no, "desimal": dec_str,
                "teks": f"Model luas area: {b} bagian dari 100 diarsir",
                "pertanyaan": "Tuliskan lambang desimal yang ditunjukkan gambar.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "l2g":
        _, a, b = combo
        dec_str = _dec_fmt(a, b)
        rubrik = [f"Anak mengarsir tepat {b} bagian dari 100 pada model luas area.",
                  f"Anak mengarsir dari pojok kiri atas secara berurutan sehingga {b} "
                  f"bagian itu mudah dihitung ulang."]
        panduan = (f"Tampilkan lambang desimal {dec_str}. "
                   f"Minta anak menggambar model luas area ({b} dari 100 diarsir). Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "desimal": dec_str,
                "teks": f"Desimal: {dec_str}",
                "pertanyaan": "Gambar model luas area (kotak 10×10) yang menunjukkan bilangan desimal tersebut.",
                "jawaban": f"{b} dari 100 bagian diarsir", "panduan": panduan, "rubrik": rubrik}

    if sub == "ntd":
        _, a, b, tempat, digit = combo
        dec_str = _dec_fmt(a, b)
        tempat_lain = ["persepuluhan", "perseratusan"]
        if tempat == "persepuluhan":
            tempat_lain = ["perseratusan", "satuan"]
        else:
            tempat_lain = ["persepuluhan", "satuan"]
        seed = f"{seed_base(ind_id)}:{jenis}:ntd:{a}:{b}:{tempat}"
        pil, jaw = _make_pilihan_teks3([tempat] + tempat_lain, tempat, seed)
        panduan = (f"Tampilkan desimal {dec_str} dengan angka {digit} (tempat {tempat}) ditandai. "
                   f"Jawaban: {tempat}.")
        return {"id": sid, "jenis": jenis, "no": no, "desimal": dec_str, "tempat": tempat,
                "teks": f"Desimal: {dec_str} — angka {digit} ditandai",
                "pertanyaan": f"Apa nama tempat angka {digit} yang ditandai?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "vad":
        _, a, b, tempat, digit, nilai_angka = combo
        dec_str = _dec_fmt(a, b)
        # Format nilai as decimal: persepuluhan → 0,X0; perseratusan → 0,0Y
        if tempat == "persepuluhan":
            nilai_str = _dec_fmt(0, digit * 10)
            opts_val = [nilai_str, _dec_fmt(0, digit), _dec_fmt(0, (digit + 1) * 10 % 100)]
        else:
            nilai_str = _dec_fmt(0, digit)
            opts_val = [nilai_str, _dec_fmt(0, digit * 10), _dec_fmt(0, digit + 1)]
        seed = f"{seed_base(ind_id)}:{jenis}:vad:{a}:{b}:{tempat}"
        pil, jaw = _make_pilihan_teks3(opts_val, nilai_str, seed)
        panduan = (f"Tampilkan desimal {dec_str}, sebutkan posisi {tempat}. "
                   f"Tanya nilai angkanya. Jawaban: {nilai_str}.")
        return {"id": sid, "jenis": jenis, "no": no, "desimal": dec_str, "tempat": tempat,
                "teks": f"Desimal: {dec_str} — tempat: {tempat}",
                "pertanyaan": f"Berapa nilai angka pada tempat {tempat}?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub in ("pe", "pp"):
        _, a, b, ac1, ac2 = combo
        dec_str = _dec_fmt(a, b)
        ac1_str = _dec_fmt(ac1[0], ac1[1])
        ac2_str = _dec_fmt(ac2[0], ac2[1])
        if sub == "pe":
            rubrik = [f"Anak menandai posisi tepat {dec_str} pada garis bilangan antara {ac1_str} dan {ac2_str}.",
                      f"Titik berada tepat pada {dec_str}, bukan sekadar di antara "
                      f"{ac1_str} dan {ac2_str}."]
            jenis_tugas = "Tandai posisi tepat"
        else:
            rubrik = [f"Anak memperkirakan posisi {dec_str} pada garis bilangan antara {ac1_str} dan {ac2_str}.",
                      f"Tanda yang dibuat anak berada lebih dekat ke {dec_str} "
                      f"daripada ke {ac1_str} maupun {ac2_str}."]
            jenis_tugas = "Perkirakan posisi"
        panduan = (f"Tampilkan garis bilangan dengan acuan {ac1_str} dan {ac2_str}. "
                   f"Minta anak menandai posisi {dec_str}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "desimal": dec_str,
                "teks": f"Garis bilangan: {ac1_str} ————— {ac2_str}",
                "pertanyaan": f"{jenis_tugas} bilangan {dec_str} pada garis bilangan.",
                "jawaban": dec_str, "panduan": panduan, "rubrik": rubrik}

    if sub == "cmpd":
        _, a1, b1, a2, b2 = combo
        d1, d2 = _dec_fmt(a1, b1), _dec_fmt(a2, b2)
        v1, v2 = a1 * 100 + b1, a2 * 100 + b2
        sym = "<" if v1 < v2 else (">" if v1 > v2 else "=")
        import hashlib, random
        seed = f"{seed_base(ind_id)}:{jenis}:cmpd:{a1}:{b1}:{a2}:{b2}"
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        opts = ["<", ">", "="]
        rng.shuffle(opts)
        labels = ["a", "b", "c"]
        pil = {labels[i]: opts[i] for i in range(3)}
        jaw = labels[opts.index(sym)]
        panduan = (f"Tampilkan dua desimal: {d1} dan {d2}. "
                   f"Tanya simbol perbandingan. Jawaban: {sym}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"{d1} ___ {d2}",
                "pertanyaan": "Pilih simbol yang tepat: <, =, atau >.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "srtd":
        _, grp, arah = combo
        import hashlib, random
        seed = f"{seed_base(ind_id)}:{jenis}:srtd:{grp}"
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        acak = list(grp)
        rng.shuffle(acak)
        def val(pair): return pair[0] * 100 + pair[1]
        if arah == "naik":
            urutan = sorted(grp, key=val)
            kata_arah = "terkecil ke terbesar"
        else:
            urutan = sorted(grp, key=val, reverse=True)
            kata_arah = "terbesar ke terkecil"
        teks_acak = ", ".join(_dec_fmt(a, b) for (a, b) in acak)
        teks_urut = ", ".join(_dec_fmt(a, b) for (a, b) in urutan)
        salah_arah = sorted(grp, key=val, reverse=(arah == "naik"))
        import itertools
        pengecoh = next(p for p in itertools.permutations(grp)
                        if list(p) != urutan and list(p) != salah_arah)
        opsi = [teks_urut,
                ", ".join(_dec_fmt(a, b) for (a, b) in salah_arah),
                ", ".join(_dec_fmt(a, b) for (a, b) in pengecoh)]
        pil, jaw = _make_pilihan_teks3(opsi, teks_urut, seed)
        panduan = (f"Tampilkan desimal: {teks_acak}. "
                   f"Minta diurutkan {kata_arah}. Jawaban: {teks_urut}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Desimal: {teks_acak}",
                "pertanyaan": f"Urutkan bilangan desimal tersebut dari {kata_arah}.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?",
            "pertanyaan": "?", "jawaban": "?", "panduan": "?"}


# ════════════════════════════════════════════════════════════════════════════
# c_place_value_1000000 — bilangan cacah s.d. 1.000.000
# Subtype: nt va cmp srt kmp dkp
# ════════════════════════════════════════════════════════════════════════════

def space_c_place_value_1000000(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "nt")
    if sub in ("dkp",):
        step = jp.get("step", 50000)
        return [(sub, n) for n in range(jp["n_min"], jp["n_max"] + 1, step)]
    if sub in ("nt", "va"):
        return _pv_combos_posisi(sub, jp, _NAMA_TEMPAT_C)
    if sub == "cmp":
        step = jp.get("step", 50000)
        bil = list(range(jp["n_min"], jp["n_max"] + 1, step))
        combos = []
        for i, a in enumerate(bil):
            for b in bil[i + 1: i + 5]:
                combos += [("cmp", a, b), ("cmp", b, a)]
        return combos
    if sub == "srt":
        step = jp.get("step", 100000)
        bil = list(range(jp["n_min"], jp["n_max"] + 1, step))
        ng = jp.get("n_per_group", 3)
        combos = []
        for arah in ("naik", "turun"):
            for i in range(0, len(bil) - ng + 1, ng):
                g = tuple(bil[i: i + ng])
                if len(g) == ng:
                    combos.append(("srt", g, arah))
        return combos
    if sub == "kmp":
        # (jt, rr, pr, r, h, t, s) — jutaan, ratus_ribu, puluh_ribu, ribuan, ratusan, puluhan, satuan
        jt_max = jp.get("jt_max", 0)
        rr_max = jp.get("rr_max", 9)
        step_rr = jp.get("step_rr", 2)
        step_pr = jp.get("step_pr", 3)
        step_r  = jp.get("step_r", 4)
        combos = []
        for jt in range(0, jt_max + 1):
            for rr in range(0, rr_max + 1, step_rr):
                for pr in range(0, 10, step_pr):
                    for r in range(0, 10, step_r):
                        n = jt * 1_000_000 + rr * 100_000 + pr * 10_000 + r * 1000
                        if jp["n_min"] <= n <= jp["n_max"]:
                            combos.append(("kmp", jt, rr, pr, r))
        return combos
    return _pv_combos_single("nt", jp)


def build_c_place_value_1000000(ind_id, jenis, no, combo):
    import hashlib, random
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)

    if sub == "nt":
        _, n, posisi = combo
        angka = _digit_at(n, posisi)
        pool_lain = [p for p in _NAMA_TEMPAT_C if p != posisi]
        seed = f"{seed_base(ind_id)}:{jenis}:nt:{n}:{posisi}"
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        rng.shuffle(pool_lain)
        pil, jaw = _make_pilihan_teks3([posisi, pool_lain[0], pool_lain[1]], posisi, seed)
        panduan = (f"Tampilkan bilangan {_fmt(n)} dengan angka {angka} (posisi {posisi}) ditandai. "
                   f"Jawaban: {posisi}.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n, "posisi": posisi, "angka": angka,
                "teks": f"Bilangan: {_fmt(n)} — angka {angka} ditandai",
                "pertanyaan": f"Apa nama tempat angka {angka} yang ditandai?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "va":
        _, n, posisi = combo
        nilai = _nilai_at(n, posisi)
        angka = _digit_at(n, posisi)
        exp = _POSISI_EXP[posisi]
        rng = random.Random(int(hashlib.md5(
            f"{seed_base(ind_id)}:{jenis}:va:{n}:{posisi}".encode()).hexdigest(), 16) % 2**32)
        cands = [d * exp for d in range(1, 10) if d != angka]
        rng.shuffle(cands)
        pil_list = [nilai, cands[0], cands[1]]
        rng2 = random.Random(int(hashlib.md5(
            f"{seed_base(ind_id)}:{jenis}:va_shuf:{n}:{posisi}".encode()).hexdigest(), 16) % 2**32)
        rng2.shuffle(pil_list)
        labels = ["a", "b", "c"]
        pil = {labels[i]: pil_list[i] for i in range(3)}
        jaw = labels[pil_list.index(nilai)]
        panduan = (f"Tampilkan bilangan {_fmt(n)}, sebutkan posisi {posisi}. "
                   f"Tanya nilai angkanya. Jawaban: {_fmt(nilai)}.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n, "posisi": posisi, "nilai": nilai,
                "teks": f"Bilangan: {_fmt(n)} — posisi: {posisi}",
                "pertanyaan": f"Berapa nilai angka pada tempat {posisi}?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "cmp":
        _, a, b = combo
        sym = "<" if a < b else (">" if a > b else "=")
        seed = f"{seed_base(ind_id)}:{jenis}:cmp:{a}:{b}"
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        opts = ["<", ">", "="]
        rng.shuffle(opts)
        labels = ["a", "b", "c"]
        pil = {labels[i]: opts[i] for i in range(3)}
        jaw = labels[opts.index(sym)]
        return {"id": sid, "jenis": jenis, "no": no, "a": a, "b": b,
                "teks": f"{_fmt(a)} ___ {_fmt(b)}",
                "pertanyaan": "Pilih simbol yang tepat: <, =, atau >.",
                "pilihan": pil, "jawaban": jaw,
                "panduan": f"Tampilkan {_fmt(a)} dan {_fmt(b)}. Jawaban: {sym}."}

    if sub == "srt":
        _, grp, arah = combo
        seed = f"{seed_base(ind_id)}:{jenis}:srt:{grp}"
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        acak = list(grp)
        rng.shuffle(acak)
        urutan = sorted(grp, reverse=(arah == "turun"))
        kata_arah = "terkecil ke terbesar" if arah == "naik" else "terbesar ke terkecil"
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": "Bilangan: " + ", ".join(_fmt(x) for x in acak),
                "pertanyaan": f"Urutkan bilangan dari {kata_arah}.",
                "jawaban": ", ".join(_fmt(x) for x in urutan),
                "panduan": (f"Bilangan: {', '.join(_fmt(x) for x in acak)}. "
                            f"Jawaban: {', '.join(_fmt(x) for x in urutan)}.")}

    if sub == "kmp":
        _, jt, rr, pr, r = combo
        n = jt * 1_000_000 + rr * 100_000 + pr * 10_000 + r * 1000
        bagian = []
        if jt: bagian.append(f"{_fmt(jt * 1_000_000)} (jutaan)")
        if rr: bagian.append(f"{_fmt(rr * 100_000)} (ratus ribuan)")
        if pr: bagian.append(f"{_fmt(pr * 10_000)} (puluh ribuan)")
        if r:  bagian.append(f"{_fmt(r * 1000)} (ribuan)")
        teks = " + ".join(bagian) if bagian else "0"
        seed = f"{seed_base(ind_id)}:{jenis}:kmp:{n}"
        pil, jaw = make_pilihan_angka(n, seed, n_max=1_000_000, n_min=10_000)
        return {"id": sid, "jenis": jenis, "no": no, "n": n,
                "teks": teks,
                "pertanyaan": "Bilangan cacah berapa yang terbentuk?",
                "pilihan": pil, "jawaban": jaw,
                "panduan": f"Tampilkan nilai tempat: {teks}. Jawaban: {_fmt(n)}."}

    if sub == "dkp":
        _, n = combo
        jt  = n // 1_000_000
        rr  = (n // 100_000) % 10
        pr  = (n // 10_000) % 10
        r   = (n // 1_000) % 10
        h   = (n // 100) % 10
        t   = (n // 10) % 10
        s   = n % 10
        urai = " + ".join(x for x in [
            _fmt(jt * 1_000_000) if jt else "",
            _fmt(rr * 100_000) if rr else "",
            _fmt(pr * 10_000) if pr else "",
            _fmt(r * 1_000) if r else "",
            _fmt(h * 100) if h else "",
            _fmt(t * 10) if t else "",
            str(s) if s else "",
        ] if x) or "0"
        rubrik = [f"Anak menguraikan {_fmt(n)} menjadi penjumlahan nilai tempat: {urai}.",
                  f"Uraian anak memuat seluruh suku pada {urai}, tanpa melewatkan "
                  f"satu tempat pun."]
        return {"id": sid, "jenis": jenis, "no": no, "n": n,
                "teks": f"Bilangan: {_fmt(n)}",
                "pertanyaan": "Uraikan bilangan tersebut menurut nilai tempatnya.",
                "jawaban": urai,
                "panduan": f"Bilangan {_fmt(n)}. Jawaban acuan: {urai}. Nilai sesuai rubrik.",
                "rubrik": rubrik}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?",
            "pertanyaan": "?", "jawaban": "?", "panduan": "?"}


# ════════════════════════════════════════════════════════════════════════════
# b_patterns_add_sub_100 — pola gambar/objek dan pola bilangan s.d. 100
# Subtype: ipg tpg lpg ipb tpb lpb
# ════════════════════════════════════════════════════════════════════════════

_OBJEK_POLA = ["lingkaran", "segitiga", "persegi", "bintang", "hati"]
_WARNA_POLA = ["merah", "biru", "kuning", "hijau", "oranye"]


def space_b_patterns_add_sub_100(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "ipg")

    if sub in ("ipg", "tpg", "lpg"):
        result = []
        for obj in _OBJEK_POLA:
            for unit in jp.get("unit_pool", [2, 3, 4]):
                result.append((sub, obj, unit))
        return result

    if sub in ("ipb", "lpb"):
        step_pool = jp.get("step_pool", [2, 3, 4, 5, 6, 7, 8, 9, 10])
        awal_pool = jp.get("awal_pool", list(range(0, 20)))
        combos = []
        for op in ("penj", "kur"):
            for step in step_pool:
                for awal in awal_pool:
                    if op == "penj":
                        # sequence: awal, awal+step, ... <= 100
                        seq = []
                        x = awal
                        while x <= 100:
                            seq.append(x)
                            x += step
                        if len(seq) >= 5:
                            combos.append((sub, op, awal, step, tuple(seq[:6])))
                    else:
                        # kur: start high enough
                        awal_kur = awal + step * 5
                        if awal_kur <= 100:
                            seq = []
                            x = awal_kur
                            while x >= awal and len(seq) < 6:
                                seq.append(x)
                                x -= step
                            if len(seq) >= 5:
                                combos.append((sub, op, awal_kur, step, tuple(seq[:6])))
        return combos

    if sub == "tpb":
        step_pool = jp.get("step_pool", [2, 3, 5, 10])
        awal_pool = jp.get("awal_pool", list(range(0, 15)))
        combos = []
        for op in ("penj", "kur"):
            for step in step_pool:
                for awal in awal_pool:
                    for awal_baru in [awal + 1, awal + 2]:
                        if op == "penj":
                            seq = []
                            x = awal_baru
                            while x <= 100 and len(seq) < 5:
                                seq.append(x)
                                x += step
                            if len(seq) >= 5:
                                combos.append((sub, op, awal, step, awal_baru, tuple(seq)))
                        else:
                            # Contoh pengurangan juga harus tetap berada dalam
                            # bilangan cacah selama lima suku yang ditampilkan.
                            awal_contoh_kur = awal + step * 4
                            awal_baru_kur = awal_baru + step * 4
                            if awal_contoh_kur > 100:
                                continue
                            if awal_baru_kur <= 100:
                                seq = []
                                x = awal_baru_kur
                                while x >= 0 and len(seq) < 5:
                                    seq.append(x)
                                    x -= step
                                if len(seq) >= 5:
                                    combos.append((sub, op, awal_contoh_kur, step, awal_baru_kur, tuple(seq)))
        return combos

    return [(sub, 2, 1)]  # fallback


def build_b_patterns_add_sub_100(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)

    if sub == "ipg":
        _, obj, unit = combo
        teks = (f"Susunan pola: {obj} " +
                " | ".join([f"kelompok {i + 1}" for i in range(4)]) +
                f" (setiap kelompok: {unit} {obj})")
        rubrik = [f"Anak menyebut aturan pola dengan benar (setiap {unit} {obj} berulang).",
                  f"Aturan {unit} {obj} itu berlaku pada keempat kelompok yang "
                  f"ditampilkan, bukan hanya kelompok pertama."]
        panduan = (f"Tampilkan susunan {obj} dalam kelompok berulang sejumlah {unit}. "
                   f"Tanya aturan polanya. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "objek": obj, "unit": unit, "teks": teks,
                "pertanyaan": "Apa aturan yang mendasari pola tersebut?",
                "jawaban": f"Setiap {unit} {obj} berulang", "panduan": panduan, "rubrik": rubrik}

    if sub == "tpg":
        _, obj, unit = combo
        teks = (f"Contoh pola: {obj} dalam kelompok {unit}. "
                f"Buat barisan baru dengan {obj} mulai dari unit yang berbeda.")
        rubrik = [f"Anak menghasilkan barisan baru yang dimulai dari unit berbeda dengan aturan yang sama ({unit} {obj}).",
                  f"Setiap kelompok pada barisan baru berisi tepat {unit} {obj}, "
                  f"tanpa ada kelompok yang berbeda jumlahnya."]
        panduan = (f"Tampilkan contoh pola {obj} dengan aturan {unit} per kelompok. "
                   f"Minta anak membuat barisan baru. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "objek": obj, "unit": unit, "teks": teks,
                "pertanyaan": f"Buat barisan {obj} baru mulai dari unit yang berbeda dengan aturan yang sama.",
                "jawaban": f"Barisan baru dengan aturan {unit} {obj} per kelompok",
                "panduan": panduan, "rubrik": rubrik}

    if sub == "lpg":
        _, obj, unit = combo
        import hashlib
        n_grup = 4
        n_elemen = n_grup * unit
        seed_str = f"{ind_id}:{jenis}:{no}:{obj}:{unit}"
        h = int(hashlib.md5(seed_str.encode()).hexdigest(), 16)
        idx_kosong = (h % (n_elemen - 2)) + 1
        teks = (f"Susunan pola {obj} dengan {unit} per kelompok "
                f"({n_grup} kelompok, {n_elemen} posisi): "
                f"posisi ke-{idx_kosong} kosong.")
        rubrik = [f"Anak melengkapi posisi kosong dengan {obj} sesuai aturan pola ({unit} per kelompok).",
                  f"Sesudah dilengkapi, posisi ke-{idx_kosong} membuat kelompoknya "
                  f"kembali berisi tepat {unit} {obj}."]
        panduan = (f"Tampilkan susunan pola {obj} ({unit} per kelompok) dalam {n_grup} kelompok. "
                   f"Kosongkan tepat posisi ke-{idx_kosong} dari kiri. "
                   f"Minta anak melengkapi. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "objek": obj, "unit": unit,
                "pola": {"objek": obj, "unit": unit, "n_grup": n_grup,
                         "posisi_kosong": [idx_kosong]},
                "teks": teks,
                "pertanyaan": "Lengkapi posisi yang kosong sesuai aturan pola.",
                "jawaban": f"{obj} sesuai aturan {unit} per kelompok",
                "panduan": panduan, "rubrik": rubrik}

    if sub == "ipb":
        _, op, awal, step, seq = combo
        seq_str = ", ".join(str(x) for x in seq)
        op_kata = "penjumlahan" if op == "penj" else "pengurangan"
        jawaban = f"{op_kata} {step}"
        seed = f"{seed_base(ind_id)}:{jenis}:ipb:{op}:{awal}:{step}"
        import hashlib, random
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        # 2 wrong ops: different step
        wrong_steps = [s for s in [step - 1, step + 1, step + 2] if s > 0 and s != step]
        rng.shuffle(wrong_steps)
        opts = [jawaban, f"{op_kata} {wrong_steps[0]}", f"{op_kata} {wrong_steps[1]}"]
        pil, jaw = _make_pilihan_teks3(opts, jawaban, seed)
        panduan = (f"Tampilkan barisan bilangan: {seq_str}. "
                   f"Tanya aturan polanya. Jawaban: {jawaban}.")
        return {"id": sid, "jenis": jenis, "no": no, "operasi": op, "step": step,
                "teks": f"Barisan bilangan: {seq_str}",
                "pertanyaan": "Apa operasi beserta besar perubahan yang menjadi aturan pola tersebut?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "tpb":
        _, op, awal_contoh, step, awal_baru, seq_baru = combo
        seq_baru_str = ", ".join(str(x) for x in seq_baru)
        op_kata = "penjumlahan" if op == "penj" else "pengurangan"
        # Butir "Contoh barisan yang benar: ..." dicabut: itu kunci jawaban,
        # bukan kriteria yang dapat dicentang orang tua (TARGET_AKHIR.md D3).
        # Kuncinya sudah tersimpan pada field jawaban dan penutup panduan.
        rubrik = [f"Anak menghasilkan barisan bilangan yang dimulai dari {awal_baru} dengan aturan {op_kata} {step}.",
                  f"Selisih antarsuku tetap {step} di sepanjang barisan, dan "
                  f"seluruh sukunya berada dalam rentang 0 sampai 100."]
        panduan = (f"Tampilkan barisan contoh mulai dari {awal_contoh} dengan aturan {op_kata} {step}. "
                   f"Minta barisan baru mulai dari {awal_baru}. "
                   f"Jawaban acuan: {seq_baru_str}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "operasi": op, "step": step, "awal_baru": awal_baru,
                "teks": f"Contoh: mulai {awal_contoh}, aturan {op_kata} {step}",
                "pertanyaan": f"Buat barisan bilangan baru yang dimulai dari {awal_baru} dengan aturan yang sama.",
                "jawaban": seq_baru_str, "panduan": panduan, "rubrik": rubrik}

    if sub == "lpb":
        _, op, awal, step, seq = combo
        # Show first 4, ask for suku berikutnya
        ditampil = seq[:4]
        berikutnya = seq[4] if len(seq) > 4 else (
            ditampil[-1] + (step if op == "penj" else -step))
        seq_str = ", ".join(str(x) for x in ditampil)
        seed = f"{seed_base(ind_id)}:{jenis}:lpb:{op}:{awal}:{step}"
        pil, jaw = make_pilihan_angka(berikutnya, seed, n_max=100, n_min=0)
        panduan = (f"Tampilkan barisan: {seq_str}, ... "
                   f"Tanya suku berikutnya. Jawaban: {berikutnya}.")
        return {"id": sid, "jenis": jenis, "no": no, "operasi": op, "step": step,
                "teks": f"Barisan: {seq_str}, ...",
                "pertanyaan": "Tentukan suku berikutnya.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?",
            "pertanyaan": "?", "jawaban": "?", "panduan": "?"}


# ════════════════════════════════════════════════════════════════════════════
# b_multiples_factors — kelipatan dan faktor
# Subtype: dlk ujk dlf ujf msk msf
# ════════════════════════════════════════════════════════════════════════════

_TOKOH_MF = ["Rafi", "Siti", "Budi", "Rina", "Doni"]
_BENDA_MF  = ["kelereng", "pensil", "permen", "buku", "kue"]


def space_b_multiples_factors(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "ujk")

    if sub in ("dlk", "ujk"):
        n_pool = jp.get("n_pool", list(range(2, 11)))
        batas_pool = jp.get("batas_pool", [20, 30, 40, 50])
        # Batas harus memuat sedikitnya dua kelipatan. Bila batas kurang dari
        # dua kali bilangannya, satu-satunya jawaban adalah bilangan itu
        # sendiri - yang sudah tertulis pada pertanyaannya, sehingga anak tidak
        # belajar apa pun tentang kelipatan (catatan terbuka T1).
        if sub == "dlk":
            return [(sub, n, b) for n in n_pool for b in batas_pool
                    if b >= 2 * n]
        else:  # ujk: (n, uji, is_multiple)
            combos = []
            for n in n_pool:
                for b in batas_pool[:2]:
                    for uji in range(n, b + 1, n):  # benar (kelipatan)
                        combos.append((sub, n, uji, True))
                    for uji in range(n + 1, b + 1):  # salah (bukan kelipatan)
                        if uji % n != 0:
                            combos.append((sub, n, uji, False))
            return combos

    if sub in ("dlf", "ujf"):
        n_pool = jp.get("n_pool", list(range(6, 25)))
        if sub == "dlf":
            return [(sub, n) for n in n_pool]
        else:  # ujf: (n, uji, is_factor)
            combos = []
            for n in n_pool:
                import math
                faktor = [f for f in range(1, n + 1) if n % f == 0]
                bukan  = [f for f in range(2, n) if n % f != 0]
                for f in faktor[:5]:
                    combos.append((sub, n, f, True))
                for f in bukan[:5]:
                    combos.append((sub, n, f, False))
            return combos

    if sub == "msk":
        # (n, batas, tokoh, benda, konteks_int)
        n_pool = jp.get("n_pool", list(range(2, 8)))
        batas_pool = jp.get("batas_pool", [20, 30, 40])
        combos = []
        for n in n_pool:
            for b in batas_pool:
                for tokoh in _TOKOH_MF[:2]:
                    for benda in _BENDA_MF[:2]:
                        combos.append((sub, n, b, tokoh, benda))
        return combos

    if sub == "msf":
        n_pool = jp.get("n_pool", list(range(6, 20)))
        combos = []
        for n in n_pool:
            for tokoh in _TOKOH_MF[:2]:
                for benda in _BENDA_MF[:2]:
                    combos.append((sub, n, tokoh, benda))
        return combos

    return [(sub, 2, 10)]


def build_b_multiples_factors(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)

    if sub == "dlk":
        _, n, batas = combo
        kelipatan = [k for k in range(n, batas + 1, n)]
        jawaban = ", ".join(str(k) for k in kelipatan)
        rubrik = [f"Anak menyebutkan semua kelipatan {n} sampai {batas}: {jawaban}.",
                  f"Anak memulai dari {n} (kelipatan pertama yang bukan nol) dan tidak melewatkan atau menambah bilangan yang bukan kelipatan {n}."]
        panduan = (f"Minta anak menyebutkan semua kelipatan {n} sampai {batas}. "
                   f"Jawaban: {jawaban}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n, "batas": batas,
                "teks": f"Bilangan: {n}. Batas: {batas}.",
                "pertanyaan": f"Sebutkan semua kelipatan {n} sampai {batas}.",
                "jawaban": jawaban, "panduan": panduan, "rubrik": rubrik}

    if sub == "ujk":
        _, n, uji, is_mult = combo
        jawaban = "Ya" if is_mult else "Tidak"
        seed = f"{seed_base(ind_id)}:{jenis}:ujk:{n}:{uji}"
        import hashlib, random
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        opts = ["Ya", "Tidak"]
        rng.shuffle(opts)
        labels = ["a", "b", "c"]
        pil = {"a": opts[0], "b": opts[1], "c": "Tidak dapat ditentukan"}
        jaw = "a" if opts[0] == jawaban else "b"
        panduan = (f"Tampilkan bilangan {n} dan uji {uji}. "
                   f"Tanya apakah {uji} adalah kelipatan {n}. Jawaban: {jawaban}.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n, "uji": uji,
                "teks": f"Bilangan: {n}. Bilangan uji: {uji}.",
                "pertanyaan": f"Apakah {uji} merupakan kelipatan dari {n}?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "dlf":
        _, n = combo
        import math
        faktor = sorted([f for f in range(1, n + 1) if n % f == 0])
        jawaban = ", ".join(str(f) for f in faktor)
        rubrik = [f"Anak menyebutkan semua faktor positif dari {n}: {jawaban}.",
                  f"Anak menyebut tepat {len(faktor)} faktor - tidak kurang, dan "
                  f"tidak menambah bilangan yang tidak membagi {n} habis."]
        panduan = (f"Minta anak menentukan semua faktor dari {n}. "
                   f"Jawaban: {jawaban}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n,
                "teks": f"Bilangan: {n}",
                "pertanyaan": f"Tentukan semua faktor positif dari {n}.",
                "jawaban": jawaban, "panduan": panduan, "rubrik": rubrik}

    if sub == "ujf":
        _, n, uji, is_fac = combo
        jawaban = "Ya" if is_fac else "Tidak"
        seed = f"{seed_base(ind_id)}:{jenis}:ujf:{n}:{uji}"
        import hashlib, random
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        opts = ["Ya", "Tidak"]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": "Tidak dapat ditentukan"}
        jaw = "a" if opts[0] == jawaban else "b"
        panduan = (f"Tampilkan bilangan {n} dan uji {uji}. "
                   f"Tanya apakah {uji} adalah faktor dari {n}. Jawaban: {jawaban}.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n, "uji": uji,
                "teks": f"Bilangan: {n}. Bilangan uji: {uji}.",
                "pertanyaan": f"Apakah {uji} merupakan faktor dari {n}?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "msk":
        _, n, batas, tokoh, benda = combo
        kelipatan = [k for k in range(n, batas + 1, n)]
        # Pilih satu kelipatan sebagai jawaban soal
        import hashlib, random
        seed = f"{seed_base(ind_id)}:{jenis}:msk:{n}:{batas}:{tokoh}"
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        rng.shuffle(kelipatan)
        target = kelipatan[0] if kelipatan else n
        teks = (f"{tokoh} menata {benda} dalam kelompok-kelompok sejumlah {n}. "
                f"Berapa {benda} yang dapat ditata dalam kelipatan {n} tanpa sisa, "
                f"jika jumlah total tidak melebihi {batas}?")
        pil, jaw = make_pilihan_angka(target, seed, n_max=batas, n_min=n)
        panduan = (f"Cerita: {teks} "
                   f"Tanya kelipatan {n} ≤ {batas}. Jawaban salah satu: {target}.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n, "batas": batas,
                "teks": teks, "pertanyaan": f"Berapa banyak {benda} yang bisa ditata dalam kelipatan {n} tanpa sisa?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "msf":
        _, n, tokoh, benda = combo
        import math
        faktor = [f for f in range(2, n + 1) if n % f == 0 and f < n]
        import hashlib, random
        seed = f"{seed_base(ind_id)}:{jenis}:msf:{n}:{tokoh}"
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        rng.shuffle(faktor)
        target = faktor[0] if faktor else n
        teks = (f"{tokoh} ingin membagi {n} {benda} ke dalam beberapa kelompok sama rata. "
                f"Berapa kemungkinan jumlah {benda} per kelompok (lebih dari 1)?")
        pil, jaw = make_pilihan_angka(target, seed, n_max=n, n_min=2)
        panduan = (f"Cerita: {teks} "
                   f"Jawaban (salah satu faktor valid): {target}. Faktor lengkap: {faktor}.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n,
                "teks": teks, "pertanyaan": f"Berapa kemungkinan jumlah {benda} per kelompok?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?",
            "pertanyaan": "?", "jawaban": "?", "panduan": "?"}


# ════════════════════════════════════════════════════════════════════════════
# c_operation_properties — sifat komutatif, asosiatif, distributif
# Subtype: kbs ktp abs_ apl dbs dek
# ════════════════════════════════════════════════════════════════════════════

def _gen_triple(jp):
    """Hasilkan (a, b, c) dalam rentang yang ditetapkan."""
    a_max = jp.get("a_max", 50)
    b_max = jp.get("b_max", 50)
    c_max = jp.get("c_max", 20)
    step  = jp.get("step", 7)
    return [(a, b, c)
            for a in range(2, a_max + 1, step)
            for b in range(2, b_max + 1, step)
            for c in range(2, c_max + 1, step)
            if a != b and b != c]


def _gen_pair(jp):
    a_max = jp.get("a_max", 100)
    b_max = jp.get("b_max", 100)
    step  = jp.get("step", 11)
    return [(a, b) for a in range(2, a_max + 1, step)
            for b in range(2, b_max + 1, step) if a != b]


def space_c_operation_properties(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "kbs")

    if sub == "kbs":
        # (a, b, op, is_commutative)
        pairs = _gen_pair(jp)
        combos = []
        for op in ("penj", "kali"):
            for (a, b) in pairs:
                combos.append((sub, a, b, op, True))   # a op b = b op a → benar
                combos.append((sub, a, b, op, False))  # a op b ≠ b op a (wrong claim)
        return combos

    if sub == "ktp":
        pairs = _gen_pair(jp)
        combos = []
        for op in ("penj", "kali"):
            for (a, b) in pairs:
                combos.append((sub, a, b, op))
        return combos

    if sub in ("abs_", "apl"):
        triples = _gen_triple(jp)
        combos = []
        for op in ("penj", "kali"):
            for (a, b, c) in triples:
                if sub == "abs_":
                    combos.append((sub, a, b, c, op, True))   # (a op b) op c = a op (b op c)
                    combos.append((sub, a, b, c, op, False))
                else:
                    combos.append((sub, a, b, c, op))
        return combos

    if sub in ("dbs", "dek"):
        pairs = _gen_pair(jp)
        combos = []
        for (a, b) in pairs:
            for c in range(2, jp.get("c_max", 10) + 1, jp.get("c_step", 3)):
                if sub == "dbs":
                    combos.append((sub, a, b, c, True))   # a*(b+c) = a*b + a*c
                    combos.append((sub, a, b, c, False))
                else:
                    combos.append((sub, a, b, c))
        return combos

    return [(sub, 2, 3, "penj")]


def build_c_operation_properties(ind_id, jenis, no, combo):
    import hashlib, random
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)

    def op_simbol(op): return "+" if op == "penj" else "×"
    def op_kata(op): return "penjumlahan" if op == "penj" else "perkalian"

    if sub == "kbs":
        _, a, b, op, is_comm = combo
        sym = op_simbol(op)
        if is_comm:
            # Present: a op b = b op a → benar
            kiri, kanan = f"{a} {sym} {b}", f"{b} {sym} {a}"
            jawaban = "Benar"
            alasan = f"Sifat komutatif {op_kata(op)}: urutan suku/faktor dapat ditukar tanpa mengubah hasil."
        else:
            # Present a op b = c op d where c,d are not a commutative swap → salah
            c, d = a + 1, b - 1 if b > 2 else b + 2
            kiri, kanan = f"{a} {sym} {b}", f"{c} {sym} {d}"
            jawaban = "Salah"
            alasan = f"Penukaran ini mengubah bilangan ({a} dan {b} menjadi {c} dan {d}), bukan hanya urutannya."
        seed = f"{seed_base(ind_id)}:{jenis}:kbs:{a}:{b}:{op}:{is_comm}"
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        opts = ["Benar", "Salah"]
        rng.shuffle(opts)
        labels = ["a", "b"]
        pil = {"a": opts[0], "b": opts[1], "c": "Tidak dapat ditentukan"}
        jaw = "a" if opts[0] == jawaban else "b"
        panduan = (f"Tampilkan: {kiri} = {kanan}. "
                   f"Tanya apakah ini penerapan sifat komutatif yang benar. Jawaban: {jawaban}. {alasan}")
        return {"id": sid, "jenis": jenis, "no": no, "operasi": op,
                "teks": f"{kiri} = {kanan}",
                "pertanyaan": "Apakah persamaan di atas merupakan penerapan sifat komutatif yang benar?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "ktp":
        _, a, b, op = combo
        sym = op_simbol(op)
        if op == "penj":
            hasil = a + b
        else:
            hasil = a * b
        kalimat_asal = f"{a} {sym} {b} = {hasil}"
        kalimat_pasangan = f"{b} {sym} {a} = {hasil}"
        rubrik = [
            f"Anak menuliskan kalimat pasangan: {kalimat_pasangan}.",
            f"Anak menjelaskan bahwa nilainya tidak berubah ({hasil}) karena sifat komutatif.",
            f"Anak menunjukkan bahwa {kalimat_asal} dan {kalimat_pasangan} "
            f"sama-sama bernilai {hasil}.",
        ]
        panduan = (f"Tampilkan: {kalimat_asal}. "
                   f"Minta anak menuliskan pasangan komutatifnya dan menjelaskan. "
                   f"Jawaban acuan: {kalimat_pasangan}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "operasi": op,
                "teks": kalimat_asal,
                "pertanyaan": "Tuliskan kalimat matematika pasangan komutatif dari persamaan di atas, lalu jelaskan mengapa nilainya sama.",
                "jawaban": kalimat_pasangan, "panduan": panduan, "rubrik": rubrik}

    if sub == "abs_":
        _, a, b, c, op, is_assoc = combo
        sym = op_simbol(op)
        kiri = f"({a} {sym} {b}) {sym} {c}"
        kanan = f"{a} {sym} ({b} {sym} {c})"
        if is_assoc:
            jawaban = "Benar"
            alasan = f"Sifat asosiatif {op_kata(op)}: pengelompokan dapat diubah tanpa mengubah hasil."
        else:
            # Fabricate a non-associative looking claim
            d = c + 1
            kanan = f"{a} {sym} ({b + 1} {sym} {c})"
            jawaban = "Salah"
            alasan = f"Pengelompokan ini mengubah bilangan, bukan hanya urutan pengelompokannya."
        seed = f"{seed_base(ind_id)}:{jenis}:abs:{a}:{b}:{c}:{op}:{is_assoc}"
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        opts = ["Benar", "Salah"]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": "Tidak dapat ditentukan"}
        jaw = "a" if opts[0] == jawaban else "b"
        panduan = (f"Tampilkan: {kiri} = {kanan}. "
                   f"Tanya apakah ini sifat asosiatif yang benar. Jawaban: {jawaban}.")
        return {"id": sid, "jenis": jenis, "no": no, "operasi": op,
                "teks": f"{kiri} = {kanan}",
                "pertanyaan": "Apakah persamaan di atas merupakan penerapan sifat asosiatif yang benar?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "apl":
        _, a, b, c, op = combo
        sym = op_simbol(op)
        if op == "penj":
            # (a + b) + c atau a + (b + c)? Choose grouping that makes calculation easier
            kiri = f"({a} + {b}) + {c}"
            kanan = f"{a} + ({b} + {c})"
            # Easier: group so that one pair sums to multiple of 10
            hasil = a + b + c
        else:
            kiri = f"({a} × {b}) × {c}"
            kanan = f"{a} × ({b} × {c})"
            hasil = a * b * c
        rubrik = [
            f"Anak menuliskan pengelompokan {kanan} sebagai bentuk lain dari {kiri}.",
            f"Anak menjelaskan bahwa kedua bentuk menghasilkan nilai yang sama ({hasil}).",
            f"Anak menunjukkan bahwa {kanan} lebih mudah dihitung daripada {kiri}, "
            f"dan keduanya tetap bernilai {hasil}.",
        ]
        panduan = (f"Tampilkan: {kiri} = {hasil}. "
                   f"Minta anak menentukan pengelompokan baru yang lebih mudah. "
                   f"Jawaban acuan: {kanan} = {hasil}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "operasi": op,
                "teks": f"{kiri} = {hasil}",
                "pertanyaan": "Tentukan pengelompokan baru yang menerapkan sifat asosiatif sekaligus mempermudah perhitungan. Jelaskan kesetaraannya.",
                "jawaban": f"{kanan} = {hasil}", "panduan": panduan, "rubrik": rubrik}

    if sub == "dbs":
        _, a, b, c, is_dist = combo
        if is_dist:
            kiri = f"{a} × ({b} + {c})"
            kanan = f"{a} × {b} + {a} × {c}"
            jawaban = "Benar"
        else:
            # Wrong: a*(b+c) ≠ a*b + (a+1)*c
            kiri = f"{a} × ({b} + {c})"
            kanan = f"{a} × {b} + {a + 1} × {c}"
            jawaban = "Salah"
        seed = f"{seed_base(ind_id)}:{jenis}:dbs:{a}:{b}:{c}:{is_dist}"
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        opts = ["Benar", "Salah"]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": "Tidak dapat ditentukan"}
        jaw = "a" if opts[0] == jawaban else "b"
        panduan = (f"Tampilkan: {kiri} = {kanan}. "
                   f"Tanya apakah ini penerapan sifat distributif yang benar. Jawaban: {jawaban}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"{kiri} = {kanan}",
                "pertanyaan": "Apakah persamaan di atas merupakan penerapan sifat distributif yang benar?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == "dek":
        _, a, b, c = combo
        hasil = a * (b + c)
        langkah1 = f"{a} × {b} = {a * b}"
        langkah2 = f"{a} × {c} = {a * c}"
        langkah3 = f"{a * b} + {a * c} = {hasil}"
        rubrik = [
            f"Anak menuliskan langkah ekspansi: {a} × ({b} + {c}) = {a} × {b} + {a} × {c}.",
            f"Anak menghitung setiap bagian: {langkah1} dan {langkah2}.",
            f"Anak menjumlahkan dan mendapatkan hasil akhir: {langkah3}.",
        ]
        panduan = (f"Tampilkan: {a} × ({b} + {c}). "
                   f"Minta anak mengekspansi menggunakan sifat distributif. "
                   f"Jawaban: {a} × {b} + {a} × {c} = {hasil}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "a": a, "b": b, "c": c, "hasil": hasil,
                "teks": f"{a} × ({b} + {c})",
                "pertanyaan": "Tuliskan langkah ekspansi distributif secara eksplisit dan tentukan hasilnya.",
                "jawaban": f"{a} × ({b} + {c}) = {a} × {b} + {a} × {c} = {hasil}",
                "panduan": panduan, "rubrik": rubrik}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?",
            "pertanyaan": "?", "jawaban": "?", "panduan": "?"}




# ═══════════════════════════════════════════════════════════════════════════════
# b_add_sub_1000 — penjumlahan/pengurangan s.d. 1.000
# ═══════════════════════════════════════════════════════════════════════════════

def space_b_add_sub_1000(ind_id, ind_cfg, jp):
    op = jp.get('operasi', ind_cfg.get('operasi', 'penj'))
    a_min, a_max = jp.get('a_min', 100), jp.get('a_max', 500)
    b_min, b_max = jp.get('b_min', 10),  jp.get('b_max', 200)
    h_max = jp.get('hasil_max', 1000)
    combos = []
    step_a = max(1, (a_max - a_min) // 30)
    step_b = max(1, (b_max - b_min) // 25)
    for a in range(a_min, a_max + 1, step_a):
        for b in range(b_min, b_max + 1, step_b):
            if op == 'penj':
                h = a + b
                if h <= h_max:
                    combos.append(('penj', a, b, h))
            else:
                if a >= b:
                    combos.append(('kur', a, b, a - b))
    return combos or [('penj' if op == 'penj' else 'kur', a_min, b_min,
                        a_min + b_min if op == 'penj' else a_min - b_min)]


def build_b_add_sub_1000(ind_id, jenis, no, combo):
    op, a, b, h = combo
    sid = soal_id(ind_id, jenis, no)
    if op == 'penj':
        teks = f"{_fmt(a)} + {_fmt(b)} = ..."
        panduan = f"Tampilkan kalimat matematika: {_fmt(a)} + {_fmt(b)} = ? Jawaban: {_fmt(h)}."
    else:
        teks = f"{_fmt(a)} - {_fmt(b)} = ..."
        panduan = f"Tampilkan kalimat matematika: {_fmt(a)} - {_fmt(b)} = ? Jawaban: {_fmt(h)}."
    seed = f"{seed_base(ind_id)}:{jenis}:as1000:{op}:{a}:{b}"
    pil, jaw = make_pilihan_angka(h, seed, n_max=1000)
    return {"id": sid, "jenis": jenis, "no": no,
            "teks": teks, "a": a, "b": b, "hasil": h, "operasi": op,
            "pertanyaan": "Berapa hasilnya?",
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ===
# b_number_sense — garis bilangan dan perkiraan besaran s.d. 10.000
# ===

def space_b_number_sense(ind_id, ind_cfg, jp):
    sub = jp.get('subtype', 'pos_exact')
    if sub == 'pos_exact':
        low_min = jp.get('low_min', 0)
        low_max = jp.get('low_max', 5000)
        skala   = jp.get('skala', 500)
        combos = []
        step_low = max(skala, (low_max - low_min) // 20)
        for low in range(low_min, low_max + 1, step_low):
            high = low + 10 * skala
            if high > 10000:
                break
            for k in range(1, 10):
                n = low + k * skala
                combos.append(('pos_exact', n, low, high, skala))
        return combos or [('pos_exact', 1000, 0, 10000, 1000)]
    if sub == 'pos_estimate':
        low_min = jp.get('low_min', 0)
        low_max = jp.get('low_max', 8000)
        interval = jp.get('interval', 1000)
        combos = []
        for low in range(low_min, low_max + 1, interval):
            high = low + interval
            if high > 10000:
                break
            for frac in (0.2, 0.35, 0.5, 0.65, 0.8):
                n = int(low + frac * interval)
                combos.append(('pos_estimate', n, low, high))
        return combos or [('pos_estimate', 400, 0, 1000)]
    if sub == 'qty_estimate':
        n_acuan_min = jp.get('n_acuan_min', 100)
        n_acuan_max = jp.get('n_acuan_max', 1000)
        rasio_pool  = jp.get('rasio_pool', [2, 3, 5])
        combos = []
        step = max(50, (n_acuan_max - n_acuan_min) // 20)
        for n_ac in range(n_acuan_min, n_acuan_max + 1, step):
            for r in rasio_pool:
                n_sas = n_ac * r
                if n_sas <= 10000:
                    tol = max(int(n_sas * 0.2), 1)
                    combos.append(('qty_estimate', n_ac, n_sas, r, tol))
        return combos or [('qty_estimate', 100, 300, 3, 60)]
    return [('pos_exact', 2500, 0, 5000, 500)]


def build_b_number_sense(ind_id, jenis, no, combo):
    sid = soal_id(ind_id, jenis, no)
    sub = combo[0]

    if sub == 'pos_exact':
        _, n, low, high, skala = combo
        seed = f"{seed_base(ind_id)}:{jenis}:ns_pe:{n}:{low}"
        w1 = n - skala if n - skala >= low else n + skala
        w2 = n + skala if n + skala <= high else n - 2 * skala
        pil, jaw = _make_pilihan_teks3([_fmt(n), _fmt(w1), _fmt(w2)], _fmt(n), seed)
        panduan = (f"Tampilkan garis bilangan dari {_fmt(low)} sampai {_fmt(high)} "
                   f"berskala {_fmt(skala)}. Suatu titik berada pada posisi tertentu. "
                   f"Jawaban: {_fmt(n)}.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n, "low": low, "high": high,
                "teks": f"Garis bilangan: {_fmt(low)} ... {_fmt(high)}, skala {_fmt(skala)}; titik ditandai pada {_fmt(n)}",
                "pertanyaan": "Bilangan berapa yang ditunjukkan oleh titik yang ditandai pada garis bilangan?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == 'pos_estimate':
        _, n, low, high = combo
        tol = max(int((high - low) * 0.1), 1)
        rubrik = [
            f"Anak menandai posisi bilangan {_fmt(n)} pada garis bilangan antara {_fmt(low)} dan {_fmt(high)}.",
            f"Tanda anak berjarak paling jauh {_fmt(tol)} dari posisi "
            f"{_fmt(n)} yang tepat.",
        ]
        panduan = (f"Tampilkan garis bilangan dari {_fmt(low)} sampai {_fmt(high)} tanpa skala tengah. "
                   f"Minta anak menandai posisi kira-kira bilangan {_fmt(n)}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n, "low": low, "high": high,
                "teks": f"Garis bilangan: {_fmt(low)} ----- {_fmt(high)}",
                "pertanyaan": f"Tandai perkiraan posisi bilangan {_fmt(n)} pada garis bilangan tersebut.",
                "jawaban": f"Sekitar {_fmt(n)} (toleransi +/-{_fmt(tol)})",
                "panduan": panduan, "rubrik": rubrik}

    if sub == 'qty_estimate':
        _, n_ac, n_sas, r, tol = combo
        seed = f"{seed_base(ind_id)}:{jenis}:ns_qe:{n_ac}:{n_sas}"
        pil, jaw = make_pilihan_angka(n_sas, seed, n_max=10000, n_min=1)
        panduan = (f"Tampilkan gambar dua kelompok benda. Kelompok pertama memiliki {_fmt(n_ac)} benda. "
                   f"Kelompok kedua kira-kira {r}x lebih banyak. "
                   f"Jawaban acuan: sekitar {_fmt(n_sas)} (toleransi +/-{_fmt(tol)}).")
        return {"id": sid, "jenis": jenis, "no": no, "n_acuan": n_ac, "n_sasaran": n_sas,
                "teks": f"Kelompok A: {_fmt(n_ac)} benda. Kelompok B: ?",
                "pertanyaan": "Perkirakan banyaknya benda pada Kelompok B berdasarkan acuan Kelompok A.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?", "pertanyaan": "?",
            "jawaban": "?", "panduan": "?"}


# ===
# b_mult_div_100 — perkalian dan pembagian s.d. 100
# ===

def space_b_mult_div_100(ind_id, ind_cfg, jp):
    sub = jp.get('subtype', 'kali')
    v_off = jp.get('v_offset', 1)
    if sub in ('kali_model', 'kali'):
        a_min, a_max = jp.get('a_min', 2), jp.get('a_max', 10)
        b_min, b_max = jp.get('b_min', 2), jp.get('b_max', 10)
        return [(sub, a, b, v_off)
                for a in range(a_min, a_max + 1)
                for b in range(b_min, b_max + 1)
                if a * b <= 100]
    if sub in ('bagi_model', 'bagi'):
        c_max = jp.get('c_max', 100)
        b_min, b_max = jp.get('b_min', 2), jp.get('b_max', 10)
        return [(sub, c, b, v_off)
                for b in range(b_min, b_max + 1)
                for c in range(b * 2, c_max + 1, b)]
    return [('kali', 3, 4, v_off)]


def build_b_mult_div_100(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    _v = combo[3] if len(combo) > 3 else 1
    _kali_q = [
        "Tuliskan kalimat matematika perkalian yang bersesuaian dengan model gambar tersebut.",
        "Nyatakan model gambar ini sebagai kalimat perkalian.",
        "Bagaimana kalimat perkalian yang sesuai dengan model tersebut?",
        "Tulis kalimat perkalian untuk model gambar di atas.",
    ]
    _bagi_q = [
        "Tuliskan kalimat matematika pembagian yang bersesuaian dengan model gambar tersebut.",
        "Nyatakan model gambar ini sebagai kalimat pembagian.",
        "Bagaimana kalimat pembagian yang sesuai dengan model tersebut?",
        "Tulis kalimat pembagian untuk model gambar di atas.",
    ]

    if sub == 'kali_model':
        _, a, b, *_ = combo
        hasil = a * b
        q = _kali_q[(_v - 1) % len(_kali_q)]
        rubrik = [
            f"Anak menuliskan kalimat matematika yang bersesuaian dengan model: {a} x {b} = {hasil} atau {b} x {a} = {hasil}.",
            f"Anak membedakan {a} sebagai banyak kelompok dan {b} sebagai isi "
            f"tiap kelompok, tidak tertukar.",
        ]
        panduan = (f"Tampilkan model gambar: {a} kelompok dengan {b} benda per kelompok. "
                   f"Minta anak menuliskan kalimat matematika. "
                   f"Jawaban acuan: {a} x {b} = {hasil}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "a": a, "b": b, "hasil": hasil,
                "teks": f"Model gambar: {a} kelompok x {b} benda per kelompok",
                "pertanyaan": q,
                "jawaban": f"{a} x {b} = {hasil}", "panduan": panduan, "rubrik": rubrik}

    if sub == 'kali':
        _, a, b, *_ = combo
        hasil = a * b
        seed = f"{seed_base(ind_id)}:{jenis}:kali:{a}:{b}"
        pil, jaw = make_pilihan_angka(hasil, seed, n_max=100)
        panduan = f"Tampilkan kalimat matematika: {a} x {b} = ? Jawaban: {hasil}."
        return {"id": sid, "jenis": jenis, "no": no, "a": a, "b": b, "hasil": hasil,
                "teks": f"{a} x {b} = ...",
                "pertanyaan": "Berapa hasilnya?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == 'bagi_model':
        _, c, b, *_ = combo
        hasil = c // b
        q = _bagi_q[(_v - 1) % len(_bagi_q)]
        rubrik = [
            f"Anak menuliskan kalimat matematika pembagian: {c} : {b} = {hasil}.",
            f"Anak membedakan {c} sebagai jumlah seluruhnya dan {b} sebagai "
            f"banyak kelompok, tidak tertukar.",
        ]
        panduan = (f"Tampilkan model gambar: {c} benda dibagi rata ke {b} kelompok. "
                   f"Minta anak menuliskan kalimat matematika. "
                   f"Jawaban acuan: {c} : {b} = {hasil}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "c": c, "b": b, "hasil": hasil,
                "teks": f"Model gambar: {c} benda dibagi ke dalam {b} kelompok sama rata",
                "pertanyaan": q,
                "jawaban": f"{c} : {b} = {hasil}", "panduan": panduan, "rubrik": rubrik}

    if sub == 'bagi':
        _, c, b, *_ = combo
        hasil = c // b
        seed = f"{seed_base(ind_id)}:{jenis}:bagi:{c}:{b}"
        pil, jaw = make_pilihan_angka(hasil, seed, n_max=50)
        panduan = f"Tampilkan kalimat matematika: {c} : {b} = ? Jawaban: {hasil}."
        return {"id": sid, "jenis": jenis, "no": no, "c": c, "b": b, "hasil": hasil,
                "teks": f"{c} : {b} = ...",
                "pertanyaan": "Berapa hasilnya?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?", "pertanyaan": "?",
            "jawaban": "?", "panduan": "?"}


# ===
# b_fraction_compare — perbandingan dan urutan pecahan
# ===

def space_b_fraction_compare(ind_id, ind_cfg, jp):
    sub = jp.get('subtype', 'unit_cmp')
    if sub == 'unit_cmp':
        p_min, p_max = jp.get('p_min', 2), jp.get('p_max', 12)
        return [('unit_cmp', p, q)
                for p in range(p_min, p_max + 1)
                for q in range(p_min, p_max + 1)
                if p != q]
    if sub == 'unit_srt':
        n_frac = jp.get('n_frac', 3)
        d_min, d_max = jp.get('d_min', 2), jp.get('d_max', 12)
        from itertools import combinations as _comb
        denoms = list(range(d_min, d_max + 1))
        arah_pool = jp.get('arah_pool', ['naik', 'turun'])
        combos = []
        for ds in _comb(denoms, n_frac):
            for arah in arah_pool:
                combos.append(('unit_srt', ds, arah))
        return combos
    if sub == 'same_den_cmp':
        d_pool = jp.get('d_pool', [4, 5, 6, 8, 10, 12])
        return [('same_den_cmp', p, q, d)
                for d in d_pool
                for p in range(1, d)
                for q in range(1, d)
                if p != q]
    if sub == 'same_den_srt':
        n_frac = jp.get('n_frac', 3)
        d_pool = jp.get('d_pool', [6, 8, 10, 12])
        arah_pool = jp.get('arah_pool', ['naik', 'turun'])
        from itertools import combinations as _comb
        combos = []
        for d in d_pool:
            nums = list(range(1, d))
            for ns in _comb(nums, n_frac):
                for arah in arah_pool:
                    combos.append(('same_den_srt', ns, d, arah))
        return combos
    return [('unit_cmp', 2, 3)]


def build_b_fraction_compare(ind_id, jenis, no, combo):
    import hashlib as _hl, random as _rnd
    sid = soal_id(ind_id, jenis, no)
    sub = combo[0]

    def _rng(seed_str):
        return _rnd.Random(int(_hl.md5(seed_str.encode()).hexdigest(), 16) % 2**32)

    if sub == 'unit_cmp':
        _, p, q = combo
        sym = '>' if p < q else '<'
        seed = f"{seed_base(ind_id)}:{jenis}:fc_uc:{p}:{q}"
        opts = ['<', '>', '=']
        rng = _rng(seed)
        rng.shuffle(opts)
        labels = ['a', 'b', 'c']
        pil = {labels[i]: opts[i] for i in range(3)}
        jaw = labels[opts.index(sym)]
        panduan = f"Tampilkan dua pecahan: 1/{p} dan 1/{q}. Tanya simbol perbandingan. Jawaban: {sym}."
        return {"id": sid, "jenis": jenis, "no": no, "p": p, "q": q,
                "teks": f"1/{p} ___ 1/{q}",
                "pertanyaan": "Pilih simbol yang tepat: <, =, atau >.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == 'unit_srt':
        _, ds, arah = combo
        if arah == 'naik':
            urutan = sorted(ds, reverse=True)
            kata = "terkecil ke terbesar"
        else:
            urutan = sorted(ds)
            kata = "terbesar ke terkecil"
        seed = f"{seed_base(ind_id)}:{jenis}:fc_us:{ds}:{arah}"
        acak = list(ds)
        _rng(seed).shuffle(acak)
        teks_acak = ", ".join(f"1/{d}" for d in acak)
        teks_urut = ", ".join(f"1/{d}" for d in urutan)
        panduan = f"Tampilkan pecahan: {teks_acak}. Minta diurutkan dari {kata}. Jawaban: {teks_urut}."
        return {"id": sid, "jenis": jenis, "no": no, "denoms": acak, "arah": arah,
                "teks": f"Pecahan-pecahan: {teks_acak}",
                "pertanyaan": f"Urutkan pecahan-pecahan tersebut dari {kata}.",
                "jawaban": teks_urut, "panduan": panduan}

    if sub == 'same_den_cmp':
        _, p, q, d = combo
        sym = '>' if p > q else '<'
        seed = f"{seed_base(ind_id)}:{jenis}:fc_sd:{p}:{q}:{d}"
        opts = ['<', '>', '=']
        rng = _rng(seed)
        rng.shuffle(opts)
        labels = ['a', 'b', 'c']
        pil = {labels[i]: opts[i] for i in range(3)}
        jaw = labels[opts.index(sym)]
        panduan = f"Tampilkan: {p}/{d} dan {q}/{d}. Jawaban: {sym}."
        return {"id": sid, "jenis": jenis, "no": no, "p": p, "q": q, "d": d,
                "teks": f"{p}/{d} ___ {q}/{d}",
                "pertanyaan": "Pilih simbol yang tepat: <, =, atau >.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == 'same_den_srt':
        _, ns, d, arah = combo
        if arah == 'naik':
            urutan = sorted(ns)
            kata = "terkecil ke terbesar"
        else:
            urutan = sorted(ns, reverse=True)
            kata = "terbesar ke terkecil"
        seed = f"{seed_base(ind_id)}:{jenis}:fc_ss:{ns}:{d}:{arah}"
        acak = list(ns)
        _rng(seed).shuffle(acak)
        teks_acak = ", ".join(f"{n}/{d}" for n in acak)
        teks_urut = ", ".join(f"{n}/{d}" for n in urutan)
        panduan = f"Tampilkan pecahan: {teks_acak}. Minta diurutkan dari {kata}. Jawaban: {teks_urut}."
        return {"id": sid, "jenis": jenis, "no": no, "nums": acak, "d": d, "arah": arah,
                "teks": f"Pecahan-pecahan: {teks_acak}",
                "pertanyaan": f"Urutkan pecahan-pecahan tersebut dari {kata}.",
                "jawaban": teks_urut, "panduan": panduan}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?", "pertanyaan": "?",
            "jawaban": "?", "panduan": "?"}


# ===
# b_data_analyze — analisis data pada diagram/tabel Fase B
# ===

def space_b_data_analyze(ind_id, ind_cfg, jp):
    from itertools import product as _ip
    sub = jp.get('subtype', 'sort')
    n_kat = jp.get('n_kat', 4)
    v_min = jp.get('v_min', 2)
    v_max = jp.get('v_max', 8)
    kategori = tuple(_ambil(_KATEGORI_DATA, n_kat))
    arah_pool = jp.get('arah_pool', ['naik', 'turun'])
    combos = []
    step = max(1, (v_max - v_min) // 4)
    jml_range = range(v_min, v_max + 1, step)
    for jml in _ip(jml_range, repeat=n_kat):
        if sub == 'sort':
            for arah in arah_pool:
                combos.append(('sort', kategori, jml, arah))
        elif sub == 'compare':
            for i in range(n_kat):
                for j in range(i + 1, n_kat):
                    combos.append(('compare', kategori, jml, i, j))
        elif sub == 'analyze':
            for op in ('selisih', 'jumlah'):
                combos.append(('analyze', kategori, jml, op))
        elif sub == 'interpret':
            combos.append(('interpret', kategori, jml))
    return combos or [('sort', ('apel', 'jeruk'), (3, 5), 'naik')]


def build_b_data_analyze(ind_id, jenis, no, combo):
    sid = soal_id(ind_id, jenis, no)
    sub = combo[0]

    if sub == 'sort':
        _, kat, jml, arah = combo
        if arah == 'naik':
            pairs_urut = sorted(zip(jml, kat))
            kata = "terkecil ke terbesar"
        else:
            pairs_urut = sorted(zip(jml, kat), reverse=True)
            kata = "terbesar ke terkecil"
        teks_urut = ", ".join(k for _, k in pairs_urut)
        data_teks = "; ".join(f"{k}: {v}" for k, v in zip(kat, jml))
        panduan = (f"Tampilkan data: {data_teks}. "
                   f"Minta murid mengurutkan kategori dari {kata}. "
                   f"Jawaban: {teks_urut}.")
        return {"id": sid, "jenis": jenis, "no": no, "kategori": list(kat), "jumlah": list(jml),
                "teks": f"Data: {data_teks}",
                "pertanyaan": f"Urutkan kategori dari {kata} berdasarkan jumlah datanya.",
                "jawaban": teks_urut, "panduan": panduan}

    if sub == 'compare':
        _, kat, jml, i, j = combo
        v1, v2 = jml[i], jml[j]
        k1, k2 = kat[i], kat[j]
        if v1 > v2:
            sym = "lebih banyak dari"
        elif v1 < v2:
            sym = "lebih sedikit dari"
        else:
            sym = "sama banyak dengan"
        opts = ["lebih banyak dari", "lebih sedikit dari", "sama banyak dengan"]
        seed = f"{seed_base(ind_id)}:{jenis}:da_cmp:{v1}:{v2}:{k1}:{k2}"
        pil, jaw = _make_pilihan_teks3(opts, sym, seed)
        data_teks = "; ".join(f"{k}: {v}" for k, v in zip(kat, jml))
        panduan = (f"Tampilkan data: {data_teks}. "
                   f"Tanya perbandingan {k1} dan {k2}. Jawaban: {sym}.")
        return {"id": sid, "jenis": jenis, "no": no, "kategori": list(kat), "jumlah": list(jml),
                "teks": f"Data: {data_teks}",
                "pertanyaan": f"{k1} ___ {k2} (berdasarkan jumlah data)",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == 'analyze':
        _, kat, jml, op = combo
        if op == 'selisih':
            maks_v, min_v = max(jml), min(jml)
            hasil = maks_v - min_v
            k_maks = kat[list(jml).index(maks_v)]
            k_min  = kat[list(jml).index(min_v)]
            tanya = f"Berapa selisih jumlah {k_maks} dan {k_min}?"
        else:
            hasil = sum(jml)
            tanya = "Berapa jumlah total semua data?"
        seed = f"{seed_base(ind_id)}:{jenis}:da_ana:{op}:{jml}"
        pil, jaw = make_pilihan_angka(hasil, seed, n_max=max(jml) * len(jml))
        data_teks = "; ".join(f"{k}: {v}" for k, v in zip(kat, jml))
        panduan = f"Tampilkan data: {data_teks}. {tanya} Jawaban: {hasil}."
        return {"id": sid, "jenis": jenis, "no": no, "kategori": list(kat), "jumlah": list(jml),
                "teks": f"Data: {data_teks}",
                "pertanyaan": tanya,
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == 'interpret':
        _, kat, jml = combo
        maks_v = max(jml)
        k_maks = kat[list(jml).index(maks_v)]
        rubrik = [
            f"Anak menyebut satu fakta spesifik dari data, misalnya '{k_maks} memiliki jumlah tertinggi ({maks_v})'.",
            f"Anak menyebut angka pendukungnya dari data, bukan pernyataan umum - "
            f"misalnya {maks_v} untuk {k_maks}.",
        ]
        data_teks = "; ".join(f"{k}: {v}" for k, v in zip(kat, jml))
        panduan = (f"Tampilkan data: {data_teks}. "
                   f"Minta anak membuat satu kesimpulan yang didukung data spesifik. "
                   f"Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "kategori": list(kat), "jumlah": list(jml),
                "teks": f"Data: {data_teks}",
                "pertanyaan": "Tuliskan satu kesimpulan dari data di atas. Sertakan data spesifik sebagai pendukung.",
                "jawaban": f"Contoh: {k_maks} memiliki jumlah tertinggi ({maks_v}).",
                "panduan": panduan, "rubrik": rubrik}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?", "pertanyaan": "?",
            "jawaban": "?", "panduan": "?"}


# ===
# b_shape_properties — ciri-ciri bangun datar Fase B
# ===

_SEGITIGA_SISI = [
    ("sama sisi", "ketiga sisinya sama panjang", "ketiga sudutnya sama besar (60 derajat)"),
    ("sama kaki", "dua sisinya sama panjang dan satu sisi berbeda", "dua sudutnya sama besar"),
    ("sembarang", "ketiga sisinya berbeda panjang", "ketiga sudutnya berbeda besar"),
]
_SEGITIGA_SUDUT = [
    ("siku-siku", "salah satu sudutnya berukuran 90 derajat", "dua sisi tegak lurusnya membentuk sudut siku-siku"),
    ("lancip", "semua sudutnya berukuran kurang dari 90 derajat", "semua sisinya bertemu membentuk sudut tajam"),
    ("tumpul", "salah satu sudutnya berukuran lebih dari 90 derajat", "sudut tumpulnya lebih besar dari siku-siku"),
]
_SEGIEMPAT = [
    ("persegi", "keempat sisinya sama panjang dan semua sudutnya 90 derajat", "dua pasang sisi sejajar"),
    ("persegi panjang", "dua pasang sisi berlawanan sama panjang dan semua sudut 90 derajat", "dua pasang sisi sejajar"),
    ("jajargenjang", "dua pasang sisi berlawanan sejajar dan sama panjang", "sudut-sudutnya tidak 90 derajat"),
    ("trapesium", "tepat satu pasang sisi sejajar", "sisi lainnya tidak sejajar"),
    ("belah ketupat", "keempat sisinya sama panjang", "dua pasang sudut berlawanan sama besar"),
]
_SEGIBANYAK_DATA = [(n, f"{n} sisi", f"{n} sudut") for n in range(5, 11)]


def space_b_shape_properties(ind_id, ind_cfg, jp):
    sub = jp.get('subtype', 'segitiga_sisi')
    n_varian = jp.get('n_varian', 2)
    if sub == 'segitiga_sisi':
        return [('segitiga_sisi', i, v) for v in range(1, n_varian + 1)
                for i in range(len(_SEGITIGA_SISI))]
    if sub == 'segitiga_sudut':
        return [('segitiga_sudut', i, v) for v in range(1, n_varian + 1)
                for i in range(len(_SEGITIGA_SUDUT))]
    if sub == 'segiempat':
        return [('segiempat', i, v) for v in range(1, n_varian + 1)
                for i in range(len(_SEGIEMPAT))]
    if sub == 'segibanyak':
        n_min_v = jp.get('n_min', 5)
        n_max_v = jp.get('n_max', 8)
        return [('segibanyak', n, v)
                for v in range(1, n_varian + 1)
                for n in range(n_min_v, n_max_v + 1)]
    return [('segitiga_sisi', 0, 1)]


def build_b_shape_properties(ind_id, jenis, no, combo):
    sid = soal_id(ind_id, jenis, no)
    sub = combo[0]
    _v = combo[2] if len(combo) > 2 else 1

    _q_sisi = [
        "Deskripsikan jumlah sisi dan hubungan panjang sisi segitiga pada gambar.",
        "Sebutkan sifat sisi-sisi segitiga yang tampak pada gambar.",
        "Bagaimana ciri sisi-sisi segitiga pada gambar ini?",
        "Jelaskan hubungan panjang sisi-sisi segitiga tersebut.",
        "Amati segitiga pada gambar. Apa saja ciri sisinya?",
    ]
    _q_sudut = [
        "Deskripsikan ciri sudut segitiga pada gambar.",
        "Sebutkan sifat sudut-sudut segitiga yang tampak.",
        "Bagaimana besar sudut-sudut segitiga pada gambar ini?",
        "Jelaskan ciri sudut segitiga tersebut.",
        "Amati segitiga pada gambar. Apa saja sifat sudutnya?",
    ]
    _q_seg = [
        "Deskripsikan jumlah sisi, hubungan panjang sisi, kesejajaran sisi, dan sifat sudut bangun pada gambar.",
        "Sebutkan ciri sisi, kesejajaran, dan sudut bangun datar pada gambar.",
        "Bagaimana sifat sisi dan sudut bangun datar tersebut?",
        "Jelaskan ciri-ciri bangun datar pada gambar, termasuk sisi, sudut, dan kesejajarannya.",
        "Amati bangun datar pada gambar. Deskripsikan sisi, sudut, dan simetrinya.",
    ]

    if sub == 'segitiga_sisi':
        _, idx, _ = combo
        nama, ciri_sisi, _ = _SEGITIGA_SISI[idx % len(_SEGITIGA_SISI)]
        q = _q_sisi[(_v - 1) % len(_q_sisi)]
        # v determines the side-length set shown in the gambar (keeps teks unique)
        _ukuran_pool = {
            0: [(n,n,n) for n in range(3,18)],
            1: [(3,4,4), (3,5,5), (3,6,6), (4,5,5), (4,6,6),
                (4,7,7), (5,6,6), (5,7,7), (5,8,8), (6,7,7),
                (6,8,8), (6,9,9), (7,8,8), (7,9,9), (7,10,10)],
            2: [(3,4,5), (4,5,6), (5,7,8), (3,5,7), (8,9,10),
                (4,6,7), (5,6,8), (6,7,9), (5,8,9), (7,9,11),
                (8,10,13), (9,11,15), (10,12,17), (11,13,19), (12,15,20)],
        }
        ukuran = _ukuran_pool[idx % 3][(_v - 1) % 15]
        u_str = f"{ukuran[0]} cm, {ukuran[1]} cm, {ukuran[2]} cm"
        rubrik = [
            f"Anak menyebutkan bahwa bangun ini segitiga {nama}.",
            f"Anak mendeskripsikan ciri sisinya: {ciri_sisi}, sesuai ukuran "
            f"{u_str} pada gambar.",
            f"Anak menyebut bahwa segitiga ini bersisi tiga, dan menunjuk "
            f"hubungan panjang di antara {u_str}.",
        ]
        panduan = (f"Tampilkan gambar segitiga {nama} dengan ukuran sisi {u_str}. "
                   f"Minta anak mendeskripsikan jumlah sisi dan hubungan panjangnya. "
                   f"Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "jenis_bangun": f"segitiga {nama}",
                "teks": f"Gambar: segitiga {nama} (sisi: {u_str})",
                "pertanyaan": q,
                "jawaban": f"segitiga {nama}",
                "panduan": panduan, "rubrik": rubrik}

    if sub == 'segitiga_sudut':
        _, idx, _ = combo
        nama, ciri, detail = _SEGITIGA_SUDUT[idx % len(_SEGITIGA_SUDUT)]
        q = _q_sudut[(_v - 1) % len(_q_sudut)]
        _besar_pool = [30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 20, 25, 15]
        besar = _besar_pool[(_v - 1) % len(_besar_pool)]
        rubrik = [
            f"Anak mengidentifikasi bangun ini sebagai segitiga {nama}.",
            f"Anak mendeskripsikan cirinya: {ciri}, sesuai sudut sekitar "
            f"{besar} derajat pada gambar.",
            f"Anak menyertakan detail: {detail}, dan membandingkan {besar} "
            f"derajat itu dengan sudut siku-siku.",
        ]
        panduan = (f"Tampilkan gambar segitiga {nama} dengan salah satu sudut ≈{besar}°. "
                   f"Minta anak mendeskripsikan ciri sudutnya. "
                   f"Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "jenis_bangun": f"segitiga {nama}",
                "teks": f"Gambar: segitiga {nama} (sudut ≈{besar}°)",
                "pertanyaan": q,
                "jawaban": f"segitiga {nama}",
                "panduan": panduan, "rubrik": rubrik}

    if sub == 'segiempat':
        _, idx, _ = combo
        nama, ciri_sisi, ciri_lain = _SEGIEMPAT[idx % len(_SEGIEMPAT)]
        q = _q_seg[(_v - 1) % len(_q_seg)]
        _p_pool = [4, 5, 6, 7, 8, 9, 10, 12, 3, 15, 6, 8, 5, 7, 11]
        p = _p_pool[(_v - 1) % len(_p_pool)]
        rubrik = [
            f"Anak menyebutkan bahwa nama bangun ini {nama}.",
            f"Anak mendeskripsikan ciri sisi dan sudutnya: {ciri_sisi}, pada "
            f"gambar berukuran sekitar {p} cm.",
            f"Anak menyebutkan properti tambahan: {ciri_lain}.",
        ]
        panduan = (f"Tampilkan gambar {nama} dengan sisi/ukuran sekitar {p} cm. "
                   f"Minta anak mendeskripsikan sisi, sudut, dan kesejajaran. "
                   f"Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "jenis_bangun": nama,
                "teks": f"Gambar: {nama} (ukuran ≈{p} cm)",
                "pertanyaan": q,
                "jawaban": nama,
                "panduan": panduan, "rubrik": rubrik}

    if sub == 'segibanyak':
        _, n, _ = combo
        _q_sb = [
            "Deskripsikan jumlah sisi dan sudut bangun pada gambar.",
            "Sebutkan banyak sisi dan sudut segi banyak pada gambar.",
            "Berapa banyak sisi dan sudut bangun tersebut?",
            "Amati bangun pada gambar. Sebutkan jumlah sisinya dan jumlah sudutnya.",
            "Identifikasi jenis segi banyak dan sebutkan jumlah sisi serta sudutnya.",
        ]
        q = _q_sb[(_v - 1) % len(_q_sb)]
        _p_sb = [3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 2, 11, 13, 14, 16]
        p_sb = _p_sb[(_v - 1) % len(_p_sb)]
        rubrik = [
            f"Anak menyebutkan jumlah sisi: {n} sisi.",
            f"Anak menyebutkan jumlah sudut: {n} sudut.",
            f"Anak mengidentifikasi sebagai segi-{n}.",
        ]
        panduan = (f"Tampilkan gambar segi-{n} dengan sisi ≈{p_sb} cm. "
                   f"Minta anak menyebutkan jumlah sisi dan sudut. "
                   f"Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "n_sisi": n,
                "teks": f"Gambar: segi-{n} (sisi ≈{p_sb} cm)",
                "pertanyaan": q,
                "jawaban": f"Segi-{n}: memiliki {n} sisi dan {n} sudut.",
                "panduan": panduan, "rubrik": rubrik}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?", "pertanyaan": "?",
            "jawaban": "?", "panduan": "?"}


# ===
# b_compose_decompose_shapes — susunan/uraian bangun datar
# ===

_COMPOSE_SCENARIOS = [
    (("segitiga", "segitiga"), "persegi panjang", "dua segitiga siku-siku disatukan pada sisi miringnya"),
    (("segitiga", "persegi"), "rumah (segi lima)", "persegi dengan segitiga di atasnya"),
    (("persegi panjang", "segitiga"), "trapesium", "persegi panjang dengan segitiga di salah satu ujungnya"),
    (("persegi panjang", "persegi panjang"), "persegi panjang lebih besar", "dua persegi panjang sejajar"),
]
_DECOMPOSE_SCENARIOS = [
    ("persegi panjang", ("segitiga", "segitiga"), "potong diagonal menjadi dua segitiga"),
    ("persegi", ("persegi panjang", "persegi panjang"), "potong tengah menjadi dua persegi panjang"),
    ("jajargenjang", ("segitiga", "trapesium"), "potong sudut menjadi segitiga dan trapesium"),
    ("segi enam beraturan", ("segitiga",) * 6, "potong menjadi enam segitiga sama sisi"),
]


def space_b_compose_decompose_shapes(ind_id, ind_cfg, jp):
    sub = jp.get('subtype', 'compose')
    if sub == 'compose':
        nv = jp.get('n_varian', 3)
        return [('compose', i, v)
                for v in range(1, nv + 1)
                for i in range(len(_COMPOSE_SCENARIOS))]
    if sub == 'decompose':
        nv = jp.get('n_varian', 3)
        return [('decompose', i, v)
                for v in range(1, nv + 1)
                for i in range(len(_DECOMPOSE_SCENARIOS))]
    return [('compose', 0, 1)]


def build_b_compose_decompose_shapes(ind_id, jenis, no, combo):
    sid = soal_id(ind_id, jenis, no)
    sub = combo[0]
    _v = combo[2] if len(combo) > 2 else 1

    _q_compose = [
        "Susun semua bangun tersebut menjadi satu bangun baru tanpa celah atau tumpang tindih. Gambar atau tunjukkan hasilnya.",
        "Gabungkan semua potongan bangun menjadi satu bentuk baru. Pastikan tidak ada celah. Tunjukkan hasilnya.",
        "Rangkai potongan-potongan bangun tersebut menjadi satu bangun utuh baru.",
        "Susun bangun-bangun tersebut menjadi satu bentuk. Gambarkan hasil susunanmu.",
        "Buat satu bangun baru dari semua potongan yang tersedia. Tidak boleh ada celah.",
        "Bagaimana kamu dapat menyusun semua bangun tersebut menjadi satu bentuk baru?",
    ]
    _q_decompose = [
        "Uraikan bangun tersebut menjadi dua atau lebih bangun datar yang lebih kecil. Tunjukkan garis penguraiannya.",
        "Potong bangun tersebut menjadi dua atau lebih bagian bangun datar. Gambar garis potongannya.",
        "Bagaimana kamu dapat membagi bangun tersebut menjadi beberapa bangun datar yang lebih kecil?",
        "Tunjukkan cara menguraikan bangun tersebut menjadi bagian-bagian yang lebih kecil.",
        "Gambarkan garis pembagi bangun tersebut sehingga terbentuk dua bangun datar atau lebih.",
        "Uraikan bangun ini. Berapa bangun kecil yang bisa terbentuk?",
    ]

    if sub == 'compose':
        _, idx, _ = combo
        bangun_input, bangun_hasil, cara = _COMPOSE_SCENARIOS[idx % len(_COMPOSE_SCENARIOS)]
        q = _q_compose[(_v - 1) % len(_q_compose)]
        rubrik = [
            f"Anak menyusun semua bangun ({', '.join(bangun_input)}) menjadi satu bentuk baru.",
            "Tidak ada celah atau tumpang tindih antara bangun-bangun yang disusun.",
            f"Hasil penyusunan membentuk {bangun_hasil} atau bentuk yang setara.",
        ]
        panduan = (f"Berikan potongan-potongan bangun: {', '.join(bangun_input)}. "
                   f"Minta anak menyusunnya menjadi satu bangun baru. "
                   f"Contoh hasil: {bangun_hasil} ({cara}). "
                   f"Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "bangun_input": list(bangun_input), "bangun_hasil": bangun_hasil,
                "teks": f"Tersedia: {', '.join(bangun_input)} (varian {_v})",
                "pertanyaan": q,
                "jawaban": f"Contoh: {bangun_hasil}",
                "panduan": panduan, "rubrik": rubrik}

    if sub == 'decompose':
        _, idx, _ = combo
        bangun_besar, bagian, cara = _DECOMPOSE_SCENARIOS[idx % len(_DECOMPOSE_SCENARIOS)]
        nama_bagian = " dan ".join(sorted(set(bagian)))
        q = _q_decompose[(_v - 1) % len(_q_decompose)]
        rubrik = [
            f"Anak menguraikan {bangun_besar} menjadi dua atau lebih bangun yang lebih kecil.",
            f"Garis penguraian yang digambar anak membagi {bangun_besar} tanpa "
            f"menyisakan bagian di luarnya.",
            f"Bagian hasil uraian {bangun_besar} berupa bangun datar yang dikenali, "
            f"yaitu {nama_bagian}.",
        ]
        panduan = (f"Tampilkan gambar {bangun_besar} varian {_v}. "
                   f"Minta anak mengurainya. Contoh: {cara}. "
                   f"Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "bangun_besar": bangun_besar,
                "teks": f"Gambar: {bangun_besar} (varian {_v})",
                "pertanyaan": q,
                "jawaban": f"Contoh: {cara}",
                "panduan": panduan, "rubrik": rubrik}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?", "pertanyaan": "?",
            "jawaban": "?", "panduan": "?"}


# ===
# b_measure_standard — pengukuran panjang/berat dengan alat baku
# ===

def space_b_measure_standard(ind_id, ind_cfg, jp):
    sub = jp.get('subtype', 'penggaris_baca')
    if sub == 'penggaris_prosedur':
        nv = jp.get('n_varian', 1)
        return [('penggaris_prosedur', 3, bi, e, v)
                for v in range(1, nv + 1)
                for bi in range(3)
                for e in ['miring', 'tidak_nol', 'terbalik']]
    if sub == 'penggaris_baca':
        awal_pool = jp.get('awal_pool', [0, 1, 2, 3])
        panjang_pool = jp.get('panjang_pool', list(range(5, 31, 2)))
        return [('penggaris_baca', awal, pj)
                for awal in awal_pool
                for pj in panjang_pool]
    if sub == 'timbangan_prosedur':
        nv = jp.get('n_varian', 1)
        return [('timbangan_prosedur', 3, bi, e, v)
                for bi in range(3)
                for e in ['miring', 'tidak_nol', 'melebihi']
                for v in range(1, nv + 1)]
    if sub == 'timbangan_baca':
        berat_pool = jp.get('berat_pool', list(range(100, 1001, 50)))
        return [('timbangan_baca', b) for b in berat_pool]
    return [('penggaris_baca', 0, 10)]


def build_b_measure_standard(ind_id, jenis, no, combo):
    sid = soal_id(ind_id, jenis, no)
    sub = combo[0]
    _err_pg = {
        'miring': "penggaris miring terhadap arah panjang benda",
        'tidak_nol': "angka nol tidak sejajar dengan ujung benda",
        'terbalik': "penggaris terbalik (skala dimulai dari ujung benda yang salah)",
    }
    _err_tb = {
        'miring': "benda miring dan hampir jatuh dari piringan",
        'tidak_nol': "jarum tidak dikalibrasi ke nol sebelum menimbang",
        'melebihi': "benda melebihi kapasitas timbangan",
    }

    if sub == 'penggaris_prosedur':
        _, n_opts, benar_idx, error_jenis, *rest = combo
        _vv = rest[0] if rest else 1
        label_benar = chr(ord('A') + benar_idx)
        opts = [chr(ord('A') + i) for i in range(n_opts)]
        seed = f"{seed_base(ind_id)}:{jenis}:ms_pp:{benar_idx}:{error_jenis}:{_vv}"
        pil, jaw = _make_pilihan_teks3(opts, label_benar, seed)
        _benda_pool = ["pensil", "buku", "penghapus", "pita", "paku", "kayu", "sedotan",
                       "pensil warna", "pena", "sikat", "kawat", "kabel"]
        benda = _benda_pool[(_vv - 1) % len(_benda_pool)]
        panduan = (f"Tampilkan {n_opts} gambar cara meletakkan penggaris mengukur {benda}. "
                   f"Gambar {label_benar} menunjukkan posisi benar; yang lain menunjukkan "
                   f"kesalahan seperti {_err_pg[error_jenis]}. "
                   f"Jawaban: {label_benar}.")
        # Opsi yang benar dan jenis kesalahan dua opsi lain dulu hanya hidup di
        # dalam prosa panduan, sehingga hilang begitu panduan disusun ulang dan
        # tidak pernah sampai ke pembuat gambar. Keduanya kini menjadi field
        # soal agar deskripsi_gambar dapat menyebutnya.
        return {"id": sid, "jenis": jenis, "no": no,
                "benda": benda, "opsi_benar": label_benar,
                "jenis_kesalahan": error_jenis,
                "teks": f"{n_opts} gambar cara meletakkan penggaris saat mengukur {benda}",
                "pertanyaan": "Pilih gambar yang menunjukkan cara meletakkan penggaris yang benar.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == 'penggaris_baca':
        _, awal, panjang = combo
        ujung = awal + panjang
        seed = f"{seed_base(ind_id)}:{jenis}:ms_pb:{awal}:{panjang}"
        pil, jaw = make_pilihan_angka(panjang, seed, n_max=50, n_min=1)
        panduan = (f"Tampilkan penggaris yang mulai dari angka {awal} dengan ujung benda di angka {ujung}. "
                   f"Jawaban: {panjang} cm.")
        return {"id": sid, "jenis": jenis, "no": no, "awal": awal, "panjang": panjang,
                "teks": f"Penggaris: mulai {awal}, ujung benda di {ujung}",
                "pertanyaan": "Berapa panjang benda tersebut dalam sentimeter?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == 'timbangan_prosedur':
        _, n_opts, benar_idx, error_jenis, *rest = combo
        _vv = rest[0] if rest else 1
        label_benar = chr(ord('A') + benar_idx)
        opts = [chr(ord('A') + i) for i in range(n_opts)]
        seed = f"{seed_base(ind_id)}:{jenis}:ms_tp:{benar_idx}:{error_jenis}:{_vv}"
        pil, jaw = _make_pilihan_teks3(opts, label_benar, seed)
        _benda_tb = ["apel", "buku", "batu", "tomat", "jeruk", "mangga", "penghapus",
                     "kayu", "benda padat", "kotak", "pensil", "buah-buahan"]
        benda = _benda_tb[(_vv - 1) % len(_benda_tb)]
        panduan = (f"Tampilkan {n_opts} gambar cara menimbang {benda}. "
                   f"Gambar {label_benar} menunjukkan prosedur benar; yang lain menunjukkan "
                   f"kesalahan seperti {_err_tb[error_jenis]}. "
                   f"Jawaban: {label_benar}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "benda": benda, "opsi_benar": label_benar,
                "jenis_kesalahan": error_jenis,
                "teks": f"{n_opts} gambar cara menimbang {benda}",
                "pertanyaan": "Pilih gambar yang menunjukkan cara menggunakan timbangan yang benar.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == 'timbangan_baca':
        _, berat = combo
        seed = f"{seed_base(ind_id)}:{jenis}:ms_tb:{berat}"
        pil, jaw = make_pilihan_angka(berat, seed, n_max=1000, n_min=50)
        panduan = f"Tampilkan gambar timbangan dengan jarum menunjuk angka {berat} g. Jawaban: {berat}."
        return {"id": sid, "jenis": jenis, "no": no, "berat": berat,
                "teks": "Gambar timbangan: jarum pada posisi tertentu",
                "pertanyaan": "Berapa berat benda yang ditunjukkan timbangan?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?", "pertanyaan": "?",
            "jawaban": "?", "panduan": "?"}


# ===
# b_area_volume — luas dan volume dengan satuan persegi/kubus
# ===

def space_b_area_volume(ind_id, ind_cfg, jp):
    sub = jp.get('subtype', 'luas_hitung')
    if sub == 'luas_hitung':
        r_min, r_max = jp.get('r_min', 2), jp.get('r_max', 8)
        c_min, c_max = jp.get('c_min', 2), jp.get('c_max', 8)
        return [('luas_hitung', r, c)
                for r in range(r_min, r_max + 1)
                for c in range(c_min, c_max + 1)]
    if sub == 'luas_estimasi':
        total_min = jp.get('total_min', 10)
        total_max = jp.get('total_max', 40)
        step = jp.get('step', 2)
        return [('luas_estimasi', total, int(total * 0.7), int(total * 0.1))
                for total in range(total_min, total_max + 1, step)]
    if sub == 'vol_hitung':
        l_min, l_max = jp.get('l_min', 2), jp.get('l_max', 5)
        w_min, w_max = jp.get('w_min', 2), jp.get('w_max', 5)
        h_min, h_max = jp.get('h_min', 1), jp.get('h_max', 4)
        return [('vol_hitung', l, w, h)
                for l in range(l_min, l_max + 1)
                for w in range(w_min, w_max + 1)
                for h in range(h_min, h_max + 1)]
    if sub == 'vol_estimasi':
        v_min = jp.get('v_min', 10)
        v_max = jp.get('v_max', 100)
        step  = jp.get('step', 5)
        return [('vol_estimasi', v, int(v * 0.8), int(v * 0.15))
                for v in range(v_min, v_max + 1, step)]
    return [('luas_hitung', 3, 4)]


def build_b_area_volume(ind_id, jenis, no, combo):
    sid = soal_id(ind_id, jenis, no)
    sub = combo[0]

    if sub == 'luas_hitung':
        _, r, c = combo
        luas = r * c
        seed = f"{seed_base(ind_id)}:{jenis}:av_lh:{r}:{c}"
        pil, jaw = make_pilihan_angka(luas, seed, n_max=64)
        panduan = f"Tampilkan bangun datar berupa kotak {r}x{c} yang dilapisi satuan persegi. Jawaban: {luas} satuan persegi."
        return {"id": sid, "jenis": jenis, "no": no, "baris": r, "kolom": c, "luas": luas,
                "teks": f"Bangun datar: {r} baris x {c} kolom satuan persegi",
                "pertanyaan": "Berapa luas bangun datar tersebut (dalam satuan persegi)?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == 'luas_estimasi':
        _, total, terisi, tol = combo
        seed = f"{seed_base(ind_id)}:{jenis}:av_le:{total}:{terisi}"
        pil, jaw = make_pilihan_angka(terisi, seed, n_max=total)
        panduan = (f"Tampilkan bidang tidak teratur yang sebagian dilapisi satuan persegi. "
                   f"Bagian yang terisi: sekitar {terisi} satuan. "
                   f"Jawaban acuan: {terisi} (toleransi +/-{tol}).")
        return {"id": sid, "jenis": jenis, "no": no, "total_grid": total, "luas_acuan": terisi,
                "teks": f"Bidang tidak teratur pada grid {total} satuan persegi",
                "pertanyaan": "Perkirakan luas bidang tersebut dalam satuan persegi.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == 'vol_hitung':
        _, l, w, h = combo
        vol = l * w * h
        seed = f"{seed_base(ind_id)}:{jenis}:av_vh:{l}:{w}:{h}"
        pil, jaw = make_pilihan_angka(vol, seed, n_max=125)
        panduan = f"Tampilkan susunan kubus satuan {l}x{w}x{h}. Jawaban: {vol} kubus satuan."
        return {"id": sid, "jenis": jenis, "no": no, "panjang": l, "lebar": w, "tinggi": h, "volume": vol,
                "teks": f"Susunan kubus satuan: {l} x {w} x {h}",
                "pertanyaan": "Berapa volume bangun ruang tersebut (dalam satuan kubus)?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == 'vol_estimasi':
        _, v, v_acuan, tol = combo
        seed = f"{seed_base(ind_id)}:{jenis}:av_ve:{v}:{v_acuan}"
        pil, jaw = make_pilihan_angka(v_acuan, seed, n_max=v + 20)
        panduan = (f"Tampilkan benda dengan kapasitas sekitar {v} satuan beserta satuan pembanding. "
                   f"Jawaban acuan: sekitar {v_acuan} satuan (toleransi +/-{tol}).")
        return {"id": sid, "jenis": jenis, "no": no, "volume_acuan": v_acuan,
                "teks": f"Benda bervolume sekitar {v} satuan dengan satuan pembanding",
                "pertanyaan": "Perkirakan volume benda tersebut dalam satuan yang diberikan.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?", "pertanyaan": "?",
            "jawaban": "?", "panduan": "?"}


# ===
# b_tenths_hundredths_percent — desimal persepuluhan/perseratusan dan persen
# ===

def space_b_tenths_hundredths_percent(ind_id, ind_cfg, jp):
    sub = jp.get('subtype', 'pec2dec')
    if sub == 'pec2dec':
        penyebut_pool = jp.get('penyebut_pool', [10, 100])
        return [('pec2dec', p, d)
                for d in penyebut_pool
                for p in range(1, d)]
    if sub == 'dec2pct':
        if 'x_pool' in jp:
            return [('dec2pct', x) for x in jp['x_pool']]
        step = jp.get('step', 5)
        return [('dec2pct', x) for x in range(step, 100, step)]
    return [('pec2dec', 3, 10)]


def build_b_tenths_hundredths_percent(ind_id, jenis, no, combo):
    sid = soal_id(ind_id, jenis, no)
    sub = combo[0]

    if sub == 'pec2dec':
        _, p, d = combo
        if d == 10:
            dec_str = f"0,{p}0"
            w1_p = p + 1 if p + 1 < d else p - 1
            w1_str = f"0,{w1_p}0"
            w2_p = p + 2 if p + 2 < d else max(1, p - 2)
            w2_str = f"0,{w2_p}0"
        else:
            dec_str = f"0,{p:02d}"
            w1_p = p + 1 if p + 1 < d else p - 1
            w1_str = f"0,{w1_p:02d}"
            w2_p = p + 2 if p + 2 < d else max(1, p - 2)
            w2_str = f"0,{w2_p:02d}"
        seed = f"{seed_base(ind_id)}:{jenis}:thp_pd:{p}:{d}"
        pil, jaw = _make_pilihan_teks3([dec_str, w1_str, w2_str], dec_str, seed)
        panduan = f"Tampilkan pecahan {p}/{d} atau model area {p} dari {d} bagian. Jawaban: {dec_str}."
        return {"id": sid, "jenis": jenis, "no": no, "pembilang": p, "penyebut": d,
                "teks": f"Pecahan: {p}/{d}",
                "pertanyaan": "Tuliskan bilangan desimal yang setara dengan pecahan tersebut.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == 'dec2pct':
        _, x = combo
        dec_str = f"0,{x:02d}"
        pct_str = f"{x}%"
        if no % 2 == 1:
            teks = f"Desimal: {dec_str}"
            pertanyaan = f"Nyatakan {dec_str} sebagai persen."
            jawaban_teks = pct_str
            w1 = f"{x + 1}%"
            w2 = f"{x - 1}%" if x > 1 else f"{x + 2}%"
        else:
            teks = f"Persen: {pct_str}"
            pertanyaan = f"Nyatakan {pct_str} sebagai bilangan desimal."
            jawaban_teks = dec_str
            w_x1 = x + 1 if x + 1 < 100 else x - 1
            w_x2 = x + 2 if x + 2 < 100 else x - 2
            w1 = f"0,{w_x1:02d}"
            w2 = f"0,{w_x2:02d}"
        seed = f"{seed_base(ind_id)}:{jenis}:thp_dp:{x}:{no}"
        pil, jaw = _make_pilihan_teks3([jawaban_teks, w1, w2], jawaban_teks, seed)
        panduan = f"Tampilkan: {teks}. {pertanyaan} Jawaban: {jawaban_teks}."
        return {"id": sid, "jenis": jenis, "no": no, "nilai_persen": x,
                "teks": teks, "pertanyaan": pertanyaan,
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?", "pertanyaan": "?",
            "jawaban": "?", "panduan": "?"}


# ===
# b_equivalent_fractions — pecahan senilai
# ===

def space_b_equivalent_fractions(ind_id, ind_cfg, jp):
    sub = jp.get('subtype', 'kenali')
    if sub == 'kenali':
        combos = []
        for p1 in range(1, 7):
            for q1 in range(p1 + 1, 13):
                for f in range(2, 5):
                    p2, q2 = p1 * f, q1 * f
                    if q2 <= 24:
                        combos.append(('kenali', p1, q1, p2, q2, True))
                q2_ne = q1 + 1 if q1 + 1 <= 12 else q1 - 1
                p2_ne = p1
                if p2_ne / q2_ne != p1 / q1:
                    combos.append(('kenali', p1, q1, p2_ne, q2_ne, False))
        return combos or [('kenali', 1, 2, 2, 4, True)]
    if sub == 'cari':
        f_min, f_max = jp.get('f_min', 2), jp.get('f_max', 5)
        p_min, p_max = jp.get('p_min', 1), jp.get('p_max', 6)
        q_max = jp.get('q_max', 12)
        v_off = jp.get('v_offset', 1)
        return [('cari', p, q, f, v_off)
                for p in range(p_min, p_max + 1)
                for q in range(p + 1, q_max + 1)
                for f in range(f_min, f_max + 1)]
    return [('cari', 1, 2, 2, 1)]


def build_b_equivalent_fractions(ind_id, jenis, no, combo):
    sid = soal_id(ind_id, jenis, no)
    sub = combo[0]

    if sub == 'kenali':
        _, p1, q1, p2, q2, is_equiv = combo
        jawaban_teks = "Ya, senilai" if is_equiv else "Tidak, tidak senilai"
        seed = f"{seed_base(ind_id)}:{jenis}:ef_k:{p1}:{q1}:{p2}:{q2}"
        opts = ["Ya, senilai", "Tidak, tidak senilai", "Tidak dapat ditentukan"]
        pil, jaw = _make_pilihan_teks3(opts, jawaban_teks, seed)
        if is_equiv:
            alasan = f"{p1}/{q1} = {p2}/{q2} karena pembilang dan penyebut dikalikan {p2 // p1}"
        else:
            alasan = f"{p1}/{q1} tidak sama {p2}/{q2} karena {p1}x{q2}={p1*q2} tidak sama {p2}x{q1}={p2*q1}"
        panduan = (f"Tampilkan dua gambar model area: {p1}/{q1} dan {p2}/{q2}. "
                   f"Tanya apakah keduanya senilai. Jawaban: {jawaban_teks}. ({alasan}).")
        return {"id": sid, "jenis": jenis, "no": no,
                "p1": p1, "q1": q1, "p2": p2, "q2": q2, "is_equiv": is_equiv,
                "teks": f"Dua gambar model area: {p1}/{q1} dan {p2}/{q2}",
                "pertanyaan": f"Apakah pecahan {p1}/{q1} dan {p2}/{q2} senilai?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    if sub == 'cari':
        _, p, q, f, *rest = combo
        v_off = rest[0] if rest else 1
        p2, q2 = p * f, q * f
        jawaban_teks = f"{p2}/{q2}"
        seed = f"{seed_base(ind_id)}:{jenis}:ef_c:{p}:{q}:{f}"
        f2 = f + 1 if f + 1 <= 6 else f - 1
        f3 = f + 2 if f + 2 <= 6 else f - 2
        opts = [jawaban_teks, f"{p * f2}/{q * f2}", f"{p * f3}/{q * f3}"]
        pil, jaw = _make_pilihan_teks3(opts, jawaban_teks, seed)
        panduan = (f"Tampilkan pecahan {p}/{q}. "
                   f"Tanya pecahan senilai dengan mengalikan pembilang dan penyebut dengan {f}. "
                   f"Jawaban: {jawaban_teks}.")
        _ef_q = [
            f"Tentukan satu pecahan yang senilai dengan {p}/{q} (kalikan dengan {f}).",
            f"Cari pecahan yang senilai dengan {p}/{q} jika pembilang dan penyebut dikalikan {f}!",
            f"Kalikan pembilang dan penyebut {p}/{q} dengan {f}. Hasilnya berapa?",
            f"Pecahan apa yang senilai dengan {p}/{q} bila dikalikan dengan {f}?",
        ]
        q_teks = _ef_q[(v_off - 1) % len(_ef_q)]
        return {"id": sid, "jenis": jenis, "no": no, "p": p, "q": q, "faktor": f,
                "teks": f"Pecahan: {p}/{q}",
                "pertanyaan": q_teks,
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    return {"id": sid, "jenis": jenis, "no": no, "teks": "?", "pertanyaan": "?",
            "jawaban": "?", "panduan": "?"}


# ===
# b_money_thousands — masalah uang ribuan
# ===

_BENDA_BELI = ['pensil', 'buku', 'penghapus', 'penggaris', 'tas', 'tempat pensil',
               'binder', 'stiker', 'karet gelang', 'bolpoin']
_TOKOH_JUAL = ['Ani', 'Budi', 'Cici', 'Dani', 'Eni', 'Fani', 'Gina', 'Hadi']


def space_b_money_thousands(ind_id, ind_cfg, jp):
    harga_pool = jp.get('harga_pool', list(range(2000, 10001, 1000)))
    uang_pool  = jp.get('uang_pool', [5000, 10000, 20000, 50000])
    op_pool    = jp.get('operasi_pool', ['total', 'kembalian'])
    combos = []
    for h1 in harga_pool:
        for h2 in harga_pool:
            for uang in uang_pool:
                total = h1 + h2
                if total <= uang:
                    for op in op_pool:
                        combos.append(('money', h1, h2, uang, total, op))
    return combos or [('money', 2000, 3000, 10000, 5000, 'total')]


def build_b_money_thousands(ind_id, jenis, no, combo):
    import hashlib as _hl, random as _rnd
    _, h1, h2, uang, total, op = combo
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:mny:{h1}:{h2}:{uang}:{op}"
    rng = _rnd.Random(int(_hl.md5(seed.encode()).hexdigest(), 16) % 2**32)
    benda1 = _BENDA_BELI[rng.randint(0, len(_BENDA_BELI) - 1)]
    benda_sisa = [b for b in _BENDA_BELI if b != benda1]
    benda2 = benda_sisa[rng.randint(0, len(benda_sisa) - 1)]
    tokoh = _TOKOH_JUAL[rng.randint(0, len(_TOKOH_JUAL) - 1)]
    teks = (f"{tokoh} membeli {benda1} seharga Rp{_fmt(h1)} dan {benda2} seharga Rp{_fmt(h2)}. "
            f"{tokoh} membayar dengan Rp{_fmt(uang)}.")
    if op == 'total':
        jawaban = total
        pertanyaan = f"Berapa total uang yang harus dibayar {tokoh}?"
    else:
        jawaban = uang - total
        pertanyaan = f"Berapa uang kembalian yang diterima {tokoh}?"
    pil, jaw = make_pilihan_angka(jawaban, seed + "pil", n_max=uang)
    panduan = f"Tampilkan soal cerita: {teks} {pertanyaan} Jawaban: Rp{_fmt(jawaban)}."
    return {"id": sid, "jenis": jenis, "no": no,
            "tokoh": tokoh, "benda1": benda1, "benda2": benda2,
            "harga1": h1, "harga2": h2, "uang": uang, "total": total,
            "operasi": op, "jawaban_nilai": jawaban,
            "teks": teks, "pertanyaan": pertanyaan,
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ===
# b_data_construct — menyajikan data dalam diagram (Orang tua)
# ===

def space_b_data_construct(ind_id, ind_cfg, jp):
    from itertools import product as _ip
    n_kat = jp.get('n_kat', 4)
    v_min = jp.get('v_min', 2)
    v_max = jp.get('v_max', 8)
    bentuk_pool = jp.get('bentuk_pool', ['tabel', 'diagram batang', 'piktogram'])
    kategori = tuple(_ambil(_KATEGORI_DATA, n_kat))
    step = max(1, (v_max - v_min) // 6)
    combos = []
    for jml in _ip(range(v_min, v_max + 1, step), repeat=n_kat):
        for bentuk in bentuk_pool:
            combos.append(('construct', kategori, jml, bentuk))
    return combos or [('construct', ('apel', 'jeruk', 'mangga'), (3, 5, 2), 'tabel')]


def build_b_data_construct(ind_id, jenis, no, combo):
    _, kat, jml, bentuk = combo
    sid = soal_id(ind_id, jenis, no)
    data_teks = "; ".join(f"{k}: {v}" for k, v in zip(kat, jml))
    rubrik = [
        f"Anak menyajikan semua {len(kat)} kategori dengan nilai yang benar pada {bentuk}.",
        f"Judul, label {len(kat)} kategori, dan nilainya ditampilkan lengkap: "
        f"{data_teks}.",
        f"Skala atau simbol pada {bentuk} dipilih secara tepat dan konsisten.",
    ]
    panduan = (f"Berikan data: {data_teks}. "
               f"Minta anak membuat {bentuk}. "
               f"Nilai sesuai rubrik.")
    return {"id": sid, "jenis": jenis, "no": no, "kategori": list(kat), "jumlah": list(jml),
            "bentuk": bentuk,
            "teks": f"Data: {data_teks}",
            "pertanyaan": f"Sajikan data di atas dalam bentuk {bentuk} yang lengkap dan tepat.",
            "jawaban": f"{bentuk} dengan data: {data_teks}",
            "panduan": panduan, "rubrik": rubrik}


# ===
# b_unit_conversion — konversi satuan panjang cm <-> m
# ===

def space_b_unit_conversion(ind_id, ind_cfg, jp):
    cm_pool = jp.get('cm_pool', list(range(100, 1001, 100)))
    m_pool  = jp.get('m_pool', list(range(1, 11)))
    combos = []
    for cm in cm_pool:
        combos.append(('cm2m', cm, cm // 100))
    for m in m_pool:
        combos.append(('m2cm', m, m * 100))
    return combos or [('cm2m', 100, 1)]


def build_b_unit_conversion(ind_id, jenis, no, combo):
    sid = soal_id(ind_id, jenis, no)
    arah, asal, hasil = combo[0], combo[1], combo[2]

    if arah == 'cm2m':
        teks = f"{_fmt(asal)} cm = ... m"
        pertanyaan = f"Berapa {_fmt(asal)} cm dalam satuan meter?"
        seed = f"{seed_base(ind_id)}:{jenis}:uc_cm2m:{asal}"
        pil, jaw = make_pilihan_angka(hasil, seed, n_max=10, n_min=1)
    else:
        teks = f"{_fmt(asal)} m = ... cm"
        pertanyaan = f"Berapa {_fmt(asal)} m dalam satuan sentimeter?"
        seed = f"{seed_base(ind_id)}:{jenis}:uc_m2cm:{asal}"
        pil, jaw = make_pilihan_angka(hasil, seed, n_max=1000, n_min=100)
    panduan = f"Tampilkan: {teks}. {pertanyaan} Gunakan hubungan 1 m = 100 cm. Jawaban: {_fmt(hasil)}."
    return {"id": sid, "jenis": jenis, "no": no, "asal": asal, "hasil": hasil, "arah": arah,
            "teks": teks, "pertanyaan": pertanyaan,
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}

# ── Fase B/C soal_type registry ─────────────────────────────────────────────
# Daftar soal_type yang dikenal tapi belum diimplementasi.
# Hapus dari sini dan tambah space_*/build_* saat mengimplementasi.

# ════════════════════════════════════════════════════════════════════════════
# FASE C — IMPLEMENTASI soal_type
# ════════════════════════════════════════════════════════════════════════════

# ── c_read_write_1000000 ─────────────────────────────────────────────────────

def _fmt6(n):
    """Format bilangan dengan titik ribuan: 1.234.567"""
    return f"{n:,.0f}".replace(",", ".")


def _angka_ke_kata6(n):
    """Nama bilangan cacah s.d. 1.000.000 dalam bahasa Indonesia."""
    if n == 0:
        return "nol"
    if n == 1_000_000:
        return "satu juta"
    parts = []
    sisa = n
    if sisa >= 100_000:
        r = sisa // 100_000
        parts.append(("seratus ribu" if r == 1 else f"{_angka_ke_kata6(r)} ratus ribu"))
        sisa %= 100_000
    if sisa >= 10_000:
        r = sisa // 10_000
        parts.append(f"{_angka_ke_kata6(r)} puluh ribu")
        sisa %= 10_000
    if sisa >= 1_000:
        r = sisa // 1_000
        parts.append(("seribu" if r == 1 else f"{_angka_ke_kata6(r)} ribu"))
        sisa %= 1_000
    if sisa >= 100:
        r = sisa // 100
        parts.append(("seratus" if r == 1 else f"{_angka_ke_kata6(r)} ratus"))
        sisa %= 100
    if sisa > 0:
        sat = ["", "satu","dua","tiga","empat","lima","enam","tujuh","delapan",
               "sembilan","sepuluh","sebelas","dua belas","tiga belas","empat belas",
               "lima belas","enam belas","tujuh belas","delapan belas","sembilan belas"]
        if sisa < 20:
            parts.append(sat[sisa])
        else:
            p = sisa // 10
            s = sisa % 10
            tens = ("dua puluh","tiga puluh","empat puluh","lima puluh","enam puluh",
                    "tujuh puluh","delapan puluh","sembilan puluh")[p - 2]
            parts.append(tens if s == 0 else f"{tens} {sat[s]}")
    return " ".join(parts)


def space_c_read_write_1000000(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "nfl")
    n_min = jp.get("n_min", 100_000)
    n_max = jp.get("n_max", 999_999)
    step = jp.get("step", 50_000)
    return [(sub, n) for n in range(n_min, n_max + 1, step)]


def build_c_read_write_1000000(ind_id, jenis, no, combo):
    sub, n = combo
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{sub}:{n}"
    if sub == "nfl":
        nama = _angka_ke_kata6(n)
        import hashlib, random
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        deltas = rng.sample([10000, 50000, 100000, -10000, -50000, -100000], 2)
        opts_n = [max(1, n + d) for d in deltas]
        pil, jaw = _make_pilihan_teks3(
            [nama, _angka_ke_kata6(opts_n[0]), _angka_ke_kata6(opts_n[1])], nama, seed)
        panduan = (f"Tampilkan lambang bilangan {_fmt6(n)}. "
                   f"Tanya nama bilangannya. Jawaban: {nama}.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n,
                "teks": f"Bilangan: {_fmt6(n)}",
                "pertanyaan": "Apa nama bilangan tersebut dalam bahasa Indonesia?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # ldc
        nama = _angka_ke_kata6(n)
        rubrik = [f"Anak menuliskan lambang bilangan yang tepat: {n} "
                  f"(dibaca {_fmt6(n)}).",
                  f"Setiap angka pada {_fmt6(n)} berada di nilai tempat yang benar, "
                  f"dan jumlah angkanya tepat {len(str(abs(n)))}."]
        panduan = (f"Tampilkan nama bilangan: '{nama}'. "
                   f"Minta anak menuliskan lambangnya. Jawaban: {_fmt6(n)}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "n": n,
                "teks": f"Nama bilangan: {nama}",
                "pertanyaan": "Tuliskan lambang bilangan tersebut dengan angka.",
                "jawaban": str(n), "panduan": panduan, "rubrik": rubrik}


# ── c_four_operations_100000 ─────────────────────────────────────────────────

def space_c_four_operations_100000(ind_id, ind_cfg, jp):
    op = jp.get("operasi", "penj")
    step = jp.get("step", 5000)
    if op in ("penj", "kur"):
        a_min, a_max = jp.get("a_min", 10000), jp.get("a_max", 90000)
        b_min, b_max = jp.get("b_min", 1000), jp.get("b_max", 50000)
        combos = []
        for a in range(a_min, a_max + 1, step):
            for b in range(b_min, min(a, b_max) + 1, step):
                if op == "penj":
                    combos.append((a, b, a + b))
                else:
                    combos.append((a, b, a - b))
        return combos
    elif op == "kali":
        factors = jp.get("factors", [(a, b) for a in range(2, 11) for b in range(1000, 10001, 1000)])
        return [(a, b, a * b) for a, b in factors if a * b <= 100000]
    else:  # bagi
        dividends = jp.get("dividends", list(range(10000, 100001, 10000)))
        divisors = jp.get("divisors", list(range(2, 11)))
        return [(d, v, d // v) for d in dividends for v in divisors if d % v == 0]


def build_c_four_operations_100000(ind_id, jenis, no, combo):
    a, b, c = combo
    sid = soal_id(ind_id, jenis, no)
    if a + b == c:
        op_str, op_sym, label = "penj", "+", "penjumlahan"
    elif a - b == c:
        op_str, op_sym, label = "kur", "−", "pengurangan"
    elif a * b == c:
        op_str, op_sym, label = "kali", "×", "perkalian"
    else:
        op_str, op_sym, label = "bagi", "÷", "pembagian"
    teks = f"{_fmt6(a)} {op_sym} {_fmt6(b)} = ___"
    seed = f"{seed_base(ind_id)}:{jenis}:{teks}"
    pil, jaw = make_pilihan_angka(c, seed, n_max=max(c + 10000, 100000), n_min=max(0, c - 10000))
    panduan = (f"Tampilkan kalimat matematika: {_fmt6(a)} {op_sym} {_fmt6(b)}. "
               f"Tanya hasilnya. Jawaban: {_fmt6(c)}.")
    return {"id": sid, "jenis": jenis, "no": no, "a": a, "b": b, "c": c,
            "teks": teks, "pertanyaan": f"Tentukan hasil {label} tersebut.",
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_unknown_operations ─────────────────────────────────────────────────────

def space_c_unknown_operations(ind_id, ind_cfg, jp):
    op = jp.get("operasi", "penj")
    step = jp.get("step", 7000)
    if op == "penj":
        c_min, c_max = jp.get("c_min", 20000), jp.get("c_max", 80000)
        combos = []
        for c in range(c_min, c_max + 1, step):
            for b in range(1000, c, step):
                a = c - b
                if a >= 1000:
                    combos.append(("kedua", a, b, c))
                    combos.append(("pertama", a, b, c))
        return combos
    elif op == "kur":
        a_min, a_max = jp.get("a_min", 20000), jp.get("a_max", 90000)
        combos = []
        for a in range(a_min, a_max + 1, step):
            for b in range(1000, a, step):
                c = a - b
                if c >= 1000:
                    combos.append(("b", a, b, c))
                    combos.append(("a", a, b, c))
        return combos
    elif op == "kali":
        factors = [(a, b) for a in range(2, 13) for b in range(1000, 10001, 1000)]
        combos = []
        for a, b in factors:
            c = a * b
            if c <= 100000:
                combos.append(("faktor_a", a, b, c))
                combos.append(("faktor_b", a, b, c))
        return combos
    else:  # bagi
        dividends = list(range(10000, 100001, 10000))
        divisors = list(range(2, 11))
        combos = []
        for d in dividends:
            for v in divisors:
                if d % v == 0:
                    combos.append(("hasil", d, v, d // v))
        return combos


def build_c_unknown_operations(ind_id, jenis, no, combo):
    pos, a, b, c = combo
    sid = soal_id(ind_id, jenis, no)
    if pos in ("pertama", "kedua"):
        if pos == "kedua":
            teks = f"{_fmt6(a)} + ___ = {_fmt6(c)}"
            jawaban_benar = b
        else:
            teks = f"___ + {_fmt6(b)} = {_fmt6(c)}"
            jawaban_benar = a
    elif pos in ("a", "b"):
        if pos == "b":
            teks = f"{_fmt6(a)} − ___ = {_fmt6(c)}"
            jawaban_benar = b
        else:
            teks = f"___ − {_fmt6(b)} = {_fmt6(c)}"
            jawaban_benar = a
    elif pos == "faktor_a":
        teks = f"___ × {_fmt6(b)} = {_fmt6(c)}"
        jawaban_benar = a
    elif pos == "faktor_b":
        teks = f"{_fmt6(a)} × ___ = {_fmt6(c)}"
        jawaban_benar = b
    else:  # hasil
        teks = f"{_fmt6(a)} ÷ {_fmt6(b)} = ___"
        jawaban_benar = c
    seed = f"{seed_base(ind_id)}:{jenis}:{teks}"
    pil, jaw = make_pilihan_angka(jawaban_benar, seed,
                                   n_max=max(jawaban_benar + 20000, 100000),
                                   n_min=max(1, jawaban_benar - 20000))
    panduan = (f"Tampilkan kalimat matematika: {teks}. "
               f"Tanya nilai yang belum diketahui. Jawaban: {_fmt6(jawaban_benar)}.")
    return {"id": sid, "jenis": jenis, "no": no,
            "teks": teks, "pertanyaan": "Tentukan nilai yang belum diketahui.",
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_multiples_factors ──────────────────────────────────────────────────────

def space_c_multiples_factors(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "dlk")
    if sub == "dlk":
        n_pool = jp.get("n_pool", list(range(2, 13)))
        batas_pool = jp.get("batas_pool", [30, 50, 60, 100])
        # Lihat catatan pada space_b_multiples_factors: batas kurang dari dua
        # kali bilangannya menghasilkan soal yang jawabannya sudah tertulis.
        return [("dlk", n, b) for n in n_pool for b in batas_pool
                if b >= 2 * n]
    elif sub == "ujk":
        n_pool = jp.get("n_pool", list(range(2, 13)))
        batas_pool = jp.get("batas_pool", [60, 100])
        combos = []
        for n in n_pool:
            for b in batas_pool[:2]:
                for uji in range(n, b + 1, n):
                    combos.append(("ujk", n, uji, True))
                for uji in range(n + 1, min(b + 1, n * 3)):
                    if uji % n != 0:
                        combos.append(("ujk", n, uji, False))
        return combos
    elif sub == "dlf":
        n_pool = jp.get("n_pool", list(range(12, 61, 4)))
        return [("dlf", n) for n in n_pool]
    elif sub == "ujf":
        n_pool = jp.get("n_pool", list(range(12, 61, 4)))
        combos = []
        for n in n_pool:
            faktor = [f for f in range(1, n + 1) if n % f == 0]
            bukan = [f for f in range(2, n) if n % f != 0]
            for f in faktor[:4]:
                combos.append(("ujf", n, f, True))
            for f in bukan[:4]:
                combos.append(("ujf", n, f, False))
        return combos
    return [("dlk", 3, 30)]


def build_c_multiples_factors(ind_id, jenis, no, combo):
    # Reuse same logic as b_multiples_factors
    return build_b_multiples_factors(ind_id, jenis, no, combo)


# ── c_lcm_gcf ────────────────────────────────────────────────────────────────

import math as _math


def space_c_lcm_gcf(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "kpk")
    n_pool = jp.get("n_pool", list(range(2, 16)))
    batas = jp.get("batas", 3)
    # Dulu combos dikumpulkan ke dalam set lalu dipotong [:200]. Tuple-nya
    # memuat `sub` yang berupa string, sehingga urutan set berubah pada tiap
    # proses Python karena pengacakan hash - dan potongan 200 pertamanya ikut
    # berbeda. Akibatnya dua indikator c_lcm_gcf tidak pernah dapat dibentuk
    # ulang secara sama (catatan terbuka T3). itertools.combinations sudah
    # menghasilkan tuple unik berurutan, jadi set-nya memang tidak diperlukan.
    import itertools
    combos = [(sub,) + combo
              for combo in itertools.combinations(n_pool, batas)]
    return combos[:200]


def build_c_lcm_gcf(ind_id, jenis, no, combo):
    sub = combo[0]
    nums = combo[1:]
    sid = soal_id(ind_id, jenis, no)
    if sub == "kpk":
        result = nums[0]
        for n in nums[1:]:
            result = result * n // _math.gcd(result, n)
        label = "KPK"
        tanya = "Tentukan KPK dari bilangan-bilangan tersebut."
    else:
        result = nums[0]
        for n in nums[1:]:
            result = _math.gcd(result, n)
        label = "FPB"
        tanya = "Tentukan FPB dari bilangan-bilangan tersebut."
    nums_str = ", ".join(str(n) for n in nums)
    seed = f"{seed_base(ind_id)}:{jenis}:{sub}:{nums_str}"
    pil, jaw = make_pilihan_angka(result, seed, n_max=result * 3 + 10, n_min=1)
    panduan = (f"Tampilkan bilangan-bilangan: {nums_str}. "
               f"Tanya {label}-nya. Jawaban: {result}.")
    return {"id": sid, "jenis": jenis, "no": no,
            "bilangan": list(nums), "label": label,
            "teks": f"Bilangan: {nums_str}",
            "pertanyaan": tanya,
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_lcm_gcf_problems ───────────────────────────────────────────────────────

_TOKOH_CF = ["Rafi", "Siti", "Budi", "Rina", "Doni", "Ayu", "Hana"]
_BENDA_CF = ["lampu", "bel", "kue", "buku", "permen", "pensil"]


def space_c_lcm_gcf_problems(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "kpk_story")
    pairs = jp.get("pairs", [(2, 3), (3, 4), (4, 6), (5, 6), (3, 5), (4, 5), (6, 8)])
    combos = []
    for p in pairs:
        for tokoh in _TOKOH_CF[:2]:
            for benda in _BENDA_CF[:2]:
                combos.append((sub, p[0], p[1], tokoh, benda))
    return combos


def build_c_lcm_gcf_problems(ind_id, jenis, no, combo):
    sub, a, b, tokoh, benda = combo
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{sub}:{a}:{b}:{tokoh}"
    if sub == "kpk_story":
        result = a * b // _math.gcd(a, b)
        teks = (f"{tokoh} menyalakan {benda} A setiap {a} menit dan {benda} B setiap {b} menit. "
                f"Jika keduanya dinyalakan bersamaan, setelah berapa menit "
                f"keduanya akan menyala bersama untuk pertama kali?")
        pil, jaw = make_pilihan_angka(result, seed, n_max=result * 3, n_min=1)
        panduan = f"KPK({a}, {b}) = {result} menit. Jawaban: {result}."
    else:  # fpb_story
        result = _math.gcd(a * 10, b * 10)
        total_a, total_b = a * 10, b * 10
        teks = (f"{tokoh} punya {total_a} {benda} merah dan {total_b} {benda} putih. "
                f"Ia ingin membagi ke dalam kelompok sama rata sebanyak mungkin. "
                f"Berapa kelompok paling banyak yang bisa dibuat?")
        pil, jaw = make_pilihan_angka(result, seed, n_max=result * 3, n_min=1)
        panduan = f"FPB({total_a}, {total_b}) = {result} kelompok. Jawaban: {result}."
    return {"id": sid, "jenis": jenis, "no": no,
            "teks": teks, "pertanyaan": "Berapa hasilnya?",
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_fraction_compare ───────────────────────────────────────────────────────

def _frac_to_float(p, q):
    return p / q


def space_c_fraction_compare(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "cmp")
    penyebut_pool = jp.get("penyebut_pool", [2, 3, 4, 5, 6, 8, 10])
    combos = []
    if sub == "cmp":
        for q1 in penyebut_pool:
            for p1 in range(1, q1 * 2 + 1):
                for q2 in penyebut_pool:
                    for p2 in range(1, q2 * 2 + 1):
                        if (p1, q1) != (p2, q2):
                            v1, v2 = p1 / q1, p2 / q2
                            if v1 < v2:
                                combos.append(("cmp", p1, q1, p2, q2, "<"))
                            elif v1 > v2:
                                combos.append(("cmp", p1, q1, p2, q2, ">"))
        import random
        rng = random.Random(42)
        rng.shuffle(combos)
        return combos[:200]
    elif sub == "srt":
        # Sort 3 fractions
        for q1 in penyebut_pool[:4]:
            for q2 in penyebut_pool[:4]:
                for q3 in penyebut_pool[:4]:
                    p1, p2, p3 = q1 // 2 + 1, q2 // 3 + 1, q3 * 2 // 3 + 1
                    if p1 < q1 * 2 and p2 < q2 * 2 and p3 < q3 * 2:
                        combos.append(("srt", (p1, q1, p2, q2, p3, q3)))
        return combos[:100]
    return [("cmp", 1, 2, 2, 3, "<")]


def build_c_fraction_compare(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    if sub == "cmp":
        _, p1, q1, p2, q2, simbol = combo
        def fmt_f(p, q):
            if p > q:
                whole = p // q
                rem = p % q
                return f"{whole} {rem}/{q}" if rem else str(whole)
            return f"{p}/{q}"
        f1_str, f2_str = fmt_f(p1, q1), fmt_f(p2, q2)
        opts = ["<", ">", "="]
        import hashlib, random
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        rng.shuffle(opts)
        pil = {chr(97 + i): opts[i] for i in range(3)}
        jaw = chr(97 + opts.index(simbol))
        panduan = (f"Tampilkan dua pecahan: {f1_str} dan {f2_str}. "
                   f"Tanya simbol perbandingan. Jawaban: {simbol}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"{f1_str} ___ {f2_str}",
                "pertanyaan": "Pilih simbol yang tepat: <, >, atau =.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # srt
        _, data = combo
        p1, q1, p2, q2, p3, q3 = data
        fracs = [(p1, q1), (p2, q2), (p3, q3)]
        sorted_fracs = sorted(fracs, key=lambda x: x[0] / x[1])
        def fmt_f(p, q):
            if p > q:
                w = p // q; r = p % q
                return f"{w} {r}/{q}" if r else str(w)
            return f"{p}/{q}"
        jawaban = " < ".join(fmt_f(p, q) for p, q in sorted_fracs)
        fracs_str = ", ".join(fmt_f(p, q) for p, q in fracs)
        rubrik = [f"Anak mengurutkan pecahan dari terkecil: {jawaban}.",
                  "Anak menggunakan penyebut sama atau perubahan ke desimal untuk membandingkan."]
        panduan = (f"Tampilkan pecahan: {fracs_str}. "
                   f"Minta anak mengurutkan dari terkecil. Jawaban: {jawaban}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Pecahan: {fracs_str}",
                "pertanyaan": "Urutkan pecahan-pecahan tersebut dari yang terkecil ke yang terbesar.",
                "jawaban": jawaban, "panduan": panduan, "rubrik": rubrik}


# ── c_fraction_add_sub ───────────────────────────────────────────────────────

def space_c_fraction_add_sub(ind_id, ind_cfg, jp):
    op = jp.get("operasi", "penj")
    sama_penyebut = jp.get("sama_penyebut", True)
    penyebut_pool = jp.get("penyebut_pool", [2, 3, 4, 5, 6, 8, 10, 12])
    v_off = jp.get("v_offset", 1)
    def _fmt(p, q):
        g = _math.gcd(p, q)
        p2, q2 = p // g, q // g
        if p2 > q2:
            w = p2 // q2; r = p2 % q2
            return f"{w} {r}/{q2}" if r else str(w)
        return f"{p2}/{q2}"
    combos = []
    seen_teks = set()
    if sama_penyebut:
        for q in penyebut_pool:
            for p1 in range(1, q):
                for p2 in range(1, q):
                    if op == "penj":
                        tkey = f"{_fmt(p1,q)}+{_fmt(p2,q)}"
                        if tkey in seen_teks: continue
                        seen_teks.add(tkey)
                        combos.append((p1, q, p2, q, p1 + p2, q, v_off))
                    elif op == "kur" and p1 > p2:
                        tkey = f"{_fmt(p1,q)}-{_fmt(p2,q)}"
                        if tkey in seen_teks: continue
                        seen_teks.add(tkey)
                        combos.append((p1, q, p2, q, p1 - p2, q, v_off))
    else:
        for q1 in penyebut_pool[:5]:
            for q2 in penyebut_pool[:5]:
                if q1 != q2:
                    lcm = q1 * q2 // _math.gcd(q1, q2)
                    for p1 in range(1, min(q1 + 1, 5)):
                        for p2 in range(1, min(q2 + 1, 5)):
                            rp1 = p1 * (lcm // q1)
                            rp2 = p2 * (lcm // q2)
                            if op == "penj":
                                rp = rp1 + rp2
                                g = _math.gcd(rp, lcm)
                                tkey = f"{_fmt(p1,q1)}+{_fmt(p2,q2)}"
                                if tkey in seen_teks: continue
                                seen_teks.add(tkey)
                                combos.append((p1, q1, p2, q2, rp // g, lcm // g, v_off))
                            elif op == "kur" and rp1 > rp2:
                                rp = rp1 - rp2
                                g = _math.gcd(rp, lcm) if rp > 0 else 1
                                tkey = f"{_fmt(p1,q1)}-{_fmt(p2,q2)}"
                                if tkey in seen_teks: continue
                                seen_teks.add(tkey)
                                combos.append((p1, q1, p2, q2, rp // g, lcm // g, v_off))
    import random
    rng = random.Random(123)
    rng.shuffle(combos)
    return combos[:200]


def build_c_fraction_add_sub(ind_id, jenis, no, combo):
    p1, q1, p2, q2, rp, rq, *rest = combo
    v_off = rest[0] if rest else 1
    sid = soal_id(ind_id, jenis, no)
    if abs(p1 / q1 + p2 / q2 - rp / rq) < 0.001:
        op_sym, op_label = "+", "penjumlahan"
    else:
        op_sym, op_label = "−", "pengurangan"
    def fmt_f(p, q):
        g = _math.gcd(p, q)
        p, q = p // g, q // g
        if p > q:
            w = p // q; r = p % q
            return f"{w} {r}/{q}" if r else str(w)
        return f"{p}/{q}"
    teks = f"{fmt_f(p1, q1)} {op_sym} {fmt_f(p2, q2)} = ___"
    seed = f"{seed_base(ind_id)}:{jenis}:{teks}:{v_off}"
    jawaban_str = fmt_f(rp, rq)
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
    opts = [jawaban_str]
    for _ in range(2):
        delta = rng.choice([-1, 1, -2, 2])
        opts.append(fmt_f(rp + delta, rq))
    rng.shuffle(opts)
    pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
    jaw = chr(97 + opts.index(jawaban_str))
    panduan = (f"Tampilkan: {fmt_f(p1, q1)} {op_sym} {fmt_f(p2, q2)}. "
               f"Tanya hasilnya. Jawaban: {jawaban_str}.")
    _q_pool = [
        f"Tentukan hasil {op_label} pecahan tersebut.",
        f"Hitung hasil {op_label} bilangan pecahan berikut.",
        f"Berapa hasil {op_label} dua pecahan tersebut?",
        f"Selesaikan operasi {op_label} pecahan di atas.",
        f"Apa hasil dari {op_label} pecahan tersebut?",
    ]
    q_teks = _q_pool[(v_off - 1) % len(_q_pool)]
    return {"id": sid, "jenis": jenis, "no": no,
            "teks": teks, "pertanyaan": q_teks,
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_fraction_mult_div ──────────────────────────────────────────────────────

def space_c_fraction_mult_div(ind_id, ind_cfg, jp):
    op = jp.get("operasi", "kali")
    penyebut_pool = jp.get("penyebut_pool", [2, 3, 4, 5, 6, 8])
    bilangan_pool = jp.get("bilangan_pool", list(range(2, 11)))
    v_off = jp.get("v_offset", 1)
    combos = []
    seen_teks = set()
    def fmt_f_local(p, q):
        g = _math.gcd(abs(p), q) if q else 1
        p2, q2 = p // g, q // g
        if p2 >= q2:
            w = p2 // q2; r = p2 % q2
            return f"{w} {r}/{q2}" if r else str(w)
        return f"{p2}/{q2}"
    if op == "kali":
        for q in penyebut_pool:
            for p in range(1, q + 1):
                for n in bilangan_pool:
                    rp = p * n
                    g = _math.gcd(rp, q)
                    p_norm = p // _math.gcd(p, q)
                    q_norm = q // _math.gcd(p, q)
                    teks_key = f"{fmt_f_local(p_norm, q_norm)}x{n}"
                    if teks_key in seen_teks:
                        continue
                    seen_teks.add(teks_key)
                    combos.append((p, q, n, rp // g, q // g, v_off))
    else:  # bagi — teks_key pakai raw p/q agar pecahan ekuivalen tidak bentrok
        for q in penyebut_pool:
            for p in range(1, q + 1):
                for n in bilangan_pool:
                    if (p * 1) % n == 0:
                        rp = p // n
                        g = _math.gcd(rp, q) if rp > 0 else 1
                        teks_key = f"{p}/{q}div{n}"
                        if teks_key in seen_teks:
                            continue
                        seen_teks.add(teks_key)
                        combos.append((p, q, n, rp // g if rp > 0 else 0, q // g))
    import random
    rng = random.Random(99)
    rng.shuffle(combos)
    return combos[:200]


def build_c_fraction_mult_div(ind_id, jenis, no, combo):
    p, q, n, rp, rq, *rest = combo
    v_off = rest[0] if rest else 1
    sid = soal_id(ind_id, jenis, no)
    def fmt_f(p, q):
        g = _math.gcd(abs(p), q) if q else 1
        p, q = p // g, q // g
        if p >= q:
            w = p // q; r = p % q
            return f"{w} {r}/{q}" if r else str(w)
        return f"{p}/{q}"
    # Check kali: p/q * n = rp/rq
    if abs(p * n / q - rp / rq) < 0.001:
        op_sym, op_label = "×", "perkalian"
    else:
        op_sym, op_label = "÷", "pembagian"
    # Selalu tampilkan p/q RAW (tidak disederhanakan) agar teks unik per combo
    teks_pq = f"{p}/{q}"
    teks = f"{teks_pq} {op_sym} {n} = ___"
    seed = f"{seed_base(ind_id)}:{jenis}:{teks}:{v_off}"
    jawaban_str = fmt_f(rp, rq)
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
    opts = [jawaban_str]
    for delta in [rng.choice([1, -1, 2, -2]) for _ in range(2)]:
        opts.append(fmt_f(rp + delta, rq))
    rng.shuffle(opts)
    pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
    jaw = chr(97 + opts.index(jawaban_str))
    panduan = (f"Tampilkan: {teks_pq} {op_sym} {n}. "
               f"Tanya hasilnya. Jawaban: {jawaban_str}.")
    _q_pool = [
        f"Tentukan hasil {op_label} tersebut.",
        f"Hitung hasil {op_label} bilangan berikut.",
        f"Berapa hasil {op_label} pecahan tersebut?",
        f"Selesaikan operasi {op_label} di atas.",
        f"Apa hasil dari {op_label} tersebut?",
    ]
    q_teks = _q_pool[(v_off - 1) % len(_q_pool)]
    return {"id": sid, "jenis": jenis, "no": no,
            "teks": teks, "pertanyaan": q_teks,
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_fraction_conversion ────────────────────────────────────────────────────

def space_c_fraction_conversion(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "biasa_ke_campuran")
    combos = []
    if sub == "biasa_ke_campuran":
        for q in range(2, 9):
            for p in range(q + 1, q * 4 + 1):
                combos.append((sub, p, q))
    elif sub == "campuran_ke_biasa":
        for w in range(1, 6):
            for q in range(2, 9):
                for r in range(1, q):
                    combos.append((sub, w, r, q))
    elif sub == "desimal_ke_pecahan":
        desimal_pool = jp.get("desimal_pool",
            [0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.75, 0.8, 0.9,
             1.5, 2.5, 0.125, 0.375])
        for d in desimal_pool:
            combos.append((sub, d))
    elif sub == "pecahan_ke_persen":
        penyebut_pool = [2, 4, 5, 10, 20, 25, 50, 100]
        for q in penyebut_pool:
            for p in range(1, q + 1):
                pct = round(p / q * 100)
                if pct <= 100:
                    combos.append((sub, p, q, pct))
    return combos[:200]


def build_c_fraction_conversion(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)

    if sub == "biasa_ke_campuran":
        _, p, q = combo
        w = p // q; r = p % q
        jawaban = f"{w} {r}/{q}" if r else str(w)
        rubrik = [f"Anak menentukan bagian bulat: {w}.",
                  f"Anak menentukan sisa pecahan: {r}/{q}.",
                  f"Jawaban lengkap: {jawaban}."]
        panduan = (f"Tampilkan pecahan biasa {p}/{q}. "
                   f"Minta anak mengubah ke pecahan campuran. Jawaban: {jawaban}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Pecahan biasa: {p}/{q}",
                "pertanyaan": f"Ubah pecahan biasa {p}/{q} menjadi pecahan campuran.",
                "jawaban": jawaban, "panduan": panduan, "rubrik": rubrik}

    elif sub == "campuran_ke_biasa":
        _, w, r, q = combo
        p = w * q + r
        jawaban = f"{p}/{q}"
        rubrik = [f"Anak mengalikan bagian bulat dengan penyebut: {w} × {q} = {w*q}.",
                  f"Anak menjumlahkan pembilang: {w*q} + {r} = {p}.",
                  f"Jawaban: {p}/{q}."]
        panduan = (f"Tampilkan pecahan campuran {w} {r}/{q}. "
                   f"Minta anak mengubah ke pecahan biasa. Jawaban: {jawaban}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Pecahan campuran: {w} {r}/{q}",
                "pertanyaan": f"Ubah pecahan campuran {w} {r}/{q} menjadi pecahan biasa.",
                "jawaban": jawaban, "panduan": panduan, "rubrik": rubrik}

    elif sub == "desimal_ke_pecahan":
        _, d = combo
        # Convert decimal to fraction
        from fractions import Fraction
        frac = Fraction(d).limit_denominator(1000)
        jawaban = f"{frac.numerator}/{frac.denominator}"
        opts = [jawaban]
        for delta in [rng.choice([1, -1]) for _ in range(2)]:
            opts.append(f"{frac.numerator + delta}/{frac.denominator}")
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(jawaban))
        panduan = (f"Tampilkan bilangan desimal {d}. "
                   f"Tanya bentuk pecahannya. Jawaban: {jawaban}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Bilangan desimal: {d}",
                "pertanyaan": "Ubah bilangan desimal tersebut ke bentuk pecahan paling sederhana.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}

    else:  # pecahan_ke_persen
        _, p, q, pct = combo
        jawaban = f"{pct}%"
        opts = [jawaban, f"{pct + 5}%", f"{max(0, pct - 5)}%"]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(jawaban))
        panduan = (f"Tampilkan pecahan {p}/{q}. "
                   f"Tanya persennya. Jawaban: {pct}%.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Pecahan: {p}/{q}",
                "pertanyaan": "Ubah pecahan tersebut ke bentuk persen.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_decimal_compare ────────────────────────────────────────────────────────

def space_c_decimal_compare(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "cmp")
    desimal_pool = jp.get("desimal_pool",
        [round(x * 0.1, 2) for x in range(1, 10)] +
        [round(x * 0.01, 2) for x in range(10, 100, 7)])
    combos = []
    if sub == "cmp":
        for a in desimal_pool:
            for b in desimal_pool:
                if a != b:
                    if a < b:
                        combos.append(("cmp", a, b, "<"))
                    else:
                        combos.append(("cmp", a, b, ">"))
        import random
        rng = random.Random(77)
        rng.shuffle(combos)
        return combos[:200]
    elif sub == "srt":
        import itertools, random
        rng = random.Random(88)
        subsets = list(itertools.combinations(desimal_pool[:8], 3))
        rng.shuffle(subsets)
        return [("srt", s) for s in subsets[:100]]
    return [("cmp", 0.3, 0.5, "<")]


def build_c_decimal_compare(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
    if sub == "cmp":
        _, a, b, simbol = combo
        opts = ["<", ">", "="]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(simbol))
        panduan = (f"Tampilkan dua bilangan desimal: {a} dan {b}. "
                   f"Tanya simbol perbandingan. Jawaban: {simbol}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"{a} ___ {b}",
                "pertanyaan": "Pilih simbol yang tepat: <, >, atau =.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # srt
        _, nums = combo
        sorted_nums = sorted(nums)
        jawaban = " < ".join(str(n) for n in sorted_nums)
        nums_str = ", ".join(str(n) for n in nums)
        rubrik = [f"Anak mengurutkan bilangan desimal dari terkecil: {jawaban}.",
                  "Anak membandingkan berdasarkan nilai tempat persepuluhan lalu perseratusan."]
        panduan = (f"Tampilkan bilangan desimal: {nums_str}. "
                   f"Minta anak mengurutkan dari terkecil. Jawaban: {jawaban}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Bilangan desimal: {nums_str}",
                "pertanyaan": "Urutkan bilangan-bilangan desimal tersebut dari yang terkecil.",
                "jawaban": jawaban, "panduan": panduan, "rubrik": rubrik}


# ── c_money ──────────────────────────────────────────────────────────────────

_BARANG_MONEY = [
    ("pensil", 2500), ("buku", 7500), ("penghapus", 1500), ("penggaris", 5000),
    ("pulpen", 3000), ("tas", 50000), ("baju", 75000), ("celana", 60000),
]
_TOKOH_MONEY = ["Rina", "Budi", "Siti", "Rafi", "Doni"]


def space_c_money(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "total")
    v_off = jp.get("v_offset", 1)
    combos = []
    if sub == "total":
        for (b1, h1), (b2, h2) in zip(_BARANG_MONEY[::2], _BARANG_MONEY[1::2]):
            for q1 in [1, 2]:
                for q2 in [1, 2]:
                    total = q1 * h1 + q2 * h2
                    for tokoh in _TOKOH_MONEY[:2]:
                        combos.append(("total", tokoh, b1, h1, q1, b2, h2, q2, total, v_off))
    elif sub == "kembalian":
        for (barang, harga) in _BARANG_MONEY:
            for bayar in [5000, 10000, 20000, 50000]:
                if bayar > harga:
                    for tokoh in _TOKOH_MONEY[:2]:
                        combos.append(("kembalian", tokoh, barang, harga, bayar, bayar - harga, v_off))
    return combos[:200]


def build_c_money(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    _q_total = [
        "Berapa total uang yang harus dibayar?",
        "Hitung jumlah uang yang perlu disiapkan untuk membayar semua belanjaan!",
        "Berapa rupiah yang harus dikeluarkan untuk membeli semua barang tersebut?",
        "Tentukan total biaya pembelian seluruh barang tersebut.",
        "Berapa uang yang dibutuhkan untuk membayar seluruh belanjaan?",
    ]
    _q_kembalian = [
        "Berapa kembalian yang diterima?",
        "Hitung uang kembalian yang diterima!",
        "Berapa rupiah uang kembali yang seharusnya diterima?",
        "Tentukan jumlah uang kembalian yang seharusnya dikembalikan penjual.",
        "Berapa uang yang dikembalikan?",
    ]
    if sub == "total":
        _, tokoh, b1, h1, q1, b2, h2, q2, total, *rest = combo
        v_off = rest[0] if rest else 1
        q_teks = _q_total[(v_off - 1) % len(_q_total)]
        teks = (f"{tokoh} membeli {q1} {b1} seharga Rp{h1:,} per buah "
                f"dan {q2} {b2} seharga Rp{h2:,} per buah.")
        pil, jaw = make_pilihan_angka(total, seed, n_max=total + 20000, n_min=max(1000, total - 20000))
        panduan = (f"Cerita: {teks} "
                   f"Total = {q1}×{h1} + {q2}×{h2} = Rp{total:,}. Jawaban: {total}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": teks, "pertanyaan": q_teks,
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # kembalian
        _, tokoh, barang, harga, bayar, kembalian, *rest = combo
        v_off = rest[0] if rest else 1
        q_teks = _q_kembalian[(v_off - 1) % len(_q_kembalian)]
        teks = (f"{tokoh} membeli {barang} seharga Rp{harga:,}. "
                f"Ia membayar dengan uang Rp{bayar:,}.")
        pil, jaw = make_pilihan_angka(kembalian, seed, n_max=bayar, n_min=100)
        panduan = (f"Kembalian = {bayar} - {harga} = Rp{kembalian:,}. Jawaban: {kembalian}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": teks, "pertanyaan": q_teks,
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_multiplicative_patterns ────────────────────────────────────────────────

def space_c_multiplicative_patterns(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "identify")
    start_pool = jp.get("start_pool", list(range(1, 6)))
    rasio_pool = jp.get("rasio_pool", [2, 3, 4, 5])
    n_suku = jp.get("n_suku", 5)
    combos = []
    if sub in ("identify", "continue"):
        for start in start_pool:
            for r in rasio_pool:
                seq = [start * (r ** i) for i in range(n_suku)]
                if seq[-1] <= 10000:
                    combos.append((sub, tuple(seq), r, "kali"))
            for r in rasio_pool:
                start_div = start * (r ** (n_suku - 1))
                seq = [start_div // (r ** i) for i in range(n_suku)]
                if all(s == int(s) and s >= 1 for s in seq):
                    combos.append((sub, tuple([int(s) for s in seq]), r, "bagi"))
    elif sub == "create":
        for start in start_pool:
            for r in rasio_pool:
                seq = tuple(start * (r ** i) for i in range(n_suku))
                if seq[-1] <= 10000:
                    combos.append(("create", start, r, "kali", seq))
    return combos[:200]


def build_c_multiplicative_patterns(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    if sub == "identify":
        _, seq, r, op = combo
        seq_str = ", ".join(str(s) for s in seq)
        if op == "kali":
            aturan = f"dikali {r}"
        else:
            aturan = f"dibagi {r}"
        opts = [aturan, f"dikali {r+1}", f"dikali {r-1 if r > 2 else r+2}"]
        import hashlib, random
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(aturan))
        panduan = (f"Tampilkan barisan: {seq_str}. "
                   f"Tanya aturannya. Jawaban: setiap suku {aturan}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Barisan: {seq_str}",
                "pertanyaan": "Apa aturan pola bilangan tersebut?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    elif sub == "continue":
        _, seq, r, op = combo
        seq_display = seq[:-1]
        next_val = seq[-1]
        seq_str = ", ".join(str(s) for s in seq_display) + ", ___"
        pil, jaw = make_pilihan_angka(next_val, seed, n_max=next_val * 3, n_min=1)
        panduan = (f"Tampilkan barisan: {seq_str}. "
                   f"Tanya suku berikutnya. Jawaban: {next_val}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Barisan: {seq_str}",
                "pertanyaan": "Tentukan bilangan berikutnya dalam barisan tersebut.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # create
        _, start, r, op, seq = combo
        jawaban = ", ".join(str(s) for s in seq)
        aturan = f"dikali {r}"
        rubrik = [f"Anak membuat barisan bilangan yang membesar dengan aturan {aturan}.",
                  f"Barisan dimulai dari {start}: {jawaban}.",
                  "Anak melanjutkan pola secara konsisten tanpa kesalahan."]
        panduan = (f"Minta anak membuat barisan 5 bilangan dimulai dari {start} "
                   f"dengan aturan {aturan}. Jawaban: {jawaban}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Buat barisan bilangan: mulai dari {start}, aturan: {aturan}.",
                "pertanyaan": "Tuliskan barisan 5 bilangan yang sesuai dengan aturan tersebut.",
                "jawaban": jawaban, "panduan": panduan, "rubrik": rubrik}


# ── c_pattern_neighbors ─────────────────────────────────────────────────────

def space_c_pattern_neighbors(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "next")
    start_pool = jp.get("start_pool", list(range(1, 6)))
    rasio_pool = jp.get("rasio_pool", [2, 3, 4, 5])
    n_suku = jp.get("n_suku", 6)
    combos = []
    for start in start_pool:
        for r in rasio_pool:
            seq = tuple(start * (r ** i) for i in range(n_suku))
            if seq[-1] <= 50000:
                if sub == "next":
                    combos.append(("next", seq[:-1], seq[-1], r))
                elif sub == "prev":
                    combos.append(("prev", seq[1:], seq[0], r))
    return combos[:200]


def build_c_pattern_neighbors(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    if sub == "next":
        _, seq_display, next_val, r = combo
        seq_str = ", ".join(str(s) for s in seq_display) + ", ___"
        pil, jaw = make_pilihan_angka(next_val, seed, n_max=next_val * 3 + 10, n_min=1)
        panduan = (f"Tampilkan barisan: {seq_str}. "
                   f"Tanya suku berikutnya. Jawaban: {next_val}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Barisan: {seq_str}",
                "pertanyaan": "Tentukan bilangan selanjutnya dalam barisan tersebut.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # prev
        _, seq_display, prev_val, r = combo
        seq_str = "___, " + ", ".join(str(s) for s in seq_display)
        pil, jaw = make_pilihan_angka(prev_val, seed, n_max=seq_display[-1] * 2, n_min=1)
        panduan = (f"Tampilkan barisan: {seq_str}. "
                   f"Tanya suku sebelumnya. Jawaban: {prev_val}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Barisan: {seq_str}",
                "pertanyaan": "Tentukan bilangan sebelumnya dalam barisan tersebut.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_perimeter_area ─────────────────────────────────────────────────────────

_BANGUN_KELILING = {
    "segitiga_sama": {"sisi": 3, "sama": True},
    "persegi": {"sisi": 4, "sama": True},
    "persegi_panjang": {"sisi": 4, "sama": False},
    "segi_lima": {"sisi": 5, "sama": True},
    "segi_enam": {"sisi": 6, "sama": True},
}


def space_c_perimeter_area(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "keliling_tunggal")
    combos = []
    if sub == "keliling_tunggal":
        shapes = jp.get("shapes", ["segitiga_sama", "persegi", "persegi_panjang"])
        satuan = jp.get("satuan", "cm")
        s_pool = jp.get("s_pool", list(range(2, 21)))  # perluas 2..20
        for shape in shapes:
            info = _BANGUN_KELILING.get(shape, {"sisi": 4, "sama": True})
            n_sisi = info["sisi"]
            if info["sama"]:
                for s in s_pool:
                    combos.append((sub, shape, tuple([s] * n_sisi), s * n_sisi, satuan))
            else:  # persegi_panjang: (p, l)
                for p in s_pool:
                    for l in s_pool:
                        if l < p:
                            k = 2 * (p + l)
                            combos.append((sub, shape, (p, l), k, satuan))
    elif sub == "luas_tunggal":
        shapes = jp.get("shapes", ["persegi", "persegi_panjang", "segitiga"])
        satuan = jp.get("satuan", "cm")
        for shape in shapes:
            if shape == "persegi":
                # s=2..20 → 19 combos
                for s in range(2, 21):
                    combos.append((sub, shape, (s,), s * s, satuan))
            elif shape == "persegi_panjang":
                # p=2..15, l=1..p-1 → 105 combos
                for p in range(2, 16):
                    for l in range(1, p):
                        combos.append((sub, shape, (p, l), p * l, satuan))
            elif shape == "segitiga":
                # a=2..16 step 2 (8), t=2..12 (11) → 88 combos
                for a in range(2, 17, 2):
                    for t in range(2, 13):
                        combos.append((sub, shape, (a, t), a * t // 2, satuan))
    elif sub == "keliling_gabungan":
        for p1 in range(3, 10):
            for l1 in range(2, p1):
                for p2 in range(2, 8):
                    l2 = l1
                    k = 2 * p1 + 2 * l1 + 2 * p2
                    combos.append((sub, "L-shape", (p1, l1, p2, l2), k, "cm"))
    return combos[:200]


def build_c_perimeter_area(ind_id, jenis, no, combo):
    sub, shape, dims, hasil, satuan = combo[:5]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{sub}:{shape}:{dims}"
    pil, jaw = make_pilihan_angka(hasil, seed, n_max=hasil + 30, n_min=max(1, hasil - 30))
    if sub == "keliling_tunggal":
        if shape == "persegi_panjang":
            p, l = dims
            teks = f"Persegi panjang: panjang {p} {satuan}, lebar {l} {satuan}."
            panduan = f"K = 2 × ({p} + {l}) = {hasil} {satuan}. Jawaban: {hasil}."
        elif shape in ("persegi", "segitiga_sama"):
            s = dims[0]
            nama = "Persegi" if shape == "persegi" else "Segitiga sama sisi"
            teks = f"{nama}: sisi {s} {satuan}."
            panduan = f"K = {len(dims)} × {s} = {hasil} {satuan}. Jawaban: {hasil}."
        else:
            s = dims[0]
            teks = f"{shape.replace('_', ' ')}: sisi {s} {satuan}."
            panduan = f"K = {len(dims)} × {s} = {hasil} {satuan}. Jawaban: {hasil}."
        pertanyaan = "Tentukan keliling bangun datar tersebut."
    elif sub == "luas_tunggal":
        if shape == "persegi":
            teks = f"Persegi: sisi {dims[0]} {satuan}."
            panduan = f"L = {dims[0]}² = {hasil} {satuan}². Jawaban: {hasil}."
        elif shape == "persegi_panjang":
            p, l = dims
            teks = f"Persegi panjang: panjang {p} {satuan}, lebar {l} {satuan}."
            panduan = f"L = {p} × {l} = {hasil} {satuan}². Jawaban: {hasil}."
        else:
            a, t = dims
            teks = f"Segitiga: alas {a} {satuan}, tinggi {t} {satuan}."
            panduan = f"L = ½ × {a} × {t} = {hasil} {satuan}². Jawaban: {hasil}."
        pertanyaan = "Tentukan luas bangun datar tersebut."
    else:
        p1, l1, p2, l2 = dims
        teks = f"Bangun gabungan berbentuk L: bagian 1 ({p1}×{l1} {satuan}), bagian 2 ({p2}×{l2} {satuan})."
        panduan = f"Keliling = {hasil} {satuan}. Jawaban: {hasil}."
        pertanyaan = "Tentukan keliling bangun gabungan tersebut."
    return {"id": sid, "jenis": jenis, "no": no,
            "teks": teks, "pertanyaan": pertanyaan,
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_time_conversion ────────────────────────────────────────────────────────

_KONVERSI_WAKTU = {
    "detik_ke_menit": (60, "detik", "menit"),
    "menit_ke_jam": (60, "menit", "jam"),
    "jam_ke_menit": (60, "jam", "menit"),
    "menit_ke_detik": (60, "menit", "detik"),
    "hari_ke_minggu": (7, "hari", "minggu"),
    "minggu_ke_hari": (7, "minggu", "hari"),
    "hari_ke_jam": (24, "hari", "jam"),
    "jam_ke_hari": (24, "jam", "hari"),
    "bulan_ke_hari": (30, "bulan", "hari"),
}


# Besar tiap satuan dalam detik. Dipakai menentukan arah konversi: dari satuan
# besar ke satuan kecil dikalikan, sebaliknya dibagi.
_BESAR_SATUAN = {
    "detik": 1, "menit": 60, "jam": 3600, "hari": 86400,
    "minggu": 604800, "bulan": 2592000,
}


# Panjang bulan kalender biasa. Dipakai dua subtype yang indikatornya menuntut
# tabel kalender dan jumlah hari AKTUAL tiap bulan - bukan taksiran 30 hari.
_BULAN_HARI = [("Januari", 31), ("Februari", 28), ("Maret", 31), ("April", 30),
               ("Mei", 31), ("Juni", 30), ("Juli", 31), ("Agustus", 31),
               ("September", 30), ("Oktober", 31), ("November", 30),
               ("Desember", 31)]


def _tabel_kalender():
    return "; ".join(f"{n} {h} hari" for n, h in _BULAN_HARI)


def space_c_kalender(ind_id, ind_cfg, jp):
    """Ruang parameter dua tugas berbasis tabel kalender.

    Dibuat karena dua indikator menuntut tabel kalender dan jumlah hari aktual
    tiap bulan, tetapi confignya memakai subtype hari_ke_minggu sehingga
    menghasilkan tugas milik indikator lain (catatan terbuka T5).
    """
    sub = jp.get("subtype", "bulan_ke_hari_kalender")
    combos = []
    if sub == "bulan_ke_hari_kalender":
        # Dibutuhkan sedikitnya 40 kombinasi unik: 10 soal untuk tiap jenis.
        for banyak in (2, 3, 4, 5, 6):
            for mulai in range(12):
                if mulai + banyak <= 12:
                    combos.append((sub, mulai, banyak))
    else:
        for mulai in range(12):
            for hari in range(40, 200, 7):
                combos.append((sub, mulai, hari))
    return combos[:200]


def build_c_kalender(ind_id, jenis, no, combo):
    sid = soal_id(ind_id, jenis, no)
    sub, mulai = combo[0], combo[1]
    tabel = _tabel_kalender()

    if sub == "bulan_ke_hari_kalender":
        banyak = combo[2]
        nama = [_BULAN_HARI[mulai + i][0] for i in range(banyak)]
        total = sum(_BULAN_HARI[mulai + i][1] for i in range(banyak))
        rentang = f"{nama[0]} sampai {nama[-1]}"
        return {
            "id": sid, "jenis": jenis, "no": no,
            "bulan_mulai": nama[0], "banyak_bulan": banyak, "total_hari": total,
            "teks": f"Tabel kalender: {tabel}. Rentang bulan: {rentang}.",
            "pertanyaan": f"Berapa hari seluruhnya dari {rentang}?",
            "jawaban": total,
            "panduan": (f"Tampilkan tabel kalender dan rentang {rentang}. "
                        f"Jawaban: {total}."),
            "rubrik": [
                f"Anak menjumlahkan hari {rentang} dan memperoleh {total}.",
                f"Anak memakai jumlah hari aktual tiap bulan dari tabel, bukan "
                f"menaksir setiap bulan 30 hari.",
            ],
        }

    hari = combo[2]
    sisa = hari
    penuh = 0
    idx = mulai
    while sisa >= _BULAN_HARI[idx % 12][1]:
        sisa -= _BULAN_HARI[idx % 12][1]
        penuh += 1
        idx += 1
    jawaban = f"{penuh} bulan {sisa} hari" if sisa else f"{penuh} bulan"
    nama_mulai = _BULAN_HARI[mulai][0]
    return {
        "id": sid, "jenis": jenis, "no": no,
        "bulan_mulai": nama_mulai, "durasi_hari": hari,
        "bulan_penuh": penuh, "sisa_hari": sisa,
        "teks": (f"Tabel kalender: {tabel}. Mulai 1 {nama_mulai}, "
                 f"durasi {hari} hari."),
        "pertanyaan": (f"Durasi {hari} hari sejak 1 {nama_mulai} sama dengan "
                       f"berapa bulan penuh dan berapa sisa hari?"),
        "jawaban": jawaban,
        "panduan": (f"Tampilkan tabel kalender, titik awal 1 {nama_mulai}, dan "
                    f"durasi {hari} hari. Jawaban: {jawaban}."),
        "rubrik": [
            f"Anak menyatakan {hari} hari sejak 1 {nama_mulai} sebagai "
            f"{jawaban}.",
            f"Anak mengurangi hari bulan demi bulan memakai panjang aktual "
            f"tiap bulan pada tabel, dimulai dari {nama_mulai}.",
        ],
    }


def space_c_time_conversion(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "menit_ke_jam")
    info = _KONVERSI_WAKTU.get(sub, (60, "menit", "jam"))
    factor, satuan_asal, satuan_target = info
    nilai_pool = jp.get("nilai_pool", list(range(1, 13)))
    combos = []
    # Arah konversi dulu ditentukan dari NAMA satuan asal - satuan_asal yang
    # termasuk ("jam","hari","minggu","bulan") selalu dikalikan. Itu keliru
    # karena satu satuan dapat menjadi asal ke dua arah: pada hari_ke_minggu
    # satuan asalnya "hari" sehingga ikut dikalikan, padahal hari ke minggu
    # harus dibagi. Akibatnya 120 soal "N hari = ___ minggu" dijawab N x 7.
    # Dua subtype lain cacat dengan sebab sama tetapi belum dipakai config:
    # menit_ke_detik (seharusnya dikali) dan jam_ke_hari (seharusnya dibagi).
    ke_satuan_lebih_kecil = (_BESAR_SATUAN.get(satuan_asal, 0)
                             > _BESAR_SATUAN.get(satuan_target, 0))
    for n in nilai_pool:
        if ke_satuan_lebih_kecil:
            hasil = n * factor
            combos.append((sub, n, satuan_asal, hasil, satuan_target))
        else:
            if n % factor == 0:
                hasil = n // factor
                combos.append((sub, n, satuan_asal, hasil, satuan_target))
            elif factor <= 60:
                whole = n // factor
                sisa = n % factor
                if whole > 0:
                    combos.append((sub, n, satuan_asal, (whole, sisa, satuan_target, satuan_asal)))
    return combos[:200]


def build_c_time_conversion(ind_id, jenis, no, combo):
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    sub = combo[0]
    n, sat_asal = combo[1], combo[2]
    hasil = combo[3]
    sat_target = combo[4] if len(combo) > 4 else ""
    if isinstance(hasil, tuple):
        whole, sisa, s1, s2 = hasil
        jawaban = f"{whole} {s1} {sisa} {s2}"
        opts = [jawaban, f"{whole - 1} {s1} {sisa + 10} {s2}", f"{whole + 1} {s1} {sisa} {s2}"]
        import hashlib, random
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(jawaban))
        panduan = f"{n} {sat_asal} = {jawaban}. Jawaban: {jawaban}."
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Konversi: {n} {sat_asal} = ___ {s1} ___ {s2}",
                "pertanyaan": f"Berapa {n} {sat_asal} jika dinyatakan dalam {s1} dan {s2}?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    pil, jaw = make_pilihan_angka(hasil, seed, n_max=hasil * 2 + 10, n_min=max(1, hasil - 10))
    panduan = f"{n} {sat_asal} = {hasil} {sat_target}. Jawaban: {hasil}."
    return {"id": sid, "jenis": jenis, "no": no,
            "teks": f"{n} {sat_asal} = ___ {sat_target}",
            "pertanyaan": f"Berapa nilai {n} {sat_asal} jika dikonversi ke {sat_target}?",
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_clock_reading ──────────────────────────────────────────────────────────

def space_c_clock_reading(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "baca_jam")
    menit_pool = jp.get("menit_pool", [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55])
    jam_pool = jp.get("jam_pool", list(range(1, 13)))
    combos = []
    if sub == "baca_jam":
        for h in jam_pool:
            for m in menit_pool:
                combos.append((sub, h, m))
    elif sub == "selisih_waktu":
        for h1 in range(7, 13):
            for m1 in [0, 15, 30, 45]:
                for delta in [15, 30, 45, 60]:
                    h2 = h1 + (m1 + delta) // 60
                    m2 = (m1 + delta) % 60
                    if h2 <= 12:
                        combos.append((sub, h1, m1, h2, m2, delta))
    return combos[:200]


def build_c_clock_reading(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
    if sub == "baca_jam":
        _, h, m = combo
        jawaban = f"pukul {h:02d}.{m:02d}"
        opts = [jawaban, f"pukul {h:02d}.{(m + 5) % 60:02d}", f"pukul {h % 12 + 1:02d}.{m:02d}"]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(jawaban))
        panduan = (f"Tampilkan jam analog dengan jarum menunjuk pukul {h:02d}.{m:02d}. "
                   f"Tanya waktu yang ditunjukkan. Jawaban: {jawaban}.")
        return {"id": sid, "jenis": jenis, "no": no, "jam": h, "menit": m,
                "teks": "Lihat gambar jam analog.",
                "pertanyaan": "Pukul berapa waktu yang ditunjukkan jarum jam?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # selisih_waktu
        _, h1, m1, h2, m2, delta = combo
        jawaban = str(delta)
        pil, jaw = make_pilihan_angka(delta, seed, n_max=delta + 30, n_min=max(5, delta - 30))
        panduan = (f"Tampilkan dua jam analog: pukul {h1:02d}.{m1:02d} dan pukul {h2:02d}.{m2:02d}. "
                   f"Tanya selisih waktu. Jawaban: {delta} menit.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Jam 1: pukul {h1:02d}.{m1:02d}. Jam 2: pukul {h2:02d}.{m2:02d}.",
                "pertanyaan": "Berapa selisih waktu antara kedua jam tersebut (dalam menit)?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_duration_concept ───────────────────────────────────────────────────────

def space_c_duration_concept(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "identifikasi")
    v_min = jp.get("v_min", 1)
    v_max = jp.get("v_max", 1)
    combos = []
    if sub == "identifikasi":
        # 42 situasi unik — tanpa v agar _pasangkan paksa gunakan isi berbeda
        situasi = [
            ("Pukul berapa kamu tidur semalam?", "waktu_kejadian"),
            ("Berapa lama kamu tidur semalam?", "durasi"),
            ("Pukul berapa matahari terbit hari ini?", "waktu_kejadian"),
            ("Berapa lama perjalanan dari rumah ke sekolah?", "durasi"),
            ("Kapan ulang tahunmu?", "waktu_kejadian"),
            ("Berapa lama kamu mengerjakan PR?", "durasi"),
            ("Pukul berapa kamu berangkat ke sekolah?", "waktu_kejadian"),
            ("Berapa lama kamu bermain setelah pulang sekolah?", "durasi"),
            ("Kapan pertandingan sepak bola itu berlangsung?", "waktu_kejadian"),
            ("Berapa lama film itu berdurasi?", "durasi"),
            ("Pukul berapa ayah pulang dari kantor?", "waktu_kejadian"),
            ("Berapa lama ibu memasak nasi?", "durasi"),
            ("Kapan pelajaran matematika dimulai?", "waktu_kejadian"),
            ("Berapa lama kamu berolahraga hari ini?", "durasi"),
            ("Pukul berapa bus itu tiba di terminal?", "waktu_kejadian"),
            ("Berapa lama perjalanan dari Jakarta ke Bandung?", "durasi"),
            ("Kapan lomba lari itu diadakan?", "waktu_kejadian"),
            ("Berapa lama air itu mendidih?", "durasi"),
            ("Pukul berapa toko itu buka?", "waktu_kejadian"),
            ("Berapa lama kamu menunggu dokter?", "durasi"),
            ("Kapan musim hujan biasanya tiba?", "waktu_kejadian"),
            ("Berapa lama upacara bendera berlangsung?", "durasi"),
            ("Pukul berapa matahari terbenam?", "waktu_kejadian"),
            ("Berapa lama kamu membaca buku sebelum tidur?", "durasi"),
            ("Kapan ujian tengah semester dilaksanakan?", "waktu_kejadian"),
            ("Berapa lama waktu istirahat di sekolahmu?", "durasi"),
            ("Pukul berapa kelas dimulai di sekolahmu?", "waktu_kejadian"),
            ("Berapa lama kamu mandi setiap pagi?", "durasi"),
            ("Kapan pertunjukan seni sekolah diadakan?", "waktu_kejadian"),
            ("Berapa lama kamu berlatih musik hari ini?", "durasi"),
            ("Pukul berapa kereta itu berangkat?", "waktu_kejadian"),
            ("Berapa lama rapat itu berlangsung?", "durasi"),
            ("Kapan ulang tahun Indonesia?", "waktu_kejadian"),
            ("Berapa lama kamu menonton TV kemarin?", "durasi"),
            ("Pukul berapa kakak pulang dari kampus?", "waktu_kejadian"),
            ("Berapa lama kamu belajar sebelum ujian?", "durasi"),
            ("Kapan pelajaran olahraga dilaksanakan?", "waktu_kejadian"),
            ("Berapa lama air kolam renang dikuras?", "durasi"),
            ("Pukul berapa jadwal sholat Dzuhur hari ini?", "waktu_kejadian"),
            ("Berapa lama kamu menyelesaikan lukisan itu?", "durasi"),
            ("Kapan pasar malam itu diadakan?", "waktu_kejadian"),
            ("Berapa lama baterai HP kamu habis?", "durasi"),
        ]
        for q, jawaban in situasi:
            combos.append(("identifikasi", q, jawaban))
    elif sub == "hitung_durasi":
        for h_mulai in range(7, 13):
            for m_mulai in [0, 15, 30]:
                for durasi in [30, 45, 60, 90]:
                    total_m = h_mulai * 60 + m_mulai + durasi
                    h_selesai = total_m // 60
                    m_selesai = total_m % 60
                    if h_selesai <= 18:
                        combos.append(("hitung_durasi", h_mulai, m_mulai, h_selesai, m_selesai, durasi))
    return combos[:200]


def build_c_duration_concept(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
    if sub == "identifikasi":
        _, pertanyaan, jawaban_benar = combo[:3]
        opts = ["waktu_kejadian", "durasi"]
        rng.shuffle(opts)
        label_map = {"waktu_kejadian": "Waktu kejadian (kapan/pukul)", "durasi": "Durasi (berapa lama)"}
        pil = {"a": label_map[opts[0]], "b": label_map[opts[1]], "c": "Tidak keduanya"}
        jaw_str = label_map[jawaban_benar]
        jaw = "a" if pil["a"] == jaw_str else "b"
        panduan = (f"Pertanyaan: '{pertanyaan}'. "
                   f"Ini menanyakan {jawaban_benar.replace('_', ' ')}. Jawaban: {jaw_str}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": pertanyaan,
                "pertanyaan": "Apakah pertanyaan tersebut menanyakan waktu kejadian atau durasi?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # hitung_durasi
        _, h1, m1, h2, m2, durasi, *_ = combo
        pil, jaw = make_pilihan_angka(durasi, seed, n_max=durasi + 60, n_min=max(5, durasi - 60))
        panduan = (f"Kegiatan mulai pukul {h1:02d}.{m1:02d} dan selesai pukul {h2:02d}.{m2:02d}. "
                   f"Durasi = {durasi} menit. Jawaban: {durasi}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Kegiatan dimulai pukul {h1:02d}.{m1:02d} dan selesai pukul {h2:02d}.{m2:02d}.",
                "pertanyaan": "Berapa menit durasi kegiatan tersebut?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_duration_problems ──────────────────────────────────────────────────────

_AKTIVITAS_DUR = ["belajar", "olahraga", "membaca", "bermain", "memasak", "tidur siang"]
_TOKOH_DUR = ["Rafi", "Siti", "Budi", "Rina"]


def space_c_duration_problems(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "cari_durasi")
    combos = []
    if sub == "cari_durasi":
        for h1 in range(7, 14):
            for m1 in [0, 15, 30]:
                for durasi in [30, 45, 60, 90, 120]:
                    total_m = h1 * 60 + m1 + durasi
                    h2 = total_m // 60
                    m2 = total_m % 60
                    if h2 <= 18:
                        for tok in _TOKOH_DUR[:2]:
                            for akt in _AKTIVITAS_DUR[:2]:
                                combos.append((sub, tok, akt, h1, m1, h2, m2, durasi))
    elif sub == "cari_waktu_mulai":
        for h2 in range(10, 18):
            for m2 in [0, 30]:
                for durasi in [30, 45, 60, 90]:
                    total_m = h2 * 60 + m2 - durasi
                    h1 = total_m // 60
                    m1 = total_m % 60
                    if h1 >= 6:
                        for tok in _TOKOH_DUR[:2]:
                            combos.append((sub, tok, h1, m1, h2, m2, durasi))
    elif sub == "total_durasi":
        # 5×5×4 = 100 combos — cukup untuk 40 slot tanpa v
        for d1 in [30, 45, 60, 75, 90]:
            for d2 in [15, 20, 25, 30, 35]:
                total = d1 + d2
                for tok in _TOKOH_DUR:
                    combos.append((sub, tok, d1, d2, total))
    return combos[:200]


def build_c_duration_problems(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    if sub == "cari_durasi":
        _, tok, akt, h1, m1, h2, m2, durasi, *_ = combo
        teks = (f"{tok} {akt} mulai pukul {h1:02d}.{m1:02d} "
                f"dan selesai pukul {h2:02d}.{m2:02d}.")
        pil, jaw = make_pilihan_angka(durasi, seed, n_max=durasi + 60, n_min=max(5, durasi - 60))
        panduan = f"Durasi = {h2 * 60 + m2} - {h1 * 60 + m1} = {durasi} menit. Jawaban: {durasi}."
    elif sub == "cari_waktu_mulai":
        _, tok, h1, m1, h2, m2, durasi, *_ = combo
        jawaban_str = f"pukul {h1:02d}.{m1:02d}"
        teks = (f"{tok} selesai kegiatan pukul {h2:02d}.{m2:02d}. "
                f"Kegiatan berlangsung selama {durasi} menit.")
        opts = [jawaban_str, f"pukul {h1 - 1:02d}.{m1:02d}", f"pukul {h1:02d}.{(m1 + 15) % 60:02d}"]
        import hashlib, random
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(jawaban_str))
        panduan = f"Waktu mulai = {h2:02d}.{m2:02d} - {durasi} menit = {jawaban_str}. Jawaban: {jawaban_str}."
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": teks, "pertanyaan": "Pukul berapa kegiatan tersebut dimulai?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # total_durasi
        _, tok, d1, d2, total, *_ = combo
        teks = (f"{tok} {_AKTIVITAS_DUR[0]} selama {d1} menit, "
                f"lalu {_AKTIVITAS_DUR[1]} selama {d2} menit.")
        pil, jaw = make_pilihan_angka(total, seed, n_max=total + 60, n_min=max(5, total - 60))
        panduan = f"Total = {d1} + {d2} = {total} menit. Jawaban: {total}."
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": teks, "pertanyaan": "Berapa total menit kegiatan tersebut?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    return {"id": sid, "jenis": jenis, "no": no,
            "teks": teks, "pertanyaan": "Berapa menit durasinya?",
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_angle_concept ──────────────────────────────────────────────────────────

def space_c_angle_concept(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "identifikasi_besar")
    combos = []
    if sub == "identifikasi_besar":
        # pairs of angles with different leg lengths — which is bigger?
        for a1 in range(10, 180, 20):
            for a2 in range(10, 180, 20):
                if a1 != a2:
                    if a1 < a2:
                        combos.append(("identifikasi_besar", a1, a2, "a2"))
                    else:
                        combos.append(("identifikasi_besar", a1, a2, "a1"))
    elif sub == "perbandingan":
        for a1 in range(15, 170, 25):
            for a2 in range(15, 170, 25):
                if a1 != a2:
                    if a1 < a2:
                        combos.append(("perbandingan", a1, a2, "<"))
                    else:
                        combos.append(("perbandingan", a1, a2, ">"))
    return combos[:200]


def build_c_angle_concept(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
    if sub == "identifikasi_besar":
        _, a1, a2, lebih_besar = combo
        jawaban = f"Sudut {a1}°" if lebih_besar == "a1" else f"Sudut {a2}°"
        opts = [f"Sudut {a1}°", f"Sudut {a2}°", "Sama besar"]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(jawaban))
        panduan = (f"Tampilkan dua sudut: {a1}° dan {a2}° dengan kaki yang berbeda panjang. "
                   f"Sudut yang lebih besar adalah {jawaban}. Jawaban: {jawaban}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Sudut A = {a1}°, Sudut B = {a2}° (panjang kaki berbeda).",
                "pertanyaan": "Sudut manakah yang lebih besar?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # perbandingan
        _, a1, a2, simbol = combo
        opts = ["<", ">", "="]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(simbol))
        panduan = (f"Tampilkan dua sudut: {a1}° dan {a2}°. "
                   f"Jawaban: {a1}° {simbol} {a2}°.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Sudut A = {a1}°, Sudut B = {a2}°.",
                "pertanyaan": "Pilih simbol perbandingan yang tepat: <, >, atau =.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_angle_types ────────────────────────────────────────────────────────────

_JENIS_SUDUT = {
    "lancip": (1, 89),
    "siku-siku": (90, 90),
    "tumpul": (91, 179),
    "lurus": (180, 180),
}


def space_c_angle_types(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "identifikasi")
    combos = []
    if sub == "identifikasi":
        # 45 lancip + 1 siku + 45 tumpul + 1 lurus = 92 combos — cukup untuk 2 ind × 40
        sudut_list = []
        for a in range(1, 90, 2):    # 1,3,5,...89 → 45 lancip
            sudut_list.append((a, "lancip"))
        sudut_list.append((90, "siku-siku"))
        for a in range(91, 180, 2):  # 91,93,...179 → 45 tumpul
            sudut_list.append((a, "tumpul"))
        sudut_list.append((180, "lurus"))
        for a, jenis_sudut in sudut_list:
            combos.append(("identifikasi", a, jenis_sudut))
    elif sub == "tunjuk_jenis":
        for jenis in ["lancip", "siku-siku", "tumpul", "lurus"]:
            batas = _JENIS_SUDUT[jenis]
            if batas[0] == batas[1]:
                combos.append(("tunjuk_jenis", jenis, batas[0]))
            else:
                step = max(1, (batas[1] - batas[0]) // 10)
                for a in range(batas[0], batas[1] + 1, step):
                    combos.append(("tunjuk_jenis", jenis, a))
    return combos[:200]


def build_c_angle_types(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
    if sub == "identifikasi":
        _, a, jenis_sudut = combo[:3]
        opts = list(_JENIS_SUDUT.keys())
        rng.shuffle(opts)
        pil = {chr(97 + i): opts[i] for i in range(min(4, len(opts)))}
        jaw = chr(97 + opts.index(jenis_sudut))
        panduan = (f"Tampilkan sudut {a}°. "
                   f"Jenis sudut tersebut adalah {jenis_sudut}. Jawaban: {jenis_sudut}.")
        return {"id": sid, "jenis": jenis, "no": no, "besar_sudut": a,
                "teks": f"Besar sudut: {a}°",
                "pertanyaan": "Termasuk jenis sudut apakah sudut tersebut?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # tunjuk_jenis
        _, jenis_target, a, *_ = combo
        rubrik = [f"Anak menandai atau menunjukkan sudut {jenis_target} ({a}°) dengan benar.",
                  f"Anak memahami bahwa sudut {jenis_target} memiliki besar antara "
                  f"{_JENIS_SUDUT[jenis_target][0]}° dan {_JENIS_SUDUT[jenis_target][1]}°."]
        panduan = (f"Tampilkan beberapa sudut berbeda jenis. "
                   f"Minta anak menunjukkan sudut {jenis_target}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": "Perhatikan gambar yang memuat beberapa sudut berbeda.",
                "pertanyaan": f"Tunjukkan atau tandai sudut {jenis_target} pada gambar tersebut.",
                "jawaban": f"sudut {jenis_target}", "panduan": panduan, "rubrik": rubrik}


# ── c_measure_angles ─────────────────────────────────────────────────────────

def space_c_measure_angles(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "baca_busur")
    # range(3,181,3) = 60 combos — cukup untuk 40 slot tanpa v
    sudut_pool = jp.get("sudut_pool", list(range(3, 181, 3)))
    combos = [(sub, a) for a in sudut_pool]
    return combos[:200]


def build_c_measure_angles(ind_id, jenis, no, combo):
    sub, a, *_ = combo
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{sub}:{a}"
    if sub == "baca_busur":
        pil, jaw = make_pilihan_angka(a, seed, n_max=a + 20, n_min=max(5, a - 20))
        panduan = (f"Tampilkan busur derajat yang sudah diposisikan pada sudut {a}°. "
                   f"Tanya besar sudut. Jawaban: {a}°.")
        return {"id": sid, "jenis": jenis, "no": no, "besar_sudut": a,
                "teks": f"Lihat gambar busur derajat yang diposisikan pada sudut.",
                "pertanyaan": "Berapa besar sudut yang diukur (dalam derajat)?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # posisi_busur
        # Which positioning is correct?
        rubrik = [f"Anak memilih posisi busur yang benar: titik pusat di titik sudut.",
                  "Anak memastikan satu kaki sudut berimpit dengan garis 0°.",
                  f"Anak membaca skala yang sesuai: {a}°."]
        panduan = (f"Tampilkan beberapa pilihan posisi busur derajat pada sudut {a}°. "
                   f"Jawaban: posisi yang titik pusatnya tepat di titik sudut dan "
                   f"satu kaki berimpit garis 0. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no, "besar_sudut": a,
                "teks": f"Sudut yang akan diukur besarnya {a}°.",
                "pertanyaan": "Pilih posisi busur derajat yang benar untuk mengukur sudut tersebut.",
                "jawaban": f"posisi benar: titik pusat di titik sudut, kaki berimpit 0°",
                "panduan": panduan, "rubrik": rubrik}


# ── c_unknown_angles ─────────────────────────────────────────────────────────

def space_c_unknown_angles(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "segitiga")
    combos = []
    if sub == "segitiga":
        # range(20,100,10) × range(20,100,10) ≈ 63 combos
        for a1 in range(20, 100, 10):
            for a2 in range(20, 100, 10):
                a3 = 180 - a1 - a2
                if 10 <= a3 <= 160:
                    combos.append(("segitiga", a1, a2, a3))
    elif sub == "segiempat":
        for a1 in range(60, 150, 15):
            for a2 in range(60, 150, 15):
                for a3 in range(60, 150, 15):
                    a4 = 360 - a1 - a2 - a3
                    if 30 <= a4 <= 170:
                        combos.append(("segiempat", a1, a2, a3, a4))
    elif sub == "sudut_berpelurus":
        # range(3,180,3) = 59 combos
        for a1 in range(3, 180, 3):
            a2 = 180 - a1
            combos.append(("sudut_berpelurus", a1, a2))
    return combos[:200]


def build_c_unknown_angles(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    if sub == "segitiga":
        _, a1, a2, a3, *_ = combo
        pil, jaw = make_pilihan_angka(a3, seed, n_max=a3 + 30, n_min=max(5, a3 - 30))
        panduan = (f"Tampilkan segitiga dengan sudut {a1}° dan {a2}°. "
                   f"Sudut ketiga = 180 - {a1} - {a2} = {a3}°. Jawaban: {a3}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Segitiga dengan dua sudut diketahui: {a1}° dan {a2}°.",
                "pertanyaan": "Berapa besar sudut ketiga?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    elif sub == "segiempat":
        _, a1, a2, a3, a4, *_ = combo
        pil, jaw = make_pilihan_angka(a4, seed, n_max=a4 + 40, n_min=max(5, a4 - 40))
        panduan = (f"Tampilkan segiempat dengan sudut {a1}°, {a2}°, {a3}°. "
                   f"Sudut keempat = 360 - {a1} - {a2} - {a3} = {a4}°. Jawaban: {a4}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Segiempat dengan tiga sudut: {a1}°, {a2}°, {a3}°.",
                "pertanyaan": "Berapa besar sudut keempat?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # sudut_berpelurus
        _, a1, a2, *_ = combo
        pil, jaw = make_pilihan_angka(a2, seed, n_max=a2 + 20, n_min=max(5, a2 - 20))
        panduan = (f"Tampilkan sudut berpelurus: satu sudut {a1}°. "
                   f"Sudut berpelurus = 180 - {a1} = {a2}°. Jawaban: {a2}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Dua sudut berpelurus. Sudut pertama: {a1}°.",
                "pertanyaan": "Berapa besar sudut yang belum diketahui?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_angle_draw ─────────────────────────────────────────────────────────────

_DRAW_TEMPLATES = [
    ("Gambarlah sebuah sudut {j}.", "Gambar sudut {j} dengan titik sudut jelas."),
    ("Buatlah gambar sudut yang termasuk sudut {j}.", "Pastikan besar sudut {j} dalam rentang yang benar."),
    ("Lukislah sudut {j} menggunakan penggaris.", "Gunakan penggaris untuk menggambar sudut {j}."),
    ("Gambarlah contoh sudut {j}.", "Contoh sudut {j} dengan kaki sudut jelas."),
    ("Buatlah satu gambar sudut yang berjenis {j}.", "Sudut {j} harus memiliki dua kaki yang bertemu."),
    ("Gambarlah sudut {j} dengan busur derajat.", "Gunakan busur derajat untuk akurasi sudut {j}."),
    ("Lukislah sebuah sudut yang termasuk {j}.", "Sudut harus masuk kategori {j} dengan benar."),
    ("Gambarlah sudut yang jenisnya adalah {j}.", "Periksa apakah sudut masuk kategori {j}."),
    ("Buatlah gambar yang menunjukkan sudut {j}.", "Gambar harus menunjukkan sudut {j} yang jelas."),
    ("Gambarlah sudut {j} pada kertas.", "Pastikan sudut {j} terlihat dengan jelas di kertas."),
]


def space_c_angle_draw(ind_id, ind_cfg, jp):
    jenis_pool = jp.get("jenis_pool", ["lancip", "siku-siku", "tumpul", "lurus"])
    # 4 jenis × 10 template = 40 combos unik — tanpa v
    combos = []
    for j in jenis_pool:
        for tidx in range(len(_DRAW_TEMPLATES)):
            combos.append(("draw", j, tidx))
    return combos[:200]


def build_c_angle_draw(ind_id, jenis, no, combo):
    _, jenis_target, tidx = combo[:3]
    sid = soal_id(ind_id, jenis, no)
    tpl_tanya, tpl_panduan = _DRAW_TEMPLATES[tidx % len(_DRAW_TEMPLATES)]
    pertanyaan = tpl_tanya.format(j=jenis_target)
    panduan_txt = tpl_panduan.format(j=jenis_target)
    rubrik = [f"Anak menggambar sudut {jenis_target}: dua sinar garis bertemu "
              f"di satu titik dengan bukaan {jenis_target}.",
              f"Besar sudut yang digambar masuk kategori {jenis_target}: "
              f"{_JENIS_SUDUT[jenis_target][0]}°–{_JENIS_SUDUT[jenis_target][1]}°.",
              f"Titik pertemuan kedua sinar pada sudut {jenis_target} itu "
              f"terlihat jelas."]
    panduan = (f"Minta anak menggambar sudut {jenis_target}. "
               f"{panduan_txt} Nilai sesuai rubrik.")
    return {"id": sid, "jenis": jenis, "no": no,
            "teks": f"Jenis sudut yang diminta: {jenis_target}.",
            "pertanyaan": pertanyaan,
            "jawaban": f"gambar sudut {jenis_target}", "panduan": panduan, "rubrik": rubrik}


# ── c_compose_decompose_3d ───────────────────────────────────────────────────

_BANGUN_3D = {
    "kubus": {"rusuk": 12, "titik_sudut": 8, "sisi": 6, "sama_panjang": True},
    "balok": {"rusuk": 12, "titik_sudut": 8, "sisi": 6, "sama_panjang": False},
}
_JARING_KUBUS = ["T-shape", "L-shape", "Z-shape", "plus-shape", "line-shape", "cross-shape"]


def space_c_compose_decompose_3d(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "jaring_identifikasi")
    v_min = jp.get("v_min", 1)
    v_max = jp.get("v_max", 1)
    combos = []
    if sub == "jaring_identifikasi":
        # 6 valid × 4 template + 6 bukan × 4 template = 48 combo unik; hapus v
        _bukan_ji = ["bukan_jaring_1","bukan_jaring_2","bukan_jaring_3",
                     "bukan_jaring_4","bukan_jaring_5","bukan_jaring_6"]
        for valid in _JARING_KUBUS:
            for tidx in range(4):
                combos.append(("jaring_identifikasi", "kubus", valid, True, tidx))
        for bukan in _bukan_ji:
            for tidx in range(4):
                combos.append(("jaring_identifikasi", "kubus", bukan, False, tidx))
    elif sub == "jaring_gambar":
        # 5 bangun × 8 template = 40 combo unik; v_min/v_max diabaikan
        _bangun_jg = ["kubus", "balok", "limas", "prisma segitiga", "tabung"]
        for b in _bangun_jg:
            for tidx in range(8):
                combos.append(("jaring_gambar", b, tidx))
    elif sub == "sifat_bangun":
        # _BANGUN_RUANG_C (5 bangun) × 3 prop × 3 template = 45 combo unik
        for b, props in _BANGUN_RUANG_C.items():
            for prop_name in ["sisi", "rusuk", "titik_sudut"]:
                for tidx in range(3):
                    combos.append(("sifat_bangun", b, prop_name, props[prop_name], tidx))
    elif sub == "konstruksi":
        _bukan = ["bukan_jaring_A", "bukan_jaring_B", "bukan_jaring_C",
                  "bukan_jaring_D", "bukan_jaring_E", "bukan_jaring_F"]
        # 12 jaring × 4 template = 48 combo unik; v_min/v_max diabaikan
        all_jaring = [(j, True) for j in _JARING_KUBUS] + [(b, False) for b in _bukan]
        for jaring, is_valid in all_jaring:
            for tidx in range(4):
                combos.append(("konstruksi", "kubus", jaring, is_valid, tidx))
    return combos[:200]


def build_c_compose_decompose_3d(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
    if sub == "jaring_identifikasi":
        # combo: (sub, bangun, bentuk, is_valid, tidx)
        _, bangun, bentuk, is_valid, tidx = combo[:5]
        jawaban = "Ya" if is_valid else "Tidak"
        opts = ["Ya", "Tidak", "Tidak dapat ditentukan"]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(jawaban))
        _q_tpl = [
            f"Apakah jaring-jaring tersebut dapat membentuk {bangun}?",
            f"Dapatkah jaring-jaring ini dilipat menjadi {bangun}?",
            f"Apakah bentuk yang terbentuk dari jaring ini adalah {bangun}?",
            f"Jika dilipat, apakah jaring ini membentuk {bangun}?",
        ]
        pertanyaan = _q_tpl[tidx % 4]
        panduan = (f"Tampilkan jaring-jaring {bentuk}. "
                   f"Ini {'merupakan' if is_valid else 'bukan'} jaring-jaring {bangun}. "
                   f"Jawaban: {jawaban}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Jaring-jaring ditampilkan ({bentuk}).",
                "pertanyaan": pertanyaan,
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    elif sub == "jaring_gambar":
        # combo: (sub, bangun, tidx)
        _, bangun, tidx = combo[:3]
        _q_jg = [
            f"Gambarlah jaring-jaring dari {bangun} tersebut.",
            f"Buatlah sketsa jaring-jaring {bangun}.",
            f"Gambarkan salah satu jaring-jaring yang bisa membentuk {bangun}.",
            f"Lukis jaring-jaring {bangun} pada kertas petak.",
            f"Tunjukkan jaring-jaring yang sesuai untuk {bangun}.",
            f"Rancang jaring-jaring {bangun} dengan semua sisinya.",
            f"Gambarkan pola lipatan untuk membentuk {bangun}.",
            f"Buatlah jaring-jaring yang dapat dilipat menjadi {bangun}.",
        ]
        pertanyaan = _q_jg[tidx % 8]
        # Rubrik generik agar tidak bergantung hanya pada kubus/balok
        _sisi_map = {"kubus": "6 sisi berukuran sama", "balok": "6 sisi (3 pasang ukuran berbeda)",
                     "limas": "5 sisi (1 alas + 4 segitiga)", "prisma segitiga": "5 sisi (2 segitiga + 3 persegi panjang)",
                     "tabung": "3 bagian (2 lingkaran + 1 persegi panjang melengkung)"}
        rubrik = [f"Anak menggambar jaring-jaring {bangun} yang terdiri dari sisi-sisi yang benar.",
                  f"Jaring-jaring menunjukkan {_sisi_map.get(bangun, 'semua sisi yang tepat')}.",
                  f"Jaring-jaring yang digambar anak dapat dilipat kembali menjadi "
                  f"{bangun}, tanpa sisi bertumpuk atau bagian kosong."]
        panduan = (f"Tampilkan gambar {bangun}. "
                   f"Minta anak menggambar jaring-jaringnya ({pertanyaan}). Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Gambar {bangun} ditampilkan.",
                "pertanyaan": pertanyaan,
                "jawaban": f"jaring-jaring {bangun}", "panduan": panduan, "rubrik": rubrik}
    elif sub == "sifat_bangun":
        # combo: (sub, bangun, prop, nilai, tidx)
        _, bangun, prop, nilai, tidx = combo[:5]
        pil, jaw = make_pilihan_angka(nilai, seed, n_max=nilai + 6, n_min=max(0, nilai - 6))
        _q_tpl = [
            f"Berapa banyak {prop} dari {bangun} tersebut?",
            f"Hitunglah jumlah {prop} pada bangun {bangun}.",
            f"Ada berapa {prop} pada bangun ruang {bangun}?",
        ]
        pertanyaan = _q_tpl[tidx % 3]
        panduan = (f"Tampilkan gambar {bangun}. "
                   f"Tanya jumlah {prop}. Jawaban: {nilai}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Gambar {bangun}.",
                "pertanyaan": pertanyaan,
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # konstruksi — combo: (sub, bangun, jaring, is_valid, tidx)
        _, bangun, jaring, is_valid, tidx = combo[:5]
        jawaban = "Ya" if is_valid else "Tidak"
        opts = ["Ya", "Tidak", "Tidak dapat ditentukan"]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(jawaban))
        _q_tpl = [
            f"Apakah jaring-jaring ini dapat membentuk {bangun}?",
            f"Dapatkah jaring-jaring ini dilipat menjadi {bangun}?",
            f"Apakah bentuk yang terbentuk dari jaring ini adalah {bangun}?",
            f"Jika dilipat, apakah jaring ini membentuk {bangun}?",
        ]
        pertanyaan = _q_tpl[tidx % 4]
        panduan = (f"Tampilkan jaring-jaring {jaring}. "
                   f"Ini {'merupakan' if is_valid else 'bukan'} jaring-jaring {bangun}. "
                   f"Jawaban: {jawaban}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Jaring-jaring {jaring} ditampilkan.",
                "pertanyaan": pertanyaan,
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_shape_characteristics ──────────────────────────────────────────────────

_BANGUN_DATAR_C = {
    "segitiga": {"sisi": 3, "sudut": 3, "simetri": 1},
    "persegi": {"sisi": 4, "sudut": 4, "simetri": 4},
    "persegi_panjang": {"sisi": 4, "sudut": 4, "simetri": 2},
    "segi_lima": {"sisi": 5, "sudut": 5, "simetri": 1},
    "segi_enam": {"sisi": 6, "sudut": 6, "simetri": 6},
    "segi_tujuh": {"sisi": 7, "sudut": 7, "simetri": 1},
    "segi_delapan": {"sisi": 8, "sudut": 8, "simetri": 8},
    "trapesium": {"sisi": 4, "sudut": 4, "simetri": 1},
    "jajargenjang": {"sisi": 4, "sudut": 4, "simetri": 0},
    "belah_ketupat": {"sisi": 4, "sudut": 4, "simetri": 2},
}
_BANGUN_RUANG_C = {
    "kubus": {"sisi": 6, "rusuk": 12, "titik_sudut": 8},
    "balok": {"sisi": 6, "rusuk": 12, "titik_sudut": 8},
    "tabung": {"sisi": 3, "rusuk": 2, "titik_sudut": 0},
    "kerucut": {"sisi": 2, "rusuk": 1, "titik_sudut": 1},
    "bola": {"sisi": 1, "rusuk": 0, "titik_sudut": 0},
    "limas persegi": {"sisi": 5, "rusuk": 8, "titik_sudut": 5},
    "prisma segitiga": {"sisi": 5, "rusuk": 9, "titik_sudut": 6},
}


def space_c_shape_characteristics(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "bandingkan_datar")
    v_min = jp.get("v_min", 1)
    v_max = jp.get("v_max", 1)
    combos = []
    if sub == "bandingkan_datar":
        # C(10,2)×2 = 90 combo unik — cukup untuk 40 slot tanpa v
        shapes = list(_BANGUN_DATAR_C.keys())
        for i, s1 in enumerate(shapes):
            for s2 in shapes[i + 1:]:
                for prop in ["sisi", "sudut"]:
                    v1 = _BANGUN_DATAR_C[s1][prop]
                    v2 = _BANGUN_DATAR_C[s2][prop]
                    combos.append(("bandingkan_datar", s1, s2, prop, v1, v2))
    elif sub == "bandingkan_ruang":
        # C(7,2)×3 = 63 combo unik — cukup untuk 40 slot tanpa v
        shapes = list(_BANGUN_RUANG_C.keys())
        for i, s1 in enumerate(shapes):
            for s2 in shapes[i + 1:]:
                for prop in ["sisi", "rusuk", "titik_sudut"]:
                    v1 = _BANGUN_RUANG_C[s1][prop]
                    v2 = _BANGUN_RUANG_C[s2][prop]
                    combos.append(("bandingkan_ruang", s1, s2, prop, v1, v2))
    return combos[:200]


def build_c_shape_characteristics(ind_id, jenis, no, combo):
    sub, s1, s2, prop, v1, v2 = combo[:6]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    if v1 > v2:
        jawaban = s1
    elif v2 > v1:
        jawaban = s2
    else:
        jawaban = "sama"
    opts = [s1, s2, "sama"]
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
    rng.shuffle(opts)
    pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
    jaw = chr(97 + opts.index(jawaban))
    panduan = (f"Tampilkan {s1} ({v1} {prop}) dan {s2} ({v2} {prop}). "
               f"Yang memiliki lebih banyak {prop}: {jawaban}. Jawaban: {jawaban}.")
    return {"id": sid, "jenis": jenis, "no": no,
            "teks": f"Bandingkan {s1} dan {s2}.",
            "pertanyaan": f"Bangun mana yang memiliki lebih banyak {prop}?",
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_spatial_views ──────────────────────────────────────────────────────────

def space_c_spatial_views(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "identifikasi_tampak")
    views = jp.get("views", ["depan", "atas", "samping"])
    if sub == 'identifikasi_tampak':
        from spatial_views import ruang_tampak
        return ruang_tampak(views)
    # Default benda_pool diperluas agar 14 benda × 3 views = 42 combo unik
    _default_benda = [
        "kubus satuan", "balok", "menara kubus",
        "piramid", "silinder", "kerucut",
        "balok panjang", "kubus besar", "menara balok",
        "limas persegi", "prisma segitiga", "bola besar",
        "kotak kecil", "tumpukan kubus",
    ]
    benda_pool = jp.get("benda_pool", _default_benda)
    combos = []
    if sub in ("identifikasi_tampak", "gambar_tampak"):
        # Tidak pakai v — deduplication berdasarkan konten (benda, view) saja
        for benda in benda_pool:
            for view in views:
                combos.append((sub, benda, view))
    return combos[:200]


def build_c_spatial_views(ind_id, jenis, no, combo):
    sub, benda, view = combo[:3]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    if sub == "identifikasi_tampak":
        from spatial_views import bidang_target, panel_untuk, teks_panel
        p, l, t = benda  # Combo baru membawa ukuran, bukan nama benda simetris.
        soal = {"id": sid, "jenis": jenis, "no": no,
                "panjang_kubus": p, "lebar_kubus": l, "tinggi_kubus": t,
                "arah_tampak": view, "panel_tampak": panel_untuk(p, l, t, seed),
                "teks": "Amati susunan kubus satuan dengan panah Depan dan Samping, serta panel A, B, dan C.",
                "pertanyaan": f"Panel mana menunjukkan tampak {view} susunan kubus tersebut? Jelaskan dasar jawabanmu."}
        target = bidang_target(soal)
        panel = next(o for o in soal['panel_tampak']
                     if (o['mendatar'], o['tegak']) == target)
        soal['pilihan'] = {o['label'].lower(): teks_panel(o) for o in soal['panel_tampak']}
        soal['jawaban'] = panel['label'].lower()
        soal['panduan'] = f"Cocokkan tampak {view} dengan {teks_panel(panel)}."
        return soal
    else:  # gambar_tampak
        rubrik = [f"Anak menggambar tampak {view} dari {benda} dengan benar.",
                  f"Bentuk dan perbandingan ukuran pada gambar anak sesuai dengan "
                  f"{benda} yang ditampilkan.",
                  f"Garis tepi tampak {view} digambar tegas, bukan samar."]
        panduan = (f"Tampilkan gambar 3D {benda}. "
                   f"Minta anak menggambar tampak {view}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "benda": benda, "tampak": view,
                "teks": f"Gambar 3D {benda} ditampilkan.",
                "pertanyaan": f"Gambarlah tampak {view} dari {benda} tersebut.",
                "jawaban": f"gambar tampak {view}", "panduan": panduan, "rubrik": rubrik}


# ── c_grid_map ───────────────────────────────────────────────────────────────

def space_c_grid_map(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "cari_tempat")
    baris_pool = jp.get("baris_pool", list("ABCDE"))
    kolom_pool = jp.get("kolom_pool", list(range(1, 6)))
    tempat_pool = jp.get("tempat_pool", ["sekolah", "pasar", "masjid", "rumah sakit", "taman"])
    combos = []
    if sub == "cari_tempat":
        for b in baris_pool:
            for k in kolom_pool:
                for t in tempat_pool[:2]:
                    combos.append(("cari_tempat", f"({b},{k})", t, f"{b}{k}"))
    elif sub == "cari_koordinat":
        for b in baris_pool:
            for k in kolom_pool:
                for t in tempat_pool[:2]:
                    combos.append(("cari_koordinat", t, b, k, f"({b},{k})"))
    return combos[:200]


def _data_peta_t10(tempat, kolom, baris):
    """Posisi bersumber dari combo, bukan ditebak dari teks atau kunci."""
    if kolom not in 'ABCDE' or baris not in range(1, 6):
        raise ValueError(f'Peta T10 di luar grid 5x5: {kolom}, {baris}')
    indeks = (baris - 1) * 5 + 'ABCDE'.index(kolom)
    objek = [{'tempat': tempat, 'kolom': kolom, 'baris': baris}]
    nama_lain = [n for n in ('taman', 'perpustakaan', 'kantor pos') if n != tempat]
    for nama, offset in zip(nama_lain, (7, 13)):
        posisi = (indeks + offset) % 25
        objek.append({'tempat': nama, 'kolom': 'ABCDE'[posisi % 5],
                      'baris': posisi // 5 + 1})
    return {'tempat_peta': tempat, 'kolom_peta': kolom,
            'baris_peta': baris, 'objek_peta': objek}


def build_c_grid_map(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
    if sub == "cari_tempat":
        _, koordinat, tempat, label = combo
        kolom, baris = koordinat.strip('()').split(',')
        data_peta = _data_peta_t10(tempat, kolom, int(baris))
        opts = [tempat, "lapangan", "masjid"]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(tempat))
        panduan = (f"Tampilkan peta berpetak dengan {tempat} di koordinat {koordinat}. "
                   f"Jawaban: {tempat}.")
        return {"id": sid, "jenis": jenis, "no": no,
                **data_peta,
                "teks": f"Peta berpetak ditampilkan. Koordinat: {koordinat}.",
                "pertanyaan": f"Tempat apa yang berada di koordinat {koordinat}?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # cari_koordinat
        _, tempat, baris, kolom, koordinat = combo
        # Nama variabel combo lama terbalik: huruf adalah kolom mendatar.
        data_peta = _data_peta_t10(tempat, baris, kolom)
        opts = [koordinat, f"({baris},{kolom + 1})", f"({chr(ord(baris) + 1)},{kolom})"]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(koordinat))
        panduan = (f"Tampilkan peta berpetak dengan {tempat} di baris {baris} kolom {kolom}. "
                   f"Koordinat: {koordinat}. Jawaban: {koordinat}.")
        return {"id": sid, "jenis": jenis, "no": no,
                **data_peta,
                "teks": f"Peta berpetak dengan {tempat} ditampilkan.",
                "pertanyaan": f"Apa koordinat dari {tempat} pada peta tersebut?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_data_analysis ──────────────────────────────────────────────────────────

_KATEGORI_DATA = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat"]
_BENDA_DATA = ["buku", "pensil", "pulpen", "penghapus", "penggaris"]


def space_c_data_analysis(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "urutkan")
    n_kategori = jp.get("n_kategori", 4)
    nilai_pool = jp.get("nilai_pool", list(range(5, 50, 5)))
    import itertools, random
    combos = []
    rng = random.Random(55)
    if sub in ("urutkan", "bandingkan", "rerata"):
        for _ in range(50):
            vals = tuple(rng.sample(nilai_pool, n_kategori))
            kombat = rng.sample(_KATEGORI_DATA, n_kategori)
            if sub == "urutkan":
                sorted_v = sorted(zip(kombat, vals), key=lambda x: x[1])
                jawaban = ", ".join(f"{k}" for k, v in sorted_v)
                combos.append(("urutkan", tuple(kombat), vals, jawaban))
            elif sub == "bandingkan":
                max_v = max(vals)
                max_k = kombat[vals.index(max_v)]
                combos.append(("bandingkan", tuple(kombat), vals, max_k, max_v))
            elif sub == "rerata":
                total = sum(vals)
                rerata = total // n_kategori
                combos.append(("rerata", tuple(kombat), vals, rerata))
    return combos[:200]


def build_c_data_analysis(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    if sub == "urutkan":
        _, kats, vals, jawaban = combo
        data_str = ", ".join(f"{k}: {v}" for k, v in zip(kats, vals))
        rubrik = [f"Anak mengurutkan data dari yang terkecil: {jawaban}.",
                  "Anak membaca nilai dengan benar dari diagram/tabel."]
        panduan = (f"Tampilkan data: {data_str}. "
                   f"Minta anak mengurutkan dari terkecil. Jawaban: {jawaban}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Data: {data_str}",
                "pertanyaan": "Urutkan kategori dari data terkecil ke terbesar.",
                "jawaban": jawaban, "panduan": panduan, "rubrik": rubrik}
    elif sub == "bandingkan":
        _, kats, vals, max_k, max_v = combo
        data_str = ", ".join(f"{k}: {v}" for k, v in zip(kats, vals))
        opts = list(kats[:3])
        import hashlib, random
        rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
        if max_k not in opts:
            opts[0] = max_k
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(max_k))
        panduan = (f"Data: {data_str}. Nilai terbesar ada di {max_k} = {max_v}. Jawaban: {max_k}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Data: {data_str}",
                "pertanyaan": "Kategori mana yang memiliki nilai terbesar?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # rerata
        _, kats, vals, rerata = combo
        data_str = ", ".join(f"{k}: {v}" for k, v in zip(kats, vals))
        pil, jaw = make_pilihan_angka(rerata, seed, n_max=max(vals) + 10, n_min=min(vals) - 5)
        panduan = (f"Data: {data_str}. Total = {sum(vals)}, n = {len(vals)}, "
                   f"rerata = {sum(vals) // len(vals)}. Jawaban: {rerata}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Data: {data_str}",
                "pertanyaan": "Berapa rata-rata nilai data tersebut?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_data_construct ─────────────────────────────────────────────────────────

def space_c_data_construct(ind_id, ind_cfg, jp):
    n_kategori = jp.get("n_kategori", 4)
    import random
    rng = random.Random(66)
    nilai_pool = list(range(10, 100, 10))
    combos = []
    for _ in range(100):
        vals = tuple(rng.sample(nilai_pool, n_kategori))
        kats = tuple(rng.sample(_KATEGORI_DATA, n_kategori))
        combos.append(("analisis", kats, vals))
    return combos[:200]


def build_c_data_construct(ind_id, jenis, no, combo):
    _, kats, vals = combo
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    max_v = max(vals)
    min_v = min(vals)
    max_k = kats[list(vals).index(max_v)]
    selisih = max_v - min_v
    rubrik = [f"Anak mengidentifikasi kategori terbesar: {max_k} = {max_v}.",
              f"Anak menghitung selisih terbesar dan terkecil: {max_v} - {min_v} = {selisih}.",
              f"Kesimpulan anak sesuai data: {max_k} tertinggi dengan {max_v}, "
              f"dan selisihnya {selisih}."]
    data_str = "; ".join(f"{k}: {v}" for k, v in zip(kats, vals))
    panduan = (f"Tampilkan data/diagram: {data_str}. "
               f"Minta anak menganalisis dan menarik kesimpulan. Nilai sesuai rubrik.")
    return {"id": sid, "jenis": jenis, "no": no,
            "teks": f"Data: {data_str}",
            "pertanyaan": "Analisis data tersebut dan tuliskan satu informasi penting yang kamu temukan.",
            "jawaban": f"{max_k} memiliki nilai terbesar ({max_v})", "panduan": panduan, "rubrik": rubrik}


# ── c_probability_scale ──────────────────────────────────────────────────────

_SKALA_KEMUNGKINAN = ["tidak mungkin", "kecil kemungkinannya", "mungkin",
                       "besar kemungkinannya", "pasti"]
_KEJADIAN_PROB = [
    ("melempar koin dan mendapat angka", "mungkin"),
    ("matahari terbit besok pagi", "pasti"),
    ("melempar dadu dan mendapat angka 7", "tidak mungkin"),
    ("mengambil bola merah dari kantong berisi 9 merah dan 1 biru", "besar kemungkinannya"),
    ("mengambil bola biru dari kantong berisi 9 merah dan 1 biru", "kecil kemungkinannya"),
    ("bulan bersinar di siang hari", "kecil kemungkinannya"),
    ("melempar dadu dan mendapat bilangan genap", "mungkin"),
    ("mengambil bola putih dari kantong yang semuanya merah", "tidak mungkin"),
    ("mendapat nilai sempurna setelah belajar keras", "besar kemungkinannya"),
    ("matahari tidak terbit esok hari", "tidak mungkin"),
    ("melempar dadu dan mendapat bilangan lebih dari 4", "mungkin"),
    ("mengambil bola hijau dari kantong berisi 1 hijau dan 9 merah", "kecil kemungkinannya"),
    ("air mengalir ke atas tanpa bantuan", "tidak mungkin"),
    ("melempar koin dua kali dan dua-duanya gambar", "mungkin"),
    ("mendapat hadiah ulang tahun saat hari ulang tahun", "besar kemungkinannya"),
    ("melempar dadu dan mendapat angka prima", "mungkin"),
    ("mengambil bola kuning dari kantong berisi bola kuning semua", "pasti"),
    ("hujan turun saat awan gelap tebal", "besar kemungkinannya"),
    ("melempar dadu tiga kali dan semuanya angka 6", "kecil kemungkinannya"),
    ("matahari terbenam di barat hari ini", "pasti"),
    ("mengambil bola merah dari kantong berisi bola biru semua", "tidak mungkin"),
    ("melempar koin dan mendapat gambar", "mungkin"),
    ("menemukan berlian di halaman rumah", "kecil kemungkinannya"),
    ("melempar dadu dan mendapat bilangan kurang dari 7", "pasti"),
    ("sekolah libur di hari Minggu", "pasti"),
    ("melempar dadu dan mendapat angka 1 atau 2", "mungkin"),
    ("mengambil bola biru dari kantong berisi 5 biru dan 5 merah", "mungkin"),
    ("mendapat nilai 100 tanpa mengerjakan soal", "tidak mungkin"),
    ("melempar koin sepuluh kali dan semuanya angka", "kecil kemungkinannya"),
    ("es mencair di bawah sinar matahari terik", "pasti"),
    ("melempar dadu dan mendapat angka ganjil", "mungkin"),
    ("mengambil bola merah dari kantong berisi 8 merah dan 2 biru", "besar kemungkinannya"),
    ("melempar dadu dan mendapat angka lebih dari 6", "tidak mungkin"),
    ("bunga mekar di musim semi", "besar kemungkinannya"),
    ("melempar koin dan tidak mendapat angka maupun gambar", "tidak mungkin"),
    ("melempar dadu dan mendapat bilangan kelipatan 3", "mungkin"),
    ("mengambil bola putih dari kantong berisi 1 putih dan 9 hitam", "kecil kemungkinannya"),
    ("matahari bersinar di siang hari cerah", "pasti"),
    ("melempar dadu dan mendapat angka 3", "mungkin"),
    ("mendapatkan nilai bagus setelah rajin belajar", "besar kemungkinannya"),
    ("melempar koin tiga kali dan semuanya angka", "kecil kemungkinannya"),
    ("mengambil bola hijau dari kantong berisi bola merah dan biru saja", "tidak mungkin"),
    ("melempar dadu dan mendapat bilangan genap atau ganjil", "pasti"),
    ("banjir terjadi saat hujan lebat terus-menerus", "besar kemungkinannya"),
    ("melempar dadu dan mendapat bilangan lebih dari 3", "mungkin"),
    ("mengambil bola merah dari kantong berisi 2 merah dan 8 biru", "kecil kemungkinannya"),
    ("sekolah masuk setiap hari tanpa libur sama sekali", "tidak mungkin"),
    ("melempar dadu dan mendapat angka 2 atau 4 atau 6", "mungkin"),
    ("mendapat permen dari toples berisi permen semua", "pasti"),
    ("melempar koin dan mendapat sisi yang bukan angka maupun gambar", "tidak mungkin"),
    ("langit berwarna biru di siang hari cerah", "besar kemungkinannya"),
]


def space_c_probability_scale(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "klasifikasi")
    combos = []
    if sub == "klasifikasi":
        for kejadian, skala in _KEJADIAN_PROB:
            combos.append(("klasifikasi", kejadian, skala))
    elif sub == "urutan_skala":
        import itertools
        for perm in itertools.permutations(range(5)):
            combos.append(("urutan_skala", tuple(_SKALA_KEMUNGKINAN[i] for i in perm)))
            if len(combos) >= 100:
                break
    return combos[:200]


def build_c_probability_scale(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
    if sub == "klasifikasi":
        _, kejadian, skala = combo[:3]
        opts = rng.sample(_SKALA_KEMUNGKINAN, 3)
        if skala not in opts:
            opts[0] = skala
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(skala))
        panduan = (f"Situasi: {kejadian}. "
                   f"Tingkat kemungkinan: {skala}. Jawaban: {skala}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Situasi: {kejadian}.",
                "pertanyaan": "Pilih tingkat kemungkinan yang tepat untuk situasi tersebut.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # urutan_skala
        _, diacak = combo[:2]
        rubrik = [f"Anak menyusun kelima label yang diacak ({", ".join(diacak)}) "
                  f"menjadi {' < '.join(_SKALA_KEMUNGKINAN)}.",
                  f"Label \"mungkin\" ditempatkan di tengah, bukan di ujung."]
        diacak_str = ", ".join(diacak)
        panduan = (f"Tampilkan label diacak: {diacak_str}. "
                   f"Urutan benar: {' < '.join(_SKALA_KEMUNGKINAN)}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Label skala (diacak): {diacak_str}",
                "pertanyaan": "Urutkan kelima label tersebut dari yang paling tidak mungkin ke yang pasti terjadi.",
                "jawaban": " < ".join(_SKALA_KEMUNGKINAN), "panduan": panduan, "rubrik": rubrik}


# ── c_probability_compare ────────────────────────────────────────────────────

def space_c_probability_compare(ind_id, ind_cfg, jp):
    combos = []
    # 50 pasangan unik: m1/(m1+b1) vs m2/(m2+b2), tidak ada v_off agar _pasangkan
    # memaksa setiap (indikator, jenis) mendapat isi yang benar-benar berbeda
    pairs = [
        (3, 1, 1, 3, "A"), (2, 2, 3, 1, "B"), (5, 5, 7, 3, "B"),
        (4, 1, 3, 2, "A"), (1, 4, 2, 3, "B"), (6, 2, 4, 4, "A"),
        (3, 7, 7, 3, "B"), (8, 2, 7, 3, "A"), (2, 8, 5, 5, "B"),
        (9, 1, 8, 2, "A"), (5, 1, 4, 2, "A"), (1, 5, 2, 4, "B"),
        (7, 3, 5, 5, "A"), (3, 7, 5, 5, "B"), (6, 4, 7, 3, "B"),
        (4, 6, 3, 7, "A"), (8, 2, 9, 1, "B"), (9, 1, 8, 2, "A"),
        (2, 3, 3, 2, "B"), (3, 2, 2, 3, "A"), (5, 2, 4, 3, "A"),
        (2, 5, 3, 4, "B"), (7, 1, 6, 2, "A"), (1, 7, 2, 6, "B"),
        (6, 1, 5, 2, "A"), (1, 6, 2, 5, "B"), (4, 4, 5, 3, "B"),
        (5, 3, 4, 4, "A"), (3, 5, 4, 4, "B"), (7, 2, 6, 3, "A"),
        (2, 7, 3, 6, "B"), (8, 1, 7, 2, "A"), (1, 8, 2, 7, "B"),
        (9, 2, 8, 3, "A"), (2, 9, 3, 8, "B"), (5, 4, 6, 3, "B"),
        (6, 3, 5, 4, "A"), (4, 5, 5, 4, "B"), (10, 2, 9, 3, "A"),
        (2, 10, 3, 9, "B"), (7, 4, 6, 5, "A"), (4, 7, 5, 6, "B"),
        (8, 3, 7, 4, "A"), (3, 8, 4, 7, "B"), (9, 4, 8, 5, "A"),
        (4, 9, 5, 8, "B"), (10, 1, 9, 2, "A"), (1, 10, 2, 9, "B"),
        (6, 6, 7, 5, "B"), (7, 5, 6, 6, "A"),
    ]
    for m1, b1, m2, b2, jawaban in pairs:
        combos.append(("bandingkan", m1, b1, m2, b2, jawaban))
    return combos


def build_c_probability_compare(ind_id, jenis, no, combo):
    _, m1, b1, m2, b2, jawaban = combo[:6]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    p1 = f"{m1}/{m1 + b1}"
    p2 = f"{m2}/{m2 + b2}"
    opts = ["A lebih mungkin", "B lebih mungkin", "Sama mungkin"]
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
    rng.shuffle(opts)
    target = f"{jawaban} lebih mungkin"
    pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
    jaw = chr(97 + opts.index(target))
    panduan = (f"Kantong A: {m1} merah + {b1} biru (P = {p1}). "
               f"Kantong B: {m2} merah + {b2} biru (P = {p2}). "
               f"Peluang lebih tinggi: Kantong {jawaban}. Jawaban: {target}.")
    return {"id": sid, "jenis": jenis, "no": no,
            "teks": (f"Kantong A berisi {m1} bola merah dan {b1} bola biru. "
                     f"Kantong B berisi {m2} bola merah dan {b2} bola biru."),
            "pertanyaan": "Jika diambil satu bola, dari kantong mana peluang mendapat bola merah lebih besar?",
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_ratio_language ─────────────────────────────────────────────────────────

def space_c_ratio_language(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "nyatakan_rasio")
    combos = []
    if sub == "nyatakan_rasio":
        benda_pairs = [("apel", "jeruk"), ("merah", "biru"), ("anak laki", "anak perempuan")]
        for b1, b2 in benda_pairs:
            for n1 in range(1, 7):
                for n2 in range(1, 7):
                    if n1 != n2:
                        combos.append(("nyatakan_rasio", n1, b1, n2, b2, f"{n1}:{n2}"))
    elif sub == "makna_rasio":
        for a in range(1, 6):
            for b in range(1, 6):
                if a != b:
                    for benda1, benda2 in [("apel", "jeruk"), ("merah", "biru")]:
                        rubrik_desc = (f"{a} {benda1} untuk setiap {b} {benda2}")
                        combos.append(("makna_rasio", a, b, benda1, benda2, rubrik_desc))
    return combos[:200]


def build_c_ratio_language(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
    if sub == "nyatakan_rasio":
        _, n1, b1, n2, b2, jawaban = combo
        opts = [jawaban, f"{n2}:{n1}", f"{n1 + 1}:{n2}"]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(jawaban))
        panduan = (f"Situasi: {n1} {b1} dan {n2} {b2}. "
                   f"Rasio {b1} terhadap {b2} = {jawaban}. Jawaban: {jawaban}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Terdapat {n1} {b1} dan {n2} {b2}.",
                "pertanyaan": f"Nyatakan rasio {b1} terhadap {b2} dalam bentuk a:b.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # makna_rasio
        _, a, b, benda1, benda2, makna = combo
        rubrik = [f"Anak menjelaskan bahwa rasio {a}:{b} berarti ada {makna}.",
                  f"Anak memahami urutan: angka pertama ({a}) merujuk pada {benda1}, kedua ({b}) pada {benda2}."]
        panduan = (f"Tampilkan rasio {a}:{b} dalam konteks {benda1} dan {benda2}. "
                   f"Makna: {makna}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Rasio {benda1} terhadap {benda2} = {a}:{b}.",
                "pertanyaan": f"Jelaskan makna rasio {a}:{b} dalam konteks {benda1} dan {benda2}.",
                "jawaban": makna, "panduan": panduan, "rubrik": rubrik}


# ── c_equivalent_ratio_table ─────────────────────────────────────────────────

def space_c_equivalent_ratio_table(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "isi_tabel")
    combos = []
    if sub == "isi_tabel":
        a_min = jp.get("a_min", 1); a_max = jp.get("a_max", 6)
        b_min = jp.get("b_min", 1); b_max = jp.get("b_max", 6)
        for a in range(a_min, a_max + 1):
            for b in range(b_min, b_max + 1):
                if a != b:
                    combos.append(("isi_tabel", a, b, 4 * a, 4 * b))
    elif sub == "cari_nilai":
        a_min = jp.get("a_min", 1); a_max = jp.get("a_max", 6)
        b_min = jp.get("b_min", 1); b_max = jp.get("b_max", 6)
        for a in range(a_min, a_max + 1):
            for b in range(b_min, b_max + 1):
                if a != b:
                    for mult in [3, 4, 5, 6]:
                        combos.append(("cari_nilai", a, b, mult * b, mult * a))
    return combos[:200]


def build_c_equivalent_ratio_table(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    if sub == "isi_tabel":
        _, a, b, missing_a, missing_b = combo
        pil, jaw = make_pilihan_angka(missing_a, seed, n_max=missing_a + 10, n_min=max(1, missing_a - 10))
        panduan = (f"Tabel rasio {a}:{b}. Baris terakhir: ___:{missing_b}. "
                   f"Jawaban: {missing_a} (karena {missing_b}/{b} × {a} = {missing_a}).")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": (f"Tabel rasio:\n{a}:{b}\n{2*a}:{2*b}\n{3*a}:{3*b}\n___:{missing_b}"),
                "pertanyaan": f"Tentukan nilai yang hilang pada baris ___:{missing_b}.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # cari_nilai
        _, a, b, known_b, missing_a = combo
        pil, jaw = make_pilihan_angka(missing_a, seed, n_max=missing_a + 10, n_min=max(1, missing_a - 10))
        panduan = (f"Rasio dasar {a}:{b}. Jika nilai kedua = {known_b}, "
                   f"nilai pertama = {known_b}/{b} × {a} = {missing_a}. Jawaban: {missing_a}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Tabel rasio dasar {a}:{b}. Nilai kedua diketahui: {known_b}.",
                "pertanyaan": "Tentukan nilai pertama yang sesuai.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_part_part_whole_ratio ──────────────────────────────────────────────────

def space_c_part_part_whole_ratio(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "bagian_ke_bagian")
    combos = []
    benda_pairs = [("apel", "jeruk"), ("merah", "biru"), ("laki", "perempuan")]
    if sub == "bagian_ke_bagian":
        for b1, b2 in benda_pairs:
            for n1 in range(1, 7):
                for n2 in range(1, 7):
                    if n1 != n2:
                        combos.append(("bagian_ke_bagian", n1, b1, n2, b2, f"{n1}:{n2}"))
    elif sub == "bagian_ke_keseluruhan":
        for b1, b2 in benda_pairs:
            for n1 in range(1, 6):
                for n2 in range(1, 6):
                    total = n1 + n2
                    combos.append(("bagian_ke_keseluruhan", n1, b1, n2, b2, total, f"{n1}:{total}"))
    return combos[:200]


def build_c_part_part_whole_ratio(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    import hashlib, random
    rng = random.Random(int(hashlib.md5(seed.encode()).hexdigest(), 16) % 2**32)
    if sub == "bagian_ke_bagian":
        _, n1, b1, n2, b2, jawaban = combo
        opts = [jawaban, f"{n2}:{n1}", f"{n1}:{n1 + n2}"]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(jawaban))
        panduan = (f"Situasi: {n1} {b1} dan {n2} {b2}. "
                   f"Rasio {b1} : {b2} = {jawaban}. Jawaban: {jawaban}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Terdapat {n1} {b1} dan {n2} {b2}.",
                "pertanyaan": f"Nyatakan rasio {b1} terhadap {b2}.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # bagian_ke_keseluruhan
        _, n1, b1, n2, b2, total, jawaban = combo
        opts = [jawaban, f"{n1}:{n2}", f"{n2}:{total}"]
        rng.shuffle(opts)
        pil = {"a": opts[0], "b": opts[1], "c": opts[2]}
        jaw = chr(97 + opts.index(jawaban))
        panduan = (f"Situasi: {n1} {b1} dari total {total}. "
                   f"Rasio {b1} terhadap total = {jawaban}. Jawaban: {jawaban}.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"Terdapat {n1} {b1} dan {n2} {b2}.",
                "pertanyaan": f"Nyatakan rasio {b1} terhadap keseluruhan benda.",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_ratio_word_problems ────────────────────────────────────────────────────

def space_c_ratio_word_problems(ind_id, ind_cfg, jp):
    sub = jp.get("subtype", "cari_nilai")
    combos = []
    # Baca dari jp agar per-jenis bisa dibedakan; fallback ke default
    _tp_raw = jp.get("tokoh_pool", ["Rafi", "Siti", "Budi", "Rina"])
    tokoh_pool = _tp_raw
    _bp_raw = jp.get("benda_pool", [["apel", "jeruk"], ["merah", "biru"], ["buku", "pensil"]])
    benda_pool = [tuple(b) for b in _bp_raw]
    if sub == "cari_nilai":
        for b1, b2 in benda_pool:
            for a in range(1, 5):
                for b in range(1, 5):
                    if a != b:
                        for mult in range(2, 6):
                            total = (a + b) * mult
                            n1 = a * mult
                            n2 = b * mult
                            for tok in tokoh_pool[:2]:
                                combos.append(("cari_nilai", tok, a, b, b1, b2, total, n1, n2))
    elif sub == "model_rasio":
        for b1, b2 in benda_pool:
            for a in range(1, 5):
                for b in range(1, 5):
                    if a != b:
                        for tok in tokoh_pool[:2]:
                            combos.append(("model_rasio", tok, a, b, b1, b2))
    return combos[:200]


def build_c_ratio_word_problems(ind_id, jenis, no, combo):
    sub = combo[0]
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    if sub == "cari_nilai":
        _, tok, a, b, b1, b2, total, n1, n2 = combo[:9]
        teks = (f"{tok} memiliki {b1} dan {b2} dengan rasio {a}:{b}. "
                f"Total {b1} dan {b2} ada {total}.")
        pil, jaw = make_pilihan_angka(n1, seed, n_max=total, n_min=1)
        panduan = f"Bagian {b1} = {a}/{a+b} × {total} = {n1}. Jawaban: {n1}."
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": teks, "pertanyaan": f"Berapa banyak {b1}?",
                "pilihan": pil, "jawaban": jaw, "panduan": panduan}
    else:  # model_rasio
        _, tok, a, b, b1, b2 = combo[:6]
        jawaban = f"{a}:{b}"
        rubrik = [f"Anak menulis model rasio yang benar: {jawaban}.",
                  f"Anak memahami urutan: {b1} sebagai bagian pertama, {b2} sebagai bagian kedua.",
                  "Anak dapat menjelaskan makna rasio dalam konteks masalah."]
        panduan = (f"Situasi: {tok} punya {b1} dan {b2} dengan rasio {a}:{b}. "
                   f"Jawaban: {jawaban}. Nilai sesuai rubrik.")
        return {"id": sid, "jenis": jenis, "no": no,
                "teks": f"{tok} memiliki {b1} dan {b2} dengan perbandingan {a} banding {b}.",
                "pertanyaan": f"Tuliskan model rasio {b1} terhadap {b2} dan jelaskan maknanya.",
                "jawaban": jawaban, "panduan": panduan, "rubrik": rubrik}


# ── c_proportion ─────────────────────────────────────────────────────────────

_KONTEKS_PROP = [
    ("telur", "kue", 3, 1),
    ("tepung", "gram", 200, 1),
    ("bensin", "km", 1, 10),
    ("buku", "rupiah", 1, 15000),
]


def space_c_proportion(ind_id, ind_cfg, jp):
    combos = []
    for barang1, barang2, rasio1, rasio2 in _KONTEKS_PROP:
        for mult in range(2, 7):
            total1 = rasio1 * mult
            total2 = rasio2 * mult
            for mult2 in range(2, 5):
                diketahui = total1 * mult2
                ditanya = total2 * mult2
                combos.append(("hitung", barang1, barang2, rasio1, rasio2, diketahui, ditanya))
    return combos[:200]


def build_c_proportion(ind_id, jenis, no, combo):
    _, b1, b2, r1, r2, diketahui, ditanya = combo
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    teks = (f"Jika {r1} {b1} menghasilkan {r2} {b2}, "
            f"berapa {b2} yang dihasilkan dari {diketahui} {b1}?")
    pil, jaw = make_pilihan_angka(ditanya, seed, n_max=ditanya * 2, n_min=max(1, ditanya // 2))
    panduan = (f"Proporsi: {r1} {b1} → {r2} {b2}. "
               f"Maka {diketahui} {b1} → {diketahui}/{r1} × {r2} = {ditanya} {b2}. Jawaban: {ditanya}.")
    return {"id": sid, "jenis": jenis, "no": no,
            "teks": teks, "pertanyaan": f"Berapa banyak {b2} yang dihasilkan?",
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


# ── c_unit_rate ──────────────────────────────────────────────────────────────

def space_c_unit_rate(ind_id, ind_cfg, jp):
    combos = []
    v_off = jp.get("v_offset", 1)
    konteks = [
        (4, "buku", 60000, "rupiah"),
        (3, "pensil", 9000, "rupiah"),
        (5, "kue", 25000, "rupiah"),
        (2, "liter", 24000, "rupiah"),
        (3, "jam", 90, "km"),
        (4, "hari", 120, "km"),
        (6, "kg", 48000, "rupiah"),
        (5, "liter", 35000, "rupiah"),
        (8, "buku", 120000, "rupiah"),
        (4, "jam", 200, "km"),
        (5, "apel", 15000, "rupiah"),
        (3, "jeruk", 12000, "rupiah"),
        (4, "mangga", 20000, "rupiah"),
        (6, "telur", 18000, "rupiah"),
        (3, "pena", 7500, "rupiah"),
        (5, "penggaris", 25000, "rupiah"),
        (4, "menit", 200, "meter"),
        (6, "jam", 240, "km"),
        (3, "hari", 75, "km"),
        (5, "kg", 30000, "rupiah"),
        (4, "bulan", 800000, "rupiah"),
        (6, "botol", 36000, "rupiah"),
        (3, "kotak", 45000, "rupiah"),
        (5, "meter", 60000, "rupiah"),
        (4, "lusin", 48000, "rupiah"),
        (3, "pak", 21000, "rupiah"),
        (7, "buku", 105000, "rupiah"),
        (4, "buah", 16000, "rupiah"),
        (5, "mingggu", 150, "km"),
        (6, "liter", 54000, "rupiah"),
        (3, "tas", 90000, "rupiah"),
        (4, "kaos", 80000, "rupiah"),
        (5, "piring", 50000, "rupiah"),
        (3, "cangkir", 30000, "rupiah"),
        (4, "meja", 400000, "rupiah"),
        (6, "jam", 180, "km"),
        (5, "hari", 125, "km"),
        (3, "bulan", 180000, "rupiah"),
        (4, "minggu", 200000, "rupiah"),
        (5, "bungkus", 35000, "rupiah"),
    ]
    for n, benda, total, satuan in konteks:
        unit_rate = total // n
        combos.append(("unit_rate", n, benda, total, satuan, unit_rate, v_off))
    return combos


def build_c_unit_rate(ind_id, jenis, no, combo):
    _, n, benda, total, satuan, unit_rate, *rest = combo
    v_off = rest[0] if rest else 1
    sid = soal_id(ind_id, jenis, no)
    seed = f"{seed_base(ind_id)}:{jenis}:{str(combo)}"
    teks = f"{n} {benda} seharga {total:,} {satuan}."
    pil, jaw = make_pilihan_angka(unit_rate, seed, n_max=unit_rate * 2, n_min=max(1, unit_rate // 2))
    panduan = (f"Harga per {benda} = {total:,} ÷ {n} = {unit_rate:,} {satuan}. Jawaban: {unit_rate}.")
    _q_pool = [
        f"Berapa harga satu {benda}?",
        f"Tentukan harga per {benda}!",
        f"Hitung nilai satuan satu {benda}.",
        f"Berapa {satuan} yang diperlukan untuk membeli satu {benda}?",
        f"Jika dibagi rata, berapa harga setiap {benda}?",
    ]
    q_teks = _q_pool[(v_off - 1) % len(_q_pool)]
    return {"id": sid, "jenis": jenis, "no": no,
            "teks": teks, "pertanyaan": q_teks,
            "pilihan": pil, "jawaban": jaw, "panduan": panduan}


_FASE_BC_TYPES = {
    }

# ── alokasi kombinasi untuk seluruh bank soal ────────────────────────────────

# Beberapa soal_type berbagi satu pembangun, sehingga kombinasi yang sama
# menghasilkan soal yang sama meskipun soal_type-nya tertulis berbeda. Yang
# menentukan isi soal adalah pembangunnya, bukan nama soal_type-nya.
_SATU_PEMBANGUN = {
    'pola_salin':     'pola_susun',
    'pola_visual':    'pola_susun',
    'atribut_lanjut': 'pola_lanjut',
    'atribut_pola':   'pola_lengkap',
}

# Argumen di luar kombinasi yang ikut mengubah isi soal. Dua indikator dengan
# pembangun sama tetapi argumen ini berbeda tidak dapat menghasilkan soal
# identik, jadi keduanya tidak perlu berebut kombinasi.
_ARG_ISI = {
    'c_time_conversion':    ('subtype',),
    'nama_bilangan':        ('variasi',),
    'pecahan_benda':        ('mode',),
    'pecahan_kumpulan':     ('mode',),
    'kalimat_operasi':      ('operasi', 'strategi'),
    'dua_kumpulan_operasi': ('operasi',),
    'kalimat_nb_operasi':   ('operasi',),
    'teks_cerita':          ('operasi',),
    'teks_cerita_tulis':    ('operasi',),
    'kalimat_kotak':        ('operasi',),
    'neraca_operasi':       ('operasi',),
}

def keluarga_isi(ind_cfg):
    """Penanda kelompok indikator yang dapat menghasilkan soal identik.

    Kombinasi yang sama di dalam satu keluarga isi akan menjadi soal yang sama,
    jadi catatan anti-duplikasi dipegang per keluarga — bukan per indikator dan
    bukan per jenis, karena duplikasi justru muncul antar keduanya.
    """
    st = ind_cfg['soal_type']
    dasar = _SATU_PEMBANGUN.get(st, st)
    # Look up key at top-level first, then jenis_params.DIA (for nested config)
    def _get_arg(k):
        v = ind_cfg.get(k)
        if v is None:
            v = ind_cfg.get('jenis_params', {}).get('DIA', {}).get(k)
        return str(v)
    arg = tuple(_get_arg(k) for k in _ARG_ISI.get(st, ()))
    return dasar + ('|' + '|'.join(arg) if arg else '')

def _pasangkan(pasangan, kandidat, per_pasangan=10):
    """Bagikan kombinasi berbeda kepada setiap (indikator, jenis).

    Memakai pencarian jalur penambah: bila kombinasi yang dibutuhkan sudah
    dipegang pasangan lain, pemegangnya dicoba dipindah ke kombinasi lain yang
    masih bebas. Pengambilan berurutan tidak cukup — pasangan yang dilayani
    terakhir bisa kehabisan pilihan padahal keluarganya masih punya kombinasi
    bebas, dan itulah yang dulu memaksa generator memakai ulang kombinasi.
    """
    slot_milik = []
    for p in pasangan:
        slot_milik.extend([p] * per_pasangan)
    pemilik = {}                     # kombinasi -> nomor slot

    def cari(slot, dikunjungi):
        for k in kandidat[slot_milik[slot]]:
            if k in dikunjungi:
                continue
            dikunjungi.add(k)
            if k not in pemilik or cari(pemilik[k], dikunjungi):
                pemilik[k] = slot
                return True
        return False

    gagal = []
    for slot in range(len(slot_milik)):
        if not cari(slot, set()):
            gagal.append(slot_milik[slot])

    hasil = {p: [] for p in pasangan}
    for k, slot in pemilik.items():
        hasil[slot_milik[slot]].append(k)
    # Urutan nomor soal mengikuti urutan kandidat pasangan itu sendiri, supaya
    # nomor soal tidak berubah hanya karena urutan iterasi kamus.
    for p in pasangan:
        peringkat = {k: i for i, k in enumerate(kandidat[p])}
        hasil[p].sort(key=lambda k: peringkat[k])
    return hasil, gagal

_alokasi = None

def alokasi_kombinasi(global_cfg=None):
    """Sepuluh kombinasi untuk setiap (indikator, jenis) di seluruh bank soal.

    Dihitung sekaligus untuk 87 indikator dan bersifat fungsi murni dari
    config: hasilnya sama apakah satu indikator dibentuk sendirian atau
    seluruhnya sekali jalan. Karena satu kombinasi hanya boleh dipegang satu
    pasangan dalam satu keluarga isi, soal yang identik — baik antar jenis
    dalam satu indikator maupun antar indikator — tidak mungkin terbentuk.
    """
    global _alokasi
    if _alokasi is not None:
        return _alokasi
    if global_cfg is None:
        global_cfg = load_config()
    indicators = global_cfg['indicators']

    per_keluarga = {}
    for ind_id in sorted(indicators):
        per_keluarga.setdefault(keluarga_isi(indicators[ind_id]), []).append(ind_id)

    _alokasi = {}
    for kel in sorted(per_keluarga):
        ids = per_keluarga[kel]
        pasangan = [(i, j) for i in ids for j in JENIS_SOAL]
        batas = 10 * len(pasangan)      # satu slot tidak pernah butuh lebih dari ini
        kandidat = {}
        skip_ids = set()
        for (i, j) in pasangan:
            try:
                ruang = get_param_space(i, indicators[i], j, global_cfg)
            except SoalTypeTidakTerdaftar:
                skip_ids.add(i)
                kandidat[(i, j)] = []
                continue
            ruang = seeded_shuffle(ruang, f"{seed_base(i)}:{j}")
            urut, terlihat = [], set()
            for c in ruang:
                k = str(c)
                if k not in terlihat:
                    terlihat.add(k)
                    urut.append(k)
                    if len(urut) >= batas:
                        break
            kandidat[(i, j)] = urut
        pasangan_aktif = [(i, j) for (i, j) in pasangan if i not in skip_ids]
        bagian, gagal = _pasangkan(pasangan_aktif, kandidat)
        for p in gagal:
            print(f"  WARN {p[0]}/{p[1]}: kombinasi keluarga '{kel}' tidak cukup")
        # kembalikan ke bentuk kombinasi aslinya
        for (i, j) in pasangan_aktif:
            asli = {str(c): c for c in get_param_space(i, indicators[i], j, global_cfg)}
            _alokasi[(i, j)] = [asli[k] for k in bagian[(i, j)]]
    return _alokasi

# ── main generator ───────────────────────────────────────────────────────────

def generate_indicator(ind_id, force=False, persist_registry=True):
    """
    Generate 40 soal (10 per jenis) untuk satu indikator.
    - Jika file JSON sudah ada dan force=False, skip.
    - Kombinasi diambil dari alokasi seluruh bank soal, dan registry mencatat
      hasilnya agar dapat diperiksa kembali.
    Returns list of 40 soal dicts, atau None jika di-skip.
    """
    out_path = SOAL_DIR / f"{ind_id}.json"
    if out_path.exists() and not force:
        print(f"  SKIP {ind_id} (sudah ada)")
        return None

    global_cfg = load_config()
    indicators = global_cfg['indicators']
    if ind_id not in indicators:
        print(f"  ERROR {ind_id}: tidak ada di config")
        return None

    ind_cfg  = indicators[ind_id]
    registry = load_registry()
    bagian   = alokasi_kombinasi(global_cfg)
    soal_list = []

    for jenis in JENIS_SOAL:
        selected = bagian[(ind_id, jenis)]
        if len(selected) < 10:
            print(f"  WARN {ind_id}/{jenis}: hanya {len(selected)} combo tersedia (butuh 10)")
        registry[f"{ind_id}:{jenis}"] = [str(c) for c in selected]

        for no, combo in enumerate(selected, 1):
            soal = build_soal(ind_id, ind_cfg, jenis, no, combo, global_cfg)
            soal_list.append(soal)

    if persist_registry:
        save_registry()
    return soal_list

def save_soal_json(ind_id, soal_list):
    SOAL_DIR.mkdir(exist_ok=True)
    out_path = SOAL_DIR / f"{ind_id}.json"
    ind_cfg = load_config()['indicators'][ind_id]
    metode_per_soal = {s['metode_penilaian'] for s in soal_list}
    metode_ringkasan = (next(iter(metode_per_soal)) if len(metode_per_soal) == 1
                        else 'Bervariasi')
    data = {
        "indikator_id": ind_id,
        "metode_penilaian": metode_ringkasan,
        "total_soal": len(soal_list),
        "soal": soal_list
    }
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  SAVED {out_path.name} ({len(soal_list)} soal)")
    return out_path

def generate_and_save(ind_id, force=False):
    soal_list = generate_indicator(ind_id, force=force)
    if soal_list is not None:
        return save_soal_json(ind_id, soal_list)
    return None

if __name__ == '__main__':
    import sys
    args = sys.argv[1:]
    force = '--force' in args
    ids   = [a for a in args if not a.startswith('-')]
    if ids:
        for ind_id in ids:
            generate_and_save(ind_id.strip(), force=force)
    else:
        print("Usage: python generator.py IDR-MTK-A-K1-B.3-KM01-I01 [--force]")
