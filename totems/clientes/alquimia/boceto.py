"""Boceto tótem Alquimia (maquillaje): panel morado con logo blanco, labial y rímel a los lados, 3 botones NFC."""
import base64, math, pathlib
from PIL import Image
OUT = pathlib.Path(__file__).parent
F = OUT.parents[1] / "vendor" / "fonts"
C = dict(rosa="#F6B7C9", morado="#9B7BC4", azul="#9FCBEA", amarillo="#F7E39A", negro="#222222", blanco="#FFFFFF",
         beige="#E9D8BC", gris="#9A9A9A", rojo="#C8302E", verde="#2E7D46", fucsia="#F15D95")   # filamentos del taller + fucsia de su logo (POR COMPRAR)
S = 'stroke="#444" stroke-width="0.7" stroke-linejoin="round"'
logo = OUT / "logo" / "logo_blanco.png"; lw, lh = Image.open(logo).size
logo64 = base64.b64encode(logo.read_bytes()).decode()

def brillo(x, y, r, col):
    p = " ".join(f"{x + (r if i % 2 == 0 else r*0.3)*math.cos(math.pi/2 + i*math.pi/4):.1f},"
                 f"{y - (r if i % 2 == 0 else r*0.3)*math.sin(math.pi/2 + i*math.pi/4):.1f}" for i in range(8))
    return f'<polygon points="{p}" fill="{col}" {S}/>'

def labial(x, y0):          # x = centro, y0 = piso
    o = [f'<rect x="{x-13}" y="{y0-52}" width="26" height="52" rx="3" fill="{C["negro"]}" {S}/>',
         f'<rect x="{x-13}" y="{y0-58}" width="26" height="7" rx="1.5" fill="{C["amarillo"]}" {S}/>',
         f'<rect x="{x-10}" y="{y0-80}" width="20" height="23" fill="{C["amarillo"]}" {S}/>',
         f'<path d="M{x-8.5},{y0-80} L{x-8.5},{y0-98} Q{x-8.5},{y0-103} {x-3},{y0-106} L{x+8.5},{y0-115} L{x+8.5},{y0-80} Z" fill="{C["rojo"]}" {S}/>',
         f'<path d="M{x-5},{y0-97} Q{x-4},{y0-101} {x},{y0-103}" fill="none" stroke="#fff" stroke-width="1.4" stroke-linecap="round" opacity=".8"/>',
         f'<rect x="{x-9}" y="{y0-44}" width="18" height="30" rx="2" fill="{C["fucsia"]}" {S}/>',
         f'<text x="{x}" y="{y0-25}" font-size="7" font-family="Fredoka" font-weight="700" fill="#fff" text-anchor="middle">A</text>']
    return "".join(o)

def rimel(x, y0):
    o = [f'<rect x="{x-9}" y="{y0-78}" width="18" height="78" rx="6" fill="{C["negro"]}" {S}/>',
         f'<rect x="{x-9}" y="{y0-44}" width="18" height="10" fill="{C["fucsia"]}" {S}/>',
         f'<rect x="{x-6}" y="{y0-84}" width="12" height="7" rx="1" fill="{C["amarillo"]}" {S}/>']
    # varita recargada a un lado
    bx, by = x + 18, y0
    o.append(f'<g transform="rotate(-8 {bx} {by})">'
             f'<rect x="{bx-7}" y="{by-46}" width="14" height="46" rx="5" fill="{C["morado"]}" {S}/>'
             f'<rect x="{bx-1.3}" y="{by-88}" width="2.6" height="44" fill="{C["gris"]}" {S}/>'
             f'<path d="M{bx-6},{by-108} Q{bx},{by-112} {bx+6},{by-108} L{bx+5},{by-84} Q{bx},{by-81} {bx-5},{by-84} Z" fill="{C["negro"]}" {S}/>'
             + "".join(f'<line x1="{bx-7.5}" y1="{by-105+k*3.3}" x2="{bx+7.5}" y2="{by-105+k*3.3}" stroke="{C["negro"]}" stroke-width="1.3" stroke-linecap="round"/>' for k in range(7))
             + '</g>')
    return "".join(o)

