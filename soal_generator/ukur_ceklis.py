"""Ukur bank soal terhadap Ceklis lolos field didaktis (TARGET_AKHIR.md).

Alat ini **mengukur**, tidak menggagalkan. Exit code selalu 0 — penegakan yang
menggagalkan build adalah tugas `periksa.py` (lihat TARGET_AKHIR.md, bagian
"Ceklis lolos field didaktis"). Dipisahkan karena dua alasan: progres perlu
dapat diukur sebelum aturannya mengikat, dan sebagian butir belum cukup
tepercaya untuk menolak soal.

Butir dibagi dua:

- **tegak** — pemeriksaannya sudah tepercaya dan layak dipindahkan ke
  `periksa.py`. Hanya butir ini yang masuk hitungan total.
- **indikatif** — pemeriksaannya masih kasar dan dapat memberi positif palsu.
  Dilaporkan terpisah dan tidak boleh dipakai menggagalkan build sebelum
  diperhalus.

Butir yang menunggu isi didaktis ada lebih dulu belum diukur sama sekali; lihat
daftar BELUM_TERUKUR di bawah.

Pemakaian:
  python soal_generator/ukur_ceklis.py                     -- tabel progres
  python soal_generator/ukur_ceklis.py --simpan lap.json   -- simpan snapshot
  python soal_generator/ukur_ceklis.py --banding lap.json  -- tampilkan selisih
"""
import json
import pathlib
import re
import sys
from collections import Counter, defaultdict

SOAL_DIR = pathlib.Path(__file__).parent.parent / 'soal'

BOILERPLATE = 'Sampaikan pertanyaan/tugas yang tercantum pada soal'
RX_NILAI = re.compile(r'Nilai (sesuai rubrik|respons menggunakan|kalimat matematika sesuai)')
RX_KUNCI = re.compile(r'Jawaban yang diharapkan:\s*(.+?)\.?\s*$')
RX_AJAK = re.compile(r'\b(Coba|Cobalah|Ayo|Minta|Lakukan|Praktikkan|Hitunglah|Ukurlah|Tanyakan)\b')
RX_PEMANIS = re.compile(
    r'!|[Kk]amu (sudah|sedang)|arsitek|koki|dokter|pilot|insinyur|ilmuwan|jurnalis'
    r'|apoteker|kriptograf|pengusaha|tukang')
RX_BUKAN_KRITERIA = re.compile(r'^(Contoh|Jawaban|Kunci)')
RX_GENERIK = 'menyebutkan informasi yang relevan pada stimulus'
LABEL_SLOT = ('Yang diminta:', 'Cara memastikan:', 'Menuntun:')
RX_KUNCI_KALIMAT = re.compile(r'\s*Jawaban yang diharapkan:.*$')


def _isi_slot(panduan):
    """Panduan tanpa kalimat kunci penutup.

    Batas 90 kata mengikat keempat slot saja; panjang kalimat kunci ditentukan
    jawaban soal, bukan panduannya (TARGET_AKHIR.md butir A2).
    """
    return RX_KUNCI_KALIMAT.sub('', str(panduan or '')).strip()


def _empat_slot_hadir(panduan):
    """Benar bila ketiga label slot hadir berurutan dan ada slot miskonsepsi.

    Slot keempat tidak berlabel - ia berupa kalimat antisipasi kekeliruan -
    jadi yang diperiksa adalah adanya kalimat sesudah slot Menuntun.
    """
    isi = _isi_slot(panduan)
    posisi = [isi.find(l) for l in LABEL_SLOT]
    if -1 in posisi or posisi != sorted(posisi):
        return False
    sisa = isi[posisi[-1]:]
    return len(re.findall(r'[.!?]', sisa)) >= 2

