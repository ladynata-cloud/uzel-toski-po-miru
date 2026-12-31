"""A writing desk for the existing fourteen comparisons, with a second reading of each pair."""
import json
from html import escape
from pathlib import Path

from exam_tracks import ESSAY_WORKSHOP
from site_config import site_path
from reading_pairs import PAIRS, PAIRS_PATH, PAIR_PRACTICE_PATH, THEMES


# Shown after the first paragraph. Keep the challenge tied to the two scenes.
REVISIONS = {
    'metel-i-zhuk': 'Сравните Бурмина и Леграна в ту секунду, когда они начинают объяснение. '
                    'Можно ли по вашему абзацу понять, кому из рассказчиков самому ещё нужна разгадка?',
    'pervoe-vpechatlenie': 'Читатель может сомневаться и в легенде, и в рассказе Уикхема. '
                           'Какая подробность всё же заставляет его разделить тревогу Ватсона или доверие Элизабет?',
    'nahodka': 'Если читатель узнает историю парашюта вместе с мальчиками, что он потеряет? '
               'Помогает ли пример Сани объяснить эту потерю?',
    'golosa': 'Кто в каждом эпизоде знает о судьбе солдата больше зрителя или собеседника? '
              'Проверьте, не решили ли вы за мать, что случилось с сыном после съёмки.',
    'semeynaya-veshch': 'Закройте слова о чувствах мальчиков. Сможете ли вы по тому, что каждый сделал, '
                        'понять, почему куртка и кактус стали им так дороги?',
    'pisma': 'Попробуйте поменять местами причины, по которым медлят Борис и Толгонай. '
             'Что в письме Бориса или в разговоре с полем мешает это сделать?',
    'chekhov': 'Прочитайте только то, что вы написали о лошадёнке и женщинах у костра. '
               'Где кончается видимое и начинается догадка о том, что слушатель понял?',
    'vopros': 'Попробуйте заменить вопросы Веры и Бена приказами. '
              'Чей ответ тогда останется неуслышанным? Чем это грозит в каждой сцене?',
    'pomoshch': 'Кто первым решает, какая помощь нужна Мерцалову и Павлухе? '
                'Какая реплика в каждом эпизоде могла бы изменить это решение?',
    'derevya': 'Уберите из абзаца слова о том, как надо беречь деревья. '
               'Что в судьбе родника поможет объяснить просьбу из «Белой берёзы»?',
    'zvon': 'Достаточно ли того, что человека удалось позвать на помощь? '
            'Найдите в абзаце два поступка, по которым видно, что было после встречи.',
    'obeshchanie': 'Прочтите своё суждение об Алёше так, словно оно относится к Дадону. '
                   'Как меняет вашу оценку то, в чьих руках власть наказать?',
    'shkola': 'Представьте, что Ваню описали только по фотографии, а Юлию — по отметкам. '
              'Что именно читатель упустит в каждом случае?',
    'mest': 'Если оставить только слова о том, что оба героя остановились, что станет непонятно? '
            'Уточните, кому каждый из них ещё мог помочь в эту минуту.',
}


def _book(side, label):
    return f'''<div class="pp-book">
<h3><a target="_blank" rel="noopener" id="pp-{side}-title"></a></h3>
<p id="pp-{side}-question"></p>
<label for="pp-{side}">{label}</label>
<textarea id="pp-{side}" rows="3" aria-describedby="pp-{side}-question" maxlength="5000"></textarea>
<p id="pp-{side}-message" role="alert"></p></div>'''


def _exercise(pair):
    def book(work):
        return dict(name=work.name, url=site_path(work.path), prompt=work.observation)
    return dict(question=pair.question, left=book(pair.left), right=book(pair.right),
                task=pair.task, hint=pair.hint, challenge=REVISIONS[pair.anchor])


