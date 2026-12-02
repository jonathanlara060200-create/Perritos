"""Compara tipografías candidatas contra las letras del logo (M, I, S, I, N) y las ordena por parecido (IoU)."""
import glob, pathlib, sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
D = pathlib.Path(__file__).parent
FUENTES = sys.argv[1]
a = np.asarray(Image.open(D / "logo_30anos_a.png").convert("RGB")).astype(np.float32)
K = 8
big = cv2.resize(a, None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4)
hsv = cv2.cvtColor(np.clip(big, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
H, S, V = hsv[..., 0] * 2, hsv[..., 1], hsv[..., 2]
g = np.clip((S - 40) / 80, 0, 1) * ((H > 90) & (H < 190)) * np.clip((230 - V) / 60, 0, 1)
g = cv2.GaussianBlur(g, (0, 0), K * 0.35)
m = (g > 0.45).astype(np.uint8)
n, l, st, cen = cv2.connectedComponentsWithStats(m)
comps = sorted([(st[i][0], i) for i in range(1, n) if st[i][4] > 400 * K], key=lambda t: t[0])
# letras por orden horizontal: la M sale en 2 pedazos; la O (anillos) son varias piezas concéntricas
grandes = [i for _, i in comps]
xs_ = {i: st[i][0] for i in grandes}
ws_ = {i: st[i][2] for i in grandes}
altas = [i for i in grandes if st[i][3] > 0.9 * max(st[j][3] for j in grandes)]
altas.sort(key=lambda i: xs_[i])
# M = dos primeras columnas altas, luego I, S, I; N = la última; lo que queda en medio es la O
grupos = {"M": altas[0:2], "I": [altas[2]], "S": [altas[3]], "I2": [altas[4]], "N": [altas[-1]]}
glyphs = {}
for nombre, ids in grupos.items():
    mm = np.isin(l, ids)
    ys, xs = np.where(mm)
    glyphs[nombre] = mm[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8)
    cv2.imwrite(str(D / f"glifo_{nombre}.png"), glyphs[nombre] * 255)
o_ids = [i for i in range(1, n) if i not in sum(grupos.values(), []) and st[i][4] > 30 * K]
o_mask = np.isin(l, o_ids)
np.save(D / "o_mascara.npy", o_mask)
info_px = dict(K=K, letras={k: [int(v) for v in st[ids[0]][:2]] for k, ids in grupos.items()})


def render(fuente, ch, alto, ancho=None):
    f = ImageFont.truetype(fuente, 400)
    img = Image.new("L", (600, 600), 0); ImageDraw.Draw(img).text((100, 50), ch, font=f, fill=255)
    arr = np.asarray(img) > 127
    ys, xs = np.where(arr)
    arr = arr[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8)
    k = alto / arr.shape[0]
    w = ancho if ancho else max(1, int(arr.shape[1] * k))     # con ancho: se ajusta a la caja de la letra del logo
    return cv2.resize(arr * 255, (w, alto), interpolation=cv2.INTER_AREA) > 127


def iou(ref, cand):
    h = ref.shape[0]; w = max(ref.shape[1], cand.shape[1])
    A = np.zeros((h, w), bool); B = np.zeros((h, w), bool)
    A[:, (w - ref.shape[1]) // 2:(w - ref.shape[1]) // 2 + ref.shape[1]] = ref > 0
    B[:, (w - cand.shape[1]) // 2:(w - cand.shape[1]) // 2 + cand.shape[1]] = cand
    return (A & B).sum() / max((A | B).sum(), 1)


res = []
for fuente in sorted(glob.glob(FUENTES + "/*.ttf")):
    if "fredoka" in fuente:
        continue
    vals = {k: iou(gm, render(fuente, k[0], gm.shape[0], gm.shape[1])) for k, gm in glyphs.items()}
    res.append((float(np.mean(list(vals.values()))), pathlib.Path(fuente).stem, {k: round(v, 3) for k, v in vals.items()}))
res.sort(reverse=True)
for r in res[:10]:
    print(f"{r[0]:.3f}  {r[1]:40s} {r[2]}")
json.dump([dict(iou=r[0], fuente=r[1], letras=r[2]) for r in res], open(D / "comparacion_fuentes.json", "w"), indent=1)