# Field yang bukan nilai parameter soal: teks panjang, identitas, dan metadata
# hierarki. Sisanya dianggap nilai milik soal itu sendiri.
BUKAN_PARAMETER = {
    'id', 'jenis', 'no', 'teks', 'pertanyaan', 'panduan', 'rubrik',
    'penjelasan_konsep', 'penerapan_nyata', 'deskripsi_gambar', 'prompt_gambar',
    'prompt_gambar_hash', 'prompt_aset', 'ilustrasi_svg',
    'ilustrasi_svg_source_hash', 'status_visual', 'spesifikasi_visual',
    'stimulus', 'kategori_kecakapan', 'metode_penilaian', 'varian_tugas',
    'cp_id', 'atp_id', 'tp_id', 'tp_rumusan', 'km_id', 'km_rumusan',
    'indikator_rumusan', 'pilihan',
}


def _cocok_token(nilai, teks):
    """Benar bila `nilai` muncul di `teks` sebagai token utuh, bukan substring.

    Pencocokan substring dulu membuat kunci satu karakter seperti 'a' cocok
    dengan hampir setiap kalimat, sehingga 443 soal terhitung lolos D2 dan E1
    secara palsu. Batas token menutup celah itu: '1' cocok dengan "kunci: 1."
    tetapi tidak dengan "10" atau "21".
    """
    nilai = str(nilai).strip()
    if not nilai:
        return False
    return re.search(rf'(?<!\w){re.escape(nilai)}(?!\w)', str(teks), re.I) is not None


def _nilai_milik_soal(soal):
    """Himpunan nilai yang berasal dari soal itu sendiri.

    Dipakai menilai keterikatan: butir rubrik yang tidak memuat satu pun nilai
    milik soalnya tidak menilai bukti kemampuan soal itu.
    """
    nilai = set()
    jawaban = soal.get('jawaban')
    if jawaban not in (None, ''):
        nilai.add(str(jawaban).strip())
    for k, v in soal.items():
        if k in BUKAN_PARAMETER:
            continue
        if isinstance(v, (int, float)) or (isinstance(v, str) and v.strip()):
            nilai.add(str(v).strip())
    nilai.update(re.findall(r'\d+', str(soal.get('teks') or '')))
    return {n for n in nilai if n}


def _butir_terikat_soal(butir, nilai_soal):
    return any(_cocok_token(n, butir) for n in nilai_soal)


def _butir_menilai_jawaban(butir, kunci, nilai_soal):
    """Benar bila butir menyatakan ulang jawaban yang diharapkan.

    Dua bentuk diterima. Pertama, butir menyebut kuncinya sebagai token utuh —
    "Anak menghasilkan jawaban yang sesuai dengan kunci: 32." Kedua, butir
    menyatakannya ulang dalam prosa sambil tetap terikat pada nilai milik
    soalnya — "Anak menghasilkan barisan baru ... dengan aturan yang sama
    (3 segitiga)." Bentuk kedua memenuhi ketentuan D2 walau tidak memuat nilai
    `jawaban` kata demi kata, dan menolaknya akan menandai 800 soal yang
    rubriknya sudah benar.

    Butir generik ditolak pada kedua bentuk: ia tidak menyebut kunci dan tidak
    memuat satu pun nilai milik soalnya.
    """
    butir = str(butir)
    if RX_GENERIK in butir.lower():
        return False
    return _cocok_token(kunci, butir) or _butir_terikat_soal(butir, nilai_soal)

# kode -> (judul, tegak?)
BUTIR = {
    'A1': ('A1 empat slot wajib hadir', True),
    'A2': ('A2 empat slot <= 90 kata', True),
    'A7': ('A7 panduan terikat angka/konteks soal', True),
    'A3': ('A3 kunci pada penutup panduan', True),
    'A4': ('A4 panduan tanpa boilerplate', True),
    'A5': ('A5 perintah menilai paling banyak sekali', True),
    'A6': ('A6 tidak menilai sebelum bertanya', True),
    'B1': ('B1 penjelasan_konsep terisi (PGT)', True),
    'B2': ('B2 penjelasan_konsep unik 10/10 per indikator', True),
    'C1': ('C1 penerapan_nyata terisi (PYN)', True),
    'C2': ('C2 penerapan_nyata unik 10/10 per indikator', True),
    'C3': ('C3 penerapan_nyata memuat ajakan bertindak', True),
    'C5': ('C5 penerapan_nyata tanpa pemanis', True),
    'D1': ('D1 rubrik hadir tepat pada metode Orang tua', True),
    'D2': ('D2 butir pertama = jawaban yang diharapkan', True),
    'D3': ('D3 seluruh butir dapat dicentang', True),
    'D4': ('D4 tanpa butir generik berulang', True),
    'E1': ('E1 jawaban-panduan-rubrik selaras', True),
    'E2': ('E2 kunci tidak bocor ke anak', False),
}

