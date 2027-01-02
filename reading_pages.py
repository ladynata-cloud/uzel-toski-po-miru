"""Full pages for each programme block, with direct links to spiritual sources."""
from html import escape as e
from reading_lists import references_for_unit
from extra_reading import related_for_unit
from reading_depth import load_depth
from school_data import load_grades
from school_prompts import first_response, revision_check
from reading_lens import lens_picker
from quote_sources import quote_block, COLLECTION
from quote_dialogues import additional_dialogue
from illustrations import figure
from music import MUSIC

TEXT_LINKS = {
    (7, 'unit-17'): ('https://lib.ru/SHUKSHIN/shukshin_chudik.txt', 'В. М. Шукшин. «Чудик» — прочитать рассказ'),
    (8, 'unit-08'): ('https://ilibrary.ru/text/17/p.1/index.html', 'Ф. М. Достоевский. «Бедные люди»: письма от 8 апреля, далее — ответ Вареньки'),
    (11, 'unit-15'): ('https://ilibrary.ru/text/2160/p.1/index.html', 'А. П. Платонов. «Возвращение»: полный текст, включая финал у поезда'),
    (5, 'unit-07'): ('https://ilibrary.ru/text/1250/p.1/index.html', 'И. С. Тургенев. «Муму»: полный текст'),
    (10, 'unit-02'): ('https://ilibrary.ru/text/994/index.html', 'А. Н. Островский. «Гроза»: текст и оглавление'),
    (10, 'unit-03'): ('https://www.ilibrary.ru/text/475/index.html', 'И. А. Гончаров. «Обломов»: текст и оглавление'),
}


from exam_paragraph import book_links

def reading_path(grade, unit):
    return f'/shkola/{grade}/{unit["id"]}/'


