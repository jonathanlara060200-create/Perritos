"""Bocetos v2 de Toeva & More (concepto "Termo Toeva"): silueta de botella tipo free sip estilo sticker
(contorno negro grueso), beige dominante + negro + rosa bajito. A1 con la mascota asomándose, A2 sin mascota.
Salida: boceto_v2.html → boceto_v2.png (vista de frente, medidas en mm)."""
import pathlib
D = pathlib.Path(__file__).parent; T = D.parents[1]
BEIGE, NEGRO, ROSA, BLANCO = "#E9D8BC", "#222222", "#F6B7C9", "#FFFFFF"
S = 3.0                                    # px por mm
W, H = 200, 215                            # lienzo de cada boceto (mm)
LW = 2.4                                   # contorno negro (mm)


def Y(y):                                  # y en mm sobre el mostrador → coordenada SVG
    return (H - 8 - y) * S


def X(x):
    return (W / 2 + x) * S


def pts(lista):
    return " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in lista)


def termo(mascota):
    o = []
    by = 30                                # la botella arranca sobre la base
    # ---- base (frente + cara de arriba en perspectiva)
    o.append(f'<polygon points="{pts([(-90,0),(90,0),(90,14),(80,30),(-80,30),(-90,14)])}" fill="{BEIGE}" stroke="{NEGRO}" stroke-width="{1.2*S}" stroke-linejoin="round"/>')
    o.append(f'<line x1="{X(-90)}" y1="{Y(14)}" x2="{X(90)}" y2="{Y(14)}" stroke="{NEGRO}" stroke-width="{0.8*S}"/>')
    o.append(f'<text x="{X(0)}" y="{Y(5.2)}" font-family="Fredoka" font-weight="700" font-size="{7.5*S}" fill="{NEGRO}" text-anchor="middle" letter-spacing="{0.6*S}">ACERCA TU CELULAR ✦</text>')
    for x, ic in ((-50, "whatsapp"), (0, "bag-shopping"), (50, "instagram")):
        o.append(f'<ellipse cx="{X(x)}" cy="{Y(21)}" rx="{16*S}" ry="{5.5*S}" fill="{ROSA}" stroke="{NEGRO}" stroke-width="{1.0*S}"/>')
        o.append(f'<image href="{T}/vendor/icons/{ic}.svg" x="{X(x)-4.5*S}" y="{Y(21)-4.5*S}" width="{9*S}" height="{9*S}"/>')
    # ---- botella: asa, tapa, aro, cuerpo
    o.append(f'<path d="M{X(28)},{Y(by+150)} C{X(58)},{Y(by+158)} {X(64)},{Y(by+140)} {X(47)},{Y(by+136)}" stroke="{NEGRO}" stroke-width="{7.5*S}" fill="none" stroke-linecap="round"/>')
    o.append(f'<path d="M{X(28)},{Y(by+150)} C{X(58)},{Y(by+158)} {X(64)},{Y(by+140)} {X(47)},{Y(by+136)}" stroke="{ROSA}" stroke-width="{3.0*S}" fill="none" stroke-linecap="round"/>')
    o.append(f'<path d="M{X(-47)},{Y(by+130)} L{X(-45)},{Y(by+144)} Q{X(-44)},{Y(by+148)} {X(-38)},{Y(by+148.5)} L{X(30)},{Y(by+154)} Q{X(44)},{Y(by+155)} {X(46)},{Y(by+146)} L{X(47)},{Y(by+130)} Z" fill="{ROSA}" stroke="{NEGRO}" stroke-width="{LW*S}" stroke-linejoin="round"/>')
    o.append(f'<path d="M{X(16)},{Y(by+152.5)} L{X(18)},{Y(by+159)} Q{X(30)},{Y(by+163)} {X(40)},{Y(by+158)} L{X(37)},{Y(by+154)} Z" fill="{NEGRO}" stroke="{NEGRO}" stroke-width="{1.5*S}" stroke-linejoin="round"/>')
    o.append(f'<rect x="{X(-50)}" y="{Y(by+130)}" width="{100*S}" height="{6*S}" rx="{2*S}" fill="{ROSA}" stroke="{NEGRO}" stroke-width="{LW*S}"/>')
    o.append(f'<path d="M{X(-50)},{Y(by+124)} L{X(50)},{Y(by+124)} L{X(50)},{Y(by+12)} Q{X(50)},{Y(by)} {X(38)},{Y(by)} L{X(-38)},{Y(by)} Q{X(-50)},{Y(by)} {X(-50)},{Y(by+12)} Z" fill="{BEIGE}" stroke="{NEGRO}" stroke-width="{LW*S}" stroke-linejoin="round"/>')
    # ---- mascota (detrás de la tapa, asomándose por la izquierda)
    if mascota:
        cx, cy, r = -47, by + 140, 17
        o.append(f'<circle cx="{X(cx)}" cy="{Y(cy)}" r="{r*S}" fill="{BEIGE}" stroke="{NEGRO}" stroke-width="{LW*S}"/>')
        # pelo negro: casquete + fleco recto
        o.append(f'<path d="M{X(cx-r)},{Y(cy)} A{r*S},{r*S} 0 0 1 {X(cx+r)},{Y(cy)} L{X(cx+r-2)},{Y(cy-2)} L{X(cx-r+2)},{Y(cy-2)} Z" fill="{NEGRO}"/>')
        o.append(f'<path d="M{X(cx-r+1)},{Y(cy)} L{X(cx-r)},{Y(cy-12)} L{X(cx-r+4)},{Y(cy-6)} Z" fill="{NEGRO}"/>')
        for ex in (-7, 7):
            o.append(f'<ellipse cx="{X(cx+ex)}" cy="{Y(cy-4)}" rx="{2.0*S}" ry="{2.6*S}" fill="{NEGRO}"/>')
            o.append(f'<ellipse cx="{X(cx+ex*1.55)}" cy="{Y(cy-9)}" rx="{3.0*S}" ry="{1.8*S}" fill="{ROSA}"/>')
        o.append(corazon(cx + 11, cy + 9, 9, ROSA))                     # pasador de corazón
    # ---- textos
    o.append(f'<text x="{X(0)}" y="{Y(by+93)}" font-family="Lilita" font-size="{25*S}" fill="{NEGRO}" text-anchor="middle" letter-spacing="{0.3*S}">TOEVA</text>')
    o.append(corazon(O_DX, by + 93 + O_DY, 7.5, ROSA))
    o.append(f'<text x="{X(0)}" y="{Y(by+80)}" font-family="Fredoka" font-weight="700" font-size="{8.5*S}" fill="{NEGRO}" text-anchor="middle" letter-spacing="{1.2*S}">AND MORE</text>')
    o.append(f'<text x="{X(0)}" y="{Y(by+73)}" font-family="Fredoka" font-weight="600" font-size="{4.2*S}" fill="{NEGRO}" text-anchor="middle" letter-spacing="{0.4*S}">· thermos · markers ·</text>')
    # ---- QR (placas blancas aparte, 38 × 38)
    for x, lab in ((-22, "WhatsApp"), (22, "Instagram")):
        o.append(f'<rect x="{X(x-19)}" y="{Y(by+66)}" width="{38*S}" height="{38*S}" rx="{1.5*S}" fill="{BLANCO}" stroke="{NEGRO}" stroke-width="{0.8*S}"/>')
        o.append(f'<text x="{X(x)}" y="{Y(by+45)}" font-family="Fredoka" font-weight="600" font-size="{7*S}" fill="#BBBBBB" text-anchor="middle">QR</text>')
        o.append(f'<text x="{X(x)}" y="{Y(by+20)}" font-family="Fredoka" font-weight="700" font-size="{5*S}" fill="{NEGRO}" text-anchor="middle">{lab}</text>')
    if not mascota:                         # A2: corazón colgando del asa + 2 destellos
        o.append(f'<path d="M{X(59)},{Y(by+143)} Q{X(67)},{Y(by+133)} {X(64)},{Y(by+123)}" stroke="{NEGRO}" stroke-width="{1.2*S}" fill="none"/>')
        o.append(corazon(64, by + 113, 20, ROSA, "&amp;"))
        o.append(destello(-50, by + 162, 8)); o.append(destello(-62, by + 148, 5))
    return "\n".join(o)


