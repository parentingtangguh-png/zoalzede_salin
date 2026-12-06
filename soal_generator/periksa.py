"""Pemeriksaan invarian bank soal — dijalankan generator, bukan audit manual.

Alasan berkas ini ada
---------------------
Seluruh cacat yang pernah ditemukan pada bank soal ini punya bentuk yang sama:
data lolos karena yang diperiksa adalah **bentuknya**, bukan **kesetiaannya**.
Format id benar, jumlah soal benar, pilihan a/b/c benar — sementara enam
indikator pengukuran menanyakan hal yang keliru, 63 soal identik, dan 720 soal
berupa rangka kosong. Semuanya baru tertangkap oleh pembacaan manusia.

Berkas ini memindahkan pemeriksaan itu ke dalam proses pembentukan, sehingga
generator menolak menulis data yang tidak dapat dibuktikan benar. Dua tahap:

* `periksa_config()` dijalankan **sebelum** satu soal pun dibentuk. Memeriksa
  kecocokan config terhadap kode: jenis soal terdaftar, ruang parameter cukup,
  dan setiap pembangun benar-benar membaca kombinasi yang diberikannya.
* `periksa_hasil()` dijalankan **sebelum** satu berkas pun ditulis. Memeriksa
  invarian pada data yang sudah terbentuk, termasuk yang hanya dapat dilihat
  lintas indikator seperti keunikan isi soal.

Seluruh pemeriksaan di sini agnostik mata pelajaran dan fase: tidak ada kode
mapel, nama fase, jumlah indikator, maupun kosakata bahasa yang dipatok. Yang
dipatok hanya aturan yang berlaku di seluruh Bank Soal — lihat
`hierarki_CP_ATP_TP_KM_Indikator.md` bagian 3.5, 3.7, dan 4.
"""
import json
import re

import generator as G
from visual_spec import build_asset_prompts, build_image_prompt, build_visual_spec, image_prompt_hash

# Pola id soal diturunkan dari id indikatornya sendiri, bukan dari kode mapel
# atau fase tertentu, agar berlaku juga untuk mapel dan fase lain.
_POLA_NO = re.compile(r'^(0[1-9]|10)$')

# Penanda bahwa soal masih berupa rangka. Diperiksa sebagai pola, bukan daftar
# kata, supaya rangka bentuk baru pun tertangkap.
_POLA_RANGKA = re.compile(r'TODO|belum diimplementasi|^\s*\[.*\]\s*$', re.I)

# Bahan di luar teks dan gambar. Stimulus bank soal terbatas pada teks/kalimat
# dan gambar (hierarki bagian 1 dan Lampiran C bagian 7), sehingga
# tidak ada teks soal maupun panduan yang boleh menuntut orang tua menyediakan
# benda fisik, memperdengarkan bunyi, atau memperagakan gerakan.
_POLA_LUAR_LINGKUP = {
    'menyediakan benda fisik': r'\bsediakan\b|\bsiapkan\b|\bbenda konkret\b|'
                              r'\bbenda nyata\b|\balat peraga\b|\bmanipulatif\b',
    'memperdengarkan bunyi':   r'\bbunyikan\b|\bperdengarkan\b|\btepuk tangan\b|'
                              r'\bketuk\b|\birama\b',
    'memperagakan gerakan':    r'\bperagakan\b|\btirukan\b|\bmelompat\b|\bjongkok\b',
}

# Field yang sampai ke orang tua atau anak, dan karena itu terikat batas di atas.
_FIELD_TERBACA = ('pertanyaan', 'panduan', 'deskripsi_gambar',
                  'penjelasan_konsep', 'penerapan_nyata')

SOAL_PER_JENIS = 10
PENILAIAN_SAH  = ('Otomatis', 'Orang tua')
KATEGORI_SAH   = ('I', 'II', 'III')
_KATEGORI_PER_VARIAN = {
    'ambil_informasi': 'I',
    'selesaikan_masalah': 'II',
    'susun_strategi_dan_alasan': 'III',
}

