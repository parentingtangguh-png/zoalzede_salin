"""Checklist kelayakan soal dan spesifikasi terstruktur untuk visual stimulus.

Perintah:
  python visual_pipeline.py --audit-soal
  python visual_pipeline.py --buat-spesifikasi
  python visual_pipeline.py --audit-gambar

Status Lolos hanya dapat diberikan jika pemeriksaan otomatis bersih dan seluruh
cek semantik/tampilan yang memerlukan penilaian manusia sudah disetujui untuk
hash sumber yang sama. Modul ini tidak mengubah berkas soal.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from PIL import Image

import periksa
import generator as G
import renderer_svg as SVG

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / 'visual_review'
QUESTION_REVIEW = OUT / 'kelayakan_soal.jsonl'
IMAGE_REVIEW = OUT / 'kelayakan_gambar.jsonl'
VISUAL_SPECS = OUT / 'spesifikasi_visual.jsonl'
from visual_spec import (VISUAL_FIELDS, SCHEMA_VERSION, RENDERER_VERSION,
                         build_asset_prompts, build_visual_spec, source_hash)

ITEM_CHECKLIST = (
    'stimulus_memuat_informasi_yang_diperlukan',
    'pertanyaan_mengukur_indikator',
    'kunci_atau_rubrik_menilai_bukti_yang_tepat',
    'panduan_orang_tua_tidak_mengubah_tugas',
    'deskripsi_gambar_mewakili_stimulus_dengan_tepat',
    'tidak_menuntut_kemampuan_di_luar_indikator',
)
IMAGE_CHECKLIST = (
    'objek_dan_jumlah_sesuai_spesifikasi',
    'angka_dan_teks_tertulis_tepat',
    'susunan_dan_hubungan_visual_tepat',
    'tata_letak_terbaca_di_ukuran_tampilan',
    'tidak_membocorkan_jawaban',
    'gambar_mendukung_tugas_dan_indikator',
)


def _canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def load_bank():
    cfg = G.load_config()
    bank = []
    for indicator_id in sorted(cfg['indicators']):
        path = G.SOAL_DIR / f'{indicator_id}.json'
        if not path.exists():
            continue
        data = json.loads(path.read_text(encoding='utf-8'))
        soal_type = cfg['indicators'][indicator_id]['soal_type']
        for item in data.get('soal', []):
            bank.append((indicator_id, soal_type, item))
    return cfg, bank


def _item_auto_checks(indicator_id, soal_type, item):
    result = {}
    required = ('stimulus', 'pertanyaan', 'panduan', 'deskripsi_gambar',
                'kategori_kecakapan', 'metode_penilaian')
    result['field_wajib_lengkap'] = {
        'status': 'LOLOS' if all(item.get(k) not in (None, '') for k in required) else 'GAGAL',
        'jenis': 'otomatis',
    }
    desc = str(item.get('deskripsi_gambar') or '')
    result['deskripsi_tidak_kosong_dan_utuh'] = {
        'status': 'LOLOS' if desc.strip() and '...' not in desc and '…' not in desc else 'GAGAL',
        'jenis': 'otomatis',
    }
    visual_fields = VISUAL_FIELDS.get(soal_type)
    result['template_visual_dikenali'] = {
        'status': 'LOLOS' if visual_fields is not None else 'GAGAL',
        'jenis': 'otomatis',
    }
    result['metode_dan_bentuk_respons'] = {
        'status': 'LOLOS' if (
            (item.get('metode_penilaian') == 'Otomatis'
             and set(item.get('pilihan', {})) == {'a', 'b', 'c'}
             and item.get('jawaban') in item.get('pilihan', {}))
            or (item.get('metode_penilaian') == 'Orang tua'
                and isinstance(item.get('rubrik'), list) and bool(item['rubrik']))
        ) else 'GAGAL',
        'jenis': 'otomatis',
    }
    return result


def _read_human_reviews(path):
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding='utf-8'))


def _final_status(auto_checks, manual_checks, source_digest):
    if any(v['status'] == 'GAGAL' for v in auto_checks.values()):
        return 'GAGAL'
    manual = manual_checks.get('cek', {})
    if manual_checks.get('source_hash') != source_digest:
        return 'PERLU_DITINJAU'
    if all(manual.get(k) is True for k in ITEM_CHECKLIST):
        return 'LOLOS'
    if any(manual.get(k) is False for k in ITEM_CHECKLIST):
        return 'GAGAL'
    return 'PERLU_DITINJAU'


def build_question_checklist(indicator_id, soal_type, item, reviews, external_errors=()):
    digest = source_hash(item, indicator_id)
    auto = _item_auto_checks(indicator_id, soal_type, item)
    if external_errors:
        auto['validator_bank'] = {'status': 'GAGAL', 'jenis': 'otomatis',
                                  'temuan': list(external_errors)}
    manual = reviews.get(item['id'], {})
    manual_checks = {
        'source_hash': manual.get('source_hash'),
        'cek': {name: manual.get('cek', {}).get(name) for name in ITEM_CHECKLIST},
    }
    # Tidak menyatakan kelayakan semantik hanya dari pemeriksaan pola teks.
    return {
        'id': item['id'],
        'indikator_id': indicator_id,
        'source_hash': digest,
        'status': _final_status(auto, manual_checks, digest),
        'cek_otomatis': auto,
        'cek_semantik': {
            name: ('LOLOS' if manual_checks['cek'][name] is True else
                   'GAGAL' if manual_checks['cek'][name] is False else 'PERLU_DITINJAU')
            for name in ITEM_CHECKLIST
        },
    }


def build_image_checklist(spec, review=None):
    review = review or {}
    digest = spec['source_hash']
    same_source = review.get('source_hash') == digest
    cek = review.get('cek', {}) if same_source else {}
    svg_preview = OUT / 'preview' / f"{spec['id']}.svg"
    png_preview = OUT / 'pillow_blender' / f"{spec['id']}.png"
    png_manifest = png_preview.with_suffix('.json')
    preview = png_preview if png_preview.exists() else svg_preview
    rendered = preview.exists()
    auto_problems = []
    if png_preview.exists():
        try:
            manifest = json.loads(png_manifest.read_text(encoding='utf-8'))
            if manifest.get('source_hash') != digest:
                auto_problems.append('PNG dirender dari versi soal yang berbeda; render ulang diperlukan')
            with Image.open(png_preview) as image:
                image.verify()
                if image.format != 'PNG' or image.size != (1200, 900):
                    auto_problems.append(f'format/dimensi PNG tidak sesuai: {image.format}, {image.size}')
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            auto_problems.append(f'PNG atau manifest tidak valid: {exc}')
    elif svg_preview.exists():
        try:
            svg = svg_preview.read_text(encoding='utf-8')
            auto_problems = SVG.validate_svg(svg, spec)
        except (OSError, UnicodeError) as exc:
            auto_problems = [f'gagal membaca pratinjau SVG: {exc}']
    stale_only = bool(auto_problems) and all('versi soal yang berbeda' in x for x in auto_problems)
    auto_status = 'BELUM_DIRENDER' if not rendered else (
        'PERLU_DITINJAU' if stale_only else 'LOLOS' if not auto_problems else 'GAGAL')
    checks = {name: ('LOLOS' if cek.get(name) is True else
                     'GAGAL' if cek.get(name) is False else 'PERLU_DITINJAU')
              for name in IMAGE_CHECKLIST}
    if auto_status == 'GAGAL' or 'GAGAL' in checks.values():
        status = 'GAGAL'
    elif (auto_status == 'LOLOS' and same_source
          and all(x == 'LOLOS' for x in checks.values())):
        status = 'LOLOS'
    else:
        status = 'PERLU_DITINJAU'
    return {
        'id': spec['id'], 'source_hash': digest, 'renderer_version': RENDERER_VERSION,
        'gambar_dirender': rendered,
        'pratinjau_svg': str(svg_preview.relative_to(BASE)) if svg_preview.exists() else None,
        'pratinjau_png': str(png_preview.relative_to(BASE)) if png_preview.exists() else None,
        'cek_teknis_renderer': {'status': auto_status, 'temuan': auto_problems},
        'status': status,
        'cek': checks,
    }


def _write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(_canonical(row) + '\n' for row in rows), encoding='utf-8')


def run_audit_soal():
    cfg, bank = load_bank()
    errors = periksa.periksa_berkas(cfg)
    errors_by_id = {}
    for error in errors:
        ids = re.findall(r'SOA-[A-Z0-9.-]+-(?:DIA|PGT|PYN|CU)-\d{2}', error)
        for sid in ids:
            errors_by_id.setdefault(sid, []).append(error)
        # Error tingkat indikator memengaruhi semua soal turunannya.
        m = re.search(r'(IDR-[A-Z0-9.-]+-KM\d+-I\d+)', error)
        if m:
            iid = m.group(1)
            for bank_iid, _, item in bank:
                if bank_iid == iid:
                    errors_by_id.setdefault(item['id'], []).append(error)
    reviews = _read_human_reviews(OUT / 'review_soal.json')
    rows = [build_question_checklist(i, st, item, reviews,
                                     errors_by_id.get(item['id'], ()))
            for i, st, item in bank]
    _write_jsonl(QUESTION_REVIEW, rows)
    counts = {key: sum(1 for row in rows if row['status'] == key)
              for key in ('LOLOS', 'PERLU_DITINJAU', 'GAGAL')}
    return len(errors), counts, len(bank)


def run_specs():
    _, bank = load_bank()
    specs = [build_visual_spec(i, st, item) for i, st, item in bank]
    _write_jsonl(VISUAL_SPECS, specs)
    return len(specs), sorted({s['template'] for s in specs})


def run_audit_gambar():
    _, bank = load_bank()
    reviews = _read_human_reviews(OUT / 'review_gambar.json')
    rows = [build_image_checklist(build_visual_spec(i, st, item), reviews.get(item['id']))
            for i, st, item in bank]
    _write_jsonl(IMAGE_REVIEW, rows)
    counts = {key: sum(1 for row in rows if row['status'] == key)
              for key in ('LOLOS', 'PERLU_DITINJAU', 'GAGAL')}
    return counts, len(rows)


def run_asset_prompts():
    _, bank = load_bank()
    by_asset = {}
    for _, _, item in bank:
        for prompt in build_asset_prompts(item):
            by_asset[prompt['aset']] = {
                **prompt,
                'status': 'PERLU_DITINJAU',
            }
    prompts = [by_asset[name] for name in sorted(by_asset, key=str.casefold)]
    _write_jsonl(OUT / 'prompt_aset.jsonl', prompts)
    return len(prompts)


def run_render(item_id, output_path):
    cfg, bank = load_bank()
    match = next(((i, st, item) for i, st, item in bank if item['id'] == item_id), None)
    if match is None:
        raise ValueError(f"ID soal tidak ditemukan: {item_id}")
    indicator_id, soal_type, item = match
    spec = build_visual_spec(indicator_id, soal_type, item)
    svg = SVG.render_svg(spec)
    problems = SVG.validate_svg(svg, spec)
    target = Path(output_path) if output_path else OUT / 'preview' / f'{item_id}.svg'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(svg, encoding='utf-8')
    print(f"Pratinjau: {target}")
    if problems:
        print('Status: PERLU_DITINJAU')
        for problem in problems:
            print(f'  - {problem}')
    else:
        print('Status render teknis: OK; pemeriksaan visual manusia tetap diperlukan.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit-soal', action='store_true')
    parser.add_argument('--buat-spesifikasi', action='store_true')
    parser.add_argument('--audit-gambar', action='store_true')
    parser.add_argument('--buat-prompt-aset', action='store_true')
    parser.add_argument('--render', metavar='ID_SOAL')
    parser.add_argument('--output', help='jalur SVG pratinjau; default ke visual_review/preview')
    args = parser.parse_args()
    if not any((args.audit_soal, args.buat_spesifikasi, args.audit_gambar,
                args.buat_prompt_aset, args.render)):
        parser.error('pilih minimal satu perintah')
    sys.stdout.reconfigure(encoding='utf-8')
    if args.audit_soal:
        errors, counts, total = run_audit_soal()
        print(f'Audit soal: {total} butir; kesalahan validator existing: {errors}; status: {counts}')
        print(f'Checklist: {QUESTION_REVIEW}')
    if args.buat_spesifikasi:
        total, templates = run_specs()
        print(f'Spesifikasi visual dibuat: {total} butir, {len(templates)} template')
        print(f'File: {VISUAL_SPECS}')
    if args.audit_gambar:
        counts, total = run_audit_gambar()
        print(f'Audit gambar: {total} butir; status: {counts}')
        print(f'Checklist: {IMAGE_REVIEW}')
    if args.buat_prompt_aset:
        total = run_asset_prompts()
        print(f'Prompt aset bersama dibuat: {total}; semuanya berstatus PERLU_DITINJAU')
        print(f'File: {OUT / "prompt_aset.jsonl"}')
    if args.render:
        run_render(args.render, args.output)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
