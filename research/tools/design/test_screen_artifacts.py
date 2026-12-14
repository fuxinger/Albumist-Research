import base64
import unittest
from screen_artifacts import parse


class Tests(unittest.TestCase):
    def marker(self, name, n, t, b):
        return b'PREVIEW_JPEG ' + name + b' ' + str(n).encode() + b'/' + str(t).encode() + b' ' + b + b'\n'

    def test_valid(self):
        envelope = b'\xff\xd8example\xff\xd9'
        b = base64.b64encode(envelope)
        rows, images, malformed = parse(self.marker(b'good', 2, 2, b[4:]) + self.marker(b'good', 1, 2, b[:4]))
        self.assertEqual(rows[0]['status'], 'envelope-ok')
        self.assertEqual(images['good'], envelope)
        self.assertEqual(malformed, 0)

    def test_missing(self):
        self.assertEqual(parse(self.marker(b'a', 1, 2, b'AAAA'))[0][0]['error'], 'missing chunks')

    def test_duplicates(self):
        self.assertEqual(parse(self.marker(b'a', 1, 1, b'AAAA') * 2)[0][0]['error'], 'ambiguous or invalid chunks')

    def test_bad_envelope(self):
        self.assertEqual(parse(self.marker(b'a', 1, 1, b'AAAA'))[0][0]['error'], 'invalid JPEG envelope')

    def test_bad_base64(self):
        self.assertEqual(parse(self.marker(b'a', 1, 1, b'A'))[0][0]['error'], 'invalid base64')

    def test_bad_marker(self):
        self.assertEqual(parse(b'PREVIEW_JPEG ../x 1/1 AAAA\n')[2], 1)

    def test_conflicting_total(self):
        self.assertEqual(parse(self.marker(b'a', 1, 2, b'AAAA') + self.marker(b'a', 2, 3, b'AAAA'))[0][0]['error'], 'ambiguous or invalid chunks')

    def test_empty(self):
        self.assertEqual(parse(b'no image'), ([], {}, 0))


if __name__ == '__main__':
    unittest.main()
