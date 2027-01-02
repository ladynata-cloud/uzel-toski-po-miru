from reading_links import open_sources_separately
#!/usr/bin/env python3
"""Build the static literary workshop. Source content and all published HTML live here."""
from pathlib import Path
from html import escape as esc
import json
from content_extra import EXTRA
from course import ERAS, MODULES
from site_sections import publish_sections
from quote_sources import publish_quotes, direct_quote_links
from quote_history import HISTORY_PATH, LETTER, PREVIEW, publish_quote_history
from quote_dialogues import additional_dialogue
from workshop_revisions import revise_workshops
from illustrations import lesson_artwork
from visitor_pages import opening, pathways, about_workshop, publish_review
from book_index import catalogue_records, publish_catalogue
from music import lesson_music, publish_music
from reading_lens import lens_picker, lens_questions
from school_lenses import WORKSHOP_QUESTIONS
from school import publish_school
from school_data import load_grades
from art_library import ART_LIBRARY, publish_art
from textbooks import publish_textbooks
from exams import publish_exams
from exam_tracks import ESSAY_WORKSHOP, essay_workshop_body, home_section as exam_home
from essay_workshop.personal_package import build_personal_package, standalone_workshop
from essay_workshop.review_package import build_review_package
from philosophy import publish_philosophy
from reading_pages import publish_reading_pages, reading_path
from reading_lists import publish_reading_lists
from extra_reading import publish_extra_reading, ESSAYS, CATALOGUE_ESSAYS, INDEPENDENT_ESSAYS
from exam_paragraph import register_books, book_links
from reader_catalogue import DATA_PATH, SEARCH_PATH, publish_reader_catalogue
from reading_practice import publish_reading_practice
from practice_index import publish_practice_index
from pair_practice import publish_pair_practice
from retelling import publish_retelling
from articles import home_articles, load_articles, publish_articles
from caucasus_reading import home_card as caucasus_home, navigation as caucasus_nav
from site_config import SITE_URL, deployment_links, write_domain_file
from seo_metadata import catalogue_metadata, page_metadata, SEARCH_VERIFICATION
from reading_pairs import reading_links, publish_reading_pairs
from publication_seo import enrich_schema, sitemap_dates, write_sitemap

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist'
ORIGIN = SITE_URL
TITLE = 'Узел тоски по миру'
FIPI = 'https://fipi.ru/'
FIPI_ESSAY = 'https://fipi.ru/itogovoe-sochinenie'
FIPI_FAQ = 'https://fipi.ru/itogovoe-sochinenie/itogovoye-sochineniye-voprosy-i-otvety'
FIPI_RU = 'https://doc.fipi.ru/ege/dlya-predmetnyh-komissiy-subektov-rf/2026/russki_yazyk_mr_ege_2026.pdf'
FIPI_LIT = 'https://doc.fipi.ru/ege/dlya-predmetnyh-komissiy-subektov-rf/2026/literatura_mr_ege_2026.pdf'
FIPI_DEMO = 'https://fipi.ru/ege/demoversii-specifikacii-kodifikatory'
PUSHKIN_2 = 'https://ilibrary.ru/text/107/p.2/index.html'
PUSHKIN_8 = 'https://ilibrary.ru/text/107/p.8/index.html'
TOLSTOY_3 = 'https://ilibrary.ru/text/1846/p.3/index.html'
TOLSTOY_6 = 'https://ilibrary.ru/text/1846/p.6/index.html'
CHEKHOV = 'https://ru.wikisource.org/wiki/Студент_(Чехов)'
LUKE_10 = 'https://azbyka.ru/biblia/?Lk.10:25-37'
LUKE_22 = 'https://azbyka.ru/biblia/?Lk.22:54-62'

def link(url, label):
    return f'<a href="{esc(url, quote=True)}">{label}</a>'

