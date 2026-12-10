"""Alquimia · "ACERCA TU CELULAR ✦" como BANDA aparte que se instala en la rampa de la base (igual que La Misión).

- Quita las letras incrustadas (escalonadas) de la rampa y rellena su hueco.
- La rampa lleva un hueco de 2.4 mm con 3 pernos (Ø4 × 1.6 mm).
- La banda es rosa bajito con letras blancas en relieve de 1.2 mm y 3 agujeros atrás.
  Se imprime ACOSTADA BOCA ARRIBA (espalda en la cama): letras nítidas, sin soportes.
  Entra en los pernos y queda al ras de la rampa.

Uso:  python3 totems/clientes/alquimia/acerca_banda.py placa_3_original.3mf salida.3mf [--colores] [vista.png]
      --colores: guarda los colores (Creality Print en la PC). Sin él, el archivo abre también en la app del celular.
"""
import math, re, sys, zipfile
import numpy as np, manifold3d as mf
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "la_mision"))
from plaquita_acerca import leer, escribir, a_trimesh, a_manifold, a_mundo, rect_red, R2  # noqa: E402
from acerca_relieve import letras, render  # noqa: E402

L = 14 * R2                       # largo de la rampa (19.8 mm), misma rampa que La Misión
U0, U1 = 2.0, 17.5                # abajo: arriba del redondeo; arriba: ≥1.5 mm de pared al hueco del botón
X0 = 76.0                         # medio ancho de la banda (la base mide 176, esquinas R8)
GROSOR, RELIEVE, TOL, FONDO = 2.4, 1.2, 0.15, 0.1
PERNO_D, PERNO_H, AGUJ_D, AGUJ_H = 4.0, 1.6, 4.4, 1.9
PERNOS_X = (-62.0, 0.0, 62.0)
UC = (U0 + U1) / 2
TAM = 10.5
COL = {1: ("blanco", "#FFFFFFFF"), 2: ("rosa_bajito", "#F6B7C9FF")}


def estrella(cx, cy, r, n=160):
    """Destello de 4 puntas (✦): astroide con las puntas apenas redondeadas para que se impriman."""
    pts = [(cx + r * math.cos(t) ** 3, cy + r * math.sin(t) ** 3) for t in (2 * math.pi * i / n for i in range(n))]
    return mf.CrossSection([pts]).offset(0.45, mf.JoinType.Round, circular_segments=24)


def con_colores(ruta):
    """Agrega basematerials (colores) según la ranura de cada parte. Solo para la PC."""
    z = zipfile.ZipFile(ruta); d = {n: z.read(n) for n in z.namelist()}; z.close()
    cfg = d["Metadata/model_settings.config"].decode()
    ran = {int(a): int(b) for a, b in re.findall(r'<part id="(\d+)"[^>]*><metadata key="name" value="[^"]*"/><metadata key="extruder" value="(\d+)"/>', cfg)}
    m = d["3D/3dmodel.model"].decode()
    bm = '<basematerials id="1">' + "".join(f'<base name="{COL[k][0]}" displaycolor="{COL[k][1]}"/>' for k in sorted(COL)) + "</basematerials>"
    m = m.replace("<resources>", "<resources>" + bm, 1)
    m = re.sub(r'<object id="(\d+)" type="model" name=', lambda g: (f'<object id="{g[1]}" type="model" pid="1" pindex="{ran[int(g[1])] - 1}" name='
                                                                     if int(g[1]) in ran else g[0]), m)
    d["3D/3dmodel.model"] = m.encode()
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in d.items():
            z.writestr(n, b)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ent, sal = args[0], args[1]
    vista = args[2] if len(args) > 2 else None
    m = leer(ent); base0 = a_manifold(m["base"])
    # 1) rellenar el hueco de las letras viejas (incrustadas 0.6 mm)
    relleno = a_mundo(mf.Manifold.extrude(rect_red(2 * X0 + 8, L - 1.6, 1, 0, L / 2), 0.8).translate((0, 0, -0.8)))
    base = base0 + (relleno ^ base0.hull())
    # 2) hueco para la banda + pernos (coordenadas de la rampa: x, u, n hacia afuera)
    hueco = mf.Manifold.extrude(rect_red(2 * (X0 + TOL), U1 - U0 + 2 * TOL, 1.0 + TOL, 0, UC), GROSOR + FONDO + 8)
    base = base - a_mundo(hueco.translate((0, 0, -(GROSOR + FONDO))))
    for x in PERNOS_X:
        p = mf.Manifold.cylinder(PERNO_H + 0.5, PERNO_D / 2, PERNO_D / 2, 48).translate((x, UC, -(GROSOR + FONDO) - 0.5))
        base = base + a_mundo(p)
    # 3) la banda (local: cara en n=0, espalda en n=-GROSOR) con agujeros atrás y letras + estrellita arriba
    banda = mf.Manifold.extrude(rect_red(2 * X0, U1 - U0, 1.0, 0, UC), GROSOR).translate((0, 0, -GROSOR))
    for x in PERNOS_X:
        banda = banda - mf.Manifold.cylinder(AGUJ_H + 0.01, AGUJ_D / 2, AGUJ_D / 2, 48).translate((x, UC, -GROSOR - 0.01))
    txt, (tw, th) = letras(TAM)
    R_EST, HUECO = 5.0, 5.5
    total = tw + HUECO + 2 * R_EST
    txt = txt.translate((-total / 2 + tw / 2, UC)) + estrella(total / 2 - R_EST, UC, R_EST)
    assert total < 2 * X0 - 8 and th < U1 - U0 - 3, "el texto no cabe en la banda"
    texto = mf.Manifold.extrude(txt, RELIEVE)
    print(f"texto {total:.1f} × {th:.1f} mm · banda {2 * X0:.0f} × {U1 - U0:.1f} × {GROSOR} mm")
    sube = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, GROSOR]], float)   # acostada boca arriba
    bt, ft, tt = a_trimesh(base.simplify(0.01)), a_trimesh(banda.transform(sube)), a_trimesh(texto.transform(sube))   # simplify: quita caras de área cero
    for t in (bt, ft, tt):   # limpia caras de área cero (solo si sigue cerrada)
        c = t.copy(); c.merge_vertices(digits_vertex=4); c.update_faces(c.nondegenerate_faces()); c.remove_unreferenced_vertices()
        if c.is_watertight and abs(c.volume - t.volume) < 0.01:
            t.vertices, t.faces = c.vertices, c.faces
    for n, t in (("base", bt), ("banda", ft), ("letras", tt)):
        print(f"{n}: cerrada {t.is_watertight} vol {t.volume:.1f}")
    escribir(sal, [("4_base", [("base", 1, bt)], (120, 100)),
                   ("4_banda_acerca", [("banda", 2, ft), ("letras", 1, tt)], (120, 180))])
    if "--colores" in sys.argv:
        con_colores(sal)
    print("→", sal)
    if vista:
        fm, tm_ = a_trimesh(a_mundo(banda)), a_trimesh(a_mundo(texto))
        blanco, rosa = (0.92, 0.92, 0.92), (0.92, 0.47, 0.56)
        render([("base", bt, blanco), ("banda", fm, rosa), ("letras", tm_, blanco)], vista)
        render([("base", bt, blanco)], vista.replace(".png", "_sin_banda.png"))
