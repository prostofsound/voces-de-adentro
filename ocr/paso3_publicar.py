"""Publica el archivo para la web: índice con metadatos, textos, metadatos por página y paquete ZIP.

Lee:   docs/datos/<página>.json          (OCR, lo genera paso2_reconocer.py)
       docs/correcciones/<página>.json   (revisión hecha en revisar.html)
       fuentes.json                      (procedencia de cada archivo de originales/)
Escribe: docs/datos/indice.json y docs/descargas/ (textos/, metadatos/, voces-de-adentro.zip)

Uso:  python ocr/paso3_publicar.py   (paso2_reconocer.py ya lo ejecuta al terminar)
"""
import csv, io, json, os, re, sys, zipfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(RAIZ, 'docs')
DATOS, CORR, DESC = (os.path.join(DOCS, d) for d in ('datos', 'correcciones', 'descargas'))
PAQUETE = 'voces-de-adentro.zip'
SITIO = 'Voces de Adentro'
EQUIPO = 'Pepi-Bolones'
# Dirección del sitio: se deduce del repositorio en GitHub Actions (usuario.github.io/repositorio)
_repo = os.environ.get('GITHUB_REPOSITORY', 'prostofsound/voces-de-adentro')
URL_SITIO = f"https://{_repo.split('/')[0].lower()}.github.io/{_repo.split('/')[1]}/"
LIC_PROYECTO = {'nombre': 'CC BY 4.0', 'url': 'https://creativecommons.org/licenses/by/4.0/deed.es'}


def licencias(doc):
    """Licencia del original y de la transcripción. Si el original pide compartir igual (SA), la transcripción la hereda."""
    orig = doc.get('licencia') or 'sin indicar'
    if re.search(r'BY-NC-SA|BY-SA|\bSA\b|compartir ?igual|share ?alike', orig, re.I):
        trans = {'nombre': orig, 'motivo': 'el original pide compartir con la misma licencia'}
    else:
        trans = dict(LIC_PROYECTO, motivo='licencia del proyecto; cita también la fuente original')
    return {'documento_original': orig, 'transcripcion': trans, 'proyecto': LIC_PROYECTO}
CAMPOS = ['titulo', 'fecha', 'autor', 'archivo', 'coleccion', 'identificador', 'url', 'licencia', 'captura', 'notas']


def leer(ruta):
    with open(ruta, encoding='utf-8') as f:
        return json.load(f)


def escribir(ruta, contenido):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    if isinstance(contenido, (dict, list)):
        contenido = json.dumps(contenido, ensure_ascii=False, indent=1) + '\n'
    with open(ruta, 'w', encoding='utf-8', newline='') as f:
        f.write(contenido)


def documento(archivo_origen, fuentes):
    doc = {k: '' for k in CAMPOS}
    doc.update({k: v for k, v in fuentes.get('por_defecto', {}).items() if k in CAMPOS})
    doc.update({k: v for k, v in fuentes.get('archivos', {}).get(archivo_origen, {}).items() if k in CAMPOS})
    return doc


def texto(palabras, clave):
    """Mismo armado que la web: espacio entre palabras, salto entre líneas, línea en blanco entre párrafos."""
    s, ant = '', None
    for p in palabras:
        if ant:
            if p['linea'] != ant:
                s += '\n\n' if p['linea'][:2] != ant[:2] else '\n'
            else:
                s += ' '
        s += p[clave]
        ant = p['linea']
    return s + '\n'


def cita(doc, nombre, origen, revisor):
    partes = [doc['titulo'] or '[título del documento]']
    if doc['autor']:
        partes.append(doc['autor'])
    partes.append(doc['fecha'] or 's. f.')
    partes += [doc[k] for k in ('archivo',) if doc[k]]
    c = ' '.join(x if x.endswith('.') else x + '.' for x in partes)
    if origen.get('pagina_en_archivo') and (origen.get('paginas_en_archivo') or 1) > 1:
        c += f" Página {origen['pagina_en_archivo']}."
    if doc['url']:
        c += ' ' + doc['url'] + '.'
    if doc['licencia']:
        c += ' Licencia: ' + doc['licencia'] + '.'
    quien = f'revisada por {revisor}' if revisor else 'sin revisión humana'
    return c + f' Transcripción por OCR (Tesseract) {quien}, en {SITIO} ({EQUIPO}): {URL_SITIO}?p={nombre}.'


