// Servicio intermedio de Voces de Adentro (Cloudflare Worker).
// Recibe una corrección desde revisar.html, la valida contra el OCR publicado y la guarda en
// docs/correcciones/<página>.json del repositorio. Así quien revisa no necesita cuenta ni clave.
//
// Variables del Worker (Settings → Variables and Secrets):
//   GH_TOKEN  (secreto)  clave fine-grained con «Contents: Read and write» (y «Pull requests: Read and write» si MODO=propuesta)
//   REPO                 p. ej. prostofsound/voces-de-adentro
//   SITIO                p. ej. https://prostofsound.github.io/voces-de-adentro/   (con / al final)
//   MODO                 «directo» (publica al momento) o «propuesta» (abre un pull request para aprobar)

const MAX_BYTES = 3 * 1024 * 1024;

export default {
  async fetch(req, env) {
    const origen = new URL(env.SITIO).origin;
    const cors = {
      'Access-Control-Allow-Origin': origen,
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
    };
    const responder = (datos, estado = 200) =>
      new Response(JSON.stringify(datos), { status: estado, headers: { ...cors, 'Content-Type': 'application/json' } });

    if (req.method === 'OPTIONS') return new Response(null, { headers: cors });
    if (req.method !== 'POST') return responder({ error: 'usa POST' }, 405);
    if (req.headers.get('Origin') !== origen) return responder({ error: 'origen no permitido' }, 403);

    try {
      const crudo = await req.text();
      if (crudo.length > MAX_BYTES) return responder({ error: 'la corrección es demasiado grande' }, 413);
      const c = JSON.parse(crudo);

      // 1. La página tiene que existir en el archivo publicado
      const nombre = String(c.nombre || '');
      if (!/^[\p{L}\p{N} _.()\-]{1,200}$/u.test(nombre)) return responder({ error: 'nombre de página no válido' }, 400);
      const r = await fetch(new URL('datos/' + encodeURIComponent(nombre) + '.json', env.SITIO), { cf: { cacheTtl: 0 } });
      if (!r.ok) return responder({ error: 'esa página no está en el archivo' }, 404);
      const ocr = await r.json();

      // 2. Las palabras tienen que corresponder una a una con el OCR (solo cambia la forma corregida)
      if (!Array.isArray(c.palabras) || c.palabras.length !== ocr.palabras.length)
        return responder({ error: 'la corrección no coincide con el OCR de la página' }, 400);
      const marcas = new Set([null, 'roja', 'naranja', 'usuario']);
      const palabras = [];
      for (let i = 0; i < ocr.palabras.length; i++) {
        const w = c.palabras[i], o = ocr.palabras[i];
        if (!w || w.ocr !== o.texto) return responder({ error: `la palabra ${i} no coincide con el OCR` }, 400);
        const texto = String(w.texto ?? '').slice(0, 120);
        if (!marcas.has(w.marca_auto ?? null) || !marcas.has(w.marca_final ?? null)) return responder({ error: 'marca no válida' }, 400);
        palabras.push({ texto, ocr: o.texto, conf: o.conf, linea: o.linea, caja: o.caja,
                        marca_auto: w.marca_auto ?? null, marca_final: w.marca_final ?? null });
      }
      const revisor = String(c.revisor || '').replace(/[\u0000-\u001f<>]/g, '').trim().slice(0, 80) || null;
      const limpio = { nombre, imagen: ocr.imagen, ancho: ocr.ancho, alto: ocr.alto, umbral: ocr.umbral, revisor,
                       revisado: new Date(c.revisado || Date.now()).toISOString(), herramienta: 'Voces de Adentro · revisar.html (servicio)',
                       procedencia_ocr: ocr.procedencia || null, palabras };
      const contenido = JSON.stringify(limpio, null, 1) + '\n';
      const cambios = palabras.filter(p => p.texto !== p.ocr).length;

      // 3. Guardar en GitHub
      const gh = async (ruta, opciones = {}) => {
        const res = await fetch('https://api.github.com/repos/' + env.REPO + ruta, { ...opciones, headers: {
          'Accept': 'application/vnd.github+json', 'Authorization': 'Bearer ' + env.GH_TOKEN,
          'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'voces-de-adentro-servicio' } });
        if (res.status === 404 && !opciones.method) return null;
        if (!res.ok) throw new Error('GitHub ' + res.status + ': ' + (await res.text()).slice(0, 200));
        return res.json();
      };
      const repo = await gh('');
      const principal = repo.default_branch;
      const ruta = '/contents/docs/correcciones/' + encodeURIComponent(nombre + '.json');
      const mensaje = `Corrección de ${nombre}` + (revisor ? ` (revisada por ${revisor})` : '') + `: ${cambios} palabra(s)`;
      const base64 = (txt) => { const b = new TextEncoder().encode(txt); let s = ''; for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode(...b.subarray(i, i + 0x8000)); return btoa(s); };

      if ((env.MODO || 'directo') === 'propuesta') {
        const ref = await gh('/git/ref/heads/' + principal);
        const rama = 'correccion/' + nombre.replace(/[^\w.-]+/g, '-').slice(0, 60) + '-' + Date.now();
        await gh('/git/refs', { method: 'POST', body: JSON.stringify({ ref: 'refs/heads/' + rama, sha: ref.object.sha }) });
        const actual = await gh(ruta + '?ref=' + rama);
        await gh(ruta, { method: 'PUT', body: JSON.stringify({ message: mensaje, content: base64(contenido), branch: rama, ...(actual ? { sha: actual.sha } : {}) }) });
        const pr = await gh('/pulls', { method: 'POST', body: JSON.stringify({ title: mensaje, head: rama, base: principal,
          body: 'Corrección enviada desde la página Revisar de Voces de Adentro. Al aprobarla (Merge), la página aparece como revisada en el Archivo.' }) });
        return responder({ ok: true, modo: 'propuesta', propuesta: pr.html_url, cambios });
      }
      // directo: se reintenta si otra corrección de la misma página llegó al mismo tiempo
      for (let intento = 0; intento < 3; intento++) {
        const actual = await gh(ruta + '?ref=' + principal);
        try {
          const res = await gh(ruta, { method: 'PUT', body: JSON.stringify({ message: mensaje, content: base64(contenido), branch: principal, ...(actual ? { sha: actual.sha } : {}) }) });
          return responder({ ok: true, modo: 'directo', commit: res.commit.sha, cambios });
        } catch (e) { if (!String(e.message).includes(' 409') || intento === 2) throw e; }
      }
    } catch (e) {
      return responder({ error: 'no se pudo guardar (' + e.message + ')' }, 500);
    }
  },
};