# Field yang tidak menentukan isi soal: diabaikan saat membandingkan dua soal.
# `jenis` ikut diabaikan karena dua soal yang hanya berbeda jenisnya tetap soal
# yang sama bagi anak yang mengerjakan keduanya.
_ABAI = ('id', 'no', 'jenis', 'penjelasan_konsep', 'penerapan_nyata',
         'spesifikasi_visual', 'prompt_gambar', 'prompt_gambar_hash', 'prompt_aset', 'status_visual',
         'ilustrasi_svg', 'ilustrasi_svg_source_hash')


def _kunci_isi(soal):
    return json.dumps({k: v for k, v in soal.items() if k not in _ABAI},
                      sort_keys=True, ensure_ascii=False)


# ── tahap 1: config terhadap kode ────────────────────────────────────────────

def periksa_config(cfg=None):
    """Masalah pada config yang membuatnya tidak dapat dibentuk dengan benar.

    Mengembalikan daftar kalimat masalah; daftar kosong berarti config sehat.
    """
    cfg = cfg or G.load_config()
    ind = cfg.get('indicators') or {}
    masalah = []

    if not ind:
        return ["config tidak memuat satu pun indikator pada kunci 'indicators'"]

    # C1–C3: kelengkapan dan nilai yang sah
    for i in sorted(ind):
        v = ind[i]
        for kunci in ('soal_type', 'penilaian', 'kategori_per_jenis', 'jenis_params'):
            if kunci not in v:
                masalah.append(f"{i}: kunci '{kunci}' tidak ada di config")
        if v.get('penilaian') not in PENILAIAN_SAH:
            masalah.append(f"{i}: penilaian '{v.get('penilaian')}' bukan "
                           f"salah satu dari {PENILAIAN_SAH}")
        kategori_per_jenis = v.get('kategori_per_jenis') or {}
        if set(kategori_per_jenis) != set(G.JENIS_SOAL):
            masalah.append(f"{i}: kategori_per_jenis memuat "
                           f"{sorted(kategori_per_jenis)}, harap {G.JENIS_SOAL}")
        for jenis, kategori in kategori_per_jenis.items():
            if not isinstance(kategori, list) or len(kategori) != SOAL_PER_JENIS:
                masalah.append(f"{i}/{jenis}: kategori harus berupa daftar "
                               f"{SOAL_PER_JENIS} kategori per soal")
            elif any(k not in KATEGORI_SAH for k in kategori):
                masalah.append(f"{i}/{jenis}: ada kategori yang bukan "
                               f"salah satu dari {KATEGORI_SAH}")
            elif (len({k for k in kategori if k in ('I', 'II')}) > 1
                  and v.get('soal_type') != 'teks_cerita_nonrutin'):
                masalah.append(
                    f"{i}/{jenis}: campuran Kategori I/II belum memiliki "
                    f"varian tugas terdefinisi untuk soal_type '{v.get('soal_type')}'")
        jp = v.get('jenis_params') or {}
        if set(jp) != set(G.JENIS_SOAL):
            masalah.append(f"{i}: jenis_params memuat {sorted(jp)}, "
                           f"harap {G.JENIS_SOAL}")
    if masalah:
        return masalah      # pemeriksaan berikutnya menuntut config yang utuh

    # C4–C6: jenis soal terdaftar, dan ruang parameternya cukup
    ruang = {}
    for i in sorted(ind):
        for j in G.JENIS_SOAL:
            try:
                r = G.get_param_space(i, ind[i], j, cfg)
            except G.SoalTypeTidakTerdaftar as e:
                masalah.append(f"{i}/{j}: {e}")
                continue
            except Exception as e:
                masalah.append(f"{i}/{j}: ruang parameter gagal dibentuk — "
                               f"{type(e).__name__}: {e}")
                continue
            kunci = {str(c) for c in r}
            if not kunci:
                masalah.append(f"{i}/{j}: ruang parameter kosong")
            ruang[(i, j)] = (r, kunci)

    for i in sorted(ind):
        gab = set()
        for j in G.JENIS_SOAL:
            if (i, j) in ruang:
                gab |= ruang[(i, j)][1]
        butuh = SOAL_PER_JENIS * len(G.JENIS_SOAL)
        if gab and len(gab) < butuh:
            masalah.append(
                f"{i}: keempat jenisnya hanya punya {len(gab)} kombinasi "
                f"berbeda, butuh {butuh} — jenis_params antar jenis terlalu "
                f"banyak tumpang tindih")

    # C7–C8: kecukupan dan keterbedaan di dalam satu keluarga isi
    keluarga = {}
    for i in sorted(ind):
        keluarga.setdefault(G.keluarga_isi(ind[i]), []).append(i)
    for kel, ids in sorted(keluarga.items()):
        gab = set()
        for i in ids:
            for j in G.JENIS_SOAL:
                if (i, j) in ruang:
                    gab |= ruang[(i, j)][1]
        butuh = SOAL_PER_JENIS * len(G.JENIS_SOAL) * len(ids)
        if gab and len(gab) < butuh:
            masalah.append(
                f"keluarga '{kel}' ({len(ids)} indikator): hanya {len(gab)} "
                f"kombinasi berbeda, butuh {butuh}")
        # dua indikator dengan parameter identik akan berebut kombinasi yang sama
        sidik = {}
        for i in ids:
            s = json.dumps(ind[i]['jenis_params'], sort_keys=True, ensure_ascii=False)
            if s in sidik:
                masalah.append(
                    f"{i} dan {sidik[s]}: jenis_params identik padahal "
                    f"keduanya di keluarga isi '{kel}' — soal keduanya akan "
                    f"berebut kombinasi yang sama")
            else:
                sidik[s] = i

    # C9: pembangun wajib membaca kombinasi yang diberikan
    masalah += _periksa_pembangun_memakai_kombinasi(cfg, ind, ruang)

    # C11: isi soal tidak boleh bergantung pada nomor soal
    masalah += _periksa_pembangun_tak_bergantung_nomor(cfg, ind, ruang)

    # C10: alokasi harus dapat memberi sepuluh kombinasi kepada setiap pasangan
    if not masalah:
        G._alokasi = None
        bagian = G.alokasi_kombinasi(cfg)
        for (i, j), dipilih in sorted(bagian.items()):
            if len(dipilih) != SOAL_PER_JENIS:
                masalah.append(f"{i}/{j}: alokasi hanya memberi {len(dipilih)} "
                               f"kombinasi, butuh {SOAL_PER_JENIS}")
    return masalah


