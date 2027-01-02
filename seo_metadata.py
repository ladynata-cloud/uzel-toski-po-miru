"""Search titles and descriptions derived from the workshop catalogue."""
import re

SEARCH_VERIFICATION = {
    'https://usel-toski-po-miru.art': {
        'google-site-verification': '-4QZJrrh9noyBFyS-h7_F0Lm9oFNKT7BKpmev74u8vU',
        'yandex-verification': '3104173b398c3ec0',
    },
}

PAGE_METADATA = {
    '/': (
        'Узел тоски по миру — школьная литература и разборы',
        'Литературная мастерская для 1–11 классов. Читайте произведения, '
        'разбирайте эпизоды в диалоге с православной мыслью и учитесь писать сочинения.',
    ),
    '/shkola/': (
        'Школьная литература по классам с 1 по 11 — темы и разборы',
        'Выберите класс и тему. В курсе есть ссылки на произведения, разборы эпизодов, '
        'вопросы для обсуждения и задания для самостоятельного ответа.',
    ),
    '/chtenie/vneklassnoe/': (
        'Внеклассное чтение для 1–11 классов — списки книг и разборы',
        '236 позиций рекомендательного перечня для начальной, средней и старшей школы. '
        'Подборки по классам, ссылки на разборы и вопросы для обсуждения книг.',
    ),
    '/k-sochineniyu/': (
        'Итоговое сочинение, ОГЭ и ЕГЭ — задания и разборы',
        'Шесть учебных маршрутов по русскому языку и литературе. '
        'Примеры ответов, творческие задания и вопросы для проверки своего текста.',
    ),
    '/chtenie/vneklassnoe/primary/': (
        'Внеклассное чтение для 1–4 классов — список книг',
        '69 позиций рекомендательного перечня для начальной школы. '
        'Сказки, рассказы и стихотворения с вопросами для обсуждения и ссылками на разборы.',
    ),
    '/chtenie/vneklassnoe/middle/': (
        'Внеклассное чтение для 5–9 классов — список книг',
        '105 позиций рекомендательного перечня для 5–9 классов. '
        'Отечественные и зарубежные произведения, вопросы для обсуждения и ссылки на разборы.',
    ),
    '/chtenie/vneklassnoe/senior/': (
        'Внеклассное чтение для 10–11 классов — список книг',
        '62 позиции рекомендательного перечня для старшей школы. '
        'Книги по темам, в том числе о нравственном выборе и исторической памяти, со ссылками на разборы.',
    ),
    '/chtenie/iz-uchebnikov/klimanova4a/': (
        'Климанова, 4 класс, часть 1 — внеклассное чтение',
        'Список «Советуем прочитать» из первой части учебника Климановой для 4 класса. '
        '22 позиции, включая былины, «Сказку о золотом петушке» и рассказы Куприна.',
    ),
    '/chtenie/iz-uchebnikov/klimanova4b/': (
        'Климанова, 4 класс, часть 2 — внеклассное чтение',
        'Список «Советуем прочитать» из второй части учебника Климановой для 4 класса. '
        '18 позиций, включая «Заячьи лапы», «Коня с розовой гривой» и рассказы Зощенко.',
    ),
    '/filosofiya/pochemu-dobro-pobedit-zlo/': (
        'Почему добро победит зло — о финале «Юшки» Платонова',
        'Девушка выучилась на врача, но опоздала к Юшке. Почему Платонов так поздно рассказывает о ней? '
        'Читаем финал рассказа и Первое послание к Коринфянам.',
    ),
    '/filosofiya/pochemu-dobro-silnee-zla/': (
        'Почему добро сильнее зла — «Чудесный доктор» Куприна',
        'Что удержало Пирогова на скамье после грубого ответа Мерцалова? '
        'Разбираем разговор в заснеженном саду и вспоминаем притчу о милосердном самарянине.',
    ),
    '/filosofiya/zabota-i-entropiya/': (
        'Зачем заботиться, если всё разрушается — «Матрёнин двор»',
        'Если утром в комнате опять холодно, куда делся вчерашний труд? На примере «Матрёнина двора» '
        'Солженицына разбираем, что о заботе может сказать физика.',
    ),
    '/filosofiya/prostit-ne-opravdyvaya/': (
        'Можно ли простить, не оправдывая зло — о Дуне и её отце',
        'Почему о последнем приезде Дуни мы узнаём от мальчика? Читаем «Станционного смотрителя» '
        'Пушкина и проверяем, что вправе сказать о прощении от имени героев.',
    ),
    '/filosofiya/svoboda-i-sluchaynost/': (
        'Свобода и случайность в «Капитанской дочке» Пушкина',
        'Почему Гринёву легче получить у Савельича сто рублей, чем полтину? '
        'Сравниваем два разговора и возвращаемся к молчанию Гринёва на суде.',
    ),
    '/filosofiya/nadezhda-bez-garantiy/': (
        'Можно ли надеяться без гарантий — «Кавказский пленник»',
        'В какой момент Костылин поддержал Жилина? Читаем рассказ Льва Толстого и обсуждаем, '
        'чем надежда отличается от расчёта вероятности удачного побега.',
    ),
    '/filosofiya/istina-i-smirenie/': (
        'Почему признать ошибку не значит проиграть — о «Горе от ума»',
        'Кто у Грибоедова успевает и осудить сплетника, и повторить его слова? '
        'Проследим по репликам гостей Фамусова, как они передают слух о Чацком.',
    ),
    '/filosofiya/mir-i-raznoglasie/': (
        'Возможен ли мир без единомыслия — Пушкин и Гаршин',
        'Пугачёв отпускает Гринёва, хотя тот готов воевать против него. '
        'Обсуждаем встречу в «Капитанской дочке» и поступки двух путевых сторожей в «Сигнале».',
    ),
    '/filosofiya/obrazovanie-i-dobrota/': (
        'Делают ли знания добрее — «Недоросль» и «Уроки французского»',
        'Митрофан уже начал считать, когда мать вмешалась в урок. Сравниваем задачу о трёхстах рублях '
        'у Фонвизина и деньги на молоко в рассказе Распутина.',
    ),
    '/filosofiya/dobro-i-zhestokost/': (
        'Как защитить добро и не привыкнуть к жестокости — Толстой и Гаршин',
        'Зачем Толстой дважды показывает замшевую перчатку полковника? '
        'Читаем «После бала» и «Сигнал» Гаршина, чтобы понять, что может сделать свидетель беды.',
    ),
    '/filosofiya/toska-po-miru/': (
        'Чего нам не хватает, когда мы тоскуем по миру',
        'Кто помнит, как смотритель делал дудочки? Как изменилась улица без Юшки? '
        'Читаем Пушкина и Платонова и замечаем, что осталось у людей друг от друга.',
    ),
    '/filosofiya/zachem-delat-dobro-bez-oglaski/': (
        'Зачем делать добро тайно — «Чудесный доктор» и «Юшка»',
        'Врач отказывается назвать себя, а Куприн сообщает его имя всем читателям. '
        'Кому принадлежит право рассказать о добром деле? Сопоставляем Куприна и Платонова.',
    ),
    '/filosofiya/granitsa-zaboty-i-opeki/': (
        'Где кончается забота и начинается опека — «Душечка» Чехова',
        'Саша просит Оленьку отпустить его одного до гимназии. Как понять, где остановиться? '
        'Читаем сцену в переулке и прислушиваемся к последним словам Саши.',
    ),
}

