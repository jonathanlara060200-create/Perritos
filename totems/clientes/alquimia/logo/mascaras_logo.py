"""Separa el logo de Alquimia (blanco sobre rosa) en máscaras para el modelo 3D, tal cual del archivo:
palabra, sol, ramitas y estrellitas. Quita puntitos, líneas delgadas y textos chicos (el lema se hace con fuente).
Salidas: logo/m_*.png (blanco = pieza) y logo/medidas_logo.json (px del original)."""
import json, pathlib
import numpy as np, cv2
from PIL import Image
D = pathlib.Path(__file__).parent
K = 3                                                              # escala de trabajo (más detalle en las orillas)
a = np.asarray(Image.open(D.parent / "referencias" / "logo_original.jpg").convert("RGB"))
a = cv2.resize(a, None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4)
b = (a.min(-1) > 190).astype(np.uint8)
n, l, st, c = cv2.connectedComponentsWithStats(b)
grupos = {k: np.zeros(b.shape, bool) for k in ("palabra", "sol", "ramas", "estrella_ia", "estrella_abajo")}
for i in range(1, n):
    x, y, w, h, ar = st[i] / np.array([K, K, K, K, K * K]); cx, cy = c[i] / K
    if ar < 250:                                                   # puntitos y letras del lema
        continue
    if 540 <= cy <= 840 and not (1060 <= x and y < 600):
        grupos["palabra"] |= l == i
    elif 480 <= cx <= 770 and 285 <= cy <= 565 and y > 280:
        grupos["sol"] |= l == i
    elif ar > 4000 and 350 <= cy <= 600:
        grupos["ramas"] |= l == i
    elif 1060 <= cx and 560 <= cy <= 640:
        grupos["estrella_ia"] |= l == i
    elif 850 <= cy <= 930 and h > 30:
        grupos["estrella_abajo"] |= l == i
med = {}
for k, m in grupos.items():
    ys, xs = np.where(m)
    med[k] = dict(x0=xs.min() / K, x1=xs.max() / K, y0=ys.min() / K, y1=ys.max() / K)
    Image.fromarray((m * 255).astype(np.uint8)).save(D / f"m_{k}.png")
med["K"] = K
json.dump(med, open(D / "medidas_logo.json", "w"), indent=1)
vis = np.zeros(b.shape + (3,), np.uint8)
for m, col in zip(grupos.values(), [(255, 255, 255), (250, 220, 120), (140, 220, 140), (120, 180, 255), (255, 120, 200)]):
    vis[m] = col
Image.fromarray(vis).resize((1254, 1254)).save(D / "m_vista.png")
print(json.dumps(med, indent=1))