def _periksa_pembangun_memakai_kombinasi(cfg, ind, ruang):
    """Dua kombinasi berbeda wajib menghasilkan soal yang berbeda.

    Inilah pemeriksaan yang dulu tidak ada, dan kelas cacat yang paling sering
    muncul: pembangun menerima kombinasi parameter lalu membuangnya. Akibatnya
    sepuluh kombinasi berbeda runtuh menjadi satu soal yang sama — `soal_type`
    yang dibuang pada keluarga pengukuran, varian yang dibuang pada
    `bangun_berlabel`. Diuji satu kali per jenis soal, pada nomor soal yang
    sama, sehingga perbedaan tidak mungkin datang dari nomornya.
    """
    masalah = []
    diuji = set()
    for i in sorted(ind):
        st = ind[i]['soal_type']
        if st in diuji:
            continue
        for j in G.JENIS_SOAL:
            if (i, j) not in ruang:
                continue
            daftar = ruang[(i, j)][0]
            unik, terlihat = [], set()
            for c in daftar:
                if str(c) not in terlihat:
                    terlihat.add(str(c))
                    unik.append(c)
                if len(unik) == 2:
                    break
            if len(unik) < 2:
                break
            try:
                a = G.build_soal(i, ind[i], j, 1, unik[0], cfg)
                b = G.build_soal(i, ind[i], j, 1, unik[1], cfg)
            except Exception as e:
                masalah.append(f"{i}/{j} (soal_type '{st}'): pembangun gagal — "
                               f"{type(e).__name__}: {e}")
                diuji.add(st)
                break
            if _kunci_isi(a) == _kunci_isi(b):
                masalah.append(
                    f"soal_type '{st}' (diuji pada {i}/{j}): dua kombinasi "
                    f"parameter yang berbeda menghasilkan soal yang sama — "
                    f"pembangunnya tidak membaca kombinasi yang diberikan")
            diuji.add(st)
            break
    return masalah


