# Toeva & More — tótem (EN PAUSA desde 2026-12-08)

Etapa 1 (concepto), sin aprobar todavía. Último boceto: `boceto.png`.

Decidido:
- Sin muñeca ni logo dibujado: solo letras TOEVA (negro, corazón rosa en la O) + AND MORE (morado).
- Corona de 5 owalitas chiquitos donde iba la cabeza; brillos de 4 puntas "volando" alrededor.
- Termos a los lados con las siluetas de línea del Stanley (izq.) y el Owala (der.), con nombre de ejemplo.
- Texto: TERMOS PERSONALIZADOS · ¡con tu nombre! · sin plumones.
- Solo filamentos del taller (se quitó el lila).
- Botones NFC: Instagram, Tienda en línea, WhatsApp.

Pendiente al retomar:
- Aprobación del boceto.
- Número de WhatsApp.
- En 3D, pegar los brillos de afuera al panel o a los termos con puentecitos (como las hojas de La Misión).


## Etapa: modelo 3D v1 (estilo Alquimia) — RECHAZADO (2026-12-09)
- Render en render/frente.png y render/tres_cuartos.png (script construir_toeva.py).
- Opinión del dueño: "se ve chilaquil": demasiados colores, la corona de owalitas no combina, se parece demasiado a Alquimia.
- Lo que quiere: base **beige**, pocos colores, que se reconozca a Toeva & More a la primera. Se quedan base + 3 botones NFC + 2 QR.
- Siguiente paso: investigar la marca con Claude Code + Chrome (prompt en PROMPT_investigacion_chrome.md) y con eso proponer un concepto nuevo.

## Etapa: investigación de marca + bocetos v2 (2026-12-09)
- Reporte de la sesión con Chrome: referencias/identidad_marca_chrome.md. Lo más suyo es la mascota chibi (fleco negro, pasador de corazón), el estilo sticker con contorno negro, el fondo greige y el rosa empolvado.
- No se pudo abrir toeva-rewards.pages.dev: la red de la sesión lo bloquea.
- Concepto elegido por el reporte: "Termo Toeva", una botella tipo free sip estilo sticker sobre la base NFC. Colores: beige + negro + rosa bajito (QR en blanco). Fuente TOEVA: Lilita One (vendor/fonts, OFL).
- boceto_v2.png: **A1** con la mascota asomándose y **A2** sin mascota (corazón "&" colgando del asa + 2 destellos). Pendiente: que el dueño elija (ojo: en la v1 había pedido quitar la muñeca).

## Etapa: bocetos v2 RECHAZADOS → v3 estilo expositor plano (Xaro) (2026-12-09)
- Bocetos v2 (botella caricatura): "quedó culerísimo".
- Referencia del dueño: xaro.com.mx (expositores NFC). Sus reglas: una placa delgada y plana parada en una base delgada; silueta recortada (arco, cuadro o la forma del producto: costal de café, botella, zapato) en el mismo plano; 2–3 colores con mucho contraste; logo arriba + columna ícono/QR; "Acerca tu celular" en la base; sin relieves de colores.
- v3 (construir_toeva_v3.py → totem_v3/, render_v3/): arco beige + vaso (izq., en espejo) y botella (der.) recortados en el mismo plano con su dibujo en línea negra y tapas rosa; TOEVA/AND MORE/· thermos · markers ·; WhatsApp e Instagram con su QR de 38 mm; base delgada de 8 mm con 3 botones NFC rosa (WhatsApp, Tienda, Instagram). Colores: beige, negro, rosa bajito.
- v3 RECHAZADA: "muy básico, como hecho con cartón". El dueño va a generar imágenes con IA para escoger un diseño (prompt en PROMPT_imagen_ia.md) y me lo manda como referencia.
- Aprendizaje: necesita profundidad (capas encimadas de distinto grosor, biseles, sombra entre capas). Una placa plana con dibujo de línea se ve pobre.
