from screen_adaptations import film_companions, textual_basis
"""Supplementary reading: source lists, original guides and bounded close readings."""
import json
from pathlib import Path
from html import escape as e
from collections import Counter
from exam_paragraph import book_links
from reading_choices import COMPARISONS, FIRST_TRIES, TRADITION_BY_READING
from reading_lens import lens_picker, lens_questions, tradition_question
from textbook_reading_data import SOURCES, entries
from extra_reading_essays import ESSAYS
from catalogue_reading_essays import CATALOGUE_ESSAYS as PREVIOUS_CATALOGUE_ESSAYS
from catalogue_continued import CONTINUED_ESSAYS, PENDING
from caucasus_reading import KAZAKI, NEW_ESSAYS as INDEPENDENT_ESSAYS, ROOT as CAUCASUS_ROOT, hub_body as caucasus_hub, navigation as caucasus_nav
from reading_headlines import article_intro, with_headline
from reading_lists import shell, link, route_links, spiritual
from quote_sources import quote_block
from illustrations import figure
from art_library import ART_LIBRARY
from music import MUSIC
from publication_seo import revision_note
from site_config import SITE_URL

CATALOGUE_ESSAYS = [
    KAZAKI if x['slug'] == 'senior-045' else with_headline(x)
    for x in PREVIOUS_CATALOGUE_ESSAYS + CONTINUED_ESSAYS
]

ROOT = '/chtenie/vneklassnoe/'
TEXTBOOKS = '/chtenie/iz-uchebnikov/'
PDF = 'https://edsoo.ru/wp-content/uploads/2026/07/proizvedeniya-rekomendovannye-dlya-vneklassnogo-chteniya.pdf'
LANDING = 'https://edsoo.ru/modernizacziya-shkolnyh-bibliotek/'
BANDS = {'primary': ('1–4 классы', 69), 'middle': ('5–9 классы', 105), 'senior': ('10–11 классы', 62)}

# Links cover the explicitly named work only, never a whole grouped position.
CATALOGUE_READINGS = {
    'primary-043': ('klimanova4a-08', 'Разбор «Скворцов» и «Белого пуделя»'),
    'primary-047': ('klimanova4a-20', 'Разбор «Голубой змейки»'),
    'primary-049': ('klimanova4b-10', 'Выборочное чтение «Путешествия Алисы»'),
    'primary-066': ('klimanova4b-16', 'Нравственный конфликт романа о Нильсе; сверяйте перевод'),
    'middle-006': ('lanin5-02', 'Разбор «Ивана»'),
    'middle-037': ('klimanova4b-04', 'Разбор «Похождений жука-носорога»'),
    'middle-047': ('lanin5-01', 'Разбор «Звоните и приезжайте»'),
    'middle-048': ('klimanova4b-09', 'Разбор «Коня с розовой гривой»'),
    'middle-099': ('lanin5-04', 'Нравственный конфликт «Хижины дяди Тома»'),
    'middle-100': ('lanin5-05', 'Разбор «Пятнадцатилетнего капитана»'),
}