def publish_reading_pages(page, lessons, art_library):
    depth = load_depth()
    grades = load_grades()
    by_slug = {d['slug']: d for d in lessons}
    all_units = [(n, u) for n, g in grades.items() for u in g['units']]
    expected = {(n, u['id']) for n, u in all_units}
    if expected != set(depth):
        raise ValueError(('Depth coverage differs', expected - set(depth), set(depth) - expected))
    paths = []
    for position, (n, u) in enumerate(all_units):
        path = reading_path(n, u)
        paths.append(path)
        paragraphs = ''.join(f'<p>{e(p)}</p>' for p in depth[(n, u['id'])])
        lesson = by_slug.get(u['lesson'])
        art = ''
        if u['art']:
            work = art_library[u['art']]
            art = f'''<section id="art"><h2>Иллюстрация к тексту</h2>{figure(work)}</section>'''
        music = [m for m in MUSIC if lesson and m.get('lesson') == lesson['slug']]
        listening = ''
        if music:
            links = ''.join(f'<li><a href="/muzyka/#{m["id"]}">{e(m["composer"])}. {e(m["title"])}</a></li>' for m in music)
            listening = f'<section id="listening"><h2>Продолжить слушанием</h2><ul>{links}</ul><p>Музыка сопровождает чтение. По ссылке указаны исполнители, источник записи и её связь с темой.</p></section>'
        source_items = []
        if (n, u['id']) in TEXT_LINKS:
            url, label = TEXT_LINKS[(n, u['id'])]
            source_items.append(f'<li><a href="{e(url, quote=True)}">{e(label)}</a></li>')
        if lesson:
            for url, label in lesson['sources']:
                if url.startswith('http') and 'biblioteka3' not in url:
                    source_items.append(f'<li><a href="{e(url, quote=True)}">{e(label)}</a></li>')
        sources = f'<ul class="sources">{"".join(source_items)}</ul>' if source_items else ''
        workshop = ''
        if lesson:
            workshop = (
                '<p id="workshop-note">В мастерской отдельный черновик. Перед переходом сохраните ответ '
                'в этом уроке или скопируйте его.</p>'
                f'<p><a class="button secondary" href="/masterskaya/{u["lesson"]}/" '
                f'aria-describedby="workshop-note">Мастерская · «{e(lesson["work"])}»</a></p>'
            )
        if n < 5:
            writing = 'Покажи в книге место, которое помогло тебе ответить. Скажи своими словами, что ты там заметил. Можно попросить взрослого прочитать это место вместе с тобой.'
            bridge = '/k-sochineniyu/sobesedovanie/'
            bridge_label = 'Как развивается навык устного ответа'
        elif n < 8:
            writing = 'Напишите один абзац: ответ на вопрос, пример из произведения и объяснение этого примера. Прочитайте вслух и уберите предложения, которые повторяют уже сказанное.'
            bridge = '/k-sochineniyu/oge-russkiy/'
            bridge_label = 'Дальнейший путь к сочинению-рассуждению'
        elif n < 10:
            writing = 'Подтвердите свой ответ эпизодом или репликой и объясните выбранную деталь. Если сравниваете произведения, назовите, что именно сопоставляете, и приведите пример из каждого текста.'
            bridge = '/k-sochineniyu/oge-literatura/'
            bridge_label = 'Сочинение и сопоставление на ОГЭ по литературе'
        else:
            writing = 'Подберите к своему выводу два разных текстовых основания. Есть ли деталь, которая заставляет уточнить вашу мысль? Включите её в рассуждение и проверьте, ответили ли вы на вопрос задания.'
            bridge = '/k-sochineniyu/itogovoe/'
            bridge_label = 'Декабрьское итоговое сочинение и литературная аргументация'
        if (n, u["id"]) in {(1, "unit-08"), (2, "unit-09"), (3, "unit-12"), (4, "unit-14")}:
            writing = 'Покажите запись другому читателю. Что ему ещё надо узнать о книге?'
        next_n, next_u = all_units[(position + 1) % len(all_units)]
        nav = '<a href="#writing">Вопрос и ответ</a><a href="#analysis">Разбор</a><a href="#tradition">Духовное сопоставление</a><a href="#revision">Доработать ответ</a>' + ('<a href="#art">Искусство</a>' if art else '') + ('<a href="#listening">Слушание</a>' if listening else '') + '<a href="#sources">Тексты и источники</a>'
        body = f'''<div class="wrap"><div class="breadcrumb"><a href="/shkola/">Курс по классам</a><span>/</span><a href="/shkola/{n}/">{n} класс</a><span>/</span>Чтение и анализ</div><header class="page-title"><p class="eyebrow">{n} класс · Тема {u['id'][5:]} · Дополнительный курс</p><h1>{e(u['title'])}</h1><p class="lead">{e(u['reading'])}</p>{lens_picker()}</header><div class="reading-layout"><nav class="reading-nav" aria-label="В разборе"><p class="eyebrow">В разборе</p>{nav}</nav><article class="article reading-detail">
        {first_response(n, u, bool(sources))}
        <section id="analysis"><span class="section-no">02 · После первой попытки</span>
            <h2>Литературный разбор</h2>
            <details><summary>Открыть разбор мастерской</summary>
                <p>{e(u['analysis'])}</p>{paragraphs}
            </details>
            <p>Нашли подтверждение своей мысли или заметили, с чем хочется поспорить? <a href="#draft">Дополнить свой ответ</a></p>
        </section>
        <section id="tradition"><h2>Встреча со святоотеческой мыслью</h2><details><summary>Открыть цитату и вопрос к ней</summary>{quote_block(u['quote'])}<div class="school-dialogue"><h3>Комментарий мастерской</h3><p>{e(u['dialogue'])}</p></div>{additional_dialogue(str(n)+'-'+u['id'])}<p class="fine">Цитата и имя автора ведут к источнику. Знаком […] отмечены пропуски. <a href="/tsitaty/">Примечания к цитатам</a>.</p></details></section>
        <section id="revision"><span class="section-no">03 · Самопроверка</span>
        <h2>Что уточнить в ответе?</h2><p>{writing}</p>{revision_check(n, u)}
        <p><a href="#draft">Вернуться к своему тексту</a></p>{workshop}{book_links("school-" + str(n) + "-" + u["id"]) if n >= 5 else ""}<p><a href="{bridge}">{bridge_label}</a> · <a href="/filosofiya/">Общие вопросы о добре, свободе и надежде</a></p></section>
        {art}{listening}
        {references_for_unit(n,u["id"])}{related_for_unit(n,u["id"])}<section id="sources"><h2>Тексты и источники</h2>{sources}<p>Объём чтения и варианты выбора указаны в начале разбора. Работайте с полным текстом выбранного произведения или названных фрагментов.</p><p><a href="{COLLECTION}">Подборка духовных цитат на biblioteka3.ru</a> · <a href="/tsitaty/">Примечания к цитатам</a> · <a href="/uchebniki/">Учебные линии и доступные фрагменты</a> · <a href="/shkola/#approach">Основания курса</a></p><p class="fine">Аналитические тексты подготовлены мастерской с помощью ИИ. Ученик может предложить другое прочтение, если обоснует его произведением. Религиозное согласие не является критерием оценки.</p></section>
        <nav class="next-lesson" aria-label="Продолжить курс"><a href="/shkola/{n}/#topics">Все темы {n} класса</a><a href="{reading_path(next_n, next_u)}">Далее: {e(next_u['title'])}</a></nav></article></div></div>'''
        subject = 'Литературное чтение' if n < 5 else 'Литература'
        from school_questions import LITERARY
        task = LITERARY.get((n, int(u['id'].split('-')[1])), u['practice'])
        description = f'{subject}, {n} класс. {u["reading"]} {task}'
        page(path, u['title'], description, body, active='school')
    return paths
