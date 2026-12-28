#!/usr/bin/env python3
"""Busca columnas nuevas de Marcelo Angriman en el Diario Río Negro y las agrega.

Para no perder ninguna, junta links de varias fuentes del diario:
  - los sitemaps diarios (todas las notas publicadas cada día, últimos DIAS días)
  - el sitemap de noticias, la portada, la sección Opinión y la página de autor
Abre cada nota de Opinión que todavía no revisó y la agrega a data/columnas.json
si la firma Marcelo Angriman. Las notas ya revisadas quedan en
data/revisadas.json para no volver a abrirlas.

Si la mayoría de las fuentes falla, el proceso termina con error para que
GitHub avise por mail.

PROBAR=1: no guarda nada; muestra qué columnas de Marcelo encuentra en las
fuentes, aunque ya estén en la web (sirve para comprobar que funciona).
"""
import datetime as dt, json, os, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import agregar_columna as ac

BASE = 'https://www.rionegro.com.ar'
DIAS = int(os.environ.get('DIAS') or 10)
REVISADAS = ac.DATA.parent / 'revisadas.json'
PROBAR = bool(os.environ.get('PROBAR'))
DETALLE = bool(os.environ.get('DETALLE'))

# Firma de la columna: en los metadatos del autor o en el texto ("Por Marcelo Angriman")
FIRMA = [
    re.compile(r'<meta[^>]+name="author"[^>]+content="[^"]*Angriman', re.I),
    re.compile(r'"author"\s*:\s*\{[^}]*"name"\s*:\s*"[^"]*Angriman', re.I),
    re.compile(r'Por\s+(?:<[^>]+>\s*)*Marcelo\s+(?:Antonio\s+)?Angriman', re.I),
]
# Links de notas de Opinión (con o sin número al final)
NOTA = re.compile(r'https://www\.rionegro\.com\.ar/(?:opinion|debates)/(?:[a-z0-9\-]+/)?[a-z0-9\-]{12,}/?(?=["\'<\s])')
NO_NOTAS = {'/opinion/debates/', '/opinion/editorial/'}


def bajar(url, intentos=3):
    for i in range(intentos):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': ac.UA})
            return urllib.request.urlopen(req, timeout=40).read().decode('utf-8', 'replace')
        except Exception as e:
            if getattr(e, 'code', None) == 404 or i == intentos - 1:
                raise
            time.sleep(5 * (i + 1))


def fuentes():
    hoy = dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).date()
    for d in range(DIAS):
        f = hoy - dt.timedelta(days=d)
        yield f'{BASE}/sitemap.xml?yyyy={f.year}&mm={f.month:02d}&dd={f.day:02d}'
    yield f'{BASE}/news-sitemap.xml'
    yield f'{BASE}/opinion/'
    yield f'{BASE}/opinion/page/2/'
    yield f'{BASE}/autor/marcelo-angriman/'
    yield f'{BASE}/'


def es_de_marcelo(url):
    try:
        html = bajar(url)
        return url, any(f.search(html) for f in FIRMA)
    except Exception as e:
        print(f'No pude abrir {url}: {e}')
        return url, None


def main():
    conocidas = {c['url'].rstrip('/') for c in json.loads(ac.DATA.read_text(encoding='utf-8'))}
    revisadas = json.loads(REVISADAS.read_text()) if REVISADAS.exists() else []
    vistas = set() if PROBAR else set(revisadas) | conocidas
    candidatas, ok, fallas = [], 0, []
    for f in fuentes():
        try:
            page = bajar(f).replace('https://rionegro.com.ar/', BASE + '/')
            ok += 1
        except Exception as e:
            fallas.append(f'{f}: {e}')
            continue
        links = {u.rstrip('/') for u in NOTA.findall(page)
                 if u.replace(BASE, '').rstrip('/') + '/' not in NO_NOTAS}
        print(f'{f}: {len(links)} notas de Opinión')
        candidatas += [u for u in sorted(links) if u not in vistas and u not in candidatas]
    for x in fallas:
        print('No pude leer', x)

    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(es_de_marcelo, candidatas))
    deMarcelo = [u for u, es in res if es]
    print(f'Revisadas {len(candidatas)} notas; de Marcelo Angriman: {len(deMarcelo)}')
    if DETALLE or PROBAR:
        for u in deMarcelo:
            print('   ', 'ya en la web' if u in conocidas else 'NUEVA', u)

    if not PROBAR:
        nuevas = [u + '/' for u in deMarcelo if u not in conocidas]
        # Recordar las revisadas que no son de él (las que fallaron se reintentan)
        revisadas = (revisadas + [u for u, es in res if es is False])[-8000:]
        REVISADAS.write_text(json.dumps(revisadas, indent=0) + '\n')
        if nuevas:
            ac.main(nuevas)

    total = ok + len(fallas)
    if ok < total / 2:
        sys.exit(f'Fallaron {len(fallas)} de {total} fuentes del diario')


if __name__ == '__main__':
    main()
