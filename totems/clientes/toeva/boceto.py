"""Boceto: tótem Toeva & More (termos personalizados estilo vaso con asa / botella deportiva + plumones)."""
import base64, pathlib
OUT = pathlib.Path(__file__).parent
logo = base64.b64encode((OUT / "logo" / "logo_original.png").read_bytes()).decode()
C = dict(rosa="#F6B7C9", morado="#9B7BC4", lila="#C9B3E6", azul="#9FCBEA", verde="#2E7D46", amarillo="#F7E39A",
         blanco="#fff", negro="#222", beige="#E9D8BC")
S = 'stroke="#555" stroke-width="0.6"'

def vaso_asa(x, y, col, nombre):   # vaso térmico con asa y popote (forma genérica)
    return (f'<path d="M{x-17},{y-82} L{x+17},{y-82} L{x+13},{y-8} Q{x+12},{y} {x+6},{y} L{x-6},{y} Q{x-12},{y} {x-13},{y-8} Z" fill="{col}" {S}/>'
            f'<path d="M{x-15},{y-66} q-16,2 -14,22 q2,18 16,20" fill="none" stroke="{col}" stroke-width="6"/>'
            f'<path d="M{x-15},{y-66} q-16,2 -14,22 q2,18 16,20" fill="none" stroke="#555" stroke-width="0.6"/>'
            f'<rect x="{x-19}" y="{y-90}" width="38" height="9" rx="3" fill="{C["blanco"]}" {S}/>'
            f'<rect x="{x+3}" y="{y-112}" width="4" height="24" rx="1.5" fill="{C["rosa"]}" {S}/>'
            f'<text x="{x}" y="{y-40}" font-size="11" fill="#fff" text-anchor="middle" font-family="Pacifico, cursive" stroke="#555" stroke-width="0.3" paint-order="stroke" transform="rotate(-8 {x} {y-40})">{nombre}</text>')

def botella(x, y, col, nombre):    # botella deportiva con tapa de asa
    return (f'<rect x="{x-14}" y="{y-80}" width="28" height="80" rx="9" fill="{col}" {S}/>'
            f'<rect x="{x-12}" y="{y-92}" width="24" height="13" rx="4" fill="{C["blanco"]}" {S}/>'
            f'<path d="M{x-8},{y-92} q8,-14 16,0" fill="none" stroke="{C["blanco"]}" stroke-width="4"/>'
            f'<path d="M{x-8},{y-92} q8,-14 16,0" fill="none" stroke="#555" stroke-width="0.5"/>'
            f'<text x="{x}" y="{y-38}" font-size="9.5" fill="#fff" text-anchor="middle" font-family="Pacifico, cursive" stroke="#555" stroke-width="0.3" paint-order="stroke" transform="rotate(-90 {x} {y-38})">{nombre}</text>')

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
    o.append(vaso_asa(-70, -20, C["azul"], "Sofi"))
    o.append(botella(68, -20, C["morado"], "Vale"))
    o.append(plumon(86, -64, 18, C["rosa"])); o.append(plumon(92, -60, 28, C["amarillo"])); o.append(plumon(80, -66, 8, C["verde"]))
    for x, y, r, col in ((-62, -150, 6, C["amarillo"]), (60, -160, 5, C["rosa"]), (-78, -120, 3.5, C["lila"]), (74, -128, 4, C["amarillo"])):
        o.append(estrella(x, y, r, col))
    o.append(f'<line x1="-114" y1="0" x2="-114" y2="-200" stroke="#c0392b" stroke-width="0.5"/><text x="-112" y="-100" font-size="5" fill="#c0392b">200 mm</text>')
    return "".join(o)

svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-118 -205 236 212" width="680" height="611">{frente()}</svg>'
html = ('<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Fredoka:wght@600;700&family=Pacifico&display=swap" rel="stylesheet">'
        '<style>body{margin:0;background:#f4f1ec;font-family:Fredoka;color:#333}h1{text-align:center;margin:16px 0 4px}p{text-align:center;margin:0 0 8px;color:#666}'
        '.c{background:#fff;border-radius:14px;padding:12px;margin:0 auto 20px;width:710px;box-shadow:0 2px 8px #0001}</style></head><body>'
        '<h1>Toeva & More · tótem 20 cm · boceto</h1><p>Logo chico arriba · lo que vendes al frente: vaso térmico con asa y botella deportiva personalizados con nombre, plumones</p>'
        f'<div class="c">{svg}</div></body></html>')
(OUT / "boceto.html").write_text(html, encoding="utf-8")
