"""Saca lo blanco del logo de Alquimia y quita lo que no se imprime bien:
puntitos, líneas delgadas y el texto chiquito 'PRODUCTOS DE BELLEZA'. Salida: logo/logo_blanco.png (blanco sobre transparente)."""
import pathlib
import numpy as np, cv2
from PIL import Image
D = pathlib.Path(__file__).parent
a = np.asarray(Image.open(D.parent / "referencias" / "logo_original.jpg").convert("RGB")).astype(int)
a = cv2.resize(a.astype(np.uint8), None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
blanco = ((a.min(-1) > 200)).astype(np.uint8)
H = blanco.shape[0]
blanco[int(H * 0.79):] = 0                                   # fuera "PRODUCTOS DE BELLEZA"
n, l, st, _ = cv2.connectedComponentsWithStats(blanco)
keep = np.zeros_like(blanco)
for i in range(1, n):
    x, y, w, h, ar = st[i]
    if ar < 900: continue                                    # puntitos
    if h < 14 and w > 120: continue                          # líneas delgadas
    keep[l == i] = 1
out = np.zeros(keep.shape + (4,), np.uint8); out[keep > 0] = (255, 255, 255, 255)
im = Image.fromarray(out); im = im.crop(im.getbbox()); im.save(D / "logo_blanco.png"); print(im.size)
