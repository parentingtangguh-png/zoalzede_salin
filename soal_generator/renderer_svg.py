"""Legacy renderer for preview and migration of existing question banks.

New production illustrations are created by ChatGPT Sites and stored in each
question as an approved `ilustrasi_svg` artifact. This renderer remains for
questions that predate that asset workflow and for local QA previews.
"""
from __future__ import annotations

import html
import re
import xml.etree.ElementTree as ET

WIDTH, HEIGHT = 1200, 900
_COLORS = {
    'merah': '#e65353', 'biru': '#4c82d8', 'kuning': '#f2c94c',
    'hijau': '#46a66f', 'ungu': '#8d68c7', 'jingga': '#ee9847',
    'putih': '#ffffff', 'hitam': '#242a31', 'abu-abu': '#8b929a',
    'coklat': '#9a6745', 'pink': '#e58baa', 'biru muda': '#78c8e8',
}
_EMOJI = {
    'apel': '🍎', 'jeruk': '🍊', 'mangga': '🥭', 'pisang': '🍌',
    'bebek': '🦆', 'kupu-kupu': '🦋', 'kelereng': '🔵', 'pensil': '✏️',
    'buku': '📘', 'permen': '🍬', 'kue': '🍰', 'coklat': '🍫',
    'penghapus': '🧽', 'koin': '🪙', 'bola': '⚽', 'bintang': '⭐',
    'hati': '❤️', 'daun': '🍃', 'mobil': '🚗', 'topi': '👒',
}


def _e(value):
    return html.escape(str(value), quote=True)


def _text(x, y, value, size=36, anchor='middle', weight='600', fill='#242a31'):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
            f'font-family="Arial, sans-serif" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}">{_e(value)}</text>')


