# Fuentes y alcance de los esquemas

Los 74 nombres, categorías y grados se transcriben del PDF aportado, páginas impresas 10–14. Ese archivo no contiene ilustraciones de las técnicas. Los SVG son dibujos originales elaborados como ayudas de memoria: representan el gesto, la zona y el miembro activo de cada ficha, con un grado de simplificación deliberado. No son láminas oficiales ni una certificación técnica. En defensas y ataques las piernas ilustran un ejemplo; el programa permite al tribunal elegir la posición.

Cada ficha incluye una descripción breve y un enlace de referencia en `technique-details.json`, que se incorpora a `web/diagrams.js`. Se mantiene el nombre del PDF y se ofrece una transliteración alternativa sin modificar el programa. Las diferencias entre mano del pie adelantado y mano contraria se dibujan expresamente; también se distinguen mano abierta/puño, refuerzo, superficie interior/exterior, altura y combinaciones.

## Fuentes consultadas

- **Kukkiwon, Taekwondo Technical Terminology**, edición inglesa 2011/2012. Documento del Research Institute of Taekwondo, Kukkiwon, alojado por una escuela. [PDF](https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf). Consulta para bases de posiciones, preparaciones, bloqueos combinados y bisagras. La página final del PDF identifica al editor y al instituto.
- **Federación Española de Taekwondo, curso de jueces calificadores / Stage de Poomsae**, copia alojada por KIAP: [Nomenclatura detallada](https://www.kiap.es/webkiap/taekwondo/documentos/nomenclatura_detallada.pdf). Atención con talones juntos y puntas formando una V de 45 grados; Kolcho como técnica fluida preparatoria, sin impacto final; Dangkio Tok Jirugui manteniendo Tuit Kubi. Consulta de la copia indexada.
- **Gimnasio Lee, material docente propio**. Secciones [posiciones](https://www.gimnasiolee.com/taekwondo_html/tecnicas_sogui.html), [defensas](https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html), [ataques](https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html) y [movimientos especiales](https://www.gimnasiolee.com/taekwondo_html/tecnicas_pum.html). Ayuda para relacionar la transliteración española exacta del programa con la terminología coreana y distinguir variantes del mismo nombre. Se resumen hechos técnicos; no se copian sus ilustraciones.
- **RFET, reglamento técnico y curso de jueces**: [presentación 2026](https://www.fataekwondo.org/fataekwondoo.org/wp-content/uploads/2026/02/REGLAMENTO-POOMSAE.pdf). Confirma el cruce previo de brazos en An Palmok Kumgang Momtong Maki de Taebek. La figura representa la posición final, no toda la secuencia temporal.

- **Kukkiwon, Taebaek, presentación oficial**: [página con fotografía de la defensa alta y media](https://www.kukkiwon.or.kr/eng/board/read?boardManagementNo=55&boardNo=1358&menuLevel=3&menuNo=72&page=1&searchCategory=&searchType=&searchWord=). La fotografía confirma Dwit Kubi para An Palmok Kumgang Momtong Maki. No se reproduce esa fotografía en la aplicación.

## Dos nombres que requieren atención

`def-22`, **Jan Sonnal Momtong Maki**, no fija la dirección en el PDF. Se ha evitado dibujar una flecha que la presuponga. La ficha lo explica y remite a la ejecución de la escuela.

`pum-22`, **Kolcho Maki**, conserva la denominación española del PDF sin afirmar una equivalencia coreana moderna no verificada. Se representa un desvío circular fluido con mano abierta como preparación del contraataque.

## Reproducción

Ejecutar `python tools/build_diagrams.py` desde el proyecto vuelve a escribir el JSON de detalles y el módulo JavaScript a partir del generador y de `tools/diagrams-template.js`. No se requieren descargas ni dependencias externas para usar los diagramas. Se han renderizado los 74 SVG y validado como XML; una revisión visual cubrió todos los dibujos.