# These are editorial routes through the existing course, not official grade assignments.
ROUTES = [
 (1, 'Услышать и пересказать', ['1-4', '1-5', '1-8'], 'После совместного чтения выберите один поступок. Пусть ребёнок расскажет, что было до него и после. Взрослый помогает найти подтверждение на странице, но не диктует оценку. Рисунок ребёнка и два устных предложения уже могут стать читательским дневником.', 'Чем помощь отличается от одного доброго слова?'),
 (2, 'Объяснить свой выбор', ['2-4', '2-7', '2-8'], 'Сравните две короткие истории о дружбе или семье. Сначала назовите различия событий, затем найдите общий вопрос. Запишите ответ ребёнка и прочитайте ему: не появилось ли в записи того, чего он не говорил? Так начинается ответственность за собственное слово.', 'Можно ли понять ошибившегося и всё же не согласиться с его поступком?'),
 (3, 'Различить голос и оценку', ['3-6', '3-8', '3-11'], 'Выберите рассказ и сказку. Кто сообщает о событии? Что известно герою, а что — читателю? Составьте по одному абзацу: наблюдение, место в тексте, объяснение. При чтении перевода запишите имя переводчика; при чтении пересказа отметьте это отдельно.', 'Что помогает увидеть в незнакомом человеке ближнего?'),
 (4, 'Сопоставить две подробности', ['4-6', '4-9', '4-13'], 'Начните с одной из рекомендаций Климановой. Найдите повторяющийся предмет, слово или действие и проследите, меняется ли его значение. Затем выберите вторую книгу для сравнения по тому же вопросу. Сходство темы ещё не означает одинакового авторского ответа.', 'Почему благодарность нуждается в поступке и памяти?'),
 (5, 'Перейти от пересказа к анализу', ['5-16', '5-19', '5-20'], 'В рекомендациях Ланина выберите одно произведение. После чтения перескажите ключевой эпизод в двух предложениях, а следующие четыре посвятите его роли. Попробуйте убрать этот эпизод мысленно: что перестанет быть понятным в характере, конфликте или развязке?', 'Как забота о другом меняет решение героя?'),
 (6, 'Услышать рассказчика', ['6-11', '6-12', '6-15'], 'Сопоставьте реплику персонажа и описание того же события рассказчиком. Исследуйте паузу, иронию или недоговорённость. Для собственного ответа нужны не только верные события, но и объяснение того, как читателя к ним подводят.', 'Как отличить милосердие от желания показать своё превосходство?'),
 (7, 'Проверить первое суждение', ['7-12', '7-17', '7-20', '7-22'], 'Найдите в прочитанной книге деталь, которая мешает вашей первой оценке героя. Не отбрасывайте её: уточните тезис. Для сопоставления русской и зарубежной прозы берите один вопрос и показывайте разные художественные решения.', 'Может ли уверенность в правоте мешать любви к человеку?'),
 (8, 'Исследовать конфликт', ['8-4', '8-12', '8-15', '8-18'], 'Запишите, чего хотят стороны конфликта и какие средства выбирают. Отдельно исследуйте композицию: кому даётся слово, что скрывается до конца, какое событие становится поворотным. Создайте короткую рецензию с одним обоснованным несогласием.', 'Где проходит граница между верностью убеждениям и жестокостью?'),
 (9, 'Сравнить способы изображения', ['9-9', '9-11', '9-13', '9-14'], 'Выберите тему для сравнения двух произведений. Выстройте ответ по общим основаниям — например, самооценке героя и его действию, — а не из двух пересказов подряд. Отрепетируйте устное объяснение без заучивания. Для экзамена затем проверьте именно его требования.', 'Что означает ответственность за слово, которое уже услышали другие?'),
 (10, 'Развернуть и ограничить тезис', ['10-3', '10-9', '10-10', '10-16'], 'Запишите сильное утверждение о романе, найдите подтверждение и возможное возражение. Уточните, к какому герою и этапу действия относится вывод. Исторический контекст помогает понять выбор, но не заменяет анализа авторской формы.', 'Может ли добрая цель оправдать унижение человека?'),
 (11, 'Выбрать материал под вопрос', ['11-15', '11-22', '11-30', '11-31'], 'Соберите небольшой личный круг хорошо прочитанных книг. Для каждой сохраните два разных вопроса, три точных эпизода и одно ограничение вашего толкования. Один роман может участвовать в разных рассуждениях, но аргумент каждый раз строится заново под тему.', 'Как сохранить надежду, не отрицая чужого страдания?'),
]

def essay_path(item):
    return '/chtenie/razbory/' + item['slug'] + '/'

def related_for_unit(grade, unit_id):
    ref = f'{grade}-{int(unit_id.split("-")[1])}'
    selected = [x for x in entries() if x['related'] == ref]
    if not selected:
        return ''
    items = ''.join(f'<li><a href="{TEXTBOOKS}{x["source"]}/#{x["id"]}">{e(x["title"])}</a></li>' for x in selected)
    return '<section><h2>Продолжить чтение: близкие темы</h2><p>Эти рекомендации из учебников предлагают применить похожий способ анализа к другому тексту. Для каждой есть отдельное творческое задание.</p><ul>' + items + '</ul></section>'

def source_table():
    counts = Counter(x['source'] for x in entries())
    rows = ''.join(f'<tr><th><a href="{TEXTBOOKS}{key}/">{e(s["title"])}</a></th><td>{s["year"]}; с. {s["pages"]}</td><td>{counts[key]} позиций</td></tr>' for key, s in SOURCES.items())
    return '<div class="table-scroll"><table class="comparison-table"><thead><tr><th>Прочитанный список</th><th>Издание и страницы</th><th>Карточки чтения</th></tr></thead><tbody>' + rows + '</tbody></table></div>'

def essay_list():
    groups = []
    for key, source in SOURCES.items():
        selected = sorted((x for x in ESSAYS if x['textbook'].startswith(key + '-')), key=lambda x: x['textbook'])
        groups.append('<details class="list-index"><summary>' + e(source['title']) + f' — {len(selected)} разборов</summary><ul>' + ''.join(f'<li><a href="{essay_path(x)}">{e(x["title"])}</a></li>' for x in selected) + '</ul></details>')
    return ''.join(groups)

