"""Tótem "Grupo Forestal La Misión" (20 cm) en Blender: panel redondo con el logo, pinos y tronco en capas,
base con 2 botones NFC (tags de 25 mm) y cubitos de íconos.

Uso:  python3 totems/clientes/la_mision/construir_mision.py
Salidas en totems/clientes/la_mision/totem/: totem.blend, piezas.json, ensamble.json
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
from PIL import Image

HERE = pathlib.Path(__file__).parent
TOT = HERE.parents[1]                                  # totems/
sys.path.insert(0, str(TOT / "blender"))
import relieve as R  # noqa: E402

OUT = HERE / "totem"; OUT.mkdir(exist_ok=True)
CFG = yaml.safe_load(open(HERE / "config.yaml", encoding="utf-8"))
NEG = yaml.safe_load(open(TOT / "config" / "negocio.yaml", encoding="utf-8"))
FIL = dict(NEG["filamentos_pla"]); FIL["azul"] = FIL["azul_cielo"]
FONT_SERIF = str(TOT / "vendor" / "fonts" / "LibreBaskerville-Regular.ttf")
FONT_RED = str(TOT / "vendor" / "fonts" / "Fredoka-700.ttf")
TOL = 0.2
AJUSTE = 0.1

# ---------------------------------------------------------------- medidas de diseño (mm)
ALTO_BASE, SLOT_DEPTH = 20.0, 10.0
PANEL_T = 6.0
DISCO_C, DISCO_R = (0.0, 104.0), 74.0              # panel redondo: centro y radio (arriba llega a 178)
BORDE = 7.0                                        # anillo verde del borde
TAB_W = 70.0                                       # lengüeta que entra en la ranura de la base
INLAY = 0.4
LOGO_W = 118.0                                     # ancho del logo MISIÓN
BASE_W, BASE_Y0, BASE_Y1 = 168.0, -62.0, 14.0
FRONT_Z = 6.0
BTN_D, BTN_HUECO = 32.0, 4.0
BTN_ALTO = BTN_HUECO + 3.5
TAG_D, TAG_PROF = 25.0 + 0.6, 1.0
BTN_X, BTN_Y = (-40.0, 40.0), -30.0
CUBO_W, CUBO_H, CUBO_T, CUBO_Y = 18.0, 22.0, 8.0, -7.0   # cubitos de íconos (parados detrás del botón)
MAX_CARAS = 160000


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


def imagen_en(rej, mascara, xc, yc, ancho_mm):
    """Coloca una máscara (imagen) centrada en (xc, yc) con un ancho dado (mm)."""
    h, w = mascara.shape
    esc = ancho_mm / w                                   # mm por pixel de la imagen
    mx = ((rej.X - xc) / esc + w / 2).astype(np.float32)
    my = ((yc - rej.Y) / esc + h / 2).astype(np.float32)
    f = cv2.GaussianBlur(mascara.astype(np.float32), (0, 0), 1.0)
    return cv2.remap(f, mx, my, cv2.INTER_LINEAR, borderValue=0) > 0.5


def poligono(rej, pts):
    return rej.poligono(pts, en_ref=False)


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


def anillos_onda(rj, cx, cy, r_max, n, ancho, onda=0.05, semilla=1):
    """Anillos de árbol: circunferencias onduladas de cierto ancho (mm)."""
    ang = np.arctan2(rj.Y - cy, rj.X - cx); rad = np.hypot(rj.X - cx, rj.Y - cy)
    m = np.zeros(rj.X.shape, bool)
    for i in range(1, n + 1):
        r = r_max * i / n
        rr = r * (1 + onda * np.sin(3 * ang + i + semilla) * (i / n) + 0.5 * onda * np.sin(7 * ang + 2 * i))
        m |= np.abs(rad - rr) <= ancho / 2
    return m


# ================================================================ PANEL (pieza 1): verde + blanco + rojo + negro
rp = R.Rejilla(-100, 100, ALTO_BASE - SLOT_DEPTH - 1, 202, res=0.12)
cx, cy = DISCO_C
disco = (rp.X - cx) ** 2 + (rp.Y - cy) ** 2 <= DISCO_R ** 2
tab = (np.abs(rp.X) <= TAB_W / 2) & (rp.Y >= ALTO_BASE - SLOT_DEPTH) & (rp.Y <= cy - DISCO_R + 12)
panel = disco | tab
centro = (rp.X - cx) ** 2 + (rp.Y - cy) ** 2 <= (DISCO_R - BORDE) ** 2
# logo
lv = np.asarray(Image.open(HERE / "logo" / "mision_verde.png")) > 127
lh = np.asarray(Image.open(HERE / "logo" / "mision_hoja.png")) > 127
LOGO_C = (cx + 2.0, cy - 3.0)            # sin textos: logo centrado (la hoja queda arriba)
logo_v = imagen_en(rp, lv, *LOGO_C, LOGO_W) & centro
logo_h = imagen_en(rp, lh, *LOGO_C, LOGO_W) & centro & ~logo_v
logo_h = rp.offset(rp.offset(logo_h, -0.35), 0.35) & logo_h          # sin detalles de menos de ~0.7 mm
TEXTO_SUP = CFG["negocio"].get("texto_superior", "")          # vacío = sin texto arriba del logo
txt_sup = (rp.texto([(TEXTO_SUP, 8.5, cx, cy + 34)], FONT_SERIF) & centro) if TEXTO_SUP else np.zeros_like(centro)
UBICACION = CFG["negocio"].get("texto_ubicacion", "")          # vacío = sin ubicación en el panel
txt_inf = (rp.texto([(UBICACION, 7.0, cx, cy - 33)], FONT_RED) & centro) if UBICACION else np.zeros_like(centro)
anillos = anillos_onda(rp, cx, cy, DISCO_R - BORDE - 3, 9, 0.9, 0.04, 2) & centro
d_pan = rp.dist(panel)
pan_top = R.almohada(d_pan, PANEL_T, 1.2)
blanco = centro & ~logo_v & ~logo_h & ~txt_sup & ~txt_inf
pan_body = np.where(blanco | logo_h | txt_inf, pan_top - INLAY, pan_top)
pan_body = np.where(logo_v | txt_sup, pan_top + R.almohada(rp.dist(logo_v | txt_sup), 1.2, 0.4), pan_body)   # logo en relieve
blanco_top = np.where(anillos, pan_top - 0.2, pan_top)                                                     # anillos grabados (0.2 mm)
# espalda: texto incrustado en espejo
espalda = rp.texto([("Hecho por", 6.5, 0, cy + 12), ("Ajolote de Bolsillo", 10, 0, cy), ("@ajolote_de_bolsillo", 7.5, 0, cy - 11)],
                   FONT_RED, espejo=True) & rp.offset(disco, -6)
PERNOS = []          # (x, y, d, alto) que salen de la cara del panel

# ================================================================ PIEZAS LATERALES (pieza 3)
# pinos (izquierda): 3 niveles de copa + tronco negro; se apoyan en la base
def pino(rj, x, ybase, alto, ancho):
    m = np.zeros(rj.X.shape, bool)
    for i in range(3):
        y0 = ybase + 7 + i * alto * 0.24; w = ancho * (1 - i * 0.22)
        m |= poligono(rj, [(x - w / 2, y0), (x + w / 2, y0), (x, y0 + alto * 0.42)])
    tronco = (np.abs(rj.X - x) <= 3.0) & (rj.Y >= ybase) & (rj.Y <= ybase + 9)
    return rj.offset(rj.offset(m, -0.8), 0.8), tronco


rl = R.Rejilla(-100, 100, ALTO_BASE - 8, 202, res=0.12)
TAB_H = 6.0   # lengüeta que entra en la base
p1_copa, p1_tr = pino(rl, -72, ALTO_BASE + 0.4, 80, 36)
p2_copa, p2_tr = pino(rl, -55, ALTO_BASE + 0.4, 50, 26)        # chico: no llega al logo
pinos_copa = p1_copa | p2_copa
pinos_tronco = (p1_tr | p2_tr) & ~pinos_copa
TABS = []   # (x_centro, ancho, grosor_pieza) → huecos en la base
for xt in (-72, -55):
    pinos_tronco |= (np.abs(rl.X - xt) <= 3.0) & (rl.Y >= ALTO_BASE - TAB_H) & (rl.Y <= ALTO_BASE + 1)
    TABS.append((xt, 6.0, 4.0))
# tronco cortado (derecha)
ST_C, ST_R = (57.0, ALTO_BASE + 25.0), 21.0
rodaja = (rl.X - ST_C[0]) ** 2 + (rl.Y - ST_C[1]) ** 2 <= ST_R ** 2
corteza = rodaja & ~((rl.X - ST_C[0]) ** 2 + (rl.Y - ST_C[1]) ** 2 <= (ST_R - 3.2) ** 2)
anillos_st = anillos_onda(rl, *ST_C, ST_R - 5, 5, 1.0, 0.08, 4) & rodaja & ~corteza
tab_rod = (np.abs(rl.X - ST_C[0]) <= 5.0) & (rl.Y >= ALTO_BASE - TAB_H) & (rl.Y <= ST_C[1] - ST_R + 3)
TABS.append((ST_C[0], 10.0, 6.0))
# hojas de encino (arriba a la derecha, sobre el borde del disco): una roja y una verde
def hoja_encino(rj, x, y, largo, ang_deg):
    a = math.radians(ang_deg); W = largo * 0.52
    def Pt(u, v):
        X = (u - 0.5) * largo; Y = v * W / 2
        return (x + X * math.cos(a) - Y * math.sin(a), y + X * math.sin(a) + Y * math.cos(a))
    sup = [(0, 0), (0.04, 0.22), (0.12, 0.62), (0.20, 0.40), (0.30, 0.92), (0.40, 0.55), (0.51, 0.98), (0.61, 0.58),
           (0.71, 0.82), (0.80, 0.45), (0.88, 0.55), (0.95, 0.28), (1.0, 0.05)]
    inf = [(0.95, -0.24), (0.88, -0.48), (0.80, -0.40), (0.71, -0.76), (0.61, -0.52), (0.51, -0.92), (0.40, -0.52),
           (0.30, -0.86), (0.20, -0.38), (0.12, -0.56), (0.04, -0.20)]
    m = poligono(rj, [Pt(u, v) for u, v in sup + inf])
    t0, t1 = Pt(0.0, 0), Pt(-0.18, -0.15)
    for t in np.linspace(0, 1, 20):
        m |= (rj.X - (t0[0] + (t1[0] - t0[0]) * t)) ** 2 + (rj.Y - (t0[1] + (t1[1] - t0[1]) * t)) ** 2 <= 0.75 ** 2
    return rj.offset(rj.offset(m, -0.5), 0.5) | m


# hojas decorativas = la misma hoja del logo (forma real), roja grande y verde chica en espejo
lh_img = np.asarray(Image.open(HERE / "logo" / "mision_hoja.png")) > 127
ys_, xs_ = np.where(lh_img); lh_img = lh_img[ys_.min():ys_.max() + 1, xs_.min():xs_.max() + 1]
lh_img = cv2.dilate(lh_img.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0       # un poco más gruesa (imprimible)
hoja_r = imagen_en(rl, lh_img, 42, 154, 36)                 # sobre el borde verde del disco (ahí se apoya y lleva perno)
hoja_v = imagen_en(rl, lh_img[:, ::-1], 55, 128, 32) & ~rl.offset(hoja_r, 0.4)
hoja_r = rl.offset(rl.offset(hoja_r, -0.45), 0.45) & hoja_r                            # sin puntas de menos de 0.9 mm
hoja_v = rl.offset(rl.offset(hoja_v, -0.45), 0.45) & hoja_v

panel_l = R.Rejilla(-100, 100, ALTO_BASE - 1, 202, res=0.12)
disco_l = (rl.X - cx) ** 2 + (rl.Y - cy) ** 2 <= DISCO_R ** 2


def montar(nombre, zona, n, sep, diam=3.0):
    """Pernos en la parte de la pieza que se apoya sobre el panel; devuelve los huecos de la pieza."""
    p = elegir_pernos(rl, zona & rl.offset(disco_l, -3.0), n, diam / 2 + 1.5, sep)
    PERNOS.extend((x, y, diam, 1.6) for x, y in p)
    return circulos(rl, p, diam + AJUSTE)


h_pinos = montar("pinos", pinos_copa, 2, 25)
h_rod = montar("rodaja", rodaja, 2, 15)
h_hr = montar("hoja_r", hoja_r, 1, 99, 2.5)
h_hv = montar("hoja_v", hoja_v, 1, 99, 2.0)

# ================================================================ construir: panel
pan_body_p = pan_body.copy()
for x, y, dd, hh in PERNOS:
    pan_body_p = np.where((rp.X - x) ** 2 + (rp.Y - y) ** 2 <= (dd / 2) ** 2, PANEL_T + hh, pan_body_p)
pan_bot = np.where(espalda, 0.6, 0.0)
cuerpo("panel", "1_panel", "verde", rp, panel, pan_body_p, pan_bot, back_y=PANEL_T, suave=0.8)
cuerpo("panel_blanco", "1_panel", "blanco", rp, blanco, blanco_top, pan_top - INLAY, back_y=PANEL_T, suave=0.6)
cuerpo("panel_hoja", "1_panel", "rojo", rp, logo_h, pan_top + R.almohada(rp.dist(logo_h), 1.2, 0.4), pan_top - INLAY, back_y=PANEL_T, suave=0.6)
cuerpo("panel_texto_negro", "1_panel", "negro", rp, txt_inf, pan_top + 0.6 + 0 * pan_top, pan_top - INLAY, back_y=PANEL_T, suave=0.4)
cuerpo("panel_espalda_texto", "1_panel", "blanco", rp, espalda, 0.6 + 0 * pan_top, 0.0, back_y=PANEL_T, suave=0.4)

# ================================================================ construir: piezas laterales (z0 = cara del panel)
cuerpo("pinos_copa", "3_pinos", "verde", rl, pinos_copa, R.almohada(rl.dist(pinos_copa), 5.0, 1.4, 0.8), np.where(h_pinos, 1.8, 0.0))
cuerpo("pinos_tronco", "3_pinos", "negro", rl, pinos_tronco, R.almohada(rl.dist(pinos_tronco), 4.0, 0.8), 0.0)
rod_top = R.almohada(rl.dist(rodaja), 6.0, 1.6)
cuerpo("rodaja_lengueta", "3_rodaja", "negro", rl, tab_rod & ~rodaja, R.almohada(rl.dist(tab_rod), 6.0, 1.0), 0.0)
cuerpo("rodaja", "3_rodaja", "beige", rl, rodaja & ~corteza, np.where(anillos_st, rod_top - INLAY, rod_top), np.where(h_rod, 1.8, 0.0))
cuerpo("rodaja_corteza", "3_rodaja", "negro", rl, corteza, rod_top + 0.3, np.where(h_rod & corteza, 1.8, 0.0))
cuerpo("rodaja_anillos", "3_rodaja", "negro", rl, anillos_st, rod_top, rod_top - INLAY)
cuerpo("hoja_roja", "3_hoja_roja", "rojo", rl, hoja_r, R.almohada(rl.dist(hoja_r), 3.0, 0.8), np.where(h_hr, 1.6, 0.0))
cuerpo("hoja_verde", "3_hoja_verde", "verde", rl, hoja_v, R.almohada(rl.dist(hoja_v), 2.6, 0.8), np.where(h_hv, 1.6, 0.0))

# ================================================================ BASE (pieza 4) y botones (5) y cubitos (6)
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
    z_base = np.where(cubo_hueco, ALTO_BASE - 3.0, z_base)           # el cubito entra 3 mm
for xt, wt, gt in TABS:     # huecos para las lengüetas de pinos y tronco (frente del panel: y de −grosor a 0)
    hueco_t = (np.abs(rb.X - xt) <= wt / 2 + TOL) & (rb.Y >= -gt - TOL) & (rb.Y <= TOL)
    z_base = np.where(hueco_t, ALTO_BASE - TAB_H - 0.4, z_base)
# texto en la rampa
L = (ALTO_BASE - FRONT_Z) * math.sqrt(2)
rs = R.Rejilla(-BASE_W / 2, BASE_W / 2, 0, L, res=0.15)
txt_r = rs.texto([("ACERCA TU CELULAR", 9.0, 0, L / 2)], FONT_RED)
u = (rb.Y - BASE_Y0) * math.sqrt(2)
iu = np.clip(((L - u) / rs.res).astype(int), 0, rs.R - 1); ix = np.clip(((rb.X - rs.x0) / rs.res).astype(int), 0, rs.C - 1)
txt_base = txt_r[iu, ix] & (u > 0.8) & (u < L - 0.8) & base
cuerpo("base", "4_base", "verde", rb, dentro_b, np.where(txt_base, z_base - INLAY, z_base), 0.0, parado=False)
cuerpo("base_texto", "4_base", "blanco", rb, txt_base, z_base + 0.6, z_base - INLAY, parado=False)

import cairosvg  # noqa: E402


def icono_mascara(nombre, lado_px):
    png = cairosvg.svg2png(url=str(TOT / "vendor" / "icons" / f"{nombre}.svg"), output_width=lado_px, output_height=lado_px)
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))[..., 3] > 127


for (icono, col_btn, col_ic, col_cubo), x in zip(
        [("whatsapp", "verde", "blanco", "verde"), ("facebook", "azul_cielo", "blanco", "azul_cielo")], BTN_X):
    # botón = tapa del tag
    rbt = R.Rejilla(x - 17, x + 17, BTN_Y - 17, BTN_Y + 17, res=0.08)
    disco_b = (rbt.X - x) ** 2 + (rbt.Y - BTN_Y) ** 2 <= (BTN_D / 2) ** 2
    z0 = ALTO_BASE - BTN_HUECO
    ztop = z0 + R.almohada(rbt.dist(disco_b), BTN_ALTO, 0.6)          # cara plana: el botón se imprime boca abajo
    lado = int(round(18.0 / rbt.res)); ic = icono_mascara(icono, lado)
    icm = np.zeros_like(disco_b); r0 = int(round((rbt.y1 - BTN_Y) / rbt.res)) - lado // 2; c0 = int(round((x - rbt.x0) / rbt.res)) - lado // 2
    icm[r0:r0 + lado, c0:c0 + lado] = ic; icm &= rbt.offset(disco_b, -2.0)
    cuerpo(f"boton_{icono}", f"5_boton_{icono}", col_btn, rbt, disco_b, np.where(icm, ztop - INLAY, ztop),
           np.where((rbt.X - x) ** 2 + (rbt.Y - BTN_Y) ** 2 <= (25.6 / 2) ** 2, ztop - 0.8, z0), parado=False)  # hueco Ø25.6 desde atrás: el tag queda a 0.8 mm de la cara (se imprime boca abajo)
    cuerpo(f"boton_{icono}_icono", f"5_boton_{icono}", col_ic, rbt, icm, ztop, ztop - INLAY, parado=False)
    # cubito con el ícono: se modela acostado (cara al frente arriba) y se coloca parado en su hueco
    rc = R.Rejilla(-CUBO_W / 2 - 1, CUBO_W / 2 + 1, -1, CUBO_H + 1, res=0.06)
    cubo = rc.rect_redondeado(-CUBO_W / 2, CUBO_W / 2, 0, CUBO_H, 2.5)
    lado_c = int(round(12.0 / rc.res)); icc = icono_mascara(icono, lado_c)
    icm_c = np.zeros_like(cubo); rr0 = int(round((rc.y1 - (3.0 + 12.0 / 2 + 3.5)) / rc.res)) - lado_c // 2
    cc0 = int(round((0 - rc.x0) / rc.res)) - lado_c // 2
    icm_c[rr0:rr0 + lado_c, cc0:cc0 + lado_c] = icc; icm_c &= rc.offset(cubo, -1.5)
    ctop = R.almohada(rc.dist(cubo), CUBO_T, 1.2)
    ob = cuerpo(f"cubo_{icono}", f"6_cubo_{icono}", "blanco", rc, cubo, np.where(icm_c, ctop - INLAY, ctop), 0.0, parado=True)
    ob2 = cuerpo(f"cubo_{icono}_icono", f"6_cubo_{icono}", col_cubo, rc, icm_c, ctop, ctop - INLAY, parado=True)
    for o in (ob, ob2):   # parado en su hueco de la base: espalda en y = CUBO_Y + CUBO_T/2, sumido 3 mm
        o.location = (x, CUBO_Y + CUBO_T / 2, ALTO_BASE - 3.0)

# ---------------------------------------------------------------- revisión y guardado
huellas = {"pinos": pinos_copa | pinos_tronco, "rodaja": rodaja | tab_rod, "hoja_roja": hoja_r, "hoja_verde": hoja_v}
choques = {}
ks = list(huellas)
for i in range(len(ks)):
    for j in range(i + 1, len(ks)):
        choques[f"{ks[i]} × {ks[j]}"] = round(float((huellas[ks[i]] & huellas[ks[j]]).sum()) * rl.res ** 2, 2)
json.dump(dict(choques_mm2=choques, pernos_panel=[dict(x=round(x, 1), y=round(y, 1), d=d) for x, y, d, _ in PERNOS]),
          open(OUT / "ensamble.json", "w"), indent=1, ensure_ascii=False)
print("CHOQUES", choques, "| pernos", len(PERNOS))
apoyos = {"pinos": "lengüetas", "rodaja": "lengüeta" + (" + perno" if h_rod.any() else ""),
          "hoja_roja": "perno" if h_hr.any() else "NINGUNO", "hoja_verde": "perno" if h_hv.any() else "NINGUNO"}
print("APOYOS", apoyos)
assert "NINGUNO" not in apoyos.values(), f"pieza sin apoyo: {apoyos}"
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "totem.blend"))
json.dump(REGISTRO, open(OUT / "piezas.json", "w"), indent=1, ensure_ascii=False)
print("objetos:", len(REGISTRO))