def _rect(x, y, w, h, fill='#fff', stroke='#39424e', sw=3, rx=12):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def _line(x1, y1, x2, y2, stroke='#39424e', sw=5, dash=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ''
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{stroke}" stroke-width="{sw}"{extra}/>')


def _circle(cx, cy, r, fill='#fff', stroke='#39424e', sw=3):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"/>')


def _wrap(value, limit=54):
    words = str(value).split()
    lines, current = [], ''
    for word in words:
        if len(current) + len(word) + bool(current) > limit:
            lines.append(current)
            current = word
        else:
            current = f'{current} {word}'.strip()
    if current:
        lines.append(current)
    return lines or ['']


def _text_panel(value, title='Stimulus'):
    out = [_rect(95, 150, 1010, 600, '#ffffff', '#536273', 4, 22),
           _text(600, 215, title, 34, weight='700')]
    lines = _wrap(value, 48)
    step = 54 if len(lines) < 8 else 42
    y0 = 365 - (len(lines) - 1) * step / 2
    for i, line in enumerate(lines):
        out.append(_text(600, int(y0 + i * step), line, 38 if step == 54 else 30))
    return out


def _choice_cards(options):
    out = []
    if not isinstance(options, dict):
        return out
    values = list(options.items())[:3]
    for i, (label, value) in enumerate(values):
        x = 135 + i * 315
        out.extend([_rect(x, 635, 270, 130, '#f8fafc', '#536273', 3, 14),
                    _circle(x + 38, 670, 23, '#e9eef5', '#536273', 2),
                    _text(x + 38, 680, str(label).upper(), 22),
                    _text(x + 135, 710, value, 27)])
    return out


def _cards(values, labels=None):
    values = list(values)
    count = max(len(values), 1)
    card_w = min(180, 1000 / count - 12)
    gap = 12
    total = count * card_w + (count - 1) * gap
    start = (WIDTH - total) / 2
    out = []
    for i, value in enumerate(values):
        x = start + i * (card_w + gap)
        out.append(_rect(round(x), 385, round(card_w), 125, '#ffffff', '#465466', 3, 12))
        out.append(_text(round(x + card_w / 2), 463, value, 40))
        if labels and i < len(labels):
            out.append(_text(round(x + card_w / 2), 550, labels[i], 23))
    return out


def _objects(count, noun, x0=150, y0=260, box_w=900):
    try:
        count = max(0, min(int(count), 40))
    except (TypeError, ValueError):
        count = 0
    emoji = _EMOJI.get(str(noun).lower(), '●')
    cols = min(10, max(1, count))
    rows = max(1, (count + cols - 1) // cols)
    dx = box_w / cols
    dy = min(100, 430 / rows)
    out = []
    for i in range(count):
        col, row = i % cols, i // cols
        cx, cy = x0 + dx * (col + .5), y0 + dy * (row + .5)
        out.extend([_circle(int(cx), int(cy), 31, '#f6f8fb', '#9aa6b2', 2),
                    _text(int(cx), int(cy + 11), emoji, 34)])
    return out


def _pattern(sequence, type_name='warna'):
    if isinstance(sequence, str):
        parts = [p.strip() for p in re.split(r'[,;]', sequence) if p.strip()]
    elif isinstance(sequence, list):
        parts = sequence
    else:
        parts = []
    if not parts:
        return []
    parts = parts[:12]
    size, gap = min(100, 920 / len(parts) - 8), 8
    total = len(parts) * size + (len(parts) - 1) * gap
    x0 = (WIDTH - total) / 2
    out = []
    for i, value in enumerate(parts):
        x = x0 + i * (size + gap)
        color = _COLORS.get(str(value).lower(), '#dfe6ee') if type_name == 'warna' else '#e9eef5'
        out.append(_rect(round(x), 360, round(size), round(size), color, '#526171', 2, 8))
        if type_name != 'warna':
            out.append(_text(round(x + size / 2), 420, value, 20))
    return out


def _table(rows, headers=('Kategori', 'Jumlah')):
    out = []
    x0, y0, row_h, col_w = 205, 225, 85, 390
    out.extend([_rect(x0, y0, col_w * 2, row_h * (len(rows) + 1), '#fff', '#465466', 3, 0),
                _rect(x0, y0, col_w, row_h, '#eaf0f6', '#465466', 2, 0),
                _rect(x0 + col_w, y0, col_w, row_h, '#eaf0f6', '#465466', 2, 0),
                _text(x0 + col_w / 2, y0 + 55, headers[0], 28),
                _text(x0 + col_w * 1.5, y0 + 55, headers[1], 28)])
    for i, row in enumerate(rows):
        y = y0 + row_h * (i + 1)
        out.extend([_rect(x0, y, col_w, row_h, '#fff', '#465466', 2, 0),
                    _rect(x0 + col_w, y, col_w, row_h, '#fff', '#465466', 2, 0),
                    _text(x0 + col_w / 2, y + 54, row[0], 27),
                    _text(x0 + col_w * 1.5, y + 54, row[1], 27)])
    return out


def _shape(name, x, y, size=130):
    cx, cy = x + size / 2, y + size / 2
    if name in ('lingkaran', 'bola'):
        return [_circle(int(cx), int(cy), int(size * .38), '#dce9f8', '#39424e', 4)]
    if name in ('segitiga', 'kerucut'):
        pts = f'{cx},{y+8} {x+size-8},{y+size-8} {x+8},{y+size-8}'
        return [f'<polygon points="{pts}" fill="#dce9f8" stroke="#39424e" stroke-width="4"/>']
    if name in ('persegi', 'kubus'):
        return [_rect(x + 16, y + 16, size - 32, size - 32, '#dce9f8', '#39424e', 4, 2)]
    if name in ('persegi panjang', 'balok'):
        return [_rect(x + 8, y + size * .22, size - 16, size * .56, '#dce9f8', '#39424e', 4, 2)]
    return [_circle(int(cx), int(cy), int(size * .35), '#f5f7fa', '#39424e', 4)]


def _canvas_shell(spec, body, quality):
    title = spec.get('template', 'Stimulus').replace('_', ' ')
    # Deskripsi pembuat tidak diteruskan ke aksesibilitas gambar karena dapat
    # memuat urutan atau rincian yang menjawab pertanyaan secara langsung.
    desc = 'Gambar stimulus matematika.'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
            f'role="img" aria-labelledby="title desc" data-render-quality="{quality}" '
            f'data-source-hash="{_e(spec.get("source_hash", ""))}">'
            f'<title id="title">{_e(title)}</title><desc id="desc">{_e(desc)}</desc>'
            f'<rect width="100%" height="100%" fill="#ffffff"/>'
            f'<g>{"".join(body)}</g></svg>')


def render_svg(spec):
    """Render pratinjau SVG yang deterministik; unsupported template ditandai REVIEW."""
    t, d = spec['template'], spec.get('data', {})
    body, quality = [], 'template'

    # Teks cerita dan stimulus berbasis teks.
    if t in {'teks_cerita', 'teks_cerita_tulis', 'teks_cerita_nonrutin', 'teks_pecahan'}:
        body = _text_panel(d.get('teks', ''), 'Informasi pada stimulus')
    elif t in {'kartu_angka_tersebar'}:
        body = _cards(d.get('kartu', []))
    elif t in {'angka_tunggal'}:
        body = _cards([d.get('n', '')], [d.get('media', '')])
    elif t in {'perbandingan_angka'}:
        body = _cards([d.get('a', ''), '___', d.get('b', '')])
    elif t in {'urutan_angka'}:
        body = _cards(d.get('angka', []))
    elif t in {'kalimat_operasi', 'kalimat_nb_operasi', 'kalimat_bersesuaian'}:
        body = _text_panel(d.get('kalimat', ''), 'Kalimat matematika')
        if t == 'kalimat_bersesuaian':
            body += _choice_cards(d.get('pilihan'))
    elif t == 'kalimat_kotak':
        body = []
        if d.get('cerita'):
            body += _text_panel(d['cerita'], 'Cerita')
        body += _text_panel(d.get('teks', ''), 'Kalimat matematika')
    elif t == 'nama_bilangan':
        shown = d.get('nama', d.get('n', ''))
        body = _text_panel(shown, 'Nama atau lambang bilangan')
    elif t in {'number_bond'}:
        body = [_circle(600, 260, 72, '#f6f8fb'), _text(600, 275, d.get('total', ''), 42),
                _line(560, 325, 420, 470), _line(640, 325, 780, 470),
                _circle(420, 535, 68, '#f6f8fb'), _circle(780, 535, 68, '#f6f8fb'),
                _text(420, 550, d.get('bagian_a', ''), 38), _text(780, 550, '___', 38)]
    elif t in {'neraca_seimbang', 'neraca_operasi', 'neraca_miring', 'dua_neraca', 'neraca_satuan'}:
        left = d.get('nilai_kiri', d.get('kiri', d.get('benda', '')))
        right = d.get('nilai_kanan', d.get('kanan', d.get('n_satuan', '')))
        balanced = d.get('seimbang', d.get('setara', True))
        angle = 0 if balanced else 7
        body = [_line(600, 315, 600, 610), _line(325, 610, 875, 610),
                f'<line x1="330" y1="410" x2="870" y2="{410+angle*8}" stroke="#39424e" stroke-width="12"/>',
                _line(390, 410, 390, 520), _line(810, 410+angle*8, 810, 520),
                _text(390, 570, left, 30), _text(810, 570, right, 30)]
    elif t in {'pola_visual', 'pola_salin', 'pola_lanjut', 'atribut_lanjut', 'pola_lengkap', 'atribut_pola'}:
        sequence = d.get('pola') or d.get('contoh_pola', '')
        body = _pattern(sequence, d.get('jenis_unsur', 'warna'))
        if d.get('pilihan'):
            body += _choice_cards(d['pilihan'])
    elif t == 'pola_buat':
        body = _text_panel(d.get('aturan', ''), 'Aturan pola')
        body += _pattern(d.get('unsur_tersedia', []), d.get('jenis_unsur', 'warna'))
    elif t in {'kumpulan_benda', 'subitasi'}:
        body = _objects(d.get('n', 0), d.get('benda', 'benda'))
    elif t == 'sortir_atribut':
        cats = d.get('kategori', [])
        body = []
        for i, cat in enumerate(cats[:4]):
            x = 125 + i * 245
            body += [_rect(x, 590, 210, 150, '#f8fafc', '#536273', 3, 14),
                     _text(x + 105, 675, cat, 25)]
        target = cats[0] if cats else ''
        body += [_circle(600, 330, 85, '#f3f6fa', '#536273', 3),
                 _text(600, 340, d.get('benda', '●'), 28),
                 _text(600, 470, f"{d.get('atribut', '')}: {target}", 25)]
    elif t == 'sortir_kategori':
        cats = d.get('kategori', [])
        target = d.get('target', '')
        body = []
        for i, cat in enumerate(cats[:4]):
            x = 120 + i * 245
            body += [_rect(x, 570, 215, 155, '#f8fafc', '#536273', 3, 14),
                     _text(x + 107, 660, cat, 24)]
        body += [_circle(600, 320, 72, '#e9eef5', '#536273', 3),
                 _text(600, 330, d.get('anggota', target), 25)]
    elif t == 'perbandingan':
        body = [_text(340, 180, 'Kumpulan kiri', 30), _text(860, 180, 'Kumpulan kanan', 30)]
        body += _objects(d.get('n_kiri', 0), d.get('benda_kiri', 'benda'), 130, 260, 440)
        body += _objects(d.get('n_kanan', 0), d.get('benda_kanan', 'benda'), 630, 260, 440)
    elif t in {'dua_kumpulan_operasi', 'kumpulan_coret', 'kumpulan_kartu'}:
        if t == 'dua_kumpulan_operasi':
            body = [_text(360, 190, d.get('benda_kiri', 'Kiri'), 28),
                    _text(840, 190, d.get('benda_kanan', 'Kanan'), 28)]
            body += _objects(d.get('a', 0), d.get('benda_kiri', 'benda'), 130, 260, 430)
            body += _objects(d.get('b', 0), d.get('benda_kanan', 'benda'), 640, 260, 430)
        else:
            noun = d.get('benda', d.get('benda_kiri', 'benda'))
            amount = d.get('n', d.get('jumlah_awal', d.get('a', 0)))
            body = _objects(amount, noun)
            if t == 'kumpulan_coret':
                crossed = min(int(d.get('jumlah_coret', 0) or 0), int(amount or 0))
                for i in range(crossed):
                    col, row = i % 10, i // 10
                    cx, cy = 195 + col * 90, 315 + row * 100
                    body.append(_line(cx - 24, cy - 24, cx + 24, cy + 24, '#d44c4c', 6))
                    body.append(_line(cx - 24, cy + 24, cx + 24, cy - 24, '#d44c4c', 6))
        if d.get('pilihan'):
            body += _choice_cards(d['pilihan'])
    elif t == 'pecahan_kumpulan':
        total = max(0, min(int(d.get('n', 0) or 0), 40))
        groups = max(1, min(int(d.get('pembagi', 2) or 2), 4))
        same = bool(d.get('sama_banyak', True))
        body = []
        x0, w = 100, 250
        counts = [total // groups] * groups
        for i in range(total % groups):
            counts[i] += 1
        if not same and groups > 1 and total > 1 and len(set(counts)) == 1:
            counts[0] += 1
            counts[-1] -= 1
        for g in range(groups):
            x = x0 + g * 270
            body.append(_rect(x, 230, w, 460, '#f8fafc', '#536273', 3, 16))
            body.append(_text(x + w / 2, 280, f'Kelompok {g+1}', 24))
            for j in range(max(0, counts[g])):
                cx = x + 42 + (j % 4) * 54
                cy = 340 + (j // 4) * 60
                body.append(_circle(cx, cy, 16, '#9fc0e8', '#536273', 2))
    elif t == 'nilai_tempat_blok':
        body = []
        groups = d.get('bagian')
        if isinstance(groups, list) and groups:
            for i, value in enumerate(groups[:5]):
                x = 150 + i * 190
                body += [_rect(x, 330, 150, 180, '#f7f9fb', '#536273', 3, 12),
                         _text(x + 75, 430, value, 38)]
            body.append(_text(600, 580, '+  →  ?', 42))
        else:
            p, s = int(d.get('puluhan', 0) or 0), int(d.get('satuan', 0) or 0)
            for i in range(min(p, 9)):
                x = 230 + i * 65
                body.append(_rect(x, 310, 45, 210, '#dce9f8', '#536273', 2, 3))
            for i in range(min(s, 9)):
                x = 230 + i * 65
                body.append(_rect(x, 560, 45, 45, '#f7d98a', '#536273', 2, 3))
            body += [_text(600, 275, 'Puluhan', 26), _text(600, 650, 'Satuan', 26)]
    elif t in {'data_turus', 'data_piktogram', 'turus_piktogram'}:
        rows = list(zip(d.get('kategori', []), d.get('jumlah', [])))
        body = _table(rows)
    elif t in {'tabel_nilai_tempat'}:
        body = _table([('Puluhan', d.get('puluhan', '')), ('Satuan', d.get('satuan', ''))], ('Tempat', 'Nilai'))
    elif t in {'perbandingan_panjang', 'pengukuran_acuan', 'pengukuran_hitung'}:
        body = []
        if t == 'perbandingan_panjang':
            pairs = [(d.get('benda_a', ''), d.get('panjang_a', 1)),
                     (d.get('benda_b', ''), d.get('panjang_b', 1))]
            scale = max(1, max(float(v or 1) for _, v in pairs))
            for i, (label, amount) in enumerate(pairs):
                y = 320 + i * 180
                body += [_text(145, y + 40, label, 26, anchor='start'),
                         _rect(330, y, max(90, int(660 * float(amount or 1) / scale)), 70, '#9fc0e8', '#536273', 2, 6)]
        elif t == 'pengukuran_acuan':
            for i, (label, amount) in enumerate(((d.get('benda_a', ''), d.get('n_satuan_a', 0)),
                                                  (d.get('benda_b', ''), d.get('n_satuan_b', 0)))):
                y = 315 + i * 180
                body.append(_text(160, y + 35, label, 26, anchor='start'))
                for j in range(min(int(amount or 0), 12)):
                    body.append(_rect(340 + j * 62, y, 54, 55, '#e8eff7', '#536273', 2, 5))
                    body.append(_text(367 + j * 62, y + 37, d.get('acuan', '1'), 19))
        else:
            body = _text_panel(f"{d.get('benda', '')} — acuan: {d.get('satuan', '')}", 'Pengukuran')
            if d.get('n_satuan'):
                body += _cards([d.get('n_satuan')], [d.get('satuan', '')])
    elif t == 'pengukuran_cara':
        body = []
        options = d.get('pilihan') or {
            'a': d.get('cara_benar', ''),
            'b': (d.get('cara_pembanding') or [''])[0],
            'c': (d.get('cara_pembanding') or ['', ''])[1],
        }
        for i, (label, value) in enumerate(list(options.items())[:3]):
            x = 95 + i * 350
            body += [_rect(x, 240, 320, 440, '#fafbfd', '#536273', 3, 16),
                     _text(x + 160, 295, str(label).upper(), 26)]
            for j, line in enumerate(_wrap(value, 24)[:8]):
                body.append(_text(x + 160, 365 + j * 42, line, 21))
            body.append(_line(x + 35, 590, x + 285, 590, '#4c82d8', 8))
    elif t in {'bangun_koleksi', 'bangun_ruang_koleksi'}:
        n = min(int(d.get('jumlah', 6) or 6), 12)
        target = min(int(d.get('n_target', 1) or 1), n)
        kriteria = str(d.get('kriteria', 'persegi'))
        body = []
        for i in range(n):
            x, y = 140 + (i % 4) * 245, 190 + (i // 4) * 230
            shape = 'persegi' if i < target else ['lingkaran', 'segitiga', 'persegi panjang'][i % 3]
            body.extend(_shape(shape, x, y, 120))
        body.append(_text(600, 760, f'Kriteria: {kriteria}', 26))
    elif t == 'bangun_susun':
        n = min(int(d.get('jumlah_komponen', 2) or 2), 6)
        component = d.get('bangun_komponen', 'segitiga')
        for i in range(n):
            body.extend(_shape(str(component), 170 + i * 145, 320, 110))
        body += [_text(600, 560, 'Gabungkan keping', 28), _text(600, 650, '?', 48)]
    elif t == 'bangun_bagi':
        shape = d.get('bangun_awal', 'persegi')
        body = _shape(str(shape), 480, 240, 240)
        cuts = max(1, int(d.get('jumlah_bagian', 2) or 2))
        for i in range(1, cuts):
            y = 240 + 240 * i / cuts
            body.append(_line(490, int(y), 710, int(y), '#d34c4c', 4, '12 8'))
        body.append(_text(600, 600, f'{cuts} bagian', 29))
    elif t == 'durasi_aktivitas':
        a, b = int(d.get('durasi_a', 1) or 1), int(d.get('durasi_b', 1) or 1)
        scale = max(a, b, 1)
        body = []
        for i, (name, val) in enumerate(((d.get('aktivitas_a', ''), a), (d.get('aktivitas_b', ''), b))):
            y = 300 + i * 200
            body += [_text(130, y + 35, name, 26, anchor='start'),
                     _rect(340, y, int(700 * val / scale), 75, '#a9c9ec', '#536273', 2, 7),
                     _text(1070, y + 42, f'{val} menit', 25, anchor='end')]
    elif t in {'perkiraan_panjang', 'perkiraan_berat'}:
        body = [_text(600, 300, d.get('benda', 'benda'), 34),
                _line(280, 420, 810, 420, '#536273', 12),
                _text(865, 435, 'acuan', 24, anchor='start'),
                _rect(850, 390, 80, 60, '#f3d67a', '#536273', 2, 8)]
    elif t in {'bangun_datar_grid', 'bangun_ruang_grid'}:
        shapes = d.get('urutan_bangun', d.get('bangun', []))
        if isinstance(shapes, str):
            shapes = [shapes]
        if not shapes:
            shapes = ['persegi', 'segitiga', 'lingkaran', 'persegi panjang']
        for i, shape in enumerate(shapes[:4]):
            x, y = 300 + (i % 2) * 360, 230 + (i // 2) * 300
            body.extend(_shape(str(shape), x, y, 145))
            body.append(_text(x + 72, y + 180, shape, 24))
    elif t in {'benda_bangun_datar', 'bangun_ruang_benda'}:
        shape = d.get('bangun', 'benda')
        body = _shape(str(shape), 510, 280, 180)
        body.append(_text(600, 540, d.get('benda', shape), 34))
    elif t in {'pecahan_benda', 'pecahan_gambar_tulis'}:
        divider = int(d.get('pembagi', 2) or 2)
        shape = d.get('bentuk', 'lingkaran')
        body = _shape(str(shape), 510, 310, 180)
        body += [_line(600, 310, 600, 490, '#d14b4b', 5)]
        if d.get('bagian_diarsir'):
            body.append(_text(600, 600, 'Bagian diarsir', 28))
        body.append(_text(600, 700, f'{divider} bagian', 30))
    elif t in {'bangun_berlabel', 'bangun_ruang_berlabel', 'bangun_ruang_detail', 'bangun_ruang_ciri'}:
        shape = d.get('bangun', 'persegi')
        body = _shape(str(shape), 510, 280, 180)
        if t == 'bangun_ruang_ciri':
            body += [_text(600, 185, d.get('ciri', ''), 28)]
        if d.get('pilihan'):
            body += _choice_cards(d['pilihan'])
    elif t in {'denah_grid', 'posisi_relatif'}:
        n = 4
        x0, y0, cell = 320, 180, 140
        for row in range(n):
            for col in range(n):
                body.append(_rect(x0 + col * cell, y0 + row * cell, cell, cell, '#fff', '#83909e', 2, 0))
        body.append(_text(x0 + cell / 2, y0 + cell / 2 + 14, '★', 36))
    else:
        # Jangan mengklaim pratinjau ini sebagai render stimulus yang layak.
        body = _text_panel(spec.get('deskripsi_gambar', ''), 'Pratinjau spesifikasi — perlu template')
        quality = 'review-required'

    if not body:
        body = _text_panel(spec.get('deskripsi_gambar', ''), 'Pratinjau spesifikasi — perlu template')
        quality = 'review-required'
    return _canvas_shell(spec, body, quality)


def validate_svg(svg, spec):
    """Pemeriksaan teknis SVG; tidak menggantikan pemeriksaan visual manusia."""
    problems = []
    if not svg.startswith('<svg '):
        problems.append('akar SVG tidak ditemukan')
    try:
        root = ET.fromstring(svg)
        if root.attrib.get('viewBox') != f'0 0 {WIDTH} {HEIGHT}':
            problems.append('viewBox SVG tidak sesuai ukuran renderer')
    except ET.ParseError as exc:
        problems.append(f'SVG tidak valid: {exc}')
    if 'data-source-hash="' + str(spec.get('source_hash', '')) + '"' not in svg:
        problems.append('hash sumber tidak tertanam pada SVG')
    if 'Gambar stimulus matematika.' not in svg:
        problems.append('label aksesibilitas generik tidak ditemukan')
    if 'review-required' in svg:
        problems.append('template visual belum ditangani khusus; wajib tinjauan')
    return problems


def validate_generated_svg(svg):
    """Validate an SVG supplied by ChatGPT Sites before it becomes a Pages asset."""
    problems = []
    if not isinstance(svg, str) or not svg.strip():
        return ['ilustrasi_svg kosong atau bukan teks']
    if re.search(r'<!\s*(?:DOCTYPE|ENTITY)', svg, re.I):
        return ['ilustrasi_svg tidak boleh memuat deklarasi DOCTYPE/ENTITY']
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as exc:
        return [f'ilustrasi_svg bukan XML/SVG valid: {exc}']

    if root.tag.rsplit('}', 1)[-1].lower() != 'svg':
        problems.append('elemen akar ilustrasi_svg bukan <svg>')
    view_box = root.attrib.get('viewBox') or root.attrib.get('viewbox')
    if not view_box:
        problems.append('ilustrasi_svg tidak memiliki viewBox yang responsif')
    else:
        try:
            values = [float(value) for value in re.split(r'[ ,]+', view_box.strip())]
            if len(values) != 4:
                raise ValueError('viewBox harus memiliki empat angka')
            width, height = values[2:]
            if width <= 0 or height <= 0 or abs(width / height - 4 / 3) > 0.02:
                problems.append('rasio viewBox ilustrasi_svg harus 4:3')
        except (ValueError, TypeError):
            problems.append('viewBox ilustrasi_svg tidak valid')

    blocked_tags = {'script', 'foreignobject', 'iframe', 'object', 'embed'}
    for element in root.iter():
        tag = element.tag.rsplit('}', 1)[-1].lower()
        if tag in blocked_tags:
            problems.append(f'ilustrasi_svg memuat elemen terlarang <{tag}>')
        if tag == 'style':
            css = element.text or ''
            if '@import' in css.lower():
                problems.append('ilustrasi_svg memuat stylesheet eksternal')
            for target in re.findall(r'url\(\s*([^)]*)\)', css, re.I):
                if not target.strip().strip("\"'").startswith('#'):
                    problems.append('ilustrasi_svg memuat URL eksternal pada stylesheet')
        for attr, value in element.attrib.items():
            name = attr.rsplit('}', 1)[-1].lower()
            value = value.strip()
            if name.startswith('on'):
                problems.append(f'ilustrasi_svg memuat atribut event {name}')
            elif name in {'href', 'src'} and value and not value.startswith('#'):
                problems.append(f'ilustrasi_svg memuat rujukan eksternal pada {name}')
            elif 'url(' in value.lower() and not re.fullmatch(r'.*url\(\s*["\']?#[-\w]+["\']?\s*\).*', value, re.I):
                problems.append(f'ilustrasi_svg memuat URL eksternal pada atribut {name}')
    return sorted(set(problems))

