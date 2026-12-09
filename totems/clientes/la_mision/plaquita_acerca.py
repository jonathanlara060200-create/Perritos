"""La Misión · "ACERCA TU CELULAR" como plaquita aparte (más nítida).

Antes el texto blanco se imprimía sobre la rampa de 45° de la base y salía escalonado. Ahora:
- La base (todo verde) lleva un hueco rectangular en la rampa.
- Una plaquita plana verde con letras blancas incrustadas (0.8 mm) se imprime BOCA ABAJO (cara lisa)
  y se mete en el hueco; queda al ras de la rampa. Se fija con una gotita de pegamento.

Uso:  python3 totems/clientes/la_mision/plaquita_acerca.py entrada_placa_3.3mf salida_placa_3.3mf [vista.png]
"""
import io, math, re, sys, zipfile
import numpy as np, trimesh, manifold3d as mf
import xml.etree.ElementTree as ET
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from pathlib import Path

TOT = Path(__file__).resolve().parents[2]
FONT = str(TOT / "vendor" / "fonts" / "Fredoka-700.ttf")
NS = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
R2 = math.sqrt(2)

# rampa de la base (coordenadas del modelo): de y=-62, z=6 sube a 45° hasta z=20.  La malla del 3MF está
# centrada: y_malla = y_modelo + 24.
L = (20.0 - 6.0) * R2                      # largo de la rampa medido sobre ella (19.8 mm)
U0, U1 = 3.2, 18.3                         # sin tocar el redondeo de abajo; deja ≥1.2 mm de pared al hueco del botón
ANCHO, GROSOR, RADIO = 100.0, 2.0, 1.5
TOL, FONDO = 0.2, 0.1                      # holgura alrededor y en el fondo del hueco
TXT, TXT_PROF = 9.0, 0.8                   # tamaño de letra (como antes) y profundidad del blanco


def a_mundo(m):
    """De coordenadas de la rampa (x, u sobre la rampa, n hacia afuera) a coordenadas de la malla."""
    M = np.array([[1, 0, 0, 0],
                  [0, 1 / R2, -1 / R2, -62 + 24],
                  [0, 1 / R2, 1 / R2, 6],
                  [0, 0, 0, 1]], float)
    return m.transform(M[:3, :])


def rect_red(w, h, r, cx, cy):
    return mf.CrossSection.square((w - 2 * r, h - 2 * r), center=True).offset(r, mf.JoinType.Round, circular_segments=48).translate((cx, cy))


def texto():
    tp = TextPath((0, 0), "ACERCA TU CELULAR", size=TXT, prop=FontProperties(fname=FONT))
    polys = [np.asarray(p, float) for p in tp.to_polygons(closed_only=True) if len(p) > 2]
    cs = mf.CrossSection([p[:-1] if np.allclose(p[0], p[-1]) else p for p in polys], mf.FillRule.EvenOdd)
    b = cs.bounds()   # (xmin, ymin, xmax, ymax)
    return cs.translate((-(b[0] + b[2]) / 2, (U0 + U1) / 2 - (b[1] + b[3]) / 2)), (b[2] - b[0], b[3] - b[1])


def a_trimesh(m):
    me = m.to_mesh(); return trimesh.Trimesh(np.asarray(me.vert_properties)[:, :3], np.asarray(me.tri_verts), process=True)


def a_manifold(t):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))


def leer(ruta):
    s = zipfile.ZipFile(ruta).read("3D/3dmodel.model"); out = {}
    for ob in ET.fromstring(s).iter(NS + "object"):
        m = ob.find(NS + "mesh")
        if m is None:
            continue
        v = np.array([[float(x.get(k)) for k in "xyz"] for x in m.find(NS + "vertices")])
        t = np.array([[int(x.get(k)) for k in ("v1", "v2", "v3")] for x in m.find(NS + "triangles")])
        out[ob.get("name")] = trimesh.Trimesh(v, t, process=True)
    return out


