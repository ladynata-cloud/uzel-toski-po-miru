"""Original philosophical essays; scientific models are not theological proofs."""
from html import escape as e
import json
from pathlib import Path
from illustrations import figure
from art_library import ART_LIBRARY
from music import MUSIC
from philosophy_essays import ESSAYS
from publication_seo import revision_note
from site_config import SITE_URL
from quote_sources import anthology_block
from reading_lens import lens_picker, lens_questions


THEME_READING = json.loads(Path(__file__).with_name('theme_reading.json').read_text())

def publish_philosophy(page):
    paths = ['/filosofiya/']
    music = {m['id']: m for m in MUSIC}
    cards = []
    for index, a in enumerate(ESSAYS, 1):
        path = f'/filosofiya/{a["slug"]}/'
        paths.append(path)
        cards.append(f'''<article class="thought-card"><p class="eyebrow">{index:02d} · {e(a['theme'])}</p><h2><a href="{path}">{e(a['title'])}</a></h2><p>{e(a['lead'])}</p><p class="fine">{e(a['lens'])}</p><a href="{path}">Читать статью</a> · <a href="{path}#tradition">{e(a["anthology"]["topic"])}</a></article>''')
        sections = ''.join(f'<section id="part-{n}"><h2>{e(title)}</h2>{text}</section>' for n, (title, text) in enumerate(a['sections'], 1))
        nav = ''.join(f'<a href="#part-{n}">{e(title)}</a>' for n, (title, _) in enumerate(a['sections'], 1))
        listens = []
        for mid, question in a['music']:
            m = music[mid]
            listens.append(f'''<div class="thought-listen"><h3>{e(m['composer'])}. {e(m['title'])}</h3><p class="fine">{e(m['kind'])}. {e(m['performers'])}</p><p>{e(question)}</p><p><a href="{e(m['url'], quote=True)}">Открыть запись у источника</a> · <a href="/muzyka/#{mid}">О записи и её связи с чтением</a></p></div>''')
        sources = ''.join(f'<li id="source-{n}"><a href="{e(url, quote=True)}">{e(title)}</a><span class="source-purpose">{e(note)}</span></li>' for n, (url, title, note) in enumerate(a['sources'], 1))
        books = ''.join(f'<li><a href="/masterskaya/{slug}/">{e(title)}</a> — {e(question)}</li>' for slug, title, question in a['books'])
        further = THEME_READING.get(a['slug'], [])
        further_html = '<section><h2>Продолжить эту тему</h2><ul>' + ''.join(f'<li><a href="{e(url, quote=True)}">{e(title)}</a><p>{e(note)}</p></li>' for url, title, note in further) + '</ul></section>' if further else ''
        q = a['anthology']
        sources_note = e(a['sources_note'])
        nxt = ESSAYS[index % len(ESSAYS)]
        art = {**ART_LIBRARY[a['art']], 'relation': ''}
        body = f'''<div class="wrap"><div class="breadcrumb"><a href="/">Главная</a><span>/</span><a href="/filosofiya/">Философская мастерская</a></div><header class="page-title"><p class="eyebrow">{e(a['theme'])} · Статья {index:02d}</p><h1>{e(a['title'])}</h1><p class="lead">{e(a['lead'])}</p><p class="thought-lens">{e(a['lens'])}</p>{lens_picker()}</header>
        <div class="reading-layout">
        <nav class="reading-nav" aria-label="В этой статье"><p class="eyebrow">В этой статье</p>{nav}
          <a href="#tradition">Сокровищница духовной мудрости</a>
          <a href="#picture">{e(a['art_title'])}</a><a href="#listening">Слушать</a>
          <a href="#writing">Написать своё</a><a href="#sources">Источники</a></nav>
        <article class="article thought-article">
        {sections}
        <details id="tradition" data-philosophy-source class="school-dialogue">
          <summary>Сокровищница духовной мудрости · {e(q['topic'])}</summary>
          {anthology_block(q)}
          <p><strong>Комментарий мастерской.</strong> {e(a['quote_comment'])}</p>
          <p class="fine"><a href="/tsitaty/#anthology-{a['slug']}">Выписка в указателе</a> · <a href="/tsitaty/istoriya/">История сборника и разрешение на публикацию</a></p>
        </details>
        <section id="picture" class="thought-picture"><h2>{e(a['art_title'])}</h2>{figure(art)}{a['art_text']}</section>
        <section id="listening"><h2>Слушать после чтения</h2>{''.join(listens)}</section>
        <section id="writing" class="thought-writing"><p class="eyebrow">От вопроса к сочинению</p>
          <h2>{e(a['prompt'])}</h2><p>{e(a['writing'])}</p>
          {lens_questions(a['literary_question'], a['orthodox_question'])}
          <h3>Два произведения для сравнения</h3><ul>{books}</ul>
          <details><summary>Как использовать эту тему при подготовке к экзамену</summary>
          <p>Это тема мастерской. Для <a href="/k-sochineniyu/itogovoe/">итогового сочинения</a> обоснуйте свой ответ примером из литературы. На <a href="/k-sochineniyu/ege-russkiy/">ЕГЭ по русскому</a> отправной точкой служит предложенный текст и позиция автора. На <a href="/k-sochineniyu/ege-literatura/">ЕГЭ по литературе</a> нужен анализ произведения.</p></details>
        </section>
        {further_html}<section id="sources"><h2>Источники и границы прочтения</h2>
          <ol class="sources thought-sources">{sources}</ol><p>{sources_note}</p>
          <p class="fine">{revision_note(path)}Материалы подготовлены с помощью ИИ. Сведения об изображении и записи приведены рядом с ними.</p></section>
        <nav class="next-lesson" aria-label="Продолжить чтение"><a href="/filosofiya/">Все философские статьи</a><a href="/filosofiya/{nxt['slug']}/">Далее: {e(nxt['title'])}</a></nav>
        </article></div></div>'''
        page(path, a['title'], a['lead'], body, active='philosophy', structured={
            '@type': 'Article', 'headline': a['title'], 'articleSection': 'Философская мастерская',
            'image': SITE_URL + art['image'], 'citation': q['url'],
        })
    theme_art = {**ART_LIBRARY['philosophers'], 'relation': 'Павел Флоренский и Сергей Булгаков на картине Михаила Нестерова.'}
    body = f'''<div class="wrap"><header class="page-title">
      <p class="eyebrow">Философская мастерская · {len(ESSAYS)} статей</p>
      <h1>Добро. Свобода.<br>Надежда.</h1>
      <p class="lead">Можно ли простить человека, когда примирение уже невозможно? И почему рука, которая помогает пленнику выбраться из ямы, принадлежит тому, кто сам почти утратил надежду?</p></header>
      <div class="catalogue-intro"><p>Для первого знакомства с мастерской откройте статью <a href="/filosofiya/toska-po-miru/">о тоске по миру</a>. Если хочется поспорить, начните с двух соседних заглавий. «Добро сильнее зла» и «Добро победит зло» — сколько нужно доказать, чтобы перейти от первого утверждения ко второму?</p>
      <p>У каждой статьи своя выписка из <a href="/tsitaty/#anthology">«Сокровищницы духовной мудрости»</a>. Открыть её можно по названию темы. В православном ракурсе выписка раскрывается сразу. Ракурс меняет и вопрос к сочинению.</p></div>
      <div class="thought-grid">{''.join(cards)}</div>
      <section class="thought-method prose"><h2>О чём можно спорить</h2>
      <p>Можно принять довод о поступке героя и усомниться в том, что мы прочли у писателя именно это. Можно проверить на бумаге все шесть бросков кубика и возразить, что надежда не подчиняется этому расчёту. Можно читать вместе с нами апостола Павла и не разделять нашей веры. Расхождение лучше всего видно там, где двое готовы вернуться к одной и той же строке.</p>
      {figure(theme_art)}<p><a href="/filosofiya/pochemu-dobro-pobedit-zlo/#picture">Рассмотреть «Философов» вместе с первой статьёй</a></p>
      <p><a href="/k-sochineniyu/">Подготовка к сочинению</a> · <a href="/shkola/">Книги по классам</a> · <a href="/tsitaty/istoriya/">Как собирали цитаты Святых Отцов</a></p></section></div>'''
    page('/filosofiya/', 'Философская мастерская', 'Статьи о добре, свободе, надежде и мире. Христианская мысль, математика, физика, живопись и музыка.', body, active='philosophy')
    return paths
