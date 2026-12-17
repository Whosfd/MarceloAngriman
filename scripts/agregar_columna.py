#!/usr/bin/env python3
"""Agrega columnas del Diario Río Negro a data/columnas.json.

Uso: python3 scripts/agregar_columna.py URL [URL ...]
Lee el título y la fecha de publicación de la página de cada nota.
"""
import html, json, re, sys, urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / 'data' / 'columnas.json'
UA = 'Mozilla/5.0 (compatible; sitio-marcelo-angriman/1.0)'


def meta(page, *names):
    for n in names:
        for pat in (rf'<meta[^>]+(?:property|name)=["\']{re.escape(n)}["\'][^>]*content=["\']([^"\']+)',
                    rf'<meta[^>]+content=["\']([^"\']+)["\'][^>]*(?:property|name)=["\']{re.escape(n)}["\']'):
            m = re.search(pat, page, re.I)
            if m:
                return html.unescape(m.group(1)).strip()
    return None


def datos(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    page = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')
    titulo = meta(page, 'og:title', 'twitter:title')
    if not titulo:
        m = re.search(r'<title>(.*?)</title>', page, re.S | re.I)
        titulo = html.unescape(m.group(1)).strip() if m else None
    if titulo:
        titulo = re.sub(r'\s*[|\-–]\s*(Diario )?R[ií]o Negro.*$', '', titulo).strip()
    fecha = meta(page, 'article:published_time', 'datePublished', 'publish-date')
    if not fecha:
        m = re.search(r'"datePublished"\s*:\s*"([^"]+)"', page)
        fecha = m.group(1) if m else None
    m = re.match(r'(\d{4}-\d{2}-\d{2})', fecha or '')
    if not titulo or not m:
        raise SystemExit(f'No pude leer título o fecha de {url}')
    return titulo, m.group(1)


def main(urls):
    cols = json.loads(DATA.read_text(encoding='utf-8'))
    conocidas = {c['url'].rstrip('/') for c in cols}
    nuevas = []
    for url in urls:
        url = url.strip().split('?')[0].split('#')[0]
        if not re.match(r'^https://(www\.)?rionegro\.com\.ar/', url):
            print(f'Salteo (no es del Diario Río Negro): {url}')
            continue
        if url.rstrip('/') in conocidas:
            print(f'Ya estaba: {url}')
            continue
        titulo, fecha = datos(url)
        cols.append({'titulo': titulo, 'url': url, 'fecha': fecha, 'anio': fecha[:4]})
        conocidas.add(url.rstrip('/'))
        nuevas.append(f'{fecha} · {titulo}')
        print(f'Agregada: {fecha} · {titulo}')
    cols.sort(key=lambda c: c.get('fecha') or '0000', reverse=True)
    DATA.write_text(json.dumps(cols, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    return nuevas


if __name__ == '__main__':
    if sys.argv[1:2] == ['--probar']:
        for u in re.findall(r'https?://[^\s<>"\')]+', ' '.join(sys.argv[2:])):
            print('Prueba:', *datos(u))
        raise SystemExit
    urls = [u for a in sys.argv[1:] for u in re.findall(r'https?://[^\s<>"\')]+', a)]
    if not urls:
        raise SystemExit('Pasá al menos un link.')
    main(urls)
