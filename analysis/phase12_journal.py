"""Single-writer, ordered request accounting for local execution rehearsals."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def _amount(value):
    if type(value) is not int or value < 0:
        raise ValueError("Expected nonnegative integer microdollars")
    return value


@contextmanager
def open_journal(path: Path, *, binding: str, cap: int, resume: bool):
    """Never truncate, silently repair, or recreate a lost journal on resume."""
    flags = os.O_RDWR | os.O_APPEND | os.O_NOFOLLOW
    if not resume:
        flags |= os.O_CREAT | os.O_EXCL
    with os.fdopen(os.open(path, flags, 0o600), "r+b", buffering=0) as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield Journal(stream, binding, cap, resume)


class Journal:
    """One outstanding reservation. A crash leaves that slot occupied until reconciled."""

    def __init__(self, stream, binding, cap, resume):
        self.stream = stream
        self.binding = binding
        self.cap = _amount(cap)
        self.spent = 0
        self.pending = None
        self.completed = {}
        self.overrun = False
        self.head = None
        header = {"kind": "start", "binding": binding, "cap": cap}
        if not resume:
            self._append(header)
            return
        for line in stream:
            entry = json.loads(line)
            if (encode(entry) != line or entry["previous"] != self.head
                    or set(entry) != {"previous", "utc", "event"}):
                raise ValueError("Broken journal chain or partial entry")
            event = entry["event"]
            if self.head is None:
                if encode(event) != encode(header):
                    raise ValueError("Run identity or spending cap changed")
            else:
                self._transition(event)
            self.head = hashlib.sha256(line).hexdigest()
        if self.head is None:
            raise ValueError("Empty journal")

    def _append(self, event):
        line = encode({"utc": datetime.now(timezone.utc).isoformat(), "previous": self.head, "event": event})
        if self.stream.write(line) != len(line):
            raise OSError("Incomplete journal write")
        os.fsync(self.stream.fileno())
        self.head = hashlib.sha256(line).hexdigest()

    def _transition(self, event):
        key = event["request_id"]
        if not isinstance(key, str) or not key:
            raise ValueError("Missing request identity")
        if event["kind"] == "reserve" and set(event) == {"kind", "request_id", "maximum"}:
            if key in self.completed or self.pending is not None:
                raise ValueError("Duplicate or outstanding request")
            if self.overrun or self.spent + _amount(event["maximum"]) > self.cap:
                raise ValueError("Insufficient remaining budget")
            self.pending = event
        elif event["kind"] == "settle" and set(event) == {"kind", "request_id", "actual", "receipt"}:
            if self.pending is None or self.pending["request_id"] != key:
                raise ValueError("No matching reservation")
            if not isinstance(event["receipt"], dict) or not event["receipt"].get("status"):
                raise ValueError("Missing outcome receipt")
            actual = _amount(event["actual"])
            self.spent += actual
            self.overrun = actual > self.pending["maximum"] or self.spent > self.cap
            self.completed[key] = event
            self.pending = None
        else:
            raise ValueError("Unknown accounting transition")

    def reserve(self, key, maximum):
        event = {"kind": "reserve", "request_id": key, "maximum": maximum}
        self._transition(event)
        self._append(event)

    def settle(self, key, actual, receipt):
        # Record failed and over-budget outcomes before stopping subsequent work.
        event = {"kind": "settle", "request_id": key, "actual": actual, "receipt": receipt}
        encode(event)
        self._transition(event)
        self._append(event)
        if self.overrun:
            raise ValueError("Actual charge exceeded its reservation")