def catalogue_essay_list():
    groups = []
    for band, (label, _) in BANDS.items():
        selected = sorted((x for x in CATALOGUE_ESSAYS if x['catalogue'].startswith(band + '-')), key=lambda x: x['catalogue'])
        groups.append('<details class="list-index"><summary>' + label + f' — {len(selected)} статей</summary><ul>' + ''.join(f'<li><a href="{essay_path(x)}">{e(x["title"])}</a></li>' for x in selected) + '</ul></details>')
    return ''.join(groups)

def hub():
    body = '<p>Внеклассное чтение расширяет школьный разговор: можно задержаться на одном эпизоде, прочитать другого автора или собрать собственную тему. Здесь встречаются рекомендации из учебников, официальный перечень и самостоятельные задания мастерской.</p>'
    body += f'<aside class="context-note"><h2><a href="{CAUCASUS_ROOT}">Толстой: Кавказ и человек</a></h2><p>Шесть связанных разборов: «Кавказский пленник», «Набег», «Рубка леса», «Встреча в отряде с московским знакомым», «Казаки» и «Хаджи-Мурат». Отдельный маршрут помогает читать их вместе.</p></aside>'
    body += '<h2>С чего начать</h2><ul><li><a href="/chtenie/iz-uchebnikov/">46 карточек по спискам внутри трёх учебников</a>: направление чтения и индивидуальное творческое задание.</li><li><a href="#catalogues">236 позиций официального рекомендательного перечня для 1–11 классов</a>: библиографический каталог по ступеням школы.</li><li><a href="#routes">Читательский маршрут для каждого класса</a>: как усложнять собственный ответ.</li></ul><h2>Разбираем произведение</h2>' + essay_list()
    body += f'<p>Опубликовано {len(ESSAYS)} статей по позициям выбранных списков: литературный анализ, православное осмысление, точная цитата со ссылкой, живописная и музыкальная иллюстрации. В начале каждой статьи указан объём: отдельное произведение, несколько текстов или выбранные главы сборника.</p>'
    body += f'<section id="catalogue-essays"><h2>Продолжаем большой каталог: {len(CATALOGUE_ESSAYS)} статей</h2><p>От первых детских рассказов до большой прозы: о доме, дружбе, страхе, свободе и ответственности. Эти статьи дополняют {len(ESSAYS)} разборов по учебникам. Вместе с отдельными статьями кавказского маршрута в разделе {len(ESSAYS) + len(CATALOGUE_ESSAYS) + len(INDEPENDENT_ESSAYS)} аналитические статьи. Для составных рекомендаций отдельно указано, какие произведения и эпизоды рассмотрены.</p>' + catalogue_essay_list() + '<p>Для каждой опубликованной статьи указан прочитанный объём. Если доступна только глава, мы рассматриваем эту главу. Позиции, для которых пока не найден сам текст, отмечены в каталоге отдельно.</p></section>'
    if PENDING:
        pending_links = ''.join(f'<li><a href="{ROOT}{key.split("-")[0]}/#{key}">{e(item["title"])}</a></li>' for key, item in sorted(PENDING.items()))
        body += f'<section id="waiting"><h2>Где пока не хватает самого текста</h2><p>Эти книги ждут разбора. В карточках указаны источники для поиска издания.</p><ul>{pending_links}</ul></section>'
    body += '<section id="catalogues"><h2>Официальный рекомендательный перечень</h2><p>Список № 2, опубликованный на портале «Единое содержание общего образования», распределяет чтение по ступеням, а не по каждому классу. Это рекомендации, а не обязательная экзаменационная программа. Позиция может обозначать сборник или несколько произведений.</p><ul>'
    body += ''.join(f'<li><a href="{ROOT}{key}/">{label}: {count} позиций</a></li>' for key, (label, count) in BANDS.items())
    body += f'</ul><p><a href="{LANDING}">Официальная страница</a> · <a href="{PDF}">Исходный PDF</a>. Сверено 2 октября 2026 года.</p></section>'
    body += '<section id="routes"><h2>Как растёт читатель: 1–11 классы</h2><p>Это последовательность работы, предложенная мастерской. Она не назначает книги рекомендательного перечня обязательными для конкретного класса. Ссылки ведут к уже существующим тематическим разборам школьного курса.</p><nav class="grade-chooser" aria-label="Маршруты дополнительного чтения">' + ''.join(f'<a href="#grade-{r[0]}">{r[0]} класс</a>' for r in ROUTES) + '</nav>'
    for grade, title, refs, text, question in ROUTES:
        body += f'<section class="reading-list-entry" id="grade-{grade}"><p class="eyebrow">{grade} класс</p><h3>{title}</h3><p>{text}</p><p><strong>Комментарий мастерской — вопрос для православного осмысления.</strong> {question}</p>{route_links(refs)}</section>'
    body += '</section><section id="foreign"><h2>Зарубежная литература остаётся частью курса</h2><p>В федеральной программе 5–9 классов есть самостоятельные зарубежные разделы: например, в 7 классе — главы «Дон Кихота» и «Маленький принц», в 9-м — фрагменты Данте, Шекспира и Гёте. В 10–11 классах также предусмотрены зарубежные проза, поэзия и драматургия; во многих позициях произведения выбирают из предложенного ряда.</p><p><a href="https://edsoo.ru/wp-content/uploads/2025/07/2025_ooo_frp_literatura_5-9.pdf">Программа 5–9 классов</a> · <a href="https://edsoo.ru/wp-content/uploads/2025/07/2025_soo_frp_literatura_10_11_baz.pdf">Программа 10–11 классов, базовый уровень</a>.</p><p>Православное прочтение допускает внимательный разговор с автором иной традиции. Мы различаем его убеждения, речь героев и собственную оценку. Перевод и пересказ также различаются: в читательском дневнике сохраняйте имя переводчика и объём прочитанного.</p></section>'
    body += spiritual() + '<h2>К творческим экзаменационным работам</h2><p><a href="/k-sochineniyu/">Собеседование, сочинения ОГЭ и ЕГЭ, декабрьское итоговое сочинение</a> требуют разных способов ответа. Сначала прочитайте книгу ради понимания, затем выбирайте материал под конкретный вопрос. Религиозная цитата не заменяет литературного доказательства.</p><h2>Границы этой подборки</h2><p>Каталог охватывает все 236 позиций названного официального списка. Из учебников обработаны три конкретных списка — 46 позиций, а не все издания всех линий. Каждой из 46 позиций этих трёх списков соответствует статья. У сборников и длинных книг точно обозначена выбранная часть. В официальном каталоге отмечены готовые разборы и книги, для которых ещё нужен первичный текст. Статья об одном произведении не заменяет чтения всех книг из составной рекомендации. Общие школьные разборы доступны в <a href="/shkola/">курсе 1–11 классов</a>.</p>'
    return body

