# <img src="web/icon.svg" width="38" height="38" alt=""> Dojang

Aplicación Android para practicar **74 técnicas de taekwondo hasta tercer dan**. Funciona sin conexión, sin cuentas y sin permisos de Android. El progreso y las correcciones se guardan en el dispositivo.

Descarga el APK de la [última versión de Dojang](https://github.com/murillo128/tkd-dojang/releases/latest). Si ya tienes la aplicación, elige **Actualizar** para conservar tus datos.

La edición de Google Play usa `com.murillo.dojang`. El APK de GitHub conserva `es.sergio.dojang3dan` para actualizar las instalaciones anteriores. Android las trata como aplicaciones independientes, cada una con su propio progreso.

La [ficha de Google Play en español](google-play/README.md) incluye las descripciones, el icono, la imagen destacada y las capturas para móviles, plegables y tabletas. La [guía de Android](android/README.md#android-app-bundle-para-google-play) explica cómo generar el AAB firmado.

| Grupo | 1.er dan | Hasta 2.º dan | Hasta 3.er dan |
| --- | ---: | ---: | ---: |
| Posiciones | 11 | 12 | 13 |
| Defensas | 18 | 21 | 23 |
| Ataques | 12 | 15 | 15 |
| Movimientos PUM | 10 | 17 | 23 |
| **Total** | **51** | **65** | **74** |

## Practicar

Elige al **Maestro Gomi** o a la **Maestra Nabi** al entrar por primera vez. Ambos muestran las 74 técnicas. La elección se guarda en el dispositivo y se cambia desde **Ajustes → Tu elección → Cambiar**. El progreso, los ajustes y la sesión en curso se conservan al cambiar de maestro.

Elige el grado máximo y uno o varios grupos. Cada práctica recorre las técnicas elegidas en orden aleatorio y sin repeticiones. Toca la pantalla para ver la postura o espera cinco segundos. En **Ajustes → Tiempo para pensar** puedes cambiar la espera a un valor entre 1 y 60 segundos o elegir **Al tocar**. Una sesión guardada conserva su duración original.

Usa **La sé** o **Repasar** para valorar cada respuesta. El catálogo permite buscar por nombre, ampliar la ilustración, activar las flechas y consultar el programa. Las ilustraciones generadas son ayudas de estudio. Puedes revisar las 74 fichas en orden desde **Ajustes → Modo depuración**, anotar correcciones y copiar el resultado en JSON.

Las correcciones, los borradores y la posición en la revisión se guardan por separado para cada maestro. Gomi conserva el identificador `bear` y Nabi conserva `cat`. Las revisiones previas al selector se mantienen con Gomi. El JSON contiene `teacherId` y `teacherName` tanto en la cabecera como en cada técnica, junto al hash de la ilustración revisada.

Las 148 ilustraciones se muestran sobre un fondo blanco uniforme. En práctica y depuración, el recuadro conserva la misma altura al cambiar de técnica y se adapta al girar el dispositivo. La ilustración completa y sus flechas mantienen las proporciones originales.

## Privacidad y referencias

La [Política de privacidad de Dojang](PRIVACIDAD.md) también se puede leer sin conexión. Está disponible desde el candado de la primera pantalla, desde **Ajustes → Política de privacidad** y desde la información del programa. La aplicación guarda el progreso y las revisiones en el dispositivo. Al completar una revisión o pulsar «Copiar JSON», intenta copiar el informe al portapapeles de Android. No lee el portapapeles ni envía el informe.

Las fichas conservan el acceso local al programa de examen. Los enlaces técnicos externos se limitan a publicaciones en dominios federativos verificados y se abren en el navegador cuando los pulsas. Las fichas sin una referencia federativa concreta omiten el enlace externo.

## Compilar

En Linux x86-64, con Python 3.10 o posterior y JDK 17, ejecuta desde la raíz del proyecto

```bash
python3 android/build.py
```

El script obtiene las herramientas necesarias durante la primera compilación y comprueba sus hashes. Genera y verifica `dist/Dojang-3-Dan.apk`, compatible desde Android 7.0. El [directorio Android](android/README.md) documenta la compilación, la firma y las comprobaciones de una actualización.

**Firma local.** Al compilar por primera vez sin credenciales, el script genera una clave en `android/signing/`. Guárdala en privado junto con su contraseña. Para actualizar una instalación existente, utiliza la clave con la que se firmó esa instalación. Una clave nueva solo sirve para una instalación independiente.

## Desarrollo y pruebas

El código de la interfaz y los recursos que se empaquetan están en `web/`. Puedes probarlos en el navegador con `python3 -m http.server 8000 --bind 127.0.0.1 --directory web` y abrir [localhost:8000](http://localhost:8000/). El contenedor nativo está en `android/src/`.

El catálogo, las descripciones y la correspondencia entre fichas e imágenes se mantienen en `data/`. Las cinco páginas de consulta y las 148 ilustraciones WebP están en `web/images/`. En `techniques/` están las de Gomi y en `teachers/cat/` las de Nabi. Cada nombre de archivo corresponde al identificador de una técnica. El catálogo de Nabi en `web/teacher-cat.js` contiene rutas y hashes propios. Ambas colecciones comparten el texto de cada ficha y las flechas, salvo los ajustes de trayectoria de `data/cat-arrows.json` cuando se incluyen. Si cambias una ilustración, una flecha o una descripción, ejecuta `python3 tools/build_illustrations.py` para regenerar el manifiesto y los datos de la interfaz. El PDF original es opcional y solo se usa al regenerar las páginas de consulta con `tools/prepare_content.py` y PyMuPDF.

La [guía de ilustraciones de Nabi](data/cat-artwork.md) recoge las referencias y la plantilla para futuras correcciones. En práctica, depuración, ficha y ampliación, el visor muestra la imagen original mientras prepara el fondo blanco en un lienzo. Si la preparación falla, la imagen sigue visible. Las flechas se dibujan en una capa SVG independiente. Así se conservan los WebP originales y las referencias de las revisiones que ya están guardadas.

Para ejecutar las pruebas de la interfaz en Chromium, usa un entorno virtual con Python, Playwright y Pillow.

```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install playwright pillow
python3 -m playwright install chromium
python3 tools/test_home.py
python3 tools/test_app.py
python3 tools/test_debug_review.py
python3 tools/test_teachers.py
python3 tools/test_privacy.py
python3 tools/test_visibility.py
python3 tools/test_frames.py --teacher bear
python3 tools/test_frames.py --teacher cat
```

También puedes indicar un Chromium ya instalado con `TKD_TEST_BROWSER`. Las pruebas cubren la navegación táctil, los tiempos de revelado, el progreso, el catálogo, el cambio de maestro y la revisión ordenada de cada colección. Usan datos sintéticos de `tools/fixtures/` para probar la recuperación de una revisión anterior. Los informes locales se escriben en `qa/`. El teclado y el portapapeles de Android se simulan en estas pruebas.

`test_frames.py` compara las dimensiones de las 74 fichas en nueve tamaños de pantalla, tanto en práctica como en depuración. A 393 × 800 píxeles también comprueba en las capturas que la figura sea visible y que el fondo sea blanco a ambos lados de los límites de la ilustración. Para medir el fondo se ocultan las flechas, que pueden llegar hasta el borde.
