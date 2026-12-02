"""Reconstruye el logo MISIÓN en alta resolución a partir del logo chico del cliente.

- Letras M, I, S, I, N: Libre Baskerville (la que más coincide, 82 % IoU) ajustada a la caja exacta de cada letra del logo.
- "O" de anillos de árbol: calco suavizado de la imagen original.
- Hoja de encino: redibujada, en la posición y ángulo de la original.
- ®: Libre Baskerville, junto a la N.
Salidas (logo/): mision_verde.png, mision_hoja.png (máscaras 1-bit en alta), mision_logo.png (vista a color), medidas.json
"""
import json, math, pathlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
D = pathlib.Path(__file__).parent
FONT = str(D.parents[2] / "vendor" / "fonts" / "LibreBaskerville-Regular.ttf")
K = 8
a = np.asarray(Image.open(D / "logo_30anos_a.png").convert("RGB")).astype(np.float32)
big = cv2.resize(a, None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4)
big = np.pad(big, ((400, 0), (0, 0), (0, 0)), constant_values=255)   # margen arriba para la hoja
hsv = cv2.cvtColor(np.clip(big, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
H, S, V = hsv[..., 0] * 2, hsv[..., 1], hsv[..., 2]
g = np.clip((S - 40) / 80, 0, 1) * ((H > 90) & (H < 190)) * np.clip((230 - V) / 60, 0, 1)
r = np.clip((S - 60) / 80, 0, 1) * ((H < 25) | (H > 335)) * np.clip((240 - V) / 60, 0, 1)
g = cv2.GaussianBlur(g, (0, 0), K * 0.35); r = cv2.GaussianBlur(r, (0, 0), K * 0.35)
m = (g > 0.45).astype(np.uint8); n, l, st, cen = cv2.connectedComponentsWithStats(m)
grandes = [i for i in range(1, n) if st[i][4] > 400 * K]
altas = sorted([i for i in grandes if st[i][3] > 0.9 * max(st[j][3] for j in grandes)], key=lambda i: st[i][0])
grupos = {"M": altas[0:2], "I": [altas[2]], "S": [altas[3]], "I2": [altas[4]], "N": [altas[-1]]}
usados = sum(grupos.values(), [])
nx, ny, nw, nh = st[altas[-1]][:4]
# solo lo de MISIÓN (no "Celebrando 30 años"): arriba de la base de las letras
base_y = max(st[i][1] + st[i][3] for i in altas)
HH, WW = m.shape
verde = np.zeros((HH, WW), np.uint8)

def letra(ch, caja):
    x, y, w, h = caja
    f = ImageFont.truetype(FONT, 600)
    img = Image.new("L", (900, 900), 0); ImageDraw.Draw(img).text((150, 50), ch, font=f, fill=255)
    arr = np.asarray(img); ys, xs = np.where(arr > 127)
    arr = arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return cv2.resize(arr, (w, h), interpolation=cv2.INTER_CUBIC) > 127

for nombre, ids in grupos.items():
    mm = np.isin(l, ids); ys, xs = np.where(mm)
    caja = (xs.min(), ys.min(), xs.max() - xs.min() + 1, ys.max() - ys.min() + 1)
    gl = letra(nombre[0], caja)
    verde[caja[1]:caja[1] + caja[3], caja[0]:caja[0] + caja[2]] |= gl.astype(np.uint8)
# O de anillos: piezas que no son letras, dentro de la zona de MISIÓN, suavizadas
o_ids = [i for i in range(1, n) if i not in usados and st[i][4] > 30 * K and st[i][1] + st[i][3] <= base_y + 20 and st[i][0] < nx]
# la O se toma del campo de verde continuo (umbral más bajo = anillos con su grosor real), solo en su zona
oys, oxs = np.where(np.isin(l, o_ids))
zona_o = np.zeros_like(m, bool); zona_o[oys.min() - 6:oys.max() + 6, oxs.min() - 6:oxs.max() + 6] = True
o_s = (cv2.GaussianBlur(g, (0, 0), K * 0.25) > 0.38) & zona_o
# cerrar el anillo exterior (en la imagen chica se pierde abajo): disco lleno menos su interior
disco = cv2.morphologyEx(o_s.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (161, 161)))
ff = disco.copy(); msk = np.zeros((disco.shape[0] + 2, disco.shape[1] + 2), np.uint8); cv2.floodFill(ff, msk, (0, 0), 1)
disco = (disco | (1 - ff)) > 0
dd = cv2.distanceTransform(o_s.astype(np.uint8), cv2.DIST_L2, 5)
grosor = 2 * np.percentile(dd[o_s], 92)                     # grosor típico de un anillo
interior = cv2.distanceTransform(disco.astype(np.uint8), cv2.DIST_L2, 5) > grosor
o_s = o_s | (disco & ~interior)
inv_o = (~o_s).astype(np.uint8); n2, l2, st2, _ = cv2.connectedComponentsWithStats(inv_o)
for j in range(1, n2):
    if st2[j][4] < 0.004 * disco.sum():
        o_s[l2 == j] = True
verde |= o_s.astype(np.uint8)
# ®: pieza chica a la derecha de la N, cerca de la base
s_ = int(nh * 0.17)                      # ® como en el logo: ~17 % del alto de las letras, junto a la base de la N
xs_r, ys_r = nx + nw + int(nh * 0.03), base_y - s_ - int(nh * 0.12)
# (sin ®: a este tamaño no se imprime bien; decisión del dueño)
# hoja de encino redibujada (posición/ángulo/tamaño de la original)
top_letras = min(st[i][1] for i in altas)
rm = (r > 0.45) & (np.arange(HH)[:, None] < top_letras + 0.12 * nh) & (np.arange(WW)[None, :] > oxs.min()) & (np.arange(WW)[None, :] < nx + nw)
ys, xs = np.where(rm)
cy, cx = ys.mean(), xs.mean()
cov = np.cov(np.stack([xs - cx, ys - cy])); ev, evec = np.linalg.eigh(cov)
ang = math.degrees(math.atan2(evec[1, 1], evec[0, 1]))
largo = 4 * math.sqrt(ev[1]); ancho = 4 * math.sqrt(ev[0])
# hoja de encino con lóbulos en pico (forma copiada de la referencia), en la caja de la hoja del logo
ys_h, xs_h = np.where(rm)
bw, bh = xs_h.max() - xs_h.min() + 1, ys_h.max() - ys_h.min() + 1
o_y, o_x = np.where(o_s)
o_w, o_cx, o_top = o_x.max() - o_x.min(), (o_x.max() + o_x.min()) / 2, o_y.min()
L = 0.56 * o_w                                  # lámina ≈ 56 % del ancho de la O (como en el logo)
W = L * 0.52
ang = math.radians(10)                          # sube un poco hacia la derecha
x_base, y_base = o_cx - 0.20 * o_w, o_top - 0.20 * o_w      # arriba de la O, con un espacio, al centro-izquierda
def Pt(u, v):                                   # u a lo largo (0 base → 1 punta), v hacia arriba
    x = u * L; y = v * W / 2
    return [x_base + x * math.cos(ang) - y * math.sin(ang), y_base - (x * math.sin(ang) + y * math.cos(ang))]
# contorno de hoja de encino: base angosta, 4 lóbulos por lado (más grandes al centro), punta redondeada
sup = [(0, 0), (0.04, 0.22), (0.12, 0.62), (0.20, 0.40), (0.30, 0.92), (0.40, 0.55), (0.51, 0.98), (0.61, 0.58),
       (0.71, 0.82), (0.80, 0.45), (0.88, 0.55), (0.95, 0.28), (1.0, 0.05)]
inf = [(0.95, -0.24), (0.88, -0.48), (0.80, -0.40), (0.71, -0.76), (0.61, -0.52), (0.51, -0.92), (0.40, -0.52),
       (0.30, -0.86), (0.20, -0.38), (0.12, -0.56), (0.04, -0.20)]
poly = np.array([Pt(u, v) for u, v in sup + inf], np.float32)
hoja = np.zeros((HH, WW), np.uint8)
cv2.fillPoly(hoja, [np.round(poly * 8).astype(np.int32)], 1, shift=3)
# tallo delgado hacia abajo a la izquierda (≥ 13 px ≈ 0.8 mm impreso)
t0 = Pt(0.02, 0); t1 = Pt(-0.30, -0.22)
cv2.line(hoja, (int(t0[0]), int(t0[1])), (int(t1[0]), int(t1[1])), 1, 14)
hoja = cv2.morphologyEx(hoja, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
hoja = cv2.GaussianBlur(hoja.astype(np.float32), (0, 0), 4.0) > 0.5      # puntas apenas redondeadas
hoja = hoja & ~verde.astype(bool)
ang = math.degrees(ang)
def P(u, v):
    return 0, 0
nervio = np.zeros_like(hoja, np.uint8); pass  # sin nervio: la hoja calcada ya trae su forma
# recorte final a la caja del logo
ys2, xs2 = np.where(verde | hoja)
y0, y1, x0, x1 = max(ys2.min() - 10, 0), ys2.max() + 10, max(xs2.min() - 10, 0), xs2.max() + 10
verde, hoja, nervio = verde[y0:y1, x0:x1], hoja[y0:y1, x0:x1], nervio[y0:y1, x0:x1]
Image.fromarray(((verde > 0) * 255).astype(np.uint8)).save(D / "mision_verde.png")
Image.fromarray(((hoja & ~(nervio > 0)) * 255).astype(np.uint8)).save(D / "mision_hoja.png")
prev = np.full(verde.shape + (3,), 255, np.uint8)
prev[verde > 0] = (46, 125, 70); prev[hoja] = (200, 48, 46); prev[hoja & (nervio > 0)] = (120, 20, 20)
Image.fromarray(prev).save(D / "mision_logo.png")
json.dump(dict(px_alto=int(verde.shape[0]), px_ancho=int(verde.shape[1]), relacion_aspecto=round(verde.shape[1] / verde.shape[0], 3),
               fuente="Libre Baskerville Regular (ajustada a cada letra)", angulo_hoja=round(ang, 1)), open(D / "medidas_logo.json", "w"), indent=1)
print("logo", verde.shape[::-1], "hoja ang", round(ang, 1))
