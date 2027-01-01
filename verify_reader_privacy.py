"""Release guard for externally visible data flows and attribution metadata."""
import json
from pathlib import Path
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
