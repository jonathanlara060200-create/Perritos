"""Colorea los termos calcados de los dibujos de línea (Owala / Stanley) con los colores de Toeva
y un nombre personalizado. Salida: vaso_color.png y botella_color.png (fondo transparente)."""
import pathlib, sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
D = pathlib.Path(__file__).parent
FONT = str(D.parents[2] / "vendor" / "fonts" / "Pacifico-Regular.ttf")
def hx(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
ROSA, AZUL, MORADO, LILA, AMARILLO, BLANCO = "#F6B7C9", "#9FCBEA", "#9B7BC4", "#9B7BC4", "#F7E39A", "#FFFFFF"  # solo filamentos del taller


def pintar(nombre, colores, huecos, cuerpo, texto, salida, vertical=False):
    l = np.load(D / f"{nombre}_etiquetas.npy"); lineas = np.load(D / f"{nombre}_lineas.npy") > 0
    zonas = json.load(open(D / f"{nombre}_zonas.json"))
    if texto is None:                                    # en chiquito la línea se pierde: la engrosamos
        lineas = cv2.dilate(lineas.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    fondo = l[0, 0]
    sil = l != fondo
    for j in huecos:                                     # hoyo del asa = transparente
        sil &= l != zonas[j]["id"]
    sil = sil & ~(lineas & ~(cv2.dilate((sil & ~lineas).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0))
    if texto is None:                                    # contorno exterior grueso para que se lea en chiquito
        aro = (cv2.dilate(sil.astype(np.uint8), np.ones((35, 35), np.uint8)) > 0) & ~sil
        sil = sil | aro; lineas = lineas | aro
    rgb = np.zeros(l.shape + (3,), np.uint8); asignado = np.zeros(l.shape, bool)
    for j, c in colores.items():
        z = l == zonas[j]["id"]; rgb[z] = hx(c); asignado |= z
    # zonitas sin color (detalles muy chicos) toman el color de la parte vecina más cercana
    _, idx = cv2.distanceTransformWithLabels((~asignado).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(asignado); tabla = rgb[ys, xs]
    falta = sil & ~asignado & ~lineas
    rgb[falta] = tabla[idx[falta] - 1]
    rgb[lineas] = (70, 70, 70)
    out = np.dstack([rgb, sil.astype(np.uint8) * 255])
    im = Image.fromarray(out)
    if texto is None:
        im.crop(im.getbbox()).save(D / salida); return
    zc = l == zonas[cuerpo]["id"]; yy, xx = np.where(zc)
    cx, cy = (xx.min() + xx.max()) / 2, (yy.min() + yy.max()) / 2
    ancho = (xx.max() - xx.min()) if not vertical else (yy.max() - yy.min())
    f = ImageFont.truetype(FONT, int(ancho * 0.7 / max(len(texto), 3) * 1.6))
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    d.text((cx, cy), texto, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(70, 70, 70, 255))
    if vertical:
        capa = capa.rotate(90, center=(cx, cy))
    capa.putalpha(Image.fromarray(np.minimum(np.asarray(capa)[..., 3], zc * 255).astype(np.uint8)))
    im = Image.alpha_composite(im, capa)
    im.crop(im.getbbox()).save(D / salida)


# Stanley: 0 popote, 1 tapa, 2 aro, 3 hoyo del asa, 4 asa, 5 cuerpo, 6 aro, 7 base
pintar("vaso", {0: LILA, 1: BLANCO, 2: MORADO, 4: ROSA, 5: ROSA, 6: MORADO, 7: ROSA}, [3], 5,
       sys.argv[1] if len(sys.argv) > 1 else "Sofi", "vaso_color.png")
# Owala: 0 pico, 1 asa/correa, 2 tapa, 3 botón, 4 aro, 5 cuerpo
pintar("botella", {0: MORADO, 1: MORADO, 2: AMARILLO, 3: ROSA, 4: ROSA, 5: AZUL}, [], 5,
       sys.argv[2] if len(sys.argv) > 2 else "Vale", "botella_color.png", vertical=True)
# owalitas chiquitos para la corona del panel (sin nombre); orden: pico, correa, tapa, botón, aro, cuerpo
MINIS = [(ROSA, ROSA, AZUL, AMARILLO, AMARILLO, MORADO), (MORADO, MORADO, ROSA, AZUL, AZUL, AMARILLO),
         (AMARILLO, AMARILLO, MORADO, AZUL, MORADO, ROSA), (MORADO, MORADO, AZUL, ROSA, ROSA, BLANCO),
         (ROSA, ROSA, MORADO, AMARILLO, AMARILLO, AZUL)]
for i, c in enumerate(MINIS):
    pintar("botella", dict(enumerate(c)), [], 5, None, f"mini_{i}.png")
print("ok")
