"""Long-form fiction tests. Optionally supply a local Missing Sundays export."""
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from fiction_audit import audit, local_quality, qualify_findings, repetitions, temporal_fit, validate_findings


class FictionTests(unittest.TestCase):
    def test_repetition_spans_and_motif_protection(self):
        shared = 'She put the wet coat down beside the ticket window'
        chapters = {'a': shared + '.', 'b': '\n\n' + shared.lower() + ' before dawn.'}
        result, = repetitions(chapters)
        self.assertEqual(result['line'], 3)
        self.assertEqual(result['quote'], chapters['b'][result['start']:result['end']])
        self.assertEqual(result['related']['chapter'], 'a')
        self.assertEqual(repetitions(chapters, [shared]), [])

    def test_continuity_and_editorial_evidence_contract(self):
        chapters = {'1': 'At noon she left her coat at the east quay.\nAt eleven she wore the coat at the west quay.'}
        close = chapters['1'].splitlines()[1]
        findings = [{'chapter': '1', 'severity': 'blocking', 'category': 'continuity',
                     'quote': close, 'issue': 'Check sequence, travel time and how the coat moved.'}]
        self.assertEqual(validate_findings(findings, chapters)[0]['line'], 2)
        self.assertEqual(validate_findings([{**findings[0], 'quote': 'The invented coat'}], chapters), [])
        self.assertEqual(audit(chapters, 'en')['semantic_review'], 'required')

    def test_fuzzy_times_and_genre_semantics(self):
        self.assertTrue(temporal_fit("It wasn't even ten yet", "She had until two o'clock. She could afford a few hours of sorting."))
        self.assertTrue(temporal_fit("Vor neun Uhr war sie da.", "Bis 13:00 hatte sie noch ein paar Stunden."))
        self.assertFalse(temporal_fit("At 9:50 a.m.", "She had until 10:00 a.m. She could afford a few hours."))
        self.assertFalse(temporal_fit("At noon", "She had until one o'clock. There were a few hours left."))

    def test_evidence_is_distinct_from_model_severity(self):
        stamp = 'The stamp read "DUPLICATE" in block letters.'
        data = {"chapter": "1", "severity": "blocking", "category": "continuity", "quote": stamp, "issue": "blocking"}
        findings = qualify_findings([data, {**data, "quote": "invented"}], {"1": stamp})
        for finding in findings:
            self.assertEqual(finding["severity"], "note")
            self.assertEqual(finding["status"], "unconfirmed")
            self.assertFalse(finding["confirmation_eligible"])
        self.assertNotIn("start", findings[1])

    def test_local_punctuation_and_undesired_echo_in_independent_text(self):
        body = ("Der Brief war unversiegelt., doch die Tinte auf dem Papier war noch feucht. "
                "Luis legte den Brief mit beiden Händen auf den Tisch. "
                "Luis legte später den Brief mit beiden Händen auf den Tisch.")
        findings, edits = local_quality(body)
        self.assertEqual([edit["after"] for edit in edits], [","])
        self.assertTrue(any(f["category"] == "repetition" and f["related_quote"] for f in findings))
        self.assertFalse(local_quality('Sie sagte: "Warte., und höre zu."')[1])

    @unittest.skipUnless(os.environ.get('MISSING_SUNDAYS_CHAPTER'), 'local source fixture unavailable')
    def test_missing_sundays_local_original(self):
        chapter = Path(os.environ['MISSING_SUNDAYS_CHAPTER']).read_text()
        report = audit({'1': chapter}, 'en')
        categories = {item['category'] for item in report['findings']}
        self.assertTrue({'repetition', 'naturalness', 'continuity'} <= categories)
        for finding in report['findings']:
            self.assertEqual(finding['quote'], chapter[finding['start']:finding['end']])


if __name__ == '__main__':
    unittest.main()
