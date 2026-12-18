# Verificación de posiciones y ataques

Revisión: 9 de diciembre de 2026. Se conservan las 13 posiciones y 15 ataques del PDF del usuario, sus nombres y grados. Las descripciones y los prompts de `verified-positions-attacks.json` son especificaciones originales para producir y revisar ilustraciones, no reproducciones de láminas oficiales. En ataques se elige una base natural a modo de ejemplo; el programa permite que el tribunal pida otra. Las flechas se incorporan después como vectores: sus coordenadas iniciales deben ajustarse a las manos, pies y articulaciones realmente generados.

## Fuentes principales

- [World Taekwondo, Poomsae Competition Rules and Interpretation, 2014, anexo Scoring Guidelines](https://www.worldtaekwondo.org/wp-content/uploads/2016/10/WTF-Poomsae-Competition-Rules-Interpretation-March-19-2014.pdf): documento oficial descargado y leído; el anexo aporta dibujos de ejecución correcta y errores. Se consultaron las bases y los ataques que tienen ficha. La numeración `#page=` del JSON corresponde a páginas físicas del PDF.
- [Kukkiwon, Taekwondo Technical Terminology, 2012](https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf): documento del instituto de investigación de Kukkiwon alojado por una escuela. Sirve para nombres, superficies, direcciones y distinción entre técnica y postura.
- [Federación de Euskadi, Comisión Técnica, actualización de pumse de abril de 2013](https://studylib.es/doc/5367064/pumses-%E2%80%93-curso-actualizaci%C3%B3n-abril-2013): reproducción del documento federativo, con autores identificados; contrastada especialmente para atención y coherencia de cadera.
- [Gimnasio Lee: posiciones](https://www.gimnasiolee.com/taekwondo_html/tecnicas_sogui.html), [ataques](https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html), [Taegeuk Sam Chang](https://www.gimnasiolee.com/taekwondo_html/pumse3_tkd.html) y [Taegeuk Oh Chang](https://www.gimnasiolee.com/taekwondo_html/pumse5_tkd.html): enseñanza publicada por la propia escuela, útil para la nomenclatura española del programa.
- [Club Harondo, ficha de cinturón rojo](https://www.club-harondo.com/Programas_examen/CINTURON%20ROJO.pdf): permite contrastar la distinción española entre Sonnal Mok y Sonnal An, así como la variante tradicional de Chariot con pies en V.
- [World Taekwondo, Recognized Poomsae Handbook, julio de 2026](https://www.taekwondobond.nl/wp-content/uploads/World-Taekwondo-Recognized-Poomsae-Handbook-version-1.0-July-2026.pdf): fuente reciente alojada por la federación neerlandesa; confirma que dedos, pulgar, apoyos y mirada forman parte de la precisión técnica, sin sustituir el detalle de posturas del anexo ilustrado.

## Decisiones que afectan a las imágenes

**Coherencia anatómica.** Una base natural puede tener cadera parcialmente abierta; no se fuerza siempre el torso a mirar directamente al espectador. La cámara se coloca casi de frente o en tres cuartos suaves para que se vean las articulaciones. Las rodillas siguen los pies; se comprueba que la pelvis esté equilibrada sobre los apoyos. Izquierda y derecha son siempre las del personaje.

**Atención y bases aisladas.** Chariot presenta variantes: el documento vasco usa pies unidos, y Harondo conserva V. La imagen propuesta usa pies unidos, indicando la variante tradicional en la ficha. Moa describe la base y no impone una posición de manos. Para evitar confundir una postura de pies con un movimiento PUM, los brazos se mantienen recogidos en cintura o neutrales.

**Variantes de manos.** Se conserva la distinción española de Sonnal An (mano contraria al pie) y Sonnal Mok (mismo lado), pero se documenta que los nombres coreanos indican dirección y blanco, respectivamente. Pionson Kut Seuo se ilustra con el apoyo inferior de la variante de Taegeuk Sa Jang.

**Ataques de codo.** La ficha WT de Palkup Dollyo muestra el puño del brazo activo recogido hacia el pecho y el otro a cintura; la escuela Lee explica una variante reforzada. Se prioriza la lámina WT para no confundirlo con Piochok Palkup, donde el codo encuentra una palma objetivo. Palkup Yop sí lleva una palma reforzando los nudillos del puño del brazo activo.

**Secuencia y postura final.** Momtong Dubong son dos golpes consecutivos; una sola imagen representa sólo el final del segundo. Se añaden flechas numeradas y se evita dibujar ambos brazos extendidos simultáneamente. Los diagramas de trayectoria no deben convertirse en brazos extra.

## Límites de la verificación

Las fuentes fijan la técnica, pero una generación visual puede incumplir el prompt. Antes de integrar cada recurso hay que revisar manos, orientación de muñecas, codos, dedos, apoyo de pies, rodillas y pelvis. Los campos `confidence` y `ambiguity` documentan las interpretaciones elegidas; no equivalen a una certificación de la imagen ni a una validación de Emilio Azofra.


## Revisión de ilustraciones terminada — 9 de diciembre de 2026

Se generaron y revisaron individualmente 19 imágenes: POS-01, POS-02, POS-04 a POS-13 y ATA-01 a ATA-07. POS-03 y ATA-08 a ATA-15 quedan a cargo del coordinador. Cada técnica tiene PNG original de trabajo, WebP 768 × 1152 para la aplicación y un registro en `data/generation/<id>.json` con el prompt, origen, fuentes y nota de revisión. Se mantuvo una llamada de generación independiente por técnica y no se alteraron posturas mediante edición raster posterior; sólo se cambió tamaño/formato para empaquetar.

Se corrigieron expresamente la mirada de Orun Sogui, el tobillo y flexión de apoyo de Jakdari, la relación mano/pie de Baro Jirugui, la altura de golpes medios y altos, la neutralidad de muñeca del golpe alto, y el encuadre del Pioson Kut Seuo para leer dedos rectos y palma auxiliar hacia abajo. ATA-07 muestra el codo flexionado del backfist y no un puñetazo recto. La revisión de muñecas responde a la indicación explícita del usuario: continuidad entre antebrazo, muñeca y metacarpos.

Las flechas de estos 19 registros se ajustaron a las figuras finales en coordenadas 0–100 y permanecen en una capa SVG separada. Las posiciones estáticas no llevan trayectorias inventadas. En Dubong los dos caminos corresponden a dos momentos consecutivos; la imagen representa únicamente el segundo golpe. Los rótulos de las dos flechas son «1 · primer puño» y «2 · segundo puño».

Límites de lectura: en Jakdari, el contacto exacto del arco interno con la rodilla queda parcialmente oculto por el ángulo de cámara, aunque se leen el pie horizontal, la flexión del apoyo y la dirección coincidente de ambos pies. Las manos en cintura de las posiciones representan una elección didáctica para despejar piernas, no una obligación intrínseca de cada base. La ilustración estilizada se apoya en las referencias citadas; no equivale a una certificación técnica federativa.
