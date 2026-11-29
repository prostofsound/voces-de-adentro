# Cómo agregar páginas nuevas al archivo

Esta guía es para cualquier persona del equipo, aunque nunca haya programado. Solo necesitas una cuenta de GitHub con permiso en el repositorio y un navegador. No hace falta instalar nada.

Tiempo: unos 10 minutos de tu parte y unos 5 minutos de espera mientras el sitio lee las páginas solo.

---

## Antes de empezar: revisa tus archivos

1. **Formato.** Cada página va en su propio archivo: PDF de una página, JPG, PNG o TIF. Un PDF de varias páginas también funciona, y cada página aparece por separado en el sitio.
2. **Derechos.** Usa solo páginas que se puedan compartir: dominio público o una licencia abierta (por ejemplo CC BY o CC BY-SA). Anota de dónde las sacaste, porque lo vas a necesitar en el paso 3.
3. **Nombre.** El nombre del archivo se convierte en el nombre de la página en el sitio, así que debe ser corto y claro:
   - todo en minúsculas;
   - **guiones** (`-`) en lugar de espacios;
   - sin tildes, sin ñ, sin paréntesis ni símbolos;
   - el número de página con tres cifras, para que queden en orden.

   | ✅ Bien | ❌ Mal |
   |---|---|
   | `alzate-1887-p030.pdf` | `Memorias Alzate página 30.pdf` |
   | `gaceta-1845-p001.jpg` | `Gaceta (1845) - pág 1.JPG` |

   Para renombrar: clic derecho sobre el archivo en tu computadora → «Renombrar».

---

## Paso 1. Subir las páginas

1. Abre el repositorio en GitHub: https://github.com/prostofsound/voces-de-adentro
2. Entra en la carpeta **`originales`**.
3. Arriba a la derecha pulsa **«Add file» → «Upload files»**.
4. Arrastra tus archivos a la ventana o pulsa «choose your files».
5. Espera a que terminen de cargar y pulsa **«Commit changes»** (abajo, en verde). El sitio empieza a leerlas enseguida; mientras tanto, haz el paso 2.

> Si en lugar de «Commit changes» ves «Propose changes», tu cuenta no tiene permiso de escritura: pídeselo a quien administra el repositorio.

## Paso 2. Escribir de dónde viene cada página

El archivo **`fuentes.json`** guarda la procedencia: título, fecha, archivo de origen, enlace y licencia. Es lo que después aparece en la ficha de la página, en la cita y en los metadatos que se descargan.

1. Vuelve a la página principal del repositorio y abre **`fuentes.json`**.
2. Pulsa el **lápiz** (✏️ «Edit this file») arriba a la derecha.
3. Busca la parte que dice `"archivos": {`. Ahí hay una línea por cada archivo.

### Si la página es del mismo documento que ya está en el archivo

Copia la última línea de la lista y cambia el nombre del archivo y el número de página:

```json
  "alzate-1887-p029.pdf": {"titulo": "Memorias de la Sociedad Cientica «Antonio Alzate», p. 29"},
  "alzate-1887-p030.pdf": {"titulo": "Memorias de la Sociedad Cientica «Antonio Alzate», p. 30"}
```

Todo lo demás (fecha, autor, archivo, enlace, licencia) se toma solo de la parte `"por_defecto"`, que está arriba.

### Si la página es de otro documento

Escribe todos sus datos. Los campos que no sepas pueden ir vacíos (`""`):

```json
  "gaceta-1845-p001.pdf": {
    "titulo": "Gaceta de ejemplo, n.º 12, p. 1",
    "fecha": "1845",
    "autor": "Imprenta de ejemplo",
    "archivo": "Nombre de la biblioteca o archivo de donde viene",
    "coleccion": "",
    "identificador": "número o código del documento en ese archivo",
    "url": "https://enlace-a-la-pagina-original",
    "licencia": "Dominio público",
    "captura": "escaneo del archivo",
    "notas": ""
  }
```

### ⚠️ El detalle que más falla: las comas

- Cada línea de la lista termina en **coma**, **menos la última**.
- Si agregas una línea al final, pon una coma a la línea que antes era la última.
- No borres las llaves `{ }` ni las comillas `" "`.

4. Abajo (o arriba a la derecha) pulsa **«Commit changes…»** y luego otra vez **«Commit changes»**.

## Paso 3. Esperar a que el sitio las lea

En cuanto guardas, GitHub hace solo el OCR y publica las páginas:

1. Entra en la pestaña **«Actions»** del repositorio.
2. Verás una tarea llamada **«OCR y publicación del archivo»** con un círculo amarillo girando. Tarda unos 2 minutos por página.
3. Cuando el círculo se vuelve un **✅ verde**, espera 1 o 2 minutos más y abre el sitio: https://prostofsound.github.io/voces-de-adentro/
4. Recarga con **Ctrl + Shift + R**. Las páginas nuevas aparecen en la lista y ya se pueden buscar, revisar y descargar.

## Paso 4. Revisarlas

Abre **Revisar** en el sitio, elige la página nueva, marca las palabras mal leídas, corrígelas y pulsa **«Guardar en el archivo»**. No necesitas cuenta para esto.

---

## Si algo sale mal

| Qué ves | Qué pasó | Qué hacer |
|---|---|---|
| En «Actions» aparece una ❌ roja | Casi siempre es una coma o una comilla de más o de menos en `fuentes.json` | Abre la tarea roja y lee el mensaje. Luego edita `fuentes.json` con el lápiz, revisa las comas del final de cada línea y guarda otra vez. |
| La página aparece sin título o con datos de otro documento | El nombre en `fuentes.json` no es exactamente igual al del archivo | Copia el nombre del archivo tal cual (con `.pdf` o `.jpg`) y pégalo en `fuentes.json`. |
| Después de 10 minutos la página no aparece | El sitio todavía muestra la versión guardada en tu navegador | Recarga con **Ctrl + Shift + R**. Si sigue sin aparecer, revisa que la tarea de «Actions» esté en verde. |
| Subí una página con un nombre mal puesto | — | En `originales`, abre el archivo → «⋯» → «Delete file», y súbelo otra vez con el nombre correcto. |

## Para quien usa la terminal

Lo mismo, desde la carpeta del repositorio:

```bash
cd ~/Documents/voces-de-adentro
git pull
cp ~/Descargas/alzate-1887-p030.pdf originales/
# edita fuentes.json con cualquier editor de texto
git add originales fuentes.json
git commit -m "Agregar página 30"
git push
```
