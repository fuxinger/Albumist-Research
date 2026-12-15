import base64
import unittest
from screen_artifacts import parse, audit


class Tests(unittest.TestCase):
    def marker(self, name, n, t, b):
        return b'PREVIEW_JPEG ' + name + b' ' + str(n).encode() + b'/' + str(t).encode() + b' ' + b + b'\n'

    def image(self, name=b'a', payload=b'example'):
        return self.marker(name, 1, 1, base64.b64encode(b'\xff\xd8' + payload + b'\xff\xd9'))

    def test_valid(self):
        envelope = b'\xff\xd8example\xff\xd9'
        b = base64.b64encode(envelope)
        rows, images, malformed = parse(self.marker(b'good', 1, 2, b[:4]) + self.marker(b'good', 2, 2, b[4:]))
        self.assertEqual(rows[0]['status'], 'envelope-ok')
        self.assertEqual(images['good'], envelope)
        self.assertEqual(malformed, 0)

    def test_missing(self):
        self.assertEqual(parse(self.marker(b'a', 1, 2, b'AAAA'))[0][0]['error'], 'missing chunks')

    def test_duplicates(self):
        rows, images, _ = parse(self.image(payload=b'one') + self.image(payload=b'two'))
        self.assertEqual(set(images), {'a#1', 'a#2'})
        self.assertTrue(all(r['repeated_name'] for r in rows))
        self.assertEqual(audit(b'', rows)['repeated_names'], ['a'])
        self.assertNotEqual(rows[0]['sha256'], rows[1]['sha256'])

    def test_interleaved_same_name_rejected(self):
        rows, images, _ = parse(self.marker(b'a', 1, 2, b'AAAA') * 2 + self.marker(b'a', 2, 2, b'AAAA'))
        self.assertEqual(rows[0]['error'], 'ambiguous or invalid chunks')
        self.assertFalse(images)

    def test_interleaved_different_names(self):
        b = base64.b64encode(b'\xff\xd8example\xff\xd9')
        data = self.marker(b'a', 1, 2, b[:4]) + self.image(b'b') + self.marker(b'a', 2, 2, b[4:])
        self.assertEqual(set(parse(data)[1]), {'a', 'b'})

    def test_out_of_order_rejected(self):
        self.assertEqual(parse(self.marker(b'a', 2, 2, b'AAAA'))[0][0]['error'], 'ambiguous or invalid chunks')

    def test_bad_envelope(self):
        self.assertEqual(parse(self.marker(b'a', 1, 1, b'AAAA'))[0][0]['error'], 'invalid JPEG envelope')

    def test_bad_base64(self):
        self.assertEqual(parse(self.marker(b'a', 1, 1, b'A'))[0][0]['error'], 'invalid base64')

    def test_bad_marker(self):
        self.assertEqual(parse(b'PREVIEW_JPEG ../x 1/1 AAAA\n')[2], 1)

    def test_contaminated_marker(self):
        self.assertEqual(parse(self.image().rstrip() + b'Resolve Package Graph\n')[2], 1)

    def test_conflicting_total(self):
        self.assertEqual(parse(self.marker(b'a', 1, 2, b'AAAA') + self.marker(b'a', 2, 3, b'AAAA'))[0][0]['error'], 'ambiguous or invalid chunks')

    def test_empty(self):
        self.assertEqual(parse(b'no image'), ([], {}, 0))

    def test_coverage_alias_and_tree(self):
        data = b'SCREEN_OK hero de-light-375-xxxlarge\nSCREEN_TREE mosaic de-light-375: []\n' + self.image(b'screen-hero-de-light-375-xxxl') + self.image(b'screen-mosaic-de-light-375')
        a = audit(data, parse(data)[0])
        self.assertEqual(a['expected_from_log'], 2)
        self.assertFalse(a['missing'] or a['unusable'] or a['without_screen_evidence'])
        self.assertEqual(a['tree_only'], ['screen-mosaic-de-light-375'])

    def test_coverage_missing_and_rejected(self):
        data = b'SCREEN_OK a de-light-375\nSCREEN_OK b de-light-375\n' + self.marker(b'screen-b-de-light-375', 1, 2, b'AAAA')
        a = audit(data, parse(data)[0])
        self.assertEqual(a['missing'], ['screen-a-de-light-375'])
        self.assertEqual(a['unusable'], ['screen-a-de-light-375', 'screen-b-de-light-375'])

    def test_coverage_failure_and_skip_and_orphan(self):
        data = b'SCREEN_FAIL a de-light-375\nPREVIEW_SKIPPED screen-a-de-light-375\n' + self.image(b'screen-b-de-light-375')
        a = audit(data, parse(data)[0])
        self.assertEqual(a['failed_verdicts'], ['screen-a-de-light-375'])
        self.assertEqual(a['skipped'], ['screen-a-de-light-375'])
        self.assertEqual(a['without_screen_evidence'], ['screen-b-de-light-375'])

    def test_diagnostic_and_supplemental(self):
        data = b'SCREEN_TREE broken views en-light-375: []\n' + self.image(b'screen-mosaic-en-light-375-xxxl')
        a = audit(data, parse(data)[0])
        self.assertEqual(a['expected_from_log'], 0)
        self.assertEqual(a['supplemental_without_verdict'], ['screen-mosaic-en-light-375-xxxl'])
        self.assertFalse(a['without_screen_evidence'] or a['malformed_evidence_markers'])

    def test_repeated_verdict_needs_two_images(self):
        data = b'SCREEN_OK hero de-light-375\n' * 2 + self.image(b'screen-hero-de-light-375')
        self.assertEqual(audit(data, parse(data)[0])['verdict_count_mismatches'], ['screen-hero-de-light-375'])

    def test_malformed_evidence(self):
        self.assertEqual(audit(b'SCREEN_OK broken\nPREVIEW_SKIPPED ../a\n', [])['malformed_evidence_markers'], 2)


if __name__ == '__main__':
    unittest.main()
