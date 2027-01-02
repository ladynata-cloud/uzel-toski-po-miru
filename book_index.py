"""A static A–Я index. Every link works without client-side data downloads."""
from collections import defaultdict
from html import escape as esc
from itertools import groupby
import json
from pathlib import Path
import re

from articles import load_articles
from extra_reading import (CATALOGUE_ESSAYS, ESSAYS, INDEPENDENT_ESSAYS, PENDING,
                           ROOT, essay_path)
from reader_catalogue import SEARCH_PATH, load_cards
from reader_workshop import WORKS
from reading_pages import reading_path
from school_data import load_grades
from textbook_reading_data import entries

PATH = '/katalog/'


# Resolve common school catalogue abbreviations without guessing the identities
# of people who share a surname. Keep the original spelling in the visible list.
_FULL_AUTHOR_NAMES = (
    'Александр Сергеевич Пушкин',
    'Александр Иванович Куприн',
    'Алексей Константинович Толстой',
    'Алексей Николаевич Толстой',
    'Антон Павлович Чехов',
    'Иван Андреевич Крылов',
    'Иван Алексеевич Бунин',
    'Иван Сергеевич Тургенев',
    'Константин Георгиевич Паустовский',
    'Лев Николаевич Толстой',
    'Михаил Юрьевич Лермонтов',
    'Николай Алексеевич Некрасов',
    'Николай Васильевич Гоголь',
    'Самуил Яковлевич Маршак',
    'Фёдор Михайлович Достоевский',
    'Андрей Платонович Платонов',
    'Александр Исаевич Солженицын',
    'Николай Семёнович Лесков',
    'Денис Иванович Фонвизин',
    'Валентин Григорьевич Распутин',
    'Александр Сергеевич Грибоедов',
    'Всеволод Михайлович Гаршин',
    'Фёдор Иванович Тютчев',
)

