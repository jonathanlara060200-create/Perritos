"""Boceto de composición: tótem Grupo Forestal La Misión (mezcla panel redondo + capas + base NFC)."""
import math, pathlib
OUT = pathlib.Path(__file__).parent
C = dict(verde="#2E7D46", verde_osc="#1F5A32", rojo="#C8302E", beige="#E9D8BC", negro="#222", blanco="#fff", gris="#9A9A9A", azul="#9FCBEA")
S = 'stroke="#444" stroke-width="0.5"'

def anillos(cx, cy, r, n, col, w=1.1, wob=0.06, seed=1):
    out = []
    for i in range(1, n + 1):
        rr = r * i / n
        pts = []
        for k in range(73):
            a = 2 * math.pi * k / 72
            q = rr * (1 + wob * math.sin(3 * a + i + seed) * (i / n))
            pts.append(f"{cx + q*math.cos(a):.2f},{cy + q*math.sin(a):.2f}")
        out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="{w}"/>')
    return "".join(out)

def pino(x, ybase, h, w):
    o = [f'<rect x="{x-2.5}" y="{ybase-6}" width="5" height="8" fill="{C["negro"]}" {S}/>']
    for i in range(3):
        y0 = ybase - 6 - i * h * 0.27; ww = w * (1 - i * 0.25)
        o.append(f'<polygon points="{x-ww/2},{y0} {x+ww/2},{y0} {x},{y0 - h*0.45}" fill="{C["verde"]}" {S}/>')
    return "".join(o)

def hoja(x, y, s, ang, col):
    # hoja de encino estilizada (lóbulos)
    lob = "".join(f'<circle cx="{x + s*0.35*math.cos(math.radians(ang)) * t + (s*0.18 if k%2 else -s*0.18)*math.sin(math.radians(ang))}" '
                  f'cy="{y + s*0.35*math.sin(math.radians(ang)) * t - (s*0.18 if k%2 else -s*0.18)*math.cos(math.radians(ang))}" r="{s*0.16}" fill="{col}"/>'
                  for k, t in enumerate([-0.9, -0.5, -0.1, 0.3, 0.7]))
    return (f'<ellipse cx="{x}" cy="{y}" rx="{s*0.42}" ry="{s*0.2}" transform="rotate({ang} {x} {y})" fill="{col}" {S}/>' + lob +
            f'<line x1="{x - s*0.45*math.cos(math.radians(ang))}" y1="{y - s*0.45*math.sin(math.radians(ang))}" x2="{x + s*0.45*math.cos(math.radians(ang))}" y2="{y + s*0.45*math.sin(math.radians(ang))}" stroke="{C["negro"]}" stroke-width="0.6"/>')

