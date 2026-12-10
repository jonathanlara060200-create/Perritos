# Tótems / exhibidores de mostrador — Ajolote de Bolsillo

Proyecto de exhibidores impresos en 3D (Creality SparkX i7 + CFS Lite).

- Impresora: área 260 × 260 × 255 mm → diseñamos dentro de **240 × 240 mm** de cama.
- Máx. 4 colores por placa. Filamentos PLA: rosa bajito, azul cielo, morado, amarillo pastel, negro, blanco, beige, gris.
- QR: 1.5 mm/módulo, zona silenciosa de 4 módulos, negro sobre blanco.

## Etapas
1. **Conceptos** → `etapa1/` · elegido: **A · El Bolsillo** (pendiente imagen de referencia del dueño)
2. Modelo paramétrico + renders + verificación de QR
3. Archivos de impresión (3MF/STL) + guía
4. Plantillas por giro
5. Precios

## Herramientas
- `config/negocio.yaml`: datos del negocio, impresora, filamentos y reglas.
- `tools/verificar_qr.py`: escanea los QR de un render y los compara con los links esperados.
- Habilidades del proyecto en `.claude/skills/` (adaptadas de obra/superpowers, MIT): `tienda-3d-etapas`,
  `verificar-antes-de-entregar`, `diagnosticar-impresion`, `cotizar-impresion`.

### La Misión · 9-dic-2026
- 3MF ligeros (`impresion/3mf_ligero/`, `aligerar_3mf.py`) y sin colores guardados (`quitar_colores_3mf.py`):
  la app de Creality del celular no abría los archivos con basematerials. Probado por el dueño (pruebas A–J).
- "ACERCA TU CELULAR": el dueño no quiso la plaquita incrustada (se veía "cortada y pegada"). Elegido: se queda
  la rampa y su frente es una pieza aparte (148 × 15.5 × 2.4 mm, verde, letras blancas en relieve de 1.2 mm), que
  se imprime acostada boca arriba y encaja en 3 pernos Ø4 de la base (`acerca_panel.py`). Boca abajo no se puede
  con letras en relieve (necesitaría soportes).

### Alquimia · 10-dic-2026
- Archivos de impresión: `impresion/3mf_ligero` (celular), `impresion/3mf_pc_colores` (PC, detalle completo con colores; `exportar_3mf.py --colores`).
- Base: "ACERCA TU CELULAR ✦" ya no va escalonada; es una banda aparte rosa bajito con letras blancas en relieve que entra en 3 pernos de la rampa (como La Misión). Script: `clientes/alquimia/acerca_banda.py` → `impresion/banda/`.
