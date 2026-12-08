"""Boceto: tótem Toeva & More (vaso tipo quencher y botella tipo free sip personalizados)."""
import base64, pathlib
OUT = pathlib.Path(__file__).parent
logo = base64.b64encode((OUT / "logo" / "logo_original.png").read_bytes()).decode()
C = dict(rosa="#F6B7C9", morado="#9B7BC4", lila="#C9B3E6", azul="#9FCBEA", verde="#2E7D46", amarillo="#F7E39A",
         blanco="#fff", negro="#222", beige="#E9D8BC", gris="#9A9A9A")
S = 'stroke="#555" stroke-width="0.6"'

def vaso_asa(x, y, col, nombre):
    """Vaso térmico tipo "quencher": arriba ancho, escalón a una base angosta, asa cuadrada grande, tapa plana con aro y popote."""
    top, step, w1, w0 = y - 96, y - 34, 19, 13          # alto 96; escalón a 34 mm del piso; medio-anchos
    cuerpo = (f'<path d="M{x-w1},{top+12} L{x+w1},{top+12} L{x+w1-2},{step} Q{x+w1-3},{step+4} {x+w0},{step+7} '
              f'L{x+w0-1},{y-3} Q{x+w0-1},{y} {x+w0-4},{y} L{x-w0+4},{y} Q{x-w0+1},{y} {x-w0+1},{y-3} L{x-w0},{step+7} '
              f'Q{x-w1+3},{step+4} {x-w1+2},{step} Z" fill="{col}" {S}/>')
    asa = (f'<path d="M{x+w1-1},{top+20} L{x+w1+15},{top+20} Q{x+w1+20},{top+20} {x+w1+20},{top+26} L{x+w1+20},{step-14} '
           f'Q{x+w1+20},{step-8} {x+w1+14},{step-8} L{x+w1-1},{step-8}" fill="none" stroke="{col}" stroke-width="7" stroke-linejoin="round"/>'
           f'<path d="M{x+w1-1},{top+20} L{x+w1+15},{top+20} Q{x+w1+20},{top+20} {x+w1+20},{top+26} L{x+w1+20},{step-14} '
           f'Q{x+w1+20},{step-8} {x+w1+14},{step-8} L{x+w1-1},{step-8}" fill="none" stroke="#555" stroke-width="0.5"/>')
    tapa = (f'<rect x="{x-w1-1}" y="{top+6}" width="{2*w1+2}" height="6" fill="{C["gris"]}" {S}/>'
            f'<rect x="{x-w1}" y="{top}" width="{2*w1}" height="7" rx="2" fill="{C["blanco"]}" {S}/>'
            f'<rect x="{x+4}" y="{top-18}" width="4" height="20" rx="1.5" fill="{C["blanco"]}" {S}/>')
    txt = (f'<text x="{x}" y="{top+44}" font-size="11" fill="#fff" text-anchor="middle" font-family="Pacifico, cursive" '
           f'stroke="#555" stroke-width="0.3" paint-order="stroke">{nombre}</text>')
    # asa hacia afuera (izquierda): se refleja la figura, el nombre no
    return f'<g transform="translate({2*x},0) scale(-1,1)">{asa + cuerpo + tapa}</g>' + txt


def botella(x, y, col, nombre, aro, tapa_c, pico):
    """Botella tipo "free sip": cuerpo alto, aro de color, tapa abombada con pico abatible y asa para cargar."""
    top = y - 104
    cuerpo = f'<rect x="{x-14}" y="{top+26}" width="28" height="{104-26}" rx="6" fill="{col}" {S}/>'
    aro_ = f'<rect x="{x-14}" y="{top+21}" width="28" height="6" rx="1" fill="{aro}" {S}/>'
    tapa = f'<path d="M{x-14},{top+21} L{x-14},{top+12} Q{x-12},{top+2} {x},{top+2} Q{x+12},{top+2} {x+14},{top+12} L{x+14},{top+21} Z" fill="{tapa_c}" {S}/>'
    pico_ = f'<path d="M{x-2},{top+4} L{x+10},{top-6} L{x+16},{top-1} L{x+12},{top+9} Z" fill="{pico}" {S}/>'
    asa = (f'<path d="M{x+8},{top+6} q12,-4 10,10" fill="none" stroke="{pico}" stroke-width="3"/>')
    txt = (f'<text x="{x}" y="{top+66}" font-size="9.5" fill="#fff" text-anchor="middle" font-family="Pacifico, cursive" '
           f'stroke="#555" stroke-width="0.3" paint-order="stroke" transform="rotate(-90 {x} {top+66})">{nombre}</text>')
    return cuerpo + aro_ + tapa + asa + pico_ + txt


