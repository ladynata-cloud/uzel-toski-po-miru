"""Editorial dates, ownership and links shared by HTML, JSON-LD and sitemap."""
from datetime import date
import xml.etree.ElementTree as ET

from site_config import SITE_URL


# Dates are local editorial dates (Novosibirsk). Never derive freshness from the
# clock, checkout times, navigation, a regenerated sitemap or a new template.
# Update only the entry concerned when the text receives a substantial revision.
# The list is deliberately explicit: new essays cannot inherit an old date.
REVISED = {
    '/chtenie/razbory/senior-059/': '2027-01-01',
    # Git c09ce0ba through 9cc2efbf. The essays already carry this visible date.
    '/filosofiya/pochemu-dobro-pobedit-zlo/': '2026-12-26',
    '/filosofiya/pochemu-dobro-silnee-zla/': '2026-12-26',
    '/filosofiya/zabota-i-entropiya/': '2026-12-26',
    '/filosofiya/prostit-ne-opravdyvaya/': '2026-12-26',
    '/filosofiya/svoboda-i-sluchaynost/': '2026-12-26',
    '/filosofiya/nadezhda-bez-garantiy/': '2026-12-26',
    '/filosofiya/istina-i-smirenie/': '2026-12-26',
    '/filosofiya/mir-i-raznoglasie/': '2026-12-26',
    '/filosofiya/obrazovanie-i-dobrota/': '2026-12-26',
    '/filosofiya/dobro-i-zhestokost/': '2026-12-26',
    '/filosofiya/toska-po-miru/': '2026-12-26',
    '/filosofiya/zachem-delat-dobro-bez-oglaski/': '2026-12-26',
    '/filosofiya/granitsa-zaboty-i-opeki/': '2026-12-26',
    # f078c771, 3bbb8372 and 40076c55 changed these particular readings.
    '/stati/chekhov-toska-temp-finala/': '2026-11-18',
    '/stati/pushkin-metel-rasskaz-burmina/': '2026-11-18',
    '/chtenie/razbory/middle-093/': '2026-11-19',
    '/chtenie/razbory/senior-001/': '2026-11-22',
    '/chtenie/razbory/senior-010/': '2026-11-22',
}
# The date of the account of the letter (b6671b97), not the date on the letter.
HISTORY_PUBLISHED = '2026-12-26'
SECTION_DATES = {
    '/filosofiya/': '2026-12-26',
    '/tsitaty/': '2026-12-26',
    '/o-proekte/': '2027-01-01',
    '/chtenie/sopostavleniya/': '2026-12-27',
}
MONTHS = ('января', 'февраля', 'марта', 'апреля', 'мая', 'июня',
          'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря')


def visible_date(value):
    day = date.fromisoformat(value)
    return f'{day.day} {MONTHS[day.month - 1]} {day.year} года'


def revision_note(path):
    value = REVISED.get(path)
    if not value:
        return ''
    return f'Редакция от <time datetime="{value}">{visible_date(value)}</time>. '


def sitemap_dates(articles, history_path):
    published = {entry['path']: entry['date'].isoformat() for entry in articles}
    published[history_path] = HISTORY_PUBLISHED
    return {**published, **SECTION_DATES, **REVISED}


def write_sitemap(destination, paths, dates):
    if len(set(paths)) != len(paths):
        raise ValueError('Duplicate sitemap path')
    unknown = dates.keys() - set(paths)
    if unknown:
        raise ValueError(f'Editorial dates for missing pages: {sorted(unknown)}')
    root = ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for path in paths:
        entry = ET.SubElement(root, 'url')
        ET.SubElement(entry, 'loc').text = SITE_URL + path
        if path in dates:
            ET.SubElement(entry, 'lastmod').text = dates[path]
    ET.indent(root)
    ET.ElementTree(root).write(destination, encoding='utf-8', xml_declaration=True)


# Credit the workshop for its commentary. An author of a work being discussed,
# a quoted author or an artist is not automatically the author of the article.
WORKSHOP = {
    '@type': 'Organization', '@id': SITE_URL + '/#workshop',
    'name': 'Литературная мастерская «Узел тоски по миру»',
    'url': SITE_URL + '/o-proekte/#authors',
}


def enrich_schema(path, schema):
    if path == '/':
        schema['publisher'] = WORKSHOP
        schema['creator'] = [
            {'@type': 'Person', 'name': name, 'url': WORKSHOP['url']}
            for name in ('Наталья Михайловна Алябьева', 'Михаил Васильевич Крашенинников')
        ]
    entry = schema.get('mainEntity', {})
    if entry.get('@type') != 'Article':
        return
    canonical = SITE_URL + path
    entry.update({
        '@id': canonical + '#article', 'url': canonical, 'mainEntityOfPage': canonical,
        'author': WORKSHOP, 'publisher': {'@id': WORKSHOP['@id']},
        'isAccessibleForFree': True, 'inLanguage': 'ru',
    })
    if path in REVISED:
        entry['dateModified'] = REVISED[path]
