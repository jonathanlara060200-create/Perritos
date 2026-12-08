"""Pinta las siluetas calcadas con los colores de Toeva y un nombre personalizado (PNG con fondo transparente)."""
import pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = pathlib.Path(__file__).parent
FONT = str(D.parents[2] / "vendor" / "fonts" / "Pacifico-Regular.ttf")
m = lambda k: np.asarray(Image.open(D / f"{k}.png")) > 127
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)

def pintar(partes, nombre, salida, vertical=False):
    k0 = list(partes)[0]
    import cv2
    out = np.zeros(m(k0).shape + (4,), np.uint8)
    union = np.zeros(m(k0).shape, bool)
    for k, col in partes.items():
        out[m(k)] = hx(col); union |= m(k)
    # rellenar rendijas entre partes (p. ej. cuerpo–asa) con el color del cuerpo
    cerrado = cv2.morphologyEx(union.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
    rendija = cerrado & ~union
    kc = [k for k in partes if k.endswith("cuerpo")][0]
    out[rendija] = hx(partes[kc])
    # contorno gris de cada parte (como dibujo)
    k3 = np.ones((7, 7), np.uint8)
    for k in partes:
        mk = m(k) | (rendija if k == kc else False)
        borde = mk & ~(cv2.erode(mk.astype(np.uint8), k3) > 0)
        out[borde] = (95, 95, 95, 255)
    im = Image.fromarray(out)
    cuerpo = m([k for k in partes if k.endswith("cuerpo")][0]); ys, xs = np.where(cuerpo)
    cx, cy = xs.mean(), ys.min() + (ys.max() - ys.min()) * (0.38 if not vertical else 0.55)
    ancho = (xs.max() - xs.min()) * (0.62 if not vertical else 1.3)
    f = ImageFont.truetype(FONT, int(ancho / max(len(nombre), 3) * 1.6))
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.text((cx, cy), nombre, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(120, 120, 120, 255))
    if vertical:
        capa = capa.rotate(90, center=(cx, cy))
    capa.putalpha(Image.fromarray(np.minimum(np.asarray(capa)[..., 3], cuerpo * 255).astype(np.uint8)))
    im = Image.alpha_composite(im, capa)
    bb = im.getbbox(); im.crop(bb).save(D / salida)

pintar({"vaso_cuerpo": "#F6B7C9", "vaso_asa": "#F6B7C9", "vaso_tapa": "#E6E6E6", "vaso_popote": "#C9B3E6"}, sys.argv[1] if len(sys.argv) > 1 else "Sofi", "vaso_color.png")
pintar({"botella_cuerpo": "#9FCBEA", "botella_aro": "#F6B7C9", "botella_tapa": "#F7E39A", "botella_pico": "#9B7BC4"}, sys.argv[2] if len(sys.argv) > 2 else "Vale", "botella_color.png", vertical=True)
print("ok")
