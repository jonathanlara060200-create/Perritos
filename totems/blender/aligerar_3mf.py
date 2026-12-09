"""Aligera un 3MF: junta los triangulitos que están en la misma superficie plana (o casi plana) para que el
archivo pese mucho menos y abra en la app del celular (Creality Cloud). No cambia colores, ranuras, placas
ni ajustes. Si una malla no queda cerrada al aligerarla, se deja la original.

Uso:  python3 totems/blender/aligerar_3mf.py entrada.3mf salida.3mf [--angulo 0.5]
"""
import io, os, re, sys, zipfile, numpy as np, trimesh, xml.etree.ElementTree as ET
from collections import Counter
import bpy, bmesh  # noqa: F401  (bpy inicializa bmesh)

NS = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
ent, sal = args[0], args[1]
ang = float(sys.argv[sys.argv.index("--angulo") + 1]) if "--angulo" in sys.argv else 0.5
ratio = float(sys.argv[sys.argv.index("--ratio") + 1]) if "--ratio" in sys.argv else 0.25   # parte de triángulos que se queda
TOL = 0.05   # mm: lo más que se puede mover la superficie (menos que media línea de impresión)


def malla_xml(v, t):
    o = io.StringIO(); o.write("<mesh><vertices>")
    for x, y, z in v:
        o.write(f'<vertex x="{x:.4f}" y="{y:.4f}" z="{z:.4f}"/>')
    o.write("</vertices><triangles>")
    for p, q, r in t:
        o.write(f'<triangle v1="{p}" v2="{q}" v3="{r}"/>')
    o.write("</triangles></mesh>")
    return o.getvalue()


def abiertas(tm):
    e = Counter(map(tuple, np.sort(tm.edges, axis=1)))
    return sum(1 for k in e.values() if k != 2)


def colapsar(v, t, r):
    me = bpy.data.meshes.new("m"); me.from_pydata(v.tolist(), [], t.tolist()); me.update()
    ob = bpy.data.objects.new("o", me); bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new("d", "DECIMATE"); md.decimate_type = "COLLAPSE"; md.ratio = r; md.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); em = ob.evaluated_get(dg).to_mesh()
    nv = np.array([p.co[:] for p in em.vertices]); em.calc_loop_triangles()
    nt = np.array([lt.vertices[:] for lt in em.loop_triangles])
    ob.evaluated_get(dg).to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return nv, nt


def desvio(orig, tm):
    pts = np.vstack([tm.vertices, tm.triangles_center])
    _, d, _ = trimesh.proximity.closest_point(orig, pts)
    return float(d.max())


def aligerar(v, t):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in v]
    bm.verts.ensure_lookup_table()
    for a, b, c in t:
        try:
            bm.faces.new((vs[a], vs[b], vs[c]))
        except ValueError:
            pass
    bmesh.ops.dissolve_limit(bm, angle_limit=np.radians(ang), verts=bm.verts[:], edges=bm.edges[:], delimit=set())
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.verts.index_update()
    nv = np.array([p.co[:] for p in bm.verts]); nt = np.array([[p.index for p in f.verts] for f in bm.faces])
    bm.free()
    return nv, nt


zin = zipfile.ZipFile(ent); datos = {n: zin.read(n) for n in zin.namelist()}
malos = 0
for n in list(datos):
    if not n.endswith(".model"):
        continue
    s = datos[n].decode("utf-8"); partes = []; pos = 0
    for ob in ET.fromstring(s).iter(NS + "object"):
        m = ob.find(NS + "mesh")
        if m is None:
            continue
        v = np.array([[float(x.get(k)) for k in "xyz"] for x in m.find(NS + "vertices")])
        t = np.array([[int(x.get(k)) for k in ("v1", "v2", "v3")] for x in m.find(NS + "triangles")])
        orig = trimesh.Trimesh(v, t, process=True); orig.merge_vertices(digits_vertex=4)
        ok = False; dmax = 0.0
        for r in (sorted({ratio, min(1, ratio * 1.6), min(1, ratio * 2.6), 0.5, 0.65}) if len(t) > 20000 else []):
            nv, nt = colapsar(orig.vertices, orig.faces, r)
            tm = trimesh.Trimesh(nv, nt, process=True); tm.merge_vertices(digits_vertex=4)
            tm.update_faces(tm.nondegenerate_faces()); tm.update_faces(tm.unique_faces()); tm.remove_unreferenced_vertices()
            if tm.volume < 0:
                tm.invert()
            dv = abs(tm.volume - orig.volume) / max(abs(orig.volume), 1e-9)
            if abiertas(tm) == 0 and (dv < 0.003 or abs(tm.volume - orig.volume) < 2.0):
                dmax = desvio(orig, tm)
                if dmax <= TOL:
                    ok = True; break
        if not ok:
            tm = orig; malos += abiertas(orig) > 0
        nombre = ob.get('name') or 'id ' + ob.get('id')
        print(f"  {nombre:26s} triángulos {len(t):8d} → {len(tm.faces):8d} | {'aligerada (se movió máx. %.3f mm)' % dmax if ok else 'se dejó igual'}"
              f" | vol {orig.volume:9.1f} → {tm.volume:9.1f}")
        mo = re.search(r'<object\b[^>]*\bid="%s"[^>]*>' % re.escape(ob.get("id")), s[pos:])
        i0 = s.index("<mesh", pos + mo.end()); i1 = s.index("</mesh>", i0) + len("</mesh>")
        partes.append(s[pos:i0]); partes.append(malla_xml(tm.vertices, tm.faces)); pos = i1
    partes.append(s[pos:]); datos[n] = "".join(partes).encode("utf-8")
tmp = sal + ".tmp"
with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    for info in zin.infolist():
        zout.writestr(info, datos[info.filename], compress_type=zipfile.ZIP_DEFLATED)
zin.close(); os.replace(tmp, sal)
print(("OJO: hay mallas con orillas abiertas" if malos else "todas las mallas cerradas") +
      f" → {sal} ({os.path.getsize(sal) / 1e6:.1f} MB)")
