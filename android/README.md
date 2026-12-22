# Contenedor Android

**Dojang** 1.4.6 (código 19) usa `com.murillo.dojang` en Google Play y
`es.sergio.dojang3dan` en el APK de instalación directa. Cada edición tiene su propio
almacenamiento y solo actualiza instalaciones del mismo paquete con firma compatible.
Compatible desde Android 7.0 (API 24), con SDK de destino 36. No pide ningún permiso,
no necesita Internet y no contiene bibliotecas de seguimiento. El WebView del sistema
presenta los archivos incluidos en `../web/` bajo un origen HTTPS local, interceptado
por la propia actividad. Las imágenes y el progreso guardado permanecen en el dispositivo.

El icono presenta un cinturón negro con tres franjas doradas sobre azul grisáceo
pálido y un *taegeuk* parcial en la esquina inferior derecha. Android 7 usa iconos
vectoriales, Android 8 y posteriores admiten iconos adaptativos y Android 13 añade
una capa monocroma para los iconos temáticos.

Las cabeceras de inicio y del selector de maestros muestran el cinturón con
contorno blanco sobre fondo transparente. El grado se elige en la pantalla de
práctica. Tras editar [web/icon.svg](../web/icon.svg), ejecuta
`python3 tools/build_icons.py` desde la raíz para regenerar los vectores de
Android y [web/brand.svg](../web/brand.svg). Usa `python3 tools/build_icons.py --check`
para comprobarlos sin escribir cambios.

El Maestro Gomi y la Maestra Nabi muestran las mismas 74 técnicas, con una ilustración
propia de cada personaje para cada postura. Puedes cambiar de maestro en Ajustes.
Los identificadores `bear` y `cat` se conservan para mantener la selección y las
revisiones independientes al actualizar. Cada informe de depuración incluye
el nombre y el identificador del maestro.

## Compilar

Desde la raíz del proyecto, en Linux x86-64 con Python 3.10+ y Java 17+, ejecuta

```bash
python3 android/build.py
```

La primera compilación descarga Android Build Tools 35.0.0, la plataforma Android 36
y el compilador Java Eclipse ECJ 3.40.0 desde sus repositorios originales y comprueba
los SHA-256 fijados en el script. Las siguientes reutilizan esas herramientas.
Se puede elegir su directorio mediante `TKD_ANDROID_TOOLCHAIN`.
No se necesita Gradle, Android Studio ni un servicio de compilación externo.
El APK firmado aparece en `dist/Dojang-3-Dan.apk` y se comprueba con `apksigner`
y `zipalign`. El APK publicado en la etiqueta v1.4.6 corresponde a la compilación 18.
`dist/apk-verification.json` recoge la firma, el manifiesto y su hash.

Antes de compilar, el script comprueba que las 74 técnicas tengan imagen para
ambos maestros y que los archivos coincidan con los hashes SHA-256 registrados.
Los datos de Gomi están en `data/illustration-manifest.json`. Nabi utiliza
`web/teacher-cat.js` y las imágenes de `web/images/teachers/cat/`. Cada entrada
de Nabi puede definir sus propias flechas mediante `arrows`. Cuando este
campo se omite, el visor utiliza las flechas de la ficha original.

El repositorio excluye las credenciales de firma. Antes de compilar una
actualización compatible, restaura `android/signing/` del proyecto privado. Si la
carpeta falta, la compilación genera una firma distinta. Conserva la clave y la
contraseña en privado.

## Android App Bundle para Google Play

Usa el JDK 17 y las credenciales de firma del proyecto. Después de compilar el APK con
`python3 android/build.py`, ejecuta desde la raíz del proyecto

```bash
python3 android/build_bundle.py
```

El manifiesto declara el identificador de Google Play, `com.murillo.dojang`, y el
nombre Java completo de la actividad, `es.sergio.dojang3dan.MainActivity`.
Solo la compilación del APK de instalación directa cambia el identificador mediante AAPT2.