def cargar_correccion(nombre, pg):
    ruta = os.path.join(CORR, nombre + '.json')
    if not os.path.exists(ruta):
        return None
    c = leer(ruta)
    pal = c.get('palabras', [])
    if len(pal) != len(pg['palabras']) or any(a.get('ocr') != b['texto'] for a, b in zip(pal, pg['palabras'])):
        print(f'AVISO: docs/correcciones/{nombre}.json no coincide con el OCR actual de la página; se ignora.', file=sys.stderr)
        return None
    return c


def main():
    fuentes = leer(os.path.join(RAIZ, 'fuentes.json')) if os.path.exists(os.path.join(RAIZ, 'fuentes.json')) else {}
    nombres = leer(os.path.join(DATOS, 'indice.json'))['paginas']
    nombres = [n['nombre'] if isinstance(n, dict) else n for n in nombres]
    indice, todos, archivos_zip = [], [], {}
    registro = io.StringIO()
    w = csv.writer(registro, quoting=csv.QUOTE_ALL, lineterminator='\n')
    w.writerow(['pagina', 'archivo_origen', 'pagina_en_archivo', 'n', 'ocr', 'corregida', 'confianza', 'marca_auto', 'marca_final', 'x', 'y', 'ancho', 'alto'])
    for nombre in nombres:
        ruta = os.path.join(DATOS, nombre + '.json')
        if not os.path.exists(ruta):
            continue
        pg = leer(ruta)
        origen = pg.get('procedencia', {'archivo_origen': nombre})
        doc = documento(origen.get('archivo_origen', ''), fuentes)
        corr = cargar_correccion(nombre, pg)
        revisor = (corr or {}).get('revisor') or ''
        txt_ocr = texto(pg['palabras'], 'texto')
        escribir(os.path.join(DESC, 'textos', nombre + '_ocr.txt'), txt_ocr)
        archivos = {'imagen': f'paginas/{nombre}.jpg', 'datos_ocr': f'datos/{nombre}.json',
                    'texto_ocr': f'descargas/textos/{nombre}_ocr.txt', 'metadatos': f'descargas/metadatos/{nombre}.json'}
        revision = None
        if corr:
            txt_corr = texto(corr['palabras'], 'texto')
            escribir(os.path.join(DESC, 'textos', nombre + '_corregido.txt'), txt_corr)
            archivos['texto_corregido'] = f'descargas/textos/{nombre}_corregido.txt'
            archivos['correccion'] = f'correcciones/{nombre}.json'
            cambios = sum(p['texto'] != p['ocr'] for p in corr['palabras'])
            revision = {'revisor': revisor or None, 'fecha': corr.get('revisado'), 'palabras': len(corr['palabras']),
                        'corregidas': cambios, 'marcadas': sum(bool(p.get('marca_final')) for p in corr['palabras'])}
            for i, p in enumerate(corr['palabras']):
                if p.get('marca_auto') or p.get('marca_final') or p['texto'] != p['ocr']:
                    w.writerow([nombre, origen.get('archivo_origen'), origen.get('pagina_en_archivo') or '', i, p['ocr'], p['texto'],
                                round(p.get('conf', 0)), p.get('marca_auto') or '', p.get('marca_final') or '', *p['caja']])
        elif os.path.exists(os.path.join(DESC, 'textos', nombre + '_corregido.txt')):
            os.remove(os.path.join(DESC, 'textos', nombre + '_corregido.txt'))
        meta = {'nombre': nombre, 'enlace': f'{URL_SITIO}?p={nombre}', 'idioma': 'es',
                'documento': doc, 'licencias': licencias(doc),
                'cita_sugerida': cita(doc, nombre, origen, revisor),
                'procedencia': origen, 'revision': revision, 'archivos': archivos,
                'publicado_por': {'proyecto': SITIO, 'equipo': EQUIPO, 'sitio': URL_SITIO}}
        escribir(os.path.join(DESC, 'metadatos', nombre + '.json'), meta)
        todos.append(meta)
        indice.append({'nombre': nombre, 'titulo': doc['titulo'], 'fecha': doc['fecha'], 'archivo': doc['archivo'],
                       'licencia': doc['licencia'], 'url': doc['url'], 'archivo_origen': origen.get('archivo_origen'),
                       'pagina_en_archivo': origen.get('pagina_en_archivo'), 'corregida': bool(corr), 'revisor': revisor or None,
                       'palabras': len(pg['palabras']), 'corregidas': revision['corregidas'] if revision else 0, **archivos})
        archivos_zip[f'imagenes/{nombre}.jpg'] = os.path.join(DOCS, archivos['imagen'])
        archivos_zip[f'datos/{nombre}.json'] = ruta
        archivos_zip[f'textos/{nombre}_ocr.txt'] = os.path.join(DESC, 'textos', nombre + '_ocr.txt')
        archivos_zip[f'metadatos/{nombre}.json'] = os.path.join(DESC, 'metadatos', nombre + '.json')
        if corr:
            archivos_zip[f'textos/{nombre}_corregido.txt'] = os.path.join(DESC, 'textos', nombre + '_corregido.txt')
            archivos_zip[f'correcciones/{nombre}.json'] = os.path.join(CORR, nombre + '.json')

    escribir(os.path.join(DATOS, 'indice.json'), {'sitio': SITIO, 'paquete': 'descargas/' + PAQUETE, 'paginas': indice})

    corregidas = [m for m in todos if m['revision']]
    leeme = [f'{SITIO}: paquete del archivo', '',
             f'{len(todos)} página(s) pasadas a texto con OCR; {len(corregidas)} revisada(s) por personas.', '',
             'CONTENIDO',
             '  imagenes/       la imagen de cada página, tal como se muestra en la web',
             '  textos/         <página>_ocr.txt (OCR sin revisar) y <página>_corregido.txt (revisado)',
             '  datos/          cada palabra del OCR con su confianza, su posición y sus marcas',
             '  correcciones/   la revisión de cada página: forma del OCR y forma corregida de cada palabra',
             '  metadatos/      documento, procedencia, proceso y cita de cada página',
             '  metadatos.json  todo lo anterior en un solo archivo',
             '  registro_cambios.csv  palabras marcadas o corregidas en las páginas revisadas', '',
             'PÁGINAS Y CÓMO CITARLAS']
    for m in todos:
        o = m['procedencia']
        leeme.append(f"  {m['nombre']}  ←  {o.get('archivo_origen')}" + (f", página {o['pagina_en_archivo']}" if o.get('pagina_en_archivo') else '')
                     + (f"  (SHA-256 {o['sha256_origen']})" if o.get('sha256_origen') else ''))
        leeme.append('    ' + m['cita_sugerida'])
    leeme += ['', 'PROCESO',
              '  1. Los PDF se convierten en imágenes a 300 ppp con pdftoppm (Poppler).',
              '  2. Cada imagen pasa a gris, se amplía ×3 si mide menos de 1500 px y se le aplica autocontraste.',
              '  3. Tesseract 5 con los modelos tessdata_best spa + spa_old reconoce el texto (GitHub Actions).',
              '  4. Las palabras dudosas se marcan con la confianza y el diccionario Hunspell es_VE.',
              '  5. Personas marcan y corrigen las palabras en revisar.html; la corrección se guarda en correcciones/.',
              '  Versiones y parámetros exactos: campo "procedencia" de cada archivo en metadatos/.', '',
              'LICENCIAS',
              '  Documentos originales: la licencia de cada uno (campo "licencias" en metadatos/).',
              '  Transcripciones: CC BY 4.0, salvo que el original pida compartir igual (entonces, la misma del original).',
              '  Cita siempre la fuente original y Voces de Adentro (Pepi-Bolones): ' + URL_SITIO, '']
    textos_zip = {'LEEME.txt': '\n'.join(leeme), 'registro_cambios.csv': '﻿' + registro.getvalue(),
                  'metadatos.json': json.dumps({'sitio': SITIO, 'paginas': todos}, ensure_ascii=False, indent=1) + '\n'}
    os.makedirs(DESC, exist_ok=True)
    with zipfile.ZipFile(os.path.join(DESC, PAQUETE), 'w', zipfile.ZIP_DEFLATED) as z:
        def poner(nombre, datos):
            info = zipfile.ZipInfo('voces-de-adentro/' + nombre, date_time=(2000, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, datos)
        for k in sorted(textos_zip):
            poner(k, textos_zip[k].encode('utf-8'))
        for k in sorted(archivos_zip):
            with open(archivos_zip[k], 'rb') as f:
                poner(k, f.read())
    print(f'Publicado: {len(indice)} página(s), {len(corregidas)} revisada(s). Paquete en docs/descargas/{PAQUETE}')


if __name__ == '__main__':
    main()
