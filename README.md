<p align="center"><img src="docs/img/logo.svg" width="88" alt="Logo de Voces de Adentro: una espiral en forma de oído"></p>

<h1 align="center">Voces de Adentro</h1>
<p align="center"><b>OCR revisado por personas.</b><br>
Páginas antiguas que la máquina lee, las personas corrigen y todo el mundo puede buscar, citar y descargar.</p>

<p align="center">
  🎬 <a href="https://www.youtube.com/watch?v=ujqD57FxZlE"><b>Video (YouTube)</b></a> ·
  🌐 <a href="https://prostofsound.github.io/voces-de-adentro/"><b>Sitio en vivo</b></a> ·
  📄 <a href="COMO-AGREGAR-PAGINAS.md">Agregar páginas</a> ·
  ⚖️ <a href="LICENSE">CC BY 4.0</a>
</p>

<p align="center"><sub>Hecho por</sub><br><img src="docs/img/pepibolones.png" height="56" alt="Logo de Pepi-Bolones"><br><b>Pepi-Bolones</b></p>

---

## El problema y nuestra solución

Muchos archivos históricos están digitalizados solo como **imagen**: no se pueden buscar, citar ni leer con lector de pantalla. El OCR automático ayuda, pero con tipografías antiguas **se equivoca**, y nadie sabe cuánto confiar en ese texto.

**Voces de Adentro** une máquina y personas en un flujo abierto:

| 1. Elegir | 2. Reconocer | 3. Revisar | 4. Publicar |
|---|---|---|---|
| Páginas con derechos abiertos y su procedencia | Tesseract en GitHub Actions, automático | Las palabras dudosas salen en color y cualquiera las corrige, **sin cuenta** | Archivo buscable, con imagen, OCR y corrección lado a lado, cita y descargas |

## Pruébalo en 1 minuto

1. En el [**Archivo**](https://prostofsound.github.io/voces-de-adentro/), busca **«ozono»** y abre una página: imagen, OCR y corrección lado a lado, con la palabra resaltada.
2. En [**Revisar**](https://prostofsound.github.io/voces-de-adentro/revisar.html), corrige una palabra y pulsa **«Guardar en el archivo»**. En unos minutos queda publicada.
3. En el celular, abre [**Prueba con tus páginas**](https://prostofsound.github.io/voces-de-adentro/subir.html) y pasa a texto una foto **sin que la imagen salga de tu teléfono**.

## Cómo funciona

```
originales/ + fuentes.json  →  GitHub Actions (OCR)  →  GitHub Pages (el sitio)
                                       ↑
         «Guardar en el archivo»  →  servicio en Cloudflare  →  docs/correcciones/
```

- **OCR:** Tesseract 5 con modelos de español moderno y antiguo (`spa+spa_old`) y la imagen ampliada ×3: **2,4 % de error por carácter** en nuestra prueba.
- **Palabras dudosas:** 🟥 baja confianza y fuera del diccionario · 🟧 fuera del diccionario o confusión típica · 🟦 marcada a mano.
- **Procedencia:** cada descarga incluye el origen, la huella SHA-256 del original, las versiones del OCR, quién revisó y una cita sugerida.

<details>
<summary><b>Estructura del repositorio</b></summary>

| Ruta | Qué hay |
|---|---|
| `originales/` + `fuentes.json` | Páginas originales y su procedencia. **Aquí se agregan páginas.** |
| `ocr/paso1_preparar.py` → `paso2_reconocer.py` → `paso3_publicar.py` | El flujo de OCR, en orden (`apoyo_marcas.py` decide qué se marca; ajustes en `config.json`). |
| `.github/workflows/ocr.yml` | Corre los tres pasos en cada cambio. |
| `docs/` | El sitio: `index.html` (Archivo), `revisar.html`, `subir.html`. `datos/`, `paginas/` y `descargas/` se generan solos. |
| `docs/correcciones/` | Una corrección por página revisada. |
| `servicio/` | Servicio de Cloudflare para guardar sin cuenta, con su guía. |

</details>

<details>
<summary><b>Publicar tu propia copia o correrlo en tu computadora</b></summary>

1. Haz un *fork*. En **Settings → Actions → General** elige *Read and write permissions*.
2. En **Settings → Pages**: rama `main`, carpeta `/docs`.
3. Opcional, para guardar sin cuenta: sigue [`servicio/LEEME.md`](servicio/LEEME.md).

En tu computadora:

```bash
conda env create -f environment.yml && conda activate archivo-ocr
python ocr/paso1_preparar.py          # una vez: modelos y diccionario
python ocr/paso2_reconocer.py --ver   # OCR, publicar y abrir el sitio
```

</details>

## Agregar páginas

Sube los archivos a `originales/`, anota su procedencia en `fuentes.json` y espera unos minutos. Todo se puede hacer desde la web de GitHub: [**guía paso a paso, sin programar**](COMO-AGREGAR-PAGINAS.md).

## Mantenimiento: la clave vence el 26 de febrero de 2027

«Guardar en el archivo» usa una clave de GitHub guardada en Cloudflare, creada el 28 de noviembre de 2026 por 90 días. Si al guardar aparece un error, probablemente venció (lo demás del sitio sigue funcionando).

<details>
<summary><b>Cómo renovarla (5 minutos)</b></summary>

1. En GitHub: **Settings → Developer settings → Personal access tokens → Fine-grained tokens**. Abre la clave del servicio y pulsa **«Regenerate token»** (solo el repositorio `voces-de-adentro`, permiso **Contents: Read and write**). Copia la clave.
2. En Cloudflare: **Workers & Pages → voces-de-adentro → Settings → Variables and Secrets**. Edita **`GH_TOKEN`**, pega la clave y pulsa **«Deploy»**.
3. Prueba guardar una corrección.

Nunca pegues la clave en el repositorio, en el sitio ni en un chat.

</details>

## Fuente y licencias

- **Páginas:** *Memorias de la Sociedad Científica «Antonio Alzate»* (1887), [Biodiversity Heritage Library vía Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Memorias_de_la_Sociedad_Cientica_%22Antonio_Alzate.%22_(IA_memoriasdelasoci8788soci).pdf). Dominio público.
- **Este proyecto** (código, sitio, documentación y transcripciones): [CC BY 4.0](LICENSE). Úsalo y compártelo citando a *Voces de Adentro, Pepi-Bolones*.
- **Bibliotecas en `docs/lib/`:** Tesseract.js, modelos `tessdata_best` y pdf.js (Apache 2.0), nspell y fflate (MIT), diccionario `es_VE` de LibreOffice (GPL/LGPL/MPL). Cada una conserva su licencia.

---

<p align="center">Hecho por <b>Pepi-Bolones</b> para el hackathon CoAfina 2026, reto 03.</p>
