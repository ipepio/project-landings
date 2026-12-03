#!/usr/bin/env python3
"""Build the bilingual landings and (optionally) the public copy for Payload."""
import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = 'https://ipepio.github.io/project-landings/'
PORTFOLIO = 'https://ipepio.dev/'
LANGS = ('es', 'en')
ACCENTS = {'nabla': '#b5c3ff', 'inkline': '#d2f984', 'pi-hub': '#9cecc9', 'pdf2md': '#ffcc9a'}
MARKS = {'nabla': '∇', 'inkline': '#', 'pi-hub': 'π', 'pdf2md': '↓'}
UI = {
    'es': {'skip': 'Ir al contenido', 'nav': 'Navegación principal', 'product': 'Producto',
           'architecture': 'Arquitectura', 'projects': 'Proyectos', 'case': 'Caso de estudio',
           'index': 'Herramientas que puedes explorar.', 'indexLead': 'Prueba una demo, descarga una app o mira cómo se construyó cada proyecto.',
           'resources': 'Pruébalo o sigue el código', 'browse': 'Ver proyecto', 'diagram': 'Fuente Mermaid', 'diagramFull': 'Ver diagrama completo',
           'downloadOutput': 'Descargar el .md de ejemplo'},
    'en': {'skip': 'Skip to content', 'nav': 'Main navigation', 'product': 'Product',
           'architecture': 'Architecture', 'projects': 'Projects', 'case': 'Case study',
           'index': 'Tools you can explore.', 'indexLead': 'Try a demo, download an app, or see how each project was built.',
           'resources': 'Try it or follow the code', 'browse': 'Explore project', 'diagram': 'Mermaid source', 'diagramFull': 'View full-size diagram',
           'downloadOutput': 'Download the example .md'},
}


def name_for(lang):
    return 'index.html' if lang == 'es' else 'en.html'


def path_for(lang):
    return '' if lang == 'es' else 'en.html'


def url_for(slug, lang):
    return f'{BASE}{slug + "/" if slug else ""}{path_for(lang)}'


def localizations(slug, lang):
    other = 'en' if lang == 'es' else 'es'
    current_path = url_for(slug, lang)
    other_path = url_for(slug, other)
    return (f'<link rel="canonical" href="{current_path}">\n'
            f'<link rel="alternate" hreflang="{lang}" href="{current_path}">\n'
            f'<link rel="alternate" hreflang="{other}" href="{other_path}">\n'
            f'<link rel="alternate" hreflang="x-default" href="{url_for(slug, "es")}">')


def layout(slug, lang, title, lead, body, css, cover=None):
    u = UI[lang]
    prefix = '../' if slug else './'
    icon = f'{prefix}media/{slug}-mark.png' if slug in ('nabla', 'inkline', 'pi-hub') else f'{prefix}media/site-mark.svg'
    meta_image = (f'\n  <meta property="og:image" content="{escape(cover)}">'
                  '\n  <meta name="twitter:card" content="summary_large_image">') if cover else ''
    return f'''<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#101114">
  <title>{escape(title)}</title>
  <meta name="description" content="{escape(lead)}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{escape(title)}">
  <meta property="og:description" content="{escape(lead)}">
  <meta property="og:url" content="{url_for(slug, lang)}">{meta_image}
  {localizations(slug, lang)}
  <link rel="icon" href="{icon}">
  <link rel="stylesheet" href="{prefix}{css}">
</head>
<body class="{'project ' + slug if slug else 'index'}">
<a class="skip" href="#content">{u['skip']}</a>
{body}
</body>
</html>
'''


def language_link(lang):
    if lang == 'es':
        return '<a class="language" href="./en.html" lang="en" hreflang="en">English</a>'
    return '<a class="language" href="./" lang="es" hreflang="es">Español</a>'


def mark(slug):
    if slug in ('nabla', 'inkline', 'pi-hub'):
        return f'<img class="mark" src="../media/{slug}-mark.png" width="28" height="28" alt="">'
    return f'<span class="mark mark-text" aria-hidden="true">{MARKS[slug]}</span>'


def link(text, href, css=''):
    style = f' class="{css}"' if css else ''
    arrow = '<span aria-hidden="true">↗</span>' if href.startswith('https://') else '<span aria-hidden="true">→</span>'
    return f'<a{style} href="{escape(href)}">{escape(text)} {arrow}</a>'


def workspace_panel(example):
    _, _, prompt, line, *items = example
    cards = ''.join(f'<div><dt>{escape(title)}</dt><dd>{escape(text)}</dd></div>' for title, text in zip(items[::2], items[1::2]))
    return (f'<div class="workspace-panel"><div class="prompt"><span aria-hidden="true">✦</span>'
            f'<div><strong>{escape(prompt)}</strong><p>{escape(line)}</p></div></div>'
            f'<dl class="workspace-tools">{cards}</dl></div>')


def inkline_panel(example):
    return ('<a class="demo-shot" href="https://inkline.ipepio.com/app/">'
            f'<img src="../media/inkline-demo.jpg" width="1250" height="768" alt="{escape(example[2])}">'
            '<span class="demo-play" aria-hidden="true">▶</span></a>')


