"""Bounded literary analyses, with source availability kept separately."""
import json
from pathlib import Path
from catalogue_companions import companion

DATA = json.loads(Path(__file__).with_name('catalogue_continued_data.json').read_text())
PENDING = {x['id']: x for x in DATA if x['source_status'] == 'blocked'}

# Keep the editions used by the editors in DATA. Public reading links can point
# to a publisher or a catalogue instead of a third-party full-text mirror.
READING_LINKS = {
    'primary-059': ('https://rech-deti.ru/catalog/7/76413/',
                    '«Серёжик» на сайте издательства «Речь». Для занятия возьмите первые страницы книги'),
    'primary-052': ('https://www.litres.ru/book/natalya-dze/priklucheniya-lisa-stepy-i-ego-druzey-na-kraynem-severe-70266358/',
                    '«Приключения Лиса Стёпы и его друзей на Крайнем Севере» на Литрес, книга первая. См. «Читать фрагмент»'),
}


def article(x):
    reflection = x['reflection']
    for prefix in ('Комментарий мастерской. ', 'Комментарий мастерской: '):
        reflection = reflection.removeprefix(prefix)
    sources = [(s.get('url'), s['label']) for s in x['sources']]
    if x['id'] in READING_LINKS:
        sources = [READING_LINKS[x['id']]]
    elif x['id'] == 'primary-010':
        sources[0] = (sources[0][0], '«Бабушкин кактус» на сайте «Ну-ка, дети!»')
    elif x['id'] == 'middle-085':
        sources[0] = (sources[0][0], '«Полёт бумеранга» в отрывке из сборника «Танец маленького динозавра» на KnigaLit')
    return dict(slug=x['id'], catalogue=x['id'], title=x['title'], author=x['author'],
                scope=x['scope'], paragraphs=x['paragraphs'],
                reflection='Комментарий мастерской. '+reflection,
                task=x['task'], sources=sources, source=sources[0][0], source_label=sources[0][1],
                **companion(x['id']))

CONTINUED_ESSAYS = [article(x) for x in DATA if x['source_status'] != 'blocked']
