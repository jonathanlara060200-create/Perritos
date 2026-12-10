"""Agrega la lista de filamentos (Metadata/project_settings.config) a un 3MF para que la app de Creality
del CELULAR muestre cada parte con su color (prueba "K" del 10-dic-2026: sí jala).
No usa basematerials (con esos la app no abre el archivo). Las ranuras de cada parte no se tocan.

Uso:  python3 totems/blender/colores_celular_3mf.py archivo.3mf color_ranura1 [color_ranura2 ...]
      ej.  ... placa_4.3mf rosa_bajito blanco
"""
import json, sys, zipfile

FIL = dict(azul_cielo="#9FCBEA", rosa_bajito="#F6B7C9", morado="#9B7BC4", amarillo_pastel="#F7E39A",
           negro="#222222", blanco="#FFFFFF", beige="#E9D8BC", gris="#9A9A9A", rojo="#C8302E", verde="#2E7D46")


def config(colores):
    col = [FIL[c] for c in colores]; n = len(col)
    return json.dumps({"filament_colour": col, "extruder_colour": col, "filament_type": ["PLA"] * n,
                       "filament_settings_id": ["Generic PLA"] * n, "filament_vendor": ["Generic"] * n}, indent=1)


def aplicar(ruta, colores):
    z = zipfile.ZipFile(ruta); d = {i: z.read(i.filename) for i in z.infolist()}; z.close()
    assert not any(b"<basematerials" in b for i, b in d.items() if i.filename.endswith(".model")), "trae basematerials"
    d = {i: b for i, b in d.items() if i.filename != "Metadata/project_settings.config"}
    with zipfile.ZipFile(ruta, "w", zipfile.ZIP_DEFLATED) as zo:
        for i, b in d.items():
            zo.writestr(i, b, compress_type=zipfile.ZIP_DEFLATED)
        zo.writestr("Metadata/project_settings.config", config(colores))


if __name__ == "__main__":
    aplicar(sys.argv[1], sys.argv[2:])
    print("colores para el celular:", sys.argv[1], sys.argv[2:])
