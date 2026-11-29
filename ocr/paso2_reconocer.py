"""OCR de las páginas en originales/ y un JSON por página en docs/datos/ para la página de revisión.

Uso:  python ocr/paso2_reconocer.py [--todas] [--ver]
Al final ejecuta ocr/paso3_publicar.py (índice, textos, metadatos y paquete de descarga).
Sin --todas solo procesa las páginas que aún no tienen JSON.
Con --ver abre la página de revisión en el navegador al terminar.
"""
import argparse, csv, hashlib, io, json, os, subprocess, sys, time
from PIL import Image, ImageOps
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from apoyo_marcas import Dictionary, marcar, sin_tildes

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(RAIZ, 'ocr', 'config.json'), encoding='utf-8'))
ENTRADA = os.path.join(RAIZ, 'originales')
DATOS = os.path.join(RAIZ, 'docs', 'datos')
PAGINAS = os.path.join(RAIZ, 'docs', 'paginas')
EXT = ('.jpg', '.jpeg', '.png', '.tif', '.tiff')

def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, 'rb') as f:
        for bloque in iter(lambda: f.read(1 << 20), b''):
            h.update(bloque)
    return h.hexdigest()

def version(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True)
        return (r.stdout or r.stderr).strip().splitlines()[0]
    except Exception:
        return None

def listar_paginas():
    """Devuelve [(nombre_base, abrir_imagen, origen)] incluyendo cada página de los PDF a 300 dpi."""
    for nombre in sorted(os.listdir(ENTRADA)):
        ruta = os.path.join(ENTRADA, nombre)
        base, ext = os.path.splitext(nombre)
        if ext.lower() in EXT:
            yield base, lambda r=ruta: Image.open(r), {'archivo_origen': nombre, 'pagina_en_archivo': None,
                                                       'paginas_en_archivo': 1, 'conversion': 'imagen original'}
        elif ext.lower() == '.pdf':
            from pdf2image import convert_from_path, pdfinfo_from_path
            n = pdfinfo_from_path(ruta)['Pages']
            for i in range(1, n + 1):
                # PDF de una sola página: la página se llama como el archivo; si tiene varias, se numeran (-001, -002…)
                yield (base if n == 1 else f'{base}-{i:03d}', lambda r=ruta, i=i: convert_from_path(r, dpi=300, first_page=i, last_page=i)[0],
                       {'archivo_origen': nombre, 'pagina_en_archivo': i, 'paginas_en_archivo': n,
                        'conversion': f'pdftoppm ({version(["pdftoppm", "-v"])}) a 300 ppp'})

def preparar(im, escala, ruta_salida):
    im = im.convert('L')
    if escala != 1:
        im = im.resize((int(im.width * escala), int(im.height * escala)), Image.LANCZOS)
    im = ImageOps.autocontrast(im, cutoff=1)
    im.info.pop('icc_profile', None)
    im.save(ruta_salida, dpi=(300, 300))

def ocr_palabras(ruta, escala):
    tessdata = os.path.join(RAIZ, CFG['tessdata'])
    r = subprocess.run(['tesseract', ruta, '-', '--tessdata-dir', tessdata, '-l', CFG['idiomas'],
                        '-c', 'tessedit_create_tsv=1'], capture_output=True, text=True, check=True)
    palabras = []
    for f in csv.DictReader(io.StringIO(r.stdout), delimiter='\t', quoting=csv.QUOTE_NONE):
        texto = (f.get('text') or '').strip()
        if f['level'] != '5' or not texto:
            continue
        palabras.append({'texto': texto, 'conf': round(float(f['conf']), 1),
                         'linea': [int(f['block_num']), int(f['par_num']), int(f['line_num'])],
                         'caja': [int(f[k]) / escala for k in ('left', 'top', 'width', 'height')]})
    return palabras

