"""Calca el logo de La Misión (PNG chico) a vectores, conservando la tipografía y el dibujo originales.
Sale logo/verde.svg, logo/hoja.svg y una vista previa a tamaño grande."""
import pathlib
import numpy as np, cv2, vtracer
from PIL import Image
D = pathlib.Path(__file__).parent
a = np.asarray(Image.open(D / "logo_original.png").convert("RGB")).astype(np.float32)
x0, x1, y0, y1 = 24, 195, 76, 149                    # recorte con margen
a = a[y0:y1, x0:x1]
K = 10
big = cv2.resize(a, None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4)
hsv = cv2.cvtColor(np.clip(big, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
H, S, V = hsv[..., 0] * 2, hsv[..., 1], hsv[..., 2]
# "cuánto verde" y "cuánto café" como campos continuos → umbral a la mitad (bordes suaves y fieles)
g = np.clip((S - 40) / 80, 0, 1) * ((H > 90) & (H < 190)) * np.clip((230 - V) / 60, 0, 1)
c = np.clip((S - 40) / 80, 0, 1) * (((H < 45) | (H > 330))) * np.clip((230 - V) / 60, 0, 1)
g = cv2.GaussianBlur(g, (0, 0), K * 0.35); c = cv2.GaussianBlur(c, (0, 0), K * 0.35)
mg = (g > 0.45).astype(np.uint8) * 255; mc = (c > 0.45).astype(np.uint8) * 255
for nombre, m in (("verde", mg), ("hoja", mc)):
    Image.fromarray(255 - m).save(D / f"{nombre}_mascara.png")
    vtracer.convert_image_to_svg_py(str(D / f"{nombre}_mascara.png"), str(D / f"{nombre}.svg"), colormode="binary",
                                    mode="spline", filter_speckle=8, corner_threshold=60, length_threshold=4.0,
                                    splice_threshold=45, path_precision=3)
prev = np.full(mg.shape + (3,), 255, np.uint8)
prev[mg > 0] = (46, 125, 70); prev[mc > 0] = (233, 216, 188)
Image.fromarray(prev).save(D / "logo_calcado_preview.png")
print("tamaño calcado px:", mg.shape[::-1])
