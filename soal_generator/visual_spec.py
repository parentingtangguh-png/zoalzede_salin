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
    if soal_type == 'c_multiplicative_patterns':
        import re
        teks = str(item.get('teks', ''))
        m = re.fullmatch(
            r'Buat barisan bilangan: mulai dari (\d+), aturan: dikali (\d+)\.',
            teks)
        if m:
            awal, faktor = map(int, m.groups())
            source = {
                'pola_bilangan': {
                    'jumlah_suku': 5,
                    'angka_awal': awal,
                    'operasi': 'perkalian',
                    'faktor': faktor,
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

