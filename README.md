# Archivo Abierto: OCR y revisión

Pipeline sin servidor para pasar a texto las páginas de *El Venezolano* (1845) y revisarlas a mano.

1. **OCR en GitHub Actions.** Subes imágenes o PDF a `imagenes/`. El workflow corre Tesseract 5 (modelos `tessdata_best` `spa` + `spa_old`) y marca las palabras dudosas. Luego guarda en `docs/datos/` un JSON por página, con cada palabra, su posición, su confianza y sus marcas.
2. **Revisión en GitHub Pages.** `docs/index.html` es una página estática: no necesita servidor ni instalar nada. Carga la imagen y su JSON. Ahí marcas o desmarcas palabras con un clic, las corriges junto al recorte de la imagen y descargas el resultado.

## Correr en tu computadora (rápido)

Necesitas [Miniconda](https://docs.conda.io/en/latest/miniconda.html) o Miniforge. El entorno trae Python, Tesseract y poppler (para PDF), así que no hay que instalar nada más. Funciona igual en Windows, macOS y Linux.

**Una sola vez:**
```
conda env create -f environment.yml
conda activate archivo-ocr
python ocr/preparar.py
```
`preparar.py` descarga los modelos de Tesseract (`spa`, `spa_old`) y el diccionario de español de Venezuela.

**Cada vez:** pon tus imágenes o PDF en `imagenes/` y ejecuta
```
conda activate archivo-ocr
python ocr/ocr_paginas.py --ver
```
Hace el OCR de las páginas nuevas y abre la página de revisión en tu navegador (`http://localhost:8000`). Para cerrarla, pulsa `Ctrl+C`. Si quieres rehacer todas las páginas, añade `--todas`.

## Publicarlo en GitHub (Actions + Pages)

1. Crea un repositorio en GitHub y sube el contenido de esta carpeta.
2. **Settings → Actions → General → Workflow permissions:** elige *Read and write permissions*. Así el workflow puede guardar los JSON.
3. **Settings → Pages:** *Deploy from a branch*, rama `main`, carpeta `/docs`.
4. La página queda en `https://<usuario>.github.io/<repositorio>/`.

## Uso

- **Añadir páginas:** sube imágenes (`.jpg`, `.png`, `.tif`) o PDF a `imagenes/`. Los PDF se convierten a 300 dpi, una imagen por página. El workflow *OCR de páginas* corre solo y, al terminar, las páginas aparecen en el selector de la web.
- **Rehacer todo:** en *Actions → OCR de páginas → Run workflow*, marca la casilla para rehacer todas las páginas. También se rehacen solas si cambias algo en `ocr/`.
- **Revisar:**
  - **Pantalla 1:** haz clic en una palabra (en el texto o en la imagen) para marcarla o desmarcarla. El control *Umbral* cambia cuántas palabras se marcan solas. El avance se guarda en tu navegador.
  - **Pantalla 2:** escribe la forma correcta de cada palabra marcada. *Enter* pasa a la siguiente.
  - **Descargar:** baja `<página>_corregido.txt`, `<página>_corregido.json` (cada palabra con su forma del OCR y la corregida, útil para la exposición) y `<página>_registro.csv` con los cambios.
  - **Palabras desmarcadas:** si desmarcaste palabras que había marcado el diccionario, también baja `<página>_palabras_para_permitir.txt`. Copia esas palabras en `ocr/palabras_permitidas.txt` para que no se vuelvan a marcar.

## Cómo se marcan las palabras

| Color | Regla |
|---|---|
| Rojo | Confianza menor al umbral **y** la palabra no está en el diccionario |
| Naranja | La palabra no está en el diccionario y va en minúscula, o es una de las `sospechosas` de `ocr/config.json` (*do*, *so*, *cn*, *on*) |
| Azul | Marcada a mano |

- **Diccionario:** Hunspell `es_VE`, sin distinguir tildes, así que *fué*, *á*, *ó* y *leida* no se marcan.
- **Palabras partidas con guion:** al final de línea se revisan unidas (*culti-* + *var*).
- **Mayúsculas:** apellidos y lugares solo se marcan si además tienen confianza baja.
- **Lo que no se revisa:** números y ordinales.

Con la página de muestra (238 palabras, 24 errores del OCR), este marcado atrapa **15 errores con 1 falsa alarma**. Usando solo la confianza (umbral 70) se atrapan 4 errores con 12 falsas alarmas.

## Ajustes (`ocr/config.json`)

- `umbral`: el umbral de confianza inicial. En la web se puede mover.
- `ampliacion`: `"auto"` amplía ×3 las imágenes de menos de 1500 px de ancho. También acepta un número.
- `sospechosas`: palabras que existen en el diccionario, pero que en estos impresos suelen ser errores del OCR.
- `ancho_max_web`: ancho máximo de la imagen que se publica en la web.

## Licencia

- **Código** (`ocr/`, `docs/index.html`, `.github/`): [MIT](LICENSE). Cualquiera puede usarlo, copiarlo y modificarlo si conserva el aviso de copyright.
- **Imágenes y textos de *El Venezolano*** (lo que subas a `imagenes/` y lo que se genera en `docs/datos/` y `docs/paginas/`): siguen la licencia del archivo de origen. Los escaneos de la Fundación Red de Historia Digital Venezolana se publican bajo [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es), así que las transcripciones derivadas deben compartirse con esa misma licencia y citar al archivo. Confírmalo con la Red antes de publicar.
- **Componentes de terceros** que se descargan al correr y no se incluyen en el repositorio: los modelos de Tesseract `tessdata_best` (Apache 2.0) y el diccionario `es_VE` de LibreOffice (licencia del proyecto de diccionarios de LibreOffice).
