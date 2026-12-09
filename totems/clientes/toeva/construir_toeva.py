"""Tótem "Toeva & More" (termos personalizados, ~19 cm) en Blender, mismo método que Alquimia:
panel en arco (cuerpo beige, marco rosa bajito) con TOEVA en negro (corazón rosa en la O) y AND MORE /
TERMOS PERSONALIZADOS en morado, 2 huecos para placas QR, corona de 5 owalitas 3D multicolor arriba,
estrellitas amarillas en el borde, vaso tipo quencher ("Sofi") y botella tipo free sip ("Vale") 3D parados
en la base, base beige biselada con "ACERCA TU CELULAR ✦" y 3 botones NFC (tags de 25 mm) con tarjetita.
Solo filamentos del taller. Casi todo se imprime BOCA ABAJO (cara lisa); la base va boca arriba.

Uso:  blender -b -P totems/clientes/toeva/construir_toeva.py   (o python3 con bpy)
Salidas en totems/clientes/toeva/totem/: totem.blend, piezas.json, ensamble.json
Coordenadas "planas" (mm): X derecha, Y altura sobre el mostrador, Z hacia el frente desde la cara del panel.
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

OUT = HERE / "totem"; OUT.mkdir(exist_ok=True)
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
ALTO_BASE, SLOT_DEPTH = 20.0, 10.0
PANEL_T = 6.0
ARCO_C, ARCO_R = (0.0, 108.0), 74.0                # arco: 148 mm de ancho, arriba llega a 182
BORDE = 8.0
HUNDIDO = 0.0
TAB_W = 104.0
TOEVA_ALTO, TOEVA_Y = 21.0, 121.0                  # letras TOEVA (alto de fuente)
AND_ALTO, AND_Y = 9.5, 104.0
TERMOS_ALTO, TERMOS_Y = 5.0, 93.0
CORONA_C, CORONA_R = (0.0, 108.0), 60.0            # owalitas: centro y radio de la corona
MINI_ALTO = 30.0
MINI_ANG = (150, 120, 90, 60, 30)
ESTRELLAS = [(170, 8.5), (105, 7.0), (75, 7.0), (10, 8.5)]
TERMO_T = 4.0                                      # grosor de los termos 3D
VASO_ALTO, VASO_X = 84.0, -70.0
BOTELLA_ALTO, BOTELLA_X = 90.0, 72.0
BASE_W, BASE_Y0, BASE_Y1 = 184.0, -62.0, 14.0
FRONT_Z = 6.0
BTN_D, BTN_HUECO = 32.0, 4.0
BTN_ALTO = BTN_HUECO + 3.5
TAG_D, TAG_PROF = 25.0 + 0.6, 1.0
BTN_X, BTN_Y = (-46.0, 0.0, 46.0), -30.0
BOTONES = ("whatsapp", "tienda", "instagram")
CUBO_W, CUBO_H, CUBO_T, CUBO_Y = 18.0, 22.0, 8.0, -9.0
QR_X, QR_Y, QR_LADO, QR_PROF = (-28.0, 28.0), 63.0, 38.4, 1.6   # placas QR 38 × 38 (WhatsApp izq., Instagram der.)
R_CANTO = 0.6
GROOVE = 0.4                                       # rayita grabada entre colores de los termos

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


# ================================================================ PIEZAS AL FRENTE (z0 = cara del panel)
rl = R.Rejilla(-104, 104, ALTO_BASE - 8, 205, res=0.1)
panel_l = arco(rl)
PERNOS = []


def montar(zona, n, sep, diam=3.0):
    """Pernos en la parte de la pieza que se apoya sobre el panel; devuelve dónde sale el perno."""
    p = elegir_pernos(rl, zona & rl.offset(panel_l, -3.0), n, diam / 2 + 1.5, sep)
    PERNOS.extend((x, y, diam, 1.6) for x, y in p)
    return circulos(rl, p, diam)


ROSA, AZUL, MORADO, AMARILLO = "rosa_bajito", "azul_cielo", "morado", "amarillo_pastel"
# --- corona de owalitas (orden de zonas: pico, correa, tapa, botón, aro, cuerpo)
LB, ZB, CB = cargar("botella")
MINIS = [(ROSA, ROSA, AZUL, AZUL, AMARILLO, MORADO), (MORADO, MORADO, ROSA, ROSA, AZUL, AMARILLO),
         (AMARILLO, AMARILLO, MORADO, MORADO, MORADO, ROSA), (MORADO, MORADO, AMARILLO, AMARILLO, ROSA, AZUL),
         (ROSA, ROSA, MORADO, MORADO, AMARILLO, AZUL)]
minis = []
for k, (ang, cols) in enumerate(zip(MINI_ANG, MINIS)):
    a = math.radians(ang)
    xc, yc = CORONA_C[0] + CORONA_R * math.cos(a), CORONA_C[1] + CORONA_R * math.sin(a)
    G = etiquetas_en(rl, LB, CB, xc, yc, MINI_ALTO, ang - 90)
    sil, C, nombres, raya = pintar_termo(rl, G, ZB, dict(enumerate(cols)), [])
    minis.append((sil, C, nombres, raya))
h_minis = [montar(m[0], 2, 9.0, 1.6) for m in minis]
# --- estrellitas amarillas sobre el borde del arco
est_list = []
for ang, r in ESTRELLAS:
    a = math.radians(ang)
    est_list.append(estrella4(rl, ARCO_C[0] + (ARCO_R - 4.0) * math.cos(a), ARCO_C[1] + (ARCO_R - 4.0) * math.sin(a), r))
h_est = [montar(e, 1, 99, 1.6) for e in est_list]
# --- termos grandes parados en la base
LV, ZV, CV = cargar("vaso")
LV = nombre_en_etiquetas(LV, ZV, 5, "Sofi", 0.42)
yv = ALTO_BASE + 0.4 + VASO_ALTO / 2
Gv = etiquetas_en(rl, LV, CV, VASO_X, yv, VASO_ALTO)
# Stanley: 0 popote, 1 tapa, 2 aro, 3 hoyo del asa, 4 asa, 5 cuerpo, 6 aro, 7 base
vaso = pintar_termo(rl, Gv, ZV, {0: MORADO, 1: AMARILLO, 2: MORADO, 4: ROSA, 5: ROSA, 6: MORADO, 7: ROSA}, [3], color_nombre=MORADO)
LO, ZO, CO = cargar("botella")
LO = nombre_en_etiquetas(LO, ZO, 5, "Vale", 0.34, vertical=True)
yo = ALTO_BASE + 0.4 + BOTELLA_ALTO / 2
Go = etiquetas_en(rl, LO, CO, BOTELLA_X, yo, BOTELLA_ALTO)
botella = pintar_termo(rl, Go, ZO, {0: MORADO, 1: MORADO, 2: AMARILLO, 3: AMARILLO, 4: ROSA, 5: AZUL}, [], color_nombre=MORADO)
TAB_H = 6.0
TABS, lengs = [], []
for t in (vaso, botella):
    ys, xs = np.where(t[0]); fondo = ys >= ys.max() - int(1.0 / rl.res)
    xt = float(np.mean(rl.X[ys[fondo], xs[fondo]]))
    lg = (np.abs(rl.X - xt) <= 6.0) & (rl.Y >= ALTO_BASE - TAB_H) & (rl.Y <= ALTO_BASE + 3.0)
    lengs.append(lg); TABS.append((xt, 12.0, TERMO_T))
h_termos = [montar(vaso[0], 2, 20.0, 2.0), montar(botella[0], 2, 20.0, 2.0)]

# ================================================================ PANEL (pieza 1): beige + rosa + negro + morado (BOCA ABAJO)
rp = R.Rejilla(-78, 78, ALTO_BASE - SLOT_DEPTH - 1, ARCO_C[1] + ARCO_R + 2, res=0.1)
silueta = arco(rp)
tab = (np.abs(rp.X) <= TAB_W / 2) & (rp.Y >= ALTO_BASE - SLOT_DEPTH) & (rp.Y <= ALTO_BASE + 1)
panel = silueta | tab
interior = rp.offset(silueta, -BORDE)
pan_top = R.almohada(rp.dist(panel), PANEL_T, R_CANTO)
toeva = texto_espaciado(rp, "TOEVA", TOEVA_ALTO, 0.0, TOEVA_Y, 1.2, FONT) & interior
# corazón rosa dentro de la O: el hueco de la O se encuentra rellenando sus agujeros
import scipy.ndimage as ndi  # noqa: E402
huecos_letras = ndi.binary_fill_holes(toeva) & ~toeva
lab, n = ndi.label(huecos_letras)
o_cnt = None
for i in range(1, n + 1):
    yy, xx = np.where(lab == i)
    if len(yy) * rp.res ** 2 > 15 and (o_cnt is None or len(yy) > o_cnt[2]):
        o_cnt = (float(rp.X[0, int(xx.mean())]), float(rp.Y[int(yy.mean()), 0]), len(yy), (xx.max() - xx.min()) * rp.res)
heart = corazon(rp, o_cnt[0], o_cnt[1], o_cnt[3] * 0.78) & rp.offset(huecos_letras, -0.6)
and_more = texto_espaciado(rp, "AND MORE", AND_ALTO, 0.0, AND_Y, 1.0, FONT) & interior
termos_txt = texto_espaciado(rp, "TERMOS PERSONALIZADOS", TERMOS_ALTO, 0.0, TERMOS_Y, 0.55, FONT) & interior
qr = np.zeros(rp.X.shape, bool)
for xq in QR_X:
    qr |= rp.rect_redondeado(xq - QR_LADO / 2, xq + QR_LADO / 2, QR_Y - QR_LADO / 2, QR_Y + QR_LADO / 2, 1.5)
cy = ARCO_C[1]
espalda = rp.texto([("Hecho por", 6.5, 0, cy + 12), ("Ajolote de Bolsillo", 10, 0, cy), ("@ajolote_de_bolsillo", 7.5, 0, cy - 11)],
                   FONT, espejo=True) & rp.offset(silueta, -6)
huecos = np.zeros(rp.X.shape, bool)
for x, y, dd, hh in PERNOS:
    huecos |= (rp.X - x) ** 2 + (rp.Y - y) ** 2 <= ((dd + AJUSTE) / 2) ** 2
sin_color = rp.offset(huecos | qr, 0.6)
marco = silueta & ~interior & ~sin_color
negro_m = toeva & ~sin_color
rosa_m = heart & ~sin_color
morado_m = limpiar(rp, (and_more | termos_txt) & ~sin_color, 0.2)
color = marco | negro_m | rosa_m | morado_m
pan_body = np.where(color, pan_top - INLAY, pan_top)
pan_body_p = np.where(huecos, PANEL_T - 1.8, np.where(qr, PANEL_T - QR_PROF, pan_body))
pan_bot = np.where(espalda, 0.6, 0.0)
cuerpo("panel", "1_panel", "beige", rp, panel, pan_body_p, pan_bot, back_y=PANEL_T, suave=0.8)
cuerpo("panel_marco", "1_panel", "rosa_bajito", rp, marco, pan_top, pan_top - INLAY, back_y=PANEL_T, suave=0.6)
cuerpo("panel_toeva", "1_panel", "negro", rp, negro_m, pan_top, pan_top - INLAY, back_y=PANEL_T, suave=0.5)
cuerpo("panel_corazon", "1_panel", "rosa_bajito", rp, rosa_m, pan_top, pan_top - INLAY, back_y=PANEL_T, suave=0.4)
cuerpo("panel_textos", "1_panel", "morado", rp, morado_m, pan_top, pan_top - INLAY, back_y=PANEL_T, suave=0.3)
cuerpo("panel_espalda_texto", "1_panel", "rosa_bajito", rp, espalda, 0.6 + 0 * pan_top, 0.0, back_y=PANEL_T, suave=0.4)

# ================================================================ construir: piezas al frente
for k, ((sil, C, nombres, raya), h) in enumerate(zip(minis, h_minis)):
    construir_termo(f"owalita_{k+1}", f"2_owalita_{k+1}", rl, sil, C, nombres, raya, 3.5, np.where(h, -1.6, 0.0))
for i, (e, h) in enumerate(zip(est_list, h_est)):
    cuerpo(f"estrella_{i+1}", f"2_estrella_{i+1}", "amarillo_pastel", rl, e, R.almohada(rl.dist(e), 3.5, R_CANTO), np.where(h, -1.6, 0.0), suave=0.6)
for nombre, (sil, C, nombres, raya), lg, h in (("vaso", vaso, lengs[0], h_termos[0]), ("botella", botella, lengs[1], h_termos[1])):
    C2 = np.where(lg & ~sil, int(np.bincount(C[sil & (rl.Y < ALTO_BASE + 3)]).argmax()), C)   # la lengüeta toma el color del fondo del termo
    construir_termo(nombre, f"3_{nombre}", rl, sil | lg, C2, nombres, raya & ~lg, TERMO_T, np.where(h, -1.6, 0.0))

# ================================================================ BASE (pieza 4), botones (5) y tarjetitas (6)
rb = R.Rejilla(-BASE_W / 2 - 1, BASE_W / 2 + 1, BASE_Y0 - 1, BASE_Y1 + 1, res=0.15)
base = rb.rect_redondeado(-BASE_W / 2, BASE_W / 2, BASE_Y0, BASE_Y1, 8.0)
perfil = np.clip(FRONT_Z + (rb.Y - BASE_Y0), FRONT_Z, ALTO_BASE)
z_base = np.minimum(perfil, R.almohada(rb.dist(base), ALTO_BASE, 2.0))
ranura = (np.abs(rb.X) <= TAB_W / 2 + TOL) & (rb.Y >= -TOL) & (rb.Y <= PANEL_T + TOL)
z_base = np.where(ranura, ALTO_BASE - SLOT_DEPTH, z_base)
dentro_b = base.copy()
for x in BTN_X:
    r2 = (rb.X - x) ** 2 + (rb.Y - BTN_Y) ** 2
    z_base = np.where(r2 <= (BTN_D / 2 + TOL) ** 2, ALTO_BASE - BTN_HUECO, z_base)
    z_base = np.where(r2 <= (TAG_D / 2) ** 2, ALTO_BASE - BTN_HUECO - TAG_PROF, z_base)
    dentro_b &= r2 > 3.0 ** 2
    cubo_hueco = (np.abs(rb.X - x) <= CUBO_W / 2 + TOL) & (np.abs(rb.Y - CUBO_Y) <= CUBO_T / 2 + TOL)
    z_base = np.where(cubo_hueco, ALTO_BASE - 3.0, z_base)
for xt, wt, gt in TABS:
    hueco_t = (np.abs(rb.X - xt) <= wt / 2 + TOL) & (rb.Y >= -gt - TOL) & (rb.Y <= TOL)
    z_base = np.where(hueco_t, ALTO_BASE - TAB_H - 0.4, z_base)
# texto en la rampa + estrellita
L = (ALTO_BASE - FRONT_Z) * math.sqrt(2)
rs = R.Rejilla(-BASE_W / 2, BASE_W / 2, 0, L, res=0.15)
TXT = "ACERCA TU CELULAR"
txt_r = rs.texto([(TXT, 9.0, -4.0, L / 2)], FONT)
ancho_txt = ImageFont.truetype(FONT, int(round(9.0 / rs.res))).getlength(TXT) * rs.res
txt_r |= estrella4(rs, -4.0 + ancho_txt / 2 + 6.0, L / 2, 4.2)
u = (rb.Y - BASE_Y0) * math.sqrt(2)
iu = np.clip(((L - u) / rs.res).astype(int), 0, rs.R - 1); ix = np.clip(((rb.X - rs.x0) / rs.res).astype(int), 0, rs.C - 1)
txt_base = txt_r[iu, ix] & (u > 0.8) & (u < L - 0.8) & base
cuerpo("base", "4_base", "beige", rb, dentro_b, np.where(txt_base, z_base - INLAY, z_base), 0.0, parado=False)
cuerpo("base_texto", "4_base", "morado", rb, txt_base, z_base + 0.6, z_base - INLAY, parado=False)

import cairosvg  # noqa: E402


def icono_mascara(nombre, lado_px):
    if nombre == "resenas":                               # estrella de reseñas (5 puntas, puntas redondeadas)
        img = Image.new("L", (lado_px, lado_px), 0); d = ImageDraw.Draw(img); c = lado_px / 2
        pts = [(c + (c * 0.98 if i % 2 == 0 else c * 0.42) * math.sin(math.pi * i / 5),
                c * 1.06 - (c * 0.98 if i % 2 == 0 else c * 0.42) * math.cos(math.pi * i / 5)) for i in range(10)]
        d.polygon(pts, fill=255)
        m = np.asarray(img) > 127
        return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
    nombre = {"tienda": "bag-shopping"}.get(nombre, nombre)
    png = cairosvg.svg2png(url=str(TOT / "vendor" / "icons" / f"{nombre}.svg"), output_width=lado_px, output_height=lado_px)
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))[..., 3] > 127


for icono, x in zip(BOTONES, BTN_X):
    rbt = R.Rejilla(x - 17, x + 17, BTN_Y - 17, BTN_Y + 17, res=0.08)
    disco_b = (rbt.X - x) ** 2 + (rbt.Y - BTN_Y) ** 2 <= (BTN_D / 2) ** 2
    z0 = ALTO_BASE - BTN_HUECO
    ztop = z0 + R.almohada(rbt.dist(disco_b), BTN_ALTO, R_CANTO)
    lado = int(round(18.0 / rbt.res)); ic = icono_mascara(icono, lado)
    icm = np.zeros_like(disco_b); r0 = int(round((rbt.y1 - BTN_Y) / rbt.res)) - lado // 2; c0 = int(round((x - rbt.x0) / rbt.res)) - lado // 2
    icm[r0:r0 + lado, c0:c0 + lado] = ic; icm &= rbt.offset(disco_b, -2.0)
    cuerpo(f"boton_{icono}", f"5_boton_{icono}", "rosa_bajito", rbt, disco_b, np.where(icm, ztop - INLAY, ztop),
           np.where((rbt.X - x) ** 2 + (rbt.Y - BTN_Y) ** 2 <= (25.6 / 2) ** 2, ztop - 0.8, z0), parado=False)  # hueco Ø25.6 desde atrás: el tag queda a 0.8 mm de la cara (se imprime boca abajo)
    cuerpo(f"boton_{icono}_icono", f"5_boton_{icono}", "blanco", rbt, icm, ztop, ztop - INLAY, parado=False)
    rc = R.Rejilla(-CUBO_W / 2 - 1, CUBO_W / 2 + 1, -1, CUBO_H + 1, res=0.06)
    cubo = rc.rect_redondeado(-CUBO_W / 2, CUBO_W / 2, 0, CUBO_H, 2.5)
    lado_c = int(round(12.0 / rc.res)); icc = icono_mascara(icono, lado_c)
    icm_c = np.zeros_like(cubo); rr0 = int(round((rc.y1 - (3.0 + 12.0 / 2 + 3.5)) / rc.res)) - lado_c // 2
    cc0 = int(round((0 - rc.x0) / rc.res)) - lado_c // 2
    icm_c[rr0:rr0 + lado_c, cc0:cc0 + lado_c] = icc; icm_c &= rc.offset(cubo, -1.5)
    ctop = R.almohada(rc.dist(cubo), CUBO_T, R_CANTO)
    ob = cuerpo(f"cubo_{icono}", f"6_cubo_{icono}", "beige", rc, cubo, np.where(icm_c, ctop - INLAY, ctop), 0.0, parado=True)
    ob2 = cuerpo(f"cubo_{icono}_icono", f"6_cubo_{icono}", "morado", rc, icm_c, ctop, ctop - INLAY, parado=True)
    for o in (ob, ob2):
        o.location = (x, CUBO_Y + CUBO_T / 2, ALTO_BASE - 3.0)

# ---------------------------------------------------------------- revisión y guardado
huellas = {**{f"owalita_{k+1}": m[0] for k, m in enumerate(minis)}, **{f"estrella_{i+1}": e for i, e in enumerate(est_list)},
           "vaso": vaso[0] | lengs[0], "botella": botella[0] | lengs[1]}
choques = {}
ks = list(huellas)
for i in range(len(ks)):
    for j in range(i + 1, len(ks)):
        choques[f"{ks[i]} × {ks[j]}"] = round(float((huellas[ks[i]] & huellas[ks[j]]).sum()) * rl.res ** 2, 2)
apoyos = {**{f"owalita_{k+1}": f"{int(ndi.label(h)[1])} pernos" if h.any() else "NINGUNO" for k, h in enumerate(h_minis)},
          **{f"estrella_{i+1}": "perno" if h.any() else "NINGUNO" for i, h in enumerate(h_est)},
          "vaso": "lengüeta" + (" + pernos" if h_termos[0].any() else ""), "botella": "lengüeta" + (" + pernos" if h_termos[1].any() else "")}
json.dump(dict(choques_mm2=choques, apoyos=apoyos, pernos_panel=[dict(x=round(x, 1), y=round(y, 1), d=d) for x, y, d, _ in PERNOS]),
          open(OUT / "ensamble.json", "w"), indent=1, ensure_ascii=False)
print("CHOQUES", {k: v for k, v in choques.items() if v > 0}, "| pernos", len(PERNOS))
print("APOYOS", apoyos)
assert "NINGUNO" not in apoyos.values(), f"pieza sin apoyo: {apoyos}"
assert not any(v > 0 for v in choques.values()), f"piezas encimadas: {choques}"
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "totem.blend"))
json.dump(REGISTRO, open(OUT / "piezas.json", "w"), indent=1, ensure_ascii=False)
print("objetos:", len(REGISTRO))
