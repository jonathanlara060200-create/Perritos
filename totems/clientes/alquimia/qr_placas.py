"""Alquimia · placas QR de 38 × 38 mm para los huecos del panel (WhatsApp izq., Instagram der.).

- Placa blanca de 1.6 mm (queda al ras del hueco de 38.4 × 1.6 mm del panel).
- Módulos del QR y el nombre ("WhatsApp" / "Instagram") en NEGRO, incrustados 0.6 mm en la cara.
- Se imprimen BOCA ABAJO: la cara sale lisa de la cama y el QR queda nítido (sin pausas).
- Ranura 1 blanco · ranura 2 negro. Verifica que el QR se lea antes de escribir.

Uso:  python3 totems/clientes/alquimia/qr_placas.py salida.3mf "Nombre=URL" ["Nombre=URL" ...] [vista.png]
"""
import sys
from pathlib import Path
import numpy as np, manifold3d as mf, segno, cv2
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "la_mision"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "blender"))
from plaquita_acerca import escribir, a_trimesh, rect_red  # noqa: E402
from colores_celular_3mf import aplicar  # noqa: E402

LADO, GROSOR, INC, RADIO = 38.0, 1.6, 0.6, 1.5
MARGEN_ARRIBA, ALTO_TXT = 1.6, 4.2
FONT = str(Path(__file__).resolve().parents[2] / "vendor" / "fonts" / "Fredoka-700.ttf")


def texto(s, alto):
    tp = TextPath((0, 0), s, size=10, prop=FontProperties(fname=FONT))
    polys = [np.asarray(p, float) for p in tp.to_polygons(closed_only=True) if len(p) > 2]
    cs = mf.CrossSection([p[:-1] if np.allclose(p[0], p[-1]) else p for p in polys], mf.FillRule.EvenOdd)
    b = cs.bounds(); k = alto / (b[3] - b[1])
    return cs.scale((k, k)).translate((-(b[0] + b[2]) / 2 * k, -b[1] * k)), (b[2] - b[0]) * k


def placa(nombre, url):
    q = segno.make(url, error="m", boost_error=False)
    mat = np.array(q.matrix, bool); n = mat.shape[0]
    zona_qr = LADO - MARGEN_ARRIBA - (ALTO_TXT + 2.6)          # alto disponible para el QR
    mod = min(zona_qr, LADO - 4) / n
    x0, ytop = -n * mod / 2, LADO / 2 - MARGEN_ARRIBA
    cuadros = [mf.CrossSection.square((mod + 0.002, mod + 0.002)).translate((x0 + c * mod - 0.001, ytop - (r + 1) * mod - 0.001))
               for r in range(n) for c in range(n) if mat[r, c]]
    negro = mf.CrossSection.batch_boolean(cuadros, mf.OpType.Add)
    txt, ancho = texto(nombre, ALTO_TXT)
    y_txt = -LADO / 2 + (LADO / 2 - MARGEN_ARRIBA - n * mod - (-LADO / 2) - ALTO_TXT) / 2
    if ancho > LADO - 4:
        txt = txt.scale(((LADO - 4) / ancho, 1))
    negro = negro + txt.translate((0, y_txt))
    cuerpo = rect_red(LADO, LADO, RADIO, 0, 0)
    negro = negro ^ cuerpo.offset(-0.8, mf.JoinType.Miter)
    tile = mf.Manifold.extrude(cuerpo, GROSOR)                  # cara en z = GROSOR
    neg = mf.Manifold.extrude(negro, INC).translate((0, 0, GROSOR - INC))
    blanco = tile - neg
    # imagen de la cara para verificar el QR
    px = 20; img = np.full((int(LADO * px) + 80, int(LADO * px) + 80), 255, np.uint8)
    cv2.fillPoly(img, [np.round((np.asarray(p) * [1, -1] + LADO / 2) * px + 40).astype(np.int32)
                       for p in negro.to_polygons()], 0)   # todas juntas: los huecos quedan blancos
    img = cv2.copyMakeBorder(img, 60, 60, 60, 60, cv2.BORDER_CONSTANT, value=255)
    leido = cv2.QRCodeDetector().detectAndDecode(img)[0]
    assert leido == url, f"el QR de {nombre} no se lee bien ({leido!r})"
    print(f"{nombre}: QR v{q.version} {n}×{n}, módulo {mod:.2f} mm → se lee: {leido}")
    gira = np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, GROSOR]], float)   # boca abajo (cara en la cama)
    return a_trimesh(blanco.transform(gira)), a_trimesh(neg.transform(gira)), img


if __name__ == "__main__":
    args = [a for a in sys.argv[1:]]
    sal = args.pop(0)
    vista = args.pop() if args and args[-1].endswith(".png") else None
    piezas, imgs = [], []
    for j, a in enumerate(args):
        nombre, url = a.split("=", 1)
        b, ng, img = placa(nombre, url)
        for t in (b, ng):
            assert t.is_watertight, nombre
        piezas.append((f"qr_{nombre.lower()}", [(f"qr_{nombre.lower()}_blanco", 1, b), (f"qr_{nombre.lower()}_negro", 2, ng)],
                       (130 + (j - (len(args) - 1) / 2) * 46, 130)))
        imgs.append(img)
    escribir(sal, piezas)
    aplicar(sal, ["blanco", "negro"])
    print("→", sal)
    if vista:
        cv2.imwrite(vista, np.hstack(imgs))