HOMEPAGE_ANALYSES = (
    '/masterskaya/chudesnyy-doktor-pomoshch/',
    '/masterskaya/sonya-slovo-i-prisutstvie/',
    '/masterskaya/smotritel-vozvrashchenie/',
)


BRAND = 'Узел тоски по миру'
EXAM = '/k-sochineniyu/itogovoe/'
# These routes have a choice of books. No single work represents the whole page.
PAGE_METADATA.update({
    EXAM: (
        'Итоговое сочинение: выбор произведения, аргументы и тренажёр | ' + BRAND,
        'Подготовка к итоговому сочинению без шаблонов и фактических ошибок. Как выбрать книгу, проверить тезис и связать его с конкретным эпизодом.',
    ),
    EXAM + 'pomoshchnik/': (
        'Итоговое сочинение: литературные аргументы и тренажёр для 11 класса | ' + BRAND,
        'Подготовка к итоговому сочинению по выбранному произведению без шаблонов и фактических ошибок: проверка тезиса, опоры на эпизод и смыслового моста.',
    ),
})


def sentence(text):
    return text if text.endswith(('.', '?', '!', '…')) else text + '.'


def school_metadata(work, author, grade, heading):
    # Shorten the commentary first. Never cut a word or a quotation mid-title.
    topic = author == 'Тема занятия'
    surname = author.split()[-1] if '. ' in author or author == 'Кир Булычёв' else author
    label = heading if topic else f'«{work}» ({surname})'
    title = f'{label}: разбор и вопросы к тексту, {grade} класс | {BRAND}'
    reference = '' if topic else f' «{work}» ({author})'
    for focus in ('Медленное чтение и разбор эпизодов', 'Чтение и разбор', 'Разбор'):
        base = f'{sentence(heading)} {focus}{reference} для {grade} класса без готовых штампов.'
        for ending in ('', ' Вопросы к тексту.', ' Вопросы для обсуждения.', ' Вопросы для самостоятельной работы.',
                       ' Вопросы к тексту и задание для самостоятельной работы.',
                       ' Вопросы для обсуждения и задание для самостоятельного письменного ответа.'):
            if 140 <= len(base + ending) <= 160:
                return title, base + ending
    # A few long names and headings alone take up most of a snippet.
    for focus in ('Разбор эпизодов', 'Разбор текста', 'Чтение'):
        short = f'{sentence(heading)} {focus}{reference} для {grade} класса.'
        if 140 <= len(short) <= 160:
            return title, short
    raise ValueError(f'Check school description length for {grade}: {heading}')