def textbook_hub():
    return '<p>Да, рекомендации часто находятся внутри учебника: в конце части, раздела или под рубрикой самостоятельного чтения. Ниже — списки, которые удалось прочитать в конкретных изданиях. Рекомендации старого издания не выдаются за действующую обязательную программу.</p>' + source_table() + '<h2>Как пользоваться карточкой</h2><p>Сначала установите произведение и издание. Прочитайте его, затем выполните задание: найдите деталь, объясните её роль, проверьте вывод. Ссылка на школьное занятие предлагает близкий способ анализа; она не означает, что в том занятии подробно разобраны все книги карточки.</p><p>Состав сборников и переводы названий могут различаться. Указанные страницы относятся к печатной нумерации. Источники здесь — доступные текстовые представления учебников: распознавание не во всех случаях позволяет надёжно восстановить название. Такие места отмечены в карточках.</p><h2>Подробные статьи из этих рекомендаций</h2>' + essay_list() + spiritual() + '<p><a href="/chtenie/vneklassnoe/">Все маршруты дополнительного чтения</a> · <a href="/uchebniki/">Другие изученные фрагменты учебных линий</a></p>'

def textbook_body(key):
    source = SOURCES[key]
    selected = [x for x in entries() if x['source'] == key]
    essays = {x['textbook']: x for x in ESSAYS}
    body = f'<div class="context-note">{e(source["title"])}. {source["year"]}. С. {source["pages"]}. Рубрика «{e(source["rubric"])}». <a href="{source["url"]}">Текстовое представление источника</a>.</div><p>Все {len(selected)} позиции этой рубрики получили статью с православным осмыслением, направление чтения и творческое задание. Аналитические вопросы ниже составлены мастерской, а не перенесены из учебника. Если позиция содержит несколько названий, выбирайте и обсуждайте их по отдельности.</p>'
    body += '<details class="list-index"><summary>Названия в этом списке</summary><ol>' + ''.join(f'<li><a href="#{x["id"]}">{e(x["title"])}</a></li>' for x in selected) + '</ol></details>'
    for x in selected:
        body += f'<section class="reading-list-entry" id="{x["id"]}"><h2>{e(x["title"])}</h2><h3>Направление чтения</h3><p>{e(x["focus"])}</p><h3>Попробуйте написать или рассказать</h3><p>{e(x["task"])}</p><p><strong>Близкая тема школьного курса:</strong> {link(x["related"])}.</p>'
        if x['id'] in essays:
            body += f'<p><a class="button secondary" href="{essay_path(essays[x["id"]])}">Читать подробный разбор</a></p>'
        body += '</section>'
    return body + spiritual() + '<p><a href="/chtenie/iz-uchebnikov/">Все обработанные списки учебников</a></p>'

