# Voces de Adentro

Archivo web de documentos históricos venezolanos: OCR con Tesseract en GitHub Actions, revisión por personas y publicación en GitHub Pages, con búsqueda, lectura lado a lado y descarga de imágenes, textos y metadatos con su procedencia.

**Sitio:** `https://<usuario>.github.io/voces-de-adentro/`

## Las tres secciones

| Sección | Para qué |
|---|---|
| **Archivo** (`docs/index.html`) | Buscar un término en todas las páginas, sin importar tildes ni mayúsculas, y abrir una página con la imagen, el OCR y la corrección lado a lado. El término se resalta en los tres. Cada página tiene su cita y sus descargas, y está el paquete completo en ZIP. |
| **Revisar** (`docs/revisar.html`) | Marcar y corregir las palabras dudosas de una página. La corrección se descarga como `<página>.json` y se sube a `docs/correcciones/`. |
| **Prueba con tus páginas** (`docs/subir.html`) | Tomar una foto con el móvil, o subir imágenes o PDF, y pasarla a texto en el navegador, sin instalar nada ni subir nada a un servidor. Si la foto es de una página del archivo, compara su OCR con el del flujo de Actions. |

## El flujo

1. **Elegir.** Pon las páginas (JPG, PNG, TIF o PDF) en `imagenes/` y su procedencia en `fuentes.json`: título, fecha, archivo, colección, identificador, enlace y licencia.
2. **Reconocer.** Al hacer push, el workflow *OCR y publicación del archivo* convierte los PDF con Poppler (`pdftoppm`, 300 ppp) y corre Tesseract 5 (`tessdata_best` `spa` + `spa_old`, con ampliación ×3 y autocontraste). Luego marca las palabras dudosas con el diccionario `es_VE` y guarda `docs/datos/<página>.json`.
3. **Revisar.** En *Revisar*, marca y corrige; en el paso 3, descarga `<página>.json` y súbelo a `docs/correcciones/`. El workflow vuelve a publicar solo.
4. **Publicar.** `ocr/publicar.py`, que el workflow ejecuta, genera:
   - `docs/datos/indice.json`: la lista de páginas con sus metadatos y su estado.
   - `docs/descargas/textos/`: `<página>_ocr.txt` y `<página>_corregido.txt`.
   - `docs/descargas/metadatos/<página>.json`: el documento, la procedencia (archivo de origen, página dentro del PDF, SHA-256 del original, conversión, motor y modelos de OCR, parámetros), la revisión (quién y cuándo) y la cita sugerida.
   - `docs/descargas/voces-de-adentro.zip`: todo lo anterior junto con las imágenes, el registro de cambios y un `LEEME.txt`.

Una página que ya tiene corrección no vuelve a pasar por el OCR, aunque cambies `ocr/`, porque la corrección dejaría de coincidir. Para rehacerla de todos modos: `python ocr/ocr_paginas.py --todas --forzar`.

## Publicarlo

1. **Settings → Actions → General → Workflow permissions:** *Read and write permissions*.
2. **Settings → Pages:** *Deploy from a branch*, rama `main`, carpeta `/docs`.

## Correrlo en tu computadora (opcional)

```
conda env create -f environment.yml
conda activate archivo-ocr
python ocr/preparar.py              # una sola vez: modelos y diccionario
python ocr/ocr_paginas.py --ver     # OCR de las páginas nuevas, publicar y abrir la web
```

## Cómo se marcan las palabras

| Color | Regla |
|---|---|
| Rojo | Confianza menor que 70 **y** la palabra no está en el diccionario |
| Naranja | La palabra no está en el diccionario y va en minúscula, o es una de las sospechosas (*do*, *so*, *cn*, *on*) |
| Azul | Marcada a mano |

El diccionario se compara sin tildes (*fué*, *á* y *leida* no se marcan). Las palabras cortadas con guion al final de línea se revisan unidas. Los números no se revisan. Los ajustes están en `ocr/config.json`. Las personas que revisan no ven el umbral; quien mantiene el sitio puede moverlo abriendo `revisar.html?ajustes`.

## Licencias

- **Código** (`docs/*.html`, `docs/estilo.css`, `ocr/`, `.github/`): [MIT](LICENSE).
- **`docs/lib/`** (para *Prueba con tus páginas*): Tesseract.js y tesseract.js-core (Apache 2.0), modelos `tessdata_best` (Apache 2.0), pdf.js (Apache 2.0), nspell (MIT), fflate (MIT) y el diccionario `es_VE` de LibreOffice (GPL 3 / LGPL 3 / MPL 1.1). Cada uno lleva su licencia.
- **Documentos y transcripciones:** siguen la licencia del archivo de origen. Por ejemplo, los escaneos de la Fundación Red de Historia Digital Venezolana se publican bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es), así que las transcripciones derivadas se comparten igual y citan al archivo.