LESSONS = [
 dict(slug='miloserdie-i-sovest', number='01', author='Александр Пушкин', work='Капитанская дочка',
      title='Милосердие и верность совести', time='35–45 минут', skill='Тезис и доказательство',
      lead='Можно ли принять помощь и остаться свободным в своём решении?',
      desc='Сопоставляем подарок Гринёва и его разговор с Пугачёвым. Учимся доказывать мысль двумя эпизодами.',
      start='Вспомните ситуацию из книги, когда благодарность не означает согласия со всеми поступками человека. Попробуйте одним предложением объяснить эту разницу. Пока не ищите красивых слов.',
      reading=f'''<p>Прочитайте главы II «Вожатый» и VIII «Незваный гость». Если сюжет незнаком, сначала прочитайте повесть целиком: наше занятие не заменяет встречи с книгой.</p>
        <p>{link(PUSHKIN_2,'Открыть главу II')} · {link(PUSHKIN_8,'Открыть главу VIII')}</p>
        <p>Отметьте два момента: Гринёв отдаёт вожатому заячий тулуп; позднее он отвечает на предложение Пугачёва служить ему. В первом эпизоде герой ещё не знает, кому помогает. Во втором он понимает, от кого зависит его жизнь.</p>
        <blockquote class="quote"><p>«Я природный дворянин; я присягал государыне императрице: тебе служить не могу».</p><cite>А. С. Пушкин. «Капитанская дочка», глава VIII</cite></blockquote>''',
      questions=[
        'На что рассчитывает Гринёв, когда дарит тулуп? Какая деталь позволяет судить о его намерении?',
        'Почему отказ служить Пугачёву требует от героя мужества? Назовите обстоятельство, которое делает выбор трудным.',
        'Какие отношения связывают эти эпизоды: повторение, противопоставление, развитие мысли? Объясните свой выбор.',
        'Можно ли по одному милосердному поступку оправдать все действия человека? Как избежать такого скачка в рассуждении?'],
      analysis='<p>Гринёв дарит вожатому заячий тулуп в благодарность за помощь. Он ещё не знает, кто перед ним, и не ждёт ответной услуги. Позже Пугачёв спасает его. Гринёв благодарен ему, но перейти на его сторону не может: он уже дал присягу.</p>\n        <p>Гринёв помнит полученное добро и всё же отвечает за собственное решение. Благодарность и верность присяге для него совместимы. Этот вывод можно проверить по двум выбранным эпизодам. Формула «Гринёв хороший человек» слишком широка: она не объясняет ни подарок, ни отказ.</p>\n        <div class="context-note"><strong>Работа с повествованием.</strong> Историю рассказывает Гринёв. В сочинении различайте его слова, поступки других героев и своё толкование. Реплика персонажа не становится автоматически прямым высказыванием Пушкина.</div>',
      tradition='<p>Прочитайте <a href="/tsitaty/#skorbi">точный фрагмент о скорбях, незаметных для постороннего</a>. На странице сохранены подпись выбранного цитатника и ссылка на источник.</p>\n        <p><strong>Комментарий мастерской.</strong> При чтении Пушкина эти слова помогают спросить: всё ли мы знаем о человеке, которого судим? В главе II Гринёв отвечает на конкретную нужду встреченного человека, ещё не зная его будущей роли. В главе VIII благодарность не заставляет его отказаться от присяги.</p>\n        <p>Можно пожалеть человека и при этом не согласиться с его поступками. Покажите это на двух эпизодах: что Гринёв принимает, а в чём отказывает? Сопоставление с духовным текстом принадлежит мастерской и не доказывает, что Пушкин опирался именно на него.</p>',
      bridge='Какая формулировка точнее: «Пугачёв милосерден» или «В этом эпизоде Пугачёв проявляет милосердие»? Что меняет ограничение «в этом эпизоде»?',
      quiz_question='Какое утверждение можно обосновать сопоставлением двух прочитанных эпизодов?',
      choices=[
        ('Гринёв заранее дарит тулуп, чтобы позднее получить защиту.',False,'Такой расчёт текстом не подтверждён. В главе II Гринёв не знает будущей роли своего проводника.'),
        ('Благодарность не мешает Гринёву сохранять верность своему нравственному обязательству.',True,'Подарок и последующий отказ служить Пугачёву дают два разных основания для этого вывода.'),
        ('Один добрый поступок отменяет нравственную оценку всех остальных поступков.',False,'Это обобщение выходит за пределы эпизодов. Отдельное проявление милосердия не доказывает такой вывод.')],
      prompts=[
        ('Учебный абзац','Объясните в 100–150 словах, как в характере Гринёва соединяются благодарность и верность совести. Используйте оба эпизода и объясните связь между ними.'),
        ('Фрагмент итогового сочинения','Подготовьте тезис и литературный аргумент к теме «Всегда ли благодарность требует согласия?». Это фрагмент, а не полное итоговое сочинение.'),
        ('Анализ для ЕГЭ по литературе','Как диалог Гринёва с Пугачёвым раскрывает характер Гринёва? Напишите учебный ответ с опорой на реплики и обстоятельства разговора. Объясните роль диалога, не ограничиваясь пересказом.')],
      checks=['Я ответил на выбранный вопрос, а не просто охарактеризовал героя.','Каждый вывод связан с конкретным эпизодом.','Я объяснил доказательство своими словами.','Я различаю повествователя, персонажа и автора.'],
      hint='Начните с предложения «Благодарность может сочетаться с…». Затем назовите поступок в главе II и объясните его смысл. Перейдите к главе VIII словами, которые выражают связь, а не просто хронологию: «При этом…», «Та же самостоятельность проявляется…». Закончите ответом на исходный вопрос.',
      teacher='Предложите ученикам сначала доказать две разные трактовки поступка, а потом сравнить силу доказательств. В обсуждении оценивайте точность обращения к тексту. Согласие с православным прочтением не должно быть условием высокой оценки.',
      sources=[(PUSHKIN_2,'А. С. Пушкин. «Капитанская дочка», глава II'),(PUSHKIN_8,'А. С. Пушкин. «Капитанская дочка», глава VIII'),('/tsitaty/#skorbi','Проверенная цитата о незаметных скорбях: текст, подпись и источник')]),
 dict(slug='uvidet-drugogo', number='02', author='Лев Толстой', work='Кавказский пленник',
      title='Увидеть другого человека', time='30–40 минут', skill='Деталь и характер',
      lead='Как конкретный поступок меняет отношения между людьми?',
      desc='Читаем эпизоды с Диной. Разбираемся, почему маленькая предметная деталь бывает убедительнее общей похвалы.',
      start='Что делает характеристику человека убедительной? Сравните два высказывания: «Она отзывчивая» и «Она принесла голодному человеку еду». Во втором случае есть наблюдаемое действие. Но для вывода ещё нужно объяснить его значение.',
      reading=f'''<p>Прочитайте рассказ, затем вернитесь к эпизодам с Диной в частях III и VI и первому побегу в части V. Проследите последовательность действий: изготовление кукол, еда для пленного, помощь при побеге.</p>
        <p>{link(TOLSTOY_3,'Открыть часть III')} · {link('https://ilibrary.ru/text/1846/p.5/index.html','Открыть часть V')} · {link(TOLSTOY_6,'Открыть часть VI')}</p>
        <blockquote class="quote"><p>«Снеси на место, Дина, а то хватятся, — прибьют тебя».</p><cite>Л. Н. Толстой. «Кавказский пленник», часть VI</cite></blockquote>
        <p>Эта реплика позволяет увидеть, что Жилин думает и об опасности для девочки. Когда будете разбирать помощь Дины, учитывайте ответную заботу.</p>''',
      questions=[
        'Какие предметы участвуют в отношениях Дины и Жилина? Выберите два и объясните значение каждого.',
        'Чем помощь при побеге отличается от первого проявления симпатии? Что меняется в цене поступка?',
        'Какие действия позволяют говорить о взаимном внимании, а не об односторонней помощи?',
        'Что мы знаем о чувствах Дины из текста, а что только предполагаем? Отметьте границу между наблюдением и догадкой.'],
      analysis='''<p>Кукла, молоко, шест — детали, которые связывают разные эпизоды. Они позволяют проследить, как знакомство становится практической помощью. В анализе важно показать эту последовательность, а не составить перечень предметов.</p>
        <p>Вывод «Дина добрая» можно сделать точнее: в её действиях сочувствие становится готовностью помочь человеку в опасности. Для доказательства достаточно разобрать один выбранный эпизод подробно — кто действует, что делает, чем рискует, как отвечает другой.</p>
        <div class="context-note"><strong>Точность важнее догадки.</strong> Текст позволяет анализировать поступки Дины, но не даёт оснований приписывать ей сформулированное православное вероучение. Христианское сопоставление принадлежит читателю.</div>''',
      tradition='''<p>Сопоставьте рассказ с притчей о милосердном самарянине (Лк. 10:25–37). В ней вопрос о ближнем раскрывается через помощь пострадавшему: сострадание получает конкретную форму действия.</p>
        <p>Такое чтение предлагает православный вопрос к рассказу: могу ли я увидеть нужду человека раньше, чем решу, к какой группе он принадлежит? Это вопрос для размышления, а не утверждение о тождестве двух произведений.</p>
        <p>Найдите одну смысловую близость и одно существенное различие между притчей и рассказом. В сравнении должны оставаться видны оба текста: обстоятельства, герои и развитие событий у них различны.</p>''',
      bridge='Сформулируйте различие между «чувствовать жалость» и «помогать». Какая деталь рассказа нужна, чтобы это различие стало доказательством, а не общим рассуждением?',
      quiz_question='Как превратить упоминание художественной детали в анализ?',
      choices=[
        ('Перечислить все предметы, которые встречаются в рассказе.',False,'Перечень показывает наблюдательность, но не объясняет, как детали раскрывают характер или отношения.'),
        ('Назвать деталь, объяснить действие героя и связать наблюдение с выводом.',True,'Так появляется доказательство: предмет или жест рассматривается в контексте поступка и отвечает на вопрос задания.'),
        ('Заменить разбор детали словами «автор использует много выразительных средств».',False,'Общая формула не показывает ни конкретного средства, ни его роли. Вернитесь к одному эпизоду.')],
      prompts=[
        ('Учебный абзац','В 100–150 словах объясните, как одна предметная деталь помогает раскрыть отношения Дины и Жилина. Назовите эпизод и объясните значение детали.'),
        ('Фрагмент итогового сочинения','Подготовьте литературный аргумент к теме «В чём проявляется деятельное сострадание?». Сначала сформулируйте мысль, затем разберите поступок Дины.'),
        ('Анализ для ЕГЭ по литературе','Как поступки раскрывают характер Дины? Напишите учебный ответ с двумя наблюдениями по тексту. Покажите развитие отношений, избегая простого перечисления событий.')],
      checks=['Я назвал конкретную деталь и эпизод.','Я объяснил роль детали в раскрытии отношений.','Я не приписал герою убеждения, о которых текст не сообщает.','Мой вывод вытекает из разбора поступка.'],
      hint='Постройте рассуждение по трём вопросам: что именно дано в тексте, что это позволяет понять, как наблюдение отвечает на тему? После слов «Дина приносит…» должно появиться объяснение. Попробуйте продолжить: «Этот поступок показывает…, потому что…».',
      teacher='Попросите выбрать разные детали и защитить свой выбор. Не превращайте сравнение с притчей в поиск полного совпадения. Полезный результат занятия — умение заметить как смысловую близость, так и границы сопоставления.',
      sources=[(TOLSTOY_3,'Л. Н. Толстой. «Кавказский пленник», часть III'),(TOLSTOY_6,'Л. Н. Толстой. «Кавказский пленник», часть VI'),(LUKE_10,'Евангелие от Луки, 10:25–37. Притча о милосердном самарянине')]),
 dict(slug='svyaz-vremen', number='03', author='Антон Чехов', work='Студент',
      title='Память, которая отзывается', time='30–40 минут', skill='Повествование и интерпретация',
      lead='Почему давняя история может стать личным переживанием?',
      desc='Наблюдаем за переменой в восприятии Ивана Великопольского. Учимся отделять факт, переживание и толкование.',
      start='Бывало ли, что книга, написанная давно, вдруг отзывалась в вашем собственном опыте? Можно не рассказывать о личном: назовите литературный пример. Попробуйте объяснить, что именно соединяет читателя с далёким событием.',
      reading=f'''<p>Прочитайте «Студента» целиком: это небольшой рассказ. Отметьте настроение Ивана Великопольского в начале и в конце, а между ними — событие, после которого его восприятие меняется.</p>
        <p>{link(CHEKHOV,'Открыть полный текст рассказа')}</p>
        <p>Иван рассказывает двум женщинам об отречении апостола Петра. Реакция слушательниц побуждает его иначе почувствовать связь прошлого с настоящим.</p>
        <details><summary>Пять минут на спор о финале</summary><p>Разделите лист пополам. Слева запишите, что Василиса и Лукерья сказали и сделали у костра. Справа — что Иван подумал о них по дороге домой. Какая из его догадок кажется вам наиболее убедительной? Где остаётся место для сомнения?</p><p>Обсудите в паре, разделяет ли повествователь радость Ивана. Можно предложить своё прочтение. Найдите в финале слова, которые помогут возразить даже вам самим.</p></details>
        <blockquote class="quote"><p>«И ему казалось, что он только что видел оба конца этой цепи: дотронулся до одного конца, как дрогнул другой».</p><cite>А. П. Чехов. «Студент»</cite></blockquote>''',
      questions=[
        'Какие слова в начале рассказа передают восприятие мира героем? Как меняется это восприятие к финалу?',
        'Как реагируют Василиса и Лукерья? Почему при пересказе не стоит сводить их реакции к одной и той же?',
        'Кому принадлежит образ непрерывной цепи событий? Как это помогает понять слова «ему казалось»?',
        'Какие чувства слушательниц прямо показаны, а какие мотивы их реакции остаются предметом толкования?'],
      analysis='<p>В начале рассказа Ивану кажется, что жизнь всегда была и будет тяжёлой. У костра он рассказывает двум женщинам об отречении Петра. Что Иван замечает у огня, а о чём начинает думать, когда уже идёт по дороге? Попробуйте ответить одной фразой.</p>\n        <details><summary>Сравнить своё наблюдение с разбором мастерской</summary><p>Василиса плачет, а Лукерья краснеет и молчит. По дороге Иван сначала думает о Василисе, а вскоре уже о целой деревне и обо всех людях. Встреча у костра помогла ему почувствовать связь времён. Заметьте, сколько места в конце рассказа занимают его мысли. А что сказали о пережитом сами женщины?</p></details>\n        <div class="context-note"><strong>Проверка формулировки.</strong> Различайте утверждения «герой чувствует», «повествователь сообщает» и «я понимаю этот образ как…». Тогда будет понятно, на какие слова рассказа опирается наш вывод.</div>',
      tradition='<p>Прочитайте евангельское повествование об отречении Петра (Лк. 22:54–62). Оно даёт исходный контекст истории, которую пересказывает Иван. Сравните, какие обстоятельства названы в Евангелии и на чём сосредоточен рассказ студента.</p>\n        <p>В христианском прочтении можно говорить о болезненном узнавании собственной слабости и о возможности покаяния. Но слёзы конкретного персонажа художественного текста ещё не позволяют безоговорочно судить обо всей его внутренней жизни.</p>\n        <p>Сначала прочитаем евангельский эпизод, затем вернёмся к Чехову. Почему Иван вспоминает его именно в этот вечер? Что меняется после разговора с женщинами?</p>',
      bridge='Как написать о надежде в финале, не объявляя все вопросы рассказа окончательно решёнными? Попробуйте использовать слова «для героя», «в этот момент», «позволяет увидеть».',
      quiz_question='Какая формулировка точнее учитывает устройство рассказа?',
      choices=[
        ('Все слушательницы прямо заявляют, что разделяют философский вывод Ивана.',False,'Текст показывает реакции женщин, но не содержит такого общего заявления. Не заменяйте наблюдение догадкой.'),
        ('Встреча становится поворотным моментом в восприятии Ивана Великопольского.',True,'Эту мысль можно обосновать сопоставлением начала, встречи и финала — то есть анализом композиции.'),
        ('Слова «ему казалось» делают переживание героя несущественным для рассказа.',False,'Они помогают определить, чьё восприятие передано. Это не отменяет роли переживания в художественном целом.')],
      prompts=[
        ('Учебный абзац','В 100–150 словах объясните, как встреча со слушательницами меняет восприятие Ивана. Сопоставьте начало и конец рассказа.'),
        ('Фрагмент итогового сочинения','Подготовьте тезис и литературный аргумент к теме «Почему прошлое продолжает волновать человека?». Отделите собственное обобщение от переживания героя.'),
        ('Анализ для ЕГЭ по литературе','Какую роль играет композиция в раскрытии внутреннего состояния героя рассказа «Студент»? Постройте учебный ответ на сопоставлении начала, поворотного эпизода и финала.')],
      checks=['Я указал, кому принадлежит чувство или вывод.','Я связал начало и финал через конкретное событие.','Термин «композиция» помогает моему объяснению.','Я различаю евангельский первоисточник и рассказ Чехова.'],
      hint='Сначала назовите перемену в восприятии героя. Затем покажите, какой эпизод её вызывает, и объясните, почему важны реакции слушательниц. В заключении вернитесь к вопросу о композиции или памяти — в зависимости от выбранного задания.',
      teacher='Дайте ученикам три начала фразы: «В тексте сообщается…», «Иван думает…», «Можно предположить…». Попросите описать один эпизод всеми тремя способами и обсудить, как меняется степень уверенности. Личные признания в таком разговоре необязательны.',
      sources=[(CHEKHOV,'А. П. Чехов. «Студент». Полный текст'),(LUKE_22,'Евангелие от Луки, 22:54–62. Отречение Петра')])
]