BELUM_TERUKUR = [
    ('B3', 'penjelasan_konsep terikat stimulus konkret'),
    ('B4', 'penjelasan_konsep bukan definisi umum'),
    ('C4', 'penerapan_nyata bertiga unsur lengkap'),
    ('C6', 'penerapan_nyata dapat dikerjakan di rumah'),
    ('D5', 'miskonsepsi tidak menjadi butir rubrik'),
    ('E3', 'semantik penilaian utuh (struktural)'),
]


def ukur(soal_dir=SOAL_DIR):
    """Kembalikan {kode_butir: [lolos, berlaku]} dan catatan tambahan."""
    skor = defaultdict(lambda: [0, 0])
    teks_rubrik = Counter()
    berkas = []

    for p in sorted(soal_dir.glob('*.json')):
        items = json.loads(p.read_text(encoding='utf-8')).get('soal', [])
        berkas.append(items)
        for s in items:
            for r in (s.get('rubrik') or []):
                teks_rubrik[str(r).strip()] += 1

    def catat(kode, lolos):
        skor[kode][1] += 1
        if lolos:
            skor[kode][0] += 1

    for items in berkas:
        for kode, jenis, field in (('B2', 'PGT', 'penjelasan_konsep'),
                                   ('C2', 'PYN', 'penerapan_nyata')):
            grup = [s for s in items if s.get('jenis') == jenis]
            terisi = [s.get(field) for s in grup if s.get(field)]
            catat(kode, bool(grup) and len(set(terisi)) == len(grup))

        for s in items:
            g = (s.get('panduan') or '').strip()
            jwb = str(s.get('jawaban', '')).strip()
            rub = s.get('rubrik') or []
            orang_tua = s.get('metode_penilaian') == 'Orang tua'

            catat('A1', _empat_slot_hadir(g))
            catat('A2', len(_isi_slot(g).split()) <= 90)
            catat('A7', _butir_terikat_soal(g, _nilai_milik_soal(s)))
            m = RX_KUNCI.search(g)
            catat('A3', bool(m))
            catat('A4', BOILERPLATE not in g)
            catat('A5', len(RX_NILAI.findall(g)) <= 1)
            i_nilai, i_tanya = g.find('Nilai '), g.find('Sampaikan pertanyaan')
            catat('A6', not (0 <= i_nilai < i_tanya))

            if s.get('jenis') == 'PGT':
                catat('B1', bool(s.get('penjelasan_konsep')))

            if s.get('jenis') == 'PYN':
                t = s.get('penerapan_nyata') or ''
                catat('C1', bool(t))
                catat('C3', bool(t) and bool(RX_AJAK.search(t)))
                catat('C5', bool(t) and not RX_PEMANIS.search(t))

            nilai_soal = _nilai_milik_soal(s)

            catat('D1', orang_tua == bool(rub))
            if orang_tua and rub:
                butir1 = str(rub[0])
                catat('D2', _butir_menilai_jawaban(butir1, jwb, nilai_soal))
                catat('D3', not any(RX_BUKAN_KRITERIA.match(str(r)) for r in rub))
                # Berulang kata demi kata DAN tidak memuat nilai milik soalnya:
                # itulah butir generik yang dilarang. Butir yang berulang karena
                # kebetulan menyebut kunci yang sama - "kunci: 30." pada banyak
                # soal berjawab 30 - tetap menilai soalnya, jadi tidak dilarang.
                catat('D4', not any(
                    teks_rubrik[str(r).strip()] > 1
                    and not _butir_terikat_soal(r, nilai_soal)
                    for r in rub))

            # Pada soal Otomatis, `jawaban` sah berupa label a/b/c dan kunci
            # yang ditulis di panduan adalah TEKS pilihannya. Yang dibandingkan
            # karena itu teks kunci, bukan labelnya.
            pilihan = s.get('pilihan')
            if isinstance(pilihan, dict) and jwb in pilihan:
                kunci_harap = str(pilihan[jwb]).strip()
            else:
                kunci_harap = jwb
            kunci_panduan = m.group(1).strip() if m else ''
            selaras = bool(kunci_panduan) and bool(kunci_harap) and (
                kunci_panduan.lower() == kunci_harap.lower())
            if orang_tua and rub:
                selaras = selaras and _butir_menilai_jawaban(
                    rub[0], kunci_harap, nilai_soal)
            catat('E1', selaras)

            # E2 masih kasar: angka yang kebetulan sama terhitung sebagai bocor.
            bocor = any(
                jwb and len(jwb) > 1 and jwb.lower() in str(s.get(f) or '').lower()
                for f in ('pertanyaan', 'penjelasan_konsep', 'teks', 'deskripsi_gambar'))
            catat('E2', not bocor)

    return {k: list(v) for k, v in skor.items()}


