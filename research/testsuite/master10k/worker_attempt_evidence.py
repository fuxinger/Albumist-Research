"""Prospective worker evidence contract; no dispatch, process control or approval."""
import hashlib
import json
import re
import unittest
from datetime import datetime

PIN = re.compile(r"[a-f0-9]{64}\Z")
GIT = re.compile(r"[a-f0-9]{40}\Z")
ID = re.compile(r"[a-z0-9][a-z0-9-]{0,63}\Z")
FIELDS = {"task", "attempt", "source_commit", "source_blob", "input_sha256", "config_sha256", "runtime_sha256"}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def match(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def stamp(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    need(dt.tzinfo is not None and dt.utcoffset() is not None, "timezone")
    return dt


def identity(spec):
    need(type(spec) is dict and set(spec) == FIELDS, "attempt fields")
    need(match(ID, spec["task"]) and match(PIN, spec["attempt"]), "task or attempt")
    need(all(match(GIT, spec[k]) for k in ("source_commit", "source_blob")), "source")
    need(all(match(PIN, spec[k]) for k in ("input_sha256", "config_sha256", "runtime_sha256")), "input/config/runtime")
    raw = json.dumps(spec, sort_keys=True, separators=(",", ":")).encode("ascii")
    return hashlib.sha256(b"albumist-worker-attempt-v1\x00" + raw).hexdigest()


def inspect(spec, launcher, terminal, observation, now):
    """Consume independently authenticated evidence, never establish its authenticity.

    A terminal document alone cannot release an execution lease. A trusted
    observer must confirm the exact worker's exit and absence of its active
    writer lease. All decisions remain advisory; the existing runner owns gates.
    """
    def result(state, reason):
        return dict(state=state, reason=reason, dispatch_authorized=False,
                    retry_authorized=False, scientific_admission=False)
    try:
        key = identity(spec)
        wall = stamp(now)
        if launcher.get("verified") is not True or launcher.get("identity") != key:
            return result("UNKNOWN", "launcher identity or verification")
        start = stamp(launcher["started_utc"])
        if start > wall:
            return result("UNKNOWN", "future launcher")
        if terminal is None:
            return result("NEEDS_RECONCILIATION", "terminal missing")
        if terminal.get("verified") is not True or terminal.get("identity") != key or not match(PIN, terminal.get("result_sha256")):
            return result("NEEDS_RECONCILIATION", "terminal pin or verification")
        end = stamp(terminal["finished_utc"])
        status = terminal.get("status")
        if not start <= end <= wall or status not in ("SUCCEEDED", "BLOCKED", "FAILED", "TIMED_OUT"):
            return result("NEEDS_RECONCILIATION", "terminal time or status")
        if observation.get("verified") is not True or observation.get("identity") != key:
            return result("TERMINAL_REPORTED", "independent exit observation missing")
        observed = stamp(observation["observed_utc"])
        if not end <= observed <= wall or (wall-observed).total_seconds() > 1200:
            return result("TERMINAL_REPORTED", "exit observation stale or inconsistent")
        if observation.get("process_exit_verified") is not True or observation.get("writer_lease_absent") is not True:
            return result("TERMINAL_REPORTED", "process or lease unresolved")
        return result("RECONCILED_" + status, "exact attempt and independent exit evidence")
    except (AttributeError, KeyError, TypeError, ValueError, OverflowError):
        return result("UNKNOWN", "invalid evidence")


class Controls(unittest.TestCase):
    def setUp(self):
        self.spec = dict(task="fixture", attempt="a"*64, source_commit="b"*40,
                         source_blob="c"*40, input_sha256="d"*64,
                         config_sha256="e"*64, runtime_sha256="f"*64)
        key = identity(self.spec)
        self.launcher = dict(verified=True, identity=key, started_utc="2026-01-01T10:00:00Z")
        self.terminal = dict(verified=True, identity=key, result_sha256="0"*64,
                             status="SUCCEEDED", finished_utc="2026-01-01T10:05:00Z")
        self.obs = dict(verified=True, identity=key, observed_utc="2026-01-01T10:06:00Z",
                        process_exit_verified=True, writer_lease_absent=True)
        self.now = "2026-01-01T10:07:00Z"

    def state(self):
        r = inspect(self.spec, self.launcher, self.terminal, self.obs, self.now)
        self.assertFalse(any(r[k] for k in ("dispatch_authorized", "retry_authorized", "scientific_admission")))
        return r["state"]

    def test_exact_attempt(self):
        self.assertEqual(self.state(), "RECONCILED_SUCCEEDED")

    def test_changed_input(self):
        self.spec["input_sha256"] = "1"*64
        self.assertEqual(self.state(), "UNKNOWN")

    def test_changed_attempt(self):
        self.spec["attempt"] = "2"*64
        self.assertEqual(self.state(), "UNKNOWN")

    def test_launcher_only(self):
        self.terminal = None
        self.assertEqual(self.state(), "NEEDS_RECONCILIATION")

    def test_wrong_terminal(self):
        self.terminal["identity"] = "3"*64
        self.assertEqual(self.state(), "NEEDS_RECONCILIATION")

    def test_unverified_terminal(self):
        self.terminal["verified"] = False
        self.assertEqual(self.state(), "NEEDS_RECONCILIATION")

    def test_active_lease(self):
        self.obs["writer_lease_absent"] = False
        self.assertEqual(self.state(), "TERMINAL_REPORTED")

    def test_exit_unknown(self):
        self.obs["process_exit_verified"] = False
        self.assertEqual(self.state(), "TERMINAL_REPORTED")

    def test_stale_exit(self):
        self.now = "2026-01-01T11:00:00Z"
        self.assertEqual(self.state(), "TERMINAL_REPORTED")

    def test_wrong_observer_attempt(self):
        self.obs["identity"] = "4"*64
        self.assertEqual(self.state(), "TERMINAL_REPORTED")

    def test_blocked_terminal_preserved(self):
        self.terminal["status"] = "BLOCKED"
        self.assertEqual(self.state(), "RECONCILED_BLOCKED")

    def test_future_terminal(self):
        self.terminal["finished_utc"] = "2026-01-01T12:00:00Z"
        self.assertEqual(self.state(), "NEEDS_RECONCILIATION")

    def test_no_result_digest(self):
        del self.terminal["result_sha256"]
        self.assertEqual(self.state(), "NEEDS_RECONCILIATION")


if __name__ == "__main__":
    unittest.main()
