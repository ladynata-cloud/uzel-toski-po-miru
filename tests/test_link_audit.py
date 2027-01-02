"""Exercise the emitted-link audit without contacting external services."""
from pathlib import Path
import tempfile
import unittest

from scripts.check_links import census, head_only


class LinkAuditTests(unittest.TestCase):
    def test_checks_all_html_resolves_anchors_and_omits_mailto(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[1]) as folder:
            root = Path(folder)
            (root / 'index.html').write_text('<a href="/lesson/#мысль">Go</a><a href="mailto:teacher@example.org">Mail</a><a href="https://library.example/text?a=1&amp;b=2#page">Source</a><script src="/app.js"></script>')
            (root / 'app.js').write_text('')
            (root / 'lesson').mkdir()
            (root / 'lesson' / 'index.html').write_text('<h1 id="мысль">Lesson</h1><a href="/katalog/#q=word">Catalogue</a>')
            (root / 'katalog').mkdir()
            (root / 'katalog' / 'index.html').write_text('<h1>Catalogue</h1>')
            (root / 'standalone.html').write_text('<a href="/missing">Broken</a><a href="/lesson/#absent">Broken anchor</a>')
            pages, external, count, errors = census(root, 'https://workshop.example')
            self.assertEqual(len(pages), 4)
            self.assertEqual(count, 5)
            self.assertEqual(set(external), {'https://library.example/text?a=1&b=2'})
            self.assertEqual([error['error'] for error in errors], ['missing target', 'missing fragment'])

    def test_recordings_never_receive_get_requests(self):
        for url, refs in [('https://library.example/music.mp3', ['/lesson/']),
                          ('https://www.culture.ru/live/movies/123/song', ['/lesson/']),
                          ('https://provider.example/page', ['/muzyka/']),
                          ('https://soundcloud.com/artist/song', ['/lesson/'])]:
            self.assertTrue(head_only(url, refs), url)
        self.assertFalse(head_only('https://library.example/text.pdf', ['/lesson/']))


if __name__ == '__main__':
    unittest.main()
