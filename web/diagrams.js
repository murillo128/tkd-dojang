/* TKD 3 Dan — individually configured, original vector memory aids.
   These simplified schemes are not illustrations from the user's PDF. */
(function (global) {
  'use strict';
  const DETAILS = {
  "pos-01": {
    "standardName": "Charyeot-seogi",
    "description": "Atención; brazos junto al cuerpo.",
    "cues": [
      "Talones juntos; puntas en V"
    ],
    "kind": "stance",
    "stance": "attention",
    "sourceUrl": "https://www.kiap.es/webkiap/taekwondo/documentos/nomenclatura_detallada.pdf"
  },
  "pos-02": {
    "standardName": "Moa-seogi",
    "description": "Posición con ambos pies unidos.",
    "cues": [
      "Base cerrada"
    ],
    "kind": "stance",
    "stance": "closed",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_sogui.html"
  },
  "pos-03": {
    "standardName": "Narani-seogi",
    "description": "Posición natural con pies paralelos.",
    "cues": [
      "Anchura cómoda"
    ],
    "kind": "stance",
    "stance": "parallel",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_sogui.html"
  },
  "pos-04": {
    "standardName": "Ap-seogi",
    "description": "Paso corto, como al caminar.",
    "cues": [
      "Tronco erguido"
    ],
    "kind": "stance",
    "stance": "walk",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_sogui.html"
  },
  "pos-05": {
    "standardName": "Ap-gubi",
    "description": "Posición larga; rodilla delantera flexionada.",
    "cues": [
      "Apoyo adelantado"
    ],
    "kind": "stance",
    "stance": "front",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_sogui.html"
  },
  "pos-06": {
    "standardName": "Dwit-gubi",
    "description": "Posición en L con apoyo atrás.",
    "cues": [
      "Rodillas flexionadas"
    ],
    "kind": "stance",
    "stance": "back",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_sogui.html"
  },
  "pos-07": {
    "standardName": "Wen-seogi",
    "description": "Posición lateral hacia la izquierda.",
    "cues": [
      "Pie izquierdo girado"
    ],
    "kind": "stance",
    "stance": "left",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_sogui.html"
  },
  "pos-08": {
    "standardName": "Oreun-seogi",
    "description": "Posición lateral hacia la derecha.",
    "cues": [
      "Pie derecho girado"
    ],
    "kind": "stance",
    "stance": "right",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_sogui.html"
  },
  "pos-09": {
    "standardName": "Dwi-kkoa-seogi",
    "description": "Cruce por detrás del pie de apoyo.",
    "cues": [
      "Rodillas flexionadas"
    ],
    "kind": "stance",
    "stance": "crossBack",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_sogui.html"
  },
  "pos-10": {
    "standardName": "Beom-seogi",
    "description": "Posición de tigre; apoyo principalmente atrás.",
    "cues": [
      "Talón delantero elevado"
    ],
    "kind": "stance",
    "stance": "tiger",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_sogui.html"
  },
  "pos-11": {
    "standardName": "Juchum-seogi",
    "description": "Posición de jinete, amplia y flexionada.",
    "cues": [
      "Pies paralelos"
    ],
    "kind": "stance",
    "stance": "horse",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_sogui.html"
  },
  "pos-12": {
    "standardName": "Ap-kkoa-seogi",
    "description": "Cruce por delante del pie de apoyo.",
    "cues": [
      "Rodillas flexionadas"
    ],
    "kind": "stance",
    "stance": "crossFront",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_sogui.html"
  },
  "pos-13": {
    "standardName": "Hakdari-seogi",
    "description": "Equilibrio sobre una pierna: la grulla.",
    "cues": [
      "Pie junto a rodilla"
    ],
    "kind": "stance",
    "stance": "crane",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_sogui.html"
  },
  "def-01": {
    "standardName": "Arae-makgi",
    "description": "Bloqueo descendente con el antebrazo.",
    "cues": [
      "Zona baja"
    ],
    "kind": "low",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-02": {
    "standardName": "Momtong-makgi",
    "description": "Bloqueo interior con antebrazo.",
    "cues": [
      "Mismo lado que el avance"
    ],
    "kind": "in",
    "relation": "same",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-03": {
    "standardName": "Eolgul-makgi",
    "description": "Antebrazo en protección sobre la cabeza.",
    "cues": [
      "Zona alta"
    ],
    "kind": "high",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-04": {
    "standardName": "Momtong-an-makgi",
    "description": "Bloqueo interior con antebrazo.",
    "cues": [
      "Brazo contrario al avance"
    ],
    "kind": "in",
    "relation": "opposite",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-05": {
    "standardName": "Han-sonnal-momtong-bakkat-makgi",
    "description": "Bloqueo exterior con una mano abierta.",
    "cues": [
      "Canto externo"
    ],
    "kind": "out",
    "hand": "knife",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-06": {
    "standardName": "Sonnal-momtong-makgi",
    "description": "Defensa media con ambas manos abiertas.",
    "cues": [
      "Una mano acompaña"
    ],
    "kind": "out",
    "hand": "knife",
    "support": true,
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-07": {
    "standardName": "Momtong-bakkat-makgi",
    "description": "Antebrazo hacia el exterior a media altura.",
    "cues": [
      "Puño cerrado"
    ],
    "kind": "out",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-08": {
    "standardName": "Eolgul-bakkat-makgi",
    "description": "Antebrazo hacia el exterior a altura alta.",
    "cues": [
      "Protección lateral"
    ],
    "kind": "out",
    "level": "high",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-09": {
    "standardName": "Hecheo-arae-makgi",
    "description": "Apertura simultánea de los dos antebrazos.",
    "cues": [
      "Zona baja"
    ],
    "kind": "doublelow",
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-10": {
    "standardName": "Batangson-momtong-makgi",
    "description": "Bloqueo interior con base de la palma.",
    "cues": [
      "Mismo lado que el avance"
    ],
    "kind": "in",
    "hand": "palm",
    "relation": "same",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-11": {
    "standardName": "Batangson-momtong-an-makgi",
    "description": "Bloqueo interior con base de la palma.",
    "cues": [
      "Brazo contrario al avance"
    ],
    "kind": "in",
    "hand": "palm",
    "relation": "opposite",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-12": {
    "standardName": "Sonnal-arae-makgi",
    "description": "Defensa baja con manos abiertas.",
    "cues": [
      "Una mano acompaña"
    ],
    "kind": "low",
    "hand": "knife",
    "support": true,
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-13": {
    "standardName": "Geodeureo-batangson-momtong-an-makgi",
    "description": "Bloqueo interior con palma y refuerzo.",
    "cues": [
      "Apoyo bajo el codo"
    ],
    "kind": "in",
    "hand": "palm",
    "relation": "opposite",
    "support": true,
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-14": {
    "standardName": "Hecheo-momtong-makgi",
    "description": "Apertura de ambos antebrazos a media altura.",
    "cues": [
      "Superficie exterior"
    ],
    "kind": "doublemid",
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-15": {
    "standardName": "Eotgeoreo-arae-makgi",
    "description": "Antebrazos cruzados en protección baja.",
    "cues": [
      "Forma de X"
    ],
    "kind": "crosslow",
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-16": {
    "standardName": "Han-sonnal-momtong-yeop-makgi",
    "description": "Defensa lateral con una mano abierta.",
    "cues": [
      "Canto externo"
    ],
    "kind": "sideblock",
    "hand": "knife",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-17": {
    "standardName": "Geodeureo-momtong-makgi",
    "description": "Defensa media con un brazo de refuerzo.",
    "cues": [
      "Puños cerrados"
    ],
    "kind": "out",
    "support": true,
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-18": {
    "standardName": "Geodeureo-arae-makgi",
    "description": "Defensa baja con un brazo de refuerzo.",
    "cues": [
      "Puños cerrados"
    ],
    "kind": "low",
    "support": true,
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-19": {
    "standardName": "Han-sonnal-arae-makgi",
    "description": "Bloqueo bajo con una sola mano abierta.",
    "cues": [
      "Otra mano recogida"
    ],
    "kind": "low",
    "hand": "knife",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-20": {
    "standardName": "An-palmok-hecheo-momtong-makgi",
    "description": "Apertura de ambos antebrazos a media altura.",
    "cues": [
      "Superficie interior"
    ],
    "kind": "doublemid",
    "inside": true,
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-21": {
    "standardName": "Batangson-nulleo-makgi",
    "description": "Presión descendente con base de la palma.",
    "cues": [
      "Palma hacia abajo"
    ],
    "kind": "press",
    "hand": "palm",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "def-22": {
    "standardName": "Han-sonnal-momtong-makgi",
    "description": "Defensa media con una sola mano abierta.",
    "cues": [
      "Canto de una mano"
    ],
    "kind": "in",
    "hand": "knife",
    "ambiguous": true,
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_maki.html",
    "diagramNote": "El PDF no indica dirección. El esquema muestra una mano a media altura sin fijar trayectoria; confirma la ejecución usada en tu escuela."
  },
  "def-23": {
    "standardName": "Sonnal-hecheo-arae-makgi",
    "description": "Apertura baja con ambos cantos de mano.",
    "cues": [
      "Manos abiertas"
    ],
    "kind": "doublelow",
    "hand": "knife",
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-01": {
    "standardName": "Momtong-bandae-jireugi",
    "description": "Puñetazo recto dirigido al tronco.",
    "cues": [
      "Mismo lado que el avance"
    ],
    "kind": "punch",
    "relation": "same",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-02": {
    "standardName": "Momtong-baro-jireugi",
    "description": "Puñetazo recto dirigido al tronco.",
    "cues": [
      "Brazo contrario al avance"
    ],
    "kind": "punch",
    "relation": "opposite",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-03": {
    "standardName": "Eolgul-bandae-jireugi",
    "description": "Puñetazo recto a altura de la cara.",
    "cues": [
      "Mismo lado que el avance"
    ],
    "kind": "punch",
    "level": "high",
    "relation": "same",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-04": {
    "standardName": "Momtong-dubeon-jireugi",
    "description": "Dos puñetazos medios, uno tras otro.",
    "cues": [
      "Alternar brazos"
    ],
    "kind": "doublepunch",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-05": {
    "standardName": "Sonnal-an-chigi",
    "description": "Golpe interior con el canto de la mano.",
    "cues": [
      "Arco hacia dentro"
    ],
    "kind": "knifestrike",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-06": {
    "standardName": "Pyeonsonkkeut-sewo-jjireugi",
    "description": "Ataque recto con punta de dedos.",
    "cues": [
      "Mano vertical"
    ],
    "kind": "spear",
    "hand": "spear",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-07": {
    "standardName": "Deung-jumeok-ap-chigi",
    "description": "Golpe frontal con dorso del puño.",
    "cues": [
      "Recorrido ascendente"
    ],
    "kind": "backfist",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-08": {
    "standardName": "Palkkup-dollyeo-chigi",
    "description": "Golpe circular con el codo.",
    "cues": [
      "Brazo flexionado"
    ],
    "kind": "elbowround",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-09": {
    "standardName": "Me-jumeok-naeryeo-yeop-chigi",
    "description": "Puño martillo descendente hacia el lateral.",
    "cues": [
      "Golpea la base del puño"
    ],
    "kind": "hammer",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-10": {
    "standardName": "Du-jeocheo-jireugi",
    "description": "Dos puños atacan simultáneamente boca arriba.",
    "cues": [
      "Ambos brazos"
    ],
    "kind": "doubleup",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-11": {
    "standardName": "Deung-jumeok-bakkat-chigi",
    "description": "Golpe exterior con dorso del puño.",
    "cues": [
      "Arco hacia fuera"
    ],
    "kind": "backfist",
    "out": true,
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-12": {
    "standardName": "Yeop-jireugi",
    "description": "Puñetazo recto hacia el lateral.",
    "cues": [
      "Mirada al golpe"
    ],
    "kind": "sidepunch",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-13": {
    "standardName": "Sonnal-mok-chigi",
    "description": "Golpe de canto dirigido al cuello.",
    "cues": [
      "Mano abierta"
    ],
    "kind": "knifestrike",
    "neck": true,
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-14": {
    "standardName": "Sonnal-bakkat-chigi",
    "description": "Golpe exterior con canto de mano.",
    "cues": [
      "Arco hacia fuera"
    ],
    "kind": "knifestrike",
    "out": true,
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "ata-15": {
    "standardName": "Palkkup-yeop-chigi",
    "description": "Golpe de codo hacia un lado.",
    "cues": [
      "Puño cerca del pecho"
    ],
    "kind": "elbowside",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_gongkiok.html",
    "diagramNote": "Posición de piernas ilustrativa: el tribunal puede pedir una Sogui determinada."
  },
  "pum-01": {
    "standardName": "Gibon-junbi",
    "description": "Preparación básica, puños delante del cinturón.",
    "cues": [
      "Pies paralelos"
    ],
    "kind": "ready",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_pum.html"
  },
  "pum-02": {
    "standardName": "Jebipum-mok-chigi",
    "description": "Defensa alta y golpe de canto simultáneos.",
    "cues": [
      "Forma de golondrina"
    ],
    "kind": "swallow",
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf"
  },
  "pum-03": {
    "standardName": "Momtong-pyojeok-palkkup-chigi",
    "description": "Codo dirigido a la palma que marca.",
    "cues": [
      "Objetivo a media altura"
    ],
    "kind": "elbowtarget",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_pum.html"
  },
  "pum-04": {
    "standardName": "Biteureo-han-sonnal-eolgul-bakkat-makgi",
    "description": "Defensa alta exterior con torsión.",
    "cues": [
      "Una mano abierta"
    ],
    "kind": "twist",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_pum.html"
  },
  "pum-05": {
    "standardName": "Bojumeok-junbi",
    "description": "Preparación con una mano cubriendo el puño.",
    "cues": [
      "Puño envuelto"
    ],
    "kind": "covered",
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf"
  },
  "pum-06": {
    "standardName": "Gawi-makgi",
    "description": "Defensas baja y media simultáneas.",
    "cues": [
      "Forma de tijera"
    ],
    "kind": "scissor",
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf"
  },
  "pum-07": {
    "standardName": "Dangyeo-ollyeo-mureup-chigi",
    "description": "Rodilla ascendente con tracción de manos.",
    "cues": [
      "Tirar y subir"
    ],
    "kind": "knee",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_pum.html"
  },
  "pum-08": {
    "standardName": "Pyojeok-chagi",
    "description": "Patada dirigida a la palma como objetivo.",
    "cues": [
      "Trayectoria interior"
    ],
    "kind": "kicktarget",
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf"
  },
  "pum-09": {
    "standardName": "Oe-santeul-makgi",
    "description": "Defensa alta lateral y baja simultáneas.",
    "cues": [
      "Media montaña"
    ],
    "kind": "halfmountain",
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf"
  },
  "pum-10": {
    "standardName": "Dangyeo-teok-jireugi",
    "description": "Puño ascendente con tracción contraria.",
    "cues": [
      "Altura del mentón"
    ],
    "kind": "uppercutpull",
    "sourceUrl": "https://www.kiap.es/webkiap/taekwondo/documentos/nomenclatura_detallada.pdf"
  },
  "pum-11": {
    "standardName": "Tongmilgi-junbi",
    "description": "Preparación con ambas palmas empujando delante.",
    "cues": [
      "Movimiento controlado"
    ],
    "kind": "logready",
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf"
  },
  "pum-12": {
    "standardName": "Ageumson-kaljaebi",
    "description": "Ataque frontal con mano en arco.",
    "cues": [
      "Arco entre índice y pulgar"
    ],
    "kind": "arc",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_pum.html"
  },
  "pum-13": {
    "standardName": "Mureup-kkeokgi",
    "description": "Acción de palanca sobre una rodilla.",
    "cues": [
      "Manos en oposición"
    ],
    "kind": "kneelock",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_pum.html"
  },
  "pum-14": {
    "standardName": "Pyojeok-jireugi",
    "description": "Puñetazo hacia la palma que marca.",
    "cues": [
      "Objetivo lateral"
    ],
    "kind": "targetpunch",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_pum.html"
  },
  "pum-15": {
    "standardName": "Jageun-doljjeogwi",
    "description": "Preparación compacta de bisagra pequeña.",
    "cues": [
      "Nudillos superiores al frente"
    ],
    "kind": "smallhinge",
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf"
  },
  "pum-16": {
    "standardName": "Dangyeo-arae-pyeonsonkkeut-jeocheo-jjireugi",
    "description": "Ataque bajo de dedos con tracción.",
    "cues": [
      "Palma atacante arriba"
    ],
    "kind": "spearLowPull",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_pum.html"
  },
  "pum-17": {
    "standardName": "Me-jumeok-arae-pyojeok-chigi",
    "description": "Puño martillo hacia la palma baja.",
    "cues": [
      "Objetivo bajo"
    ],
    "kind": "hammertarget",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_pum.html"
  },
  "pum-18": {
    "standardName": "Batangson-teok-chigi",
    "description": "Golpe de base de palma al mentón.",
    "cues": [
      "Trayectoria ascendente"
    ],
    "kind": "palmup",
    "sourceUrl": "https://www.gimnasiolee.com/taekwondo_html/tecnicas_pum.html"
  },
  "pum-19": {
    "standardName": "Geumgang-makgi",
    "description": "Defensa sobre cabeza y defensa baja.",
    "cues": [
      "Brazos simultáneos"
    ],
    "kind": "diamond",
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf"
  },
  "pum-20": {
    "standardName": "Keun-doljjeogwi",
    "description": "Preparación de bisagra grande.",
    "cues": [
      "Nudillos superiores arriba"
    ],
    "kind": "bighinge",
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf"
  },
  "pum-21": {
    "standardName": "Santeul-makgi",
    "description": "Protección alta a ambos lados.",
    "cues": [
      "Forma de montaña"
    ],
    "kind": "mountain",
    "sourceUrl": "https://wientaekwondo.com/wp-content/uploads/2022/07/Technical_Terminology_ENG.pdf"
  },
  "pum-22": {
    "standardName": "Kolcho Maki",
    "description": "Desvío fluido con mano abierta.",
    "cues": [
      "Prepara el contraataque"
    ],
    "kind": "hook",
    "ambiguous": true,
    "sourceUrl": "https://www.kiap.es/webkiap/taekwondo/documentos/nomenclatura_detallada.pdf",
    "diagramNote": "Se conserva «Kolcho» del PDF. Desvío de preparación, sin impacto final."
  },
  "pum-23": {
    "standardName": "An-palmok-geumgang-momtong-makgi",
    "description": "Defensa alta y exterior media simultáneas.",
    "cues": [
      "Antebrazo interior al medio"
    ],
    "kind": "diamondmid",
    "sourceUrl": "https://www.kukkiwon.or.kr/eng/board/read?boardManagementNo=55&boardNo=1358&menuLevel=3&menuNo=72&page=1&searchCategory=&searchType=&searchWord="
  }
};
  const C = {ink:'#101c28', muted:'#9ba6a4', accent:'#cf5133', green:'#377b60', paper:'#f5f2eb', pale:'#e8e5de'};
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const line = (p,c=C.ink,w=10,extra='') => `<polyline points="${p.map(x=>x.join(',')).join(' ')}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${extra}/>`;
  const text = (x,y,s,opt='') => `<text x="${x}" y="${y}" ${opt.includes('fill=') ? '' : 'fill="'+C.ink+'"'} font-family="sans-serif" ${opt.includes('font-size=') ? '' : 'font-size="11"'} ${opt}>${esc(s)}</text>`;
  const dot = (x,y,c=C.accent,r=5) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`;
  function hand(p, prev, kind='fist', active=true, rotation) {
    const [x,y]=p, color=active?C.accent:C.ink;
    const a=rotation==null?Math.atan2(y-prev[1],x-prev[0])*180/Math.PI:rotation;
    if(kind==='fist') return `<g transform="translate(${x} ${y}) rotate(${a})"><rect x="-4" y="-6" width="13" height="12" rx="3" fill="${C.paper}" stroke="${color}" stroke-width="3"/><path d="M3 -4 V3" stroke="${color}" stroke-width="1.5"/></g>`;
    if(kind==='arc') return `<g transform="translate(${x} ${y}) rotate(${a})"><path d="M-3 -5 H13 Q19 -5 16 1 M-3 5 L7 11 L15 8" fill="none" stroke="${color}" stroke-width="4" stroke-linecap="round"/></g>`;
    return `<g transform="translate(${x} ${y}) rotate(${a})"><path d="M-5 -6 L12 -6 Q20 -5 17 0 L12 6 H-5 Z" fill="${C.paper}" stroke="${color}" stroke-width="3"/><path d="M1 -2 H14 M1 2 H14" stroke="${color}" stroke-width="1"/>${kind==='palm'?'<path d="M-4 -5 V5" stroke="'+color+'" stroke-width="5"/>':''}</g>`;
  }
  function arm(p, active=false, kind='fist', rotation) {
    const color=active?C.accent:C.ink;
    return line(p,color,12)+line(p,active?'#fae0d5':C.paper,6)+hand(p[2],p[1],kind,active,rotation);
  }
  function leg(p, active=false, heel=false) {
    return line(p,active?C.green:C.ink,15)+line(p,C.paper,8)+line([p[2],[p[2][0]+(heel?11:15),p[2][1]+(heel?6:0)]],active?C.green:C.ink,8);
  }
  function stanceGeometry(s) {
    let L=[[168,181],[149,228],[139,278]],R=[[192,181],[218,226],[231,278]];
    const g={L,R,heel:false};
    switch(s){
      case 'attention':case 'closed':g.L=[[171,181],[171,229],[172,278]];g.R=[[189,181],[189,229],[188,278]];break;
      case 'parallel':g.L=[[168,181],[159,229],[151,278]];g.R=[[192,181],[201,229],[209,278]];break;
      case 'walk':g.L=[[168,181],[145,225],[124,270]];g.R=[[192,181],[210,231],[224,282]];break;
      case 'front':g.L=[[168,181],[137,228],[107,278]];g.R=[[192,181],[235,223],[236,278]];break;
      case 'back':g.L=[[168,181],[140,226],[147,278]];g.R=[[192,181],[224,229],[261,278]];break;
      case 'left':g.L=[[168,181],[154,229],[135,278]];g.R=[[192,181],[206,229],[215,278]];break;
      case 'right':g.L=[[168,181],[154,229],[145,278]];g.R=[[192,181],[206,229],[225,278]];break;
      case 'crossBack':g.L=[[168,181],[180,227],[210,278]];g.R=[[192,181],[201,227],[172,278]];break;
      case 'crossFront':g.L=[[168,181],[157,227],[193,278]];g.R=[[192,181],[180,227],[151,278]];break;
      case 'tiger':g.L=[[168,181],[165,231],[163,278]];g.R=[[192,181],[195,223],[214,271]];g.heel=true;break;
      case 'horse':g.L=[[168,181],[126,220],[126,278]];g.R=[[192,181],[234,220],[234,278]];break;
      case 'crane':g.L=[[168,181],[157,230],[169,278]];g.R=[[192,181],[226,196],[168,234]];break;
      case 'knee':g.L=[[168,181],[154,228],[155,278]];g.R=[[192,181],[240,154],[235,219]];break;
      case 'kick':g.L=[[168,181],[147,228],[134,278]];g.R=[[192,181],[238,151],[275,109]];break;
    }return g;
  }
  const hipL=[[154,105],[131,156],[155,174]],hipR=[[206,105],[229,156],[206,174]];
  function figure(o={}) {
    const s=stanceGeometry(o.stance||'front');
    let left=o.left||hipL,right=o.right||hipR;
    let out=`<ellipse cx="182" cy="288" rx="91" ry="6" fill="${C.pale}"/>`;
    const legs=()=>leg(s.L,o.leftLeg,s.heel&&false)+leg(s.R,o.rightLeg,s.heel);
    out+=legs();
    out+=`<path d="M154 102 Q180 94 206 102 L198 181 Q180 190 162 181 Z" fill="#fffdf8" stroke="${C.ink}" stroke-width="4" stroke-linejoin="round"/><path d="M165 101 L184 131 L196 104 M180 128 V178" fill="none" stroke="${C.ink}" stroke-width="3"/><path d="M161 175 L199 175 M180 175 L177 195 M183 175 L192 194" stroke="${C.ink}" stroke-width="7"/>`;
    out+=`<path d="M180 94 V101" stroke="${C.ink}" stroke-width="11"/><circle cx="180" cy="72" r="19" fill="#fffdf8" stroke="${C.ink}" stroke-width="4"/><path d="M172 80 Q180 84 187 80" fill="none" stroke="${C.ink}" stroke-width="1.8"/><circle cx="174" cy="70" r="1.8" fill="${C.ink}"/><circle cx="186" cy="70" r="1.8" fill="${C.ink}"/>`;
    out+=arm(left,!!o.leftActive,o.leftHand||'fist',o.leftRotation);
    out+=arm(right,!!o.rightActive,o.rightHand||'fist',o.rightRotation);
    if(o.elbow)out+=`<circle cx="${o.elbow[0]}" cy="${o.elbow[1]}" r="9" fill="none" stroke="${C.accent}" stroke-width="3"/>`;
    return out;
  }
  function footprint(x,y,r=0,active=false) {
    return `<g transform="translate(${x} ${y}) rotate(${r})"><path d="M-7 12 L-8 -8 Q-9 -18 -2 -19 Q8 -18 8 -8 L6 11 Q6 19 0 19 Q-6 19 -7 12Z" fill="${active?C.accent:C.ink}"/><path d="M-3 -9 H3" stroke="${C.paper}" stroke-width="2"/></g>`;
  }
  function footPlan(s,id) {
    let a=[271,202,0],b=[304,202,0];
    switch(s){
      case 'attention':a=[283,202,-22.5];b=[297,202,22.5];break;
      case 'closed':a=[282,202,0];b=[298,202,0];break;
      case 'walk':a=[273,218,-25];b=[299,181,0];break;
      case 'front':a=[273,232,-25];b=[299,185,0];break;
      case 'back':a=[272,232,-90];b=[296,185,0];break;
      case 'left':a=[270,202,-90];b=[306,202,0];break;
      case 'right':a=[270,202,0];b=[306,202,90];break;
      case 'crossBack':a=[291,216,-45];b=[285,188,30];break;
      case 'crossFront':a=[285,184,-45];b=[294,213,30];break;
      case 'tiger':a=[275,218,-25];b=[295,184,0];break;
      case 'horse':a=[260,202,0];b=[318,202,0];break;
      case 'crane':a=[289,209,0];b=null;break;
    }
    let out=`<rect x="243" y="139" width="94" height="118" rx="14" fill="#eeebe4"/>${text(290,155,'PIES','text-anchor="middle" font-size="9" letter-spacing="1"')}`;
    out+=`<path d="M289 174 V161 M285 166 L289 161 L293 166" fill="none" stroke="${C.muted}" stroke-width="2"/>`;
    if(s==='crossBack')out+=footprint(...a)+footprint(...b,true);else out+=footprint(...a)+ (b?footprint(...b,true):'');
    if(s==='tiger')out+=`<circle cx="295" cy="197" r="8" fill="#eeebe4" stroke="${C.accent}" stroke-dasharray="3 3"/>`;
    return out;
  }
  function render(t) {
    const d=DETAILS[t.id]||DETAILS[t];
    if(!d)return '';
    const id='tkd-'+esc(t.id||t), aid=id+'-arrow';
    const arrow = (path,color=C.accent) => `<path d="${path}" fill="none" stroke="${color}" stroke-width="3" stroke-linecap="round" marker-end="url(#${aid})"/>`;
    const target = (x,y) => `<circle cx="${x}" cy="${y}" r="12" fill="none" stroke="${C.green}" stroke-width="1.7" stroke-dasharray="3 3"/><circle cx="${x}" cy="${y}" r="4" fill="none" stroke="${C.green}" stroke-width="1.7"/>`;
    let o={rightActive:true,stance:'front'},extra='',label='';
    const handKind=d.hand||'fist';
    switch(d.kind){
      case 'stance':{
        o={stance:d.stance,rightActive:false,leftActive:false};
        if(d.stance==='attention'){o.left=[[154,105],[151,152],[154,199]];o.right=[[206,105],[209,152],[206,199]];}
        if(d.stance==='crane')o.rightLeg=true;
        let body=figure(o);
        body=`<g transform="translate(-37 0)">${body}</g>`+footPlan(d.stance,id);
        return wrap(body,d,t,id,aid,'Posición · planta de los pies');
      }
      case 'low':o.right=[[206,105],[226,159],[242,217]];o.rightHand=handKind;extra=arrow('M184 126 Q240 145 252 195');label='Bloqueo bajo';if(d.support){o.left=[[154,105],[139,149],[184,157]];o.leftActive=true;o.leftHand=handKind;}break;
      case 'in':o.right=[[206,105],[230,161],[191,126]];o.rightHand=handKind;extra=arrow('M262 112 Q247 92 214 113');label=d.relation==='opposite'?'Brazo contrario al pie adelantado':'Brazo del pie adelantado';o.rightLeg=true;
        if(d.relation==='opposite'){o.left=[[154,105],[147,153],[177,124]];o.leftActive=true;o.leftHand=handKind;o.right=hipR;o.rightActive=false;extra=arrow('M118 109 Q141 86 184 112');}
        if(d.support){o.right=[[206,105],[225,158],[150,164]];o.rightActive=true;}
        if(d.ambiguous){label='Defensa media · mano abierta';o.rightLeg=false;extra='';}
        break;
      case 'high':o.right=[[206,105],[230,62],[169,43]];extra=arrow('M257 124 Q268 58 230 37');label='Protección sobre la cabeza';break;
      case 'out':o.right=[[206,105],[230,161],[252,d.level==='high'?72:113]];o.rightHand=handKind;extra=arrow(d.level==='high'?'M186 61 Q216 34 251 47':'M184 110 Q218 88 250 95');label=d.level==='high'?'Exterior · zona alta':'Exterior · zona media';if(d.support){o.left=[[154,105],[135,149],[183,157]];o.leftHand=handKind;o.leftActive=true;label+=' · con apoyo';}break;
      case 'doublelow':o.left=[[154,105],[137,157],[115,216]];o.right=[[206,105],[223,157],[245,216]];o.leftActive=true;o.leftHand=handKind;o.rightHand=handKind;extra=arrow('M168 151 Q135 165 118 194')+arrow('M192 151 Q225 165 242 194');label='Abrir ambos brazos abajo';break;
      case 'doublemid':o.left=[[154,105],[135,160],[116,113]];o.right=[[206,105],[225,160],[244,113]];o.leftActive=true;extra=arrow('M168 116 Q140 91 116 96')+arrow('M192 116 Q220 91 244 96');label=d.inside?'Contacto: interior de antebrazos':'Contacto: exterior de antebrazos';extra+=line(d.inside?[[121,126],[131,150]]:[[110,127],[122,153]],C.green,4)+line(d.inside?[[239,126],[229,150]]:[[250,127],[238,153]],C.green,4);break;
      case 'crosslow':o.left=[[154,105],[144,169],[204,207]];o.right=[[206,105],[216,169],[156,207]];o.leftActive=true;extra=arrow('M180 214 L180 248');label='Cruce de antebrazos · X';break;
      case 'sideblock':o.stance='horse';o.right=[[206,105],[254,143],[270,98]];o.rightHand=handKind;extra=arrow('M226 81 Q260 61 282 81');label='Protección hacia el lateral';break;
      case 'press':o.right=[[206,105],[232,145],[253,169]];o.rightHand='palm';o.rightRotation=0;extra=arrow('M282 115 V164');label='Presión de palma hacia abajo';break;
      case 'punch':o.right=[[206,105],[246,d.level==='high'?101:126],[291,d.level==='high'?91:140]];o.rightLeg=true;extra=arrow(d.level==='high'?'M239 74 H292':'M239 122 H292');label=d.relation==='opposite'?'Puño contrario al pie adelantado':'Puño del pie adelantado';if(d.relation==='opposite'){o.left=[[154,105],[211,123],[275,140]];o.leftActive=true;o.right=hipR;o.rightActive=false;}extra+=target(309,d.level==='high'?91:140);break;
      case 'doublepunch':o.right=[[206,105],[246,126],[291,140]];extra=arrow('M238 121 H290')+text(272,105,'1 · 2','font-weight="700"')+`<path d="M154 106 L213 121 L276 139" fill="none" stroke="${C.green}" stroke-width="7" stroke-dasharray="7 6" opacity=".55"/>`;label='Dos golpes alternos';break;
      case 'knifestrike':o.right=[[206,105],[243,127],[286,d.neck?95:102]];o.rightHand='knife';extra=arrow('M311 139 Q319 83 283 70');label=d.neck?'Canto de mano · cuello':'Canto de mano · hacia dentro';if(d.out){o.right=[[206,105],[230,137],[280,107]];extra=arrow('M220 75 Q263 56 293 89');label='Canto de mano · hacia fuera';}break;
      case 'spear':o.right=[[206,105],[241,132],[278,142]];o.rightHand='spear';o.left=[[154,105],[171,161],[234,151]];o.leftHand='palm';o.leftActive=true;extra=arrow('M243 113 H297')+target(305,141);label='Puntas de dedos · mano vertical';break;
      case 'backfist':o.right=d.out?[[206,105],[226,145],[276,111]]:[[206,105],[240,148],[251,91]];extra=arrow(d.out?'M205 89 Q250 59 282 82':'M275 159 Q294 117 276 82');label=d.out?'Dorso del puño · exterior':'Dorso del puño · frontal';break;
      case 'elbowround':o.right=[[206,105],[267,130],[212,142]];o.elbow=[267,130];extra=arrow('M231 80 Q285 72 293 121');label='El codo recorre un arco';break;
      case 'hammer':o.right=[[206,105],[240,116],[276,108]];extra=arrow('M275 46 Q309 65 298 100');label='Base del puño · descenso lateral';break;
      case 'doubleup':o.left=[[154,105],[129,164],[144,134]];o.right=[[206,105],[231,164],[216,134]];o.leftActive=true;o.leftRotation=-90;o.rightRotation=-90;extra=arrow('M104 180 Q98 144 116 125')+arrow('M256 180 Q262 144 244 125');label='Dos puños · palmas arriba';break;
      case 'sidepunch':o.stance='horse';o.right=[[206,105],[251,115],[302,119]];extra=arrow('M242 91 H307')+target(326,119);label='Ataque lateral';break;
      case 'elbowside':o.stance='horse';o.right=[[206,105],[267,116],[211,136]];o.elbow=[267,116];extra=arrow('M241 88 H286');label='Codo hacia el lateral';break;
      case 'ready':o.stance='parallel';o.left=[[154,105],[142,159],[163,189]];o.right=[[206,105],[218,159],[197,189]];o.leftActive=true;extra=arrow('M125 131 Q110 170 133 194')+arrow('M235 131 Q250 170 227 194');label='Puños frente al cinturón';break;
      case 'swallow':o.left=[[154,105],[128,61],[189,41]];o.right=[[206,105],[244,129],[286,96]];o.leftHand='knife';o.rightHand='knife';o.leftActive=true;extra=arrow('M103 106 Q91 55 126 36')+arrow('M309 133 Q324 88 299 69');label='Una defensa + un ataque';break;
      case 'elbowtarget':o.right=[[206,105],[259,139],[207,150]];o.left=[[154,105],[178,173],[261,148]];o.leftHand='palm';o.leftRotation=-90;o.leftActive=true;o.elbow=[259,139];extra=target(260,139)+arrow('M220 80 Q272 80 281 117');label='Codo contra la palma';break;
      case 'twist':o.right=[[206,105],[235,127],[260,74]];o.rightHand='knife';extra=arrow('M168 153 Q222 127 261 54')+arrow('M145 192 Q181 211 215 190');label='Defensa alta con torsión';break;
      case 'covered':o.stance='closed';o.left=[[154,105],[139,146],[185,117]];o.right=[[206,105],[221,146],[178,115]];o.leftActive=true;o.leftHand='palm';o.leftRotation=-20;extra=`<ellipse cx="181" cy="115" rx="16" ry="12" fill="none" stroke="${C.green}" stroke-width="2"/>`;label='Mano izquierda cubre puño derecho';break;
      case 'scissor':o.left=[[154,105],[138,159],[116,213]];o.right=[[206,105],[233,160],[251,114]];o.leftActive=true;extra=arrow('M165 130 Q131 154 116 191')+arrow('M197 117 Q228 88 253 95');label='Baja + media · a la vez';break;
      case 'knee':o.stance='knee';o.left=[[154,105],[169,145],[219,164]];o.right=[[206,105],[226,130],[249,160]];o.leftActive=true;o.rightLeg=true;extra=arrow('M274 219 Q294 181 267 154')+arrow('M256 104 L255 138');label='Rodilla sube · manos tiran';break;
      case 'kicktarget':o.stance='kick';o.left=[[154,105],[215,88],[278,101]];o.leftHand='palm';o.leftActive=true;o.right=hipR;o.rightActive=false;o.rightLeg=true;extra=target(282,105)+arrow('M302 229 Q337 146 306 109');label='Pie hacia la palma objetivo';break;
      case 'halfmountain':o.stance='horse';o.left=[[154,105],[112,115],[111,62]];o.right=[[206,105],[235,164],[258,218]];o.leftActive=true;extra=arrow('M139 53 Q109 33 91 55')+arrow('M227 153 Q260 163 275 199');label='Alta lateral + baja';break;
      case 'uppercutpull':o.stance='back';o.right=[[206,105],[237,155],[252,103]];o.left=[[154,105],[150,160],[206,110]];o.leftActive=true;extra=arrow('M279 162 Q298 130 282 95')+arrow('M233 88 L210 95',C.green);label='Puño sube · otra mano tira';break;
      case 'logready':o.stance='parallel';o.left=[[154,105],[129,139],[152,83]];o.right=[[206,105],[231,139],[208,83]];o.leftHand='palm';o.rightHand='palm';o.leftRotation=-90;o.rightRotation=-90;o.leftActive=true;extra=arrow('M106 116 L106 84')+arrow('M254 116 L254 84');label='Ambas palmas empujan al frente';break;
      case 'arc':o.right=[[206,105],[244,115],[282,100]];o.rightHand='arc';extra=arrow('M239 76 H295')+target(312,103);label='Mano en arco';break;
      case 'kneelock':o.right=[[206,105],[234,144],[267,166]];o.rightHand='arc';o.left=[[154,105],[184,191],[237,179]];o.leftHand='palm';o.leftActive=true;extra=arrow('M288 129 L280 153')+arrow('M237 211 L237 192',C.green)+`<path d="M290 178 L261 178 L238 163" fill="none" stroke="${C.muted}" stroke-width="8" stroke-linecap="round" stroke-dasharray="5 5"/>`;label='Palanca · acciones opuestas';break;
      case 'targetpunch':o.stance='horse';o.right=[[206,105],[245,134],[282,142]];o.left=[[154,105],[180,165],[291,149]];o.leftHand='palm';o.leftRotation=-90;o.leftActive=true;extra=target(287,140)+arrow('M236 111 H282');label='Puño a la mano objetivo';break;
      case 'smallhinge':o.left=[[154,105],[133,162],[151,184]];o.right=[[206,105],[221,160],[151,170]];o.leftActive=true;o.rightRotation=-90;extra=arrow('M239 184 Q224 207 190 200');label='Bisagra pequeña · manos bajas';break;
      case 'spearLowPull':o.right=[[206,105],[232,165],[266,210]];o.rightHand='spear';o.rightRotation=35;o.left=[[154,105],[148,159],[207,110]];o.leftActive=true;extra=arrow('M261 155 L284 195')+arrow('M235 93 L212 99',C.green);label='Dedos abajo · tracción contraria';break;
      case 'hammertarget':o.stance='parallel';o.right=[[206,105],[219,172],[184,215]];o.left=[[154,105],[134,185],[186,226]];o.leftHand='palm';o.leftRotation=0;o.leftActive=true;extra=target(185,221)+arrow('M242 173 Q244 205 216 218');label='Puño martillo a la palma baja';break;
      case 'palmup':o.right=[[206,105],[235,153],[257,102]];o.rightHand='palm';o.rightRotation=-85;extra=arrow('M283 165 Q305 128 290 96');label='Talón de palma hacia arriba';break;
      case 'diamond':o.stance='crane';o.left=[[154,105],[127,61],[191,41]];o.right=[[206,105],[231,158],[257,214]];o.leftActive=true;extra=arrow('M100 104 Q89 57 124 35')+arrow('M235 153 Q266 167 274 198');label='Sobre cabeza + abajo';break;
      case 'bighinge':o.stance='horse';o.left=[[154,105],[133,162],[151,181]];o.right=[[206,105],[222,132],[151,137]];o.leftActive=true;o.rightRotation=180;extra=arrow('M239 149 Q263 176 233 196');label='Bisagra grande · brazo horizontal';break;
      case 'mountain':o.stance='horse';o.left=[[154,105],[110,114],[109,61]];o.right=[[206,105],[250,114],[251,61]];o.leftActive=true;extra=arrow('M142 49 Q112 25 86 45')+arrow('M218 49 Q248 25 274 45');label='Dos antebrazos altos · montaña';break;
      case 'hook':o.right=[[206,105],[231,149],[270,147]];o.rightHand='palm';o.rightRotation=12;extra=arrow('M267 94 C309 89 313 151 281 171');label='Desvío circular fluido';break;
      case 'diamondmid':o.stance='back';o.left=[[154,105],[127,61],[191,41]];o.right=[[206,105],[235,159],[253,113]];o.leftActive=true;extra=arrow('M100 105 Q90 57 124 35')+arrow('M199 110 Q229 85 255 93');label='Sobre cabeza + exterior medio';break;
    }
    return wrap(figure(o)+extra,d,t,id,aid,label);
  }
  function wrap(body,d,t,id,aid,label){
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 320" width="360" height="320" role="img" aria-labelledby="${id}-title ${id}-desc" style="display:block;width:100%;height:auto;max-height:100%"><title id="${id}-title">Esquema de repaso: ${esc(t.name||t)}</title><desc id="${id}-desc">${esc(d.description+' '+d.cues.join('. '))}</desc><defs><marker id="${aid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" fill="${C.accent}"/></marker></defs><rect width="360" height="320" rx="24" fill="${C.paper}"/>${body}${text(180,311,label,'text-anchor="middle" fill="#65716d" font-size="10"')}</svg>`;
  }
  global.TKD_DIAGRAMS = {render,details:DETAILS,getDetails:t=>DETAILS[typeof t==='string'?t:t.id]};
})(typeof window !== 'undefined' ? window : globalThis);
