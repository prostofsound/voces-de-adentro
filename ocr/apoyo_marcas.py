import unicodedata
from spylls.hunspell import Dictionary

def sin_tildes(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')

PUNT = '.,;:()[]¿?¡!«»"“”\'‘’'
TILDE = {'a': 'á', 'e': 'é', 'i': 'í', 'o': 'ó', 'u': 'ú'}

def limpiar(w):
    return w.strip(PUNT)

def en_diccionario(palabra, dic):
    """Busca la palabra sin importar mayúsculas ni tildes (fué = fue, leida = leída, á = a)."""
    base = sin_tildes(palabra.lower())
    candidatas = {palabra, palabra.lower(), base, base.capitalize()}
    for i, c in enumerate(base):
        if c in TILDE:
            con = base[:i] + TILDE[c] + base[i+1:]
            candidatas |= {con, con.capitalize()}
    return any(dic.lookup(c) for c in candidatas)

def marcar(palabras, umbral, dic, permitidas, sospechosas):
    """Pone en cada palabra p['marca'] = 'roja', 'naranja' o None, y p['motivo']."""
    n = len(palabras)
    unida = [None] * n   # palabras cortadas con guion al final de la línea
    for i, p in enumerate(palabras):
        t = limpiar(p['texto'])
        if t.endswith('-') and i + 1 < n and palabras[i+1]['linea'] != p['linea']:
            unida[i] = unida[i+1] = t[:-1] + limpiar(palabras[i+1]['texto'])
    for i, p in enumerate(palabras):
        t = unida[i] or limpiar(p['texto']).rstrip('-')
        k = sin_tildes(t.lower())
        p['marca'], p['motivo'], p['fuera'], p['mayus'] = None, '', False, False
        if not any(ch.isalpha() for ch in k) or any(ch.isdigit() for ch in k):
            continue   # números, ordinales y signos sueltos no se revisan
        sospechosa = k in sospechosas
        fuera = sospechosa or (k not in permitidas and not en_diccionario(t, dic))
        baja = p['conf'] < umbral
        p['fuera'], p['mayus'] = fuera, t[:1].isupper()
        if fuera and baja:
            p['marca'], p['motivo'] = 'roja', 'confianza baja y no está en el diccionario'
        elif fuera and not t[:1].isupper():
            p['marca'], p['motivo'] = 'naranja', 'palabra sospechosa' if sospechosa else 'no está en el diccionario'
    return palabras
