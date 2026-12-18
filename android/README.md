# Contenedor Android

Aplicación local **Dojang 3 Dan**, paquete `es.sergio.dojang3dan`, versión `1.3.3` (código 11).
Compatible desde Android 7.0 (API 24), con SDK de destino 35. No pide ningún permiso,
no necesita Internet y no contiene bibliotecas de seguimiento. El WebView del sistema
presenta los archivos incluidos en `../web/` bajo un origen HTTPS local, interceptado
por la propia actividad. Las imágenes y el progreso guardado permanecen en el dispositivo.

## Compilar

Desde la raíz del proyecto, en Linux x86-64 con Python 3.10+ y Java 17+, ejecuta

```bash
python3 android/build.py
```

La primera compilación descarga Android Build Tools 35.0.0, la plataforma Android 35
y el compilador Java Eclipse ECJ 3.40.0 desde sus repositorios originales y comprueba
los SHA-256 fijados en el script. Las siguientes reutilizan esas herramientas.
Se puede elegir su directorio mediante `TKD_ANDROID_TOOLCHAIN`.
No se necesita Gradle, Android Studio ni un servicio de compilación externo.
El APK firmado aparece en `dist/Dojang-3-Dan.apk` y se comprueba con `apksigner`
y `zipalign`. `dist/apk-verification.json` recoge la firma, el manifiesto y su hash.

El repositorio excluye las credenciales de firma. Antes de compilar una
actualización compatible, restaura `android/signing/` del proyecto privado. Si la
carpeta falta, la compilación genera una firma distinta. Conserva la clave y la
contraseña en privado.

## Verificar la actualización

Para comparar el resultado con el APK 1.3.2 se necesitan Python y Pillow. La segunda
comprobación utiliza Playwright y Chromium para abrir los recursos del APK firmado con
un perfil de navegador aislado. Puedes indicar la ruta del ejecutable de Chromium
mediante `TKD_TEST_BROWSER`. Ejecuta ambas comprobaciones en este orden, sustituyendo
`/ruta` por el directorio que contiene la versión anterior.

```bash
python3 android/verify_release.py --previous-apk /ruta/Dojang-3-Dan-1.3.2.apk
python3 android/verify_packaged_cards.py
```

La primera comprobación genera `qa/release-1.3.3-verification.json`. Exige que se
mantengan el identificador de aplicación, el certificado, el código nativo y el
script de revisión de la versión 1.3.2. Compara los bytes y metadatos de las 74
ilustraciones con los del APK anterior y comprueba la integración con el portapapeles.
Los cambios de presentación afectan a `app.js`, `styles.css`, `illustrations.js`
y `debug-review.css`. En `index.html`, la política de contenido permite imágenes
locales `blob:` para las máscaras. Los WebP originales conservan sus hashes SHA-256.

La segunda comprobación genera `qa/revision-1.3.3/packaged-card-verification.json`
y capturas del inicio y de las 14 fichas revisadas en la versión 1.3.1.
Verifica que el temporizador se configura en Ajustes, que conserva su valor al
recargar y que en una pantalla pequeña se desplaza la lista mientras la cabecera,
el grado y el botón de inicio permanecen fijos. Chromium abre las 74 fichas en una
pantalla de 393 × 800 píxeles CSS. Para cada técnica, espera a que la ilustración
esté lista y comprueba que las cuatro coordenadas del recuadro coincidan con las
de la primera ficha con una tolerancia inferior a medio píxel. También comprueba
los textos, las flechas y los controles, incluido el doble trazado de Kolcho Maki.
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
