"""Agrega el hueco para el tag NFC (Ø25 mm) a los BOTONES de un 3MF ya exportado y los voltea boca abajo.

- Detecta los botones: piezas con un disco de ~30–34 mm de diámetro (cuerpo) + su ícono.
- Al cuerpo le resta un hueco Ø25.6 × 1.4 mm en la cara de ABAJO (la que va dentro de la base).
- Voltea el botón boca abajo (ícono sobre la cama → cara lisa; el hueco queda arriba, sin puentes).
- Lo demás del archivo (colores/extrusores, placas, ajustes del laminador) no se toca.

Uso:  python3 totems/blender/hueco_nfc_3mf.py entrada.3mf salida.3mf [--diam 25.6] [--prof 1.4] [--no-voltear]
      [--rellenar --encerrado 1.2 --piso 0.8]   botón macizo con cavidad cerrada + pausa para meter el tag
"""
import argparse, io, re, sys, zipfile
import numpy as np
import manifold3d as mf
import trimesh
import xml.etree.ElementTree as ET

NS = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}"
ap = argparse.ArgumentParser()
ap.add_argument("entrada"); ap.add_argument("salida")
ap.add_argument("--diam", type=float, default=25.6); ap.add_argument("--prof", type=float, default=1.4)
ap.add_argument("--no-voltear", action="store_true")
ap.add_argument("--encerrado", type=float, default=None, help="hueco CERRADO de esta altura (mm) a --piso de la cara: el tag se mete con una pausa")
ap.add_argument("--rellenar", action="store_true", help="primero rellena el botón (tapa huecos viejos del tag) y luego hace el hueco nuevo")
ap.add_argument("--piso", type=float, default=None, help="deja el tag a esta distancia (mm) de la cara del ícono: hueco hondo desde atrás")
a = ap.parse_args()

zin = zipfile.ZipFile(a.entrada)
textos = {n: zin.read(n).decode("utf-8") for n in zin.namelist() if n.endswith(".model")}
mallas = {}          # (archivo, id) → (v, t)
for n, s in textos.items():
    for ob in ET.fromstring(s).iter(NS + "object"):
        m = ob.find(NS + "mesh")
        if m is not None:
            v = np.array([[float(x.get(k)) for k in "xyz"] for x in m.find(NS + "vertices")])
            t = np.array([[int(x.get(k)) for k in ("v1", "v2", "v3")] for x in m.find(NS + "triangles")], np.int64)
            mallas[(n, ob.get("id"))] = (v, t)
# grupos (objetos con componentes)
raiz = "3D/3dmodel.model"
grupos = []
for ob in ET.fromstring(textos[raiz]).iter(NS + "object"):
    comps = list(ob.iter(NS + "component"))
    if not comps:
        continue
    partes = []
    for c in comps:
        ruta = c.get("{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path")
        arch = ruta.lstrip("/") if ruta else raiz
        tr = [float(x) for x in c.get("transform").split()] if c.get("transform") else [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]
        partes.append((arch, c.get("objectid"), np.array(tr[9:12])))
    grupos.append((ob.get("id"), ob.get("name"), partes))


def a_manifold(v, t):
    tm = trimesh.Trimesh(v, t, process=True)                       # une vértices repetidos (si no, manifold lo ve vacío)
    m = mf.Manifold(mf.Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))
    if m.is_empty():
        sys.exit(f"malla no cerrada, no la toco ({m.status()})")
    return m