def runtime_panel(example):
    phases = ''.join(f'<li><strong>{escape(title)}</strong><p>{escape(text)}</p></li>'
                     for title, text in zip(example[2:8:2], example[3:8:2]))
    services = ''.join(f'<span>{escape(s)}</span>' for s in example[8:])
    return f'<div class="runtime-panel"><div class="services">{services}</div><ol>{phases}</ol></div>'


def pdf_panel(example, lang):
    _, _, incoming, outgoing, pdf, alt = example
    converted = (HERE / 'media' / 'pdf2md-result.md').read_text(encoding='utf-8').strip()
    return f'''<div class="pdf-panel">
      <div class="pdf-input"><span class="mono">{escape(incoming)}</span>
        <img src="../media/pdf2md-fixture.png" width="810" height="194" alt="{escape(alt)}">
        {link(pdf, '../media/pdf2md-table.pdf', 'text-link')}</div>
      <div class="pdf-output"><span class="mono">{escape(outgoing)}</span><pre><code>{escape(converted)}</code></pre>
        <a class="text-link" href="../media/pdf2md-result.md" download>{UI[lang]['downloadOutput']}</a></div>
    </div>'''


def preview(item, lang):
    ex = item[lang]['example']
    builders = {'workspace': workspace_panel, 'inkline': inkline_panel, 'runtime': runtime_panel,
                'pdf': lambda x: pdf_panel(x, lang)}
    return f'''<figure class="product-frame" id="ejemplo">
      <div class="frame-bar"><strong>{escape(ex[0])}</strong><span class="version">{escape(item['version'])}</span></div>
      {builders[item['panel']](ex)}
      <figcaption>{escape(ex[1])}</figcaption>
    </figure>'''


def landing(slug, item, lang, css):
    u, p = UI[lang], item[lang]
    name = escape(item['name'])
    actions = ''.join(link(label, href, 'button primary' if i == 0 else 'button secondary') for i, (label, href) in enumerate(p['actions']))
    steps = ''.join(f'<li><span class="mono" aria-hidden="true">0{i}</span><h3>{escape(title)}</h3><p>{escape(desc)}</p></li>'
                    for i, (title, desc) in enumerate(p['steps'], 1))
    arch, arch_lead = p['architecture']
    facts = ''.join(f'<div><dt>{escape(title)}</dt><dd>{escape(text)}</dd></div>' for title, text in p['facts'])
    case = f'{PORTFOLIO}{lang}/projects/{slug}'
    resources = ''.join(f'<li>{link(label, href)}</li>' for label, href in p['resources'])
    body = f'''
<header><div class="wrap topbar">
  <a class="brand" href="./{path_for(lang)}">{mark(slug)}{name}</a>
  <nav aria-label="{u['nav']}"><a class="jump" href="#producto">{u['product']}</a><a class="jump" href="#arquitectura">{u['architecture']}</a>{language_link(lang)}<a href="{escape(item['repo'])}">GitHub <span aria-hidden="true">↗</span></a></nav>
</div></header>
<main id="content">
  <section class="wrap hero" aria-labelledby="headline">
    <div class="hero-copy"><p class="mono eyebrow">{escape(p['label'])}</p><h1 id="headline">{escape(p['headline'])}</h1>
      <p class="lead">{escape(p['lead'])}</p><div class="actions">{actions}</div>
      <p class="status"><span aria-hidden="true"></span>{escape(p['status'])}</p></div>
    {preview(item, lang)}
  </section>
  <section class="band" id="producto"><div class="wrap">
    <p class="mono eyebrow">01 / {u['product']}</p><h2>{escape(p['useTitle'])}</h2><ol class="steps">{steps}</ol>
  </div></section>
  <section class="wrap architecture" id="arquitectura">
    <div class="architecture-copy"><p class="mono eyebrow">02 / {u['architecture']}</p><h2>{escape(arch)}</h2>
      <p class="lead">{escape(arch_lead)}</p><dl class="facts">{facts}</dl></div>
    <figure class="architecture-figure">
      <img class="diagram" loading="lazy" src="./architecture-{lang}.svg" alt="{escape(arch_lead)}">
      <figcaption>{link(u['diagramFull'], './architecture-' + lang + '.svg', 'text-link')}{link(u['diagram'], './architecture-' + lang + '.mmd', 'text-link')}</figcaption>
    </figure>
  </section>
  <section class="band"><div class="wrap resources"><div><p class="mono eyebrow">03 / {name}</p><h2>{u['resources']}</h2></div>
    <ul>{resources}<li>{link(u['case'], case)}</li></ul></div></section>
</main>
<footer><div class="wrap"><span>{name} · Isaac Pepió</span>{link(u['projects'], '../' + path_for(lang))}</div></footer>'''
    return layout(slug, lang, f"{item['name']} — {p['label']}", p['lead'], body, css, item['cover'])


