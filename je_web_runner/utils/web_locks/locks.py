"""
Multi-tab Web Locks 競爭測試 harness。
Web Locks API serialises mutations across tabs/workers — if a feature
relies on it (cart edits, background sync, BroadcastChannel coordination)
a real bug is contention being mis-handled. This module:

* Instruments tabs to log every `lock.request(name, options, callback)`
  attempt with timing + acquired/aborted/timed_out outcome.
* Parses the harvested log into typed events.
* Asserts: no deadlock, expected serialisation order, ifAvailable
  failures actually returned null, steal succeeded only once.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any, Iterable

from je_web_runner.utils.exception.exceptions import WebRunnerException
from je_web_runner.utils.json.number_field import float_field


class WebLocksError(WebRunnerException):
    """Raised on malformed log or failed assertion."""


class LockOutcome(str, Enum):
    """What happened to one ``lock.request`` call."""
    ACQUIRED = "acquired"
    RELEASED = "released"
    ABORTED = "aborted"
    TIMED_OUT = "timed_out"
    UNAVAILABLE = "unavailable"  # ifAvailable failure


# ---------- instrumentation --------------------------------------------

INSTALL_LISTENER_SCRIPT = """
(function() {
  if (window.__wr_locks_installed__) return;
  window.__wr_locks_installed__ = true;
  window.__wr_locks__ = [];
  if (!('locks' in navigator)) return;
  const realRequest = navigator.locks.request.bind(navigator.locks);
  navigator.locks.request = function(name, optsOrCb, maybeCb) {
    let opts = {}, cb;
    if (typeof optsOrCb === 'function') { cb = optsOrCb; }
    else { opts = optsOrCb || {}; cb = maybeCb; }
    const requestId = String(Math.random()).slice(2, 10);
    const startTime = performance.now();
    window.__wr_locks__.push({
      id: requestId, name: name, outcome: 'requested',
      mode: opts.mode || 'exclusive', if_available: !!opts.ifAvailable,
      steal: !!opts.steal, time: startTime
    });
    return realRequest(name, opts, function(lock) {
      if (lock === null) {
        window.__wr_locks__.push({
          id: requestId, name: name, outcome: 'unavailable',
          time: performance.now() - startTime
        });
        return cb ? cb(null) : null;
      }
      window.__wr_locks__.push({
        id: requestId, name: name, outcome: 'acquired',
        time: performance.now() - startTime
      });
      const result = cb ? cb(lock) : null;
      Promise.resolve(result).finally(function() {
        window.__wr_locks__.push({
          id: requestId, name: name, outcome: 'released',
          time: performance.now() - startTime
        });
      });
      return result;
    });
  };
})();
""".strip()


HARVEST_LOG_SCRIPT = "return window.__wr_locks__ || [];"


# ---------- data --------------------------------------------------------

@dataclass
class LockEvent:
    """One recorded lock event."""

    id: str
    name: str
    outcome: LockOutcome
    mode: str = "exclusive"
    if_available: bool = False
    steal: bool = False
    time_ms: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        """Return the fields as a plain dict, with the ``outcome`` enum replaced by its string value."""
        return {**asdict(self), "outcome": self.outcome.value}


def parse_log(payload: Any) -> list[LockEvent]:
    """Convert the harvested log into typed events.

    A ``requested`` entry does not become an event; its ``mode``, ``if_available`` and ``steal`` are
    given to the later events of the same request id.
    """
    if not isinstance(payload, list):
        raise WebLocksError(
            f"payload must be list, got {type(payload).__name__}"
        )
    out: list[LockEvent] = []
    requested: dict[str, dict[str, Any]] = {}
    for raw in payload:
        if not isinstance(raw, dict):
            continue
        request_id = str(raw.get("id") or "")
        outcome_str = str(raw.get("outcome") or "")
        if outcome_str == "requested":
            # Not an event of its own: the matching acquired/unavailable event is what we count.
            # It is the only entry that carries the request's options, so keep them for those events.
            requested[request_id] = raw
            continue
        try:
            outcome = LockOutcome(outcome_str)
        except ValueError:
            continue
        options = {**requested.get(request_id, {}), **raw}
        out.append(LockEvent(
            id=request_id,
            name=str(raw.get("name") or ""),
            outcome=outcome,
            mode=str(options.get("mode") or "exclusive"),
            if_available=bool(options.get("if_available", False)),
            steal=bool(options.get("steal", False)),
            time_ms=float_field(raw, "time", WebLocksError),
        ))
    return out


# ---------- assertions --------------------------------------------------

def assert_no_deadlock(events: Iterable[LockEvent]) -> None:
    """Assert every acquired lock was released (no held-forever leaks)."""
    acquired: dict[str, LockEvent] = {}
    for event in events:
        if event.outcome == LockOutcome.ACQUIRED:
            acquired[event.id] = event
        elif event.outcome == LockOutcome.RELEASED:
            acquired.pop(event.id, None)
    if acquired:
        names = sorted({e.name for e in acquired.values()})
        raise WebLocksError(f"locks acquired but never released: {names}")


def assert_serialised(
    events: Iterable[LockEvent], *, name: str,
) -> None:
    """Assert holders of ``name`` did not overlap (exclusive serialisation)."""
    holders = 0
    for event in events:
        if event.name != name:
            continue
        if event.outcome == LockOutcome.ACQUIRED:
            holders += 1
            if holders > 1:
                raise WebLocksError(
                    f"lock {name!r} held by {holders} requesters simultaneously"
                )
        elif event.outcome == LockOutcome.RELEASED:
            holders = max(0, holders - 1)


def assert_if_available_unavailable(
    events: Iterable[LockEvent], *, name: str,
) -> LockEvent:
    """Assert at least one ifAvailable=true request for ``name`` returned null."""
    for event in events:
        if (
            event.name == name
            and event.if_available
            and event.outcome == LockOutcome.UNAVAILABLE
        ):
            return event
    raise WebLocksError(
        f"no ifAvailable request for {name!r} returned null"
    )


def assert_acquired_count(
    events: Iterable[LockEvent], *, name: str, expected: int,
) -> None:
    """Raise ``WebLocksError`` unless the lock ``name`` was acquired exactly ``expected`` times."""
    actual = sum(
        1 for e in events
        if e.name == name and e.outcome == LockOutcome.ACQUIRED
    )
    if actual != expected:
        raise WebLocksError(
            f"lock {name!r} acquired {actual} times, want {expected}"
        )
