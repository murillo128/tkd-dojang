# Verificación técnica de las 23 defensas

Revisión: 9 de diciembre de 2026. El nombre y el grado de cada ficha se conservan exactamente del PDF del usuario. `verified-defenses.json` contiene una propuesta original de encuadre y postura final para cada defensa; la elección de las piernas es una aplicación válida e ilustrativa, no una afirmación de que la técnica sólo se pueda ejecutar en esa posición. El propio programa permite al tribunal pedir una posición concreta.

## Fuentes consultadas

1. **Kukkiwon, Taekwondo Technical Terminology** (2012), pp. 43–52 del PDF: nomenclatura, superficie anatómica, dirección y distinción entre bloqueo interior, exterior, descendente, con apoyo, cruzado y de apertura. Documento primario del Kukkiwon alojado por una escuela: <https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf>.
2. **USA Taekwondo, Poomsae Athletes’ Reference Guide**, Barbara Brand, entrenadora nacional de poomsae, diciembre de 2014, pp. impresas 7–10: bases anatómicas, altura final y disposición de la mano auxiliar. Documento primario de USAT alojado por Poomsae USA: <https://poomsae-usa.com/wp-content/uploads/2015/01/usat-athlete-ref-guide-2014-12-15.pdf>. Se usa para principios técnicos, no para afirmar vigencia del reglamento de competición de 2014.
3. **Federación Española de Taekwondo, Stage de Poomsae / Jueces Calificadores**, copia de KIAP: referencias a Kumgang (p. 17), apoyo y técnicas del séptimo Taegeuk (p. 14), y apoyo de sonnal en el cuarto (p. 11): <https://www.kiap.es/webkiap/taekwondo/documentos/nomenclatura_detallada.pdf>. El servidor rechazó la descarga directa; se pudo leer el contenido indexado de estas páginas en el buscador.
4. **British Taekwondo, Poomsae Competition Rules**, junio de 2025, pp. 29–34 y 42: nomenclatura de defensas y bases de posiciones: <https://www.britishtaekwondo.org.uk/wp-content/uploads/2025/09/BT-Poomsae-Competition-Rules-June-2025.pdf>.
5. **Gimnasio Lee, material docente propio de Maki**, descripciones originales y lámina gráfica. Fuente primaria de enseñanza usada para relacionar los nombres españoles del programa con manos, apoyos y variantes; no se copian sus dibujos: <https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html>. La lámina se inspeccionó visualmente sólo como referencia: <https://www.gimnasiolee.com/images/img_tkd_contenido/tecnicas_maki.png>.
6. **Kukkiwon, descripción oficial de Keumgang**, para contexto del conjunto: <https://www.kukkiwon.or.kr/eng/board/read?boardManagementNo=55&boardNo=1357&menuLevel=3&menuNo=72>.

## Decisiones que afectan a las imágenes

La posición de todo el cuerpo se especifica antes de los brazos. En ap kubi las rodillas siguen las puntas, el talón de atrás apoya y el tronco acompaña a la pelvis. En tuit kubi se conserva la distribución de peso posterior y la orientación oblicua natural: no se gira sólo el pecho para mirar a la cámara. Bom sogui mantiene el metatarso delantero en el suelo; no debe parecer una patada con la rodilla levantada. En la defensa lateral de chuchum sogui, girar la cabeza hacia el brazo es natural y no equivale a retorcer el tronco sobre las piernas.

Se distinguen expresamente **mano del mismo lado del pie** y **mano contraria** en Momtong / Momtong An y Batagson / Batagson An. Los pares Sonnal–Jansonnal y Goduro–bloqueo simple cambian la mano auxiliar: el apoyo está ante el plexo o bajo el codo según técnica, mientras que la mano de reacción se recoge en la cintura. El JSON prohíbe confundir ambas funciones. Las aperturas medias `def-14` y `def-20` exigen rotación opuesta de los antebrazos; su revisión visual deberá comprobar la cara palmar de ambos puños, no sólo la silueta.

`def-22`, **Jan Sonnal Momtong Maki**, omite la dirección en el listado. El material RFET lo sitúa en Kumgang, donde la aplicación corresponde a una defensa de canto hacia dentro con giro coordinado del pie. La ficha propone esa interpretación contextual y debe conservar la nota **«Variante hacia dentro de Kumgang»**. No debe convertirse silenciosamente en una definición universal de un nombre que no explicita An o Bakat.

## Flechas y validación pendiente

Cada `motionArrow.paths` incluye `d` SVG normalizado de 0 a 100 y `kind` (`action` o `support`). Son guías iniciales de composición; requieren recolocación después de generar la imagen. Ninguna flecha puede tapar dedos, antebrazo o cara, ni dar una trayectoria contraria a la superficie mostrada. La pose estática debe mostrar el final: los cruces previos y trayectorias no se representarán como brazos adicionales.

Las especificaciones están contrastadas, pero **eso no certifica las imágenes todavía no generadas**. Cada ilustración necesita una revisión posterior de: manos y número de dedos; orientación de palma y dorso; codo y muñeca; relación del brazo activo con el pie delantero; apoyo de ambos pies; rodillas; orientación conjunta de pelvis, tronco y mirada. Los casos con ambigüedad se mantienen etiquetados.

## Generación e inspección de la colección

Se generaron y revisaron las 23 imágenes con el modelo de oso aprobado mediante la herramienta integrada de generación. Cada PNG tiene una copia WebP de 768 × 1152 para la aplicación. Los prompts y las fuentes de los archivos seleccionados están en `data/generation/def-01.json` a `def-23.json`; el resumen de validación está en `data/generation/defenses-review.json`.

Se corrigieron de forma dirigida la trayectoria interior y la mano en Momtong Maki, la protección sobre la frente en Olgul Maki, la base compacta de Bom Sogui en las defensas 11 y 13, la separación de hombros y rotación opuesta de los puños en las defensas 14 y 20, la continuidad antebrazo-muñeca-dedos del bloqueo lateral 16, los puños auxiliares de 17 y 18 y el cierre hacia la línea central de la variante de Kumgang 22. Se revisó especialmente que los puños cerrados mantuvieran la muñeca recta.

Las flechas son una capa vectorial separada, con coordenadas normalizadas 0–100 ajustadas al archivo final. Las trayectorias indican dirección general, no una segunda posición corporal. Se ha comprobado su encuadre sobre todas las imágenes y se han apartado de dedos y caras. Las hojas de revisión son `tmp/defense-research/defense-arrows-1.png` a `defense-arrows-3.png`.