def guardar_json(ruta, d):
    """JSON legible: una palabra por línea."""
    cab = {k: v for k, v in d.items() if k != 'palabras'}
    lineas = [json.dumps(p, ensure_ascii=False) for p in d['palabras']]
    txt = json.dumps(cab, ensure_ascii=False, indent=1)[:-2] + ',\n "palabras": [\n  ' + ',\n  '.join(lineas) + '\n ]\n}\n'
    json.loads(txt)
    with open(ruta, 'w', encoding='utf-8') as f:
        f.write(txt)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--todas', action='store_true')
    ap.add_argument('--forzar', action='store_true', help='rehacer también las páginas ya revisadas (sus correcciones dejarán de valer)')
    ap.add_argument('--ver', action='store_true', help='abrir la página de revisión al terminar')
    args = ap.parse_args()
    os.makedirs(DATOS, exist_ok=True); os.makedirs(PAGINAS, exist_ok=True)
    ruta_dic = os.path.join(RAIZ, CFG['diccionario'])
    if not os.path.exists(ruta_dic + '.dic'):
        sys.exit('Falta el diccionario. Ejecuta primero: python ocr/paso1_preparar.py')
    if not os.path.exists(os.path.join(RAIZ, CFG['tessdata'], 'spa.traineddata')):
        sys.exit('Faltan los modelos de Tesseract. Ejecuta primero: python ocr/paso1_preparar.py')
    dic = Dictionary.from_files(ruta_dic)
    with open(os.path.join(RAIZ, 'ocr', 'palabras_permitidas.txt'), encoding='utf-8') as f:
        permitidas = {sin_tildes(l.strip().lower()) for l in f if l.strip() and not l.startswith('#')}
    sospechosas = set(CFG['sospechosas'])
    indice = []
    motor = version(['tesseract', '--version'])
    huellas = {}
    for base, abrir, origen in listar_paginas():
        indice.append(base)
        destino = os.path.join(DATOS, base + '.json')
        if os.path.exists(destino) and not args.todas:
            continue
        if os.path.exists(destino) and os.path.exists(os.path.join(RAIZ, 'docs', 'correcciones', base + '.json')) and not args.forzar:
            print(f'{base}: ya está revisada; no se rehace su OCR (usa --forzar para rehacerla)')
            continue
        t = time.time()
        im = abrir().convert('RGB')
        escala = (3 if im.width < 1500 else 1) if CFG['ampliacion'] == 'auto' else CFG['ampliacion']
        tmp = os.path.join('/tmp', base + '_prep.png')
        preparar(im, escala, tmp)
        palabras = ocr_palabras(tmp, escala)
        os.remove(tmp)
        marcar(palabras, CFG['umbral'], dic, permitidas, sospechosas)
        # imagen para la web (reducida si es muy grande) y cajas en esa escala
        f = min(1, CFG['ancho_max_web'] / im.width)
        web = im.resize((round(im.width * f), round(im.height * f)), Image.LANCZOS) if f < 1 else im
        web.save(os.path.join(PAGINAS, base + '.jpg'), quality=88)
        for p in palabras:
            p['caja'] = [round(v * f) for v in p['caja']]
        ruta_origen = os.path.join(ENTRADA, origen['archivo_origen'])
        huellas.setdefault(ruta_origen, sha256(ruta_origen))
        procedencia = dict(origen, sha256_origen=huellas[ruta_origen], ancho_original=im.width, alto_original=im.height,
                           ocr={'fecha': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'motor': motor,
                                'modelos': 'tessdata_best ' + CFG['idiomas'], 'ampliacion': escala,
                                'preprocesado': 'escala de grises, ampliación y autocontraste (1 %)',
                                'diccionario': 'Hunspell es_VE (LibreOffice), sin distinguir tildes',
                                'umbral': CFG['umbral'], 'sospechosas': CFG['sospechosas'],
                                'herramienta': 'ocr/paso2_reconocer.py' + (' en GitHub Actions' if os.environ.get('GITHUB_ACTIONS') else ' (local)')})
        guardar_json(destino, {'nombre': base, 'imagen': f'paginas/{base}.jpg', 'ancho': web.width,
                               'alto': web.height, 'umbral': CFG['umbral'], 'procedencia': procedencia,
                               'palabras': palabras})
        rojas = sum(p['marca'] == 'roja' for p in palabras); nar = sum(p['marca'] == 'naranja' for p in palabras)
        print(f'{base}: {len(palabras)} palabras, {rojas} rojas, {nar} naranjas, {time.time()-t:.1f} s')
    json.dump({'paginas': indice}, open(os.path.join(DATOS, 'indice.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'{len(indice)} página(s) con OCR.')
    import paso3_publicar as publicar
    publicar.main()
    if args.ver:
        ver()

def ver(puerto=8000):
    import functools, http.server, webbrowser
    manejador = functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.path.join(RAIZ, 'docs'))
    servidor = http.server.ThreadingHTTPServer(('127.0.0.1', puerto), manejador)
    url = f'http://localhost:{puerto}/'
    print(f'Página de revisión en {url}  (Ctrl+C para cerrar)')
    webbrowser.open(url)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass

if __name__ == '__main__':
    main()