def _periksa_pembangun_tak_bergantung_nomor(cfg, ind, ruang):
    """Kombinasi yang sama wajib menghasilkan isi yang sama, nomor soal berapa pun.

    Nomor soal hanyalah urutan penyajian; yang menentukan isi adalah kombinasi
    parameternya. Pembangun yang mengundi sesuatu dari nomor soal membuat aspek
    itu lepas dari kendali catatan anti-duplikasi — dan di situlah beberapa cacat
    bersembunyi: arah urutan pada `urutan_angka`, templat pertanyaan pada
    `kartu_angka_tersebar`, serta nilai yang dibangkitkan ulang pada
    `build_perbandingan_panjang`. Satu kombinasi dibangun pada dua nomor yang
    berbeda; isinya harus identik.
    """
    masalah = []
    diuji = set()
    for i in sorted(ind):
        st = ind[i]['soal_type']
        if st in diuji:
            continue
        for j in G.JENIS_SOAL:
            if (i, j) not in ruang or not ruang[(i, j)][0]:
                continue
            combo = ruang[(i, j)][0][0]
            nomor_a, nomor_b = 1, 7
            kategori = ind[i].get('kategori_per_jenis', {}).get(j, [])
            if len(set(kategori)) > 1:
                pasangan = next(((a, b) for a in range(1, len(kategori) + 1)
                                 for b in range(a + 1, len(kategori) + 1)
                                 if kategori[a - 1] == kategori[b - 1]), None)
                if pasangan is None:
                    masalah.append(f"{i}/{j}: tidak ada dua nomor dengan kategori "
                                   "sama untuk memeriksa kestabilan pembangun")
                    diuji.add(st)
                    break
                nomor_a, nomor_b = pasangan
            try:
                a = G.build_soal(i, ind[i], j, nomor_a, combo, cfg)
                b = G.build_soal(i, ind[i], j, nomor_b, combo, cfg)
            except Exception as e:
                masalah.append(f"{i}/{j} (soal_type '{st}'): pembangun gagal — "
                               f"{type(e).__name__}: {e}")
                diuji.add(st)
                break
            if _kunci_isi(a) != _kunci_isi(b):
                masalah.append(
                    f"soal_type '{st}' (diuji pada {i}/{j}): kombinasi yang sama "
                    f"menghasilkan isi berbeda pada nomor soal {nomor_a} dan {nomor_b} — "
                    f"pembangunnya mengundi sesuatu dari nomor soal")
            diuji.add(st)
            break
    return masalah


# ── tahap 2: data terhadap invarian ──────────────────────────────────────────