def reading_metadata(work, author, heading, kind):
    theme = heading.removeprefix(f'«{work}»: ')
    if kind == 'essay':
        # The catalogue can name a whole anthology. Prefer the story actually
        # studied in the essay when its headline identifies one.
        quoted = re.match(r'^«([^»]+)»(?: и «([^»]+)»)?[.:]? (.+)$', heading)
        if quoted:
            work, second, theme = quoted.groups()
            if theme.startswith('из «') and '»: ' in theme:
                theme = theme.split('»: ', 1)[1]
            if second:
                work += '» и «' + second
        elif ':' in heading:
            subject, theme = heading.split(':', 1)
            if subject in work.split('. '):
                work = subject
        if work.startswith('Тихая моя родина'):
            work, author = 'Тихая моя родина', 'Н. М. Рубцов'
        author = author.split(';')[0]
        author = re.sub(r'^([А-ЯЁа-яё-]+) ([А-ЯЁ]\.)$', r'\2 \1', author)
    title = f'«{work}» {author} — разбор текста: {theme.strip()} | {BRAND}'
    description = (f'{sentence(heading)} Внимательный разбор произведения «{work}» ({author}) '
                   'с опорой на художественную деталь и вопросами для размышления.')
    return title, description


def catalogue_metadata(records):
    result = {}
    for work, author, path, kind, grade, _, heading, _ in records:
        if kind == 'school':
            # One URL per unit. Prefer a work named in the heading, otherwise
            # retain the first reading and its own (possibly collective) credit.
            if path not in result or work.casefold() in heading.casefold():
                result[path] = school_metadata(work, author, grade, heading)
        elif kind in ('workshop', 'essay'):
            result[path] = reading_metadata(work, author, heading, kind)
    return result


def page_metadata(path, title, description, catalogue):
    if path in catalogue:
        return catalogue[path]
    if re.fullmatch(r'/shkola/\d+/', path):
        grade = path.split('/')[2]
        heading = title.split(': ', 1)[-1]
        _, description = school_metadata('', 'Тема занятия', grade, heading)
    name, description = PAGE_METADATA.get(path, (title, description))
    if path != '/' and not name.endswith(' | ' + BRAND):
        name += ' | ' + BRAND
    return name, description
