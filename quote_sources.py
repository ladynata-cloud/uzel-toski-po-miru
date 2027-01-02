"""Approved spiritual quotations, transcribed from the user's selected collections.

Do not add a quotation without checking the topic page. See EDITORIAL_RULES.md.
"""
from html import escape as esc
import re
import json
from pathlib import Path

COLLECTION = 'https://www.biblioteka3.ru/biblioteka/citaty/'
VERIFIED_ON = '2026-10-02'
QUOTES = [
    dict(id='nadezhda', title='Труд надежды', topic='Об унынии', page='txt01.html',
         text='Если возобладает нами уныние, то душе предлежит великий подвиг.', excerpt=True,
         attribution='Преподобный Нил Сорский. О восьми главных страстях и о победе над ними. Глава VI «Против духа уныния»',
         work='https://www.biblioteka3.ru/biblioteka/nil_sorsk/txt09.html',
         note='Первое предложение цитаты. Название уточнено по заглавию самого труда. В продолжении говорится о трудности борьбы с унынием.',
         comment='Подвиг здесь — труд, а не эффектный жест. В литературном чтении спрашиваем, что помогает человеку продолжать заботиться и действовать. Аскетическое понятие уныния не служит диагнозом персонажу или читателю; печаль, горе и заболевание нельзя объявлять нравственной виной.', lessons=[]),
    dict(id='srebrolubie', title='Когда обладание закрывает другого', topic='О сребролюбии', page='txt02.html',
         text='Сребролюбие начинается под видом раздаяния милостыни, а оканчивается ненавистию к бедным.', excerpt=True,
         attribution='Преподобный Иоанн Лествичник. Лествица',
         work='https://www.biblioteka3.ru/biblioteka/lestvica/txt_16.html#c1',
         note='Первое предложение цитаты. Продолжение описывает перемену человека после накопления денег.',
         comment='Духовный автор проверяет направление желания: что происходит с отношением к людям? В художественном тексте исследуем, становятся ли деньги, статус или обладание важнее другого человека. Это не обвинение всякого достатка и не похвала вынужденной бедности.', lessons=[]),
    dict(id='vnimanie', title='Внимание и благоговение', topic='О молитве', page='txt04.html',
         text='Должно начинать с начала, то есть совершать молитву со вниманием и благоговением', excerpt=True,
         attribution='Святитель Игнатий Брянчанинов. Аскетические опыты. Том 1. «О молитве Иисусовой». Беседа старца с учеником',
         work='https://www.biblioteka3.ru/biblioteka/ignatiy_br/tom_1/txt_27.html#c2',
         note='Начало одного предложения. Продолжение раскрывает цель покаяния и постоянство названных качеств.',
         comment='Это наставление о молитве. Встреча с литературой строится по аналогии внимания: слышит ли герой обращённое к нему слово и способен ли пересмотреть себя? Само чтение стихотворения не объявляется молитвой, а эстетическое чувство — доказательством духовной зрелости.', lessons=[]),
    dict(id='smirenie', title='Смирение и покой', topic='О гордости', page='txt06.html',
         text='Где смирение, там и покой, а где гордость, там смущение и нестроение. Спасение снискивается смирением, а не гордостию',
         excerpt=False,
         attribution='Душеполезные поучения преподобного Макария Оптинского',
         work='https://www.biblioteka3.ru/biblioteka/optina/makariy5/txt03.html#c1',
         note='Цитата приведена целиком. В подборке назван преподобный Макарий Оптинский.',
         comment='Смирение здесь относится к самому читающему. В литературном разговоре можно спросить, не превращается ли наша уверенность в правоте в удовольствие от чужого унижения. Это вопрос мастерской, а не характеристика героя, данная духовным автором.',
         lessons=[('nedorosl', 'Фонвизин: воспитание и обращение с людьми'), ('gore-ot-uma-sluh', 'Грибоедов: слух и самоуверенность')]),
    dict(id='skorbi', title='Невидимые скорби', topic='О скорбях', page='txt05.html',
         text='У каждого человека свои скорби, только для постороннего глаза они незаметны.',
         excerpt=True,
         attribution='Преподобных Оптинских старцев. Душеполезные поучения',
         work='https://www.biblioteka3.ru/biblioteka/optina/opt_st7/txt04.html#a1',
         note='Первое предложение цитаты. В подписи подборки указан сборник, а не имя отдельного автора. Продолжение касается терпения скорбей и спасения души.',
         comment='Для нашего чтения это повод заметить границу внешнего суждения. Сочувствие не делает все поступки человека правильными, но помогает не пропустить его боль. Такое применение к художественному произведению принадлежит мастерской.',
         lessons=[('miloserdie-i-sovest', 'Пушкин: милосердие и верность совести'), ('bazarov-za-predelami-spora', 'Тургенев: человек за пределами спора')]),
    dict(id='molitva', title='Внимание в молитве', topic='О молитве', page='txt04.html',
         text='Во время молитвы неполезно стремиться к высоким чувствованиям.',
         excerpt=True,
         attribution='Преподобных Оптинских старцев. Душеполезные поучения',
         work='https://www.biblioteka3.ru/biblioteka/optina/opt_st3/txt04.html#a5',
         note='Первое предложение цитаты. В подписи подборки указан сборник. Далее говорится о внимании к смыслу произносимых слов; прочитайте продолжение по ссылке.',
         comment='Это высказывание именно о молитве. Мы не превращаем его в общее запрещение сильных чувств. При чтении Бунина и Шмелёва оно помогает поставить отдельный вопрос: что в религиозном опыте герой или рассказчик видит извне и что остаётся внутренним?',
         lessons=[('chistyy-ponedelnik-tayna', 'Бунин: границы знания о другом'), ('leto-gospodne-pamyat', 'Шмелёв: память и духовный опыт')]),
]

