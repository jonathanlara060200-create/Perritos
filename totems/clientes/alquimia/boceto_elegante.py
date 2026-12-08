"""Boceto B (más elegante): placa en arco, cuerpo blanco con cara rosa, logo blanco, íconos de línea,
sin muñequitos a los lados. Base delgada tipo atril."""
import base64, pathlib
from PIL import Image
OUT = pathlib.Path(__file__).parent; F = OUT.parents[1] / "vendor" / "fonts"
RO, BL, AM = "#F15D95", "#FFFFFF", "#F7E39A"
logo = OUT / "logo" / "logo_blanco.png"; lw, lh = Image.open(logo).size
l64 = base64.b64encode(logo.read_bytes()).decode()
W = 'fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'

def ic_wa(x, y):
    return (f'<path {W} d="M{x-4.6},{y+5.2} L{x-3.6},{y+2.2} A5.4 5.4 0 1 1 {x-1.6},{y+4.3} Z"/>'
            f'<path fill="#fff" d="M{x-1.8},{y-2.2} q0.6,-0.6 1.1,0 l0.7,1 q0.3,0.5 -0.2,0.9 q0.6,1.3 1.9,1.9 q0.4,-0.5 0.9,-0.2 l1,0.7 q0.6,0.5 0,1.1 q-1,1 -2.6,0.2 q-2.4,-1.2 -3.4,-3.4 q-0.6,-1.4 0.6,-2.2Z"/>')
def ic_ig(x, y):
    return (f'<rect x="{x-5.5}" y="{y-5.5}" width="11" height="11" rx="3.2" {W}/>'
            f'<circle cx="{x}" cy="{y}" r="2.6" {W}/><circle cx="{x+3.1}" cy="{y-3.1}" r="0.75" fill="#fff"/>')
def ic_pago(x, y):
    return (f'<rect x="{x-6.2}" y="{y-4.4}" width="12.4" height="8.8" rx="1.6" {W}/>'
            f'<line x1="{x-6.2}" y1="{y-1.6}" x2="{x+6.2}" y2="{y-1.6}" stroke="#fff" stroke-width="1.6"/>'
            f'<line x1="{x-3.8}" y1="{y+1.9}" x2="{x-0.6}" y2="{y+1.9}" stroke="#fff" stroke-width="1.4" stroke-linecap="round"/>')

def frente():
    o = []
    # base atril
    o.append(f'<path d="M-62,0 L62,0 L58,-12 L-58,-12 Z" fill="{BL}" stroke="#bbb" stroke-width="0.6"/>')
    o.append(f'<text x="0" y="-4" font-size="4.4" fill="{RO}" text-anchor="middle" font-family="Fredoka" font-weight="600" letter-spacing="1.6">ACERCA TU CELULAR</text>')
    # placa: canto blanco + cara rosa
    o.append(f'<path d="M-50,-10 L-50,-132 A50,50 0 0 1 50,-132 L50,-10 Z" fill="{BL}" stroke="#bbb" stroke-width="0.6"/>')
    o.append(f'<path d="M-47,-13 L-47,-132 A47,47 0 0 1 47,-132 L47,-13 Z" fill="{RO}"/>')
    o.append(f'<path d="M-42,-18 L-42,-132 A42,42 0 0 1 42,-132 L42,-18 Z" fill="none" stroke="#fff" stroke-width="0.6" opacity=".9"/>')
    w = 70; h = w * lh / lw
    o.append(f'<image href="data:image/png;base64,{l64}" x="{-w/2}" y="-166" width="{w}" height="{h:.1f}"/>')
    o.append(f'<line x1="-20" y1="-112" x2="20" y2="-112" stroke="#fff" stroke-width="0.6"/>')
    for y, t in ((-102, "EL SECRETO DE"), (-95, "TU MEJOR VERSIÓN")):
        o.append(f'<text x="0" y="{y}" font-size="5" fill="#fff" text-anchor="middle" font-family="Fredoka" font-weight="600" letter-spacing="1.4">{t}</text>')
    o.append(f'<text x="0" y="-78" font-size="9" fill="{AM}" text-anchor="middle" font-family="Pacifico">maquillaje</text>')
    # tres botones NFC: círculo blanco delgado + ícono de línea + nombre
    for x, f, t in ((-26, ic_wa, "WHATSAPP"), (0, ic_ig, "INSTAGRAM"), (26, ic_pago, "PAGO")):
        o.append(f'<circle cx="{x}" cy="-48" r="10" fill="none" stroke="#fff" stroke-width="1.2"/>' + f(x, -48))
        o.append(f'<text x="{x}" y="-31" font-size="3.3" fill="#fff" text-anchor="middle" font-family="Fredoka" font-weight="600" letter-spacing="0.3">{t}</text>')
    o.append(f'<line x1="-66" y1="0" x2="-66" y2="-182" stroke="#c0392b" stroke-width="0.4"/><text x="-65" y="-178" font-size="4.5" fill="#c0392b">18 cm</text>')
    return "".join(o)

svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-70 -188 140 194" width="520" height="720">{frente()}</svg>'
html = ('<!doctype html><html><head><meta charset="utf-8"><style>'
        f'@font-face{{font-family:Fredoka;font-weight:600;src:url("file://{F}/Fredoka-600.ttf")}}'
        f'@font-face{{font-family:Pacifico;src:url("file://{F}/Pacifico-Regular.ttf")}}'
        'body{margin:0;background:#f4f1ec;font-family:Fredoka;width:600px}h1{text-align:center;margin:14px 0 2px;font-size:22px;color:#333}'
        'p{text-align:center;margin:0 0 8px;color:#666;font-size:12px}.c{background:#fff;border-radius:14px;padding:10px;margin:0 auto 14px;width:540px}</style></head><body>'
        '<h1>Alquimia · opción B (elegante)</h1><p>Placa en arco · cuerpo blanco, cara rosa · íconos de línea · sin figuras a los lados</p>'
        f'<div class="c">{svg}</div></body></html>')
(OUT / "boceto_elegante.html").write_text(html, encoding="utf-8"); print("ok")
