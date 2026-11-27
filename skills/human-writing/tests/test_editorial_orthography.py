import re
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from hw_text import editorial_orthography

class OrthographyTests(unittest.TestCase):
    def test_technical_words_are_preserved_with_correct_compound_hyphens(self):
        text = 'Ein aktivieren ist zwischen dem RHYTHM und LEAD Kanal möglich. Der Gain des Rhythm kanals bleibt gleich.'
        proposals = editorial_orthography(text, 'de')
        self.assertEqual([p['correction'] for p in proposals], ['Ein Aktivieren', 'RHYTHM- und LEAD-Kanal', 'Rhythm-Kanals'])
        for p in proposals:
            self.assertEqual(re.sub(r'[\s-]', '', p['quote']).casefold(), re.sub(r'[\s-]', '', p['correction']).casefold())
    def test_quotes_and_examples_remain_data(self):
        text = '„Ein aktivieren“ and `RHYTHM und LEAD Kanal`.\n```text\nHIGH Gain Eingang\n```\n[LEAD Kanal](https://example.org)'
        self.assertEqual(editorial_orthography(text, 'de'), [])
        self.assertEqual(editorial_orthography('Ein aktivieren ist möglich.', 'en'), [])
    def test_only_the_unambiguous_article_is_used_for_nominalization(self):
        self.assertEqual(editorial_orthography('Wir wollen einen aktivieren.', 'de'), [])

if __name__ == '__main__':unittest.main()
