"""Calca las siluetas reales de los termos de referencia (fondo blanco) y separa sus partes por color.
Los logos impresos de las marcas NO se copian: los huecos que dejan en el cuerpo se rellenan.
Salidas en siluetas/: <termo>_<parte>.png (máscaras) y vista_partes.png."""
import pathlib
import numpy as np, cv2
from PIL import Image
D = pathlib.Path(__file__).parent
R = D.parent / "referencias"


def cargar(n, K=3):
    a = np.asarray(Image.open(R / f"ref_{n}.png").convert("RGB")).astype(np.float32)
    a = cv2.resize(a, None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4)
    a = np.pad(a, ((150, 0), (0, 0), (0, 0)), constant_values=255)     # margen arriba (la foto viene cortada)
    a = np.clip(a, 0, 255).astype(np.uint8)
    hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV).astype(np.float32)
    blanco = (hsv[..., 1] < 18) & (hsv[..., 2] > 235)
    n_, l, *_ = cv2.connectedComponentsWithStats(blanco.astype(np.uint8))
    fondo = np.isin(l, [l[0, 0], l[0, -1], l[-1, 0], l[-1, -1]])
    fg = ~fondo
    fg = cv2.morphologyEx(fg.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
    return a, hsv, fg


def rellenar(m):
    m = m.astype(np.uint8).copy(); ff = m.copy(); k = np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8)
    cv2.floodFill(ff, k, (0, 0), 1)
    return (m | (1 - ff)) > 0


def rellenar_chicos(m, frac=0.02):
    """Rellena solo huecos chicos (letras de logos); deja abiertos los grandes (hueco del asa)."""
    inv = (~m).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(inv)
    out = m.copy()
    for i in range(1, n):
        if i != l[0, 0] and st[i][4] < frac * m.sum():
            out[l == i] = True
    return out


def limpiar(m, k=5):
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8))
    return m > 0


def mayor(m):
    n, l, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    return (l == 1 + int(np.argmax(st[1:, 4]))) if n > 1 else m


