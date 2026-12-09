"""Tótem "Toeva & More" v3, estilo expositor plano (como los de Xaro): una sola placa delgada beige parada
en una base delgada. Silueta = arco + vaso tipo quencher (izq.) + botella tipo free sip (der.) recortados
en el mismo plano, con su dibujo en línea negra y tapas rosa. Logo TOEVA (corazón rosa en la O) / AND MORE,
columna de ícono + QR (WhatsApp, Instagram) y base con 3 botones NFC (tags de 25 mm) + "ACERCA TU CELULAR".
Colores: beige, negro y rosa bajito. La placa se imprime BOCA ABAJO (cara lisa); la base boca arriba.

Uso:  python3 totems/clientes/toeva/construir_toeva_v3.py
Salidas en totems/clientes/toeva/totem_v3/: totem.blend, piezas.json
"""
from __future__ import annotations

import io
import json
import math
import pathlib
import sys
import time
import types

import bpy
import cv2
import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).parent
TOT = HERE.parents[1]                                  # totems/
sys.path.insert(0, str(TOT / "blender"))
import relieve as R  # noqa: E402

OUT = HERE / "totem_v3"; OUT.mkdir(exist_ok=True)
NEG = yaml.safe_load(open(TOT / "config" / "negocio.yaml", encoding="utf-8"))
FIL = dict(NEG["filamentos_pla"])
FONT = str(TOT / "vendor" / "fonts" / "Fredoka-700.ttf")
FONT_LEMA = str(TOT / "vendor" / "fonts" / "Fredoka-600.ttf")
FONT_NOMBRE = str(TOT / "vendor" / "fonts" / "Pacifico-Regular.ttf")
SIL = HERE / "siluetas"
ESTRELLA_LOGO = TOT / "clientes" / "alquimia" / "logo" / "m_estrella_ia.png"
TOL, AJUSTE, INLAY = 0.2, 0.1, 0.6
MAX_CARAS = 160000

# ---------------------------------------------------------------- medidas de diseño (mm)
ALTO_BASE = 8.0                                    # alto de la base delgada (la placa arranca aquí)
SLOT_DEPTH = 5.0
PLATE_T = 5.0
ARCO_R = 56.0
ARCO_C = (0.0, ALTO_BASE + 175.0 - ARCO_R)         # arriba llega a ~183
TAB_W = 90.0
TOEVA_ALTO, TOEVA_Y = 19.0, 156.0
AND_ALTO, AND_Y = 8.0, 140.0
SUB_ALTO, SUB_Y = 4.4, 131.5
ICONO, QR_LADO, QR_PROF = 22.0, 38.4, 1.6
FILAS = (("whatsapp", 103.0), ("instagram", 58.0))
ICONO_X, QR_X = -23.2, 15.0
VASO_ALTO, VASO_DER = 100.0, -40.0                 # vaso: alto y orilla derecha
BOTELLA_ALTO, BOTELLA_IZQ = 118.0, 40.0
LINEA = 1.2                                        # grosor del dibujo negro
BASE_W, BASE_Y0, BASE_Y1 = 176.0, -52.0, 12.0
BTN_D, BTN_HUECO, BTN_ALTO = 30.0, 2.5, 4.5
TAG_D, TAG_PROF = 25.0 + 0.6, 1.0
BTN_X, BTN_Y = (-50.0, 0.0, 50.0), -26.0
BOTONES = ("whatsapp", "tienda", "instagram")
R_CANTO = 0.6
GROOVE = 0.4

def hex2lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
MATS, COLL, REGISTRO, T0 = {}, {}, [], time.time()


def material(nombre):
    if nombre not in MATS:
        m = bpy.data.materials.new(nombre); lin = hex2lin(FIL[nombre])
        m.diffuse_color = (*lin, 1); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin, 1); b.inputs["Roughness"].default_value = 0.55
        MATS[nombre] = m
    return MATS[nombre]


def coleccion(n):
    if n not in COLL:
        c = bpy.data.collections.new(n); scene.collection.children.link(c); COLL[n] = c
    return COLL[n]