from PIL import ImageFont as _IF
_f = _IF.truetype(str(T / "vendor/fonts/LilitaOne-Regular.ttf"), 1000); _ls = 0.3 / 25 * 1000
_tot = sum(_f.getlength(c) for c in "TOEVA") + _ls * 5
O_DX = (-_tot / 2 + _f.getlength("T") + _ls + _f.getlength("O") / 2) / 1000 * 25
_bb = _f.getbbox("O"); O_DY = (_f.getmetrics()[0] - (_bb[1] + _bb[3]) / 2) / 1000 * 25


def corazon(x, y, w, color, txt=""):
    k = w / 32
    d = (f"M{X(x)},{Y(y-10*k)} C{X(x-16*k)},{Y(y+1*k)} {X(x-14*k)},{Y(y+14*k)} {X(x-6*k)},{Y(y+13*k)} "
         f"C{X(x-2*k)},{Y(y+13*k)} {X(x)},{Y(y+10*k)} {X(x)},{Y(y+8*k)} C{X(x)},{Y(y+10*k)} {X(x+2*k)},{Y(y+13*k)} {X(x+6*k)},{Y(y+13*k)} "
         f"C{X(x+14*k)},{Y(y+14*k)} {X(x+16*k)},{Y(y+1*k)} {X(x)},{Y(y-10*k)} Z")
    s = f'<path d="{d}" fill="{color}" stroke="{NEGRO}" stroke-width="{max(0.9, w/14)*S}" stroke-linejoin="round"/>'
    if txt:
        s += f'<text x="{X(x)}" y="{Y(y-1)}" font-family="Lilita" font-size="{w*0.42*S}" fill="{NEGRO}" text-anchor="middle">{txt}</text>'
    return s