def periksa_hasil(data, cfg=None):
    """Masalah pada data soal yang sudah terbentuk.

    `data` adalah pemetaan id indikator ke daftar soal-nya. Pemeriksaan lintas
    indikator hanya sahih bila seluruh indikator disertakan; pemanggil yang
    membentuk sebagian wajib melengkapinya dari berkas yang sudah ada.
    """
    cfg = cfg or G.load_config()
    ind = cfg['indicators']
    masalah = []
    isi_global = {}
    id_global  = {}

    for i in sorted(data):
        if i not in ind:
            masalah.append(f"{i}: ada di data tetapi tidak ada di config")
            continue
        daftar   = data[i]
        harap_n  = SOAL_PER_JENIS * len(G.JENIS_SOAL)
        if len(daftar) != harap_n:
            masalah.append(f"{i}: {len(daftar)} soal, harap {harap_n}")

        per_jenis = {}
        stimulus  = set()
        for s in daftar:
            per_jenis.setdefault(s.get('jenis'), []).append(s)
            sid = s.get('id', i)
            # Terapkan kontrak visual baru pada soal yang sudah dimigrasikan.
            # Soal lama tanpa status_visual tetap dapat membangun situs selama
            # migrasi bertahap; jangan memaksa format prompt/spec baru pada data lama.
            if s.get('status_visual') is not None:
                visual_spec = s.get('spesifikasi_visual')
                expected_spec = build_visual_spec(i, ind[i]['soal_type'], s)
                if visual_spec != expected_spec:
                    masalah.append(
                        f"{sid}: spesifikasi_visual tidak ada, tidak lengkap, atau tidak sesuai "
                        "dengan field soal sumber")
                if s.get('prompt_gambar_hash') != image_prompt_hash(s):
                    masalah.append(f"{sid}: prompt_gambar_hash tidak sesuai dengan prompt tersimpan")
                if (s.get('status_visual') == 'MENUNGGU_CHATGPT_SITES'
                        and s.get('prompt_gambar') != build_image_prompt(s)):
                    masalah.append(f"{sid}: prompt_gambar baru tidak sesuai dengan deskripsi gambar")
                if s.get('prompt_aset') != build_asset_prompts(s):
                    masalah.append(f"{sid}: prompt_aset tidak ada atau tidak sesuai dengan objek soal")

            # Ilustrasi baru mengikuti jalur ChatGPT Sites. Data lama tanpa
            # status tetap dikenali sebagai migrasi visual lama.
            status_visual = s.get('status_visual')
            ilustrasi = s.get('ilustrasi_svg')
            hash_ilustrasi = s.get('ilustrasi_svg_source_hash')
            status_visual_sah = (None, 'MENUNGGU_CHATGPT_SITES', 'PERLU_DITINJAU',
                                 'DISETUJUI_CHATGPT_SITES')
            if status_visual not in status_visual_sah:
                masalah.append(f"{sid}: status_visual tidak dikenal")
            elif status_visual is None and (ilustrasi or hash_ilustrasi):
                masalah.append(f"{sid}: SVG Sites terisi tanpa status_visual")
            elif status_visual == 'MENUNGGU_CHATGPT_SITES' and (ilustrasi or hash_ilustrasi):
                masalah.append(f"{sid}: status menunggu tetapi data SVG sudah terisi")
            elif status_visual in ('PERLU_DITINJAU', 'DISETUJUI_CHATGPT_SITES'):
                if not isinstance(ilustrasi, str) or not ilustrasi.strip():
                    masalah.append(f"{sid}: status visual memerlukan ilustrasi_svg")
                if hash_ilustrasi != s.get('prompt_gambar_hash'):
                    masalah.append(f"{sid}: ilustrasi_svg tidak terikat ke prompt_gambar saat ini")
            pertanyaan = s.get('pertanyaan')
            if not isinstance(pertanyaan, str) or not pertanyaan.strip():
                masalah.append(f"{sid}: field pertanyaan kosong atau tidak ada")
            elif pertanyaan.strip() in (s.get('panduan') or ''):
                masalah.append(f"{sid}: pertanyaan masih diulang di panduan orang tua")

            # Keselarasan panduan: tidak boleh memuat kunci atau mengubah
            # tuntutan soal; tugas hanya disampaikan dari field pertanyaan.
            panduan = str(s.get('panduan') or '')
            # Kalimat `Jawaban yang diharapkan: ...` sengaja dikecualikan: sejak
            # revisi dokumen induk 5 Desember 2026 ia WAJIB menutup panduan.
            # Yang tetap dilarang adalah bentuk lain seperti "Jawaban benar:".
            if re.search(r'\bJawaban(?!\s+yang\s+diharapkan)(?:\s+benar)?'
                         r'(?:\s*\([^)]*\))?\s*:|✅', panduan, re.I):
                masalah.append(f"{sid}: panduan orang tua memuat kunci/penilaian jawaban")
            # Larangan menambah tuntutan tugas tetap berlaku, tetapi tidak di
            # dalam slot "Menuntun". Slot itu justru ditetapkan dokumen induk
            # sebagai kalimat atau tindakan konkret untuk mengarahkan anak
            # menemukan jawaban sendiri, sehingga wajar berbunyi "minta anak ...".
            # Yang dijaga: arahan semacam itu tidak muncul di luar slot tersebut.
            luar_slot_menuntun = re.sub(
                r'Menuntun:.*?(?=(?:Jawaban yang diharapkan:)|$)', ' ', panduan,
                flags=re.S)
            if re.search(r'\bMinta anak\b', luar_slot_menuntun, re.I):
                masalah.append(f"{sid}: panduan menambahkan atau mengulang tindakan tugas")

            # Keselarasan panduan dengan spesifikasi gambar.
            deskripsi = str(s.get('deskripsi_gambar') or '')
            if (re.search(r'\bdengan label\b', panduan, re.I)
                    and re.search(r'\btanpa label\b', deskripsi, re.I)):
                masalah.append(f"{sid}: panduan meminta label yang dilarang deskripsi_gambar")
            if (re.search(r'\bbangun sasaran\b.*\bsisi lain\b', panduan, re.I)
                    and re.search(r'\bjangan menampilkan\b.*\b(?:gabungan|sasaran|hasil)\b', deskripsi, re.I)):
                masalah.append(f"{sid}: panduan meminta bangun sasaran yang dilarang deskripsi_gambar")

            # Dua kumpulan sejenis harus dibedakan berdasarkan posisi agar
            # pertanyaan tidak menyebut objek yang sama sebagai dua opsi.
            if (s.get('benda_kiri') and s.get('benda_kanan')
                    and s.get('benda_kiri') == s.get('benda_kanan')
                    and not re.search(r'\b(?:kiri|kanan)\b', str(pertanyaan), re.I)):
                masalah.append(f"{sid}: pertanyaan tidak membedakan dua kumpulan sejenis")

            # D9: spesifikasi visual harus utuh dan hanya berisi isi yang tampak.
            deskripsi = s.get('deskripsi_gambar')
            if not isinstance(deskripsi, str) or not deskripsi.strip():
                masalah.append(f"{sid}: deskripsi_gambar kosong atau tidak ada")
            else:
                if '...' in deskripsi or '…' in deskripsi:
                    masalah.append(f"{sid}: deskripsi_gambar memotong isi dengan elipsis")
                # Larangan ini menahan instruksi yang ditujukan kepada anak,
                # bukan penggambaran anak sebagai objek. Sebagian stimulus
                # memang berisi "anak laki" dan "anak perempuan" sebagai benda
                # yang dihitung, dan deskripsi wajib menyebutnya agar pembuat
                # gambar tidak menebak. Yang diperiksa karena itu kata kerja
                # yang mengarahkan anak, bukan kata "anak" itu sendiri.
                if re.search(r'\b(?:minta|suruh|ajak|bantu|biarkan|agar|untuk|oleh)\s+anak\b'
                             r'|\banak\s+(?:diminta|menghitung|menentukan|menjawab|menandai)\b'
                             r'|ciri yang ditanyakan', deskripsi, re.I):
                    masalah.append(f"{sid}: deskripsi_gambar memuat instruksi/tugas, bukan isi visual")

            # Soal sortir menguji satu dimensi atribut per butir. Menggabungkan
            # warna, bentuk, dan ukuran sebagai tiga kelompok dalam satu soal
            # membuat satu benda dapat memenuhi beberapa kelompok sekaligus.
            if ind[i].get('soal_type') == 'sortir_atribut':
                atribut = s.get('atribut')
                kelompok = s.get('kategori')
                if atribut not in ('warna', 'bentuk', 'ukuran'):
                    masalah.append(f"{sid}: atribut sortir harus satu dimensi yang sah")
                elif not isinstance(kelompok, list) or len(kelompok) < 3:
                    masalah.append(f"{sid}: sortir atribut membutuhkan sedikitnya tiga kelompok")
                elif any(k not in G._ATRIBUT_POOL[atribut] for k in kelompok):
                    masalah.append(f"{sid}: label kelompok tidak cocok dengan atribut {atribut}")
                if atribut == 'bentuk' and s.get('benda') != 'keping':
                    masalah.append(f"{sid}: kelompok bentuk harus memakai benda netral 'keping'")

            # Kategori kecakapan berpikir adalah atribut setiap soal. Nilainya
            # harus sama dengan alokasi eksplisit untuk jenis dan nomor soal.
            jenis_soal = s.get('jenis')
            no_soal = s.get('no')
            daftar_kategori = ind[i].get('kategori_per_jenis', {}).get(jenis_soal, [])
            if s.get('kategori_kecakapan') not in KATEGORI_SAH:
                masalah.append(f"{s.get('id', i)}: kategori_kecakapan tidak sah")
            elif not isinstance(no_soal, int) or not 1 <= no_soal <= len(daftar_kategori):
                masalah.append(f"{s.get('id', i)}: nomor soal tidak cocok untuk kategori")
            elif s.get('kategori_kecakapan') != daftar_kategori[no_soal - 1]:
                masalah.append(f"{s.get('id', i)}: kategori soal tidak sama dengan config")
            if ind[i].get('soal_type') == 'teks_cerita_nonrutin':
                kategori_varian = _KATEGORI_PER_VARIAN.get(s.get('varian_tugas'))
                if kategori_varian != s.get('kategori_kecakapan'):
                    masalah.append(f"{s.get('id', i)}: varian_tugas tidak sesuai kategori")
            metode_soal = s.get('metode_penilaian')
            if metode_soal not in PENILAIAN_SAH:
                masalah.append(f"{s.get('id', i)}: metode_penilaian soal tidak sah")
            kategori_soal = s.get('kategori_kecakapan')
            metode_harapan = ('Orang tua' if kategori_soal == 'III'
                              else ind[i].get('penilaian'))
            if metode_soal != metode_harapan:
                masalah.append(
                    f"{s.get('id', i)}: metode {metode_soal!r} tidak sesuai "
                    f"kategori {kategori_soal} (seharusnya {metode_harapan})")

            # D2: id unik dan diturunkan dari id indikatornya
            sid = s.get('id', '')
            awalan = G.soal_id(i, s.get('jenis', ''), 0)[:-2]
            if not sid.startswith(awalan) or not _POLA_NO.match(sid[-2:]):
                masalah.append(f"{i}: id soal '{sid}' tidak sesuai pola "
                               f"turunan id indikator")
            if sid in id_global:
                masalah.append(f"id soal '{sid}' dipakai dua kali "
                               f"({id_global[sid]} dan {i})")
            id_global[sid] = i

            # D3/D4: bentuk jawaban wajib cocok dengan metode penilaiannya
            if metode_soal == 'Otomatis':
                pil = s.get('pilihan')
                if not isinstance(pil, dict):
                    masalah.append(f"{sid}: metode Otomatis tetapi tidak berpilihan")
                else:
                    if sorted(pil) != ['a', 'b', 'c']:
                        masalah.append(f"{sid}: kunci pilihan {sorted(pil)}, "
                                       f"harap ['a', 'b', 'c']")
                    if s.get('jawaban') not in pil:
                        masalah.append(f"{sid}: jawaban '{s.get('jawaban')}' "
                                       f"tidak ada di antara pilihannya")
                    if len(set(map(str, pil.values()))) != len(pil):
                        masalah.append(f"{sid}: ada dua pilihan yang isinya sama")
                if 'rubrik' in s:
                    masalah.append(f"{sid}: metode Otomatis tetapi berubrik")
            else:
                rub = s.get('rubrik')
                if not isinstance(rub, list) or not rub or not all(rub):
                    masalah.append(f"{sid}: metode Orang tua tetapi rubriknya "
                                   f"kosong atau bukan daftar")
                if 'pilihan' in s:
                    masalah.append(f"{sid}: metode Orang tua tetapi berpilihan")
                if any('bagaimana gambar atau informasi yang ditampilkan digunakan' in str(r).lower()
                       for r in (rub or [])):
                    masalah.append(f"{sid}: kriteria alasan masih generik dan tidak memeriksa hubungan stimulus-jawaban")

            # D5: tidak boleh ada sisa rangka
            for kunci in ('pertanyaan', 'panduan', 'catatan'):
                nilai = s.get(kunci)
                if isinstance(nilai, str) and _POLA_RANGKA.search(nilai):
                    masalah.append(f"{sid}: field '{kunci}' masih berupa "
                                   f"rangka — {nilai[:60]!r}")
            if not s.get('panduan'):
                masalah.append(f"{sid}: panduan orang tua kosong")

            # D8: tidak menuntut bahan di luar teks dan gambar
            terbaca = ' '.join(str(s.get(f, '')) for f in _FIELD_TERBACA)
            terbaca += ' ' + ' '.join(str(r) for r in (s.get('rubrik') or []))
            for nama, pola in _POLA_LUAR_LINGKUP.items():
                ketemu = re.search(pola, terbaca, re.I)
                if ketemu:
                    masalah.append(
                        f"{sid}: teks soal menuntut {nama} "
                        f"({ketemu.group(0)!r}) — stimulus terbatas pada "
                        f"teks dan gambar")

            stimulus.add(s.get('stimulus'))

            # D7: keunikan isi di seluruh bank soal
            k = _kunci_isi(s)
            if k in isi_global:
                masalah.append(f"isi soal identik: {isi_global[k]} dan {sid}")
            else:
                isi_global[k] = sid

        # D1: sepuluh soal per jenis
        for j in G.JENIS_SOAL:
            n = len(per_jenis.get(j, []))
            if n != SOAL_PER_JENIS:
                masalah.append(f"{i}/{j}: {n} soal, harap {SOAL_PER_JENIS}")

        # D6: jenis stimulus seragam di seluruh 40 soal satu indikator
        if len(stimulus) > 1:
            masalah.append(f"{i}: jenis stimulus tidak seragam — "
                           f"{sorted(map(str, stimulus))}")
    return masalah