def frente():
    o = []
    # base (vista frontal)
    o.append(f'<rect x="-80" y="-20" width="160" height="20" rx="3" fill="{C["verde_osc"]}" {S}/>')
    o.append(f'<text x="0" y="-7" font-size="6.5" font-weight="700" fill="#fff" text-anchor="middle" font-family="Fredoka, Arial">ACERCA TU CELULAR</text>')
    # cubitos de íconos detrás de los botones
    for x, lab, col in ((-38, "WA", C["verde"]), (38, "f", "#3b5998")):
        o.append(f'<rect x="{x-9}" y="-42" width="18" height="22" rx="3" fill="{C["blanco"]}" {S}/>')
        o.append(f'<text x="{x}" y="-26" font-size="{9 if lab=="f" else 6}" font-weight="900" fill="{col}" text-anchor="middle" font-family="Arial">{lab}</text>')
    # pinos detrás, lado izquierdo
    o.append(pino(-62, -20, 70, 34)); o.append(pino(-80, -20, 52, 26))
    # tronco/rodaja lado derecho
    o.append(f'<ellipse cx="70" cy="-48" rx="20" ry="20" fill="{C["beige"]}" {S}/>' + anillos(70, -48, 18, 6, "#b9a27c", 0.9, 0.08, 3))
    o.append(f'<circle cx="70" cy="-48" r="20" fill="none" stroke="{C["negro"]}" stroke-width="3"/>')
    # panel redondo (rodaja de árbol con el logo)
    cx, cy, R = 0, -98, 72
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{C["verde"]}" {S}/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R-6}" fill="{C["blanco"]}" {S}/>')
    o.append(anillos(cx, cy, R - 9, 9, "#e3e8e3", 0.9, 0.05, 2))
    o.append(f'<text x="{cx}" y="{cy-30}" font-size="8" font-weight="700" fill="{C["verde_osc"]}" text-anchor="middle" font-family="DejaVu Serif, serif" letter-spacing="1.5">GRUPO FORESTAL</text>')
    # logo: MISI + O de anillos + N
    o.append(f'<text x="{cx-12}" y="{cy+9}" font-size="27" font-weight="700" fill="{C["verde"]}" text-anchor="middle" font-family="DejaVu Serif, serif">MISI</text>')
    o.append(f'<circle cx="{cx+24.5}" cy="{cy}" r="11" fill="{C["verde"]}"/>' + anillos(cx + 24.5, cy, 10, 5, "#fff", 1.0, 0.1, 5))
    o.append(f'<text x="{cx+46}" y="{cy+9}" font-size="27" font-weight="700" fill="{C["verde"]}" text-anchor="middle" font-family="DejaVu Serif, serif">N</text>')
    o.append(hoja(cx + 38, cy - 15, 12, -35, C["rojo"]))
    o.append(f'<text x="{cx}" y="{cy+28}" font-size="6.5" font-weight="700" fill="{C["negro"]}" text-anchor="middle" font-family="Fredoka, Arial">Mérida, Yucatán</text>')
    # hojas de encino que sobresalen arriba a la derecha (capa frontal)
    o.append(hoja(58, -160, 22, -40, C["rojo"])); o.append(hoja(70, -146, 18, 15, C["verde"]))
    # cota
    o.append(f'<line x1="-98" y1="0" x2="-98" y2="-200" stroke="#c0392b" stroke-width="0.5"/><text x="-96" y="-100" font-size="5" fill="#c0392b">200 mm</text>')
    return "".join(o)

def base_arriba():
    o = [f'<rect x="-80" y="0" width="160" height="62" rx="8" fill="{C["verde_osc"]}" {S}/>',
         f'<rect x="-60" y="4" width="120" height="6.4" fill="#174427" {S}/>',
         f'<text x="0" y="8.6" font-size="3.6" fill="#cfe" text-anchor="middle" font-family="Arial">ranura del panel</text>']
    for x, col, lab in ((-38, C["verde"], "WhatsApp"), (38, "#3b5998", "Facebook / web")):
        o.append(f'<rect x="{x-9}" y="14" width="18" height="8" rx="2" fill="#fff" {S}/>')
        o.append(f'<circle cx="{x}" cy="38" r="16" fill="{col}" {S}/>')
        o.append(f'<circle cx="{x}" cy="38" r="12.8" fill="none" stroke="#d4a017" stroke-dasharray="2 1.5" stroke-width="0.8"/>')
        o.append(f'<text x="{x}" y="60" font-size="4.2" fill="#fff" text-anchor="middle" font-family="Arial">{lab}</text>')
    return "".join(o)

def svg(body, vb, w):
    x, y, ww, hh = vb
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {ww} {hh}" width="{w}" height="{w*hh/ww:.0f}">{body}</svg>'

html = ('<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@600;700&display=swap" rel="stylesheet">'
        '<style>body{margin:0;background:#f4f1ec;font-family:Fredoka,Arial;color:#333}h1{text-align:center;margin:16px 0 4px}p.l{text-align:center;margin:0 0 10px;color:#666}'
        '.row{display:flex;gap:16px;justify-content:center;padding:0 16px 18px;align-items:flex-start}.card{background:#fff;border-radius:14px;padding:12px 14px;box-shadow:0 2px 8px #0001}h2{margin:2px 0 8px;font-size:18px}</style></head><body>'
        '<h1>Grupo Forestal La Misión · tótem 20 cm · boceto</h1><p class="l">Panel redondo tipo rodaja de árbol con el logo · pinos y tronco en capas · base con 2 botones NFC (tags de 25 mm) y cubitos de íconos</p>'
        f'<div class="row"><div class="card"><h2>Vista frontal</h2>{svg(frente(), (-102, -205, 204, 210), 560)}</div>'
        f'<div class="card"><h2>Base vista desde arriba</h2>{svg(base_arriba(), (-84, -4, 168, 70), 460)}</div></div></body></html>')
(OUT / "boceto.html").write_text(html, encoding="utf-8")