def cuerpo(nombre, pieza, color, rej, dentro, top, bot, back_y=0.0, suave=1.6, parado=True):
    if not dentro.any():
        print("VACÍO", nombre); return None
    rr, cc = np.where(dentro)
    r0, r1, c0, c1 = max(rr.min() - 1, 0), rr.max() + 2, max(cc.min() - 1, 0), cc.max() + 2
    sub = types.SimpleNamespace(x0=rej.x0 + c0 * rej.res, y1=rej.y1 - r0 * rej.res, res=rej.res)
    top = np.broadcast_to(np.asarray(top, float), dentro.shape)[r0:r1, c0:c1]
    bot = np.broadcast_to(np.asarray(bot, float), dentro.shape)[r0:r1, c0:c1]
    din = dentro[r0:r1, c0:c1]
    top = R.suavizar(top, din, suave); bot = R.suavizar(bot, din, suave)
    v, f = R.malla(sub, din, top, bot)
    me = bpy.data.meshes.new(nombre); nv, nf = len(v), len(f)
    me.vertices.add(nv); me.vertices.foreach_set("co", v.astype(np.float32).ravel())
    me.loops.add(nf * 4); me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    me.polygons.add(nf); me.polygons.foreach_set("loop_start", (np.arange(nf, dtype=np.int32) * 4))
    me.update(calc_edges=True)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    tmp = bpy.data.objects.new("tmp", me); scene.collection.objects.link(tmp)
    ratio = min(1.0, MAX_CARAS / (2.0 * nf))
    if ratio < 1.0:
        mod = tmp.modifiers.new("dec", "DECIMATE"); mod.ratio = ratio; mod.use_collapse_triangulate = True
        me2 = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(tmp); bpy.data.meshes.remove(me); me = me2; me.name = nombre
    else:
        bpy.data.objects.remove(tmp)
    me.shade_smooth()
    try:
        me.set_sharp_from_angle(angle=math.radians(40))
    except Exception:
        pass
    ob = bpy.data.objects.new(nombre, me); ob.data.materials.append(material(color)); coleccion(pieza).objects.link(ob)
    if parado:
        ob.rotation_euler = (math.radians(90), 0, 0); ob.location = (0, back_y, 0)
    REGISTRO.append(dict(objeto=nombre, pieza=pieza, color=color, caras=len(me.polygons)))
    print(f"{nombre:28s} {len(me.polygons):8d} caras  {time.time()-T0:6.1f}s", flush=True)
    return ob


def recorte(ruta, espejo=False):
    """Máscara recortada a su caja."""
    m = np.asarray(Image.open(ruta)) > 127
    ys, xs = np.where(m); m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return m[:, ::-1] if espejo else m


def imagen_en(rej, mascara, xc, yc, ancho_mm):
    """Coloca una máscara centrada en (xc, yc) con un ancho dado (mm)."""
    h, w = mascara.shape
    esc = ancho_mm / w
    mx = ((rej.X - xc) / esc + w / 2).astype(np.float32)
    my = ((yc - rej.Y) / esc + h / 2).astype(np.float32)
    f = cv2.GaussianBlur(mascara.astype(np.float32), (0, 0), 1.0)
    return cv2.remap(f, mx, my, cv2.INTER_LINEAR, borderValue=0) > 0.5


def limpiar(rj, m, mm):
    """Quita detalles más delgados que 2·mm (no se imprimen bien)."""
    return rj.offset(rj.offset(m, -mm), mm) & m


def texto_espaciado(rj, t, alto, xc, yc, espacio, fuente):
    """Texto en mayúsculas con letras espaciadas (mm), centrado en (xc, yc)."""
    f = ImageFont.truetype(fuente, int(round(alto / rj.res)))
    anchos = [f.getlength(ch) for ch in t]
    total = sum(anchos) + espacio / rj.res * (len(t) - 1)
    img = Image.new("L", (rj.C, rj.R), 0); d = ImageDraw.Draw(img)
    px = (xc - rj.x0) / rj.res - total / 2; py = (rj.y1 - yc) / rj.res
    for ch, w in zip(t, anchos):
        d.text((px, py), ch, font=f, fill=255, anchor="lm"); px += w + espacio / rj.res
    return np.asarray(img) > 127


def estrella4(rj, x, y, r, cintura=0.36, rot=0.0):
    """Estrella de 4 puntas = la estrellita del logo (tal cual), del tamaño pedido; centro un poco engrosado."""
    m = imagen_en(rj, recorte(ESTRELLA_LOGO), x, y, 2 * r)
    return m | ((rj.X - x) ** 2 + (rj.Y - y) ** 2 <= (0.26 * r) ** 2)


