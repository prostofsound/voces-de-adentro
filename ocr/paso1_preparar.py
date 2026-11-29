"""Descarga (una sola vez) los modelos de Tesseract y el diccionario de español.

Uso:  python ocr/paso1_preparar.py
"""
import os, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVOS = {
    'tessdata/spa.traineddata': 'https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/spa.traineddata',
    'tessdata/spa_old.traineddata': 'https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/spa_old.traineddata',
    'tessdata/osd.traineddata': 'https://raw.githubusercontent.com/tesseract-ocr/tessdata_best/main/osd.traineddata',
    'diccionario/es_VE.dic': 'https://raw.githubusercontent.com/LibreOffice/dictionaries/master/es/es_VE.dic',
    'diccionario/es_VE.aff': 'https://raw.githubusercontent.com/LibreOffice/dictionaries/master/es/es_VE.aff',
}

for destino, url in ARCHIVOS.items():
    ruta = os.path.join(RAIZ, destino)
    if os.path.exists(ruta) and os.path.getsize(ruta) > 1000:
        print(f'ya está: {destino}')
        continue
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    print(f'descargando {destino}…')
    urllib.request.urlretrieve(url, ruta)
print('Listo. Ahora: python ocr/paso2_reconocer.py --ver')
