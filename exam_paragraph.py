"""Step-by-step written practice on the existing exam routes."""
import json
import re
from pathlib import Path
from html import escape

ROOT = Path(__file__).parent
BOOKS = {}
FACTS = {
    'primary-007': 'Тарасников просит не топить землянку. Зелёная веточка пробилась из бревна.',
    'primary-009': 'Борис пишет матери до выхода на передовую. Позже он перевязывает раненого товарища.',
    'senior-059': 'Легран рисует жука. Череп на рисунке видит рассказчик. Уточните по тексту, что герой узнаёт позднее.',
    'slepaya-loshad': 'В «Слепой лошади» Догони-Ветер тянет верёвку колокола случайно. Решение принимают горожане.',
    'klimanova4a-07': 'В «Беглеце» Пашка оказывается в больнице. В «Детворе» дети играют в лото. Не соединяйте эти события в один сюжет.',
}


def register_books(lessons, grades, articles):
    works = json.loads((ROOT / 'essay_workshop/catalog.json').read_text(encoding='utf-8'))['works']
    def key(s):
        return s.lower().replace('ё', 'е')
    def add(code, name, fact=''):
        title = key(name)
        matches = [w for w in works if (m := re.search('«([^»]+)»', w['title']))
                   and ('«' + key(m[1]) + '»') in title and
                   (key(w['title'].split('«')[0].strip(' .').split()[-1]) in title)]
        if len(matches) == 1 and not fact:
            fact = matches[0]['title'] + '. ' + matches[0]['fact']
        BOOKS[code] = [name, fact]
    BOOKS.clear()
    for w in works:
        add('text-' + w['id'], w['title'], w['fact'])
    for d in lessons:
        add('lesson-' + d['slug'], f'{d["author"]}. «{d["work"]}»')
    for n, grade in grades.items():
        if n >= 5:
            for unit in grade['units']:
                add(f'school-{n}-{unit["id"]}', unit['reading'])
    for x in articles:
        title = x['title'].split(':')[0].split('». ')[0]
        if title.count('«') > title.count('»'):
            title += '»'
        add('read-' + x['slug'], x['author'].rstrip('.') + '. ' + title, FACTS.get(x['slug'], ''))


def book_links(code):
    return f'''<aside class="context-note"><strong>Подойдёт ли прочитанное для вашей темы?</strong>
    <p>Выберите эпизод и объясните, что он доказывает. Если читали несколько книг, укажите одну.</p>
    <a href="/k-sochineniyu/itogovoe/?book={code}#compose">Собрать аргумент для итогового сочинения</a> ·
    <a href="/k-sochineniyu/ege-russkiy/?book={code}#compose">ЕГЭ 27 · обосновать своё мнение</a></aside>'''


def compose(slug):
    if slug == 'sobesedovanie':
        return ''
    books = BOOKS if slug in ('itogovoe','ege-russkiy') else {}
    data = json.dumps(books, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    coach = (ROOT / 'essay_workshop/coach.js').read_text(encoding='utf-8')
    counter = coach[coach.index('function firstDraftLine'):coach.index('function normalized')].rstrip()
    script = (ROOT / 'exam_paragraph.js').read_text(encoding='utf-8').replace('/*COUNTER*/', counter)
    css = (ROOT / 'exam_paragraph.css').read_text(encoding='utf-8')
    return f'''<section id="compose" data-track="{escape(slug)}">
    <style>{css}</style>
    <p class="eyebrow">Самостоятельная работа</p><h2>Собрать ответ по шагам</h2>
    <noscript>Включите JavaScript для сборки текста или воспользуйтесь вопросами из занятий ниже.</noscript>
    <div data-station hidden>
    <label>Задание<select data-mode></select></label>
    <p data-brief></p>
    <p class="fine">Шаги помогают выстроить мысль. В своей редакции можно изменить порядок и число абзацев. Объём отдельного упражнения задаёт мастерская.</p>
    <p class="fine">Пока вы пишете, временная копия остаётся в этой вкладке. После обновления её можно открыть здесь. На общем устройстве перед уходом очистите свою работу.</p>
    <div class="cp-tools" data-recovery hidden><button type="button" class="button" data-resume>Восстановить черновик вкладки</button>
    <button type="button" class="button secondary" data-discard>Удалить временную копию</button></div>
    <p data-backup role="status"></p><p data-saved role="status"></p>
    <details data-source><summary>Прочитать учебный текст</summary><div class="cp-source"></div></details>
    <label>Вопрос или своя тема<textarea rows="2" data-topic></textarea></label>
    <div data-library hidden><label>Книга для собственного аргумента<select data-book></select></label>
    <details data-facts><summary>Сверить детали после своей попытки</summary><p></p></details></div>
    <p data-reading-lens-only="orthodox" hidden>Духовный комментарий помогает точнее назвать мысль. Для доказательства обратитесь к эпизоду книги и объясните поступок или слова героя. Цитата из толкования сама по себе этого шага не заменяет.</p>
    <div data-steps></div>
    <p class="cp-tools"><button type="button" class="button" data-join>Собрать черновик</button>
    <button type="button" class="button secondary" data-undo hidden>Вернуть прежнюю редакцию</button></p>
    <label>Ваша редакция · после изменения шагов соберите её заново или внесите правки здесь<textarea rows="8" data-result></textarea></label>
    <p role="status" data-count></p><p data-mirror></p>
    <fieldset><legend>Самопроверка</legend><div data-checks></div></fieldset>
    <p class="fine">Считаем слова в вашей редакции без заголовка и отдельных чисел. Инициалы с фамилией и слова через дефис считаются за одно. Счёт ориентировочный. Смысл и точность проверьте с учителем.</p>
    <p class="fine">Кнопка «Сохранить здесь» оставляет копию в этом браузере и после закрытия вкладки. На общем устройстве скачайте текст, затем удалите сохранённую копию. Черновики разных заданий и книг хранятся отдельно. Для возврата откройте то же задание с той же книгой.</p>
    <div class="cp-tools"><button type="button" class="button secondary" data-keep>Сохранить здесь</button>
    <button type="button" class="button secondary" data-restore>Открыть сохранённое</button>
    <button type="button" class="button secondary" data-erase>Очистить поля и удалить запись</button></div>
    <h3>Чистый лист для учителя</h3><p>В лист войдут вопрос, ваша редакция, число слов и отмеченные пункты. Перед передачей проверьте текст и уберите личные сведения. <a href="/proverka/#teachers" target="_blank" rel="noopener noreferrer">Как обсудить работу</a>.</p>
    <div class="cp-tools"><button type="button" class="button" data-copy>Копировать</button>
    <button type="button" class="button secondary" data-txt>Скачать TXT</button>
    <button type="button" class="button secondary" data-paper>Печать</button></div>
    <p data-message role="status"></p>
    </div>
    <script type="application/json" data-books>{data}</script><script>{script}</script></section>'''