def malla_xml(t):
    o = io.StringIO(); o.write("<mesh><vertices>")
    for x, y, z in t.vertices:
        o.write(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>')
    o.write("</vertices><triangles>")
    for a, b, c in t.faces:
        o.write(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>')
    o.write("</triangles></mesh>")
    return o.getvalue()


def escribir(ruta, piezas):
    """piezas: [(nombre, [(nombre_parte, ranura, trimesh)], (x, y))] — sin colores guardados (la app del celular no los abre)."""
    res, build, cfg, inst = [], [], [], []; oid = 2
    for k, (nom, partes, (px, py)) in enumerate(piezas):
        allv = np.vstack([t.vertices for _, _, t in partes]); c = (allv.min(0) + allv.max(0)) / 2; z0 = allv[:, 2].min()
        comps, cps = [], []
        for pn, ran, t in partes:
            t = t.copy(); t.apply_translation([-c[0], -c[1], -z0])
            res.append(f'<object id="{oid}" type="model" name="{pn}">{malla_xml(t)}</object>')
            comps.append(f'<component objectid="{oid}"/>')
            cps.append(f'<part id="{oid}" subtype="normal_part"><metadata key="name" value="{pn}"/><metadata key="extruder" value="{ran}"/></part>')
            oid += 1
        res.append(f'<object id="{oid}" type="model" name="{nom}"><components>{"".join(comps)}</components></object>')
        build.append(f'<item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {px:.3f} {py:.3f} 0" printable="1"/>')
        cfg.append(f'<object id="{oid}"><metadata key="name" value="{nom}"/><metadata key="extruder" value="{partes[0][1]}"/>{"".join(cps)}</object>')
        inst.append(f'<model_instance><metadata key="object_id" value="{oid}"/><metadata key="instance_id" value="0"/><metadata key="identify_id" value="{k + 1}"/></model_instance>')
        oid += 1
    modelo = ('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" '
              'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
              f'<resources>{"".join(res)}</resources><build>{"".join(build)}</build></model>')
    config = ('<?xml version="1.0" encoding="UTF-8"?><config>' + "".join(cfg) +
              f'<plate><metadata key="plater_id" value="1"/><metadata key="plater_name" value="placa 3"/>{"".join(inst)}</plate></config>')
    tipos = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
             '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
             '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
             '<Default Extension="config" ContentType="text/xml"/></Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
            '</Relationships>')
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", tipos); z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", modelo); z.writestr("Metadata/model_settings.config", config)


if __name__ == "__main__":
    ent, sal = sys.argv[1], sys.argv[2]
    vista = sys.argv[3] if len(sys.argv) > 3 else None
    m = leer(ent); base = m["base"]
    txt, (tw, th) = texto()
    print(f"texto: {tw:.1f} × {th:.1f} mm · plaquita {ANCHO} × {U1 - U0:.1f} × {GROSOR} mm")
    assert tw < ANCHO - 6 and th < U1 - U0 - 2, "el texto no cabe en la plaquita"

    # hueco en la rampa (local: x, u, n) → mundo
    hueco = mf.Manifold.extrude(rect_red(ANCHO + 2 * TOL, U1 - U0 + 2 * TOL, RADIO + TOL, 0, (U0 + U1) / 2), GROSOR + FONDO + 8)
    hueco = hueco.translate((0, 0, -(GROSOR + FONDO)))
    base_n = a_trimesh(a_manifold(base) - a_mundo(hueco))
    print(f"base: vol {base.volume:.1f} → {base_n.volume:.1f} (cerrada {base_n.is_watertight})")

    # plaquita en local: cara en n=0, espalda en n=-GROSOR
    cuerpo_cs = rect_red(ANCHO, U1 - U0, RADIO, 0, (U0 + U1) / 2)
    letras = (txt ^ cuerpo_cs)
    caja = mf.Manifold.extrude(cuerpo_cs, GROSOR).translate((0, 0, -GROSOR))
    letras_m = mf.Manifold.extrude(letras, TXT_PROF).translate((0, 0, -TXT_PROF))
    cuerpo_m = caja - letras_m
    # para imprimir: boca abajo (giro 180° en X) → la cara queda sobre la cama y se lee bien desde abajo
    giro = np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 0]], float)
    pl_cuerpo, pl_letras = a_trimesh(cuerpo_m.transform(giro)), a_trimesh(letras_m.transform(giro))
    for n, t in (("plaquita", pl_cuerpo), ("letras", pl_letras)):
        print(f"{n}: vol {t.volume:.1f} cerrada {t.is_watertight}")

    escribir(sal, [("4_base", [("base", 1, base_n)], (120, 105)),
                   ("4_plaquita_acerca", [("plaquita", 1, pl_cuerpo), ("letras", 2, pl_letras)], (120, 175))])
    print("→", sal)

    if vista:   # revisión: la base con la plaquita puesta, y la base con el hueco vacío
        import bpy
        pc, pt = a_trimesh(a_mundo(cuerpo_m)), a_trimesh(a_mundo(letras_m))
        def render(objs, ruta):
            bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
            for nom, t, col, dx in objs:
                me = bpy.data.meshes.new(nom); me.from_pydata(t.vertices.tolist(), [], t.faces.tolist())
                ob = bpy.data.objects.new(nom, me); ob.location.x = dx; sc.collection.objects.link(ob)
                mat = bpy.data.materials.new(nom); mat.diffuse_color = (*col, 1); me.materials.append(mat)
            sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.color_type = "MATERIAL"
            sc.display.shading.light = "STUDIO"; sc.display.shading.show_cavity = True
            sc.render.resolution_x, sc.render.resolution_y = 1600, 700
            cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
            cam.location = (0, -175, 120); cam.rotation_euler = (math.radians(55), 0, 0); cam.data.lens = 45
            w = bpy.data.worlds.new("w"); w.color = (0.93, 0.91, 0.87); sc.world = w
            sc.render.filepath = ruta; bpy.ops.render.render(write_still=True)
        verde, blanco = (0.03, 0.2, 0.06), (0.95, 0.95, 0.95)
        render([("base", base_n, verde, 0), ("plaquita", pc, (0.05, 0.3, 0.1), 0), ("letras", pt, blanco, 0)], vista)
        render([("base", base_n, verde, 0)], vista.replace(".png", "_hueco.png"))
