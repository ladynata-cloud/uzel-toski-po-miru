"""A missing publisher URL must leave an attributed bibliography, never a fake link."""
from html.parser import HTMLParser
import unittest

from catalogue_continued import CONTINUED_ESSAYS
from extra_reading import essay_body
from reader_sources import source_links


class References(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.words = []

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.links.append(dict(attrs).get('href'))

    def handle_data(self, text):
        self.words.append(text)


class SourceRepairs(unittest.TestCase):
    def test_unavailable_edition_remains_citable_without_a_broken_link(self):
        entry = next(x for x in CONTINUED_ESSAYS if x['slug'] == 'primary-021')
        parsed = References()
        parsed.feed(essay_body(entry))
        text = ' '.join(parsed.words)
        self.assertIn('Ю. Варнакова', text)
        self.assertIn('978-5-222-38420-6', text)
        self.assertIn('14 страниц PDF', text)
        self.assertNotIn(None, parsed.links)
        self.assertFalse(any('None' in link or '9785222384206_t.pdf' in link for link in parsed.links))
        self.assertEqual(source_links(entry), [])

    def test_live_fragment_keeps_author_and_edition_in_the_reference(self):
        entry = next(x for x in CONTINUED_ESSAYS if x['slug'] == 'middle-074')
        parsed = References()
        parsed.feed(essay_body(entry))
        source = source_links(entry)[0]
        self.assertIn(source['url'], parsed.links)
        self.assertIn('978-5-907514-65-2', source['label'])
        self.assertIn('В брюхе у кита', source['label'])
        self.assertNotIn('read-online', source['url'])