def _baris(kode, lolos, berlaku, sebelum=None):
    judul = BUTIR[kode][0]
    pct = (100 * lolos / berlaku) if berlaku else 0.0
    teks = f"{judul:<48} {lolos:>7} {berlaku:>8}  {pct:>4.0f}%"
    if sebelum is not None:
        selisih = lolos - sebelum
        teks += f"  {selisih:+6d}" if selisih else "       ."
    return teks


def main():
    args = sys.argv[1:]

    def opsi(nama):
        return args[args.index(nama) + 1] if nama in args else None

    # --soal memungkinkan mengukur data versi lain (mis. hasil `git show` ke
    # folder sementara) dengan meter versi sekarang. Tanpa itu, garis dasar lama
    # tidak dapat dihitung ulang ketika pemeriksaannya diperbaiki, dan delta
    # antar-laporan membandingkan dua alat yang berbeda.
    dir_soal = opsi('--soal')
    skor = ukur(pathlib.Path(dir_soal) if dir_soal else SOAL_DIR)

    banding = opsi('--banding')
    lama = {}
    if banding:
        lama = json.loads(pathlib.Path(banding).read_text(encoding='utf-8')).get('skor', {})

    judul_kolom = f"{'Butir':<48} {'Lolos':>7} {'Berlaku':>8}  {'%':>5}"
    if lama:
        judul_kolom += f"  {'Delta':>6}"
    print(judul_kolom)
    print('-' * (74 + (8 if lama else 0)))

    tot_l = tot_b = 0
    for kode in sorted(k for k in skor if BUTIR[k][1]):
        l, b = skor[kode]
        tot_l += l
        tot_b += b
        print(_baris(kode, l, b, lama.get(kode, [None])[0] if lama else None))

    print('-' * (74 + (8 if lama else 0)))
    pct = 100 * tot_l / tot_b if tot_b else 0
    baris_total = f"{'TOTAL butir tegak':<48} {tot_l:>7} {tot_b:>8}  {pct:>4.0f}%"
    if lama:
        before = sum(lama[k][0] for k in lama if k in BUTIR and BUTIR[k][1])
        baris_total += f"  {tot_l - before:+6d}"
    print(baris_total)

    indikatif = sorted(k for k in skor if not BUTIR[k][1])
    if indikatif:
        print()
        print('Indikatif - pemeriksaan masih kasar, jangan dipakai menggagalkan build:')
        for kode in indikatif:
            l, b = skor[kode]
            print('  ' + _baris(kode, l, b, lama.get(kode, [None])[0] if lama else None))

    print()
    print('Belum terukur - menunggu isi didaktis ada lebih dulu:')
    for kode, ket in BELUM_TERUKUR:
        print(f'  {kode} {ket}')

    simpan = opsi('--simpan')
    if simpan:
        pathlib.Path(simpan).write_text(
            json.dumps({'skor': skor}, ensure_ascii=False, indent=2) + '\n',
            encoding='utf-8')
        print()
        print(f'Snapshot disimpan: {simpan}')


if __name__ == '__main__':
    main()
