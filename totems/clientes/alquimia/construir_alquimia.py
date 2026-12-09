"""Tótem "Alquimia" (productos de belleza, ~19 cm) en Blender, mismo método que La Misión:
panel en arco con marco fucsia e interior rosa bajito, logo calcado del archivo (blanco en relieve),
sol que rompe el arco, estrellas amarillas por fuera del borde, ramitas 3D paradas en la base,
base fucsia biselada con "ACERCA TU CELULAR ✦" y 3 botones NFC (tags de 25 mm) con tarjetita atrás.

Uso:  python3 totems/clientes/alquimia/construir_alquimia.py
Salidas en totems/clientes/alquimia/totem/: totem.blend, piezas.json, ensamble.json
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
FIL["fucsia"] = "#F15D95"                              # rosa de la marca: POR COMPRAR (no está en el taller)
FONT = str(TOT / "vendor" / "fonts" / "Fredoka-700.ttf")
FONT_LEMA = str(TOT / "vendor" / "fonts" / "Fredoka-600.ttf")
LOGO = HERE / "logo"
MED = json.load(open(LOGO / "medidas_logo.json"))
TOL, AJUSTE, INLAY = 0.2, 0.1, 0.6
MAX_CARAS = 160000

# ---------------------------------------------------------------- medidas de diseño (mm)
ALTO_BASE, SLOT_DEPTH = 20.0, 10.0
PANEL_T = 6.0
ARCO_C, ARCO_R = (0.0, 108.0), 74.0                # arco: centro y radio (148 mm de ancho, arriba llega a 182)
BORDE = 8.0                                        # marco fucsia
HUNDIDO = 0.0                                      # cara plana: el panel se imprime BOCA ABAJO
TAB_W = 104.0
WORD_W, WORD_C = 112.0, (0.0, 114.0)                # "Alquimia"
SOL_W, SOL_C = 48.0, (0.0, 173.0)                  # sol (pieza aparte, rompe el arco)
RAMA_W, RAMA_C = 15.0, (34.0, 145.0)               # ramitas del logo dentro del panel (±x)
ESTRELLAS = [(148, 11.0), (30, 10.0), (58, 8.0)]     # (ángulo sobre el arco, radio) estrellas amarillas
RAMA3D_ALTO, RAMA3D_X = 66.0, 70.0                 # ramitas 3D paradas en la base (±x)
BASE_W, BASE_Y0, BASE_Y1 = 176.0, -62.0, 14.0
FRONT_Z = 6.0
BTN_D, BTN_HUECO = 32.0, 4.0
BTN_ALTO = BTN_HUECO + 3.5
TAG_D, TAG_PROF = 25.0 + 0.6, 1.0
BTN_X, BTN_Y = (-52.0, 0.0, 52.0), -30.0
CUBO_W, CUBO_H, CUBO_T, CUBO_Y = 18.0, 22.0, 8.0, -9.0
QR_X, QR_Y, QR_LADO, QR_PROF = (-28.0, 28.0), 66.0, 38.4, 1.6   # huecos para placas QR de 38 × 38 mm (WhatsApp izq., Instagram der., igual que los botones)
R_CANTO = 0.6                                      # orilla de las caras que van sobre la cama (casi recta)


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


def recorte(nombre, espejo=False):
    """Máscara del logo recortada a su caja (tal cual del archivo)."""
    m = np.asarray(Image.open(LOGO / f"m_{nombre}.png")) > 127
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
    m = imagen_en(rj, recorte("estrella_ia"), x, y, 2 * r)
    return m | ((rj.X - x) ** 2 + (rj.Y - y) ** 2 <= (0.26 * r) ** 2)
    pts = []
    for i in range(64):
        t = 2 * math.pi * i / 64
        k = abs(math.cos(2 * (t - rot))) ** 3
        rr = r * (cintura + (1 - cintura) * k)
        pts.append((x + rr * math.sin(t), y + rr * math.cos(t)))
    return rj.poligono(pts, en_ref=False)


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


# escala del logo: la palabra mide WORD_W
S = WORD_W / (MED["palabra"]["x1"] - MED["palabra"]["x0"])
pal_cx = (MED["palabra"]["x0"] + MED["palabra"]["x1"]) / 2; pal_cy = (MED["palabra"]["y0"] + MED["palabra"]["y1"]) / 2


def rel_palabra(k):
    """Posición (mm) de un elemento del logo respetando su lugar respecto a la palabra."""
    m = MED[k]; x = ((m["x0"] + m["x1"]) / 2 - pal_cx) * S + WORD_C[0]; y = (pal_cy - (m["y0"] + m["y1"]) / 2) * S + WORD_C[1]
    return x, y, (m["x1"] - m["x0"]) * S


# ================================================================ PANEL (pieza 1): blanco + rosa bajito (cara plana, BOCA ABAJO)
rp = R.Rejilla(-78, 78, ALTO_BASE - SLOT_DEPTH - 1, ARCO_C[1] + ARCO_R + 2, res=0.1)
silueta = arco(rp)
tab = (np.abs(rp.X) <= TAB_W / 2) & (rp.Y >= ALTO_BASE - SLOT_DEPTH) & (rp.Y <= ALTO_BASE + 1)
panel = silueta | tab
interior = rp.offset(silueta, -BORDE)
pan_top = R.almohada(rp.dist(panel), PANEL_T, R_CANTO)
in_top = pan_top - HUNDIDO
# logo (tal cual del archivo)
palabra = imagen_en(rp, recorte("palabra"), *WORD_C, WORD_W) & interior
x, y, w = rel_palabra("estrella_ia"); est_ia = imagen_en(rp, recorte("estrella_ia"), x, y, w) & interior
x, y, w = rel_palabra("estrella_abajo"); est_ab = imagen_en(rp, recorte("estrella_abajo"), x, y, w * 1.2) & interior
Y_LINEA = y
lineas = (np.abs(rp.Y - Y_LINEA) <= 0.5) & (np.abs(rp.X) >= 6.5) & (np.abs(rp.X) <= 26) & interior
ramas_m = recorte("ramas"); mid = ramas_m.shape[1] // 2
r_izq = ramas_m[:, :mid]; r_der = ramas_m[:, mid:]
def _caja(m):
    ys, xs = np.where(m); return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
r_izq, r_der = _caja(r_izq), _caja(r_der)
ramas_p = (imagen_en(rp, r_izq, -RAMA_C[0], RAMA_C[1], RAMA_W) | imagen_en(rp, r_der, RAMA_C[0], RAMA_C[1], RAMA_W)) & interior
ramas_p = rp.offset(ramas_p, 0.15) & interior                     # tallitos un poco más gruesos
qr = np.zeros(rp.X.shape, bool)                                      # huecos para las placas QR
for xq in QR_X:
    qr |= rp.rect_redondeado(xq - QR_LADO / 2, xq + QR_LADO / 2, QR_Y - QR_LADO / 2, QR_Y + QR_LADO / 2, 1.5)
lema = np.zeros(rp.X.shape, bool)                                    # sin slogan
logo_grande = palabra
logo_chico = limpiar(rp, est_ia | est_ab | lineas | ramas_p | lema, 0.2) & ~logo_grande
blanco = logo_grande | logo_chico
rosa = interior & ~blanco
# espalda: firma incrustada en espejo
cy = ARCO_C[1]
espalda = rp.texto([("Hecho por", 6.5, 0, cy + 12), ("Ajolote de Bolsillo", 10, 0, cy), ("@ajolote_de_bolsillo", 7.5, 0, cy - 11)],
                   FONT, espejo=True) & rp.offset(silueta, -6)
PERNOS = []

# ================================================================ PIEZAS AL FRENTE (z0 = cara del marco)
rl = R.Rejilla(-104, 104, ALTO_BASE - 8, 205, res=0.1)
panel_l = arco(rl)
# sol: rayos tal cual + disco central sólido (para que sea una sola pieza); el anillo queda grabado
sol_img = recorte("sol")
sol_ray = imagen_en(rl, sol_img, *SOL_C, SOL_W)
r_disco = 60 * MED['K'] * SOL_W / sol_img.shape[1]                              # ~60 px del original: une los rayos
disco = (rl.X - SOL_C[0]) ** 2 + (rl.Y - SOL_C[1]) ** 2 <= r_disco ** 2
sol = limpiar(rl, sol_ray | disco, 0.35) | disco
sol_grabado = limpiar(rl, disco & ~sol_ray, 0.25)                    # lo rosa del centro del sol queda grabado
# estrellas amarillas sobre el borde del arco
est_list = []
for ang, r in ESTRELLAS:
    a = math.radians(ang)
    ex, ey = ARCO_C[0] + (ARCO_R - 5.0) * math.cos(a), ARCO_C[1] + (ARCO_R - 5.0) * math.sin(a)
    est_list.append(estrella4(rl, ex, ey, r))
# ramitas 3D paradas en la base (forma de la ramita del logo, más grande y un poco más gruesa)
alto_px = r_izq.shape[0]; ancho_3d = RAMA3D_ALTO * r_izq.shape[1] / alto_px
yc3 = ALTO_BASE + 0.4 + RAMA3D_ALTO / 2
rama3_i = rl.offset(imagen_en(rl, r_izq, -RAMA3D_X, yc3, ancho_3d), 0.45)
rama3_d = rl.offset(imagen_en(rl, r_der, RAMA3D_X, yc3, ancho_3d), 0.45)
TAB_H = 6.0
TABS = []
lengs = []
for m, signo in ((rama3_i, -1), (rama3_d, 1)):
    ys, xs = np.where(m); i = np.argmax(ys); xt = float(rl.X[ys[i], xs[i]])   # punto más bajo = pie del tallo
    lg = (np.abs(rl.X - xt) <= 3.0) & (rl.Y >= ALTO_BASE - TAB_H) & (rl.Y <= ALTO_BASE + 3.0)
    lengs.append(lg); TABS.append((xt, 6.0, 4.0))


def montar(zona, n, sep, diam=3.0):
    """Pernos en la parte de la pieza que se apoya sobre el marco; devuelve los huecos de la pieza."""
    p = elegir_pernos(rl, zona & rl.offset(panel_l, -3.0), n, diam / 2 + 1.5, sep)
    PERNOS.extend((x, y, diam, 1.6) for x, y in p)
    return circulos(rl, p, diam)                                      # el perno sale de la pieza y entra al panel


h_sol = montar(sol, 2, 5.5)
h_est = [montar(e, 1, 99, 1.6) for e in est_list]
h_r3 = [montar(rama3_i, 1, 99, 2.0), montar(rama3_d, 1, 99, 2.0)]

# ================================================================ construir: panel
# colores del taller: cuerpo blanco, marco y logo en rosa bajito (solo la capa de arriba)
huecos = np.zeros(rp.X.shape, bool)
for x, y, dd, hh in PERNOS:
    huecos |= (rp.X - x) ** 2 + (rp.Y - y) ** 2 <= ((dd + AJUSTE) / 2) ** 2
sin_color = rp.offset(huecos | qr, 0.6)
marco = silueta & ~interior & ~sin_color
logo_grande &= ~sin_color; logo_chico &= ~sin_color
logo = logo_grande | logo_chico
pan_body = np.where(marco, pan_top - INLAY, np.where(interior, np.where(logo, in_top - INLAY, in_top), pan_top))
pan_body_p = np.where(huecos, PANEL_T - 1.8, np.where(qr, PANEL_T - QR_PROF, pan_body))
pan_bot = np.where(espalda, 0.6, 0.0)
cuerpo("panel", "1_panel", "blanco", rp, panel, pan_body_p, pan_bot, back_y=PANEL_T, suave=0.8)
cuerpo("panel_marco", "1_panel", "rosa_bajito", rp, marco, pan_top, pan_top - INLAY, back_y=PANEL_T, suave=0.6)
cuerpo("panel_logo", "1_panel", "rosa_bajito", rp, logo_grande, in_top, in_top - INLAY, back_y=PANEL_T, suave=0.6)
cuerpo("panel_logo_chico", "1_panel", "rosa_bajito", rp, logo_chico, in_top, in_top - INLAY, back_y=PANEL_T, suave=0.3)
cuerpo("panel_espalda_texto", "1_panel", "rosa_bajito", rp, espalda, 0.6 + 0 * pan_top, 0.0, back_y=PANEL_T, suave=0.4)

# ================================================================ construir: piezas al frente
sol_top = R.almohada(rl.dist(sol), 4.0, R_CANTO)
cuerpo("sol", "2_sol", "amarillo_pastel", rl, sol, np.where(sol_grabado, sol_top - 0.8, sol_top), np.where(h_sol, -1.6, 0.0), suave=0.6)
for i, (e, h) in enumerate(zip(est_list, h_est)):
    cuerpo(f"estrella_{i+1}", f"3_estrella_{i+1}", "amarillo_pastel", rl, e, R.almohada(rl.dist(e), 3.5, R_CANTO), np.where(h, -1.6, 0.0), suave=0.6)
for nombre, m, lg, h in (("rama_izq", rama3_i, lengs[0], h_r3[0]), ("rama_der", rama3_d, lengs[1], h_r3[1])):
    cuerpo(nombre, f"3_{nombre}", "rosa_bajito", rl, m | lg, R.almohada(rl.dist(m | lg), 4.0, R_CANTO), np.where(h, -1.6, 0.0), suave=0.6)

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
cuerpo("base", "4_base", "blanco", rb, dentro_b, np.where(txt_base, z_base - INLAY, z_base), 0.0, parado=False)
cuerpo("base_texto", "4_base", "rosa_bajito", rb, txt_base, z_base + 0.6, z_base - INLAY, parado=False)

import cairosvg  # noqa: E402


def icono_mascara(nombre, lado_px):
    if nombre == "resenas":                               # estrella de reseñas (5 puntas, puntas redondeadas)
        img = Image.new("L", (lado_px, lado_px), 0); d = ImageDraw.Draw(img); c = lado_px / 2
        pts = [(c + (c * 0.98 if i % 2 == 0 else c * 0.42) * math.sin(math.pi * i / 5),
                c * 1.06 - (c * 0.98 if i % 2 == 0 else c * 0.42) * math.cos(math.pi * i / 5)) for i in range(10)]
        d.polygon(pts, fill=255)
        m = np.asarray(img) > 127
        return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
    png = cairosvg.svg2png(url=str(TOT / "vendor" / "icons" / f"{nombre}.svg"), output_width=lado_px, output_height=lado_px)
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))[..., 3] > 127


for icono, x in zip(("whatsapp", "instagram", "resenas"), BTN_X):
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
    ob = cuerpo(f"cubo_{icono}", f"6_cubo_{icono}", "blanco", rc, cubo, np.where(icm_c, ctop - INLAY, ctop), 0.0, parado=True)
    ob2 = cuerpo(f"cubo_{icono}_icono", f"6_cubo_{icono}", "rosa_bajito", rc, icm_c, ctop, ctop - INLAY, parado=True)
    for o in (ob, ob2):
        o.location = (x, CUBO_Y + CUBO_T / 2, ALTO_BASE - 3.0)

# ---------------------------------------------------------------- revisión y guardado
huellas = {"sol": sol, **{f"estrella_{i+1}": e for i, e in enumerate(est_list)}, "rama_izq": rama3_i | lengs[0], "rama_der": rama3_d | lengs[1]}
choques = {}
ks = list(huellas)
for i in range(len(ks)):
    for j in range(i + 1, len(ks)):
        choques[f"{ks[i]} × {ks[j]}"] = round(float((huellas[ks[i]] & huellas[ks[j]]).sum()) * rl.res ** 2, 2)
apoyos = {"sol": "pernos" if h_sol.any() else "NINGUNO",
          **{f"estrella_{i+1}": "perno" if h.any() else "NINGUNO" for i, h in enumerate(h_est)},
          "rama_izq": "lengüeta" + (" + perno" if h_r3[0].any() else ""), "rama_der": "lengüeta" + (" + perno" if h_r3[1].any() else "")}
json.dump(dict(choques_mm2=choques, apoyos=apoyos, pernos_panel=[dict(x=round(x, 1), y=round(y, 1), d=d) for x, y, d, _ in PERNOS]),
          open(OUT / "ensamble.json", "w"), indent=1, ensure_ascii=False)
print("CHOQUES", {k: v for k, v in choques.items() if v > 0}, "| pernos", len(PERNOS))
print("APOYOS", apoyos)
assert "NINGUNO" not in apoyos.values(), f"pieza sin apoyo: {apoyos}"
assert not any(v > 0 for v in choques.values()), f"piezas encimadas: {choques}"
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "totem.blend"))
json.dump(REGISTRO, open(OUT / "piezas.json", "w"), indent=1, ensure_ascii=False)
print("objetos:", len(REGISTRO))