def plumon(x, y, ang, col):
    return (f'<g transform="rotate({ang} {x} {y})"><rect x="{x-4}" y="{y-60}" width="8" height="52" rx="3" fill="{C["blanco"]}" {S}/>'
            f'<rect x="{x-4}" y="{y-60}" width="8" height="14" rx="3" fill="{col}" {S}/><polygon points="{x-3},{y-8} {x+3},{y-8} {x},{y}" fill="{col}" {S}/></g>')

def estrella(x, y, r, col):
    import math
    p = " ".join(f"{x + (r if i % 2 == 0 else r*0.45)*math.cos(math.pi/2 + i*math.pi/4):.1f},{y - (r if i % 2 == 0 else r*0.45)*math.sin(math.pi/2 + i*math.pi/4):.1f}" for i in range(8))
    return f'<polygon points="{p}" fill="{col}" {S}/>'

def frente():
    o = []
    o.append(f'<rect x="-84" y="-20" width="168" height="20" rx="3" fill="{C["rosa"]}" {S}/>')
    o.append(f'<text x="0" y="-7" font-size="6.5" font-weight="700" fill="#fff" text-anchor="middle" font-family="Fredoka" stroke="#555" stroke-width="0.2" paint-order="stroke">ACERCA TU CELULAR</text>')
    for x, col in ((-46, C["morado"]), (0, C["blanco"]), (46, C["verde"])):
        o.append(f'<rect x="{x-14}" y="-24" width="28" height="5" rx="2" fill="{col}" {S}/>')
    # panel arco
    o.append(f'<path d="M-52,-20 L-52,-140 Q-52,-192 0,-192 Q52,-192 52,-140 L52,-20 Z" fill="{C["blanco"]}" {S}/>')
    o.append(f'<path d="M-47,-25 L-47,-140 Q-47,-187 0,-187 Q47,-187 47,-140 L47,-25 Z" fill="none" stroke="{C["lila"]}" stroke-width="2" stroke-dasharray="3 2"/>')
    o.append(f'<image href="data:image/png;base64,{logo}" x="-38" y="-182" width="76" height="76"/>')
    o.append(f'<text x="0" y="-92" font-size="8" font-weight="700" fill="{C["morado"]}" text-anchor="middle" font-family="Fredoka">TERMOS Y PLUMONES</text>')
    o.append(f'<text x="0" y="-82" font-size="8" font-weight="700" fill="{C["morado"]}" text-anchor="middle" font-family="Fredoka">PERSONALIZADOS</text>')
    o.append(f'<text x="0" y="-64" font-size="13" fill="{C["rosa"]}" text-anchor="middle" font-family="Pacifico, cursive" stroke="#555" stroke-width="0.3" paint-order="stroke">¡con tu nombre!</text>')
    for x, ic in ((-30, "IG"), (0, "🛍"), (30, "WA")):
        o.append(f'<rect x="{x-9}" y="-50" width="18" height="18" rx="4" fill="{C["lila"]}" {S}/><text x="{x}" y="-37" font-size="8" fill="#fff" text-anchor="middle" font-family="Arial" font-weight="900">{ic}</text>')
    # lados: vaso con asa (izq), botella + plumones (der)
    from PIL import Image as _I
    for f, xl, h in (("vaso_color.png", -122, 112), ("botella_color.png", 56, 104)):
        im = _I.open(OUT / "siluetas" / f); w = h * im.width / im.height
        b64 = base64.b64encode((OUT / "siluetas" / f).read_bytes()).decode()
        o.append(f'<image href="data:image/png;base64,{b64}" x="{xl}" y="{-20 - h}" width="{w:.1f}" height="{h}"/>')
    for x, y, r, col in ((-62, -150, 6, C["amarillo"]), (60, -160, 5, C["rosa"]), (-100, -150, 3.5, C["lila"]), (74, -128, 4, C["amarillo"])):
        o.append(estrella(x, y, r, col))
    o.append(f'<line x1="-125" y1="0" x2="-125" y2="-200" stroke="#c0392b" stroke-width="0.5"/><text x="-123" y="-100" font-size="5" fill="#c0392b">200 mm</text>')
    return "".join(o)

svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-128 -205 246 212" width="700" height="603">{frente()}</svg>'
html = ('<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@600;700&family=Pacifico&display=swap" rel="stylesheet">'
        '<style>body{margin:0;background:#f4f1ec;font-family:Fredoka;color:#333}h1{text-align:center;margin:16px 0 4px}p{text-align:center;margin:0 0 8px;color:#666}'
        '.c{background:#fff;border-radius:14px;padding:12px;margin:0 auto 20px;width:730px;box-shadow:0 2px 8px #0001}</style></head><body>'
        '<h1>Toeva & More · tótem 20 cm · boceto</h1><p>Logo chico arriba · lo que vendes al frente: vaso térmico tipo quencher y botella tipo free sip, personalizados con nombre</p>'
        f'<div class="c">{svg}</div></body></html>')
(OUT / "boceto.html").write_text(html, encoding="utf-8")