def publish_pair_practice(page):
    if set(REVISIONS) != {p.anchor for p in PAIRS}:
        raise ValueError('Each reading pair needs its own revision prompt')
    options = []
    for theme in THEMES:
        options.append(f'<optgroup label="{escape(theme.heading)}">')
        for pair in theme.pairs:
            names = ' и '.join(work.name[work.name.index('«'):] for work in (pair.left, pair.right))
            options.append(f'<option value="{pair.anchor}">{escape(names)}</option>')
        options.append('</optgroup>')

    data = json.dumps({pair.anchor: _exercise(pair) for pair in PAIRS}, ensure_ascii=False).replace('<', '\\u003c')
    css = Path(__file__).with_suffix('.css').read_text(encoding='utf-8')
    js = Path(__file__).with_name('practice_drafts.js').read_text(encoding='utf-8')
    js += Path(__file__).with_suffix('.js').read_text(encoding='utf-8')
    body = f'''<style>{css}</style>
<div class="wrap pp">
<nav class="breadcrumb" aria-label="Путь к тренажёру"><a href="/">Главная</a><span>/</span><a href="/trenazhery/">Тренажёры</a></nav>
<h1>Сопоставить две книги</h1>
<noscript>Для работы с черновиком включите JavaScript или откройте
<a href="{PAIRS_PATH}">14 заданий с подсказками</a> и напишите ответ на бумаге.</noscript>
<div id="pp-desk" hidden>
<div class="pp-choice"><label for="pp-select">Пара книг</label><select id="pp-select">{''.join(options)}</select></div>
<p id="pp-status" role="status"></p>
<h2 id="pp-question" tabindex="-1"></h2>
<div class="pp-books">
{_book('left', 'Деталь из первой книги')}
{_book('right', 'Деталь из второй книги')}
</div>
<div class="pp-answer">
<h3>Один абзац о двух книгах</h3>
<p id="pp-task"></p>
<details id="pp-help"><summary>Нужна подсказка</summary><p id="pp-hint"></p></details>
<label for="pp-text" id="pp-label">Как связаны эти детали?</label>
<textarea id="pp-text" rows="5" maxlength="30000" aria-describedby="pp-task"></textarea>
<p id="pp-text-message" role="alert"></p>
<button type="button" id="pp-check" class="button">Перейти к самопроверке</button>
<section id="pp-review" hidden>
<h3 id="pp-revise" tabindex="-1">Зачем здесь обе книги?</h3>
<div class="pp-versions pp-notes">
<div><strong id="pp-left-name"></strong><p id="pp-left-note"></p></div>
<div><strong id="pp-right-name"></strong><p id="pp-right-note"></p></div>
</div>
<p id="pp-challenge"></p>
<p>Перечитайте первую деталь. Что во втором эпизоде уточняет вашу мысль или заставляет с ней поспорить?</p>
<label for="pp-edit">Моя новая версия</label>
<textarea id="pp-edit" rows="5" maxlength="30000" aria-describedby="pp-challenge"></textarea>
<button type="button" id="pp-compare" class="button">Сравнить версии</button>
<p id="pp-edit-message" role="alert"></p>
<div id="pp-result" hidden>
<h3 id="pp-result-title" tabindex="-1">Что изменилось?</h3>
<div class="pp-versions"><div><strong>Было</strong><p id="pp-before"></p></div>
<div><strong>Стало</strong><p id="pp-after"></p></div></div>
<p>Покажите фразу, для которой понадобились обе детали. Сохранится ли её смысл, если убрать один пример?</p>
<button type="button" class="button secondary" id="pp-again">Уточнить абзац</button>
<p>Для работы над отдельной фразой скопируйте свой абзац и вставьте его в
<a href="{ESSAY_WORKSHOP}?start=paragraph" target="_blank" rel="noopener">тренажёр сочинения</a>.</p>
</div></section>
<p><a href="{PAIRS_PATH}" id="pp-back">К этой паре в подборке</a></p>
</div>
<p class="fine">За общим компьютером удалите свои записи перед уходом. Текстовый файл можно сохранить у себя.</p>
<p id="pp-conflict" class="fine" hidden></p>
<div class="pp-actions">
<button type="button" id="pp-download" class="button secondary" disabled>Скачать запись (.txt)</button>
<button type="button" id="pp-clear" class="button secondary" disabled>Удалить запись этой пары</button>
<button type="button" id="pp-next" class="button secondary">Другая пара</button>
</div>
</div>
<p class="fine"><a href="{PAIRS_PATH}#abzats">Пример абзаца о «Метели» и «Золотом жуке»</a> · <a href="/trenazhery/">Все тренажёры</a></p>
<p class="fine">Вопросы подготовлены мастерской с помощью ИИ. Ваш ответ остаётся у вас.</p>
</div>
<script type="application/json" id="pp-pairs">{data}</script>
<script>{js}</script>'''
    page(PAIR_PRACTICE_PATH, 'Сопоставить два произведения. Тренажёр',
         'Напишите абзац о двух книгах. Выберите одну из 14 пар, найдите две детали, '
         'проверьте свою мысль по текстам и сравните две версии ответа.', body, active='practice')
    return PAIR_PRACTICE_PATH