THEMES = {
 'О подвигах и героях. О Великой Отечественной войне': ('Память и цена поступка', 'Кто хранит память о событии? Сопоставьте действие героя, его обстоятельства и последствия для других. Не подменяйте анализ общим восхищением. Вопрос о жертвенности требует внимания и к спасённой жизни, и к пережитому страданию.'),
 'Нравственный выбор': ('Выбор и последствия', 'Различите намерение, средство и результат. Найдите момент, когда герой мог поступить иначе. Для христианского осмысления важен человек, которого затрагивает решение, но вывод о позиции писателя нужно доказать устройством текста.'),
 'История и современность. Нравственный выбор': ('Личный выбор в истории', 'Отделите историческое событие от его художественного изображения. Кто рассказывает о прошлом, что помнит и что объясняет позднее? Ответственность перед памятью начинается с точности и готовности замечать неудобную подробность.'),
 'О семье. Я расту': ('Близость и взросление', 'Исследуйте, как герой учится видеть чужую потребность. Одного возраста недостаточно для нравственной зрелости. Сопоставьте слова о любви с повседневным действием; не объявляйте семейный конфликт доказательством отсутствия любви.'),
 'О ваших ровесниках': ('Отношения со сверстниками', 'Проследите, как меняется поведение человека в группе и наедине. Подумайте, кто получает право говорить, а кого перебивают. Разговор о достоинстве требует внимания к конкретной сцене, а не деления всех персонажей на хороших и плохих.'),
 'В мире сказок и приключений': ('Испытание и дар', 'Выберите запрет, обещание или необычный предмет. Как он меняет ход действия? Волшебная награда не обязательно равна нравственной правоте. Сравнение с христианской мыслью остаётся толкованием читателя, а не доказательством происхождения любого сказочного мотива.'),
 'О родной природе': ('Внимание к живому', 'Какую подробность замечает рассказчик и зачем задерживает на ней читателя? Различайте точное наблюдение, олицетворение и оценку. Бережность проявляется также в отказе приписывать живому существу удобные для нас чувства без опоры на текст.'),
 'Зарубежная литература': ('Диалог культур', 'Запишите имя переводчика. Сначала исследуйте конфликт и способ его изображения в книге, затем формулируйте собственное нравственное прочтение. Принадлежность автора к другой культуре не отменяет общих вопросов и не стирает различий в ответах.'),
}

