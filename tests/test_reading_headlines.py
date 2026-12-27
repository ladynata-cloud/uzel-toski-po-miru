"""Check review metadata against the actual articles, not the raw book lists."""
import unittest
from html import escape

from catalogue_continued import CONTINUED_ESSAYS, PENDING
from extra_reading import (
    CATALOGUE_ESSAYS, ESSAYS, INDEPENDENT_ESSAYS, essay_path, publish_extra_reading,
)
from reading_headlines import HEADLINES, OPENINGS


class ReadingHeadlines(unittest.TestCase):
    def test_work_level_titles(self):
        published = {x['slug']: x for x in CATALOGUE_ESSAYS}
        missing = {x['slug'] for x in CONTINUED_ESSAYS
                   if '«' not in x['title'] and x['slug'] != 'senior-045'}
        self.assertEqual(missing, HEADLINES.keys())
        self.assertTrue(PENDING.keys().isdisjoint(published))
        for slug in HEADLINES:
            with self.subTest(slug=slug):
                row = published[slug]
                self.assertTrue(row['title'].startswith(f'«{row["work_title"]}»'))
                self.assertEqual(essay_path(row), f'/chtenie/razbory/{slug}/')
        for slug, work in [('middle-014', 'Мальчик и танк'), ('middle-008', 'Завтра была война'),
                           ('primary-051', 'Волшебник Изумрудного города'),
                           ('middle-084', 'Вот вам стакан воды')]:
            self.assertEqual(published[slug]['work_title'], work)

    def test_review_openings(self):
        rendered = {}

        def collect(path, title, description, body, **kw):
            self.assertNotIn(path, rendered)
            rendered[path] = (title, description, body, kw.get('structured'))

        publish_extra_reading(collect)
        reviews = CATALOGUE_ESSAYS + ESSAYS + INDEPENDENT_ESSAYS
        self.assertEqual(OPENINGS.keys(), {x['slug'] for x in reviews if not x.get('lead')})
        titles, intros = set(), set()
        for item in reviews:
            with self.subTest(slug=item['slug']):
                title, intro, body, data = rendered[essay_path(item)]
                self.assertIn(f'<h1>{escape(data["headline"])}</h1>', body)
                self.assertIn(f'<p class="lead">{escape(intro)}</p>', body)
                self.assertNotIn('Подробности текста, православное осмысление', body)
                self.assertNotIn('источнику пользователя', body)
                self.assertNotIn(item['task'], intro)
                self.assertIn(escape(item['task']), body)
                self.assertIn('data-reading-lens-picker', body)
                self.assertIn('data-reading-lens-only="orthodox"', body)
                self.assertIn('data-reading-lens-only="secular"', body)
                if item['slug'] in HEADLINES:
                    self.assertIn(item['work_title'], title)
                    self.assertIn(item['title'], title)
                self.assertNotIn(title.casefold(), titles)
                self.assertNotIn(intro.casefold(), intros)
                titles.add(title.casefold())
                intros.add(intro.casefold())
