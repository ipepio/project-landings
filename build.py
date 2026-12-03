#!/usr/bin/env python3
"""Build the public static pages; no dependencies, credentials, or network."""
import argparse
import json
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = 'https://ipepio.github.io/project-landings/'


def page(lang, title, description, canonical, body, slug=''):
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(description)}">
<link rel="canonical" href="{canonical}">
<link rel="stylesheet" href="{'../' if slug else './'}site.css">
{f'<link rel="alternate" hreflang="es" href="{BASE}{slug}/"><link rel="alternate" hreflang="en" href="{BASE}{slug}/en.html">' if slug else ''}
</head>
<body class="{slug}">{body}</body>
</html>
'''


def landing(slug, item, lang):
    p = item[lang]
    es = lang == 'es'
    other = './en.html' if es else './'
    name = escape(item['name'])
    repo = escape(item['repo'])
    action = escape(item['action'])
    steps = ''.join(f'<li class="step"><h3>{escape(k)}</h3><p>{escape(v)}</p></li>' for k, v in p['flow'])
    cards = ''.join(f'<article class="card"><h3>{escape(k)}</h3><p>{escape(v)}</p></article>' for k, v in p['details'])
    body = f'''
<a class="skip" href="#content">{'Ir al contenido' if es else 'Skip to content'}</a>
<header><div class="wrap bar"><a href="./{'en.html' if not es else ''}" class="brand">{name}</a><nav aria-label="{'Navegación' if es else 'Navigation'}"><a href="{other}" lang="{'en' if es else 'es'}" hreflang="{'en' if es else 'es'}">{'English' if es else 'Español'}</a><a href="{repo}">GitHub ↗</a></nav></div></header>
<main id="content">
<section class="wrap hero"><div><p class="kicker">{escape(p['label'])}</p><h1>{escape(p['headline'])}</h1><p class="lead">{escape(p['intro'])}</p><div class="actions"><a class="button primary" href="{action}">{escape(p['cta'])} ↗</a>{f'<a class="button" href="{repo}">{"Código fuente" if es else "Source code"}</a>' if repo != action else ''}</div></div>
<figure class="diagram"><figcaption><strong>{escape(p['flowTitle'])}</strong><span class="stamp">{escape(item['signal'])}</span></figcaption><ol>{steps}</ol></figure></section>
<section class="wrap features"><h2>{'Bajo el capó' if es else 'Under the hood'}</h2><div class="grid">{cards}</div></section>
</main>
<footer><div class="wrap"><span>{name} · Isaac Pepió</span><a href="https://ipepio.dev/{lang}/projects/{slug}">{'Caso de estudio' if es else 'Case study'} ↗</a><a href="../">{'Más proyectos' if es else 'More projects'}</a></div></footer>
'''
    return page(lang, f"{item['name']} — {p['label']}", p['intro'], f"{BASE}{slug}/{'' if es else 'en.html'}", body, slug)


def build(out):
    projects = json.loads((HERE / 'projects.json').read_text(encoding='utf-8'))
    out.mkdir(parents=True, exist_ok=True)
    (out / '.nojekyll').touch()
    (out / 'site.css').write_bytes((HERE / 'site.css').read_bytes())
    cards = []
    for slug, project in projects.items():
        href = './' + slug + '/'
        if slug == 'inkline':
            href = project['action']
        else:
            (out / slug).mkdir(exist_ok=True)
            for lang, name in [('es', 'index.html'), ('en', 'en.html')]:
                (out / slug / name).write_text(landing(slug, project, lang), encoding='utf-8')
        cards.append(f'<article class="card"><h3><a href="{escape(href)}">{escape(project["name"])} ↗</a></h3><p>{escape(project["es"]["intro"])}</p></article>')
    body = '<main class="wrap features"><p class="kicker">Isaac Pepió · Portfolio</p><h1>Proyectos de producto.</h1><div class="grid">' + ''.join(cards) + '</div></main>'
    (out / 'index.html').write_text(page('es', 'Proyectos — Isaac Pepió', 'Nabla, Inkline, pi-hub y pdf2md.', BASE, body), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    build(parser.parse_args().output)