def catalogue(band, data):
    selected = [x for x in data if x['band'] == band]
    themes = list(dict.fromkeys(x['theme'] for x in selected))
    body = f'<p>Полный состав раздела: {len(selected)} библиографических позиций. Названия и возрастные отметки перенесены из <a href="{PDF}">официального списка № 2</a>; пустая отметка означает, что она не указана в исходной строке. Группы обозначают ступень школы, а не индивидуальный график чтения.</p><p>Это каталог источника со ссылками на подготовленные статьи. Перед тематическими группами есть вопросы, которые помогают начать собственное рассуждение.</p>'
    new_essays = {x['catalogue']: x for x in CATALOGUE_ESSAYS}
    linked_count = sum(x['id'] in new_essays or x['id'] in CATALOGUE_READINGS for x in selected)
    body += f'<p>У {linked_count} позиций этой ступени есть ссылка на отдельную аналитическую статью. Объём каждого разбора указан в начале статьи: иногда это одно произведение или выбранные эпизоды составной рекомендации.</p>'
    body += '<nav class="reading-list-nav" aria-label="Темы перечня">' + ''.join(f'<a href="#theme-{i}">{e(t)}</a>' for i, t in enumerate(themes, 1)) + '</nav>'
    for i, theme in enumerate(themes, 1):
        title, note = THEMES[theme]
        body += f'<section id="theme-{i}"><h2>{e(theme)}</h2><p><strong>Комментарий мастерской: {title.lower()}.</strong> {note}</p><div class="table-scroll"><table class="comparison-table"><thead><tr><th>№</th><th>Автор по списку</th><th>Произведение или сборник</th><th>Возраст по списку</th></tr></thead><tbody>'
        for x in selected:
            if x['theme'] == theme:
                related = ''
                if x['id'] in CATALOGUE_READINGS:
                    key, label = CATALOGUE_READINGS[x['id']]
                    essay = next(a for a in ESSAYS if a['textbook'] == key)
                    related = f'<p><a href="{essay_path(essay)}">{e(label)}</a></p>'
                if x['id'] in new_essays:
                    essay = new_essays[x['id']]
                    related += f'<p><a href="{essay_path(essay)}">{e(essay["title"])}</a></p><p class="fine">{e(essay["scope"])}</p>'
                if x['id'] == 'middle-070':
                    related += '<p class="fine">Уточнение: автор книги — Екатерина Мурашова. Написание «Мурашева» выше сохранено по рекомендательному списку.</p>'
                if x['id'] == 'senior-046':
                    related += '<p class="fine">В рекомендательном списке фамилия напечатана с ошибкой. Автор повести — Иван Торопов.</p>'
                if x['id'] in PENDING:
                    item = PENDING[x['id']]
                    references = ''.join(
                        f'<li><a href="{e(source["url"])}">{e(source["label"])}</a></li>'
                        for source in item['sources']
                    )
                    related += f'<p class="fine">Разбора этой книги пока нет.</p><p>{e(item["scope"])}</p><ul>{references}</ul>'
                    if item['task']:
                        related += f'<p><strong>Вопрос к чтению.</strong> {e(item["task"])}</p>'
                body += f'<tr id="{x["id"]}"><td>{x["number"]}</td><td>{e(x["author"])}</td><td>{e(x["title"])}{related}</td><td>{e(x["age"]) if x["age"] else "—"}</td></tr>'
        body += '</tbody></table></div></section>'
    body += '<p class="fine">Библиографические особенности источника сохранены, включая инициалы. Перед заказом книги проверяйте её полные выходные данные. Строка сборника не устанавливает единый состав всех изданий.</p>'
    body += '<h2>От списка к собственной работе</h2><ol><li>Выберите посильный объём вместе с учителем или взрослым, если это нужно.</li><li>Зафиксируйте автора, точное название, переводчика и прочитанный объём.</li><li>Сформулируйте вопрос, на который книга позволяет ответить конкретной сценой.</li><li>Напишите тезис, приведите деталь и объясните связь. Отметьте, что остаётся спорным.</li></ol>'
    return body + '<p><a href="/chtenie/iz-uchebnikov/">Карточки по учебникам</a> · <a href="/chtenie/vneklassnoe/#routes">Маршруты для каждого класса</a> · <a href="/shkola/">Подготовленные школьные разборы</a></p>'

# The reader can compare both tellings before revealing the explanation.
READING_PAUSES = {
    'senior-059': (
        2,
        'Перечитайте сцену от передачи рисунка до вопроса об усиках. '
        'Что могло случиться с листком за эти несколько мгновений, если оба друга говорят правду?',
        'Сравнить свою догадку с рассказом Леграна',
    ),
}


def source_reference(url, label):
    """A bibliographic reference remains readable when no verified URL exists."""
    return f'<a href="{e(url, quote=True)}">{e(label)}</a>' if url else e(label)


