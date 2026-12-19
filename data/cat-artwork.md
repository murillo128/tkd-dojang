# Ilustraciones de la Maestra Gata

La referencia de personaje es [Ap kubi Sogui](../web/images/teachers/cat/pos-05.webp). Para cada una de las otras 73 técnicas se usó el generador de imágenes integrado de ChatGPT con dos referencias. La primera es la postura del Oso en `web/images/techniques/{id}.webp`. La segunda es la imagen aprobada de la Gata. La plantilla usa el nombre de la técnica, un punto, un espacio y el campo `finalPoseEs` de [illustration-manifest.json](illustration-manifest.json) en lugar de `{pose}`.

## Plantilla

Edit reference 1 (the BEAR in a taekwondo position). Replace the bear by the exact adult female anthropomorphic tricolor calico CAT taekwondo teacher of reference 2. Transfer ONLY the identity, outfit, face and body build of the cat from image 2 to image 1. Use 100% the pose, camera and placement of image 1. Do NOT copy the stance or the hand position of reference 2. The bear is a precise anatomical template. Exactly copy all joints, angles, gaze direction, each foot (heels and toes), knees, hips, fists, bent elbows, wrists, thumbs and finger position of the bear; no mirroring. Overlay them in the same relative positions on the canvas so arrow overlays can be added later.

Technique: {pose} Preserve this EXACT technique, including whether the hand is closed or open.

Only one full-length character, entire feet and ears visible with similar padding to image 1. Same high-end 3D feature-film figure, adult, gentle alert expression, bright green eyes with subtle upper lashes, small pink nose, black fur around screen-left eye and ear, ginger on screen-right, white blaze and muzzle, precise whiskers, short orange-furred five-fingered hands and five-toed bare feet as in the cat example.

Natural athletic feminine build and slightly narrower shoulders of the cat, non-sexualized, loose white martial arts uniform with black V neckline and black belt, no visible tail. Sharp, detailed, polished. Clean seamless solid white studio background to edges as in image 2, soft faint grounding shadow. Vertical 2:3 portrait 1024x1536. No text, arrows, lines, symbols, logos, borders, extra figures, or panel layout.

## Revisión

Guarda la ilustración en `web/images/teachers/cat/{id}.webp` con proporción 2:3 y comprueba la postura frente a la del Oso, especialmente los apoyos, las muñecas y la orientación de los dedos. Si la silueta cambia, ajusta las flechas de esa técnica en [cat-arrows.json](cat-arrows.json). Para regenerar los hashes y el catálogo ejecuta `python3 tools/build_illustrations.py` desde la raíz. El modo de depuración guarda las correcciones junto con el identificador de maestro y el hash de la imagen revisada.