partes = {}
# ---------- vaso tipo quencher (ref 25: rojo, tapa negra, aro metálico)
a, hsv, fg = cargar(25)
H, S, V = hsv[..., 0] * 2, hsv[..., 1], hsv[..., 2]
rojo = fg & ((H < 20) | (H > 330)) & (S > 90) & (V > 90)
oscuro = fg & (V < 85)
metal = fg & (S < 60) & (V >= 85) & ~rojo
cuerpo_asa = rellenar_chicos(limpiar(mayor(limpiar(rojo | (oscuro & ~(np.arange(fg.shape[0])[:, None] < np.where(rojo)[0].min()))))))
cuerpo_asa = cv2.morphologyEx(cuerpo_asa.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
cuerpo_asa = rellenar_chicos(cuerpo_asa)              # el logo impreso queda dentro: se rellena (el hueco del asa no)
y_top_rojo = np.where(cuerpo_asa)[0].min()
tapa = limpiar(fg & ~cuerpo_asa & (np.arange(fg.shape[0])[:, None] < y_top_rojo + 6))
# separar asa del cuerpo: el cuerpo es lo conectado al centro; el asa es lo que queda a la derecha del borde del cuerpo
cols = np.where(cuerpo_asa.any(0))[0]
abajo = cuerpo_asa[int(cuerpo_asa.shape[0] * 0.85)]
xc = int(np.where(abajo)[0].mean())
ancho_sup = []
for y in range(y_top_rojo, cuerpo_asa.shape[0]):
    fila = np.where(cuerpo_asa[y])[0]
    if len(fila):
        ancho_sup.append(fila)
# borde derecho del cuerpo: en las filas donde no hay asa (parte baja) y extrapolado arriba con la conicidad
filas_baja = [y for y in range(int(cuerpo_asa.shape[0] * 0.70), int(cuerpo_asa.shape[0] * 0.95)) if cuerpo_asa[y].any()]
der_baja = np.array([np.where(cuerpo_asa[y])[0].max() for y in filas_baja])
izq = np.array([np.where(cuerpo_asa[y])[0].min() if cuerpo_asa[y].any() else 0 for y in range(cuerpo_asa.shape[0])])
der = np.zeros(cuerpo_asa.shape[0], int)
for y in range(cuerpo_asa.shape[0]):
    if cuerpo_asa[y].any():
        der[y] = xc + (xc - izq[y])                    # el cuerpo es simétrico: el borde derecho es el espejo del izquierdo
cuerpo = cuerpo_asa & (np.arange(cuerpo_asa.shape[1])[None, :] <= der[:, None] + 2)
asa = cuerpo_asa & ~cuerpo
asa = mayor(limpiar(asa, 7))
# cuerpo limpio y simétrico: orilla izquierda suavizada (mediana por filas, sin brillos) y reflejada
filas = [y for y in range(cuerpo_asa.shape[0]) if cuerpo[y].any()]
y_a, y_b = min(filas), max(filas)
iz = np.array([np.where(cuerpo[y])[0].min() if cuerpo[y].any() else xc for y in range(y_a, y_b + 1)], float)
from scipy.ndimage import median_filter, uniform_filter1d
iz = uniform_filter1d(median_filter(iz, 41), 9)
cuerpo = np.zeros_like(cuerpo_asa)
for i, y in enumerate(range(y_a, y_b + 1)):
    l_ = int(round(iz[i])); r_ = int(round(2 * xc - iz[i]))
    cuerpo[y, l_:r_ + 1] = True
asa = asa & ~cuerpo
popote = mayor(limpiar(tapa & (np.arange(fg.shape[0])[:, None] < np.where(tapa)[0].min() + int(0.12 * fg.shape[0])) & (np.abs(np.arange(fg.shape[1])[None, :] - xc) < fg.shape[1] * 0.1), 3)) if tapa.any() else tapa
partes.update(vaso_cuerpo=cuerpo, vaso_asa=asa, vaso_tapa=tapa & ~popote, vaso_popote=popote)

# ---------- botella tipo free sip (ref 23: cuerpo azul petróleo, tapa azul claro, aro crema, pico azul marino)
a2, hsv2, fg2 = cargar(23)
H, S, V = hsv2[..., 0] * 2, hsv2[..., 1], hsv2[..., 2]
px = a2[fg2].astype(np.float32)
crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.5)
_, lab, cen = cv2.kmeans(px, 4, None, crit, 5, cv2.KMEANS_PP_CENTERS)
cl = np.full(fg2.shape, -1); cl[fg2] = lab.ravel()
ys = np.where(fg2)[0]; y0, y1 = ys.min(), ys.max(); alto = y1 - y0
# el cuerpo es el grupo que domina la mitad de abajo
baja = cl[int(y0 + alto * 0.6):int(y0 + alto * 0.95)]
k_cuerpo = np.bincount(baja[baja >= 0]).argmax()
cuerpo2 = rellenar_chicos(mayor(limpiar(cl == k_cuerpo)))
# cilindro recto: ancho medido a media altura; abajo esquinas redondeadas (sin la sombra del piso)
yy2 = np.where(cuerpo2)[0]; ymed = int((yy2.min() + yy2.max()) / 2)
xs_m = np.where(fg2[ymed])[0]; xl, xr = xs_m.min(), xs_m.max()          # ancho del contorno (no del color)
cuerpo2 = fg2 & (np.arange(fg2.shape[0])[:, None] >= yy2.min()) & (np.arange(fg2.shape[0])[:, None] <= yy2.max())
cuerpo2 = cuerpo2 & (np.arange(cuerpo2.shape[1])[None, :] >= xl) & (np.arange(cuerpo2.shape[1])[None, :] <= xr)
cuerpo2 = rellenar_chicos(cuerpo2)
yb = yy2.max(); rr = int(0.1 * (xr - xl))
for cxr in (xl + rr, xr - rr):
    for y in range(yb - rr, yb + 1):
        for x in range(cxr - rr, cxr + rr + 1):
            if (x < xl + rr or x > xr - rr) and (x - cxr) ** 2 + (y - (yb - rr)) ** 2 > rr ** 2 and abs(x - cxr) <= rr:
                if (x <= xl + rr and cxr == xl + rr) or (x >= xr - rr and cxr == xr - rr):
                    cuerpo2[y, x] = False