cambios = {}
for gid, gname, partes in grupos:
    datos = [(arch, oid, off, *mallas[(arch, oid)]) for arch, oid, off in partes if (arch, oid) in mallas]
    if len(datos) < 2:
        continue
    vols = [a_manifold(v, t).volume() for *_, v, t in datos]
    i_c = int(np.argmax(vols)); arch, oid, off, v, t = datos[i_c]
    w = v + off; ext = w.max(0) - w.min(0)
    if not (30 <= ext[0] <= 34 and 30 <= ext[1] <= 34 and abs(ext[0] - ext[1]) < 0.6 and 4 <= ext[2] <= 12):
        continue                                                   # no es botón (cubos, etc.)
    z0, z1 = w[:, 2].min(), w[:, 2].max()
    cx, cy = (w[:, 0].min() + w[:, 0].max()) / 2, (w[:, 1].min() + w[:, 1].max()) / 2
    zi = np.mean([(vv + oo)[:, 2].mean() for j, (_, _, oo, vv, _) in enumerate(datos) if j != i_c])
    icono_arriba = zi > (z0 + z1) / 2
    if a.encerrado is not None:                                    # cavidad cerrada pegada a la cara del ícono (se rellena encima)
        piso = a.piso if a.piso is not None else 0.8
        zc = (z1 - piso - a.encerrado) if icono_arriba else (z0 + piso)
        cil = mf.Manifold.cylinder(a.encerrado, a.diam / 2, a.diam / 2, circular_segments=160)
        cil = cil.translate([cx - off[0], cy - off[1], zc - off[2]])
        a.prof = a.encerrado
    else:
        if a.piso is not None:                                     # hueco hondo: el tag queda pegadito a la cara del ícono
            a.prof = (z1 - z0) - a.piso
        zc = z0 if icono_arriba else z1 - a.prof                   # el hueco va en la cara contraria al ícono
        cil = mf.Manifold.cylinder(a.prof + 1.0, a.diam / 2, a.diam / 2, circular_segments=160)
        cil = cil.translate([cx - off[0], cy - off[1], (zc - (1.0 if icono_arriba else 0.0)) - off[2]])
    cuerpo = a_manifold(v, t)
    if a.rellenar:                                                 # tapa el hueco viejo: cilindro grande recortado a la silueta del botón
        tapa = mf.Manifold.cylinder(z1 - z0 + 2, a.diam / 2 + 0.6, a.diam / 2 + 0.6, circular_segments=160)
        tapa = tapa.translate([cx - off[0], cy - off[1], z0 - 1 - off[2]])
        cuerpo = cuerpo + (tapa ^ cuerpo.hull())
        print(f"   relleno: volumen {vols[i_c]:.0f} → {cuerpo.volume():.0f} mm³")
    res = (cuerpo - cil).to_mesh()
    vn = np.asarray(res.vert_properties)[:, :3].astype(float); tn = np.asarray(res.tri_verts).astype(np.int64)
    if mf.Manifold(res).volume() <= 0.2 * vols[i_c]:
        sys.exit(f"el resultado del botón {gname or gid} salió mal; no escribo nada")
    nuevo = {(arch, oid): (vn, tn)}
    voltear = icono_arriba and not a.no_voltear
    for j, (ar, od, oo, vv, tt) in enumerate(datos):
        vv2, tt2 = nuevo.get((ar, od), (vv, tt))
        if voltear:                                                 # giro de 180° sobre X alrededor del botón
            ww = vv2 + oo
            ww = np.column_stack([ww[:, 0], 2 * cy - ww[:, 1], (z0 + z1) - ww[:, 2]])
            vv2 = ww - oo
        cambios[(ar, od)] = (vv2, tt2)
    if voltear:                                                     # la cara venía abombada: la aplano para que asiente en la cama
        claves = [(ar, od, oo) for ar, od, oo, *_ in datos]
        ww = np.vstack([cambios[(ar, od)][0] + oo for ar, od, oo in claves])
        rr = np.hypot(ww[:, 0] - cx, ww[:, 1] - cy); r_max = rr.max() - 1.0
        bins = np.arange(0, r_max + 0.5, 0.5); prof = []
        for b in bins:
            m = (rr >= b) & (rr < b + 0.5) & (ww[:, 2] < 1.5)
            prof.append(ww[m, 2].min() if m.any() else np.nan)
        prof = np.array(prof); ok = ~np.isnan(prof)
        def f(r):
            return np.interp(np.minimum(r, r_max), bins[ok] + 0.25, prof[ok]) - ww[:, 2].min()
        for ar, od, oo in claves:
            vv2, tt2 = cambios[(ar, od)]
            w2 = vv2 + oo; fr = f(np.hypot(w2[:, 0] - cx, w2[:, 1] - cy)); z = w2[:, 2] - ww[:, 2].min()
            g = np.where(z <= np.minimum(fr + 0.62, 0.76), 1.0, np.clip((0.8 - z) / np.maximum(0.8 - np.minimum(fr + 0.62, 0.76), 1e-3), 0, 1))
            w2[:, 2] -= fr * g
            cambios[(ar, od)] = (w2 - oo, tt2)
        print(f"   cara aplanada (estaba abombada {np.nanmax(prof) - np.nanmin(prof):.2f} mm)")
    if a.encerrado is not None:
        print(f"botón {gname or gid}: cavidad CERRADA Ø{a.diam} de {a.piso if a.piso is not None else 0.8:.1f} a "
              f"{(a.piso if a.piso is not None else 0.8) + a.encerrado:.1f} mm desde la cara · volteado boca abajo")
    else:
      print(f"botón {gname or gid}: hueco Ø{a.diam} × {a.prof} mm en la cara {'de abajo' if icono_arriba else 'de arriba'}"
          f"{' · volteado boca abajo' if voltear else ''} · volumen {vols[i_c]:.0f} → {mf.Manifold(res).volume():.0f} mm³")

