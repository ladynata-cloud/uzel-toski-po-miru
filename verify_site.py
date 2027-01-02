"""Check published routes, anchors, assets and the approved quotation wiring."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin, unquote
from collections import Counter
import json
import re
import xml.etree.ElementTree as ET
from datetime import date, datetime
from zoneinfo import ZoneInfo
from site_config import SITE_URL, BASE_PATH, site_path
from seo_metadata import HOMEPAGE_ANALYSES, PAGE_METADATA, SEARCH_VERIFICATION, page_metadata
from articles import load_articles
from reading_pairs import PAIRS_PATH, PAIRS, SELECTED_PATHS, WORKS
from publication_seo import (HISTORY_PUBLISHED, REVISED, WORKSHOP, sitemap_dates, visible_date)
from quote_history import HISTORY_PATH
from reader_catalogue import DATA_PATH, SAFE_FIELDS, OPTIONAL_FIELDS, SEARCH_PATH, load_cards
from reader_workshop import packets as workshop_packets

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist'

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.referrers = []
        self.review_guides = []
        self.links = []
        self.assets = []
        self.images = []
        self.h1 = 0
        self.radio = 0
        self.quote_links = []
        self.quote_depth = 0
        self.canonicals = []
        self.og_urls = []
        self.og_titles = []
        self.og_descriptions = []
        self.entity = {}
        self.preview_images = []
        self.blocked = []
        self.titles = []
        self.descriptions = []
        self.search_verification = []
        self.schemas = []
        self.head_text = None
        self.h1_texts = []
        self.h1_text = None
        self.times = []
        self.time_text = None
        self.time_datetime = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'meta' and a.get('name') == 'referrer':
            self.referrers.append(a.get('content'))
        if tag == 'a' and 'data-review-guide' in a:
            self.review_guides.append(a.get('href'))
        if tag == 'title' or (tag == 'script' and a.get('type') == 'application/ld+json'):
            self.head_text = []
        if tag == 'meta' and a.get('property') == 'og:title':
            self.og_titles.append(a.get('content'))
        if tag == 'meta' and a.get('property') == 'og:description':
            self.og_descriptions.append(a.get('content'))
        if tag == 'meta' and a.get('property') == 'og:image':
            self.preview_images.append(a.get('content'))
        if tag == 'meta' and (a.get('name') or '').lower() in {'robots', 'googlebot', 'yandex', 'yandexbot'}:
            directives = re.split(r'[,\s]+', (a.get('content') or '').lower())
            self.blocked.extend(d for d in directives if d in ('none', 'noindex', 'nofollow'))
        if tag == 'meta' and a.get('name') == 'description':
            self.descriptions.append(a.get('content', ''))
        if tag == 'meta' and a.get('name') in ('google-site-verification', 'yandex-verification'):
            self.search_verification.append((a['name'], a.get('content', '')))
        if 'id' in a: self.ids.append(a['id'])
        if tag == 'h1':
            self.h1 += 1
            self.h1_text = []
        if tag == 'time':
            self.time_text = []
            self.time_datetime = a.get('datetime', '')
        if tag == 'a' and a.get('href'):
            self.links.append(a['href'])
            if self.quote_depth: self.quote_links.append(a['href'])
        if tag in ('script', 'img', 'source', 'iframe', 'audio', 'video') and a.get('src'): self.assets.append(a['src'])
        if a.get('poster'): self.assets.append(a['poster'])
        if tag == 'link' and a.get('rel') in ('stylesheet', 'icon'): self.assets.append(a['href'])
        if tag == 'link' and a.get('rel') == 'canonical': self.canonicals.append(a['href'])
        if tag == 'meta' and a.get('property') == 'og:url': self.og_urls.append(a.get('content'))
        if tag == 'img': self.images.append(a)
        if tag == 'input' and a.get('type') == 'radio': self.radio += 1
        if tag == 'blockquote' and 'sourced-quote' in a.get('class', '').split(): self.quote_depth += 1
    def handle_data(self, data):
        if self.head_text is not None:
            self.head_text.append(data)
        if self.h1_text is not None:
            self.h1_text.append(data)
        if self.time_text is not None:
            self.time_text.append(data)
    def handle_endtag(self, tag):
        if tag == 'h1' and self.h1_text is not None:
            self.h1_texts.append(''.join(self.h1_text).strip())
            self.h1_text = None
        if tag == 'time' and self.time_text is not None:
            self.times.append((self.time_datetime, ''.join(self.time_text).strip()))
            self.time_text = None
            self.time_datetime = None
        if self.head_text is not None and tag in ('title', 'script'):
            target = self.titles if tag == 'title' else self.schemas
            target.append(''.join(self.head_text))
            self.head_text = None
        if tag == 'blockquote' and self.quote_depth: self.quote_depth -= 1

def verify_reader_data(pages, check_target, catalogue, reviews):
    directory = OUT / DATA_PATH.strip('/')
    def read_mode(mode):
        payload = json.loads((directory / (mode.replace('_', '-') + '.json')).read_text(encoding='utf-8'))
        assert (payload['version'], payload['language'], payload['mode']) == (1, 'ru', mode)
        records = {entry['id']: entry for entry in payload['records']}
        assert len(records) == len(payload['records'])
        return records

    before = read_mode('before_reading')
    after = read_mode('after_reading')
    cards = {card['id']: card for card in load_cards()}
    assert before.keys() == cards.keys()
    assert site_path(SEARCH_PATH) in pages['/'].links and site_path(SEARCH_PATH) in pages['/chtenie/'].links
    assert {r['id'] for r in after.values() if r['kind'] == 'catalogue_entry'} == {r['id'] for r in catalogue}
    linked = {r['card_id']: r for r in after.values() if 'card_id' in r}
    assert linked.keys() == before.keys() and sum('card_id' in r for r in after.values()) == len(linked)
    details = directory / 'after-reading'
    assert {path.stem for path in details.glob('*.json')} == before.keys()
    for key, record in before.items():
        packet = json.loads((details / (key + '.json')).read_text(encoding='utf-8'))
        assert packet == {'version': 1, 'mode': 'after_reading', 'record': linked[key]}
        if linked[key]['kind'] in ('workshop', 'article'):
            assert linked[key]['commentary_paragraphs'], key
        assert SAFE_FIELDS | {'url'} <= record.keys() <= SAFE_FIELDS | OPTIONAL_FIELDS | {'url'}
        assert record['url'] == SITE_URL + SEARCH_PATH + '#' + key
        assert linked[key]['url'] == cards[key]['url']
        check_target(SEARCH_PATH, record['url'])

    statuses = {review['id']: review['source_status'] for review in reviews}
    for key, record in after.items():
        assert record['scope'] and record['source_status'] == statuses.get(key, 'not_recorded')
        if record['source_status'] == 'blocked':
            assert record['url'] == record['catalogue_url'] and 'commentary' not in record
        local = [record['url'], *(s['url'] for s in record.get('sections', []))]
        if 'catalogue_url' in record:
            local.append(record['catalogue_url'])
        for url in local:
            assert url.startswith(SITE_URL + '/'), (key, url)
            check_target(SEARCH_PATH, url)
        for source in record['sources']:
            assert source['label'] and source['kind'] and urlsplit(source['url']).scheme in ('http', 'https')
            check_target(SEARCH_PATH, source['url'])

    modes = {'before_reading': before, 'after_reading': after}
    cases = json.loads((ROOT / 'docs/reader-assistant-evals.json').read_text(encoding='utf-8'))
    assert cases and len(cases) == len({case['id'] for case in cases})
    for case in cases:
        assert case['turns'] and case['required_behavior'] and set(case['expected_ids']) <= modes[case['mode']].keys()
    workshop = workshop_packets(load_cards())
    expected_paths = set()
    for packet in workshop:
        path = directory / 'workshop' / packet['work_id'] / (packet['mode'] + '.json')
        expected_paths.add(path)
        assert json.loads(path.read_text(encoding='utf-8')) == packet
        assert packet['source']['text'] and packet['source']['scope']
        check_target(SEARCH_PATH, packet['source']['url'])
    assert set((directory / 'workshop').glob('work-*/*.json')) == expected_paths
    return {'first_reading_cards': len(before), 'after_reading_records': len(after),
            'evaluation_cases': len(cases), 'local_workshop_packets': len(workshop)}


def verify_discovery(pages, articles, philosophy, errors):
    """Check the rendered website, including the alternate /repo/ deployment."""
    dates = sitemap_dates(articles, HISTORY_PATH)
    expected_dates = {SITE_URL + route: value for route, value in dates.items()}
    today = datetime.now(ZoneInfo('Asia/Novosibirsk')).date()
    ns = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
    root = ET.parse(OUT / 'sitemap.xml').getroot()
    if root.tag != ns + 'urlset' or any(entry.tag != ns + 'url' for entry in root):
        errors.append(('invalid sitemap structure',))
    found = {}
    for entry in root.findall(ns + 'url'):
        loc = entry.findtext(ns + 'loc')
        if not loc or len(entry.findall(ns + 'loc')) != 1 or loc in found:
            errors.append(('missing or duplicate sitemap URL', loc))
        values = [tag.text for tag in entry.findall(ns + 'lastmod')]
        expected = [expected_dates[loc]] if loc in expected_dates else []
        if values != expected:
            errors.append((loc, 'sitemap date differs from editorial record', values, expected))
        for value in values:
            try:
                modified = date.fromisoformat(value)
                if value != modified.isoformat() or modified > today:
                    raise ValueError
            except (TypeError, ValueError):
                errors.append((loc, 'invalid or future sitemap date', value))
        found[loc] = values
    expected_urls = {SITE_URL + route for route in pages}
    if set(found) != expected_urls or set(expected_dates) - expected_urls:
        errors.append(('sitemap mismatch', sorted(expected_urls - found.keys()),
                       sorted((found.keys() | expected_dates.keys()) - expected_urls)))
    directives = [s.strip() for s in (OUT / 'robots.txt').read_text().splitlines()
                  if s.strip() and not s.lstrip().startswith('#')]
    if directives != ['User-agent: *', 'Allow: /', 'Sitemap: ' + SITE_URL + '/sitemap.xml']:
        errors.append(('unexpected crawl policy or sitemap in robots.txt',))

    unique = {'title': {}, 'description': {}}
    expected_publications = {item['path']: item['date'].isoformat() for item in articles}
    expected_publications[HISTORY_PATH] = HISTORY_PUBLISHED
    article_routes = set(expected_publications) | {'/filosofiya/' + a['slug'] + '/' for a in philosophy}
    article_routes.update(route for route in pages if route.startswith('/chtenie/razbory/'))
    images = 0
    by_path = {site_path(route): route for route in pages}
    edges = {}
    for route, page in pages.items():
        edges[route] = set()
        for link in page.links:
            target = urlsplit(urljoin(SITE_URL + route, link))
            if target.netloc == urlsplit(SITE_URL).netloc and target.path in by_path:
                edges[route].add(by_path[target.path])
        for kind, values in [('title', page.titles), ('description', page.descriptions)]:
            for value in values:
                key = ' '.join(value.casefold().split())
                previous = unique[kind].setdefault(key, route)
                if previous != route:
                    errors.append((route, 'duplicate ' + kind, previous))
        if page.blocked:
            errors.append((route, 'page blocks indexing or link discovery', page.blocked))
        entity = page.entity
        if route not in article_routes:
            continue
        if (entity.get('@type') != 'Article' or page.h1_texts != [entity.get('headline')]
                or page.descriptions != [entity.get('description')]
                or any(entity.get(k) != SITE_URL + route for k in ('url', 'mainEntityOfPage'))):
            errors.append((route, 'Article differs from title, description or canonical URL'))
        if entity.get('author') != WORKSHOP or entity.get('publisher') != {'@id': WORKSHOP['@id']}:
            errors.append((route, 'incorrect editorial credit'))
        image = entity.get('image')
        if image:
            images += 1
            if (page.preview_images != [image] or not isinstance(image, str) or
                    image not in [urljoin(SITE_URL + route, i.get('src', '')) for i in page.images]):
                errors.append((route, 'preview does not match the visible image'))
        published, revised = expected_publications.get(route), REVISED.get(route)
        if entity.get('datePublished') != published or entity.get('dateModified') != revised:
            errors.append((route, 'article dates differ from editorial record'))
        if published:
            label = (visible_date(published) if route == HISTORY_PATH else
                     date.fromisoformat(published).strftime('%d.%m.%Y'))
            if (published, label) not in page.times:
                errors.append((route, 'article publication date differs from visible date'))
        if revised and ((revised, visible_date(revised)) not in page.times or
                        (published and revised < published)):
            errors.append((route, 'invalid article revision date'))

    # Follow real anchor links. A listing in sitemap.xml alone is insufficient.
    queue = ['/']
    distances = {'/': 0}
    for route in queue:
        for target in edges.get(route, set()) - distances.keys():
            distances[target] = distances[route] + 1
            queue.append(target)
    unreachable = sorted(pages.keys() - distances.keys())
    if unreachable:
        errors.append(('pages unreachable from the homepage', unreachable))

    for origin in ('/', '/stati/', '/chtenie/', '/chtenie/vneklassnoe/'):
        if PAIRS_PATH not in edges.get(origin, ()):
            errors.append((origin, 'missing reading comparison link'))
    hub = pages.get(PAIRS_PATH)
    if hub is not None:
        listing = hub.entity
        visible = [link for link in hub.links if link in {site_path(p) for p in SELECTED_PATHS}]
        items = [{'@type': 'ListItem', 'position': i, 'name': work.name, 'url': SITE_URL + work.path}
                 for i, work in enumerate(WORKS, 1)]
        if (listing.get('@type') != 'ItemList' or listing.get('itemListElement') != items
                or listing.get('numberOfItems') != len(WORKS) or listing.get('url') != SITE_URL + PAIRS_PATH
                or visible != [site_path(path) for path in SELECTED_PATHS]):
            errors.append((PAIRS_PATH, 'ItemList does not describe the visible comparisons'))
    for pair in PAIRS:
        for source, partner in ((pair.left, pair.right), (pair.right, pair.left)):
            page = pages.get(source.path)
            if (not page or site_path(partner.path) not in page.links
                    or site_path(PAIRS_PATH) + '#' + pair.anchor not in page.links):
                errors.append((source.path, 'missing reciprocal work or comparison link'))
    return {'sitemap_dates': len(expected_dates), 'articles': len(article_routes),
            'article_images': images, 'comparison_pairs': len(PAIRS),
            'linked_works': len(SELECTED_PATHS), 'reachable_pages': len(distances),
            'max_clicks_from_home': max(distances.values()),
            'unique_titles': len(unique['title']), 'unique_descriptions': len(unique['description'])}


def verify():
    from philosophy_essays import ESSAYS as philosophy
    from quote_sources import COLLECTION, QUOTES
    approved = {COLLECTION + q['page'] for q in QUOTES}
    reviewed = {a['anthology']['url'] for a in philosophy}
    for url in reviewed:
        if not re.fullmatch(r'https://(?:www[.]biblioteka3[.]ru/biblioteka/sokrovishhnica-duhovnoj-mudrosti/txt[0-9]+[.]html|azbyka[.]ru/otechnik/prochee/sokrovishnitsa-duhovnoj-mudrosti/[0-9]+)', url):
            raise ValueError('Unapproved anthology chapter: ' + url)
    approved.update(reviewed)
    pages = {}
    errors = []
    articles = load_articles()
    for file in OUT.rglob('index.html'):
        route = '/' + str(file.relative_to(OUT).parent).replace('\\', '/') + '/'
        if route == '/./': route = '/'
        html = file.read_text()
        if route.startswith('/shkola/') and '{e(' in html:
            errors.append((route, 'unexpanded template in school page'))
        for stale in ('откроет письмо в вашей почте', 'открыть письмо в мастерскую', 'для отправки на проверку', 'data-email-draft', 'пришлите свой текст'):
            if stale in html.lower():
                errors.append((route, 'obsolete review instructions', stale))
        p = Page(); p.feed(html); pages[route] = p
        if p.canonicals != [SITE_URL + route]: errors.append((route, 'canonical mismatch', p.canonicals))
        if p.og_urls != [SITE_URL + route]: errors.append((route, 'og:url mismatch', p.og_urls))
        if len(p.titles) != 1 or not p.titles[0].strip():
            errors.append((route, 'expected one nonempty title'))
        if len(p.descriptions) != 1 or not p.descriptions[0].strip():
            errors.append((route, 'expected one nonempty description'))
        verification = SEARCH_VERIFICATION.get(SITE_URL, {}) if route == '/' else {}
        if p.search_verification != list(verification.items()):
            errors.append((route, 'Search ownership verification mismatch'))
        if route in PAGE_METADATA:
            title, description = page_metadata(route, '', '', {})
            if p.titles != [title] or p.descriptions != [description]:
                errors.append((route, 'editorial search metadata mismatch'))
        try:
            schema = json.loads(p.schemas[0]) if len(p.schemas) == 1 else {}
        except ValueError:
            schema = {}
        expected_type = 'WebSite' if route == '/' else 'WebPage'
        if not isinstance(schema, dict) or schema.get('@type') != expected_type or schema.get('url') != SITE_URL + route:
            errors.append((route, 'invalid page structured data'))
        entity = schema.get('mainEntity') if isinstance(schema, dict) else None
        p.entity = entity if isinstance(entity, dict) else {}
        if route != '/' and p.titles and not p.titles[0].endswith(' | Узел тоски по миру'):
            errors.append((route, 'missing workshop name in search title'))
        if re.fullmatch(r'/shkola/\d+/unit-\d+/', route):
            grade = route.split('/')[2]
            if not p.titles or f': разбор и вопросы к тексту, {grade} класс | ' not in p.titles[0]:
                errors.append((route, 'wrong grade or missing school search title'))
        if route.startswith(('/chtenie/razbory/', '/masterskaya/', '/stati/')) and route.count('/') > 2:
            if not p.titles or ' — разбор текста: ' not in p.titles[0]:
                errors.append((route, 'missing work or reading topic'))
        if p.og_titles != p.titles or p.og_descriptions != p.descriptions:
            errors.append((route, 'Open Graph metadata mismatch'))
        if isinstance(schema, dict) and (p.descriptions != [schema.get('description')] or
                                         (route != '/' and p.titles != [schema.get('name')])):
            errors.append((route, 'JSON-LD metadata mismatch'))
        if route.startswith(('/shkola/', '/k-sochineniyu/', '/masterskaya/', '/trenazhery/')) and route != '/masterskaya/':
            if (p.entity.get('@type') != 'LearningResource' or p.entity.get('url') != SITE_URL + route
                    or p.descriptions != [p.entity.get('description')]):
                errors.append((route, 'invalid learning resource'))
        if re.fullmatch(r'/shkola/\d+/(?:unit-\d+/)?', route):
            if not (p.descriptions and 140 <= len(p.descriptions[0]) <= 160
                    and p.h1_texts and p.descriptions[0].startswith(p.h1_texts[0])):
                errors.append((route, 'school description must start with H1 and have 140–160 characters'))
        if p.h1 != 1: errors.append((route, 'h1 count', p.h1))
        if len(p.ids) != len(set(p.ids)): errors.append((route, 'duplicate ids'))
        if p.radio: errors.append((route, 'multiple-choice input'))
        for img in p.images:
            if not img.get('alt'): errors.append((route, 'image without alt', img.get('src')))
        for target in p.quote_links:
            if target not in approved:
                errors.append((route, 'spiritual quote link', target))
    if len(philosophy) < 13 or len({a['slug'] for a in philosophy}) != len(philosophy):
        errors.append(('missing or duplicate philosophy essay',))
    if {r for r in pages if r.startswith('/filosofiya/') and r != '/filosofiya/'} != {
            '/filosofiya/' + a['slug'] + '/' for a in philosophy}:
        errors.append(('philosophy catalogue drift',))
    for key in ('literary_question', 'orthodox_question', 'prompt', 'quote_comment'):
        if len({a[key].strip() for a in philosophy if a[key].strip()}) != len(philosophy):
            errors.append(('missing or repeated question or comment', key))
    if len({a['anthology']['text'] for a in philosophy}) != len(philosophy):
        errors.append(('repeated philosophy quotation',))
    for a in philosophy:
        route = f'/filosofiya/{a["slug"]}/'
        q = a['anthology']
        if route not in pages or pages[route].quote_links != [q['url'], q['url']]:
            errors.append((route, 'expected linked words and attribution'))
        if ('anthology-' + a['slug'] not in pages['/tsitaty/'].ids
                or pages['/tsitaty/'].quote_links.count(q['url']) < 2):
            errors.append((route, 'missing anthology entry'))
        if not all(q.get(k) for k in ('text', 'topic', 'attribution', 'checked_on', 'note')):
            errors.append((route, 'incomplete anthology source'))
    homepage = pages.get('/')
    for route in HOMEPAGE_ANALYSES:
        if route not in pages or homepage is None or site_path(route) not in homepage.links:
            errors.append((route, 'missing priority page or homepage link'))
    discovery = verify_discovery(pages, articles, philosophy, errors)
    hostname = urlsplit(SITE_URL).hostname
    cname = OUT/'CNAME'
    if hostname == 'github.io' or hostname.endswith('.github.io') or hostname == 'localhost':
        if cname.exists(): errors.append(('unexpected CNAME on shared hosting',))
    elif not cname.exists() or cname.read_text().strip() != hostname:
        errors.append(('custom domain CNAME mismatch',))
    internal = 0
    def check_target(route, target):
        nonlocal internal
        u = urlsplit(urljoin(SITE_URL + route, target))
        if u.scheme not in ('http', 'https') or u.netloc != urlsplit(SITE_URL).netloc:
            return
        internal += 1
        if BASE_PATH and not u.path.startswith(BASE_PATH + '/'):
            errors.append((route, 'URL escapes deployment path', target))
            return
        path = unquote(u.path[len(BASE_PATH):])
        if path in pages:
            if u.fragment and unquote(u.fragment) not in pages[path].ids:
                errors.append((route, 'missing anchor', target))
        elif not (OUT / path.lstrip('/')).is_file():
            errors.append((route, 'missing route or asset', target))

    for route, p in pages.items():
        for target in p.links + p.assets:
            check_target(route, target)
    # The downloaded guide must send students back to this deployment as well.
    draft_links = [line.removeprefix('Черновик мастерской: ') for line in
                   (OUT/'assets/exams/materialy-i-ssylki.txt').read_text(encoding='utf-8-sig').splitlines()
                   if line.startswith('Черновик мастерской: ')]
    if len(draft_links) != 6: errors.append(('downloaded guide draft links', len(draft_links)))
    for target in draft_links:
        if not target.startswith(SITE_URL + '/'):
            errors.append(('downloaded guide wrong deployment', target))
        check_target('/', target)
    from extra_reading import ESSAYS, CATALOGUE_ESSAYS, CATALOGUE_READINGS, INDEPENDENT_ESSAYS
    from catalogue_continued import DATA, PENDING
    from art_library import ART_LIBRARY
    from music import MUSIC
    from exam_tracks import TRACKS, ORDER, GUIDE
    catalogue = json.loads((ROOT/'extra_reading_data.json').read_text())
    assert len(catalogue) == 236
    assert len(DATA) == len({x['id'] for x in DATA}) == 202
    assert {x['source_status'] for x in DATA} <= {'verified', 'limited', 'blocked'}
    complete = {x['catalogue'] for x in CATALOGUE_ESSAYS} | set(CATALOGUE_READINGS)
    assert complete | set(PENDING) == {x['id'] for x in catalogue}
    assert not complete & set(PENDING)
    qids = {q['id'] for q in QUOTES}; mids = {m['id'] for m in MUSIC}
    for x in ESSAYS + CATALOGUE_ESSAYS + INDEPENDENT_ESSAYS:
        assert x['quote'] in qids and x['art'] in ART_LIBRARY and x['music'] in mids
        assert x['paragraphs'] and x.get('scope', 'Полный текст произведения, указанного в заглавии.') and x.get('sources', x.get('source'))
        assert x['reflection'].count('Комментарий мастерской') == 1
        assert '/chtenie/razbory/'+x['slug']+'/' in pages
    assert set(TRACKS) == set(ORDER) and len(TRACKS) == 6
    assert GUIDE in pages
    for slug, track in TRACKS.items():
        assert len(track['lessons']) == 6
        exam_page = pages[f'/k-sochineniyu/{slug}/']
        assert all(f'lesson-{i}' in exam_page.ids for i in range(1, 7))
        assert {'practice', 'worked-case', 'sources', 'lens', 'repair'} <= set(exam_page.ids)
        assert track['sources'] and track['final_practice']['checks']
    reader_data = verify_reader_data(pages, check_target, catalogue, DATA)
    from verify_reader_privacy import verify_privacy
    report = dict(privacy=verify_privacy(pages, errors), discovery=discovery, reader_data=reader_data, checked_on=datetime.now(ZoneInfo('Asia/Novosibirsk')).date().isoformat(), site_url=SITE_URL+'/', base_path=BASE_PATH,
                  pages=len(pages), internal_links_and_assets=internal,
                  supplementary_articles=len(ESSAYS)+len(CATALOGUE_ESSAYS)+len(INDEPENDENT_ESSAYS),
                  catalogue_positions_with_scoped_analysis=len(complete),
                  catalogue_positions_waiting_for_primary_text=len(PENDING),
                  quotation_fragments=len(QUOTES) + len(philosophy),
                  original_collection_fragments=len(QUOTES), anthology_fragments=len(philosophy),
                  philosophy_essays=len(philosophy), human_artworks=len(ART_LIBRARY),
                  exam_branches=len(TRACKS), exam_lessons=sum(len(t['lessons']) for t in TRACKS.values()),
                  new_source_status=dict(Counter(x['source_status'] for x in DATA)), errors=errors,
                  limits=['No browser rendering or external audio playback check.',
                          'Source availability and scope retained per article; no claim of full-book coverage.'])
    if errors:
        print(json.dumps(report, ensure_ascii=False, indent=2)); raise SystemExit(1)
    (ROOT/'verification_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == '__main__': verify()
