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

# kode -> (judul, tegak?)
BUTIR = {
    'A2': ('A2 panduan <= 90 kata', True),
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
    ('A1', 'empat slot wajib pada panduan'),
    ('A7', 'panduan terikat angka/konteks soal'),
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

            catat('A2', len(g.split()) <= 90)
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

            catat('D1', orang_tua == bool(rub))
            if orang_tua and rub:
                butir1 = str(rub[0]).lower()
                catat('D2', bool(jwb) and jwb.lower() in butir1)
                catat('D3', not any(RX_BUKAN_KRITERIA.match(str(r)) for r in rub))
                catat('D4', not any(teks_rubrik[str(r).strip()] > 1 for r in rub))

            kunci_panduan = m.group(1).strip() if m else ''
            selaras = bool(kunci_panduan) and bool(jwb) and (
                jwb.lower() in kunci_panduan.lower()
                or kunci_panduan.lower() in jwb.lower())
            if orang_tua and rub:
                selaras = selaras and jwb.lower() in str(rub[0]).lower()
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

    skor = ukur()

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
