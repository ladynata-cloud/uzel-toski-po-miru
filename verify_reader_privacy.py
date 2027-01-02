"""Release guard for externally visible data flows and attribution metadata."""
import json
from pathlib import Path
from html.parser import HTMLParser
from zipfile import ZipFile
import re
from urllib.parse import urlsplit
from site_config import site_path

ROOT = Path(__file__).resolve().parent


def verify_privacy(pages, errors):
    totals = {'teacher_copies': 0, 'contacts': 0}
    for route, page in pages.items():
        if site_path('/konfidencialnost/') not in page.links or page.referrers != ['no-referrer']:
            errors.append((route, 'privacy link or referrer setting missing'))
        for url in page.assets:
            if urlsplit(url).netloc:
                errors.append((route, 'unexpected third-party embedded resource', url))
        for url in page.links:
            if url.lower().startswith('mailto:'):
                if route not in ('/proverka/', '/konfidencialnost/') or url != 'mailto:ladynata3000@gmail.com':
                    errors.append((route, 'unreviewed mail destination or payload'))
                totals['contacts'] += 1
        if 'draft' in page.ids and 'draft-note' in page.ids:
            if page.review_guides != [site_path('/proverka/')]:
                errors.append((route, 'missing local sharing instructions'))
            totals['teacher_copies'] += 1
    if 'mailto:' in (ROOT/'dist/assets/app.js').read_text():
        errors.append('mail payload in common draft script')
    static = verify_static_publication(ROOT / 'dist', errors)
    totals.update(static)
    def data(name):
        return json.loads((ROOT / (name+'.json')).read_text(encoding='utf-8'))
    pictures = set()
    for register in ('art_library', 'artworks', 'screen_adaptations', 'caucasus_film_stills'):
        film = register in ('screen_adaptations', 'caucasus_film_stills')
        entries = data(register)
        records = entries['stills'] if film else entries.values()
        for row in records:
            keys = ('credit', 'publication_basis') if film else ('artist', 'date')
            for key in ('source','image','rights','title',*keys):
                if not row.get(key):
                    errors.append((register, row.get('title'), 'missing credit field', key))
            if 'CC BY' in row['rights'] and not row.get('license_url'):
                errors.append((register, row['title'], 'missing license link'))
            pictures.add(row['image'])
    totals['credited_images'] = len(pictures)
    catalog = data('essay_workshop/catalog')
    works = {w['id']:w for w in catalog['works']}
    quotes = [r for r in catalog['readings'] if r.get('quote')]
    for quote in quotes:
        work = works.get(quote['id'], {})
        if not work.get('title') or not work.get('url') or not quote.get('context'):
            errors.append(('missing source or context for writing extract', quote['id']))
    totals['attributed_writing_excerpts'] = len(quotes)
    return totals


class StaticMarkup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.policies = []
        self.transports = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'meta' and a.get('http-equiv', '').lower() == 'content-security-policy':
            self.policies.append(a.get('content', ''))
        if tag == 'form' and (a.get('action') or a.get('method', '').lower() == 'post'):
            self.transports.append(('form', a.get('action')))
        if tag in ('iframe', 'object', 'embed'):
            self.transports.append((tag, 'embedded content'))
        if tag == 'input' and a.get('type') == 'password':
            self.transports.append(('input', 'API credential field'))
        if tag in ('script', 'img', 'video', 'audio', 'source') and urlsplit(a.get('src', '')).netloc:
            self.transports.append((tag, a['src']))


def verify_static_publication(directory, errors):
    """Verify every shipped HTML and ZIP, including non-canonical download files."""
    inspected = 0
    def inspect(name, text):
        nonlocal inspected
        inspected += 1
        parser = StaticMarkup(); parser.feed(text)
        if len(parser.policies) != 1 or not all(rule in parser.policies[0] for rule in ("connect-src 'self'", "form-action 'none'", "object-src 'none'", "frame-src 'none'")):
            errors.append((name, 'missing static publication policy'))
        if parser.transports:
            errors.append((name, 'unexpected submission or embedded transport', parser.transports))
        executable = '\n'.join(re.findall(r'<script(?![^>]*type="application/(?:json|ld\+json)")[^>]*>(.*?)</script>', text, re.S)) if name.endswith('.html') else text
        for marker in ('sendBeacon', 'XMLHttpRequest', 'new WebSocket', 'document.modelContext', 'SiteDialogueClient', "fetch('/api/", "fetch('/v1/", "method:'POST'", 'method: "POST"'):
            if marker in executable:
                errors.append((name, 'unexpected data transport', marker))
    for file in directory.rglob('*.html'):
        inspect(str(file.relative_to(directory)), file.read_text(encoding='utf-8'))
    for file in (directory / 'assets').glob('*.js'):
        text = file.read_text(encoding='utf-8')
        # JS resources share the same policy as their parent page.
        for marker in ('sendBeacon', 'XMLHttpRequest', 'new WebSocket', 'document.modelContext', 'SiteDialogueClient', "method:'POST'", 'method: "POST"'):
            if marker in text:
                errors.append((str(file), 'unexpected data transport', marker))
    archives = 0
    for file in directory.rglob('*.zip'):
        archives += 1
        with ZipFile(file) as archive:
            for item in archive.namelist():
                if item.endswith(('.py', '.cmd', '.exe', '.sh')):
                    errors.append((str(file), 'executable transport in public archive', item))
                if item.endswith('.html'):
                    inspect(str(file.relative_to(directory)) + ':' + item, archive.read(item).decode('utf-8'))
    return {'static_html_files': inspected, 'static_archives': archives}