# Authors for each unit, in the order of the quoted titles in its reading list.
# A single name covers all its titles. Never infer the author of one selection
# from the heading or a neighbouring book in the same school assignment.
_AUTHORS = {
    1: (
        'Народная сказка|Народная сказка|К. Ушинский|В. Сутеев',
        'К. Ушинский|Л. Толстой|Е. Пермяк|В. Осеева|А. Барто|Ю. Ермолаев',
        'А. Плещеев|А. К. Толстой|С. Маршак', '',
        'В. Бианки|Е. Чарушин|М. Пришвин|Н. Сладков',
        'К. Чуковский|С. Маршак|Н. Носов', 'Р. Сеф|В. Лунин|Б. Заходер', ''),
    2: (
        'И. Никитин|Ф. Савинов|А. Прокофьев', 'Народная сказка',
        'А. Пушкин|А. Плещеев|Ф. Тютчев|С. Есенин|И. Суриков|М. Пришвин',
        'Л. Толстой|В. Осеева|Н. Носов|Н. Носов|В. Драгунский',
        'А. Пушкин|Народная сказка|Народная сказка|В. Одоевский',
        'И. Крылов|Л. Толстой|М. Пришвин|Б. Житков|В. Бианки|С. Михалков',
        'Л. Толстой|А. Плещеев|В. Осеева|С. Михалков|С. Баруздин', 'Ш. Перро|Х. К. Андерсен', ''),
    3: (
        'К. Ушинский|М. Пришвин|Н. Кончаловская', 'Народная сказка', 'А. Пушкин', 'И. Крылов',
        'Ф. Тютчев|А. Фет|А. Майков|С. Есенин|А. Блок|И. Бунин', 'Л. Толстой',
        'В. Гаршин|И. Соколов-Микитов|М. Горький',
        'Б. Житков|К. Паустовский|К. Паустовский|Д. Мамин-Сибиряк',
        'Л. Пантелеев|А. Гайдар', 'В. Драгунский|Н. Носов', 'Х. К. Андерсен|Ш. Перро|Р. Киплинг', ''),
    4: (
        'С. Дрожжин|В. Песков|А. Твардовский|С. Романовский', '', 'А. Пушкин',
        'И. Крылов|И. Крылов|И. Хемницер|Л. Толстой', 'М. Лермонтов',
        'П. Бажов|П. Ершов|С. Аксаков', 'В. Жуковский|И. Никитин|Е. Баратынский|Ф. Тютчев|А. Фет|И. Бунин',
        'Л. Толстой', 'В. Астафьев|М. Пришвин|К. Паустовский',
        'А. Чехов|Н. Гарин-Михайловский|М. Зощенко|М. Зощенко|К. Паустовский',
        'С. Маршак', 'В. Драгунский|Н. Носов', 'Х. К. Андерсен|Х. К. Андерсен|Дж. Свифт|М. Твен', ''),
    5: (
        'Древнегреческий миф', 'Народная сказка', 'И. Крылов', 'А. Пушкин', 'М. Лермонтов',
        'Н. Гоголь', 'И. Тургенев', 'Н. Некрасов', 'Л. Толстой',
        'Ф. Тютчев|А. Фет|А. К. Толстой|И. Бунин|С. Есенин',
        'А. Чехов|А. Чехов|М. Зощенко|М. Зощенко', 'А. Куприн|М. Пришвин|К. Паустовский',
        'А. Платонов', 'В. Астафьев', 'В. Катаев|К. Симонов', 'В. Железников|Ю. Яковлев',
        'Кир Булычёв', 'Р. Гамзатов|М. Карим', 'Х. К. Андерсен|Л. Кэрролл|Дж. Р. Р. Толкин',
        'М. Твен|Дж. Лондон|Р. Стивенсон|Ж. Верн', 'Э. Сетон-Томпсон|Р. Киплинг'),
    6: (
        'Гомер', 'Народная песня|Народная песня|Народная песня|Героический эпос|Героический эпос',
        'Древнерусская летопись', 'А. Пушкин', 'А. Пушкин', 'М. Лермонтов',
        'А. Кольцов|А. Кольцов|Ф. Тютчев|Ф. Тютчев|А. Фет|А. Фет',
        'И. Тургенев', 'Н. Лесков', 'Л. Толстой', 'А. Чехов', 'А. Куприн',
        'С. Есенин|А. Блок|Д. Самойлов|Д. Самойлов|Ю. Мориц|Ю. Мориц', 'Б. Васильев|Б. Екимов',
        'В. Распутин', 'Р. Погодин|Р. Фраерман', 'Кир Булычёв', 'Г. Тукай|Г. Тукай|Р. Гамзатов',
        'Д. Дефо|Дж. Свифт|Ж. Верн|Х. Ли'),
    7: (
        'Владимир Мономах', 'А. Пушкин', 'А. Пушкин', 'М. Лермонтов', 'М. Лермонтов',
        'Н. Гоголь', 'И. Тургенев', 'Л. Толстой', 'Н. Некрасов|Н. Некрасов|Ф. Тютчев|А. К. Толстой',
        'М. Салтыков-Щедрин', 'А. К. Толстой|Р. Сабатини', 'А. Чехов',
        'М. Горький|М. Горький|А. Грин|А. Грин', 'М. Зощенко|Тэффи',
        'А. Блок|Н. Гумилёв|М. Цветаева|В. Маяковский', 'М. Шолохов',
        'А. Платонов|В. Шукшин', 'Б. Окуджава|Б. Окуджава|Ю. Левитанский|Ю. Левитанский',
        'Ф. Абрамов|Ф. Искандер', 'М. де Сервантес', 'О. Генри|П. Мериме', 'А. де Сент-Экзюпери'),
    8: (
        'Древнерусская литература|Протопоп Аввакум', 'Д. Фонвизин', 'А. Пушкин', 'А. Пушкин',
        'М. Лермонтов', 'Н. Гоголь', 'И. Тургенев', 'Ф. Достоевский', 'Л. Толстой', 'И. Шмелёв|М. Осоргин',
        'А. Ахматова|М. Цветаева|В. Маяковский', 'М. Булгаков',
        'А. Твардовский|А. Твардовский|А. Твардовский|А. Твардовский|А. Твардовский|А. Н. Толстой',
        'М. Шолохов', 'А. Солженицын', 'В. Астафьев|В. Тендряков', 'Н. Заболоцкий|Н. Заболоцкий|К. Симонов',
        'У. Шекспир', 'Мольер'),
    9: (
        'Неизвестный автор', 'М. Ломоносов|Г. Державин|Г. Державин', 'Н. Карамзин', 'В. Жуковский',
        'А. Грибоедов', 'К. Батюшков|А. Дельвиг|Е. Баратынский', 'А. Пушкин', 'А. Пушкин', 'А. Пушкин',
        'М. Лермонтов', 'М. Лермонтов', 'Н. Гоголь', 'Данте Алигьери', 'У. Шекспир|И. Гёте',
        'Дж. Байрон|Дж. Байрон|Э. Т. А. Гофман', 'Г. Державин|А. Пушкин|Ф. Тютчев|Н. Языков'),
    10: (
        '', 'А. Островский', 'И. Гончаров', 'И. Тургенев', 'Ф. Тютчев', 'А. Фет', 'Н. Некрасов',
        'М. Салтыков-Щедрин', 'Ф. Достоевский', 'Л. Толстой', 'Н. Лесков', 'А. Чехов', 'А. Чехов',
        'Н. Добролюбов|Н. Добролюбов|Д. Писарев', 'К. Хетагуров', 'Ч. Диккенс|Г. Ибсен|Ш. Бодлер|Ш. Бодлер'),
    11: (
        'А. Куприн', 'Л. Андреев', 'М. Горький', 'Н. Гумилёв', 'И. Бунин', 'А. Блок', 'В. Маяковский',
        'С. Есенин', 'О. Мандельштам', 'М. Цветаева', 'А. Ахматова', 'Н. Островский', 'М. Шолохов',
        'М. Булгаков', 'А. Платонов', 'А. Твардовский', 'В. Быков|В. Кондратьев', 'А. Фадеев', 'В. Богомолов',
        'К. Симонов|Ю. Друнина|В. Розов', 'Б. Пастернак', 'А. Солженицын', 'В. Шукшин', 'В. Распутин',
        'Н. Рубцов|Н. Рубцов|Н. Рубцов|И. Бродский|И. Бродский|И. Бродский', 'Ч. Айтматов|Ю. Трифонов',
        'Б. Ахмадулина|В. Высоцкий|Р. Рождественский', 'А. Вампилов|А. Арбузов', 'М. Джалиль|Р. Гамзатов',
        'Р. Брэдбери|Э. Хемингуэй|Э. М. Ремарк', 'Г. Аполлинер|Г. Аполлинер|М. Метерлинк|Б. Брехт|Б. Шоу'),
}