def elegir_pernos(rj, zona, n, borde, sep):
    d = rj.dist(zona).copy(); pts = []
    for _ in range(n):
        i = int(np.argmax(d))
        if d.flat[i] < borde:
            break
        r, c = np.unravel_index(i, d.shape); x, y = float(rj.X[r, c]), float(rj.Y[r, c]); pts.append((x, y))
        d[(rj.X - x) ** 2 + (rj.Y - y) ** 2 < sep ** 2] = 0
    return pts


def circulos(rj, pts, diam):
    m = np.zeros(rj.X.shape, bool)
    for x, y in pts:
        m |= (rj.X - x) ** 2 + (rj.Y - y) ** 2 <= (diam / 2) ** 2
    return m


def arco(rj, r_extra=0.0, y_min=ALTO_BASE):
    cx, cy = ARCO_C; r = ARCO_R + r_extra
    return (((rj.X - cx) ** 2 + (rj.Y - cy) ** 2 <= r ** 2) | ((np.abs(rj.X - cx) <= r) & (rj.Y <= cy))) & (rj.Y >= y_min)


def corazon(rj, x, y, w):
    pts = []
    for i in range(120):
        t = 2 * math.pi * i / 120
        hx = 16 * math.sin(t) ** 3; hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x + hx * w / 34, y + (hy + 2.5) * w / 34))
    return rj.poligono(pts, en_ref=False)


# ---------------------------------------------------------------- siluetas calcadas (Owala / Stanley)
def cargar(nombre):
    L = np.load(SIL / f"{nombre}_etiquetas.npy").astype(np.int32)
    zonas = json.load(open(SIL / f"{nombre}_zonas.json"))
    L = np.where(L == L[0, 0], -1, L)                                 # fondo = -1, rayas = 0
    ys, xs = np.where(L >= 0)
    return L, zonas, (xs.min(), xs.max(), ys.min(), ys.max())


def etiquetas_en(rj, L, caja, xc, yc, alto_mm, ang=0.0, espejo=False):
    """Muestrea la imagen de etiquetas (vecino más cercano) centrada en (xc, yc), alto dado, girada ang° (antihorario)."""
    x0, x1, y0, y1 = caja; esc = alto_mm / (y1 - y0)
    a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
    dx, dy = rj.X - xc, rj.Y - yc
    u = ca * dx + sa * dy; v = -sa * dx + ca * dy                    # coords locales (sin girar)
    if espejo:
        u = -u
    mx = (u / esc + (x0 + x1) / 2).astype(np.float32); my = ((y0 + y1) / 2 - v / esc).astype(np.float32)
    return cv2.remap(L.astype(np.float32), mx, my, cv2.INTER_NEAREST, borderValue=-1).astype(np.int32)


def nombre_en_etiquetas(L, zonas, j_cuerpo, texto, alto_rel, vertical=False):
    """Escribe el nombre (Pacifico) dentro de la zona del cuerpo como etiqueta 900."""
    zc = L == zonas[j_cuerpo]["id"]; yy, xx = np.where(zc)
    cx, cy = (xx.min() + xx.max()) / 2, (yy.min() + yy.max()) / 2
    lado = (yy.max() - yy.min()) if vertical else (xx.max() - xx.min())
    f = ImageFont.truetype(FONT_NOMBRE, int(lado * alto_rel))
    img = Image.new("L", (L.shape[1], L.shape[0]), 0); d = ImageDraw.Draw(img)
    d.text((cx, cy), texto, font=f, fill=255, anchor="mm")
    if vertical:
        img = img.rotate(90, center=(cx, cy))
    t = (np.asarray(img) > 127) & cv2.erode(zc.astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool)
    return np.where(t, 900, L)


