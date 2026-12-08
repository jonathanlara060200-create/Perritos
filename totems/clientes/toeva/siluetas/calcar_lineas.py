"""Calca siluetas desde dibujos de línea (cada parte = zona encerrada por sus líneas).
Ignora textos sueltos (marca de agua) quedándose solo con el dibujo más grande.
Salidas: siluetas/<nombre>_zonas.png (zonas numeradas en color) y <nombre>_lineas.png, <nombre>_silueta.png."""
import pathlib, sys, json
import numpy as np, cv2
from PIL import Image
D = pathlib.Path(__file__).parent; R = D.parent / "referencias"


def calcar(nombre, archivo, K, umbral_linea, corte_abajo=1.0, grosor=3):
    a = np.asarray(Image.open(R / archivo).convert("L")).astype(np.float32)
    a[int(a.shape[0] * corte_abajo):] = 255                       # quita la marca de agua de abajo
    a = cv2.resize(a, None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC)
    a = np.pad(a, 40, constant_values=255)
    lineas = (a < umbral_linea).astype(np.uint8)
    lineas = cv2.dilate(lineas, np.ones((grosor, grosor), np.uint8))
    # el dibujo = componente de líneas más grande (descarta textos sueltos)
    n, l, st, _ = cv2.connectedComponentsWithStats(lineas)
    k = 1 + int(np.argmax(st[1:, 4])); lineas = (l == k).astype(np.uint8)
    libre = 1 - lineas
    n, l, st, _ = cv2.connectedComponentsWithStats(libre, connectivity=4)
    fondo = l[0, 0]
    silueta = (l != fondo)
    zonas = []
    for i in range(1, n):
        if i == fondo or st[i][4] < 0.002 * silueta.sum():
            continue
        ys, xs = np.where(l == i)
        zonas.append(dict(id=i, area=int(st[i][4]), x=[int(xs.min()), int(xs.max())], y=[int(ys.min()), int(ys.max())],
                          cx=float(xs.mean()), cy=float(ys.mean())))
    zonas.sort(key=lambda z: z["cy"])
    vis = np.full(a.shape + (3,), 255, np.uint8)
    rng = np.random.default_rng(3)
    for j, z in enumerate(zonas):
        vis[l == z["id"]] = rng.integers(80, 230, 3)
        cv2.putText(vis, str(j), (int(z["cx"]) - 8, int(z["cy"]) + 8), 0, 0.9, (0, 0, 0), 2)
    vis[lineas > 0] = (30, 30, 30)
    Image.fromarray(vis).save(D / f"{nombre}_zonas.png")
    np.save(D / f"{nombre}_etiquetas.npy", l); np.save(D / f"{nombre}_lineas.npy", lineas)
    json.dump(zonas, open(D / f"{nombre}_zonas.json", "w"), indent=1)
    for j, z in enumerate(zonas):
        print(nombre, j, z)


calcar("botella", "linea_botella.png", 4, 110)
calcar("vaso", "linea_vaso.png", 6, 215, corte_abajo=0.86, grosor=5)