def essay_body(x):
    if 'catalogue' in x:
        band = x['catalogue'].rsplit('-', 1)[0]
        origin_path = f'{ROOT}{band}/#{x["catalogue"]}'
        origin_label = f'Официальный рекомендательный перечень: {BANDS[band][0]}, соответствующая позиция'
    elif 'textbook' in x:
        source = SOURCES[x['textbook'].rsplit('-', 1)[0]]
        origin_path = f'{TEXTBOOKS}{x["textbook"].rsplit("-", 1)[0]}/#{x["textbook"]}'
        origin_label = f'{source["title"]}, {source["year"]}: рекомендация к самостоятельному чтению'
    else:
        origin_path = CAUCASUS_ROOT
        origin_label = 'Авторский маршрут мастерской «Толстой: Кавказ и человек»'
    art = {**ART_LIBRARY[x['art']], 'relation': x['art_note']}
    music = next(m for m in MUSIC if m['id'] == x['music'])
    scope = x.get('scope', 'Полный текст произведения, указанного в заглавии.')
    on_caucasus_route = x.get('editorial_route') == CAUCASUS_ROOT
    origin_in_navigation = on_caucasus_route and origin_path == CAUCASUS_ROOT
    body = caucasus_nav(x['slug']) if on_caucasus_route else ''
    slug = x['slug']
    sources = x.get('sources') or [(x['source'], x['source_label'])]
    paired = slug in COMPARISONS
    first = COMPARISONS.get(slug) or FIRST_TRIES.get(slug)
    if paired:
        body += f'<p><strong>Читаем вместе</strong> · {e(x["author"])}</p><ul class="sources">'
        body += ''.join(f'<li>{source_reference(url, label)}</li>' for url, label in sources)
        body += '</ul>'
        if slug == 'klimanova4b-17':
            body += '<p>По ссылкам можно узнать о повестях. Для сравнения возьмите сами книги в доступном вам издании.</p>'
    else:
        body += f'<p><strong>Читаем:</strong> {e(x["author"])}. {source_reference(x["source"], x["source_label"])}.</p>'
    body += f'<p class="context-note"><strong>Объём разбора:</strong> {e(scope)}</p>'
    body += lens_picker()
    origin_note = f'<p><a href="{e(origin_path, quote=True)}">{e(origin_label)}</a>.</p>'
    if not origin_in_navigation:
        body += origin_note
    headings = {h['before']: h['title'] for h in x.get('section_headings', [])}
    if first:
        body += f'<h2>До разбора</h2><p class="reading-prompt">{e(first)}</p>'
        body += '<p>Сначала скажите, что вы заметили. Если хочется, запишите одну фразу.</p>'
        body += '<details class="reading-pause"><summary>Сравнить свою мысль с разбором мастерской</summary>'
    elif not headings:
        body += '<h2>Литературный разбор</h2>'
    pause = READING_PAUSES.get(x['slug'])
    if pause and not 0 < pause[0] < len(x['paragraphs']):
        raise ValueError(f"Missing passage after reading pause for {x['slug']}")
    for i, paragraph in enumerate(x['paragraphs']):
        if pause and i == pause[0]:
            body += f'<p class="reading-prompt">{e(pause[1])}</p><details class="reading-pause"><summary>{e(pause[2])}</summary>'
        if i in headings:
            body += f'<h2>{e(headings[i])}</h2>'
        if slug == 'senior-059' and i < pause[0]:
            paragraph = paragraph.replace('скомкать пергамент', 'скомкать листок')
        body += f'<p>{e(paragraph)}</p>'
    if first or pause:
        body += '</details>'
    body += textual_basis(x.get('textual_basis', []))
    body += film_companions(x['slug'])
    body += '<section data-reading-lens-only="orthodox" hidden><h2>Встреча с православной мыслью</h2>'
    if x.get('quote_comments'):
        for comment in x['quote_comments']:
            body += quote_block(comment['id']) + '<p><strong>Комментарий мастерской.</strong> ' + e(comment['comment'].removeprefix('Комментарий мастерской. ')) + '</p>'
    else:
        body += quote_block(x['quote']) + '<p>' + e(x['reflection']) + '</p>'
    body += '</section>'
    art_questions = {
        'klimanova4a-07': 'Посмотрите на детей в «Тройке» Перова. Что можно узнать по их лицам? Как Чехов даёт нам услышать то, о чём дети думают во время игры?',
        'middle-085': 'Что в позе Алёнушки говорит о её состоянии? Можно ли по одной позе узнать, чего опасается Иван перед встречей с отцом?',
        'primary-007': 'Взгляните на веточки рядом с Алёнушкой. Почему в землянке Тарасникова именно веточка вдруг становится для рассказчика важнее всего остального?',
        'primary-009': 'На картине Рембрандта отец уже обнимает сына. Как Борис в письме пытается преодолеть расстояние между ним и мамой?',
        'senior-059': 'Выберите на картине одного из учеников. Можно ли узнать, какое решение он нашёл, по выражению лица? Что удаётся угадать рассказчику по лицу Леграна?',
    }
    if slug in art_questions:
        art['relation'] = art_questions[slug]
    optional = x['music'] == 'cello' and slug not in art_questions
    if optional:
        body += '<details class="optional-listening"><summary>После чтения · посмотреть картину или послушать музыку</summary>'
    body += '<h2>Рядом с книгой</h2>' + figure(art)
    if x['music'] == 'cello' and not optional:
        body += '<details class="optional-listening"><summary>Если хочется продолжить слушанием</summary>'
    body += f'<h2>Музыкальное сопровождение</h2><p><a href="/muzyka/#{x["music"]}">{e(music["composer"])}. {e(music["title"])}</a></p><p>{e(x["music_note"])}</p><p>По ссылке указаны исполнители и источник записи. Музыка включается только по вашему выбору.</p>'
    if x['music'] == 'cello':
        body += '</details>'
    if x.get('questions'):
        body += '<h2>Вопросы для разговора</h2><ol>' + ''.join('<li>' + e(q) + '</li>' for q in x['questions']) + '</ol>'
    task = x['task']
    if paired:
        task = 'Вернитесь к вопросу перед разбором. Найдите по одной подробности в каждом из двух текстов. Что вы поняли, только когда прочитали их рядом?'
    elif slug == 'klimanova4a-16':
        task = 'Выберите момент, когда мышь и воробей ещё могли договориться. Какие слова вы предложили бы каждому? Сравните свой разговор с тем, что случилось в сказке.'
    elif slug == 'middle-085':
        task = 'Сопоставьте две мысли Ивана об отце. Как можно объяснить его тревогу? Найдите в отрывке слово, из-за которого ваш ответ хочется уточнить.' 
    if x['slug'] == 'senior-059':
        task = ('Сравните два рассказа об одном вечере. Какую подробность Легран добавляет во второй раз? '
                'Что изменилось бы для читателя, сообщи её По сразу?')
    younger = slug.startswith(('primary-', 'klimanova4')) or slug == 'slepaya-loshad'
    evidence = '' if paired else 'Подтвердите свой ответ двумя деталями из текста. '
    form = ('Можно ответить вслух. Если нужно, попросите взрослого записать ваши слова.'
            if younger else 'Ответьте устно или запишите свою мысль в одном абзаце.')
    body += f'<h2>Собственный ответ</h2><p class="reading-prompt">{e(task)}</p><p>{e(evidence + form)}</p>'
    literary = ('Прочитайте ответ без одного из примеров. Что теперь осталось без объяснения?'
                if paired else 'Какая из двух найденных деталей важнее для вашего ответа и почему?')
    body += lens_questions(literary, TRADITION_BY_READING.get(slug, tradition_question(x['quote'])))
    body += book_links('read-' + slug)
    if x.get('note'):
        body += f'<aside class="context-note"><h2>Исторический текст и современные знания</h2><p>{e(x["note"])}</p><p><a href="{x["note_url"]}">Проверить справку ВОЗ</a></p></aside>'
    body += '<h2>Тексты и источники разбора</h2><ul>' + ''.join(f'<li>{source_reference(url, label)}</li>' for url, label in sources) + '</ul>'
    if origin_in_navigation:
        body += '<h2>Откуда выбрано произведение</h2>' + origin_note
    body += f'<p class="fine">{revision_note(essay_path(x))}Разбор и вопросы подготовлены мастерской с помощью ИИ. По ссылке в духовной цитате можно прочитать источник. Толкование рядом с ней принадлежит мастерской. Иллюстрации и музыку создали люди. Вы можете предложить другое прочтение и обосновать его текстом. Религиозное согласие не оценивается.</p><p><a href="{ROOT}">Вернуться к дополнительному чтению</a></p>'
    return body

