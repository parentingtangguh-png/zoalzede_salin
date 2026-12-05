"""Shared builder for the derived per-question visual specification."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

SCHEMA_VERSION = '1.0'
RENDERER_VERSION = '1.3'
ASSET_FIELDS = ('benda', 'benda_kiri', 'benda_kanan', 'benda_a', 'benda_b',
                'bangun', 'bangun_awal', 'bangun_komponen')
_FIELDS_PATH = Path(__file__).resolve().with_name('visual_fields.json')
VISUAL_FIELDS = json.loads(_FIELDS_PATH.read_text(encoding='utf-8'))


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def source_hash(item, indicator_id):
    # Field turunan dikecualikan agar hash tidak melingkar dan tetap stabil.
    source_item = {k: v for k, v in item.items()
                   if k not in ('spesifikasi_visual', 'prompt_gambar', 'prompt_gambar_hash', 'prompt_aset',
                                'ilustrasi_svg', 'ilustrasi_svg_source_hash',
                                'status_visual')}
    payload = {'item': source_item, 'indicator_id': indicator_id,
               'spec_schema': SCHEMA_VERSION, 'renderer': RENDERER_VERSION}
    return hashlib.sha256(_canonical(payload).encode('utf-8')).hexdigest()


def build_image_prompt(item):
    """Prompt ilustrasi lengkap yang disimpan sebagai atribut turunan per soal."""
    description = str(item.get('deskripsi_gambar') or '').strip()
    if not description:
        raise ValueError(f"Soal {item.get('id', '(tanpa ID)')} tidak memiliki deskripsi_gambar")
    return (
        'Buat ilustrasi stimulus matematika anak SD dalam gaya vektor editorial '
        'yang cerah, rapi, dan ramah anak. Gunakan bentuk utuh yang mudah dikenali, '
        'garis tegas membulat, palet warna konsisten, komposisi seimbang, dan latar '
        'terang sederhana. Adegan harus memuat tepat isi berikut: '
        f'{description} '
        'Ikuti angka, teks, jumlah, susunan, dan hubungan visual persis seperti '
        'deskripsi. Jangan menambah objek, angka, simbol, label, dekorasi, atau '
        'petunjuk yang tidak disebutkan. Jangan tampilkan pertanyaan, instruksi, '
        'panduan orang tua, kunci jawaban, atau tanda yang membocorkan jawaban. '
        'Rasio gambar 4:3.'
    )


def image_prompt_hash(item):
    """Hash the prompt stored on a question, or build it before first save."""
    prompt = item.get('prompt_gambar')
    if not isinstance(prompt, str) or not prompt.strip():
        prompt = build_image_prompt(item)
    return hashlib.sha256(prompt.encode('utf-8')).hexdigest()


def build_asset_prompts(item):
    """Prompt aset pakai ulang yang relevan untuk satu soal."""
    assets = sorted({item[key].strip() for key in ASSET_FIELDS
                     if isinstance(item.get(key), str) and item[key].strip()},
                    key=str.casefold)
    return [
        {
            'aset': asset,
            'prompt': (f"Buat satu aset ilustrasi pakai ulang untuk '{asset}': "
                       'satu objek utuh, terpusat, gaya vektor bersih, bentuk mudah '
                       'dikenali anak SD, latar transparan. Jangan tambahkan tulisan, '
                       'angka, label, objek lain, atau penanda jawaban.'),
        }
        for asset in assets
    ]


def build_visual_spec(indicator_id, soal_type, item):
    allowed = VISUAL_FIELDS.get(soal_type)
    if allowed is None:
        raise ValueError(f"Belum ada aturan field visual untuk soal_type '{soal_type}'")
    source = {key: item[key] for key in allowed if key in item}
    if soal_type == 'c_lcm_gcf_problems':
        import re
        teks = str(item.get('teks', ''))
        interval = re.fullmatch(
            r'(?P<tokoh>\w+) menyalakan (?P<objek_a>(?:bel|lampu) [AB]) setiap (?P<interval_a>\d+) menit dan (?P<objek_b>(?:bel|lampu) [AB]) setiap (?P<interval_b>\d+) menit\. Jika keduanya dinyalakan bersamaan, setelah berapa menit keduanya akan menyala bersama untuk pertama kali\?',
            teks)
        kumpulan = re.fullmatch(
            r'(?P<tokoh>\w+) punya (?P<jumlah_merah>\d+) (?P<benda_merah>bel|lampu) merah dan (?P<jumlah_putih>\d+) (?P<benda_putih>bel|lampu) putih\. Ia ingin membagi ke dalam kelompok sama rata sebanyak mungkin\. Berapa kelompok paling banyak yang bisa dibuat\?',
            teks)
        if interval:
            d = interval.groupdict()
            source = {
                'sinyal_berulang': {
                    'tokoh': d['tokoh'],
                    'alat_a': d['objek_a'],
                    'interval_a_menit': int(d['interval_a']),
                    'alat_b': d['objek_b'],
                    'interval_b_menit': int(d['interval_b']),
                },
            }
        elif kumpulan:
            d = kumpulan.groupdict()
            source = {
                'dua_kumpulan': {
                    'tokoh': d['tokoh'],
                    'merah': {'benda': d['benda_merah'], 'jumlah': int(d['jumlah_merah'])},
                    'putih': {'benda': d['benda_putih'], 'jumlah': int(d['jumlah_putih'])},
                },
            }
        elif '?' in teks:
            raise ValueError(f"Data c_lcm_gcf_problems belum dipetakan aman pada {item.get('id')}")
    if soal_type == 'c_place_value_1000000':
        import re
        teks = str(item.get('teks', ''))
        panduan = str(item.get('panduan', ''))
        m_tanda = re.fullmatch(r'Bilangan:\s*([\d.]+)\s*[—-]\s*angka\s+(\d+)\s+ditandai', teks)
        if m_tanda:
            m_posisi = re.search(r'angka\s+(\d+)\s*\(posisi\s+([^)]+)\)\s+ditandai', panduan, re.I)
            if not m_posisi or m_posisi.group(1) != m_tanda.group(2):
                raise ValueError(f"Posisi digit sasaran tidak konsisten pada {item.get('id')}")
            source = {
                'penandaan_digit': {
                    'bilangan': m_tanda.group(1),
                    'digit': int(m_tanda.group(2)),
                    'posisi_dari_kanan': m_posisi.group(2).strip(),
                },
            }
        else:
            m_posisi = re.fullmatch(r'Bilangan:\s*([\d.]+)\s*[—-]\s*posisi:\s*([^\n]+)', teks)
            if m_posisi:
                source = {
                    'penandaan_digit': {
                        'bilangan': m_posisi.group(1),
                        'posisi_dari_kanan': m_posisi.group(2).strip(),
                    },
                }
    if soal_type == 'c_equivalent_ratio_table':
        import re
        teks = str(item.get('teks', ''))
        m = re.fullmatch(r'Tabel rasio dasar (\d+):(\d+)\. Nilai kedua diketahui: (\d+)\.', teks)
        if m:
            a, b, known_second = map(int, m.groups())
            source = {
                'tabel_rasio': {
                    'baris_acuan': {'nilai_pertama': a, 'nilai_kedua': b},
                    'baris_target': {'nilai_pertama': None, 'nilai_kedua': known_second},
                    'posisi_kosong': 'nilai_pertama',
                },
            }
    if soal_type == 'c_unit_rate':
        import re
        teks = str(item.get('teks', ''))
        m = re.fullmatch(r'(\d+)\s+(.+?)\s+seharga\s+([\d,]+)\s+(rupiah|km|meter)\.', teks)
        if m:
            jumlah, objek, total, satuan = m.groups()
            source = {
                'data_satuan': {
                    'jumlah_objek': int(jumlah),
                    'objek': objek,
                    'total': int(total.replace(',', '')),
                    'satuan_total': satuan,
                },
            }
    return {
        'id': item['id'],
        'indikator_id': indicator_id,
        'template': soal_type,
        'stimulus': item.get('stimulus'),
        'data': source,
        'deskripsi_gambar': item.get('deskripsi_gambar', ''),
        'rasio': '4:3',
        'larangan': ['teks tugas', 'panduan orang tua', 'penanda kunci jawaban'],
        'spec_version': SCHEMA_VERSION,
        'source_hash': source_hash(item, indicator_id),
    }

