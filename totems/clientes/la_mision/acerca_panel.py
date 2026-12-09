"""La Misión · frente de rampa como pieza aparte con "ACERCA TU CELULAR" en relieve.

- La rampa de la base lleva un hueco de 2.4 mm con 3 pernos (Ø4 × 1.6 mm).
- El frente es una pieza aparte, verde, con letras blancas en relieve de 1.2 mm y 3 agujeros atrás.
  Se imprime ACOSTADO BOCA ARRIBA (la espalda en la cama), así las letras quedan en las capas de arriba
  y salen nítidas, sin soportes. Encaja en los pernos y queda al ras de la rampa.

Uso:  python3 totems/clientes/la_mision/acerca_panel.py placa_3_original.3mf salida.3mf [vista.png]
"""
import sys
import numpy as np, manifold3d as mf
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from plaquita_acerca import leer, escribir, a_trimesh, a_manifold, a_mundo, rect_red, R2  # noqa: E402
from acerca_relieve import letras, render  # noqa: E402

L = 14 * R2                       # largo de la rampa (19.8 mm)
U0, U1 = 2.0, 17.5                # abajo: arriba del redondeo; arriba: deja ≥1.5 mm de pared al hueco del botón
X0 = 74.0                         # medio ancho (la base es recta hasta ±76)
GROSOR, RELIEVE, TOL, FONDO = 2.4, 1.2, 0.15, 0.1
PERNO_D, PERNO_H, AGUJ_D, AGUJ_H = 4.0, 1.6, 4.4, 1.9
PERNOS_X = (-55.0, 0.0, 55.0)
UC = (U0 + U1) / 2

if __name__ == "__main__":
    ent, sal = sys.argv[1], sys.argv[2]
    vista = sys.argv[3] if len(sys.argv) > 3 else None
    m = leer(ent); base0 = a_manifold(m["base"])
    # 1) rellenar el hueco viejo de las letras (estaban incrustadas 0.4 mm)
    relleno = a_mundo(mf.Manifold.extrude(rect_red(2 * X0 + 4, L - 1.6, 1, 0, L / 2), 0.6).translate((0, 0, -0.6)))
    base = base0 + (relleno ^ base0.hull())
    # 2) hueco para el frente + pernos (en coordenadas de la rampa: x, u, n hacia afuera)
    hueco = mf.Manifold.extrude(rect_red(2 * (X0 + TOL), U1 - U0 + 2 * TOL, 1.0 + TOL, 0, UC), GROSOR + FONDO + 8)
    base = base - a_mundo(hueco.translate((0, 0, -(GROSOR + FONDO))))
    for x in PERNOS_X:
        p = mf.Manifold.cylinder(PERNO_H + 0.5, PERNO_D / 2, PERNO_D / 2, 48).translate((x, UC, -(GROSOR + FONDO) - 0.5))
        base = base + a_mundo(p)
    # 3) el frente (local: cara en n=0, espalda en n=-GROSOR) con agujeros atrás y letras arriba
    frente = mf.Manifold.extrude(rect_red(2 * X0, U1 - U0, 1.0, 0, UC), GROSOR).translate((0, 0, -GROSOR))
    for x in PERNOS_X:
        frente = frente - mf.Manifold.cylinder(AGUJ_H + 0.01, AGUJ_D / 2, AGUJ_D / 2, 48).translate((x, UC, -GROSOR - 0.01))
    txt, (tw, th) = letras(9.0)
    texto = mf.Manifold.extrude(txt.translate((0, UC)), RELIEVE)
    print(f"texto {tw:.1f} × {th:.1f} mm · frente {2 * X0:.0f} × {U1 - U0:.1f} × {GROSOR} mm")
    # para imprimir: acostado boca arriba (espalda en la cama)
    sube = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, GROSOR]], float)
    bt, ft, tt = a_trimesh(base), a_trimesh(frente.transform(sube)), a_trimesh(texto.transform(sube))
    for t in (bt, ft, tt):   # limpia caras de área cero que deja el corte (si sigue cerrada)
        c = t.copy(); c.merge_vertices(digits_vertex=4); c.update_faces(c.nondegenerate_faces()); c.remove_unreferenced_vertices()
        if c.is_watertight and abs(c.volume - t.volume) < 0.01:
            t.vertices, t.faces = c.vertices, c.faces
    for n, t in (("base", bt), ("frente", ft), ("letras", tt)):
        print(f"{n}: cerrada {t.is_watertight} vol {t.volume:.1f}")
    escribir(sal, [("4_base", [("base", 1, bt)], (120, 100)),
                   ("4_frente_acerca", [("frente", 1, ft), ("letras", 2, tt)], (120, 175))])
    print("→", sal)
    if vista:
        fm, tm_ = a_trimesh(a_mundo(frente)), a_trimesh(a_mundo(texto))
        verde, blanco = (0.03, 0.2, 0.06), (0.95, 0.95, 0.95)
        render([("base", bt, verde), ("frente", fm, verde), ("letras", tm_, blanco)], vista)
        render([("base", bt, verde)], vista.replace(".png", "_sin_frente.png"))
