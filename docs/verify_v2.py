"""Verify the V2 supplement assets without rewriting the frozen V1 publication."""

import argparse
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree

from pypdf import PdfReader

from verify_learning import check_links, download_publication, file_hash, verify_remote_tag


SVG = '{http://www.w3.org/2000/svg}'
URL = re.compile(r'\]\((https://[^\s)]+)\)')


def load_pdf(path, item):
    if file_hash(path) != item['sha256']:
        raise ValueError(f'PDF digest mismatch: {path}')
    reader = PdfReader(path, strict=True)
    if len(reader.pages) != item['pages'] or not reader.outline:
        raise ValueError(f'PDF page/outline mismatch: {path}')
    pages = [page.extract_text() for page in reader.pages]
    if any(len(re.sub(r'\s', '', page)) < 100 for page in pages):
        raise ValueError(f'Unexpected empty page: {path}')
    return pages


def verify_svg(root, item):
    path = root / item['path']
    svg = ElementTree.fromstring(path.read_bytes())
    if (svg.tag != SVG+'svg' or len(svg.attrib.get('viewBox', '').split()) != 4
            or svg.find(SVG+'title') is None or file_hash(path) != item['sha256']):
        raise ValueError(f'Malformed or changed SVG: {path}')
    for element in svg.iter():
        if element.tag in {SVG+'script', SVG+'foreignObject', SVG+'image'}:
            raise ValueError(f'Unexpected active content: {path}')
        if any(key.lower().startswith('on') or key.endswith('href') for key in element.attrib):
            raise ValueError(f'Unexpected external SVG reference: {path}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, default=Path(__file__).resolve().parent.parent)
    root = parser.parse_args().project.resolve()
    manifest = json.loads((root/'docs/learning-assets.json').read_text(encoding='utf-8'))
    supplement = manifest['v2']
    if len(manifest['pdfs']) != 19 or sum(x['pages'] for x in manifest['pdfs']) != 243:
        raise ValueError('V1 publication inventory changed')
    lookups = []
    local_targets = []
    pdf_text = []
    figures = 0
    for chapter in supplement['chapters']:
        local_targets.append(chapter['markdown']['path'])
        path = root/chapter['markdown']['path']
        text = path.read_text(encoding='utf-8')
        if file_hash(path) != chapter['markdown']['sha256']:
            raise ValueError(f'Chapter source hash mismatch: {path}')
        refs = sorted(set(URL.findall(text)))
        if refs != chapter['references'] or any(not urlsplit(ref).hostname for ref in refs):
            raise ValueError(f'Chapter reference mismatch: {path}')
        lookups.extend(refs)
        svg_links = {f'{Path(chapter["markdown"]["path"]).parent.as_posix()}/{rel}' for rel in re.findall(r'\]\((figures/[^)]+\.svg)\)', text)}
        if len(svg_links) != 6 or svg_links != {x['path'] for x in chapter['svg']}:
            raise ValueError(f'Chapter SVG references mismatch: {path}')
        for svg in chapter['svg']:
            verify_svg(root,svg)
            figures += 1
        for experiment in chapter['experiments']:
            if file_hash(root/experiment['path']) != experiment['sha256']:
                raise ValueError(f'Experiment changed: {experiment["path"]}')
        pdf_text.extend(load_pdf(root/chapter['pdf']['path'],chapter['pdf']))
    if len(supplement['chapters']) != 4 or len(pdf_text) != 55:
        raise ValueError('Unexpected supplement extent')
    handbook = supplement['handbook']
    if handbook['storage'] != 'github_release' or handbook['pages'] != len(pdf_text):
        raise ValueError('Unexpected handbook storage or page count')
    verify_remote_tag(root,handbook['releaseTag'],handbook['sourceCommit'])
    with download_publication(handbook) as path:
        if load_pdf(path,handbook) != pdf_text:
            raise ValueError('Combined handbook differs from independent lectures')
    print(f'Release handbook: {len(pdf_text)} pages, bookmarks and every page match verified')
    check_links(root,local_targets)
    print(f'V2: 4 chapters, {len(pdf_text)} pages, {figures} SVGs, {len(set(lookups))} exact HTTPS references')


if __name__ == '__main__':
    main()
