"""Regression tests for the school cards after running build.py."""
from html import escape, unescape
from pathlib import Path
import re
import unittest

from school_data import load_grades
from school_prompts import HINTS
from school_questions import LITERARY


SITE = Path(__file__).resolve().parents[1] / 'dist' / 'shkola'


class SchoolFirstResponse(unittest.TestCase):
    def test_every_topic_starts_with_a_question_before_interpretation(self):
        unique_hints = set()
        draft_keys = set()
        for grade, course in load_grades().items():
            grade_page = (SITE / str(grade) / 'index.html').read_text(encoding='utf-8')
            self.assertIn(f'/katalog/?grade={grade}&kind=school', unescape(grade_page))
            self.assertEqual(len(course['units']), len(HINTS[grade]))
            for unit in course['units']:
                key = unit['id']
                with self.subTest(grade=grade, unit=key):
                    card = grade_page.split(f'class="school-unit" id="{key}">', 1)[1].split('</section>', 1)[0]
                    detail = (SITE / str(grade) / key / 'index.html').read_text(encoding='utf-8')
                    prompt = escape(LITERARY.get((grade, int(key.split('-')[1])), unit['practice']))
                    analysis = escape(unit['analysis'])
                    self.assertLess(card.index(prompt), card.index('<details>'))
                    self.assertLess(card.index('<details>'), card.index(analysis))
                    self.assertLess(card.index(analysis), card.index('</details>'))
                    self.assertLess(detail.index(prompt), detail.index('<textarea'))
                    self.assertLess(detail.index('<textarea'), detail.index(analysis))
                    section = detail.split('<section id="analysis">', 1)[1].split('</section>', 1)[0]
                    self.assertLess(section.index('<details>'), section.index(analysis))
                    self.assertLess(section.index(analysis), section.index('</details>'))
                    self.assertIn('data-switch-question', detail)
                    self.assertIn('data-save-draft', detail)
                    self.assertIn('data-delete-draft', detail)
                    self.assertIn('data-download', detail)
                    self.assertIn('id="revision"', detail)
                    hint = HINTS[grade][int(key.split('-')[1])]
                    self.assertIn(escape(hint), detail)
                    self.assertNotIn(hint, unique_hints)
                    unique_hints.add(hint)
                    slug = re.search(r'data-lesson="(school-[^"]+)"', detail).group(1)
                    self.assertNotIn(slug, draft_keys)
                    draft_keys.add(slug)
        self.assertGreaterEqual(len(draft_keys), 187)

    def test_dina_has_two_questions_and_three_source_chapters(self):
        text = (SITE / '5/unit-09/index.html').read_text(encoding='utf-8')
        before = text.split('<section id="analysis">', 1)[0]
        self.assertIn('Какие два поступка показывают развитие доверия?', before)
        self.assertIn('милосердие Дины', before)
        self.assertIn('Вправе ли Жилин', before)
        self.assertIn('/text/1846/p.2/index.html', before)
        self.assertIn('/text/1846/p.3/index.html', before)
        self.assertIn('/text/1846/p.6/index.html', before)
        self.assertNotIn('Жилин мастерит для Дины куклу', before)
        self.assertIn('Жилин мастерит для Дины куклу', text)


if __name__ == '__main__':
    unittest.main()