def frente():
    o = []
    o.append(f'<rect x="-104" y="-20" width="208" height="20" rx="3" fill="{C["blanco"]}" {S}/>')
    o.append(f'<text x="0" y="-7" font-size="6.5" font-weight="700" fill="{C["fucsia"]}" text-anchor="middle" font-family="Fredoka" letter-spacing="0.4">ACERCA TU CELULAR ✦</text>')
    o.append(f'<path d="M-52,-20 L-52,-140 Q-52,-192 0,-192 Q52,-192 52,-140 L52,-20 Z" fill="{C["fucsia"]}" {S}/>')
    o.append(f'<path d="M-47,-25 L-47,-140 Q-47,-187 0,-187 Q47,-187 47,-140 L47,-25 Z" fill="none" stroke="#fff" stroke-width="1.2"/>')
    w = 84; h = w * lh / lw
    o.append(f'<image href="data:image/png;base64,{logo64}" x="{-w/2}" y="-178" width="{w}" height="{h:.1f}"/>')
    for y, t in ((-114, "EL SECRETO DE"), (-105, "TU MEJOR VERSIÓN")):
        o.append(f'<text x="0" y="{y}" font-size="6.8" font-weight="700" fill="#fff" text-anchor="middle" font-family="Fredoka" letter-spacing="0.6">{t}</text>')
    o.append(f'<text x="0" y="-84" font-size="12" fill="{C["amarillo"]}" text-anchor="middle" font-family="Pacifico">maquillaje</text>')
    for x, ic in ((-27, "WA"), (0, "IG"), (27, "$")):
        o.append(f'<circle cx="{x}" cy="-48" r="10.5" fill="#fff" {S}/><text x="{x}" y="-44.5" font-size="8.5" fill="{C["fucsia"]}" '
                 f'text-anchor="middle" font-family="Fredoka" font-weight="700">{ic}</text>')
    o.append(f'<text x="0" y="-31" font-size="4.6" fill="#fff" text-anchor="middle" font-family="Fredoka" font-weight="600">WhatsApp · Instagram · Pago</text>')
    o.append(labial(-76, -20)); o.append(rimel(64, -20))
    for x, y, r, col in ((-64, -170, 6, C["amarillo"]), (-82, -150, 3.5, C["rosa"]), (-58, -126, 3, C["blanco"]),
                         (62, -172, 5.5, C["rosa"]), (80, -146, 4, C["amarillo"]), (58, -150, 2.8, C["blanco"])):
        o.append(brillo(x, y, r, col))
    o.append(f'<line x1="-112" y1="0" x2="-112" y2="-200" stroke="#c0392b" stroke-width="0.5"/><text x="-111" y="-196" font-size="5" fill="#c0392b">200 mm</text>')
    return "".join(o)

svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-116 -205 232 212" width="700" height="640">{frente()}</svg>'
html = ('<!doctype html><html><head><meta charset="utf-8"><style>'
        f'@font-face{{font-family:Fredoka;font-weight:700;src:url("file://{F}/Fredoka-700.ttf")}}'
        f'@font-face{{font-family:Fredoka;font-weight:600;src:url("file://{F}/Fredoka-600.ttf")}}'
        f'@font-face{{font-family:Pacifico;src:url("file://{F}/Pacifico-Regular.ttf")}}'
        'body{margin:0;background:#f4f1ec;font-family:Fredoka;color:#333;width:760px}h1{text-align:center;margin:14px 0 2px;font-size:24px}'
        'p{text-align:center;margin:0 0 8px;color:#666;font-size:13px}.c{background:#fff;border-radius:14px;padding:10px;margin:0 auto 14px;width:720px}</style></head><body>'
        '<h1>Alquimia · tótem 20 cm · boceto</h1><p>Panel en el rosa de su logo con el logo en blanco · labial y rímel a los lados · 3 botones NFC</p>'
        f'<div class="c">{svg}</div></body></html>')
(OUT / "boceto.html").write_text(html, encoding="utf-8"); print("ok")
