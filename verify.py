#!/usr/bin/env python3
"""Check the built site and the generated Payload asset without using the network."""
import argparse
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.heading_count = 0
        self.ids = set()
        self.urls = []
        self.lang = None
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, raw):
        a = dict(raw)
        self.heading_count += (tag == 'h1')
        if 'id' in a:
            if a['id'] in self.ids:
                raise ValueError(f'Duplicate id: {a["id"]}')
            self.ids.add(a['id'])
        if tag in ('a', 'link') and a.get('href'):
            self.urls.append(a['href'])
        if tag == 'img':
            if 'alt' not in a:
                raise ValueError(f'Missing alt on {a.get("src")}')
            self.urls.append(a['src'])
        if tag == 'html':
            self.lang = a.get('lang')


def verify(root, cms_file=None):
    paths = sorted(root.rglob('*.html'))
    pages = {p: Page(p) for p in paths}
    assert len(pages) == 10, 'Expected two catalogues and eight landings.'
    for path, page in pages.items():
        assert page.heading_count == 1, path
        assert page.lang == ('en' if path.name == 'en.html' else 'es'), path
        for url in page.urls:
            link = urlsplit(url)
            if link.scheme or link.netloc:
                assert link.scheme == 'https' and link.netloc, (path, url)
                continue
            target = (path.parent / unquote(link.path)).resolve() if link.path else path
            if target.is_dir():
                target = target / 'index.html'
            assert target.is_relative_to(root) and target.is_file(), (path, url)
            if link.fragment:
                assert target in pages and link.fragment in pages[target].ids, (path, url)
    sources = sorted(root.glob('*/architecture-*.mmd'))
    assert len(sources) == 8
    for source in sources:
        svg = ElementTree.parse(source.with_suffix('.svg')).getroot()
        assert svg.tag.endswith('}svg') and svg.get('viewBox'), source
        assert svg.get('aria-roledescription') in ('flowchart-v2', 'flowchart'), source
    if cms_file:
        cases = json.loads(cms_file.read_text(encoding='utf-8'))
        assert set(cases) == {s.parent.name for s in sources}
        for source in sources:
            lang = source.stem.removeprefix('architecture-')
            description = cases[source.parent.name][lang]['longDescription']
            assert description.count('```mermaid\n') == 1 and '{{ARCHITECTURE}}' not in description
            assert f'```mermaid\n{source.read_text().strip()}\n```' in description
    assert (root / 'media/pdf2md-table.pdf').read_bytes().startswith(b'%PDF-')
    assert '| Gamma | 120 | revisar |' in (root / 'media/pdf2md-result.md').read_text(encoding='utf-8')
    print(f'{len(pages)} HTML pages, {len(sources)} real Mermaid SVGs, all local assets and links valid.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--cms', type=Path)
    args = parser.parse_args()
    verify(args.output.resolve(), args.cms)