El script comprueba la firma del APK y reutiliza su código DEX y los archivos de la
interfaz. Enlaza los recursos para Google Play con AAPT2 y genera
`dist/Dojang-1.4.6-com.murillo.dojang.aab` con bundletool 1.18.2. La primera ejecución descarga
la herramienta de Google y verifica su SHA-256. El script firma el AAB con
`jarsigner`, valida el resultado con bundletool y compara el manifiesto, el código
DEX y todos los recursos de la interfaz con los originales. Las credenciales y los
archivos generados quedan fuera de Git. La [ficha de la tienda](../google-play/README.md)
se prepara por separado.

## Verificar la actualización del APK de instalación directa

Para comparar el resultado con el APK 1.4.5 se necesitan Python y Pillow. La segunda
comprobación utiliza Playwright y Chromium para abrir los recursos del APK firmado con
un perfil de navegador aislado. Puedes indicar la ruta del ejecutable de Chromium
mediante `TKD_TEST_BROWSER`. Ejecuta ambas comprobaciones en este orden, sustituyendo
`/ruta` por el directorio que contiene la versión anterior.

```bash
python3 android/verify_release.py --previous-apk /ruta/Dojang-1.4.5.apk
python3 android/verify_packaged_cards.py
```

La primera comprobación genera `qa/release-1.4.6-verification.json`. Verifica
los recursos del icono y exige que se mantengan el identificador de aplicación,
el certificado y el código fuente Java de la versión 1.4.5. El SDK 36 cambia el
orden de las constantes de `JsonToken` en la tabla de salto que genera el compilador.
El verificador comprueba cada `classes.dex` contra la huella de su SDK.

Compara los bytes de las 148 ilustraciones con los del APK anterior y comprueba
que se conserven el temario, las instrucciones de ejecución y las flechas.
El verificador valida las referencias federativas de 34 fichas y la retirada
de enlaces no federativos, incluidos los de los esquemas alternativos.
Solo cambian `app.js`, `styles.css`, `diagrams.js` e `illustration-data.js` dentro de `web/`.
El verificador decodifica los 148 WebP del APK, comprueba
los hashes y contrasta los recursos empaquetados con los archivos de `web/`.
También verifica la proporción 2:3 de las ilustraciones de Nabi y detecta
si alguna se ha duplicado.

La segunda comprobación genera `qa/revision-1.4.6/packaged-card-verification.json`
y capturas del selector, del inicio y de 15 fichas con cada maestro. Comprueba
los dos retratos antes de tocar las tarjetas, tanto al empezar como al abrir
el selector desde Ajustes con Gomi o Nabi. Verifica que ambas cabeceras carguen `brand.svg`, que
el selector de maestros no muestre el grado y que sigan disponibles los tres
grados de práctica. Comprueba los nombres en Ajustes y en la sección de depuración.
Comprueba que el temporizador se configura en Ajustes, que conserva su valor al
recargar y que en una pantalla pequeña se desplaza la lista mientras la cabecera,
el grado y el botón de inicio permanecen fijos. Chromium abre las 74 fichas con
cada maestro en una pantalla de 393 × 800 píxeles CSS. Las sesiones de prueba
empiezan con el maestro ya seleccionado. Para cada técnica, el verificador espera
a que la ilustración esté lista y comprueba que corresponda al maestro elegido.
Compara las cuatro coordenadas del recuadro entre fichas y entre maestros con
una tolerancia inferior a medio píxel. También comprueba los textos, las flechas
y los controles, incluida la trayectoria azul de Dung Chumok Ap Chigui y
el doble trazado de Kolcho Maki.
La prueba `python3 tools/test_visibility.py` examina los píxeles de la figura antes
de tocarla en catálogo, revisión, ampliación y práctica. Simula la pérdida de avisos de
carga, errores al preparar el fondo y una decodificación que nunca se resuelve.