def pintar_termo(rj, G, zonas, colores, huecos, grosor_mm=GROOVE * 1.2, color_nombre=None):
    """De la rejilla de etiquetas G → silueta, mapa de colores y rayitas entre zonas."""
    ids_hueco = {zonas[j]["id"] for j in huecos}
    sil = (G >= 0) & ~np.isin(G, list(ids_hueco))
    sil = rj.offset(rj.offset(sil, 0.3), -0.3) & ~np.isin(G, list(ids_hueco))
    sil = limpiar(rj, sil, 0.3)
    nombres = sorted(set(colores.values()) | ({color_nombre} if color_nombre else set()))
    C = np.full(G.shape, -1, np.int32)
    for j, c in colores.items():
        C[G == zonas[j]["id"]] = nombres.index(c)
    if color_nombre:
        C[G == 900] = nombres.index(color_nombre)
    asig = C >= 0
    _, idx = cv2.distanceTransformWithLabels((~asig).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.where(asig); tabla = C[ys, xs]
    C = np.where(asig, C, tabla[idx - 1]); C = np.where(sil, C, -1)
    k = max(3, int(round(grosor_mm / rj.res)) | 1)
    ker = np.ones((k, k), np.uint8)
    Cn = np.where(sil, C, 0).astype(np.uint8); Cx = np.where(sil, C, 255).astype(np.uint8)
    raya = (cv2.dilate(Cn, ker) != cv2.erode(Cx, ker)) & rj.offset(sil, -0.7)
    return sil, C, nombres, raya


def construir_termo(nombre, pieza, rj, sil, C, nombres, raya, alto, bot):
    """Cuerpo del color dominante + incrustaciones de 0.6 mm de los demás colores + rayitas grabadas entre zonas."""
    i_cuerpo = int(np.argmax([(C == i).sum() for i in range(len(nombres))]))
    top = R.almohada(rj.dist(sil), alto, R_CANTO)
    inlay = np.zeros(sil.shape, bool)
    for i, cname in enumerate(nombres):
        if i == i_cuerpo:
            continue
        m = limpiar(rj, (C == i) & ~raya & sil, 0.2)
        inlay |= m
        cuerpo(f"{nombre}_{cname}", pieza, cname, rj, m, top, top - INLAY, suave=0.3)
    body_top = np.where(raya, top - GROOVE, np.where(inlay, top - INLAY, top))
    cuerpo(nombre, pieza, nombres[i_cuerpo], rj, sil, body_top, bot, suave=0.3)



ROSA, NEGRO, BEIGE = "rosa_bajito", "negro", "beige"
# ================================================================ PLACA (pieza 1)
rp = R.Rejilla(-100, 100, ALTO_BASE - SLOT_DEPTH - 1, ARCO_C[1] + ARCO_R + 2, res=0.1)
arco_m = arco(rp)
LV, ZV, CV = cargar("vaso"); LO, ZO, CO = cargar("botella")
w_v = VASO_ALTO * (CV[1] - CV[0]) / (CV[3] - CV[2]); w_o = BOTELLA_ALTO * (CO[1] - CO[0]) / (CO[3] - CO[2])
Gv = etiquetas_en(rp, LV, CV, VASO_DER - w_v / 2, ALTO_BASE + VASO_ALTO / 2, VASO_ALTO, espejo=True)
Go = etiquetas_en(rp, LO, CO, BOTELLA_IZQ + w_o / 2, ALTO_BASE + BOTELLA_ALTO / 2, BOTELLA_ALTO)


def silueta_termo(G, zonas, huecos):
    hue = np.isin(G, [zonas[j]["id"] for j in huecos])
    s = (G >= 0) & ~hue
    s = rp.offset(rp.offset(s, 0.4), -0.4) & ~hue
    return limpiar(rp, s, 0.4) & (rp.Y >= ALTO_BASE), hue


sil_v, hue_v = silueta_termo(Gv, ZV, [3])           # 3 = hoyo del asa
sil_o, _ = silueta_termo(Go, ZO, [])
tab = (np.abs(rp.X) <= TAB_W / 2) & (rp.Y >= ALTO_BASE - SLOT_DEPTH) & (rp.Y <= ALTO_BASE + 1)
placa = rp.offset(rp.offset(arco_m | sil_v | sil_o, 1.0), -1.0) & ~hue_v & ((rp.Y >= ALTO_BASE) | tab)
placa |= tab
# dibujo en línea negra de los termos (las rayas del calcado, engrosadas) + su contorno donde pisan el arco
lin_v = rp.offset((Gv == 0) & sil_v, LINEA / 2 - 0.2) & sil_v
lin_o = rp.offset((Go == 0) & sil_o, LINEA / 2 - 0.2) & sil_o
borde_v = sil_v & ~rp.offset(sil_v, -LINEA) & (rp.Y > ALTO_BASE + 1.5)
borde_o = sil_o & ~rp.offset(sil_o, -LINEA) & (rp.Y > ALTO_BASE + 1.5)
linea_termos = lin_v | lin_o | (borde_v & arco_m) | (borde_o & arco_m)
tapas = ((Gv == ZV[1]["id"]) | (Go == ZO[2]["id"]) | (Go == ZO[3]["id"]) | (Go == ZO[4]["id"])) & ~linea_termos
tapas = limpiar(rp, tapas & placa, 0.3)
# filete negro fino por dentro del arco (se corta donde pasan los termos)
filete = rp.offset(arco_m, -4.0) & ~rp.offset(arco_m, -4.0 - 0.9) & (rp.Y > ALTO_BASE + 4.0)
filete &= ~rp.offset(sil_v | sil_o, 2.0)
# logo y textos
toeva = texto_espaciado(rp, "TOEVA", TOEVA_ALTO, 0.0, TOEVA_Y, 1.0, FONT)
import scipy.ndimage as ndi  # noqa: E402
hl = ndi.binary_fill_holes(toeva) & ~toeva
lab, n = ndi.label(hl); o_cnt = None
for i in range(1, n + 1):
    yy, xx = np.where(lab == i)
    if len(yy) * rp.res ** 2 > 10 and (o_cnt is None or len(yy) > o_cnt[2]):
        o_cnt = (float(rp.X[0, int(xx.mean())]), float(rp.Y[int(yy.mean()), 0]), len(yy), (xx.max() - xx.min()) * rp.res)
heart = corazon(rp, o_cnt[0], o_cnt[1], o_cnt[3] * 1.05) & rp.offset(hl, -0.35)
and_more = texto_espaciado(rp, "AND MORE", AND_ALTO, 0.0, AND_Y, 1.4, FONT)
sub = texto_espaciado(rp, "· thermos · markers ·", SUB_ALTO, 0.0, SUB_Y, 0.35, FONT_LEMA)
qr = np.zeros(rp.X.shape, bool); iconos = np.zeros(rp.X.shape, bool)
import cairosvg  # noqa: E402


def icono_mascara(nombre, lado_px):
    nombre = {"tienda": "bag-shopping"}.get(nombre, nombre)
    png = cairosvg.svg2png(url=str(TOT / "vendor" / "icons" / f"{nombre}.svg"), output_width=lado_px, output_height=lado_px)
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))[..., 3] > 127


