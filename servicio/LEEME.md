# Servicio para guardar correcciones sin cuenta

Con este servicio, cualquier persona puede pulsar «Guardar en el archivo» en la página Revisar. No necesita cuenta de GitHub ni clave. El servicio guarda la clave de forma secreta y revisa que la corrección corresponda al OCR publicado antes de guardarla.

Solo hay que configurarlo una vez. Toma unos 10 minutos y es gratis: el plan gratuito de Cloudflare permite 100 000 envíos al día.

## 1. Crear la clave de GitHub (solo la ve el servicio)

1. Entra en https://github.com/settings/personal-access-tokens/new con la cuenta dueña del repositorio.
2. En «Token name» escribe `voces-de-adentro-servicio`. En «Expiration» elige la duración más larga que te ofrezca.
3. En «Repository access» elige «Only select repositories» y marca `voces-de-adentro`.
4. En «Permissions» → «Repository permissions»:
   - «Contents»: **Read and write**.
   - Si vas a usar el modo «propuesta» (el equipo aprueba cada corrección), también «Pull requests»: **Read and write**.
5. Pulsa «Generate token» y copia la clave (empieza con `github_pat_`). No la pegues en ninguna página del sitio.

## 2. Crear el servicio en Cloudflare

1. Crea una cuenta gratuita en https://dash.cloudflare.com/sign-up.
2. En el menú de la izquierda entra en «Workers & Pages» y pulsa «Create» → «Create Worker».
3. Ponle de nombre `voces-de-adentro` y pulsa «Deploy».
4. Pulsa «Edit code», borra todo lo que aparece, pega el contenido de `servicio/worker.js` y pulsa «Deploy».
5. Copia la dirección del servicio. Es parecida a `https://voces-de-adentro.TU-NOMBRE.workers.dev`.

## 3. Configurar el servicio

En el Worker, entra en «Settings» → «Variables and Secrets» y agrega estas cuatro variables:

| Nombre     | Tipo   | Valor |
|------------|--------|-------|
| `GH_TOKEN` | Secret | la clave del paso 1 |
| `REPO`     | Text   | `prostofsound/voces-de-adentro` |
| `SITIO`    | Text   | `https://prostofsound.github.io/voces-de-adentro/` (con la barra al final) |
| `MODO`     | Text   | `directo` (se publica al momento) o `propuesta` (el equipo aprueba) |

Pulsa «Deploy» o «Save» para aplicar los cambios.

## 4. Conectar la página Revisar

En `docs/revisar.html`, busca la línea:

    const GUARDAR_URL = '';

y pon dentro de las comillas la dirección del paso 2.5. Después súbelo:

    git add docs/revisar.html
    git commit -m "Conectar Revisar con el servicio"
    git push

Cuando GitHub Pages se actualice, el botón «Guardar en el archivo» aparece para todos.

## Qué hace el servicio con cada envío

- Solo acepta envíos que vengan del sitio publicado.
- Comprueba que la página exista en el archivo y que cada palabra coincida con su OCR. Solo puede cambiar la forma corregida de cada palabra.
- Limpia el nombre de quien revisó y limita el largo de cada palabra.
- En modo `directo`, guarda `docs/correcciones/<página>.json`. Después, el flujo de GitHub Actions publica la página como revisada en unos minutos.
- En modo `propuesta`, abre un pull request. La corrección se publica cuando alguien del equipo pulsa «Merge».

Para dejar de recibir correcciones, borra `GH_TOKEN` en Cloudflare o deja `GUARDAR_URL` vacío otra vez.
