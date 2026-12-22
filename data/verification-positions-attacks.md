# Verificación de posiciones y ataques

Revisión: 9 de diciembre de 2026. Se conservan las 13 posiciones y 15 ataques del PDF del usuario, sus nombres y grados. Las descripciones y los prompts de `verified-positions-attacks.json` son especificaciones originales para producir y revisar ilustraciones, no reproducciones de láminas oficiales. En ataques se elige una base natural a modo de ejemplo; el programa permite que el tribunal pida otra. Las flechas se incorporan después como vectores: sus coordenadas iniciales deben ajustarse a las manos, pies y articulaciones realmente generados.

## Fuentes federativas

El anexo ilustrado de [World Taekwondo, Poomsae Competition Rules and Interpretation](https://www.worldtaekwondo.org/wp-content/uploads/2016/10/WTF-Poomsae-Competition-Rules-Interpretation-March-19-2014.pdf#page=46) incluye dibujos de ejecución y errores frecuentes para las posiciones de las páginas 48 a 59 y los ataques de las páginas 68 a 76. Los números de página de los enlaces corresponden al PDF completo.

El [manual de poomsae de World Taekwondo](https://www.taekwondobond.nl/wp-content/uploads/World-Taekwondo-Recognized-Poomsae-Handbook-version-1.0-July-2026.pdf), alojado por la federación neerlandesa, trata la posición de los dedos, el pulgar, los apoyos y la mirada.

## Decisiones que afectan a las imágenes

**Coherencia anatómica.** Una base natural puede tener cadera parcialmente abierta; no se fuerza siempre el torso a mirar directamente al espectador. La cámara se coloca casi de frente o en tres cuartos suaves para que se vean las articulaciones. Las rodillas siguen los pies; se comprueba que la pelvis esté equilibrada sobre los apoyos. Izquierda y derecha son siempre las del personaje.

**Atención y bases aisladas.** Chariot admite variantes con los pies juntos o con las puntas en V. La imagen propuesta usa pies unidos, indicando la variante tradicional en la ficha. Moa describe la base y no impone una posición de manos. Para evitar confundir una postura de pies con un movimiento PUM, los brazos se mantienen recogidos en cintura o neutrales.

**Variantes de manos.** Se conserva la distinción española de Sonnal An (mano contraria al pie) y Sonnal Mok (mismo lado), pero se documenta que los nombres coreanos indican dirección y blanco, respectivamente. Pionson Kut Seuo se ilustra con el apoyo inferior de la variante de Taegeuk Sa Jang.

**Ataques de codo.** En la variante reforzada de Palkup Dollyo la palma se apoya en los nudillos del puño del brazo activo. En Piochok Palkup, en cambio, el codo encuentra una palma objetivo. Palkup Yop lleva una palma reforzando los nudillos del puño del brazo activo.

**Secuencia y postura final.** Momtong Dubong son dos golpes consecutivos; una sola imagen representa sólo el final del segundo. Se añaden flechas numeradas y se evita dibujar ambos brazos extendidos simultáneamente. Los diagramas de trayectoria no deben convertirse en brazos extra.

## Límites de la verificación

Las fuentes fijan la técnica, pero una generación visual puede incumplir el prompt. Antes de integrar cada recurso hay que revisar manos, orientación de muñecas, codos, dedos, apoyo de pies, rodillas y pelvis. Los campos `confidence` y `ambiguity` documentan las interpretaciones elegidas; no equivalen a una certificación de la imagen.


## Revisión de ilustraciones terminada — 9 de diciembre de 2026

Se generaron y revisaron individualmente 19 imágenes: POS-01, POS-02, POS-04 a POS-13 y ATA-01 a ATA-07. POS-03 y ATA-08 a ATA-15 quedan a cargo del coordinador. Cada técnica tiene PNG original de trabajo, WebP 768 × 1152 para la aplicación y un registro en `data/generation/<id>.json` con el prompt, origen, fuentes y nota de revisión. Se mantuvo una llamada de generación independiente por técnica y no se alteraron posturas mediante edición raster posterior; sólo se cambió tamaño/formato para empaquetar.

Se corrigieron expresamente la mirada de Orun Sogui, el tobillo y flexión de apoyo de Jakdari, la relación mano/pie de Baro Jirugui, la altura de golpes medios y altos, la neutralidad de muñeca del golpe alto, y el encuadre del Pioson Kut Seuo para leer dedos rectos y palma auxiliar hacia abajo. ATA-07 muestra el codo flexionado del backfist y no un puñetazo recto. La revisión de muñecas responde a la indicación explícita del usuario: continuidad entre antebrazo, muñeca y metacarpos.

Las flechas de estos 19 registros se ajustaron a las figuras finales en coordenadas 0–100 y permanecen en una capa SVG separada. Las posiciones estáticas no llevan trayectorias inventadas. En Dubong los dos caminos corresponden a dos momentos consecutivos; la imagen representa únicamente el segundo golpe. Los rótulos de las dos flechas son «1 · primer puño» y «2 · segundo puño».

Límites de lectura: en Jakdari, el contacto exacto del arco interno con la rodilla queda parcialmente oculto por el ángulo de cámara, aunque se leen el pie horizontal, la flexión del apoyo y la dirección coincidente de ambos pies. Las manos en cintura de las posiciones representan una elección didáctica para despejar piernas, no una obligación intrínseca de cada base. La ilustración estilizada se apoya en las referencias citadas; no equivale a una certificación técnica federativa.