# Additional excerpts checked against the saved source pages retrieved 2026-10-02.
QUOTES.extend([
    dict(id='darenie', title='Дар и самопревозношение', topic='О гордости', page='txt06.html',
         text='Гордость есть как бы пренебрежение Бога, когда кто, сделав доброе дело, приписывает его не Богу, а собственной силе', excerpt=False,
         attribution='Толкование блаженного Феофилакта, архиепископа Болгарского на Евангелие от Марка',
         work='https://www.biblioteka3.ru/biblioteka/feofil_bolgar/mark/txt03.html#c1',
         note='Полная цитата из тематической страницы. Заключительная точка в источнике находится за внешними кавычками.',
         comment='В литературном сопоставлении спрашиваем, помнит ли герой о полученной помощи или превращает успех в доказательство собственного превосходства. Этот вопрос не отнимает у человека право радоваться труду и развивать способности.', lessons=[]),
    dict(id='pristrastie', title='Вещь и привязанность', topic='О сребролюбии', page='txt02.html',
         text='Не деньги виноваты, а пристрастие к деньгам.', excerpt=True,
         attribution='Преподобных Оптинских старцев. Душеполезные поучения',
         work='https://www.biblioteka3.ru/biblioteka/optina/opt_st7/txt01.html#c1',
         note='Первое предложение. Далее приведены примеры богатства без привязанности и бедности с пристрастием к богатству.',
         comment='Различаем материальную нужду, владение вещью и власть желания над отношениями. Бедность сама по себе не делает человека святым, а достаток — злым.', lessons=[]),
    dict(id='peremena', title='Возможность перемены', topic='О гордости', page='txt06.html',
         text='Грешник, если приобретет себе смирение, делается праведником, напротив того, праведник, если предается гордыне, делается грешником', excerpt=False, leading_excerpt=True,
         attribution='Святой преподобный Ефрем Сирин. Творения. Том 2',
         work='https://www.biblioteka3.ru/biblioteka/efrem_sir/tom_2/txt31.html#c1',
         note='Последнее предложение более длинной цитаты на странице. Предшествующие предложения здесь не приводятся; заключительная точка находится за внешними кавычками источника.',
         comment='Нравственная характеристика не является неизменной кличкой. В литературе проверяем возможность перемены поступками и не выдаём единичное сожаление за завершённое исправление.', lessons=[]),
    dict(id='blagodarenie', title='Благодарение и немощь', topic='О скорбях', page='txt05.html',
         text='За всё воздавай благодарение Богу, ибо благодарение ходатайствует пред Богом о немощах', excerpt=False, leading_excerpt=True,
         attribution='Преподобные Варсонофий Великий и Иоанн Пророк. Руководство к духовной жизни',
         work='https://www.biblioteka3.ru/biblioteka/vars_ioann/txt09.html#c1',
         note='Второе, последнее предложение цитаты. Первое предложение здесь не приводится; заключительная точка находится за внешними кавычками источника.',
         comment='Это религиозное обращение к человеку, а не требование благодарить причинителя насилия. В чтении различаем признательность за помощь и оправдание чужой жестокости.', lessons=[]),
])