def destello(x, y, r):
    p = []
    for i in range(8):
        rr = r if i % 2 == 0 else r * 0.28
        import math
        a = math.pi / 4 * i
        p.append((x + rr * math.sin(a), y + rr * math.cos(a)))
    return f'<polygon points="{pts(p)}" fill="{ROSA}" stroke="{NEGRO}" stroke-width="{1.0*S}" stroke-linejoin="round"/>'


def svg(mascota):
    return f'<svg width="{W*S}" height="{H*S}" viewBox="0 0 {W*S} {H*S}">{termo(mascota)}</svg>'


html = f"""<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:Lilita;src:url('file://{T}/vendor/fonts/LilitaOne-Regular.ttf')}}
@font-face{{font-family:Fredoka;font-weight:700;src:url('file://{T}/vendor/fonts/Fredoka-700.ttf')}}
@font-face{{font-family:Fredoka;font-weight:600;src:url('file://{T}/vendor/fonts/Fredoka-600.ttf')}}
body{{margin:0;background:#F3F0EA;font-family:Fredoka;color:#222;padding:24px}}
h1{{font-weight:700;margin:0 0 4px;font-size:34px;text-align:center}} p{{margin:0 0 16px;text-align:center;font-weight:600;color:#666}}
.row{{display:flex;gap:24px;justify-content:center}} .card{{background:#fff;border-radius:18px;padding:12px 12px 4px;text-align:center}}
h2{{margin:4px 0;font-size:24px}} .sw{{display:flex;gap:10px;justify-content:center;margin-top:14px;font-weight:600}}
.sw span{{display:inline-flex;align-items:center;gap:6px}} .sw i{{width:22px;height:22px;border-radius:50%;border:2px solid #222;display:inline-block}}
</style>
<h1>Toeva &amp; More · tótem v2 · «Termo Toeva»</h1>
<p>Botella estilo sticker con contorno negro · ~19 cm · solo beige, negro y rosa bajito (+ placas QR blancas)</p>
<div class="row"><div class="card"><h2>A1 · con su mascota asomándose</h2>{svg(True)}</div>
<div class="card"><h2>A2 · sin mascota (corazón colgando del asa)</h2>{svg(False)}</div></div>
<div class="sw"><span><i style="background:{BEIGE}"></i>beige (cuerpo y base)</span><span><i style="background:{NEGRO}"></i>negro (contorno y letras)</span><span><i style="background:{ROSA}"></i>rosa bajito (tapa, aro, botones)</span><span><i style="background:#fff"></i>blanco (solo placas QR)</span></div>
"""
(D / "boceto_v2.html").write_text(html, encoding="utf-8")
print("ok")
