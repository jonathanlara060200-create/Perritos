"""Suelda las mallas de un 3MF (une los vértices repetidos de cada triangulito) para que el laminador
las vea cerradas y no pida "reparar". No cambia la forma, colores, placas ni ajustes.

Uso:  python3 totems/blender/soldar_3mf.py entrada.3mf [salida.3mf]   (sin salida: sobrescribe la entrada)
"""
import io, re, sys, zipfile, numpy as np, trimesh, xml.etree.ElementTree as ET
from collections import Counter
NS = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
ent = sys.argv[1]; sal = sys.argv[2] if len(sys.argv) > 2 else ent
zin = zipfile.ZipFile(ent); nombres = zin.namelist()
datos = {n: zin.read(n) for n in nombres}


def malla_xml(v, t):
    o = io.StringIO(); o.write("<mesh><vertices>")
    for x, y, z in v:
        o.write(f'<vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>')
    o.write("</vertices><triangles>")
    for p, q, r in t:
        o.write(f'<triangle v1="{p}" v2="{q}" v3="{r}"/>')
    o.write("</triangles></mesh>")
    return o.getvalue()


malos = 0
for n in nombres:
    if not n.endswith(".model"):
        continue
    s = datos[n].decode("utf-8"); partes = []; pos = 0
    for ob in ET.fromstring(s).iter(NS + "object"):
        m = ob.find(NS + "mesh")
        if m is None:
            continue
        v = np.array([[float(x.get(k)) for k in "xyz"] for x in m.find(NS + "vertices")])
        t = np.array([[int(x.get(k)) for k in ("v1", "v2", "v3")] for x in m.find(NS + "triangles")])
        tm = trimesh.Trimesh(v, t, process=True); tm.merge_vertices(digits_vertex=4)
        tm.update_faces(tm.nondegenerate_faces()); tm.update_faces(tm.unique_faces()); tm.remove_unreferenced_vertices()
        if tm.volume < 0:                                              # solo si toda la malla está al revés (no toca huecos internos)
            tm.invert()
        e = Counter(map(tuple, np.sort(tm.edges, axis=1))); abiertos = sum(1 for k in e.values() if k != 2)
        malos += abiertos > 0
        print(f"  {ob.get('name') or 'id ' + ob.get('id'):26s} vértices {len(v):7d} → {len(tm.vertices):7d} | cerrada {'sí' if tm.is_watertight else 'NO'}"
              f" | orillas abiertas {abiertos} | vol {tm.volume:9.1f}")
        mo = re.search(r'<object\b[^>]*\bid="%s"[^>]*>' % re.escape(ob.get("id")), s[pos:])
        i0 = s.index("<mesh", pos + mo.end()); i1 = s.index("</mesh>", i0) + len("</mesh>")
        partes.append(s[pos:i0]); partes.append(malla_xml(tm.vertices, tm.faces)); pos = i1
    partes.append(s[pos:]); datos[n] = "".join(partes).encode("utf-8")
tmp = sal + ".tmp"
with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    for info in zin.infolist():
        zout.writestr(info, datos[info.filename], compress_type=zipfile.ZIP_DEFLATED)
zin.close()
import os; os.replace(tmp, sal)
print(("OJO: quedaron mallas con orillas abiertas" if malos else "todas las mallas cerradas") + f" → {sal}")
