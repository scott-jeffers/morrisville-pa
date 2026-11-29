"""Builds the homeowner guide section of index.html from the data below.
Illustrations are original inline SVG so they inherit the page fonts.
Run: python3 tools/build_guides.py  (rewrites the block between GUIDES markers)."""
import html, pathlib, re

INK = '#132430'; WATER = '#2f86c0'; WATER_L = '#a9d6ee'; SOIL = '#cdb48a'; SOIL_D = '#a88f66'
GRASS = '#6f9a4c'; WALL = '#e4e9ec'; WALL_D = '#b9c4ca'; RED = '#b33a2b'; SUN = '#f2c14e'; SKY = '#f3f8fa'; GRAVEL = '#9aa1a6'
ROOF = '#55636d'; TRIM = '#fbfbfa'

_n = [0]
def svg(body, title):
    _n[0] += 1; k = _n[0]
    return (f'<svg viewBox="0 0 320 200" role="img" aria-label="{html.escape(title)}" class="ill" font-family="Public Sans, system-ui, sans-serif">'
            f'<defs><marker id="ah{k}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">'
            f'<path d="M0 1L9 5L0 9z" fill="context-stroke"/></marker>'
            f'<linearGradient id="sky{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e8f2f7"/><stop offset="1" stop-color="#f8fbfc"/></linearGradient>'
            f'<linearGradient id="soil{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d3bb92"/><stop offset="1" stop-color="#b99d70"/></linearGradient>'
            f'<filter id="sh{k}" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="1.5" stdDeviation="1.5" flood-color="#132430" flood-opacity=".18"/></filter></defs>'
            f'<rect width="320" height="200" fill="url(#sky{k})"/>{body.replace("url(#ah)", f"url(#ah{k})").replace("__SOIL__", f"url(#soil{k})").replace("__SH__", f"url(#sh{k})")}</svg>')

def T(x, y, s, a='start', c=INK, w=600, size=12, pill=False):
    t = f'<text x="{x}" y="{y}" text-anchor="{a}" fill="{c}" font-size="{size}" font-weight="{w}" letter-spacing=".01em">{html.escape(s)}</text>'
    if not pill: return t
    wd = len(s) * size * .56 + 12; x0 = x - 6 if a == 'start' else x - wd / 2 if a == 'middle' else x - wd + 6
    return f'<rect x="{x0:.1f}" y="{y - size - 2:.1f}" width="{wd:.1f}" height="{size + 9}" rx="{(size + 9) / 2:.1f}" fill="#fff" filter="__SH__"/>' + t