QUOTES.extend(json.loads(Path(__file__).with_name('additional_quotes.json').read_text()))

def quote_block(quote_id, show_source=True):
    q = next(q for q in QUOTES if q['id'] == quote_id)
    url = COLLECTION + q['page']
    ending = ' […]' if q['excerpt'] else ''
    beginning = '[…] ' if q.get('leading_excerpt') else ''
    source = f'''<p class="fine"><a href="{esc(q['work'], quote=True)}">Открыть текст, на который ссылается подборка</a></p>'''
    return f'''<blockquote class="quote sourced-quote" cite="{url}"><p><a href="{url}">«{beginning}{esc(q['text'])}{ending}»</a></p><cite><a href="{url}">{esc(q['attribution'])}</a><span class="quote-origin">Источник: biblioteka3.ru · {esc(q['topic'])}</span></cite></blockquote>''' + (source if show_source else '')


def direct_quote_links(body):
    urls = {q['id']: COLLECTION + q['page'] for q in QUOTES}
    return re.sub(r'href="/tsitaty/#([a-z-]+)"', lambda m: f'href="{urls[m[1]]}"' if m[1] in urls else m[0], body)


def anthology_block(q):
    """The words and the attribution both point to the chapter used for transcription."""
    url = esc(q['url'], quote=True)
    excerpt = ('[…] ' if q.get('omit_start') else '') + q['text'] + (' […]' if q.get('omit_end') else '')
    return (f'<blockquote class="quote sourced-quote" cite="{url}">'
            f'<p><a href="{url}">«{esc(excerpt)}»</a></p>'
            f'<cite><a href="{url}">{esc(q["attribution"])}</a>'
            f'<span class="quote-origin">Сокровищница духовной мудрости · {esc(q["topic"])}</span>'
            f'</cite></blockquote><p class="fine">{esc(q["note"])}</p>')