def publish_extra_reading(page):
    data = json.loads(Path(__file__).with_name('extra_reading_data.json').read_text())
    pages = [(ROOT, 'Внеклассное и факультативное чтение', 'Книги, вопросы и самостоятельная работа для 1–11 классов.', hub()), (TEXTBOOKS, 'Что советуют прочитать учебники', '46 карточек по трём проверенным спискам: Климанова и Ланин.', textbook_hub())]
    for key, source in SOURCES.items():
        pages.append((TEXTBOOKS + key + '/', source['title'], f'{source["year"]}. Список для самостоятельного чтения и задания мастерской.', textbook_body(key)))
    for band, (label, count) in BANDS.items():
        assert len([x for x in data if x['band'] == band]) == count
        pages.append((ROOT + band + '/', 'Внеклассное чтение: ' + label, 'Официальный рекомендательный перечень и вопросы мастерской.', catalogue(band, data)))
    pages.append((CAUCASUS_ROOT, 'Толстой: Кавказ и человек', 'Шесть произведений, разные точки зрения и вопросы к собственному суждению.', caucasus_hub()))
    for path, title, lead, body in pages:
        page(path, title, lead, shell(title, lead, body), active='reading')
    paths = [path for path, _, _, _ in pages]
    for essay in ESSAYS + CATALOGUE_ESSAYS + INDEPENDENT_ESSAYS:
        path = essay_path(essay)
        title = essay['title']
        browser_title, introduction = article_intro(essay)
        page(path, browser_title, introduction, shell(title, introduction, essay_body(essay)), active='reading',
             structured={'@type': 'Article', 'headline': title, 'articleSection': 'Внеклассное чтение',
                         'image': SITE_URL + ART_LIBRARY[essay['art']]['image']})
        paths.append(path)
    return paths
