# Fuentes y alcance de los esquemas

Los 74 nombres, categorías y grados se transcriben del PDF aportado, páginas impresas 10–14. Ese archivo no contiene ilustraciones de las técnicas. Los SVG son dibujos originales elaborados como ayudas de memoria: representan el gesto, la zona y el miembro activo de cada ficha, con un grado de simplificación deliberado. No son láminas oficiales ni una certificación técnica. En defensas y ataques las piernas ilustran un ejemplo; el programa permite al tribunal elegir la posición.

Los esquemas de `technique-details.json` y `web/diagrams.js` incluyen una descripción breve y una transliteración alternativa. Conservan los nombres del programa y distinguen la mano del pie adelantado de la contraria, la forma de la mano, los refuerzos, la superficie de contacto y la altura del movimiento.

## Referencias federativas de las fichas

El campo `referenceUrls` de los archivos `verified-*.json` reúne las fuentes de cada técnica para ambos maestros. Solo se incluyen documentos alojados por federaciones de taekwondo. Cuando hay una fuente específica, la ficha enlaza el primer documento de la lista e indica la página si se conoce. En las demás fichas se puede consultar el programa incluido en la aplicación.

- [World Taekwondo, Poomsae Competition Rules and Interpretation](https://www.worldtaekwondo.org/wp-content/uploads/2016/10/WTF-Poomsae-Competition-Rules-Interpretation-March-19-2014.pdf#page=46). El anexo ilustrado de 2014 muestra posiciones, defensas y ataques.
- [Federación Andaluza de Taekwondo, reglamento de poomsae](https://www.fataekwondo.org/fataekwondoo.org/wp-content/uploads/2026/02/REGLAMENTO-POOMSAE.pdf#page=28). En las páginas 28, 30 y 35–37 se describen los cruces de brazos, las posiciones y los tiempos de varios movimientos.
- [Korea Taekwondo Association, reglas de poomsae de 2025](https://www.koreataekwondo.co.kr/ebook/2025/p_2025.pdf#page=51). Los criterios de Koryo incluyen el golpe de puño martillo.

## Dos nombres que requieren atención

`def-22`, **Jan Sonnal Momtong Maki**, no fija la dirección en el PDF. Se ha evitado dibujar una flecha que la presuponga. La ficha muestra la variante hacia dentro de Kumgang.

`pum-22`, **Kolcho Maki**, conserva la denominación española del PDF sin afirmar una equivalencia coreana moderna no verificada. Se representa un desvío circular fluido con mano abierta como preparación del contraataque.

## Reproducción

Desde la raíz del proyecto, ejecuta `python3 tools/build_diagrams.py` para regenerar los esquemas y después `python3 tools/build_illustrations.py` para regenerar las fichas con sus referencias. El segundo generador comprueba el dominio de cada enlace y rechaza los cambios de fuente en `illustration-overrides.json`.
