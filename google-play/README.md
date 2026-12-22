# Dojang en Google Play

La [ficha en español de España](es-ES/) corresponde a Dojang 1.4.6. Los archivos [title.txt](es-ES/title.txt), [short_description.txt](es-ES/short_description.txt) y [full_description.txt](es-ES/full_description.txt) contienen el texto de cada campo. El [icono](es-ES/Dojang-icono-512.png) es un PNG RGBA de 512 × 512 px con esquinas rectas. La [imagen destacada](es-ES/Dojang-feature-1024x500.png) es un PNG RGB de 1024 × 500 px.

![Dojang. Gomi y Nabi delante de un paisaje de montañas](es-ES/Dojang-feature-1024x500.png)

## Capturas

Cada carpeta contiene siete capturas numeradas en el orden de presentación sugerido. Los [textos alternativos](es-ES/textos-alternativos.txt) corresponden al nombre del archivo en los cuatro formatos.

| Dispositivo | Tamaños en píxeles |
|---|---|
| [Teléfono](es-ES/capturas/phone/) | 1080 × 1920 |
| [Plegable](es-ES/capturas/foldable/) | 1520 × 1520, 1440 × 1080, 1200 × 1920 y 1080 × 1728 |
| [Tableta de 7 pulgadas](es-ES/capturas/tablet-7/) | 1440 × 2560 |
| [Tableta de 10 pulgadas](es-ES/capturas/tablet-10/) | 1440 × 2560 y 1920 × 1080 |

Las imágenes muestran la interfaz incluida en la aplicación, con progreso de ejemplo. Chromium emula las dimensiones de pantalla y la densidad de píxeles. La aplicación distribuye los controles y las ilustraciones en cada vista. Para repetir las capturas desde la raíz con las [dependencias de las pruebas](../README.md#desarrollo-y-pruebas), ejecuta

```bash
python3 tools/store_screenshots.py --out google-play/es-ES/capturas
```

El parámetro opcional `--web-root` acepta la carpeta `assets` extraída de un APK o la carpeta `base/assets` de un AAB. El archivo `alt.json` asocia cada captura a su descripción.

Consulta la [política de privacidad](../PRIVACIDAD.md) y las [instrucciones para generar el AAB](../android/README.md#android-app-bundle-para-google-play).
