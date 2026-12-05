"""Verify the frozen reader files, their links, and the exact remote archive tag."""

import argparse
from contextlib import contextmanager
from hashlib import file_digest
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import quote, unquote, urlsplit
from urllib.request import Request, urlopen
from zipfile import ZipFile

from pypdf import PdfReader


LINK = re.compile(r'(?P<image>!?)\[[^\]\n]*\]\(\s*(?:<(?P<wrapped>[^>\n]*)>|(?P<plain>[^\s)]+))(?:\s+["\'][^\n]*?["\'])?\s*\)')
DEFINITION = re.compile(r'^\s*\[[^]\n]+\]:\s*(?:<([^>]+)>|(\S+))', re.M)
HTML_SOURCE = re.compile(r'(?P<attr>href|src)\s*=\s*["\']([^"\']+)["\']')
REPOSITORY = 'miku-wwl/aws-cloudops'


def paragraphs(text):
    for number, line in enumerate(text.splitlines(), 1):
        yield number, line


def local_target(source, dest):
    parsed = urlsplit(dest)
    if parsed.scheme or parsed.netloc or not parsed.path:
        return None
    if re.match(r'^\.\./\.\./(?:actions|releases|issues|pull)(?:/|$)',dest):
        return None
    path = unquote(parsed.path)
    return (source.parent / path).resolve()


def check_links(root, file_names):
    reference_count = 0
    errors = []
    for name in file_names:
        source = root / name
        document = source.read_text(encoding='utf-8-sig')
        marker = None
        for number,line in paragraphs(document):
            fence = re.match(r'^\s*(`{3,}|~{3,})',line)
            if fence:
                starter = fence[1][0]
                marker = None if starter==marker else starter if marker is None else marker
                continue
            if marker:
                continue
            targets = [m['wrapped'] or m['plain'] for m in LINK.finditer(line)]
            targets += [a or b for a,b in DEFINITION.findall(line)]
            targets += [url for _, url in HTML_SOURCE.findall(line)]
            for target in targets:
                resolved = local_target(source,target)
                if resolved is None:
                    continue
                reference_count += 1
                if not resolved.is_relative_to(root) or not resolved.exists():
                    errors.append(f'{name}:{number}: {target}')
    if errors:
        raise ValueError('Missing Markdown target(s):\n'+'\n'.join(errors))
    return reference_count


def file_hash(path):
    with path.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()


def verify_remote_tag(root, tag, source):
    ref = f'refs/tags/{tag}^{{}}'
    output = subprocess.check_output(['git','ls-remote','--tags','origin',ref], cwd=root,
                                     text=True, timeout=35).strip()
    if output != f'{source}\t{ref}':
        raise ValueError(f'Remote tag {tag} does not resolve to {source}')
    print(f'Tag: {tag} resolves to {source}')


def publication_url(item):
    name = item['filename']
    if name in ('','.','..') or '/' in name or '\\' in name or ':' in name:
        raise ValueError(f'Invalid publication filename: {name}')
    if not re.fullmatch(r'[0-9a-f]{40}', item['sourceCommit']):
        raise ValueError(f'Expected an exact publication commit for {name}')
    if item['storage'] == 'github_commit':
        source = PurePosixPath(item['sourcePath'])
        if source.is_absolute() or '..' in source.parts or source.name != name:
            raise ValueError(f'Invalid archived publication path: {source}')
        url = f'https://raw.githubusercontent.com/{REPOSITORY}/{item["sourceCommit"]}/{quote(source.as_posix())}'
    elif item['storage'] == 'github_release':
        tag = item['releaseTag']
        if not re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+', tag):
            raise ValueError(f'Expected a fixed formal release tag: {tag}')
        url = f'https://github.com/{REPOSITORY}/releases/download/{tag}/{quote(name)}'
    else:
        raise ValueError(f'Unknown publication storage: {item["storage"]}')
    if url != item['url']:
        raise ValueError(f'Publication URL does not match the fixed source: {name}')
    return url


@contextmanager
def download_publication(item):
    url = publication_url(item)
    request = Request(url, headers={'User-Agent':'AWS-CloudOps-publication-integrity'})
    with TemporaryDirectory(prefix='aws-cloudops-publication-') as temporary:
        target = Path(temporary) / item['filename']
        written = 0
        with urlopen(request, timeout=60) as response, target.open('wb') as output:
            for block in iter(lambda: response.read(1024 * 1024), b''):
                written += len(block)
                if written > item['bytes']:
                    raise ValueError(f'Remote publication exceeds the expected size: {url}')
                output.write(block)
        if written != item['bytes'] or file_hash(target) != item['sha256']:
            raise ValueError(f'Remote publication size or SHA-256 mismatch: {url}')
        print(f'Download: {url} ({written} bytes, SHA-256 {item["sha256"]})')
        yield target


def verify_pdf_zip(root, item, expected, pages):
    if item['storage'] != 'github_commit' or pages != item['pages'] or len(expected) != 19:
        raise ValueError('Frozen V1 publication inventory changed')
    with download_publication(item) as path:
        git_blob = subprocess.check_output(['git','hash-object','--no-filters',str(path)],
                                           cwd=root,text=True,timeout=35).strip()
        if git_blob != item['gitBlob']:
            raise ValueError('Archived ZIP Git blob mismatch')
        with ZipFile(path) as archive:
            members = sorted(n for n in archive.namelist() if not n.endswith('/'))
            if archive.testzip() or members != sorted(item['members']) or len(members) != len(expected):
                raise ValueError('Invalid publication ZIP')
            member_hashes = {}
            for name in members:
                with archive.open(name) as member:
                    member_hashes[PurePosixPath(name).name] = file_digest(member,'sha256').hexdigest()
            if member_hashes != expected:
                raise ValueError('Publication ZIP entries differ from the frozen PDFs')
    print(f'PDF ZIP: all {len(expected)} entries match the frozen PDFs ({pages} pages)')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project',type=Path,default=Path(__file__).resolve().parent.parent)
    parser.add_argument('--manifest',type=Path)
    args=parser.parse_args()
    root=args.project.resolve()
    manifest=args.manifest or root/'docs/learning-assets.json'
    meta=json.loads(manifest.read_text(encoding='utf-8'))
    docs=meta['markdown']
    count=check_links(root,docs)
    print(f'Markdown: {len(docs)} files, {count} local targets verified')
    expected={}
    for item in meta['pdfs']:
        path=root/item['path']
        if file_hash(path)!=item['sha256'] or len(PdfReader(path).pages)!=item['pages']:
            raise ValueError('Frozen PDF changed: '+item['path'])
        expected[path.name]=item['sha256']
    pages=sum(p['pages'] for p in meta['pdfs'])
    print(f'PDF: {len(expected)} files, {pages} pages, hashes verified')
    archive=meta['archive']
    item=meta['pdfZip']
    if item['sourceCommit'] != archive['source']:
        raise ValueError('The V1 publication source differs from the archived commit')
    verify_remote_tag(root,archive['tag'],archive['source'])
    verify_pdf_zip(root,item,expected,pages)


if __name__=='__main__':
    main()