# Source readings sometimes use an oblique case or give a first line in brackets.
_HEADWORDS = {
    'Мороза, Красного носа': 'Мороз, Красный нос',
    'Девочки, с которой ничего не случится': 'Девочка, с которой ничего не случится',
    'Миллиона приключений': 'Миллион приключений',
    'Илиады': 'Илиада', 'Одиссеи': 'Одиссея',
    'Песни о Роланде': 'Песнь о Роланде', 'Песни о Нибелунгах': 'Песнь о Нибелунгах',
    'Полтавы': 'Полтава', 'Записок охотника': 'Записки охотника', 'Старухи Изергиль': 'Старуха Изергиль',
    'Паломничества Чайльд-Гарольда': 'Паломничество Чайльд-Гарольда',
    'Осетинской лиры': 'Осетинская лира', 'Архипелага ГУЛАГ': 'Архипелаг ГУЛАГ',
}


def _school_titles(n, index, unit):
    titles = re.findall('«([^»]+)»', unit['reading'])
    if (n, index) in {(1, 3), (7, 4), (9, 6), (9, 10)}:
        titles = re.findall('«([^»]+)»', re.sub(r'» \(«([^»]+)»\)', r' (\1)»', unit['reading']))
    if (n, index) == (8, 3):
        titles.remove('маленькая трагедия')
    bonus = {
        (5, 1): 'Прометей', (8, 18): 'Сонеты 66 и 130', (9, 2): 'Ода на день восшествия Елизаветы Петровны (1747)',
        (10, 8): 'История одного города',
    }
    if (n, index) in bonus:
        titles.insert(0, bonus[n, index])
    authors = _AUTHORS[n][index - 1].split('|')
    if len(authors) == 1:
        authors *= max(len(titles), 1)
    if len(authors) != max(len(titles), 1):
        raise ValueError(f'Check catalogue authors for {n}/{index}: {titles}')
    for title, author in zip(titles or [unit['title']], authors):
        yield _HEADWORDS.get(title, title), author or 'Тема занятия'


def _key(text):
    return ' '.join(re.findall(r'[а-яa-z0-9]+', text.casefold().replace('ё', 'е')))


def _author_aliases():
    names = defaultdict(set)
    for full in _FULL_AUTHOR_NAMES:
        given, patronymic, family = full.split()
        for variant in ((given, family), (given, patronymic, family),
                        (given[0], family), (given[0], patronymic[0], family),
                        (family, given[0]), (family, given[0], patronymic[0])):
            names[_key(' '.join(variant))].add(full)
    # For example, «А. Толстой» could denote either of two authors.
    return {alias: next(iter(full)) for alias, full in names.items() if len(full) == 1}


_AUTHOR_ALIASES = _author_aliases()


def _name_key(author):
    tokens = _key(author).split()
    return (tokens[0][0], tokens[-1]) if tokens else ('', '')


