"""Local authenticated draft storage, not a final review or admission."""
import hashlib
import hmac
import json
import re
import sqlite3
from contextlib import closing

DECISIONS = ('clear', 'restricted', 'uncertain')
DOMAIN = b'albumist-review-draft-v1\x00'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode('ascii')


class DraftStore:
    """Host-owned private database and draft key. No reviewer-controlled paths.

    This authenticates drafts against accidental or database-only tampering;
    it does not protect against a privileged host or prove human identity.
    No draft is a completed independent review. Final importer is unchanged.
    """
    def __init__(self, path, key, *, principal, receipt, packet, mapping, retained, tokens):
        require(isinstance(key, bytes) and len(key) >= 32, 'draft key')
        require(isinstance(principal, str) and 0 < len(principal) <= 256, 'principal')
        require(all(isinstance(x, str) and re.fullmatch('[0-9a-f]{64}', x)
                    for x in (receipt, packet, mapping, retained)), 'scope pins')
        self.tokens = tuple(tokens)
        require(0 < len(self.tokens) <= 1280 and len(set(self.tokens)) == len(self.tokens)
                and all(isinstance(t, str) and re.fullmatch('[0-9a-f]{64}', t) for t in self.tokens), 'tokens')
        self.path, self.key = path, key
        self.scope = hashlib.sha256(canonical([principal, receipt, packet, mapping, retained, self.tokens])).hexdigest()
        with closing(sqlite3.connect(path)) as db, db:
            db.execute('CREATE TABLE IF NOT EXISTS review_drafts (scope TEXT PRIMARY KEY, rev INTEGER NOT NULL, payload BLOB NOT NULL, mac TEXT NOT NULL)')

    def _mac(self, rev, raw):
        return hmac.new(self.key, DOMAIN + canonical([self.scope, rev, hashlib.sha256(raw).hexdigest()]), hashlib.sha256).hexdigest()

    def _read(self, db):
        row = db.execute('SELECT rev,payload,mac FROM review_drafts WHERE scope=?', (self.scope,)).fetchone()
        if row is None:
            return 0, {}
        rev, raw, mac = row
        require(type(rev) is int and 0 < rev <= len(self.tokens) and isinstance(raw, bytes)
                and len(raw) <= 512 * 1024 and isinstance(mac, str)
                and hmac.compare_digest(mac, self._mac(rev, raw)), 'draft integrity')
        values = json.loads(raw)
        require(isinstance(values, dict) and len(values) == rev and set(values) <= set(self.tokens)
                and all(v in DECISIONS for v in values.values()) and canonical(values) == raw, 'draft scope')
        return rev, values

    def load(self):
        with closing(sqlite3.connect(self.path)) as db, db:
            return self._read(db)

    def append(self, expected_rev, token, decision):
        require(type(expected_rev) is int and token in self.tokens and decision in DECISIONS, 'draft decision')
        db = sqlite3.connect(self.path, isolation_level=None)
        try:
            db.execute('BEGIN IMMEDIATE')
            rev, values = self._read(db)
            require(rev == expected_rev and token not in values, 'stale or duplicate draft')
            values[token] = decision
            raw = canonical(values)
            db.execute('INSERT OR REPLACE INTO review_drafts VALUES (?,?,?,?)', (self.scope, rev + 1, raw, self._mac(rev + 1, raw)))
            db.commit()
            return rev + 1, values
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()
