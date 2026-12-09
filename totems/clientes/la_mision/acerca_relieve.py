"""La Misión · "ACERCA TU CELULAR" en relieve, de una sola pieza con la base (sin plaquita pegada).

Variantes:
  escalon  → el frente de la base deja de ser rampa y se vuelve un escalón plano a 8 mm de alto; las letras
             blancas salen 1.2 mm hacia arriba sobre ese escalón. Al imprimir la base boca arriba, las letras
             quedan en las capas de arriba (superficie plana) → salen nítidas.
  rampa    → se queda la rampa de 45° y las letras blancas salen 1.2 mm de ella (más escalonadas).

Uso:  python3 totems/clientes/la_mision/acerca_relieve.py base_original_placa_3.3mf salida.3mf escalon|rampa [vista.png]
"""
import math, sys
import numpy as np, manifold3d as mf
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plaquita_acerca import leer, escribir, a_trimesh, a_manifold, a_mundo, rect_red, FONT, R2  # noqa: E402
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

RELIEVE = 1.2
ESCALON_Z = 8.0          # alto del escalón (la rampa empezaba a 6 y llegaba a 20)
Y0, Y1 = -62 + 24, -48 + 24   # frente de la base en coordenadas de la malla (rampa de y0 a y1)


def letras(tam):
    tp = TextPath((0, 0), "ACERCA TU CELULAR", size=tam, prop=FontProperties(fname=FONT))
    polys = [np.asarray(p, float) for p in tp.to_polygons(closed_only=True) if len(p) > 2]
    cs = mf.CrossSection([p[:-1] if np.allclose(p[0], p[-1]) else p for p in polys], mf.FillRule.EvenOdd)
    b = cs.bounds()
    return cs.translate((-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)), (b[2] - b[0], b[3] - b[1])


def render(objs, ruta):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    for nom, t, col in objs:
        me = bpy.data.meshes.new(nom); me.from_pydata(t.vertices.tolist(), [], t.faces.tolist())
        ob = bpy.data.objects.new(nom, me); sc.collection.objects.link(ob)
        mat = bpy.data.materials.new(nom); mat.diffuse_color = (*col, 1); me.materials.append(mat)
    sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.light = "STUDIO"; sc.display.shading.show_cavity = True
    sc.render.resolution_x, sc.render.resolution_y = 1400, 800
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (-70, -150, 85); cam.rotation_euler = (math.radians(62), 0, math.radians(-25)); cam.data.lens = 50
    w = bpy.data.worlds.new("w"); w.color = (0.93, 0.91, 0.87); sc.world = w
    sc.render.filepath = ruta; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    ent, sal, modo = sys.argv[1], sys.argv[2], sys.argv[3]
    vista = sys.argv[4] if len(sys.argv) > 4 else None
    m = leer(ent); base = a_manifold(m["base"])
    if modo == "escalon":
        # quita todo lo que está arriba del escalón en el frente → arista recta, escalón plano
        corte = mf.Manifold.cube((400, Y1 - Y0 + 20, 40)).translate((-200, Y0 - 20, ESCALON_Z))
        base = base - corte
        txt, (tw, th) = letras(9.0)
        y_c = (Y0 + 2 + Y1) / 2     # centro de la parte plana del escalón
        texto = mf.Manifold.extrude(txt, RELIEVE).translate((0, y_c, ESCALON_Z))
    else:
        # rellena el hueco viejo de las letras y pone letras nuevas en relieve sobre la rampa
        L = 14 * R2
        relleno = a_mundo(mf.Manifold.extrude(rect_red(110, L - 2, 1, 0, L / 2), 0.6).translate((0, 0, -0.6)))
        base = base + (relleno ^ a_manifold(m["base"]).hull())
        txt, (tw, th) = letras(9.0)
        texto = a_mundo(mf.Manifold.extrude(txt.translate((0, L / 2)), RELIEVE))
    bt, tt = a_trimesh(base), a_trimesh(texto)
    print(f"{modo}: texto {tw:.1f} × {th:.1f} mm · base cerrada {bt.is_watertight} vol {bt.volume:.0f} · letras cerradas {tt.is_watertight}")
    escribir(sal, [("4_base", [("base", 1, bt), ("letras", 2, tt)], (120, 120))])
    if vista:
        render([("base", bt, (0.03, 0.2, 0.06)), ("letras", tt, (0.95, 0.95, 0.95))], vista)