for d, stage, era, circle, form in zip(LESSONS,
        ['8–11 классы','5–8 классы','9–11 классы'],
        ['xix1','entry','xix2'],
        ['Основа','Основа','Дополнительное чтение'],
        ['Сопоставление эпизодов','Медленное чтение','Разбор композиции']):
    d.update(stage=stage,era=era,circle=circle,form=form)
LESSONS.extend(EXTRA)
revise_workshops(LESSONS)
for i,d in enumerate(LESSONS,1):
    d['number']=f'{i:02d}'
BY_SLUG={d['slug']:d for d in LESSONS}
FEATURED=[BY_SLUG[s] for s in ['matrenin-dvor-neuznannaya','uvidet-drugogo','smotritel-vozvrashchenie','tuchi-rodina-i-razluka','vorobey-sila-zaboty','chudesnyy-doktor-pomoshch','signal-prekratit-zlo','posle-bala-uvidet-nasilie']]

LOGO = '<svg aria-hidden="true" viewBox="0 0 64 64"><path d="M9 36C9 15 32 15 40 30S57 49 56 28M8 36C18 53 39 44 39 27S23 16 24 34 47 53 55 29" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"/></svg>'

CATALOGUE_METADATA = catalogue_metadata(catalogue_records(LESSONS))

def page(path, title, description, body, active='', structured=None):
    body = direct_quote_links(body) + reading_links(path)
    name, description = page_metadata(path, title, description, CATALOGUE_METADATA)
    canonical = ORIGIN + path
    website_id = ORIGIN + '/#website'
    verification_tags = ''
    if path == '/':
        verification_tags = ''.join(
            f'<meta name="{esc(engine, quote=True)}" content="{esc(value, quote=True)}">\n'
            for engine, value in SEARCH_VERIFICATION.get(ORIGIN, {}).items()
        )
        schema = {
            '@context': 'https://schema.org', '@type': 'WebSite', '@id': website_id,
            'name': TITLE, 'url': canonical, 'description': description, 'inLanguage': 'ru',
        }
    else:
        schema = {
            '@context': 'https://schema.org', '@type': 'WebPage',
            'name': name, 'url': canonical, 'description': description, 'inLanguage': 'ru',
            'isPartOf': {'@id': website_id},
        }
        if not structured and path.startswith(('/shkola/', '/k-sochineniyu/', '/trenazhery/', '/praktika-chteniya/', '/iskusstvo/', '/muzyka/', '/kurs/', '/uchebniki/')):
            structured = {'@type': 'LearningResource', 'name': title, 'inLanguage': 'ru',
                          'url': canonical, 'isAccessibleForFree': True}
            if path.startswith('/shkola/') and path.split('/')[2].isdigit():
                structured['educationalLevel'] = path.split('/')[2] + ' класс'
        if structured:
            schema['mainEntity'] = {key: value for key, value in structured.items() if key != '@context'}
            schema['mainEntity']['description'] = description
    enrich_schema(path, schema)
    preview = schema.get('mainEntity', {}).get('image')
    image_tag = f'<meta property="og:image" content="{esc(preview, quote=True)}">' if isinstance(preview, str) else ''
    schema_json = json.dumps(schema, ensure_ascii=False).replace('<', '\\u003c')
    extra_style = {"/": "home", "/katalog/": "book-index", HISTORY_PATH: "quote-history"}.get(path)
    page_style = f'<link rel="stylesheet" href="/assets/{extra_style}.css">' if extra_style else ''
    if path == '/katalog/':
        page_style += '<script defer src="/assets/reader-words.js"></script><script defer src="/assets/book-index.js"></script>'
    reader_data = (f'<link rel="alternate" type="application/json" href="{DATA_PATH}before-reading.json" '
                   'title="Карточки для первого чтения">' if path == SEARCH_PATH else '')
    lens_script = '<script defer src="/assets/reading-lens.js"></script>' if 'data-reading-lens-picker' in body else ''
    home_class = ' class="literary-home"' if path == '/' else ''
    main_focus = ' tabindex="-1"'
    if path.startswith('/trenazhery/'):
        active = 'practice'
    nav = ''.join(f'<a href="{href}"'+(' aria-current="page"' if key==active else '')+f'>{label}</a>' for key,href,label in [('catalogue','/katalog/','Каталог'),('school','/shkola/','1–11 классы'),('practice','/trenazhery/','Тренажёры'),('reading','/chtenie/','Что читать'),('workshop','/masterskaya/','Занятия'),('philosophy','/filosofiya/','Философия'),('art','/iskusstvo/','Искусство'),('music','/muzyka/','Музыка'),('exam','/k-sochineniyu/','К экзаменам'),('about','/o-proekte/','О проекте')])
    html=f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="connect-src 'self'; form-action 'none'; object-src 'none'; frame-src 'none'; base-uri 'none'"><meta name="referrer" content="no-referrer"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{esc(name)}</title>