def catalogue_records(lessons):
    """Keep age bands distinct from individual school assignments."""
    classrooms = defaultdict(set)
    for n, grade in load_grades().items():
        for index, unit in enumerate(grade['units'], 1):
            route = reading_path(n, unit)
            for title, author in _school_titles(n, index, unit):
                classrooms[_key(title), _name_key(author)].add(n)
                yield (title, author, route, 'school', str(n),
                       f'{n} класс', unit['title'], '')

    for lesson in lessons:
        title, author = lesson['work'], lesson['author']
        grades = sorted(classrooms[_key(title), _name_key(author)])
        yield (title, author, f'/masterskaya/{lesson["slug"]}/', 'workshop',
               ' '.join(map(str, grades)), 'Занятие', lesson['title'], '')

    for card in load_cards():
        if card['id'] in WORKS:
            title, author = card['title'], card['author']
            grades = sorted(classrooms[_key(title), _name_key(author)])
            yield (title, author, f'{SEARCH_PATH}?first={card["id"]}', 'first',
                   ' '.join(map(str, grades)), 'Чтение по шагам', 'Попробовать с первой строки', '')

    articles = {
        'chekhov-toska-temp-finala': ('Тоска', 'Антон Чехов'),
        'kuprin-kust-sireni-dva-vzglyada': ('Куст сирени', 'Александр Куприн'),
        'pushkin-metel-rasskaz-burmina': ('Метель', 'Александр Пушкин'),
    }
    for article in load_articles():
        slug = article['path'].split('/')[-2]
        title, author = articles.get(slug, (article['title'], 'Статья мастерской'))
        grades = sorted(classrooms[_key(title), _name_key(author)])
        yield (title, author, article['path'], 'essay', ' '.join(map(str, grades)),
               'Статья', article['title'], '')

    textbooks = {x['id']: x['title'] for x in entries()}
    for x in ESSAYS:
        author = x['author']
        prefix = {'klimanova4b-17': 'Джон Толкиен', 'lanin5-06': 'В. Гауф'}.get(x['textbook'], author)
        title = textbooks[x['textbook']].removeprefix(prefix + '. ')
        grade = '5' if x['textbook'].startswith('lanin5-') else '4'
        yield (title, author, essay_path(x), 'essay', grade, f'Из учебника · {grade} класс', x['title'], '')

    for x in INDEPENDENT_ESSAYS:
        title = x['title'].split('»', 1)[0].lstrip('«')
        yield (title, x['author'], essay_path(x), 'essay', '', 'Толстой на Кавказе', x['title'], '')

    rows = json.loads(Path(__file__).with_name('extra_reading_data.json').read_text(encoding='utf-8'))
    catalogue = {x['catalogue']: x for x in CATALOGUE_ESSAYS}
    bands = {'primary': (1, 4), 'middle': (5, 9), 'senior': (10, 11)}
    for row in rows:
        lo, hi = bands[row['band']]
        grades = ' '.join(str(n) for n in range(lo, hi+1))
        label = f'{lo}–{hi} классы'
        code = row['id']
        if code in catalogue:
            x = catalogue[code]
            yield (x.get('work_title') or row['title'].rstrip('.'), x['author'], essay_path(x),
                   'essay', grades, 'Из списка · ' + label, x['title'], row['theme'])
        else:
            # Combined recommendations and missing source texts must lead to the
            # actual catalogue row, never imply a full analysis of every title.
            author = 'Иван Торопов' if code == 'senior-046' else row['author']
            note = 'Пока без разбора' if code in PENDING else 'Список чтения'
            yield (row['title'], author, f'{ROOT}{row["band"]}/#{code}', 'list', grades,
                   f'{note} · {label}', row['theme'], '')


_CHARACTERS = {
    ('Чудесный доктор', 'Куприн'): 'Мерцалов Пирогов',
    ('Тоска', 'Чехов'): 'Иона Потапов извозчик лошадь лошадёнка',
    ('Куст сирени', 'Куприн'): 'Алмазов',
    ('Студент', 'Чехов'): 'Иван Великопольский Василиса Лукерья',
    ('Кавказский пленник', 'Толстой'): 'Жилин Костылин Дина',
    ('Шинель', 'Гоголь'): 'Акакий Башмачкин',
    ('Отцы и дети', 'Тургенев'): 'Базаров',
}


