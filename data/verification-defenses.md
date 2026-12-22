# Verificación técnica de las 23 defensas

Revisión: 9 de diciembre de 2026. El nombre y el grado de cada ficha se conservan exactamente del PDF del usuario. `verified-defenses.json` contiene una propuesta original de encuadre y postura final para cada defensa; la elección de las piernas es una aplicación válida e ilustrativa, no una afirmación de que la técnica sólo se pueda ejecutar en esa posición. El propio programa permite al tribunal pedir una posición concreta.

## Fuentes federativas

El anexo ilustrado de [World Taekwondo, Poomsae Competition Rules and Interpretation](https://www.worldtaekwondo.org/wp-content/uploads/2016/10/WTF-Poomsae-Competition-Rules-Interpretation-March-19-2014.pdf#page=61) muestra las defensas baja, alta y media en las páginas 61 a 63. Las páginas 64 a 66 muestran la defensa media exterior, la defensa con un canto de mano y la defensa media con ambas manos abiertas. Los enlaces de las fichas indican la página correspondiente en el PDF.

El [reglamento de poomsae de British Taekwondo](https://www.britishtaekwondo.org.uk/wp-content/uploads/2025/09/BT-Poomsae-Competition-Rules-June-2025.pdf#page=42) recoge la nomenclatura de defensas en la página 42 y las bases de posiciones en las páginas 30 a 35.

## Decisiones que afectan a las imágenes

La posición de todo el cuerpo se especifica antes de los brazos. En ap kubi las rodillas siguen las puntas, el talón de atrás apoya y el tronco acompaña a la pelvis. En tuit kubi se conserva la distribución de peso posterior y la orientación oblicua natural: no se gira sólo el pecho para mirar a la cámara. Bom sogui mantiene el metatarso delantero en el suelo; no debe parecer una patada con la rodilla levantada. En la defensa lateral de chuchum sogui, girar la cabeza hacia el brazo es natural y no equivale a retorcer el tronco sobre las piernas.

Se distinguen expresamente **mano del mismo lado del pie** y **mano contraria** en Momtong / Momtong An y Batagson / Batagson An. Los pares Sonnal–Jansonnal y Goduro–bloqueo simple cambian la mano auxiliar: el apoyo está ante el plexo o bajo el codo según técnica, mientras que la mano de reacción se recoge en la cintura. El JSON prohíbe confundir ambas funciones. Las aperturas medias `def-14` y `def-20` exigen rotación opuesta de los antebrazos; su revisión visual deberá comprobar la cara palmar de ambos puños, no sólo la silueta.

`def-22`, **Jan Sonnal Momtong Maki**, omite la dirección en el listado. En Kumgang se aplica como defensa de canto hacia dentro con giro coordinado del pie. La ficha propone esa interpretación contextual y debe conservar la nota **«Variante hacia dentro de Kumgang»**. No debe convertirse silenciosamente en una definición universal de un nombre que no explicita An o Bakat.

## Flechas y validación pendiente

Cada `motionArrow.paths` incluye `d` SVG normalizado de 0 a 100 y `kind` (`action` o `support`). Son guías iniciales de composición; requieren recolocación después de generar la imagen. Ninguna flecha puede tapar dedos, antebrazo o cara, ni dar una trayectoria contraria a la superficie mostrada. La pose estática debe mostrar el final: los cruces previos y trayectorias no se representarán como brazos adicionales.

Las especificaciones están contrastadas, pero **eso no certifica las imágenes todavía no generadas**. Cada ilustración necesita una revisión posterior de: manos y número de dedos; orientación de palma y dorso; codo y muñeca; relación del brazo activo con el pie delantero; apoyo de ambos pies; rodillas; orientación conjunta de pelvis, tronco y mirada. Los casos con ambigüedad se mantienen etiquetados.

## Generación e inspección de la colección

Se generaron y revisaron las 23 imágenes con el modelo de oso aprobado mediante la herramienta integrada de generación. Cada PNG tiene una copia WebP de 768 × 1152 para la aplicación. Los prompts y las fuentes de los archivos seleccionados están en `data/generation/def-01.json` a `def-23.json`; el resumen de validación está en `data/generation/defenses-review.json`.

Se corrigieron de forma dirigida la trayectoria interior y la mano en Momtong Maki, la protección sobre la frente en Olgul Maki, la base compacta de Bom Sogui en las defensas 11 y 13, la separación de hombros y rotación opuesta de los puños en las defensas 14 y 20, la continuidad antebrazo-muñeca-dedos del bloqueo lateral 16, los puños auxiliares de 17 y 18 y el cierre hacia la línea central de la variante de Kumgang 22. Se revisó especialmente que los puños cerrados mantuvieran la muñeca recta.

Las flechas son una capa vectorial separada, con coordenadas normalizadas 0–100 ajustadas al archivo final. Las trayectorias indican dirección general, no una segunda posición corporal. Se ha comprobado su encuadre sobre todas las imágenes y se han apartado de dedos y caras. Las hojas de revisión son `tmp/defense-research/defense-arrows-1.png` a `defense-arrows-3.png`.