if not cambios:
    sys.exit("No encontré botones en el archivo.")


def malla_xml(v, t):
    o = io.StringIO(); o.write("<mesh><vertices>")
    for x, y, z in v:
        o.write(f'<vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>')
    o.write("</vertices><triangles>")
    for p, q, r in t:
        o.write(f'<triangle v1="{p}" v2="{q}" v3="{r}"/>')
    o.write("</triangles></mesh>")
    return o.getvalue()


for (arch, oid), (v, t) in cambios.items():
    s = textos[arch]
    mo = re.search(r'<object\b[^>]*\bid="%s"[^>]*>' % re.escape(oid), s)
    i0 = s.index("<mesh", mo.end()); i1 = s.index("</mesh>", i0) + len("</mesh>")
    textos[arch] = s[:i0] + malla_xml(v, t) + s[i1:]
extra = {}
if a.encerrado is not None:                                          # pausa para meter el tag justo antes de taparlo
    piso = a.piso if a.piso is not None else 0.8
    tz = round(piso + a.encerrado + 0.2, 2)
    extra["Metadata/custom_gcode_per_layer.xml"] = (
        '<?xml version="1.0" encoding="utf-8"?>\n<custom_gcodes_per_layer>\n<plate>\n<plate_info id="1"/>\n'
        f'<layer top_z="{tz}" type="1" extruder="1" color="" extra="" gcode="PAUSE"/>\n'
        '<mode value="MultiAsSingle"/>\n</plate>\n</custom_gcodes_per_layer>\n').encode()
    print(f"pausa agregada al empezar la capa de {tz} mm (para meter los tags)")
with zipfile.ZipFile(a.salida, "w", zipfile.ZIP_DEFLATED) as zout:
    for n, d in extra.items():
        if n not in zin.namelist():
            zout.writestr(n, d)
    for info in zin.infolist():
        data = textos[info.filename].encode("utf-8") if info.filename in textos else extra.get(info.filename, zin.read(info.filename))
        zout.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
print("listo:", a.salida)
# siempre soldar al final: mallas cerradas para que el laminador no pida "reparar"
import subprocess, pathlib
subprocess.run([sys.executable, str(pathlib.Path(__file__).with_name("soldar_3mf.py")), a.salida], check=True)