<meta name="description" content="{esc(description,quote=True)}"><meta name="theme-color" content="#132b40"><link rel="canonical" href="{canonical}">
<meta property="og:title" content="{esc(name,quote=True)}"><meta property="og:description" content="{esc(description,quote=True)}"><meta property="og:type" content="{'website' if path=='/' else 'article'}"><meta property="og:url" content="{canonical}"><meta property="og:locale" content="ru_RU">
{image_tag}{verification_tags}<link rel="icon" type="image/png" href="/assets/favicon.png"><link rel="stylesheet" href="/assets/style.css">{page_style}{reader_data}{lens_script}<script defer src="/assets/app.js"></script><script type="application/ld+json">{schema_json}</script></head>
<body{home_class}><a class="skip" href="#main">Перейти к содержанию</a><header class="site-head"><div class="wrap head-inner"><a class="brand" href="/" aria-label="Узел тоски по миру — главная">{LOGO}<span>Узел тоски <br>по миру</span></a><button class="nav-toggle" type="button" aria-controls="site-nav" aria-expanded="false" hidden>Меню</button><nav id="site-nav" class="site-nav" aria-label="Главная навигация">{nav}</nav></div></header>
<main id="main"{main_focus}>{body}</main><footer class="footer"><div class="wrap footer-inner"><div><p><strong>Узел тоски по миру</strong> · Литературная мастерская</p><p>Литература, православная мысль и самостоятельное письмо.</p></div><div class="footer-links"><a href="/proverka/">Работа с учителем и контакты</a><a href="/konfidencialnost/">Конфиденциальность</a><a href="/konfidencialnost/#device">Записи на устройстве</a><a href="/proverka/#teachers">Учителям</a><a href="/o-proekte/#rights">Права и источники</a><a href="/o-proekte/#authors">Авторы</a><a href="/o-proekte/#principles">Принципы</a><a href="/tsitaty/">Проверенные цитаты</a><a href="/uchebniki/">Учебные линии</a><a href="/kurs/">Тематические маршруты</a><a href="/k-sochineniyu/materialy/">Материалы к экзаменам</a></div></div></footer></body></html>'''
    destination=OUT / path.strip('/') / 'index.html' if path!='/' else OUT / 'index.html'
    destination.parent.mkdir(parents=True,exist_ok=True)
    destination.write_text(deployment_links(open_sources_separately(html)),encoding='utf-8')

def lesson_row(d):
    return f'''<article class="lesson-row"><span class="lesson-number">{d['number']}</span><div><span class="author">{d['author']} · «{d['work']}»</span><h3><a href="/masterskaya/{d['slug']}/">{d['title']}</a></h3><p>{d['desc']}</p><p class="lesson-label">{d['stage']} · {d['circle']}</p></div><div class="lesson-side"><span>{d['form']}<br>{d['time']}</span><a href="/masterskaya/{d['slug']}/">Открыть занятие</a></div></article>'''

GRADES = load_grades()
ARTICLES = load_articles()
GRADE_LINKS = ''.join(f'<li><a href="/shkola/{n}/" aria-label="{n} класс">{n}</a></li>' for n in GRADES)
FEATURED_LINKS = ''.join(
    f'<li><a href="/masterskaya/{d["slug"]}/"><strong>«{esc(d["work"])}»</strong>'
    f'<span>{esc(d["author"])}</span></a></li>' for d in FEATURED
)

home = f'''<div class="wrap home-wrap">
{opening()}
{pathways(GRADE_LINKS)}
<div class="home-desk home-section">
  {home_articles(ARTICLES)}
  {caucasus_home()}