def A(x1, y1, x2, y2, c=WATER, w=3, dash=''):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" marker-end="url(#ah)"{d}/>'

def L(x1, y1, x2, y2, c=INK, w=2, dash=''):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"{d}/>'

def X(x, y, r=9):
    return (f'<circle cx="{x}" cy="{y}" r="{r + 6}" fill="#fff" filter="__SH__"/><g stroke="{RED}" stroke-width="3.5" stroke-linecap="round">'
            f'<line x1="{x-r*.6}" y1="{y-r*.6}" x2="{x+r*.6}" y2="{y+r*.6}"/><line x1="{x+r*.6}" y1="{y-r*.6}" x2="{x-r*.6}" y2="{y+r*.6}"/></g>')

def OK(x, y):
    return (f'<circle cx="{x}" cy="{y - 1}" r="14" fill="#fff" filter="__SH__"/>'
            f'<path d="M{x-6} {y}l4.5 5l9 -10" fill="none" stroke="{GRASS}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>')

def person(x, y, s=1, c='#2d4a5a'):  # filled figure, feet at (x,y)
    return (f'<g transform="translate({x} {y}) scale({s})" fill="{c}">'
            f'<circle cx="0" cy="-47" r="6.5"/><path d="M-8 -38 q8 -4 16 0 l2 20 h-4 l-1 18 h-4 l-1 -14 l-1 14 h-4 l-1 -18 h-4z"/>'
            f'<path d="M-6 -6h5v6h-7z M1 -6h5l2 6h-7z" fill="{INK}"/></g>')

def house(x=0, w=110, top=40, ground=150):  # sided wall + shingled roof edge + gutter
    sid = ''.join(f'<line x1="{x}" y1="{yy}" x2="{x + w}" y2="{yy}" stroke="#d3dadf" stroke-width="1"/>' for yy in range(top + 10, ground, 9))
    win = ''
    if w >= 90 and ground - top >= 80:
        wx, wy = x + w * .3, top + 24
        win = (f'<rect x="{wx:.0f}" y="{wy}" width="30" height="36" fill="#cfe3ee" stroke="{TRIM}" stroke-width="3"/>'
               f'<line x1="{wx + 15:.0f}" y1="{wy}" x2="{wx + 15:.0f}" y2="{wy + 36}" stroke="{TRIM}" stroke-width="2"/>'
               f'<line x1="{wx:.0f}" y1="{wy + 18}" x2="{wx + 30:.0f}" y2="{wy + 18}" stroke="{TRIM}" stroke-width="2"/>')
    return (f'<rect x="{x}" y="{top}" width="{w}" height="{ground-top}" fill="{WALL}"/>{sid}{win}'
            f'<rect x="{x + w - 4}" y="{top}" width="4" height="{ground-top}" fill="#cfd8dd"/>'
            f'<path d="M{x-6} {top}L{x+w+14} {top}L{x+w+2} {top-18}L{x-6} {top-18}z" fill="{ROOF}"/>'
            f'<path d="M{x-6} {top-6}L{x+w+9} {top-6}" stroke="#46525b" stroke-width="1.2"/><path d="M{x-6} {top-12}L{x+w+5} {top-12}" stroke="#46525b" stroke-width="1.2"/>'
            f'<rect x="{x-6}" y="{top}" width="{w + 20}" height="3" fill="#e9eef0"/>'
            f'<path d="M{x+w+2} {top-1} h17 v7 q0 3 -3 3 h-11 q-3 0 -3 -3z" fill="{TRIM}" stroke="{INK}" stroke-width="1.4"/>')

def ground(y=150, c=GRASS, soil=True):
    s = f'<rect x="0" y="{y}" width="320" height="{200-y}" fill="__SOIL__"/>' if soil else ''
    tufts = ''.join(f'<path d="M{xx} {y+1} l2 -5 l2 5 l2 -4 l1.5 4" fill="none" stroke="{c}" stroke-width="1.4"/>' for xx in range(8, 320, 23))
    return s + f'<rect x="0" y="{y}" width="320" height="6" rx="1" fill="{c}"/>' + tufts

ILL = {}
# ---------------- gutters & curb drain ----------------
ILL['g-ladder'] = svg(
    house(0, 120, 46, 170) + ground(170) +
    L(186, 170, 140, 30, '#8a6d3b', 5) + L(200, 170, 154, 30, '#8a6d3b', 5) +
    ''.join(L(186 - 46 * t, 170 - 140 * t, 200 - 46 * t, 170 - 140 * t, '#8a6d3b', 3) for t in [k / 9 for k in range(1, 9)]) +
    L(120, 182, 192, 182, RED, 2) + L(120, 177, 120, 187, RED, 2) + L(192, 177, 192, 187, RED, 2) +
    T(156, 197, '1 ft out', 'middle', RED, 700, 11) +
    L(236, 170, 236, 46, RED, 2) + L(231, 46, 241, 46, RED, 2) + L(231, 170, 241, 170, RED, 2) + T(246, 112, 'for every', 'start', RED, 700, 11) + T(246, 126, '4 ft up', 'start', RED, 700, 11) +
    T(150, 22, 'Top 3 ft above the gutter', 'start', INK, 600, 11) + L(150, 26, 147, 34, INK, 1.5),
    'Ladder set one foot out for every four feet of height, extending above the gutter')
ILL['g-scoop'] = svg(
    # fascia board and roof edge
    f'<rect x="0" y="20" width="64" height="150" fill="#e9eef0"/><rect x="58" y="20" width="10" height="150" fill="#d5dde1"/>' +
    f'<path d="M0 20 L120 20 L120 8 L0 8z" fill="{ROOF}"/>' +
    # K-style gutter in section
    f'<path d="M68 52 L68 132 Q68 146 82 146 L232 146 Q250 146 254 128 L262 70 L272 62" fill="#fbfbfa" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>' +
    f'<path d="M74 92 Q100 78 128 92 Q150 80 176 94 Q204 82 230 96 L248 98 L244 128 Q240 140 228 140 L84 140 Q74 140 74 130z" fill="#7a5c33"/>' +
    ''.join(f'<ellipse cx="{x}" cy="{y}" rx="13" ry="5.5" fill="{c}" transform="rotate({r} {x} {y})"/>' for x, y, r, c in
            [(96, 96, 18, '#c98b2e'), (138, 102, -12, '#a5642a'), (186, 98, 26, '#d4a03a'), (222, 106, -18, '#b5752e'), (160, 118, 8, '#c98b2e'), (110, 122, -8, '#b5752e')]) +
    # gutter scoop and gloved hand
    f'<path d="M196 44 L238 30 Q250 28 252 40 L254 52 Q252 62 240 62 L204 66z" fill="#2f86c0" stroke="{INK}" stroke-width="2"/>' +
    f'<rect x="248" y="38" width="44" height="12" rx="6" fill="#2f86c0" stroke="{INK}" stroke-width="2" transform="rotate(-14 250 44)"/>' +
    f'<ellipse cx="286" cy="34" rx="16" ry="11" fill="#e3a72f" stroke="{INK}" stroke-width="2"/>' +
    A(222, 72, 180, 88, INK, 2, '4 4') +
    T(160, 178, 'Scoop from the downspout end outward', 'middle', INK, 700, 12, pill=True) +
    T(80, 40, 'Fascia', 'start', '#6b7b86', 600, 10),
    'Gutter cross-section packed with leaves, with a plastic gutter scoop lifting debris out')
ILL['g-flush'] = svg(
    house(0, 150, 40, 160) + ground(160) +
    f'<rect x="168" y="38" width="12" height="104" fill="#f7f7f7" stroke="{INK}" stroke-width="1.5"/>' +
    f'<path d="M168 142 q0 14 16 14 h20" fill="none" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>' +
    f'<path d="M168 142 q0 14 16 14 h20" fill="none" stroke="#f7f7f7" stroke-width="9" stroke-linecap="round"/>' +
    A(216, 156, 290, 156, WATER, 4) + A(214, 150, 280, 140, WATER, 3) +
    f'<path d="M188 14 q-14 6 -10 22" fill="none" stroke="{GRASS}" stroke-width="5"/>' +
    T(312, 18, 'Hose in at the far end', 'end', INK, 600, 11) +
    T(240, 184, 'Strong flow = clear', 'middle', INK, 700, 12),
    'Hose water flowing freely out of the downspout')
ILL['g-curb'] = svg(
    f'<rect x="0" y="0" width="320" height="120" fill="#d8dde0"/>' + T(12, 20, 'SIDEWALK', 'start', '#6b7b86', 700, 10) +
    f'<rect x="0" y="120" width="320" height="10" fill="#aab3b8"/>' + f'<rect x="0" y="130" width="320" height="70" fill="#5a646b"/>' +
    T(12, 192, 'STREET — stay out', 'start', '#e7eaec', 700, 10) +
    f'<rect x="138" y="132" width="44" height="22" fill="#2f363b"/>' + ''.join(L(142 + k * 6, 134, 142 + k * 6, 152, '#7c868c', 2) for k in range(7)) +
    L(60, 166, 136, 166, SUN, 2.5) + L(184, 166, 260, 166, SUN, 2.5) + T(98, 182, '10 ft', 'middle', SUN, 700, 11) + T(222, 182, '10 ft', 'middle', SUN, 700, 11) +
    ''.join(f'<ellipse cx="{x}" cy="{y}" rx="7" ry="4" fill="#b5752e"/>' for x, y in [(80, 140), (100, 146), (200, 142), (230, 148), (120, 144), (250, 138)]) +
    person(150, 112) + L(156, 80, 186, 136, '#8a6d3b', 3) + L(178, 136, 196, 136, INK, 3) +
    T(12, 50, 'Rake from the sidewalk,', 'start', INK, 700, 12) + T(12, 66, 'never lift the grate', 'start', RED, 700, 12),
    'Raking leaves off a curb inlet from the sidewalk, ten feet either side')
# ---------------- downspouts ----------------
ILL['d-problem'] = svg(
    house(0, 130, 30, 120) + f'<rect x="0" y="120" width="320" height="80" fill="__SOIL__"/>' + f'<rect x="130" y="120" width="190" height="6" fill="{GRASS}"/>' +
    f'<rect x="0" y="126" width="130" height="74" fill="#cfd6da"/>' + T(12, 190, 'BASEMENT', 'start', '#6b7b86', 700, 10) +
    f'<rect x="132" y="28" width="11" height="88" fill="#f7f7f7" stroke="{INK}" stroke-width="1.5"/>' +
    f'<ellipse cx="146" cy="122" rx="20" ry="5" fill="{WATER}" opacity=".8"/>' +
    A(140, 128, 130, 170, WATER, 3, '5 5') + A(126, 168, 100, 184, WATER, 3, '5 5') + X(240, 70) +
    T(236, 100, 'Dumps at the wall', 'middle', RED, 700, 12) + T(236, 116, 'soaks to the basement', 'middle', RED, 600, 11),
    'A downspout dumping water against the foundation, seeping into the basement')
ILL['d-extend'] = svg(
    house(0, 80, 30, 130) + ground(130) +
    f'<rect x="82" y="28" width="11" height="92" fill="#f7f7f7" stroke="{INK}" stroke-width="1.5"/>' +
    f'<path d="M82 118 q0 12 14 12 h120" fill="none" stroke="{INK}" stroke-width="12"/><path d="M82 118 q0 12 14 12 h120" fill="none" stroke="#f7f7f7" stroke-width="9"/>' +
    A(220, 132, 270, 140, WATER, 3) + L(88, 160, 216, 160, RED, 2) + L(88, 154, 88, 166, RED, 2) + L(216, 154, 216, 166, RED, 2) +
    T(152, 180, '4 ft minimum · 10 ft better', 'middle', RED, 700, 12) + OK(284, 116) + T(276, 100, 'onto lawn', 'end', INK, 600, 11),
    'Downspout extension carrying water four to ten feet onto the lawn')
ILL['d-grade'] = svg(
    house(0, 70, 20, 112) + f'<path d="M70 112 L300 142 L320 142 L320 200 L0 200 L0 112z" fill="__SOIL__"/><path d="M70 112 L300 142 L320 142" fill="none" stroke="{GRASS}" stroke-width="6"/>' +
    L(70, 98, 300, 98, INK, 1.5, '4 4') + L(300, 98, 300, 142, RED, 2) + L(294, 98, 306, 98, RED, 2) + L(294, 142, 306, 142, RED, 2) +
    T(292, 126, '6 in', 'end', RED, 700, 13) + L(70, 168, 300, 168, RED, 2) + L(70, 162, 70, 174, RED, 2) + L(300, 162, 300, 174, RED, 2) +
    T(185, 188, 'over the first 10 ft', 'middle', RED, 700, 12) + A(120, 112, 190, 122, WATER, 3) + T(84, 92, 'Level line (string + line level)', 'start', INK, 600, 10),
    'Soil sloping six inches down over ten feet away from the foundation')
ILL['d-options'] = svg(
    # splash block
    f'<rect x="10" y="40" width="12" height="70" fill="#f7f7f7" stroke="{INK}" stroke-width="1.5"/><path d="M22 112 L92 120 L92 128 L22 122z" fill="#b9c4ca" stroke="{INK}" stroke-width="1.5"/>' +
    A(70, 118, 98, 126, WATER, 2.5) + T(52, 150, 'Splash block', 'middle', INK, 700, 12) + T(52, 166, '$10 · tilt away', 'middle', INK, 400, 11) +
    # flip-up
    f'<rect x="116" y="40" width="12" height="62" fill="#f7f7f7" stroke="{INK}" stroke-width="1.5"/><path d="M128 102 L134 112 L194 118" fill="none" stroke="{INK}" stroke-width="10"/><path d="M128 102 L134 112 L194 118" fill="none" stroke="#f7f7f7" stroke-width="7"/>' +
    f'<path d="M150 98 a26 26 0 0 1 22 -14" fill="none" stroke="{INK}" stroke-width="1.5" stroke-dasharray="3 3" marker-end="url(#ah)"/>' +
    T(160, 150, 'Flip-up hinge', 'middle', INK, 700, 12) + T(160, 166, '$15–30 · mow past it', 'middle', INK, 400, 11) +
    # buried
    f'<rect x="222" y="40" width="12" height="70" fill="#f7f7f7" stroke="{INK}" stroke-width="1.5"/><rect x="214" y="112" width="106" height="20" fill="__SOIL__"/>' +
    f'<path d="M228 110 L228 124 L300 128" fill="none" stroke="{INK}" stroke-width="7"/><rect x="296" y="106" width="12" height="8" fill="#2a8a4a"/>' + A(302, 104, 302, 90, WATER, 2.5) +
    T(266, 150, 'Buried pipe', 'middle', INK, 700, 12) + T(266, 166, 'to a pop-up · call 811', 'middle', INK, 400, 11) +
    f'<rect x="0" y="112" width="214" height="6" fill="{GRASS}"/><rect x="214" y="106" width="106" height="6" fill="{GRASS}"/>',
    'Three downspout options: splash block, flip-up extension, buried pipe to a pop-up emitter')
# ---------------- sump pump ----------------
PIT = (f'<rect x="0" y="60" width="320" height="140" fill="#cfd6da"/><rect x="0" y="60" width="320" height="8" fill="#aab3b8"/>'
       f'<rect x="96" y="68" width="80" height="120" fill="#e9eef0" stroke="{INK}" stroke-width="2"/>')
ILL['s-test'] = svg(
    PIT + f'<rect x="98" y="140" width="76" height="46" fill="{WATER_L}"/>' +
    f'<rect x="116" y="150" width="30" height="34" rx="4" fill="#4a5560"/><rect x="128" y="20" width="8" height="132" fill="#f7f7f7" stroke="{INK}" stroke-width="1.5"/>' +
    f'<circle cx="160" cy="138" r="7" fill="{SUN}" stroke="{INK}" stroke-width="1.5"/>' + L(146, 160, 160, 140, INK, 2) + A(166, 150, 166, 128, RED, 2) +
    f'<path d="M220 30 L262 30 L256 70 L226 70z" fill="#d97a2b" stroke="{INK}" stroke-width="2"/>' + A(220, 50, 182, 100, WATER, 3, '6 4') +
    T(242, 92, '5-gallon bucket', 'middle', INK, 700, 12) + T(242, 108, 'pour slowly', 'middle', INK, 400, 11) + T(190, 146, 'float rises', 'start', RED, 700, 11) +
    T(190, 162, 'pump starts', 'start', RED, 700, 11) + T(190, 178, 'pit empties', 'start', RED, 700, 11),
    'Pouring a bucket of water into the sump pit so the float rises and the pump starts')
ILL['s-discharge'] = svg(
    house(0, 130, 30, 120) + ground(120) + f'<rect x="0" y="126" width="130" height="74" fill="#cfd6da"/>' +
    f'<path d="M60 186 L60 70 L150 70 L150 120 L210 128" fill="none" stroke="{INK}" stroke-width="7"/><path d="M60 186 L60 70 L150 70 L150 120 L210 128" fill="none" stroke="#f7f7f7" stroke-width="4"/>' +
    A(214, 128, 270, 136, WATER, 3) + OK(292, 112) + T(228, 158, '10 ft+ from the house', 'middle', INK, 700, 12) + T(228, 184, 'Never into a floor drain or sewer', 'middle', RED, 700, 10.5) +
    f'<rect x="30" y="160" width="22" height="16" fill="#8b949a"/>' + X(41, 150, 7) +
    f'<rect x="54" y="96" width="12" height="14" fill="{SUN}" stroke="{INK}" stroke-width="1.5"/>' + T(70, 92, 'check valve', 'start', INK, 600, 10),
    'Sump discharge pipe carrying water outside, ten feet or more from the house, not into a floor drain')
ILL['s-backup'] = svg(
    PIT + f'<rect x="98" y="150" width="76" height="36" fill="{WATER_L}"/>' +
    f'<rect x="106" y="152" width="24" height="32" rx="4" fill="#4a5560"/><rect x="140" y="132" width="22" height="26" rx="4" fill="#2a6f8f"/>' +
    f'<rect x="114" y="20" width="7" height="132" fill="#f7f7f7" stroke="{INK}" stroke-width="1.5"/><rect x="148" y="20" width="7" height="112" fill="#f7f7f7" stroke="{INK}" stroke-width="1.5"/>' +
    f'<rect x="200" y="140" width="60" height="44" rx="4" fill="#3d4750"/><rect x="210" y="134" width="10" height="6" fill="{RED}"/><rect x="240" y="134" width="10" height="6" fill="{INK}"/>' +
    T(230, 166, '12V', 'middle', '#fff', 700, 12) + L(200, 150, 162, 146, INK, 2) +
    T(230, 128, 'Battery backup', 'middle', INK, 700, 12) + T(26, 92, 'Main', 'middle', INK, 700, 11) + L(40, 96, 104, 160, INK, 1, '3 3') +
    f'<circle cx="280" cy="40" r="16" fill="{SUN}" stroke="{INK}" stroke-width="2"/>' + T(280, 45, '!', 'middle', INK, 800, 16) + T(280, 76, 'Water alarm', 'middle', INK, 700, 11),
    'A battery backup pump beside the main pump, with a water alarm')
def CARD(x, w, title, sub, inner):
    return (f'<g transform="translate({x} 18)"><rect width="{w}" height="164" rx="10" fill="#fff" filter="__SH__"/>{inner}'
            f'<text x="{w/2}" y="136" text-anchor="middle" font-size="11.5" font-weight="700" fill="{INK}">{html.escape(title)}</text>'
            f'<text x="{w/2}" y="152" text-anchor="middle" font-size="10.5" fill="#4a5a61">{html.escape(sub)}</text></g>')
ILL['s-clean'] = svg(
    CARD(10, 96, '1. Unplug', 'both pumps first',
         f'<rect x="28" y="30" width="40" height="52" rx="6" fill="#eef2f4" stroke="{INK}" stroke-width="2"/><rect x="38" y="44" width="6" height="14" fill="{INK}"/><rect x="52" y="44" width="6" height="14" fill="{INK}"/>'
         f'<path d="M48 82 v16 q0 10 -12 12" fill="none" stroke="{INK}" stroke-width="3"/>' + X(74, 34, 7)) +
    CARD(112, 96, '2. Clean the intake', 'brush the screen',
         f'<rect x="30" y="26" width="36" height="52" rx="6" fill="#4a5560"/><rect x="34" y="78" width="28" height="12" fill="#8a949a"/>'
         + ''.join(f'<line x1="{37 + k * 4}" y1="80" x2="{37 + k * 4}" y2="88" stroke="#d5dbde" stroke-width="1.5"/>' for k in range(6))
         + f'<rect x="58" y="88" width="30" height="8" rx="2" fill="#8a6d3b" transform="rotate(-30 58 92)"/>') +
    CARD(214, 96, '3. Check the valve', 'arrow points UP',
         f'<rect x="43" y="18" width="10" height="92" fill="#f7f7f7" stroke="{INK}" stroke-width="1.5"/><rect x="36" y="50" width="24" height="30" rx="4" fill="{SUN}" stroke="{INK}" stroke-width="2"/>'
         + A(48, 74, 48, 56, INK, 2.5)),
    'Three maintenance steps: unplug the pump, brush the intake screen, check that the check-valve arrow points up')
# ---------------- basement sealing ----------------
WALLB = f'<rect x="0" y="0" width="320" height="200" fill="#cfd3d1"/>' + ''.join(L(0, y, 320, y, '#b8bcba', 1.5) for y in range(25, 200, 25)) + \
        ''.join(L(x + (40 if (y // 25) % 2 else 0), y, x + (40 if (y // 25) % 2 else 0), y + 25, '#b8bcba', 1.5) for y in range(0, 200, 25) for x in range(0, 320, 80))
ILL['b-foil'] = svg(
    WALLB + f'<rect x="40" y="40" width="90" height="90" fill="#e6e9ec" stroke="#9aa3a8" stroke-width="2"/>' +
    ''.join(f'<rect x="{x}" y="{y}" width="{w}" height="10" fill="{SUN}" opacity=".85"/>' for x, y, w in [(34, 34, 102), (34, 126, 102)]) +
    T(85, 156, '12 × 12 in foil,', 'middle', INK, 700, 12) + T(85, 172, 'taped, 24–48 hours', 'middle', INK, 600, 11) +
    f'<rect x="178" y="30" width="134" height="64" rx="6" fill="#fff"/>' + T(186, 52, 'Wet on the room side', 'start', INK, 700, 11) + T(186, 68, '→ humid air: run a', 'start', INK, 400, 11) + T(186, 84, 'dehumidifier', 'start', INK, 400, 11) +
    f'<rect x="178" y="106" width="134" height="64" rx="6" fill="#fff"/>' + T(186, 128, 'Wet under the foil', 'start', RED, 700, 11) + T(186, 144, '→ water coming through:', 'start', INK, 400, 11) + T(186, 160, 'fix outside, then seal', 'start', INK, 400, 11),
    'The foil test: tape foil to the wall to tell humidity from seepage')
ILL['b-prep'] = svg(
    WALLB + f'<path d="M150 0 L144 40 L156 80 L146 120 L158 160 L150 200" fill="none" stroke="#3d4448" stroke-width="5"/>' +
    f'<g transform="rotate(-30 230 70)"><rect x="200" y="62" width="70" height="12" rx="3" fill="#8a6d3b"/><rect x="190" y="60" width="16" height="16" fill="#777"/>' +
    ''.join(L(190, 60 + k * 3, 182, 58 + k * 3, '#555', 1.5) for k in range(6)) + '</g>' +
    T(236, 128, 'Wire-brush out', 'middle', INK, 700, 12) + T(236, 144, 'loose bits & dust,', 'middle', INK, 400, 11) + T(236, 160, 'then dampen', 'middle', INK, 400, 11) +
    f'<rect x="20" y="130" width="100" height="56" rx="6" fill="#fff"/>' + T(70, 152, 'Widen to ~¼ in', 'middle', INK, 700, 11) + T(70, 168, 'with a cold chisel', 'middle', INK, 400, 11),
    'Wire-brushing and opening a wall crack before patching')
ILL['b-patch'] = svg(
    WALLB + f'<path d="M150 0 L144 40 L156 80 L146 120 L158 160 L150 200" fill="none" stroke="#8d9592" stroke-width="9"/>' +
    f'<path d="M150 0 L144 40 L156 80 L146 104" fill="none" stroke="#e8e4da" stroke-width="9"/>' +
    f'<path d="M160 96 l40 -20 l10 14 l-40 20z" fill="#c0c6c9" stroke="{INK}" stroke-width="2"/>' + L(210, 88, 250, 70, '#8a6d3b', 7) +
    f'<rect x="20" y="120" width="104" height="66" rx="6" fill="#fff"/>' + T(72, 142, 'Mix small batches', 'middle', INK, 700, 11) + T(72, 158, 'works ~3 minutes', 'middle', RED, 700, 11) + T(72, 174, 'press in, hold firm', 'middle', INK, 400, 11) +
    f'<rect x="206" y="128" width="100" height="58" rx="6" fill="#fff"/>' + T(256, 150, 'Gloves + glasses', 'middle', RED, 700, 11) + T(256, 166, 'wet cement burns', 'middle', INK, 400, 11),
    'Pressing hydraulic cement into the crack with a putty knife')
ILL['b-coat'] = svg(
    f'<rect x="0" y="0" width="200" height="200" fill="#e9ecee"/>' + f'<rect x="200" y="0" width="120" height="200" fill="#cfd3d1"/>' +
    L(200, 0, 200, 200, INK, 2, '4 4') + f'<g transform="rotate(20 210 90)"><rect x="196" y="70" width="30" height="20" fill="#d1d5d8" stroke="{INK}" stroke-width="2"/><rect x="206" y="90" width="10" height="40" fill="#8a6d3b"/></g>' +
    T(100, 40, 'Masonry waterproofer', 'middle', INK, 700, 12) + T(100, 56, 'on bare walls only', 'middle', INK, 400, 11) +
    f'<g transform="translate(40 100)"><rect width="60" height="74" rx="6" fill="#fff" stroke="{INK}" stroke-width="2"/><rect x="10" y="10" width="40" height="18" rx="2" fill="{INK}"/>' +
    T(30, 24, '45%', 'middle', '#7fd3f0', 700, 12) + ''.join(L(12, 40 + k * 7, 48, 40 + k * 7, WALL_D, 2) for k in range(4)) + '</g>' +
    T(110, 130, 'Dehumidifier:', 'start', INK, 700, 11) + T(110, 146, 'keep 30–50%', 'start', INK, 400, 11) + T(110, 162, 'humidity', 'start', INK, 400, 11),
    'Brushing on masonry waterproofer and running a dehumidifier at 30 to 50 percent humidity')
# ---------------- french drain ----------------
ILL['f-plan'] = svg(
    f'<rect width="320" height="200" fill="#a9c98a"/>' + f'<rect x="20" y="20" width="110" height="80" fill="{WALL}" stroke="{INK}" stroke-width="2"/>' + T(75, 66, 'HOUSE', 'middle', '#6b7b86', 700, 11) +
    f'<ellipse cx="190" cy="70" rx="34" ry="20" fill="{WATER}" opacity=".55"/>' + T(190, 50, 'soggy spot', 'middle', INK, 700, 11) +
    f'<path d="M160 76 Q210 120 270 160" fill="none" stroke="{INK}" stroke-width="3" stroke-dasharray="8 6"/>' + A(250, 146, 276, 166, INK, 3) +
    f'<circle cx="288" cy="174" r="16" fill="#5e7f3c" stroke="{INK}" stroke-width="2"/>' + T(288, 150, 'outlet', 'end', INK, 700, 11) +
    ''.join(f'<g><line x1="{x}" y1="{y}" x2="{x}" y2="{y-18}" stroke="{INK}" stroke-width="2"/><path d="M{x} {y-18} l12 4 l-12 4z" fill="{c}"/></g>'
            for x, y, c in [(60, 160, '#f2c14e'), (90, 170, '#f2c14e'), (120, 180, '#d33')]) +
    T(20, 194, 'Utility flags after 811', 'start', INK, 700, 11) + T(20, 128, 'Falls ≥ 1 in per 8 ft', 'start', RED, 700, 11),
    'Plan view: route from the soggy spot downhill to an outlet, after utility lines are flagged by 811')
ILL['f-trench'] = svg(
    f'<rect width="320" height="200" fill="{SKY}"/><path d="M0 60 L320 60 L320 200 L0 200z" fill="__SOIL__"/><rect y="60" width="320" height="6" fill="{GRASS}"/>' +
    f'<path d="M20 66 L20 130 L300 156 L300 66z" fill="#e6dbc6"/>' + L(20, 130, 300, 156, INK, 2) +
    L(20, 36, 300, 36, INK, 1.5) + f'<circle cx="20" cy="36" r="3" fill="{INK}"/><circle cx="300" cy="36" r="3" fill="{INK}"/>' + T(160, 28, 'string line, level', 'middle', INK, 600, 11) +
    L(310, 130, 310, 156, RED, 2) + T(306, 182, 'drop', 'end', RED, 700, 11) + A(60, 110, 260, 128, WATER, 3) +
    f'<rect x="40" y="156" width="150" height="34" rx="6" fill="#fff"/>' + T(115, 172, '~12 in wide, 18–24 in deep', 'middle', INK, 700, 11) + T(115, 186, '1 in drop per 8 ft', 'middle', RED, 700, 11),
    'Side view of a trench sloping at least one inch per eight feet, checked with a string line')
ILL['f-section'] = svg(
    f'<rect width="320" height="200" fill="__SOIL__"/><rect width="320" height="8" fill="{GRASS}"/>' +
    f'<path d="M100 8 L100 190 L220 190 L220 8" fill="none" stroke="#e8e0d0" stroke-width="5"/>' +
    f'<rect x="102" y="40" width="116" height="148" fill="{GRAVEL}"/>' +
    ''.join(f'<circle cx="{x}" cy="{y}" r="4" fill="#7d858a"/>' for x in range(110, 216, 12) for y in range(48, 186, 12)) +
    f'<circle cx="160" cy="150" r="22" fill="#2f3a42"/><circle cx="160" cy="150" r="17" fill="#55626b"/>' +
    ''.join(f'<circle cx="{160+16*c}" cy="{150+16*s}" r="2.5" fill="#fff"/>' for c, s in [(-0.5, .87), (0, 1), (.5, .87)]) +
    f'<rect x="102" y="8" width="116" height="32" fill="#a88f66"/>' +
    T(236, 26, 'Topsoil or sod', 'start', INK, 700, 11) + T(236, 70, 'Clean gravel', 'start', INK, 700, 11) + T(236, 84, '¾–1½ in', 'start', INK, 400, 11) +
    T(234, 140, '4 in perforated', 'start', INK, 700, 11) + T(234, 154, 'pipe, holes', 'start', INK, 700, 11) + T(234, 168, 'face DOWN', 'start', RED, 700, 11) +
    T(90, 112, 'Filter fabric', 'end', INK, 700, 11) + T(90, 126, 'wraps it all', 'end', INK, 400, 11) + T(90, 184, '2–3 in gravel', 'end', INK, 600, 10) +
    L(200, 144, 232, 146, INK, 1.2) + L(222, 70, 232, 70, INK, 1.2),
    'Cross-section: filter fabric lining, gravel bed, perforated pipe with holes facing down, gravel, fabric folded over, topsoil')
ILL['f-outlet'] = svg(
    f'<rect width="320" height="200" fill="{SKY}"/>' +
    f'<rect x="0" y="80" width="100" height="120" fill="__SOIL__"/><rect y="80" width="100" height="6" fill="{GRASS}"/><path d="M10 140 L70 150" stroke="{INK}" stroke-width="7"/><rect x="66" y="74" width="14" height="10" fill="#2a8a4a"/><path d="M73 148 L73 84" stroke="{INK}" stroke-width="5"/>' + A(73, 72, 73, 52, WATER, 2.5) +
    T(50, 30, 'Pop-up emitter', 'middle', INK, 700, 11) + T(50, 44, 'on a lower lawn', 'middle', INK, 400, 11) +
    f'<rect x="110" y="80" width="100" height="120" fill="__SOIL__"/><rect x="110" y="80" width="100" height="6" fill="{GRASS}"/><rect x="138" y="110" width="44" height="70" fill="{GRAVEL}" stroke="{INK}" stroke-width="1.5"/>' +
    L(110, 120, 138, 124, INK, 6) + T(160, 30, 'Dry well', 'middle', INK, 700, 11) + T(160, 44, 'soaks into soil', 'middle', INK, 400, 11) +
    f'<rect x="220" y="80" width="100" height="120" fill="__SOIL__"/><path d="M230 86 Q270 116 310 86z" fill="#5e7f3c"/><rect x="220" y="80" width="100" height="6" fill="{GRASS}"/>' +
    ''.join(f'<circle cx="{x}" cy="{y}" r="5" fill="{c}"/>' for x, y, c in [(250, 78, '#d46ab0'), (270, 72, SUN), (290, 78, '#d46ab0')]) +
    T(270, 30, 'Rain garden', 'middle', INK, 700, 11) + T(270, 44, '10 ft+ from house', 'middle', INK, 400, 11),
    'Three outlets: a pop-up emitter on lower lawn, a dry well, or a rain garden')

# ---------------- guide content ----------------
G = [
 dict(id='gutters', title='Clear gutters and the curb drain', photo='img/gutter-ladder.jpg', alt='A man on a ladder scooping debris out of a house gutter',
      why='Clogged gutters overflow right at the foundation. A matted curb inlet floods the whole block, because everything uphill is trying to reach it.',
      cost='Free', time='1–2 hours', level=1, when='Late fall and spring, and before big storms',
      need=['Sturdy extension ladder, plus a helper to hold it', 'Work gloves and safety glasses', 'Gutter scoop or plastic trowel', 'Bucket with a hook, or a tarp below', 'Garden hose', 'Rake or stiff broom (for the curb)'],
      steps=[('g-ladder', 'Set the ladder safely', 'Put the feet on firm, level ground, one foot out from the wall for every four feet of height. The top should reach about three feet above the gutter. Keep three points of contact and don\'t lean past the rails — move the ladder instead.', 'The ladder doesn\'t shift when you climb the first rung.'),
             ('g-scoop', 'Scoop out the gutter', 'Start at the downspout end and work away from it, so you don\'t push debris into the downspout. Drop it into the bucket or onto the tarp.', 'You can see the bottom of the gutter along its whole length.'),
             ('g-flush', 'Flush with a hose', 'Run water in at the far end. If the downspout backs up, feed the hose up into it from the bottom, or tap the pipe to break the clog loose.', 'A strong, steady stream comes out the bottom.'),
             ('g-curb', 'Clear the drain at your curb', 'Before a storm, rake leaves and trash off the grate and about ten feet either side of it. Stand on the sidewalk. Bag the leaves or put them on your lawn — not in the street.', 'The grate is open and water can reach it from both directions.')],
      pro=['The gutter sags or pulls away from the house', 'You\'d need to work above the first floor without a helper', 'Something is blocked below the grate — report it to the borough instead'],
      safe=['Stay well away from the power and cable wires running to your house.', 'Never reach into a drain or lift a grate, and never clear one while water is flowing into it.', 'Wear something bright at the curb, and keep kids on the sidewalk.'],
      done='g1'),
 dict(id='downspouts', title='Extend your downspouts', photo='img/downspout.jpg', alt='Rainwater pouring from a downspout onto a splash block',
      why='The single most effective fix for most homes. A downspout that dumps at the wall puts a whole roof\'s worth of water right where the basement is.',
      cost='$10–40 per downspout', time='An afternoon', level=1, when='Any time; check during the next rain',
      need=['Downspout extension or flip-up section (match 2×3 or 3×4 size)', 'Elbow, if yours ends in a straight drop', 'Sheet-metal screws and a drill, or a nut driver', 'Splash blocks (optional)', 'Topsoil and a level, if the ground slopes toward the house', 'String and a line level'],
      steps=[('d-problem', 'Watch it rain', 'Walk around the house during a steady rain (umbrella, not ladder). Note every downspout that drops water within a few feet of the wall, and every place water pools against the foundation.', 'You have a list of which downspouts need work.'),
             ('d-extend', 'Carry the water away', 'Slip the extension over the elbow (downspout fits inside) and fasten it with two short screws. Aim it at lawn or garden that slopes away — at least 4 feet out, and 10 feet is better.', 'In the next rain, water lands well clear of the wall.'),
             ('d-grade', 'Fix the slope at the wall', 'Stretch a level string out from the foundation. The ground should drop about 6 inches over the first 10 feet. If it doesn\'t, add soil against the house, tamp it, and re-seed — keeping it below siding and window wells.', 'Water poured near the wall runs away from it.'),
             ('d-options', 'Pick what suits the spot', 'A splash block is cheapest. A hinged flip-up lets you mow. A buried pipe to a pop-up emitter is neatest but means digging — call 811 first.', 'Nothing creates a trip hazard on a walkway.')],
      pro=['The downspout feeds an underground pipe you can\'t trace — it may be tied into a sewer', 'Water still collects after extending and regrading'],
      safe=['Don\'t aim water at a neighbor\'s yard, a sidewalk (it turns to ice) or a driveway that drains to the street.', 'Never connect a downspout to a sewer cleanout or floor drain. It\'s prohibited by most Pennsylvania sewer authorities and can push sewage into basements.'],
      done='d1'),
 dict(id='sump', title='Test and maintain your sump pump', photo='img/sump-pit.jpg', alt='Looking down into a sump basin at a submersible pump and float switch',
      why='Pumps fail quietly, then all at once — usually in the storm that knocks out the power. Ten minutes twice a year tells you if yours will start.',
      cost='Free · $150–500 for a battery backup', time='10 min test · 1 hr clean', level=2, when='Spring and fall; clean once a year',
      need=['5-gallon bucket of water', 'Flashlight', 'Rubber gloves', 'Wet/dry vacuum (for cleaning)', 'Stiff brush and garden hose', 'Water alarm ($15–25)'],
      steps=[('s-test', 'Do the bucket test', 'Slowly pour a 5-gallon bucket of water into the pit. The float should rise, the pump should start on its own, empty the pit in seconds, and shut off.', 'It starts and stops on its own, and water doesn\'t rush back into the pit afterward.'),
             ('s-discharge', 'Follow the water outside', 'While it runs, go outside and find where it comes out. It should land 10 feet or more from the house on ground that slopes away, not on a sidewalk, and never into a floor drain or sewer.', 'The pipe is clear and not frozen, crushed or buried in mulch.'),
             ('s-clean', 'Clean it once a year', 'Unplug the pump. Disconnect it from the discharge pipe, lift it out, and hose and brush the intake screen outdoors. Vacuum the pit. When you reconnect the check valve, the arrow points up, away from the pump.', 'After plugging back in, the bucket test passes again.'),
             ('s-backup', 'Add a backup and an alarm', 'A battery backup pump takes over when power fails or the main pump jams. A cheap water alarm on the floor beside the pit warns you before the basement floods. A pump older than 7–10 years is due for replacement.', 'You\'ll know — and have a second pump — if the first one quits.')],
      pro=['The motor hums but no water moves', 'It runs constantly, or cycles on and off every few seconds', 'There\'s no check valve, or the pipe leaks', 'You\'re adding a backup pump or new circuit'],
      safe=['Always unplug before touching the pump or reaching into the pit.', 'Plug into a GFCI-protected outlet, as current electrical code requires. If it keeps tripping, have an electrician find out why.', 'Never run a gas generator inside the house or garage, even with the door open.'],
      done='b1'),
 dict(id='seal', title='Seal basement cracks — after fixing the outside', photo='img/seepage.jpg', alt='White mineral deposits on concrete where water has seeped through',
      why='Sealing is the last line of defense, not the first. Do the gutters, downspouts and grading first, then patch what still leaks.',
      cost='$20–150', time='A weekend', level=2, when='Dry weather, wall above 50°F',
      need=['Hydraulic cement (fast-setting)', 'Cold chisel and hammer', 'Wire brush and shop vacuum', 'Putty knife or small trowel', 'Bucket, water, mixing stick', 'Rubber gloves and safety glasses', 'Masonry waterproofing coating and a stiff brush', 'Dehumidifier'],
      steps=[('b-foil', 'Find out what\'s wet', 'Tape a 1-foot square of foil to the damp wall and leave it 1–2 days. Moisture on the room side is humid air — a dehumidifier will fix it. Moisture under the foil means water is coming through the wall.', 'You know whether you\'re fighting humidity or a leak.'),
             ('b-prep', 'Open and clean the crack', 'Chisel the crack to about ¼ inch wide, slightly wider at the back if you can, so the patch locks in. Wire-brush and vacuum out all loose material, then dampen it.', 'Clean, sound concrete on both sides.'),
             ('b-patch', 'Pack in hydraulic cement', 'Mix only what you can use in about 3 minutes — it sets fast. Press it hard into the crack with a putty knife or gloved fingers, overfill slightly, and hold it until firm. Smooth it flush. Also fill the joint where the floor meets the wall.', 'No dampness at the patch after the next rain.'),
             ('b-coat', 'Coat and dry the room', 'On bare (unpainted) walls, brush on a masonry waterproofing coating per the label, usually two coats. Run a dehumidifier to keep humidity between 30 and 50 percent.', 'Walls stay dry and the basement stops smelling musty.')],
      pro=['Horizontal cracks, or stair-step cracks in a block wall', 'A crack wider than ¼ inch, or one side sticking out past the other', 'A wall that bows or leans', 'Water rising through the floor itself'],
      safe=['Wet cement is caustic: wear gloves and eye protection.', 'Ventilate well for coatings and never mix cleaning chemicals.', 'Never step into a flooded basement until the power is off at the panel — if the panel is wet, call PECO to cut it.'],
      done='b4'),
 dict(id='french', title='Build a French drain, if water still collects', photo='img/french-drain.jpg', alt='Perforated drain pipe wrapped in filter fabric in a dug trench',
      why='A gravel trench with a perforated pipe catches water moving through the soil and carries it somewhere harmless. The right tool for a soggy side yard — not a substitute for the cheaper fixes.',
      cost='$300–1,500 DIY', time='1–3 weekends', level=3, when='Dry, unfrozen ground',
      need=['PA 811 ticket (free, 3 business days ahead)', 'Spade, trenching shovel, wheelbarrow', 'Stakes, string and a line level', 'Non-woven filter fabric', '4-inch perforated drain pipe and fittings', 'Clean ¾–1½ inch gravel (about 1 cubic yard per 18 ft of 1×1.5 ft trench)', 'Pop-up emitter, dry well or rain garden for the outlet'],
      steps=[('f-plan', 'Plan the route and call 811', 'Find the lowest point where water collects and a lower spot on your own property where it can safely go. Then call 811 at least three business days before you dig and wait for the utility flags.', 'You have a downhill route that avoids every flag.'),
             ('f-trench', 'Dig with a steady fall', 'Dig about 12 inches wide and 18–24 inches deep. Use a level string to keep the bottom falling at least 1 inch for every 8 feet toward the outlet.', 'A bucket of water poured at the top runs to the outlet end.'),
             ('f-section', 'Fabric, gravel, pipe, gravel', 'Line the trench with filter fabric, add 2–3 inches of gravel, lay the pipe with holes facing down, cover with gravel, then fold the fabric over the top and finish with soil or sod.', 'Fabric fully wraps the gravel so soil can\'t clog it.'),
             ('f-outlet', 'Give the water a place to go', 'End the pipe at a pop-up emitter on lower lawn, a gravel dry well, or a rain garden at least 10 feet from the house.', 'Water leaves the pipe on your property, away from foundations.')],
      pro=['The only outlet is the street, a curb inlet or a neighbor\'s yard', 'You\'d dig deeper than about 2 feet or near the foundation footing', 'You\'re in a FEMA flood zone or near the levee'],
      safe=['Call 811 every time. Gas, electric and water lines run through Morrisville yards.', 'Don\'t work alone in a trench deeper than your knees; keep the spoil pile back from the edge.', 'You can\'t send collected water onto a neighbor\'s property. Check with the borough before tying into any storm inlet (Chapter 370 applies).'],
      done=None),
]

SYMPTOMS = [
 ('Water comes in where the wall meets the floor', ['downspouts', 'gutters', 'seal']),
 ('Gutters overflow in heavy rain', ['gutters', 'downspouts']),
 ('Puddles sit against the house after storms', ['downspouts', 'french']),
 ('The basement smells musty, walls feel damp', ['seal', 'downspouts']),
 ('Our street floods at the corner', ['gutters']),
 ('Water comes up through a floor drain', ['sump']),
 ('Part of the yard stays soggy for days', ['french', 'downspouts']),
 ('I just want to be ready', ['sump', 'gutters', 'downspouts']),
]

def dots(n):
    return '<span class="lv" aria-label="Difficulty {} of 3">{}</span>'.format(n, ''.join(f'<i class="{"on" if k < n else ""}"></i>' for k in range(3)))

LVL = {1: 'Easy', 2: 'Moderate', 3: 'Big project'}
TITLE = {g['id']: g['title'] for g in G}

def build():
    e = html.escape
    out = ['<!-- GUIDES:START -->', '<section id="fixes" class="fixes">', '<div class="wrap">',
           '<h2>Five fixes, from free to a weekend project</h2>',
           '<p class="sub">Practical, step-by-step, with the safety notes that matter. Start with the cheapest — it often solves the problem the expensive fixes get sold for.</p>',
           '<div class="triage" id="triage"><h3>What\'s happening at your house?</h3><div class="sym" role="group" aria-label="Pick a symptom">']
    for i, (s, ids) in enumerate(SYMPTOMS):
        out.append(f'<button type="button" data-fix="{" ".join(ids)}" aria-pressed="false">{e(s)}</button>')
    out.append('</div><div class="plan" id="plan" aria-live="polite" hidden></div></div>')
    out.append('<ol class="gindex">')
    for g in G:
        out.append(f'<li><a href="#fix-{g["id"]}" data-open="{g["id"]}"><img src="{g["photo"]}" alt="" loading="lazy"><span class="gi-t">{e(g["title"])}</span>'
                   f'<span class="gi-m">{e(g["cost"].split(" · ")[0])} · {e(g["time"].split(" · ")[0])} {dots(g["level"])}</span></a></li>')
    out.append('</ol></div>')
    for n, g in enumerate(G, 1):
        out.append(f'<article class="guide" id="fix-{g["id"]}">')
        out.append(f'<header class="g-head"><img src="{g["photo"]}" alt="{e(g["alt"])}" loading="lazy">'
                   f'<div class="g-ti"><p class="g-no">Fix {n} of {len(G)}</p><h3>{e(g["title"])}</h3></div></header>')
        out.append('<div class="g-body wrap-n">')
        out.append(f'<p class="g-why">{e(g["why"])}</p>')
        out.append(f'<dl class="g-facts"><div><dt>Cost</dt><dd>{e(g["cost"])}</dd></div><div><dt>Time</dt><dd>{e(g["time"])}</dd></div>'
                   f'<div><dt>Difficulty</dt><dd>{dots(g["level"])} {LVL[g["level"]]}</dd></div><div><dt>Best time</dt><dd>{e(g["when"])}</dd></div></dl>')
        out.append('<details class="need"><summary>What you\'ll need <span>(' + str(len(g['need'])) + ' items)</span></summary><ul>' + ''.join(f'<li>{e(x)}</li>' for x in g['need']) + '</ul></details>')
        out.append('<ol class="steps">')
        for k, (ill, h, body, check) in enumerate(g['steps'], 1):
            out.append(f'<li class="step"><figure class="s-fig">{ILL[ill]}</figure><div class="s-tx"><h4><span class="s-n">{k}</span>{e(h)}</h4>'
                       f'<p>{e(body)}</p><p class="s-ok"><b>Check:</b> {e(check)}</p></div></li>')
        out.append('</ol>')
        out.append('<div class="g-warn">')
        out.append('<aside class="safe"><h4>Stay safe</h4><ul>' + ''.join(f'<li>{e(x)}</li>' for x in g['safe']) + '</ul></aside>')
        out.append('<aside class="pro"><h4>Stop and call a pro if</h4><ul>' + ''.join(f'<li>{e(x)}</li>' for x in g['pro']) + '</ul></aside>')
        out.append('</div>')
        dn = f'<label><input type="checkbox" data-done="{g["done"]}"> <span>I did this — tick it on my checklist</span></label>' if g['done'] else '<span></span>'
        out.append(f'<div class="g-done">{dn}<a href="#fixes" class="g-top">Back to all fixes</a></div>')
        out.append('</div></article>')
    return '\n'.join(out)

if __name__ == '__main__':
    p = pathlib.Path(__file__).resolve().parent.parent / 'index.html'
    s = p.read_text()
    new = build()
    if '<!-- GUIDES:START -->' in s:
        s = re.sub(r'<!-- GUIDES:START -->.*?(?=\n\s*<div class="extras)', lambda m: new, s, flags=re.S)
    else:
        a = s.index('<section id="fixes"'); b = s.index('<div class="extras')
        s = s[:a] + new + '\n  ' + s[b:]
    p.write_text(s)
    print('ok', len(new))
