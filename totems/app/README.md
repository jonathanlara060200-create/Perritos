# Taller de Tótems (app)

Diseñador de tótems NFC en una sola página (artefacto de claude.ai):
https://claude.ai/artifact/XAWyEMGg4dNnTJVxwE24eu

- `taller_totems.src.html`: código fuente (los íconos van en `__ICONS__`).
- `taller_totems.html`: versión publicada (íconos Font Awesome incrustados).
- Las letras se publican desde `totems/vendor/fonts/` como `fonts/*.ttf`.

Qué hace: plantillas por giro, forma de placa (arco, rectángulo, óvalo), acabado liso boca abajo
(incrustaciones de 0.6 mm) o con relieve de 1.2 mm boca arriba, marco, logo (PNG/JPG trazado o SVG),
3 textos, 2 QR (hueco de 38.4 × 1.6 mm o QR impreso en 3D), base con ranura y huecos de 4 mm, y
hasta 3 botones NFC (Ø30 × 6.5, hueco cerrado de 25.6 mm entre 0.8 y 2.0 mm de la cara, pausa en 2.2 mm).

Exporta un .zip con un 3MF por placa (letrero, base, botones), cada parte con su ranura del CFS,
la pausa del NFC, LEEME.txt, diseno.json y vista.png.

Verificación (dic-2026): 6 plantillas exportadas → 56 mallas, 0 bordes abiertos, 0 caras
degeneradas, manifold3d sin error (revisar_mallas.py). Prueba extra con los 8 íconos, las 4 letras,
3 formas × 2 tipos de QR y un logo PNG: 0 bordes abiertos.