</div>
<div class="home-desk home-section">
  <section id="masterskaya" aria-labelledby="home-lessons-title">
    <h2 id="home-lessons-title">Дом, разлука, милосердие</h2>
    <p>Как герои переживают разлуку и замечают чужую беду? Выберите произведение для подробного занятия.</p>
    <ul class="home-works">{FEATURED_LINKS}</ul>
    <ul class="home-index-links">
      <li><a href="/masterskaya/">Все занятия</a></li>
      <li><a href="/kurs/">Карта чтения</a></li>
      <li><a href="/masterskaya/sonya-slovo-i-prisutstvie/">Достоевский. «Преступление и наказание». Почему Раскольников просит Соню прочитать о Лазаре?</a></li>
    </ul>
  </section>
  <section class="home-essays" aria-labelledby="home-essays-title">
    <h2 id="home-essays-title">Философская мастерская</h2>
    <p>Героя рассказа Платонова «Юшка» обижают и дети, и взрослые. Почему он уверен, что люди его любят?</p>
    <ul>
      <li><a href="/filosofiya/pochemu-dobro-pobedit-zlo/">Почему добро победит зло</a></li>
      <li><a href="/filosofiya/obrazovanie-i-dobrota/">Становится ли человек добрее, когда больше знает?</a></li>
      <li><a href="/filosofiya/dobro-i-zhestokost/">Как защищать добро и не привыкнуть к жестокости</a></li>
      <li><a href="/filosofiya/toska-po-miru/">Чего нам не хватает, когда мы тоскуем по миру</a></li>
    </ul>
    <a class="home-index-link" href="/filosofiya/">Все 13 философских статей</a>
  </section>
</div>
{exam_home()}
{about_workshop(HISTORY_PATH)}
</div>'''
page('/', TITLE, 'Литературная мастерская для 1–11 классов в диалоге с православной мыслью.', home)

for index,d in enumerate(LESSONS):
    school_topics = [
        (n, unit, reading_path(n, unit))
        for n, grade in GRADES.items()
        for unit in grade['units']
        if unit['lesson'] == d['slug']
    ]
    school_links = draft_links = ''
    if school_topics:
        topics = ''.join(
            f'<li><a href="{path}">{n} класс · {esc(unit["title"])}</a></li>'
            for n, unit, path in school_topics
        )
        school_links = f'<ul>{topics}</ul>'
        # The pupil can look up a saved answer without leaving an unfinished paragraph.
        answers = ' · '.join(
            f'<a href="{path}#draft" target="_blank" rel="noopener">{n} класс, тема {unit["id"][5:]}</a>'
            for n, unit, path in school_topics
        )
        draft_links = (
            '<p class="fine school-draft-links">Сохранили первый ответ в этом браузере? '
            f'Откройте школьную запись в новой вкладке. {answers}</p>'
        )
        for n, unit, _ in school_topics:
            draft_links += (
                f'<details data-school-copy="school-{n}-{unit["id"]}" hidden>'
                f'<summary>Взять мой ответ из урока · {n} класс, тема {unit["id"][5:]}</summary>'
                '<p>Можно посмотреть запись, сохранённую на этом устройстве, и перенести её в пустой черновик. Копия в уроке останется.</p>'
                '<button type="button" class="button secondary" data-preview-school>Посмотреть запись</button>'
                '<p role="status" data-copy-status></p><blockquote hidden data-copy-text style="white-space:pre-wrap;overflow-wrap:anywhere"></blockquote>'
                '<button type="button" class="button" hidden data-accept-school>Перенести в пустой черновик</button>'
                '</details>'
            )
    options=''.join(f'<option value="{i}" data-prompt="{esc(p,quote=True)}">{esc(t)}</option>' for i,(t,p) in enumerate(d['prompts']))
    choices=''.join(f'<label class="choice"><input type="radio" name="answer" value="{i}" data-correct="{str(ok).lower()}" data-explanation="{esc(exp,quote=True)}"><span>{esc(text)}</span></label>' for i,(text,ok,exp) in enumerate(d['choices']))
    checklist=''.join(f'<li><label><input type="checkbox"><span>{esc(c)}</span></label></li>' for c in d['checks'])
    writing_focus = {
        'miloserdie-i-sovest': 'Сопоставьте разговор о тулупе с разговором о службе. Чем Гринёв готов ответить на помощь и чего пообещать не может?',
        'chudesnyy-doktor-pomoshch': 'Выберите одно действие врача. Что благодаря ему Мерцалов теперь может сделать сам?',
        'yushka-nevidimoe-dobro': 'Что вы думали об отношении людей к Юшке до рассказа о девушке? Какую сцену хочется перечитать теперь?',
    }
    reading_question = lens_questions(writing_focus.get(d['slug'], d['questions'][0]), WORKSHOP_QUESTIONS[d['slug']])
    sources=''.join(f'<li>{link(url,esc(label))}</li>' for url,label in d['sources'])
    next_d=LESSONS[(index+1)%len(LESSONS)]
    sections=[('question','Вопрос'),('reading','Чтение'),('analysis','Разбор'),('tradition','Встреча с традицией'),('writing','Напишите'),('sources','Источники')]
    analysis = d['analysis'] + lesson_music(d['slug'])
    if d['slug'] == 'svyaz-vremen':
        analysis = ('<p data-before-draft hidden>Сначала <a href="#draft">запишите своё наблюдение</a>. '
                    'Здесь откроется комментарий мастерской.</p>'
                    '<details data-after-draft><summary>Открыть разбор после своей записи</summary>'
                    + analysis + '</details>')
    if d.get('reception'): sections.insert(3, ('reception', 'Разные прочтения'))
    if d.get('village'): sections.insert(3, ('village-perspective', 'Взгляд жителей аула'))
    nav=''.join(f'<a href="#{s}">{t}</a>' for s,t in sections)
    body=f'''<div class="wrap"><div class="breadcrumb"><a href="/">Главная</a><span>/</span><a href="/masterskaya/">Мастерская</a><span>/</span>{d['number']}</div><header class="page-title"><p class="eyebrow">Занятие {d['number']} · {d['author']} · «{d['work']}»</p><h1>{d['title']}</h1><p class="lead">{d['lead']}</p>{lens_picker()}{school_links}<div class="meta"><span>{d['time']} после чтения</span><span>{d['skill']}</span><span>{d['stage']}</span><span>{d['form']}</span></div></header>