def _book_html(title, author, links):
    content = []
    for path, kind, grades, label, topic, theme in links:
        extra = f' <span class="bi-theme">{esc(theme)}</span>' if theme else ''
        content.append(
            f'<a href="{esc(path)}" data-kind="{kind}" data-grade="{grades}">'
            f'<span>{esc(label)}</span> {esc(topic)}{extra}</a>')
    full_name = _AUTHOR_ALIASES.get(_key(author))
    alias = f' data-author-name="{esc(full_name)}"' if full_name and full_name != author else ''
    characters = _CHARACTERS.get((title, author.split()[-1])) if author else None
    if characters:
        alias += f' data-characters="{esc(characters)}"'
    return (f'<li class="bi-work"{alias}><div class="bi-name"><a href="{esc(links[0][0])}">{esc(title)}</a>'
            f'<span>{esc(author)}</span></div><div class="bi-links">{"".join(content)}</div></li>')


def _grouped_books(lessons):
    # Keep different authors of identically named works apart. For the same
    # book display e.g. the school reading and a workshop in the same row.
    books = {}
    for title, author, *link in catalogue_records(lessons):
        key = (_key(title), _name_key(author))
        if key not in books:
            books[key] = [title, author, []]
        if link[1] == 'workshop':
            books[key][1] = author
        books[key][2].append(link)
    return [books[key] for key in sorted(books)]


def _letter(book):
    first = _key(book[0])[0]
    if first.isdigit():
        return '0–9'
    if 'a' <= first <= 'z':
        return 'A–Z'
    return first.upper()


def publish_catalogue(page, lessons):
    books = _grouped_books(lessons)
    alphabet, groups = [], []
    for i, (letter, group) in enumerate(groupby(books, _letter)):
        anchor = f'letter-{i}'
        alphabet.append(f'<a href="#{anchor}">{letter}</a>')
        results = ''.join(_book_html(*book) for book in group)
        groups.append(
            f'<section class="bi-group" id="{anchor}"><div><h2>{letter}</h2>'
            f'<a href="#catalogue">К поиску ↑</a></div><ul>{results}</ul></section>')
    options = ''.join(f'<option value="{n}">{n} класс</option>' for n in range(1, 12))
    body = f'''<div class="wrap book-index" id="catalogue">
    <header class="bi-intro"><p class="eyebrow">Школьное и внеклассное чтение</p>
    <h1>Книги от А до Я</h1>
    <p>Забыли название? <a href="/poisk-po-pamyati/">Найдите книгу по герою или событию</a>.</p><p class="fine">Запрос виден в адресной строке после знака #. Сбросьте поиск, прежде чем делиться ссылкой, если хотите оставить запрос при себе.</p></header>
    <div class="bi-filters" role="search" aria-label="Искать в каталоге" hidden>
    <label>Название, автор или тема
    <input type="search" id="bi-query" autocomplete="off" maxlength="300" placeholder="Например, Заячьи лапы"></label>
    <label>Класс<select id="bi-grade"><option value="">Все классы</option>{options}</select></label>
    <label>Материалы<select id="bi-kind"><option value="">Все материалы</option>
    <option value="school">Школьный курс</option><option value="first">Чтение по шагам</option>
    <option value="workshop">Занятия</option>
    <option value="essay">Разборы и статьи</option><option value="list">Позиции списков</option></select></label>
    <button type="button" id="bi-reset">Сбросить</button>
    </div>
    <details class="bi-info"><summary>Как устроен каталог</summary>
    <p>Можно ввести часть названия. По слову «лошадь» найдутся и «Лошадиная фамилия», и «О чём плачут лошади». Добавьте фамилию автора, чтобы сузить поиск.</p>
    <p>Выберите «Школьный курс» для своего класса или «Чтение по шагам» для первой пробы.
    Списки книг охватывают целую ступень. В некоторых статьях разбираем одну главу или рассказ из сборника.</p>
    <p>В алфавите буквы Е и Ё стоят вместе. Если у книги несколько ссылок, название ведёт к первой из них.</p></details>
    <nav class="bi-letters" aria-label="Перейти к названию на букву">{''.join(alphabet)}</nav>
    <p class="bi-count" role="status" aria-atomic="true">Позиций в каталоге — {len(books)}</p>
    <div class="bi-empty" hidden>
    <h2>Попробуйте сократить запрос</h2>
    <p>Оставьте фамилию автора или одно слово из названия. Проверьте, подходит ли выбранный класс.</p>
    <button type="button" id="bi-all">Показать весь каталог</button>
    </div>{''.join(groups)}</div>'''
    page(PATH, 'Книги от А до Я — каталог произведений и разборов для 1–11 классов',
         'Найдите школьное занятие, разбор рассказа или книгу для внеклассного чтения по названию, автору, теме и классу.',
         body, active='catalogue')
    return PATH