def index(projects, lang, css):
    u = UI[lang]
    cards = []
    for slug, project in projects.items():
        p = project[lang]
        cards.append(f'''<article class="index-card {slug}"><p class="mono eyebrow"><span aria-hidden="true">{MARKS[slug]}</span> {escape(p['label'])}</p>
         <h2>{escape(project['name'])}</h2><p>{escape(p['lead'])}</p>
         {link(u['browse'], './' + slug + '/' + path_for(lang), 'text-link')}</article>''')
    body = f'''
<header><div class="wrap topbar"><a class="brand" href="{PORTFOLIO}{lang}">Isaac Pepió</a><nav aria-label="{u['nav']}">{language_link(lang)}</nav></div></header>
<main id="content" class="wrap catalogue"><p class="mono eyebrow">{u['projects']} / Isaac Pepió</p><h1>{u['index']}</h1>
<p class="lead">{u['indexLead']}</p><div class="catalogue-grid">{''.join(cards)}</div></main>
<footer><div class="wrap"><span>Isaac Pepió</span>{link('Portfolio', PORTFOLIO + lang)}</div></footer>'''
    return layout('', lang, f"{u['projects']} — Isaac Pepió", u['indexLead'], body, css)


def diagram_task(task):
    renderer, slug, lang, out = task
    source = HERE / 'diagrams' / f'{slug}.{lang}.mmd'
    mdst = out / slug / f'architecture-{lang}.mmd'
    shutil.copyfile(source, mdst)
    config = {
        'startOnLoad': False, 'securityLevel': 'strict', 'theme': 'base',
        'deterministicIds': True, 'deterministicIDSeed': f'{slug}-{lang}',
        'flowchart': {'htmlLabels': False, 'nodeSpacing': 24, 'rankSpacing': 26, 'padding': 12},
        'themeVariables': {'darkMode': True, 'fontFamily': 'system-ui, sans-serif', 'fontSize': '16px',
                           'background': '#16181e', 'primaryColor': '#232631', 'primaryTextColor': '#f5f6f9',
                           'primaryBorderColor': ACCENTS[slug], 'lineColor': '#929ab1', 'edgeLabelBackground': '#16181e'},
    }
    with tempfile.TemporaryDirectory(prefix='landings-mermaid-') as tmp:
        config_path = Path(tmp) / 'config.json'
        config_path.write_text(json.dumps(config), encoding='utf-8')
        res = subprocess.run([str(renderer), '-i', str(mdst), '-o', str(out / slug / f'architecture-{lang}.svg'),
                              '-c', str(config_path), '-b', 'transparent', '-I', f'{slug}-{lang}'],
                             capture_output=True, text=True, timeout=90)
    if res.returncode:
        raise RuntimeError(f'Mermaid failed for {slug}/{lang}: {res.stderr.strip()}')


def build(out, renderer, cms_path=None):
    projects = json.loads((HERE / 'projects.json').read_text(encoding='utf-8'))
    cases = json.loads((HERE / 'cases.json').read_text(encoding='utf-8'))
    if set(projects) != set(cases) or set(projects) != set(ACCENTS):
        raise ValueError('Project slugs must match in projects.json, cases.json and ACCENTS.')
    out.mkdir(parents=True, exist_ok=True)
    (out / '.nojekyll').touch()
    css_source = (HERE / 'site.css').read_bytes()
    css = 'site.css?v=' + hashlib.sha256(css_source).hexdigest()[:10]
    (out / 'site.css').write_bytes(css_source)
    shutil.copytree(HERE / 'media', out / 'media', dirs_exist_ok=True)
    payload = {}
    tasks = []
    for slug, item in projects.items():
        (out / slug).mkdir(exist_ok=True)
        payload[slug] = {}
        for lang in LANGS:
            (out / slug / name_for(lang)).write_text(landing(slug, item, lang, css), encoding='utf-8')
            tasks.append((renderer, slug, lang, out))
            p = item[lang]
            md = (HERE / 'cases' / f'{slug}.{lang}.md').read_text(encoding='utf-8')
            src = (HERE / 'diagrams' / f'{slug}.{lang}.mmd').read_text(encoding='utf-8').strip()
            if md.count('{{ARCHITECTURE}}') != 1:
                raise ValueError(f'Expected one architecture marker for {slug}/{lang}.')
            payload[slug][lang] = {'shortDescription': p['lead'],
                                   'card': {'category': cases[slug]['card'][lang], 'tag': cases[slug]['card']['tag']},
                                   'hero': {'heroLayout': 'stacked', 'heroEyebrow': p['label'], 'heroLead': p['headline']},
                                   'longDescription': md.strip().replace('{{ARCHITECTURE}}', f'```mermaid\n{src}\n```')}
    for lang in LANGS:
        (out / name_for(lang)).write_text(index(projects, lang, css), encoding='utf-8')
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(diagram_task, tasks))
    if cms_path:
        cms_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--mermaid', type=Path, default=HERE / 'node_modules/.bin/mmdc', help='Path to Mermaid CLI.')
    parser.add_argument('--cms', type=Path, help='Also export the public Payload copy as JSON.')
    args = parser.parse_args()
    if not args.mermaid.is_file():
        parser.error('Mermaid CLI not found; run npm ci or pass --mermaid.')
    build(args.output.resolve(), args.mermaid.absolute(), args.cms)
