"""A short route from the skill the pupil wants to practise to an actual writing field."""
from html import escape
from pathlib import Path

from exam_tracks import ESSAY_WORKSHOP
from reading_pairs import PAIRS, PAIR_PRACTICE_PATH
from reading_practice import PAGE_PATH as CLOSE_READING
from retelling import PATH as RETELLING, STORIES

PATH = '/trenazhery/'


def resume_link(url, key, param, items):
    # Link destinations and labels come from the published catalogue, never from stored text.
    options = ''.join(
        f'<a hidden data-record="{key}{slug}" href="{url}?{param}={slug}">{escape(label)}</a>'
        for slug, label in items
    )
    return f'<div class="training-resume" hidden>Продолжить · {options}</div>'


def publish_practice_index(page):
    resume_pairs = resume_link(PAIR_PRACTICE_PATH, 'uzel-pair-v1:', 'para',
                               ((p.anchor, p.question) for p in PAIRS))
    resume_text = resume_link(RETELLING, 'uzel-retelling-v1:', 'text',
                              ((s.slug, s.title) for s in STORIES))
    body = f"""
    <div class="wrap training">
      <header>
        <p class="eyebrow">Литературная мастерская</p>
        <h1>Тренажёры</h1>
      </header>
      <div class="training-list">
        <section>
          <p class="eyebrow">11 класс</p>
          <div>
            <h2><a href="{ESSAY_WORKSHOP}">Итоговое сочинение</a></h2>
            <p>Почему именно этот поступок героя подтверждает вашу мысль? Проверьте довод и напишите свой абзац.</p>
            <div class="training-resume" hidden><a href="{ESSAY_WORKSHOP}?start=resume" data-essay-resume>Продолжить работу над сочинением</a></div>
            <div class="practice-links">
              <a href="{ESSAY_WORKSHOP}?start=topic">Есть своя тема</a>
              <a href="{ESSAY_WORKSHOP}?start=empty">Начать с отрывка</a>
              <a href="{ESSAY_WORKSHOP}?start=paragraph">Разобрать абзац</a>
              <a href="{ESSAY_WORKSHOP}?start=essay">Проверить сочинение</a>
            </div>
          </div>
        </section>
        <section>
          <p class="eyebrow">Литература</p>
          <div>
            <h2><a href="{PAIR_PRACTICE_PATH}">Сопоставление двух произведений</a></h2>
            <p>Выберите одну из {len(PAIRS)} пар. Найдите по детали в каждой книге и объясните, как вторая меняет ваше чтение первой.</p>
            {resume_pairs}
            <div class="practice-links">
              <a href="{PAIR_PRACTICE_PATH}?para=chekhov">«Тоска» и «Студент»</a>
              <a href="{PAIR_PRACTICE_PATH}?para=metel-i-zhuk">«Метель» и «Золотой жук»</a>
            </div>
          </div>
        </section>
        <section>
          <p class="eyebrow">Русский язык</p>
          <div>
            <h2><a href="{RETELLING}">Сжатое изложение</a></h2>
            <p>Составьте план одного из четырёх рассказов. Закройте текст, перескажите его по памяти и сверьте, что потерялось при сокращении.</p>
            {resume_text}
            <div class="practice-links">
              <a href="{RETELLING}">Написать изложение</a>
              <a href="{RETELLING}?mode=oral">Пересказать устно</a>
            </div>
          </div>
        </section>
        <section>
          <p class="eyebrow">На пять минут</p>
          <div>
            <h2>Одна фраза</h2>
            <p>Как меняет смысл одно слово? Попробуйте прочесть строку с другой интонацией или отредактируйте предложение.</p>
            <div class="practice-links">
              <a href="{CLOSE_READING}">Читать по шагам</a>
              <a href="{ESSAY_WORKSHOP}#ot-temy-do-vyvoda">Уточнить фразу</a>
              <a href="{ESSAY_WORKSHOP}?start=thesis">Проверить тезис</a>
            </div>
          </div>
        </section>
      </div>
      <aside>
        <h2>Собрать письменный ответ по шагам</h2>
        <p>По русскому языку · <a href="/k-sochineniyu/oge-russkiy/#compose">ОГЭ 13.1–13.3</a> · <a href="/k-sochineniyu/ege-russkiy/#compose">ЕГЭ 27</a> · <a href="/k-sochineniyu/itogovoe/#compose">Аргумент для итогового сочинения</a></p>
        <p>По литературе · <a href="/k-sochineniyu/oge-literatura/#compose">ОГЭ 4 и 5</a> · <a href="/k-sochineniyu/ege-literatura/#compose">ЕГЭ 5, 10 и 11</a></p>
        <h2>Если заниматься без интернета</h2>
        <p>Скачайте <a href="{ESSAY_WORKSHOP}domashniy-trenazher.html" download>домашний тренажёр сочинения</a> и откройте файл в браузере. У него свой черновик. Для проверки через ГигаЧат нужен интернет.</p>
        <p>Браузер хранит записи на этом устройстве. На общем компьютере другие читатели могут их открыть. <a href="/proverka/#privacy">Как сохранить работу и кто её увидит</a></p>
        <p><a href="/k-sochineniyu/">Все шесть экзаменационных разделов</a> · <a href="/proverka/">Как показать работу учителю</a></p>
      </aside>
    </div>
    <style>
    .training {{ max-width:62rem; padding-block:clamp(1.35rem,4vw,3rem) 4rem; overflow-wrap:anywhere }}
    .training h1 {{ margin:0 0 .4em; font-size:clamp(2.7rem,6vw,4.7rem) }}
    .training .eyebrow {{ margin-bottom:.55rem }}
    .training-list {{ border-top:2px solid var(--ink) }}
    .training section {{ display:grid; grid-template-columns:clamp(10rem,17vw,13rem) 1fr; padding:clamp(1.15rem,3vw,2rem) 0; border-bottom:1px solid var(--line) }}
    .training section .eyebrow {{ margin-top:.55rem }}
    .training h2 {{ font-size:clamp(1.62rem,3vw,2.3rem); margin-bottom:.35em }}
    .training h2 a {{ text-decoration-color:var(--gold); text-decoration-thickness:1px }}
    .training section p {{ margin-bottom:.35rem; max-width:66ch }}
    .training .practice-links {{ margin:0; font-size:1rem; gap:0 1.15rem }}
    .training-resume:not([hidden]) {{ background:#e5eee7; padding:.65rem 1rem; margin:.75rem 0; color:#154b40 }}
    .training aside {{ margin:2rem 0; max-width:70ch; font-size:1rem }}
    @media(max-width:680px) {{
      .training section {{ display:block }}
      .training section .eyebrow {{ margin-top:0 }}
    }}
    </style>
    <script>{Path(__file__).with_suffix('.js').read_text(encoding='utf-8')}</script>"""
    page(PATH, 'Тренажёры по литературе и русскому языку',
         'Напишите аргумент для итогового сочинения, сравните два произведения, составьте план сжатого изложения или потренируйте устный пересказ.',
         body, active='practice')
    return PATH
