#!/usr/bin/env python3
"""Busca columnas nuevas de Marcelo Angriman en el Diario Río Negro y las agrega.

Revisa la portada de la sección Opinión (y el sitemap de noticias si existe),
abre cada nota que todavía no está en data/columnas.json y la agrega si la firma
Marcelo Angriman.
"""
import json, os, re, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import agregar_columna as ac

FUENTES = [
    'https://www.rionegro.com.ar/opinion/',
    'https://www.rionegro.com.ar/news-sitemap.xml',
    'https://www.rionegro.com.ar/sitemap-news.xml',
]
FIRMA = re.compile(r'Marcelo\s+(Antonio\s+)?Angriman', re.I)


def bajar(url):
    req = urllib.request.Request(url, headers={'User-Agent': ac.UA})
    return urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')


def main():
    conocidas = {c['url'].rstrip('/') for c in json.loads(ac.DATA.read_text(encoding='utf-8'))}
    candidatas = []
    for f in FUENTES:
        try:
            page = bajar(f)
        except Exception as e:
            print(f'No pude leer {f}: {e}')
            continue
        links = re.findall(r'https://www\.rionegro\.com\.ar/opinion/[a-z0-9\-]+-\d+/?', page)
        links += ['https://www.rionegro.com.ar' + p for p in re.findall(r'href="(/opinion/[a-z0-9\-]+-\d+/?)"', page)]
        print(f'{f}: {len(set(links))} notas de opinión')
        if os.environ.get('DETALLE'):
            for u in sorted(set(links)): print('   ', u)
        for u in links:
            u = u if u.endswith('/') else u + '/'
            if u.rstrip('/') not in conocidas and u not in candidatas:
                candidatas.append(u)
    nuevas = []
    for u in candidatas:
        try:
            page = bajar(u)
        except Exception as e:
            print(f'No pude abrir {u}: {e}')
            continue
        # La firma aparece como "Por Marcelo Antonio Angriman" en el cuerpo de la nota
        if FIRMA.search(re.sub(r'<[^>]+>', ' ', page)):
            nuevas.append(u)
    print(f'Revisadas {len(candidatas)} notas nuevas; de Marcelo Angriman: {len(nuevas)}')
    if nuevas:
        ac.main(nuevas)


if __name__ == '__main__':
    main()
