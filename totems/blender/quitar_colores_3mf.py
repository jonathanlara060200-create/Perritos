"""Quita los colores guardados (basematerials) de un 3MF. La app de Creality del celular no abre 3MF que los
traen. Las ranuras del CFS se conservan (van en Metadata/model_settings.config). No toca mallas ni ajustes.

Uso:  python3 totems/blender/quitar_colores_3mf.py archivo.3mf [más.3mf ...]   (sobrescribe)
"""
import os, re, sys, zipfile
for ent in sys.argv[1:]:
    zin = zipfile.ZipFile(ent); infos = zin.infolist(); datos = {i.filename: zin.read(i.filename) for i in infos}
    n = 0
    for k in datos:
        if k.endswith(".model"):
            s = datos[k].decode("utf-8")
            s, a = re.subn(r"<basematerials\b.*?</basematerials>", "", s, flags=re.S)
            s, b = re.subn(r'\s(?:pid|pindex)="\d+"', "", s)
            datos[k] = s.encode("utf-8"); n += a + b
    zin.close()
    with zipfile.ZipFile(ent + ".tmp", "w", zipfile.ZIP_DEFLATED) as z:
        for i in infos:
            z.writestr(i, datos[i.filename], compress_type=zipfile.ZIP_DEFLATED)
    os.replace(ent + ".tmp", ent)
    print(f"{ent}: {n} cambios")