def pegar(rj, m, x, y, lado_mm):
    lado = int(round(lado_mm / rj.res)); ic = icono_mascara(m, lado)
    out = np.zeros(rj.X.shape, bool)
    r0 = int(round((rj.y1 - y) / rj.res)) - lado // 2; c0 = int(round((x - rj.x0) / rj.res)) - lado // 2
    out[r0:r0 + lado, c0:c0 + lado] = ic
    return out


for ic, y in FILAS:
    qr |= rp.rect_redondeado(QR_X - QR_LADO / 2, QR_X + QR_LADO / 2, y - QR_LADO / 2, y + QR_LADO / 2, 1.5)
    iconos |= pegar(rp, ic, ICONO_X, y, ICONO)
cy = ARCO_C[1] - 30
espalda = rp.texto([("Hecho por", 6.5, 0, cy + 12), ("Ajolote de Bolsillo", 10, 0, cy), ("@ajolote_de_bolsillo", 7.5, 0, cy - 11)],
                   FONT, espejo=True) & rp.offset(arco_m, -6)
sin_color = rp.offset(qr, 0.6)
negro_m = limpiar(rp, (toeva | and_more | sub | iconos | linea_termos | filete) & placa & ~sin_color, 0.15)
rosa_m = (heart | tapas) & placa & ~sin_color & ~negro_m
pan_top = R.almohada(rp.dist(placa), PLATE_T, R_CANTO)
color = negro_m | rosa_m
pan_body = np.where(qr, PLATE_T - QR_PROF, np.where(color, pan_top - INLAY, pan_top))
import os  # noqa: E402
if os.environ.get("VISTA"):                          # vista previa rápida de la placa (sin Blender)
    img = np.full(placa.shape + (3,), 245, np.uint8); img[placa] = (233, 216, 188); img[qr] = (255, 255, 255)
    img[negro_m] = (34, 34, 34); img[rosa_m] = (246, 183, 201)
    Image.fromarray(img).resize((placa.shape[1] // 3, placa.shape[0] // 3), Image.LANCZOS).save(os.environ["VISTA"]); sys.exit(0)
cuerpo("placa", "1_placa", BEIGE, rp, placa, pan_body, np.where(espalda, 0.6, 0.0), back_y=PLATE_T, suave=0.6)
cuerpo("placa_negro", "1_placa", NEGRO, rp, negro_m, pan_top, pan_top - INLAY, back_y=PLATE_T, suave=0.3)
cuerpo("placa_rosa", "1_placa", ROSA, rp, rosa_m, pan_top, pan_top - INLAY, back_y=PLATE_T, suave=0.3)
cuerpo("placa_espalda", "1_placa", ROSA, rp, espalda, 0.6 + 0 * pan_top, 0.0, back_y=PLATE_T, suave=0.4)
ys, xs = np.where(placa)
print("PLACA mm: ancho", round((xs.max() - xs.min()) * rp.res, 1), "alto", round((ys.max() - ys.min()) * rp.res, 1))

# ================================================================ BASE delgada (pieza 2) y botones (3)
rb = R.Rejilla(-BASE_W / 2 - 1, BASE_W / 2 + 1, BASE_Y0 - 1, BASE_Y1 + 1, res=0.15)
base = rb.rect_redondeado(-BASE_W / 2, BASE_W / 2, BASE_Y0, BASE_Y1, 8.0)
z_base = R.almohada(rb.dist(base), ALTO_BASE, 1.2)
ranura = (np.abs(rb.X) <= TAB_W / 2 + TOL) & (rb.Y >= -TOL) & (rb.Y <= PLATE_T + TOL)
z_base = np.where(ranura, ALTO_BASE - SLOT_DEPTH, z_base)
dentro_b = base.copy()
for x in BTN_X:
    r2 = (rb.X - x) ** 2 + (rb.Y - BTN_Y) ** 2
    z_base = np.where(r2 <= (BTN_D / 2 + TOL) ** 2, ALTO_BASE - BTN_HUECO, z_base)
    z_base = np.where(r2 <= (TAG_D / 2) ** 2, ALTO_BASE - BTN_HUECO - TAG_PROF, z_base)
txt_b = texto_espaciado(rb, "ACERCA TU CELULAR", 5.0, -3.0, -45.5, 0.8, FONT)
xs_t = np.where(txt_b.any(axis=0))[0]
txt_b |= estrella4(rb, float(rb.X[0, xs_t.max()]) + 5.0, -45.5, 2.8)
txt_b &= rb.offset(base, -2.0)
cuerpo("base", "2_base", BEIGE, rb, dentro_b, np.where(txt_b, z_base - INLAY, z_base), 0.0, parado=False)
cuerpo("base_texto", "2_base", NEGRO, rb, txt_b, z_base, z_base - INLAY, parado=False)
for icono, x in zip(BOTONES, BTN_X):
    rbt = R.Rejilla(x - 16, x + 16, BTN_Y - 16, BTN_Y + 16, res=0.08)
    disco_b = (rbt.X - x) ** 2 + (rbt.Y - BTN_Y) ** 2 <= (BTN_D / 2) ** 2
    z0 = ALTO_BASE - BTN_HUECO
    ztop = z0 + R.almohada(rbt.dist(disco_b), BTN_ALTO, R_CANTO)
    icm = pegar(rbt, icono, x, BTN_Y, 16.0) & rbt.offset(disco_b, -2.0)
    cuerpo(f"boton_{icono}", f"3_boton_{icono}", ROSA, rbt, disco_b, np.where(icm, ztop - INLAY, ztop),
           np.where((rbt.X - x) ** 2 + (rbt.Y - BTN_Y) ** 2 <= (25.6 / 2) ** 2, ztop - 0.8, z0), parado=False)  # hueco Ø25.6 desde atrás: el tag queda a 0.8 mm de la cara (se imprime boca abajo)
    cuerpo(f"boton_{icono}_icono", f"3_boton_{icono}", NEGRO, rbt, icm, ztop, ztop - INLAY, parado=False)

bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "totem.blend"))
json.dump(REGISTRO, open(OUT / "piezas.json", "w"), indent=1, ensure_ascii=False)
print("objetos:", len(REGISTRO))