La prueba `python3 tools/test_privacy.py` compara la política que muestra la aplicación
con [PRIVACIDAD.md](../PRIVACIDAD.md), comprueba su lectura sin red desde los tres
puntos de acceso y verifica que volver conserve el contexto y los datos guardados.

Estas pruebas no ejecutan la instalación, el portapapeles ni el teclado en Android.

## Integración con la interfaz

Todos los archivos de `web/` se incluyen como assets. La página inicial es `index.html`.
El contenedor emite `tkd:pause` y `tkd:resume` en `window`; la interfaz puede detener
y continuar la cuenta atrás. El botón Atrás llama a `window.TKDNativeBack()` y respeta
su resultado `true`; de lo contrario, retrocede o cierra la actividad. El código de
la interfaz decide cómo guardar las notas del modo de revisión y cambiar de ficha.

El único método nativo expuesto es `window.DojangAndroid.copyReviewJson(text)`.
Devuelve un booleano de forma síncrona y escribe el texto en el portapapeles mediante
`ClipboardManager.setPrimaryClip`; no permite leerlo ni solicita permisos. Acepta
un objeto o una lista JSON de hasta 2 MiB en UTF-8 y 64 niveles de anidación. Rechaza
datos vacíos, caracteres nulos, texto adicional tras el JSON y llamadas cuando la
actividad no está activa o la página local no ha terminado de cargar. La validación
comprueba la estructura sin imponer un esquema al informe de revisión.

La copia se ejecuta en el hilo del puente WebView, sin esperar al hilo de interfaz;
esta espera podría bloquear una llamada síncrona. `true` indica que la llamada de
escritura al sistema terminó sin excepción; no se lee el portapapeles para confirmarla.
Un rechazo del sistema, incluido un informe mayor de lo que admite su transacción
Binder, devuelve `false` para que la interfaz pueda aplicar sus alternativas. El
límite de entrada de 2 MiB no garantiza que el sistema permita copiar ese tamaño.

Las barras del sistema se reservan mediante insets nativos, también en Android 15.
Se conserva `adjustResize` y se aplica el inset del teclado en Android 11 o posterior,
de modo que el WebView recibe el espacio disponible cuando se escribe una nota.
En versiones anteriores se usan los insets de ventana. El primer gesto Atrás puede
ser consumido por Android para ocultar el teclado; las llamadas posteriores siguen
el contrato `TKDNativeBack`. La comprobación de código no sustituye una prueba del
teclado y del portapapeles en un dispositivo Android.

Los enlaces HTTPS externos sólo se abren en el navegador cuando proceden de una
pulsación directa. Se impiden peticiones web externas y acceso arbitrario a archivos.
La política nativa de los documentos también bloquea marcos, objetos incrustados,
cambios de base URL y envíos de formularios; sólo se carga la interfaz empaquetada.

## Referencias de integración

- [JavascriptInterface](https://developer.android.com/reference/android/webkit/JavascriptInterface)
- [Puente Java de WebView y sus hilos](https://chromium.googlesource.com/chromium/src/+/master/android_webview/docs/java-bridge.md)
- [ClipboardManager](https://developer.android.com/reference/android/content/ClipboardManager)
- [Copia de texto con ClipData](https://developer.android.com/develop/ui/views/touch-and-input/copy-paste)
- [Límites de las transacciones Binder](https://developer.android.com/reference/android/os/TransactionTooLargeException)
- [Visibilidad y espacio del teclado](https://developer.android.com/develop/ui/views/touch-and-input/keyboard-input/visibility)
- [Insets y teclado](https://developer.android.com/develop/ui/views/layout/sw-keyboard)

## Referencias de las herramientas

- [Compilación por línea de comandos](https://developer.android.com/build/building-cmdline)
- [AAPT2](https://developer.android.com/tools/aapt2)
- [D8](https://developer.android.com/tools/d8)
- [apksigner](https://developer.android.com/tools/apksigner)
- [zipalign](https://developer.android.com/tools/zipalign)