def publish_quotes(page):
    from philosophy_essays import ESSAYS
    anthology = ''.join(
        f'<section id="anthology-{a["slug"]}"><h3>{esc(a["anthology"]["topic"])}</h3>'
        f'{anthology_block(a["anthology"])}'
        f'<p>Читать статью <a href="/filosofiya/{a["slug"]}/">«{esc(a["title"])}»</a></p></section>'
        for a in ESSAYS)

    census = json.loads(Path(__file__).with_name('quote_census.json').read_text())
    rows = ''.join(f'<tr><th><a href="{COLLECTION}{x["page"]}">{esc(x["topic"])}</a></th><td>{x["quotations"]}</td></tr>' for x in census['topics'])
    census_html = f'<section id="collection-count"><h2>Сколько цитат в подборке на biblioteka3.ru?</h2><p>По подсчёту мастерской от 2 октября 2026 года — <strong>{census["total"]} отдельных цитат в восьми тематических разделах</strong>. На сайте сейчас использованы {len(QUOTES)} проверенных цитатных фрагментов из этой подборки.</p><div class="table-scroll"><table class="comparison-table"><thead><tr><th>Раздел исходного сайта</th><th>Цитат</th></tr></thead><tbody>{rows}</tbody><tfoot><tr><th>Всего</th><td>{census["total"]}</td></tr></tfoot></table></div><p class="fine">Считаем отдельные цитатные записи, а не абзацы и не уникальные фразы после удаления повторов. В разделе о сребролюбии два абзаца содержат по две цитаты. Меню, случайные цитаты и другие сборники из «Смотрите также» не включены. Подсчёт относится к содержимому на дату проверки.</p></section>'
    sections = []
    for q in QUOTES:
        ending = ' […]' if q['excerpt'] else ''
        related = ''.join(f'<li><a href="/masterskaya/{slug}/#tradition">{esc(label)}</a></li>' for slug, label in q['lessons'])
        related_section = f'<h3>Встреча с литературой</h3><ul>{related}</ul>' if related else '<p><a href="/shkola/">Сопоставления в курсе по классам</a></p>'
        sections.append(f'''<section id="{q['id']}"><h2>{q['title']}</h2>
        {quote_block(q['id'], show_source=False)}
        <p class="fine">{esc(q['note'])}</p><p><a href="{COLLECTION}{q['page']}">Цитатник: «{q['topic']}»</a> · <a href="{q['work']}">Текст, на который ссылается цитатник</a></p>
        <h3>Комментарий мастерской</h3><p>{esc(q['comment'])}</p>{related_section}</section>''')
    body = f'''<div class="wrap"><div class="breadcrumb"><a href="/">Главная</a><span>/</span>Проверенные цитаты</div>
    <header class="page-title"><p class="eyebrow">Духовное чтение · источник и комментарий</p><h1>Слова, которым<br>нужна точность</h1><p class="lead">Два собрания духовных текстов. Слова и подпись под каждой цитатой ведут к той странице, с которой мы её сверяли.</p></header>
    <article class="prose"><nav class="jump-links" aria-label="Собрания цитат"><a href="#anthology">Сокровищница духовной мудрости · {len(ESSAYS)}</a><a href="#collection-count">Подборка biblioteka3.ru · {len(QUOTES)}</a></nav>
    <aside class="prompt-box" aria-labelledby="history-link">
      <h2 id="history-link" style="margin-top:0"><a href="/tsitaty/istoriya/">Как собирали цитаты Святых Отцов</a></h2>
      <p>Один из составителей «Сокровищницы духовной мудрости», митрополит Павел (Пономарёв), дал Михаилу Васильевичу Крашенинникову разрешение публиковать цитаты из сборника.</p>
      <p><a href="/tsitaty/istoriya/#pismo">Резолюция и скан письма Коломенской епархии № 285</a></p>
    </aside>
    <h2>Как мы цитируем</h2><p>Сохраняем слова, орфографию и пунктуацию источника. Пропуск начала или продолжения обозначаем знаком […]. Под каждой выпиской указываем источник и даём ссылку на тематическую страницу. В названиях трудов исправляем опечатки и случайные латинские буквы. Если указан только сборник, не подставляем имя автора по догадке.</p>
    <p>Комментарий мастерской отделён от цитаты. Сопоставление с литературой не означает, что духовный автор писал об этом произведении или что писатель опирался на данный текст. Литературные произведения и библейские тексты, которые мы разбираем, имеют собственные ссылки: это отдельные первоисточники.</p>
    <p class="fine">Первые фрагменты подборки biblioteka3.ru сверены 2 октября, дополнение — 9 октября 2026 года. Повторная сверка и три новых фрагмента — 18 ноября 2026 года. Это сверка с указанной веб-подборкой, не текстологическая проверка по печатным изданиям. Подборка включает святых отцов и других духовных авторов: авторство каждого высказывания уточняем отдельно.</p>
    <section id="anthology"><h2>Сокровищница духовной мудрости</h2>
    <p>Для каждой из <a href="/filosofiya/">философских статей</a> мы выбрали отдельную выписку. Источники сверки — электронные публикации сборника на <a href="https://www.biblioteka3.ru/biblioteka/sokrovishhnica-duhovnoj-mudrosti/index.html">biblioteka3.ru</a> и в <a href="https://azbyka.ru/otechnik/prochee/sokrovishnitsa-duhovnoj-mudrosti/">«Азбуке веры»</a>. Числа после имени отсылают к номеру издания в списке составителей и к странице. Ссылки на полные тексты, которые удалось установить, приведены в самих статьях.</p>
    <p class="fine">Сверено 26 декабря 2026 года. Многоточие без скобок сохранено по сборнику. В квадратных скобках отмечены наши пропуски.</p>
    {anthology}</section>
    <h2>Цитаты из творений святых отцов и других духовных авторов</h2>
    <p><a href="{COLLECTION}">Восемь тематических разделов исходной подборки</a>. Их подсчёт приведён отдельно от выписок из «Сокровищницы духовной мудрости».</p>
    {census_html}
    {''.join(sections)}
    <p><a href="/chtenie-i-tradiciya/">Как мы соединяем духовное чтение и литературный разбор</a></p></article></div>'''
    page('/tsitaty/', 'Проверенные духовные цитаты', 'Цитаты из «Сокровищницы духовной мудрости» и подборки biblioteka3.ru. Подписи, ссылки на источники и комментарии мастерской.', body)
