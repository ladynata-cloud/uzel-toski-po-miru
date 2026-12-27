"""Original articles about individual literary works."""
from datetime import date
from html import escape
import json
from pathlib import Path
from quote_sources import quote_block
from site_config import SITE_URL
from publication_seo import revision_note


ARTICLES_PATH = '/stati/'
ARTICLE_DATA = Path(__file__).with_name('article_data')


def load_articles():
    articles = []
    for file in ARTICLE_DATA.glob('*.json'):
        article = json.loads(file.read_text(encoding='utf-8'))
        article['path'] = ARTICLES_PATH + file.stem + '/'
        article['date'] = date.fromisoformat(article['date'])
        articles.append(article)
    return sorted(articles, key=lambda article: (article['date'], article['path']), reverse=True)


def article_link(item):
    return f'<a href="{escape(item["url"], quote=True)}">{escape(item["title"])}</a>'


def links(items):
    entries = ''.join(f'<li>{article_link(item)}</li>' for item in items)
    return f'<ul>{entries}</ul>'


def home_articles(articles):
    latest = ''
    if articles:
        article = articles[0]
        published = article['date']
        latest = (
            '<article class="home-latest">'
            f'<time datetime="{published.isoformat()}">{published:%d.%m.%Y}</time>'
            f'<h3><a href="{article["path"]}">{escape(article["title"])}</a></h3>'
            f'<p>{escape(article["lead"])}</p></article>'
        )
    entries = [{'title': article['title'], 'url': article['path']} for article in articles[1:3]]
    return (
        '<section class="home-journal" id="novye-stati"><h2>Новые разборы</h2>'
        f'{latest}{links(entries) if entries else ""}'
        f'<a class="home-index-link" href="{ARTICLES_PATH}">Все статьи о литературе</a></section>'
    )


def publish_articles(page, articles):
    cards = ''.join(
        f'<section class="reading-list-entry"><h2><a href="{article["path"]}">'
        f'{escape(article["title"])}</a></h2><p>{escape(article["description"])}</p></section>'
        for article in articles
    )
    page(
        ARTICLES_PATH, 'Статьи о литературе',
        'Разборы русской литературы с опорой на текст и заданиями для самостоятельного чтения.',
        '<div class="wrap"><header class="page-title"><h1>Статьи о литературе</h1>'
        '<p class="lead">В каждой статье разбираем один вопрос к произведению и предлагаем '
        'задание для самостоятельного ответа.</p></header>'
        f'<div class="prose">{cards}<p><a href="/filosofiya/">Философская мастерская</a></p></div></div>',
        active='reading',
    )
    for article in articles:
        parts = []
        for section in article['sections']:
            paragraphs = ''.join(f'<p>{escape(text)}</p>' for text in section['paragraphs'])
            parts.append(f'<section><h2>{escape(section["heading"])}</h2>{paragraphs}</section>')
        if article.get('spiritual'):
            reflection = article['spiritual']
            parts.append(
                '<section><h2>Встреча с духовной мыслью</h2>'
                + quote_block(reflection['quote'])
                + '<p><strong>Комментарий мастерской.</strong> '
                + escape(reflection['comment']) + '</p></section>'
            )
        published = article['date']
        school_topic = article.get('school_topic')
        school_link = f'<p>{article_link(school_topic)}</p>' if school_topic else ''
        body = (
            f'<div class="wrap"><div class="breadcrumb"><a href="/">Главная</a><span>/</span>'
            f'<a href="{ARTICLES_PATH}">Статьи о литературе</a></div>'
            f'<header class="page-title"><time class="fine" datetime="{published.isoformat()}">'
            f'{published:%d.%m.%Y}</time><h1>{escape(article["title"])}</h1>'
            f'<p class="lead">{escape(article["lead"])}</p>{school_link}</header>'
            f'<article class="prose">{"".join(parts)}'
            f'<section><h2>Самостоятельная работа</h2><p>{escape(article["task"])}</p></section>'
            f'<section><h2>Первичный текст</h2>{links(article["sources"])}</section>'
            f'<section><h2>Продолжить чтение</h2>{links(article["related"])}</section>'
            f'<p class="fine">{revision_note(article["path"])}Разбор подготовлен литературной мастерской с помощью ИИ.</p>'
            '</article></div>'
        )
        page(
            article['path'], article['title'], article['description'], body, active='reading',
            structured={
                '@type': 'Article',
                'headline': article['title'],
                'datePublished': published.isoformat(),
                'url': SITE_URL + article['path'],
                'mainEntityOfPage': SITE_URL + article['path'],
                'inLanguage': 'ru',
                'isAccessibleForFree': True,
            },
        )
    return [ARTICLES_PATH, *(article['path'] for article in articles)]
