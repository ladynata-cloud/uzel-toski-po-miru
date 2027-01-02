"""Check both sides of the parchment in the published lesson and essay downloads."""
from pathlib import Path
import unittest
from zipfile import ZipFile

SITE = Path(__file__).resolve().parents[1] / 'dist'


class GoldBugTests(unittest.TestCase):
    def test_observation_before_explanation(self):
        article = (SITE / 'chtenie/razbory/senior-059/index.html').read_text(encoding='utf-8')
        pairs = (SITE / 'chtenie/sopostavleniya/index.html').read_text(encoding='utf-8')
        metel = (SITE / 'stati/pushkin-metel-rasskaz-burmina/index.html').read_text(encoding='utf-8')
        self.assertIn('на обороте свой набросок жука', article)
        self.assertIn('От тепла камина', article)
        self.assertIn('https://eapoe.org/works/tales/goldbgb.htm', article)
        self.assertIn('sopostavleniya/#metel-i-zhuk', article)
        for text in (metel, pairs):
            self.assertIn('Почему его друг никак не может', text)
            self.assertNotIn('рассматривают один рисунок', text)
        self.assertLess(pairs.index('нарисовал у жука усики'), pairs.index('на другой от тепла'))
        self.assertIn('на другой от тепла камина проступил череп', pairs)

    def test_reader_can_pause_before_the_explanation(self):
        article = (SITE / 'chtenie/razbory/senior-059/index.html').read_text(encoding='utf-8')
        before, after = article.split('<details class="reading-pause">')
        hidden, rest = after.split('</details>', 1)
        self.assertIn('Перечитайте сцену от передачи рисунка до вопроса об усиках', before)
        self.assertNotIn('пёс', before)
        self.assertIn('В комнату ворвался пёс', hidden)
        self.assertNotIn('От тепла камина', before)
        self.assertIn('От тепла камина', hidden)
        self.assertIn('При первом чтении пёс', hidden)
        self.assertIn('Собственный ответ', rest)
        self.assertNotIn('reading-pause', (SITE / 'chtenie/razbory/senior-060/index.html').read_text(encoding='utf-8'))

    def test_yushka_leaves_the_verdict_to_the_reader(self):
        article = (SITE / 'masterskaya/yushka-nevidimoe-dobro/index.html').read_text(encoding='utf-8')
        self.assertLess(article.index('Как горожане называют врача?'), article.index('id="analysis"'))
        self.assertIn('Найдите в рассказе доводы за и против', article)
        self.assertIn('Что они уже забыли?', article)

    def test_school_and_family_edition_use_same_episode(self):
        base = SITE / 'k-sochineniyu/itogovoe/pomoshchnik'
        with ZipFile(base / 'proverka-gigachat.zip') as archive:
            versions = [archive.read(name).decode('utf-8') for name in ('practice.html', 'essay-check.html')]
        versions.extend((base / name).read_text(encoding='utf-8') for name in ('index.html', 'proverka-sochineniya.html'))
        for version in versions:
            self.assertIn('На другой стороне от тепла камина проступил череп', version)
            self.assertIn('что друг шутит', version)
            self.assertNotIn('Рисунок принимают то за жука', version)
