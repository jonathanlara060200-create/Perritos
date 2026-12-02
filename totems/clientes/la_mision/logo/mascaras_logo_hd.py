"""Máscaras del logo en alta (logo_hd.png): verde (letras + O) y hoja; sin ®.
Sobrescribe logo/mision_verde.png y logo/mision_hoja.png, que usa construir_mision.py."""
import pathlib
import numpy as np, cv2
from PIL import Image
D = pathlib.Path(__file__).parent
a = np.asarray(Image.open(D / "logo_hd.png").convert("RGB")).astype(np.float32)
K = 2
big = cv2.resize(a, None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4)
hsv = cv2.cvtColor(np.clip(big, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
H, S, V = hsv[..., 0] * 2, hsv[..., 1], hsv[..., 2]
g = np.clip((S - 35) / 70, 0, 1) * ((H > 90) & (H < 200)) * np.clip((235 - V) / 60, 0, 1)
c = np.clip((S - 35) / 70, 0, 1) * ((H < 50) | (H > 330)) * np.clip((235 - V) / 60, 0, 1)
g = cv2.GaussianBlur(g, (0, 0), 1.2) > 0.5; c = cv2.GaussianBlur(c, (0, 0), 1.2) > 0.5
# quitar la ®: pieza chica a la derecha de la N, cerca de la base
ys, xs = np.where(g)
alto_letras = ys.max() - ys.min()
for _ in range(5):                       # la ® son 2 piezas (círculo y R): se quitan hasta que no quede nada chico a la derecha
    n, l, st, cen = cv2.connectedComponentsWithStats(g.astype(np.uint8))
    xmax = np.where(g)[1].max()
    quitar = [i for i in range(1, n) if st[i][0] + st[i][2] >= xmax - 2 and st[i][3] < 0.25 * alto_letras]
    if not quitar:
        break
    for i in quitar:
        g[l == i] = False
# también quita motas
n, l, st, _ = cv2.connectedComponentsWithStats(g.astype(np.uint8))
for i in range(1, n):
    if st[i][4] < 60:
        g[l == i] = False
c &= ~g
ys, xs = np.where(g | c)
y0, y1, x0, x1 = max(ys.min() - 10, 0), ys.max() + 10, max(xs.min() - 10, 0), xs.max() + 10
g, c = g[y0:y1, x0:x1], c[y0:y1, x0:x1]
Image.fromarray((g * 255).astype(np.uint8)).save(D / "mision_verde.png")
Image.fromarray((c * 255).astype(np.uint8)).save(D / "mision_hoja.png")
prev = np.full(g.shape + (3,), 255, np.uint8); prev[g] = (46, 125, 70); prev[c] = (200, 48, 46)
Image.fromarray(prev).save(D / "mision_logo.png")
print("logo", g.shape[::-1])