<div class="reading-layout"><nav class="reading-nav" aria-label="Разделы занятия"><p class="eyebrow">В этом занятии</p>{nav}<p class="nav-note">Можно возвращаться к тексту на любом шаге. Сначала запишите свою мысль, затем открывайте подсказку.</p></nav><article class="article">
<p class="fine">{d['circle']}. Возрастной диапазон — ориентир для выбора сложности. Вариант письменного задания можно выбрать ниже.</p><section id="question"><span class="section-no">01 · Начните с вопроса</span><h2>{d['lead']}</h2><p>{d['start']}</p></section>
<section id="reading"><span class="section-no">02 · Прочитайте</span><h2>Сначала — сам текст</h2>{d['reading']}{lesson_artwork(d['slug'])}<div class="prompt-box"><h3>Вопросы к чтению</h3><ol class="questions">{''.join('<li>'+q+'</li>' for q in d['questions'])}</ol></div></section>
<section id="analysis"><span class="section-no">03 · Рассмотрите внимательнее</span><h2>От наблюдения к выводу</h2>{analysis}</section>
{d.get('village', '')}
{d.get('reception', '')}
<section id="tradition"><span class="section-no">04 · Встреча с традицией</span><h2>Христианский вопрос к тексту</h2><details><summary>Открыть сопоставление с традицией</summary>{d['tradition']}{additional_dialogue(d['slug'])}<div class="prompt-box"><h3>Для обсуждения</h3><p>{d['bridge']}</p></div></details></section>
<section id="writing"><span class="section-no">05 · Напишите</span><h2>Теперь — ваша мысль</h2><p>Выберите задачу и напишите свой ответ. Это учебное упражнение, не официальный экзаменационный вариант.</p><div class="practice" data-lesson="{d['slug']}"><label for="writing-mode">Над чем работаем</label><select id="writing-mode">{options}</select><p class="writing-prompt">{esc(d['prompts'][0][1])}</p>{reading_question}{draft_links}<label for="draft">Ваш черновик</label><textarea id="draft" maxlength="50000" placeholder="Сформулируйте мысль. Найдите ей подтверждение в тексте. Объясните, почему оно убедительно…" spellcheck="true" aria-describedby="draft-note"></textarea><div class="print-draft"></div><div class="draft-bar"><span class="word-count">Слов в черновике: 0</span><button type="button" class="button secondary" data-download disabled>Скачать черновик .txt</button><a class="button secondary" data-review-guide href="/proverka/" target="_blank" rel="noopener noreferrer">Как показать работу учителю</a><button class="button secondary" type="button" data-save-draft disabled>Сохранить в браузере</button><button class="button secondary" type="button" data-delete-draft disabled>Удалить сохранённый черновик</button></div><p class="fine" id="draft-note">Ссылка на инструкцию откроется отдельно. Текст ответа останется здесь. Перед передачей файла уберите личные сведения и проверьте, какие вопросы и ссылки в него вошли. Сохранённая копия доступна другим пользователям этого браузера. На общем устройстве удалите её и закройте страницу. <a href="/konfidencialnost/#device" target="_blank" rel="noopener noreferrer">Как сохранить и удалить черновик</a>. Счётчик слов ориентировочный.</p><p class="fine draft-status" role="status" aria-live="polite"></p></div>
<noscript><p class="noscript">Для скачивания черновика включите JavaScript. Тексты и вопросы доступны без него; письменное задание можно выполнить в тетради.</p></noscript>
<details><summary>Нужна опора для первого абзаца?</summary><p>{d['hint']}</p></details><details><summary>Самопроверка перед завершением</summary><ul class="checklist">{checklist}</ul><p>Прочитайте ответ вслух. В каком месте читателю может не хватить объяснения? Допишите его одним предложением.</p></details><details><summary>Учителю и родителям</summary><p>{d['teacher']}</p><p>После обсуждения попросите ученика переписать одно неточное предложение. Сравните две версии: стало ли яснее, на каком основании сделан вывод?</p></details></section>
{book_links('lesson-' + d['slug'])}
<section id="sources"><span class="section-no">06 · Источники</span><h2>Вернуться к первоисточникам</h2><ol class="sources">{sources}</ol><p class="fine">Цитаты отделены от учебного комментария. Сопоставления с христианской традицией — интерпретации мастерской, а не утверждения о прямом влиянии одного текста на другой.</p><p class="fine">Как применять навыки на экзамене: <a href="/k-sochineniyu/">шесть маршрутов творческой подготовки</a>.</p></section>
{caucasus_nav('uvidet-drugogo') if d['slug']=='uvidet-drugogo' else ''}
<div class="next-lesson"><a href="/masterskaya/">Все занятия</a><div><span>{'Следующее занятие' if index<len(LESSONS)-1 else 'Вернуться к первому занятию'}</span><a href="/masterskaya/{next_d['slug']}/">{next_d['title']}</a></div></div></article></div></div>'''
    page('/masterskaya/'+d['slug']+'/',d['title'],d['desc'],body,active='workshop',structured={'@context':'https://schema.org','@type':'LearningResource','name':d['title'],'description':d['desc'],'learningResourceType':'Литературная мастерская','inLanguage':'ru','isAccessibleForFree':True,'url':ORIGIN+'/masterskaya/'+d['slug']+'/'})


about=f'''<div class="wrap"><div class="breadcrumb"><a href="/">Главная</a><span>/</span>О проекте</div><header class="page-title"><p class="eyebrow">Литературная мастерская · отец и дочь</p><h1>О сайте и его авторах</h1><p class="lead">«Узел тоски по миру» — место для внимательного чтения и разговора о человеке: его выборе, совести, способности к состраданию и надежде.</p>
<div class="hero-actions"><a class="button" href="{LETTER}">Разрешение на публикацию цитат Святых Отцов (PDF)</a><a href="#razreshenie">Посмотреть письмо на странице</a></div></header><article class="prose">
<p>Здесь мы читаем русскую и зарубежную литературу, обращаемся к православной мысли и учимся писать о том, что нас волнует. Рядом с литературными занятиями есть философские статьи о добре, свободе и мире. Приходить можно со школьной задачей, с вопросом к знакомой книге или просто с желанием читать.</p>
<p>В названии есть желание связи: с миром, с другим человеком, с опытом тех, кто жил до нас. Литература даёт возможность задержаться у чужой жизни и не торопиться с окончательным суждением.</p>
<h2 id="authors">Кто создал «Узел тоски по миру»</h2>
<p>Сайт создан в соавторстве <strong>Натальи Михайловны Алябьевой</strong> и её отца, <strong>Михаила Васильевича Крашенинникова</strong>.</p>
<p>Наталья — преподаватель математики и создатель <a href="https://mathexam.space/">MathExam</a> с математическими тренажёрами. «Узел тоски по миру» — совместный с отцом проект: литературная мастерская, в которой посетитель может прочитать произведение, проверить своё толкование по тексту и написать собственный ответ.</p>
<p>Михаил Васильевич — физик-теоретик, кандидат физико-математических наук. В своё время он давал частные уроки физики. В зрелом возрасте увлёкся богословием. Из этого увлечения вырос замысел литературного кружка, который они с дочерью создали вместе. Здесь читают русскую классику и обращаются к святоотеческим текстам, когда речь заходит о совести, сострадании и свободе человека.</p>
<p>У Михаила Васильевича нет литературного или филологического образования. Мы оба считаем, что русский язык и литература принадлежат филологам не больше, чем физика — физикам, а математика — математикам. Когда мы по-разному понимаем поступок героя, каждый может открыть книгу и показать, какие слова привели его к такому прочтению.</p>
<p>Михаил Васильевич — автор-составитель трёх изданий русской классики, вышедших в издательстве «Перо» в 2025 году. В этих книгах он собрал святоотеческие комментарии к произведениям Льва Толстого, Михаила Булгакова и Фёдора Достоевского.</p>
<section aria-labelledby="razreshenie">
<h2 id="razreshenie">Разрешение на публикацию цитат Святых Отцов</h2>
<p>Митрополит Крутицкий и Коломенский Павел (Пономарёв), один из составителей «Сокровищницы духовной мудрости», дал <strong>Михаилу Васильевичу Крашенинникову</strong> разрешение публиковать цитаты из этого сборника.</p>
<p>Резолюцию митрополита передала канцелярия Коломенской епархии в письме № 285 от <time datetime="2025-03-31">31 марта 2025 года</time>.</p>
<figure style="margin:1.5rem 0">
<a href="{LETTER}"><img loading="lazy" width="1026" height="1450" style="width:min(100%,32rem);height:auto" src="{PREVIEW}" alt="Скан письма № 285 Михаилу Васильевичу Крашенинникову с резолюцией митрополита Павла. Открыть PDF"></a>
<figcaption><a href="{LETTER}">Открыть письмо целиком (PDF, 43 КБ)</a> · <a href="{HISTORY_PATH}#pismo">Прочитать резолюцию в тексте</a></figcaption>
</figure>
<p class="fine">Письмо адресовано М. В. Крашенинникову. В резолюции сборник назван кратко — «Сборник цитат св. отцов». Полное название «Сокровищница духовной мудрости. Антология святоотеческой мысли» приводит сам Михаил Васильевич в предисловии к «Бобку». В письме не указаны сайт, домен или условия перепечатки в интернете. У каждой цитаты в уроках есть ссылка на электронный источник, по которому мы сверяли текст.</p>
<p><a href="{HISTORY_PATH}">Как собирали цитаты Святых Отцов и как Михаил Васильевич получил разрешение</a></p>
</section>
<h2 id="books">Издания Михаила Васильевича</h2>
<p>Три опубликованные книги, с которыми можно познакомиться у издателя и в книжных каталогах:</p>
<ul>
<li><a href="https://pero-print.ru/catalog/m-v-krasheninnikov-lev-nikolaevich-tolstoy-smert-ivana-ilicha-s-kommentariyami-svyatyh-otcov">Лев Николаевич Толстой. Смерть Ивана Ильича. С комментариями святых Отцов. Повесть</a>. Перо, 2025. ISBN 978-5-00258-382-9. Карточка издательства.</li>
<li><a href="https://www.litres.ru/book/m-v-krasheninnikov/mihail-afanasevich-bulgakov-master-i-margarita-s-kommen-72004738/chitat-onlayn/">Михаил Афанасьевич Булгаков. Мастер и Маргарита. С комментариями святых Отцов</a>. Перо, 2025. ISBN 978-5-00258-456-7. Ознакомительный фрагмент на Литрес.</li>
<li><a href="https://pero-print.ru/sites/default/files/pdf/product/2025/978-5-00258-473-4.pdf?iframe=true">Фёдор Михайлович Достоевский. Бобок. С комментариями святых Отцов. Рассказ</a>. Перо, 2025. ISBN 978-5-00258-473-4. Фрагмент издательства, PDF.</li>
</ul>
<p>Этот круг чтения помогает понять интерес мастерской к встрече литературы и православной мысли. На сайте мы различаем слова писателя, духовный первоисточник и собственный комментарий; читатель может не соглашаться с предложенным толкованием.</p>
<p>Пользоваться материалами можно бесплатно. <a href="/proverka/">Как показать работу учителю</a> · <a href="/konfidencialnost/">Какие сведения сохраняются</a>.</p><p>У проекта есть и вполне практическая задача: помочь ученику постепенно научиться ясному, доказательному письменному рассуждению. Начинаем с короткого устного ответа в начальной школе. Постепенно переходим к собственному абзацу, сопоставлению произведений, разбору стихов и большой прозы. Курс состоит из мастерских, которые можно проходить самостоятельно, с учителем или в семейном чтении.</p>
<h2 id="rights">Права и источники</h2>
<p>Мы различаем авторский разбор, пересказ и цитату. Если вы готовите занятие, дайте ученикам ссылку на страницу с автором, контекстом и источником. Для обсуждения используйте только нужный фрагмент с указанием автора и источника. При перепубликации проверьте права на само произведение, перевод, иллюстрацию и запись по отдельности.</p>
<p>Приведённое выше <a href="#razreshenie">письмо</a> относится к Михаилу Васильевичу Крашенинникову и цитатам из «Сокровищницы духовной мудрости». Для остальных материалов действуют собственные условия использования. <a href="/tsitaty/">Как мы сверяем выписки</a>.</p>
<p>У репродукций указаны источники и сведения о правах. Кадры фильмов приведены для разбора конкретных экранных решений. Ссылки на музыкальные записи ведут к их публикаторам. Ссылка на стороннюю страницу сама по себе не даёт права копировать её содержимое.</p>
<p>Если заметили неточность или вы правообладатель и хотите обсудить публикацию, <a href="/proverka/#contact">сообщите нам</a>. Для сообщения об ошибке хватит ссылки на страницу, названия произведения и описания вопроса. Если вы направляете официальное заявление о нарушении авторских или смежных прав, <a href="/proverka/#claims">посмотрите требования к заявлению</a>.</p>
<h2 id="principles">На чём мы стоим</h2><div class="step-grid"><div><h3>Сначала первоисточник</h3><p>Полный текст важнее пересказа. Каждое занятие даёт ссылки на произведения и указывает, к каким эпизодам вернуться.</p></div><div><h3>Открытая перспектива</h3><p>Основа мастерской — православное понимание человека. Участие добровольное; знакомство с этой традицией может быть разным.</p></div><div><h3>Свобода ответа</h3><p>Можно задавать вопросы и не соглашаться с предложенной интерпретацией. В письменной работе важны основания вывода и точность речи.</p></div><div><h3>Точность толкования</h3><p>Мы различаем текст писателя, слова персонажа, святоотеческую мысль и собственное сопоставление. Сходство идей не доказывает прямого влияния.</p></div></div>
<h2>Откуда взяты духовные цитаты</h2><p><a href="#razreshenie">Разрешение митрополита Павла на публикацию цитат из сборника</a></p><p>В философских статьях мы обращаемся к <a href="/tsitaty/#anthology">«Сокровищнице духовной мудрости»</a>. В занятиях и разборах используем также <a href="/tsitaty/#collection-count">подборку biblioteka3.ru</a>. Слова сверяем дословно, сохраняем подпись источника, отмечаем сокращения. Наши пояснения отделяем от цитируемого текста. <a href="/tsitaty/">Проверенные цитаты и правила работы с ними</a>.</p>
<h2>Как пройти занятие</h2><ol><li>Прочитайте произведение или указанные главы.</li><li>Ответьте на вопросы, отмечая доказательства в тексте.</li><li>Рассмотрите предложенный разбор и христианский контекст.</li><li>Сформулируйте собственное рассуждение и проверьте его по тексту.</li><li>Напишите свой ответ и отредактируйте хотя бы одно предложение.</li></ol><p>Подсказку лучше открывать после первой самостоятельной попытки. Готовый ответ может выглядеть менее гладким, чем образец из интернета, и при этом быть гораздо полезнее для вашего обучения.</p>
<h2>Как расширяется мастерская</h2><p><a href="/filosofiya/">Философская мастерская</a> объединяет самостоятельные статьи о добре, надежде, свободе и мире. Христианское прочтение отделено от научных утверждений и условных моделей. Каждая статья предлагает искусство, слушание и переход к собственному сочинению.</p><p><a href="/shkola/">Курс по классам</a> охватывает тематические блоки чтения и литературы 1–11 классов. Краткие карточки связаны с подробными занятиями, искусством и <a href="/k-sochineniyu/">творческой подготовкой к экзаменам</a>. Отдельно сохранены <a href="/kurs/">тематические маршруты</a>. Православный способ чтения подробнее описан в <a href="/chtenie-i-tradiciya/">редакционной статье</a>.</p><h2>Об источниках и авторстве</h2><p>Материалы мастерской подготовлены с помощью ИИ. Цитаты подписаны, а первоисточники перечислены в конце каждого занятия. Учебные разборы представляют интерпретацию проекта и могут уточняться.</p><p>Это самостоятельный образовательный проект: он не представляет ФИПИ или церковную организацию. Христианский контекст служит осмысленному чтению и не заменяет изучения произведения.</p>
<h2>Живопись и книжная иллюстрация</h2><p>Визуальный ряд мастерской составляют произведения художников. У каждой репродукции указаны автор, название, дата и источник со сведениями об использовании. Картина для сопоставления отмечена отдельно от непосредственной иллюстрации к книге.</p><p>Мы сохраняем композицию оригинала. Изображения помогают почувствовать настроение текста; в подписях объясняем, почему они оказались рядом.</p>
<h2>Светская и церковная музыка</h2><p><a href="/muzyka/">Музыкальные маршруты</a> дополняют чтение. Указываем композитора или певческую традицию, исполнителей и страницу записи. Для церковного пения поясняем богослужебный контекст. Музыка — иллюстрация к чтению. Её можно послушать по желанию.</p>
<h2>О ваших записях</h2><p><a href="/proverka/#privacy">Как сохранить черновик и кому доступна работа</a></p><p>В занятиях черновик можно скачать текстовым файлом или сохранить кнопкой «Сохранить в браузере». После правок сохраните его снова. В пошаговом чтении заметка и выбранный шаг сохраняются в браузере автоматически; их можно удалить в самой мастерской.</p><p>При локальном сохранении сайт не публикует и не отправляет текст учителю. На общем устройстве они доступны другим пользователям того же браузера: закончив работу, удалите сохранённую копию и закройте страницу. Очистка данных браузера может удалить записи, поэтому важный текст лучше скачать. Проверку по почте сейчас не проводим. <a href="/konfidencialnost/#device">Как удалить свои записи</a>.</p><div class="prompt-box"><h3>Начните с одного вопроса</h3><p>Можно ли принять помощь и остаться верным своим убеждениям? Попробуем разобраться вместе с Гринёвым.</p><a class="button" href="/masterskaya/miloserdie-i-sovest/">Открыть первое занятие</a></div></article></div>'''
page('/o-proekte/','О сайте и его авторах','«Узел тоски по миру»: литературная мастерская Натальи Алябьевой и Михаила Крашенинникова, издания автора-составителя и принципы чтения.',about,active='about')

publish_sections(page, LESSONS, lesson_row, link)
publish_quotes(page)
publish_music(page)
publish_art(page)
publish_textbooks(page)
school_paths = publish_school(page, LESSONS, ART_LIBRARY)
register_books(LESSONS, GRADES, ESSAYS + CATALOGUE_ESSAYS + INDEPENDENT_ESSAYS)
exam_paths = publish_exams(page)
essay_output = OUT / ESSAY_WORKSHOP.strip('/')
(essay_output / 'domashniy-trenazher.html').write_bytes((ROOT / 'essay_workshop/domashniy-trenazher.html').read_bytes())
(essay_output / 'pamyatka-2026-27.pdf').write_bytes((ROOT / 'essay_workshop/pamyatka-2026-27.pdf').read_bytes())
build_personal_package(essay_output / 'trenazher-gigachat.zip', essay_workshop_body(personal=True))
family_workshop = standalone_workshop(essay_workshop_body(personal=True).replace(
    'id="essay-workshop"', 'id="essay-workshop" data-bundled-review="essay-check.html"', 1))
(essay_output / 'masterskaya.html').write_bytes(family_workshop)
build_review_package(essay_output, practice_page=family_workshop)
philosophy_paths = publish_philosophy(page)
reading_paths = publish_reading_pages(page, LESSONS, ART_LIBRARY)
reading_list_paths = publish_reading_lists(page)
extra_reading_paths = publish_extra_reading(page)
article_paths = publish_articles(page, ARTICLES)

paths=['/','/o-proekte/','/k-sochineniyu/','/masterskaya/','/kurs/','/chtenie-i-tradiciya/','/tsitaty/','/muzyka/']+['/masterskaya/'+d['slug']+'/' for d in LESSONS]+school_paths+exam_paths+philosophy_paths+reading_paths+reading_list_paths+extra_reading_paths+['/iskusstvo/','/uchebniki/']
paths.append(publish_catalogue(page, LESSONS))
paths.append(publish_review(page))
from reader_privacy import publish_privacy
paths.append(publish_privacy(page))
paths.append(publish_quote_history(page))
paths.extend(article_paths)
paths.extend(publish_reading_pairs(page))
paths.append(publish_practice_index(page))
paths.append(publish_pair_practice(page))
paths.append(publish_retelling(page))
paths.append(publish_reader_catalogue(page, OUT, LESSONS))
paths.append(publish_reading_practice(page, OUT))
write_sitemap(OUT/'sitemap.xml', paths, sitemap_dates(ARTICLES, HISTORY_PATH))
(OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+ORIGIN+'/sitemap.xml\n',encoding='utf-8')
write_domain_file(OUT)
(OUT/'.nojekyll').write_text('', encoding='utf-8')
(OUT/'_headers').write_text('/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: no-referrer\n  X-Frame-Options: SAMEORIGIN\n',encoding='utf-8')
print(f'Built {len(paths)} pages for {SITE_URL}/.')