y_top_cuerpo = np.where(cuerpo2)[0].min()
resto = fg2 & ~cuerpo2 & (np.arange(fg2.shape[0])[:, None] < y_top_cuerpo + 4)
# aro: franja clara justo arriba del cuerpo; pico: lo más oscuro de la tapa; tapa: lo demás
aro = resto & (np.arange(fg2.shape[0])[:, None] >= y_top_cuerpo - int(alto * 0.035)) & (S < 70) & (V > 170)
aro = limpiar(aro, 3)
pico = mayor(limpiar(resto & (V < 150) & (S > 45), 5))
tapa2 = limpiar(resto & ~aro & ~pico, 5)
def suave(mk, sigma=6):
    return cv2.GaussianBlur(mk.astype(np.float32), (0, 0), sigma) > 0.5
# En la foto la botella está cortada arriba: el pico no se ve completo, así que se dibuja con la forma del de la foto
tapa_tot = (tapa2 | pico)
ys_t, xs_t = np.where(tapa_tot)
x0t, x1t, y0t, y1t = xs_t.min(), xs_t.max(), ys_t.min(), ys_t.max()
wt = x1t - x0t
# tapa abombada: contorno convexo de la tapa (sin la parte cortada), suavizado
hull = cv2.convexHull(np.stack([xs_t, ys_t], 1).astype(np.int32))
tapa2 = np.zeros_like(tapa_tot, np.uint8); cv2.fillPoly(tapa2, [hull], 1); tapa2 = suave(tapa2 > 0, 6)
# pico: tapita redondeada inclinada (sube hacia la derecha) + asa redonda
pico = np.zeros_like(tapa2, np.uint8)
cxp, cyp = int(x0t + wt * 0.66), int(y0t + (y1t - y0t) * 0.10)
caja = cv2.boxPoints(((cxp, cyp), (int(wt * 0.62), int(wt * 0.26)), -24)).astype(np.int32)
cv2.fillPoly(pico, [caja], 1)
pico = suave(cv2.dilate(cv2.erode(pico, np.ones((31, 31), np.uint8)), np.ones((31, 31), np.uint8)) > 0, 4)
asa_p = np.zeros_like(pico, np.uint8)
cv2.ellipse(asa_p, (int(x0t + wt * 0.93), int(y0t + (y1t - y0t) * 0.30)), (int(wt * 0.11), int(wt * 0.14)), 0, -90, 90, 1, int(wt * 0.05))
pico = pico | (asa_p > 0)
tapa2 = tapa2 & ~pico
partes.update(botella_cuerpo=cuerpo2, botella_aro=aro, botella_tapa=tapa2, botella_pico=pico)

for k, m in partes.items():
    ys, xs = np.where(m)
    print(f"{k:16s} px={m.sum():7d}  caja x{xs.min() if len(xs) else -1}-{xs.max() if len(xs) else -1} y{ys.min() if len(ys) else -1}-{ys.max() if len(ys) else -1}")
    Image.fromarray((m * 255).astype(np.uint8)).save(D / f"{k}.png")
# vista de revisión: original | partes coloreadas
def vista(img, ps, cols):
    v = np.full(img.shape, 255, np.uint8)
    for k, c in zip(ps, cols):
        v[partes[k]] = c
    return np.concatenate([img, v], 1)
v1 = vista(a, ["vaso_cuerpo", "vaso_asa", "vaso_tapa", "vaso_popote"], [(246, 183, 201), (200, 120, 160), (120, 120, 120), (40, 40, 40)])
v2 = vista(a2, ["botella_cuerpo", "botella_aro", "botella_tapa", "botella_pico"], [(159, 203, 234), (247, 227, 154), (200, 220, 240), (155, 123, 196)])
h = max(v1.shape[0], v2.shape[0])
pad = lambda v: np.pad(v, ((0, h - v.shape[0]), (0, 0), (0, 0)), constant_values=255)
Image.fromarray(np.concatenate([pad(v1), pad(v2)], 1)).resize((1400, int(1400 * h / (v1.shape[1] + v2.shape[1])))).save(D / "vista_partes.png")
