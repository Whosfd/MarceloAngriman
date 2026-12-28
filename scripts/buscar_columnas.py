#!/usr/bin/env python3
"""Busca columnas nuevas de Marcelo Angriman en el Diario Río Negro y las agrega.

Revisa el sitemap de noticias (todas las secciones, últimos días), la portada
y la sección Opinión. Abre cada nota que todavía no revisó y la agrega a
data/columnas.json si la firma Marcelo Angriman. Las notas ya revisadas se
guardan en data/revisadas.json para no volver a abrirlas.
"""
import json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import agregar_columna as ac

FUENTES = [
    'https://www.rionegro.com.ar/news-sitemap.xml',
    'https://www.rionegro.com.ar/opinion/',
    'https://www.rionegro.com.ar/',
]
REVISADAS = ac.DATA.parent / 'revisadas.json'
FIRMA = re.compile(r'Marcelo\s+(Antonio\s+)?Angriman', re.I)
NOTA = re.compile(r'https://www\.rionegro\.com\.ar/(?:opinion/[a-z0-9\-]{12,}|(?:[a-z0-9\-]+/)*[a-z0-9\-]+-\d{6,})/?(?=["\'<\s])')


def bajar(url):
    req = urllib.request.Request(url, headers={'User-Agent': ac.UA})
    return urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')


def es_de_marcelo(url):
    try:
        texto = re.sub(r'<[^>]+>', ' ', bajar(url))
        return url, bool(FIRMA.search(texto))
    except Exception as e:
        print(f'No pude abrir {url}: {e}')
        return url, None


def main():
    conocidas = {c['url'].rstrip('/') for c in json.loads(ac.DATA.read_text(encoding='utf-8'))}
    revisadas = json.loads(REVISADAS.read_text()) if REVISADAS.exists() else []
    vistas = set(revisadas) | conocidas
    candidatas = []
    for f in FUENTES:
        try:
            page = bajar(f).replace('https://rionegro.com.ar/', 'https://www.rionegro.com.ar/')
        except Exception as e:
            print(f'No pude leer {f}: {e}')
            continue
        links = {u.rstrip('/') for u in NOTA.findall(page)}
        print(f'{f}: {len(links)} notas')
        candidatas += [u for u in sorted(links) if u not in vistas and u not in candidatas]
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(es_de_marcelo, candidatas))
    nuevas = [u + '/' for u, ok in res if ok]
    print(f'Revisadas {len(candidatas)} notas nuevas; de Marcelo Angriman: {len(nuevas)}')
    if os.environ.get('DETALLE'):
        for u, ok in res: print('   ', 'SI' if ok else '--', u)
    # Recordar las revisadas (las que no se pudieron abrir se reintentan)
    revisadas = (revisadas + [u for u, ok in res if ok is not None])[-5000:]
    REVISADAS.write_text(json.dumps(revisadas, indent=0) + '\n')
    if nuevas:
        ac.main(nuevas)


if __name__ == '__main__':
    main()
