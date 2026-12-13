"""Read-only local adapter for the existing OCI content-addressed corpus.

Layout verified in t02_corpus_admission_audit_v1.py:
archive-extract-v1/objects/<sha256[:2]>/<sha256>.
The trusted coordinator supplies the existing absolute local corpus root
and independently pinned retained-devval manifest. No network or export.
"""
import hashlib
import json
import os
import re
import stat

MAX_BYTES = 64 * 1024 * 1024
MAX_MANIFEST = 64 * 1024 * 1024


def require(ok, message):
    if not ok:
        raise ValueError(message)


def hex_id(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate manifest key")
        result[key] = value
    return result


class CorpusReader:
    """Trusted local callback for resolve_local_media; not a reviewer API."""

    def __init__(self, corpus_root, retained_raw, retained_pin):
        require(os.path.isabs(corpus_root), "absolute trusted root required")
        require(isinstance(retained_raw, bytes) and 0 < len(retained_raw) <= MAX_MANIFEST
                and hex_id(retained_pin)
                and hashlib.sha256(retained_raw).hexdigest() == retained_pin,
                "retained manifest pin")
        allowed = set()
        for line in retained_raw.splitlines():
            row = json.loads(line, object_pairs_hook=unique_object)
            require(isinstance(row, dict) and hex_id(row.get("sha256"))
                    and row.get("proposed_split") in ("dev", "validation")
                    and row.get("admitted") is False, "retained manifest scope")
            media = row["sha256"]
            require(media not in allowed, "duplicate retained media")
            allowed.add(media)
        require(0 < len(allowed) <= 21828, "retained manifest count")
        self._allowed = frozenset(allowed)
        self._root = os.fspath(corpus_root)

    def __call__(self, media):
        require(hex_id(media) and media in self._allowed, "media outside retained scope")
        # Fail closed on platforms without descriptor-relative no-follow opens.
        directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
        file_flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK
        fds = []
        try:
            fds.append(os.open(self._root, directory_flags))
            for component in ("archive-extract-v1", "objects", media[:2]):
                fds.append(os.open(component, directory_flags, dir_fd=fds[-1]))
            fds.append(os.open(media, file_flags, dir_fd=fds[-1]))
            fd = fds[-1]
            before = os.fstat(fd)
            require(stat.S_ISREG(before.st_mode) and 0 < before.st_size <= MAX_BYTES,
                    "invalid media file")
            chunks = []
            remaining = before.st_size + 1
            while remaining:
                chunk = os.read(fd, min(remaining, 1024 * 1024))
                if not chunk:
                    break
                chunks.append(chunk)
                remaining -= len(chunk)
            data = b"".join(chunks)
            after = os.fstat(fd)
            require(len(data) == before.st_size == after.st_size
                    and before.st_mtime_ns == after.st_mtime_ns
                    and before.st_ctime_ns == after.st_ctime_ns
                    and hashlib.sha256(data).hexdigest() == media,
                    "media integrity mismatch")
            return data
        except OSError:
            raise ValueError("local media unavailable") from None
        finally:
            for fd in reversed(fds):
                os.close(fd)