def periksa_berkas(cfg=None):
    """Periksa invarian pada berkas soal yang sudah tersimpan di cakram."""
    cfg = cfg or G.load_config()
    data, masalah = {}, []
    for i in sorted(cfg['indicators']):
        p = G.SOAL_DIR / f"{i}.json"
        if not p.exists():
            masalah.append(f"{i}: berkas soal belum ada")
            continue
        d = json.loads(p.read_text(encoding='utf-8'))
        if 'kategori_kecakapan' in d:
            masalah.append(f"{i}: kategori_kecakapan masih tercatat pada tingkat berkas")
        soal_data = d.get('soal', [])
        metode = {s.get('metode_penilaian') for s in soal_data}
        ringkasan = (next(iter(metode)) if len(metode) == 1 else 'Bervariasi')
        if d.get('metode_penilaian') != ringkasan:
            masalah.append(f"{i}: ringkasan metode penilaian berkas tidak cocok "
                           "dengan metode pada setiap soal")
        data[i] = soal_data
    return masalah + periksa_hasil(data, cfg)


def laporkan(masalah, judul, batas=25):
    """Cetak ringkas; mengembalikan True bila tidak ada masalah."""
    if not masalah:
        print(f"  {judul}: bersih")
        return True
    print(f"  {judul}: {len(masalah)} masalah")
    for m in masalah[:batas]:
        print(f"    - {m}")
    if len(masalah) > batas:
        print(f"    ... dan {len(masalah) - batas} lagi")
    return False


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    print("Periksa config terhadap kode")
    ok1 = laporkan(periksa_config(), "config")
    print("Periksa berkas soal yang tersimpan")
    ok2 = laporkan(periksa_berkas(), "data")
    sys.exit(0 if (ok1 and ok2) else 1)

