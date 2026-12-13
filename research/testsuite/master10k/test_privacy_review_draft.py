import sqlite3
from contextlib import closing
import tempfile
import unittest
from pathlib import Path
from privacy_review_draft import DraftStore


class DraftTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / 'draft.sqlite'
        self.tokens = ('a' * 64, 'b' * 64)

    def store(self, principal='reviewer-a', key=b'k' * 32, receipt='c' * 64):
        return DraftStore(self.path, key, principal=principal, receipt=receipt, packet='d' * 64,
                          mapping='e' * 64, retained='f' * 64, tokens=self.tokens)

    def test_restart(self):
        s = self.store()
        self.assertEqual(s.load(), (0, {}))
        s.append(0, self.tokens[0], 'uncertain')
        s = self.store()
        self.assertEqual(s.load(), (1, {self.tokens[0]: 'uncertain'}))
        s.append(1, self.tokens[1], 'restricted')
        self.assertEqual(self.store().load()[0], 2)

    def test_stale_and_duplicate(self):
        a, b = self.store(), self.store()
        a.append(0, self.tokens[0], 'clear')
        with self.assertRaises(ValueError):
            b.append(0, self.tokens[1], 'restricted')
        with self.assertRaises(ValueError):
            b.append(1, self.tokens[0], 'restricted')
        self.assertEqual(a.load()[1], {self.tokens[0]: 'clear'})

    def test_scope(self):
        self.store().append(0, self.tokens[0], 'clear')
        self.assertEqual(self.store(principal='reviewer-b').load(), (0, {}))
        self.assertEqual(self.store(receipt='1' * 64).load(), (0, {}))

    def test_tamper(self):
        s = self.store()
        s.append(0, self.tokens[0], 'clear')
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute('UPDATE review_drafts SET payload=?', (b'{}',))
        with self.assertRaises(ValueError):
            s.load()

    def test_wrong_key(self):
        self.store().append(0, self.tokens[0], 'clear')
        with self.assertRaises(ValueError):
            self.store(key=b'x' * 32).load()

    def test_no_unknown_decision(self):
        s = self.store()
        for token, value in [('0' * 64, 'clear'), (self.tokens[0], 'admitted')]:
            with self.assertRaises(ValueError):
                s.append(0, token, value)
        self.assertEqual(s.load(), (0, {}))


if __name__ == '__main__':
    unittest.main()
