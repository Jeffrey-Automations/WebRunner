"""
DST (Daylight Saving Time) boundary test harness.

Catches the classic bugs that only surface on a "spring forward" /
"fall back" weekend:

* Job-scheduler firing twice on the same wall-clock minute.
* Job missed entirely because 02:30 didn't exist that day.
* Booking UI claims "1 hour from now" but the time-zone-aware target is
  actually 2 hours away.
* Cron expression assumed UTC but executed in local zone.

The module is pure-stdlib (``zoneinfo``) — no ``pytz`` dependency. Windows has no
time zone database of its own, so named zones need the ``tzdata`` package there.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Sequence

try:
    from zoneinfo import ZoneInfo
except ImportError as exc:  # pragma: no cover — Py3.9+ has zoneinfo
    raise ImportError(
        "dst_boundary_test requires Python 3.9+ for zoneinfo"
    ) from exc

from je_web_runner.utils.exception.exceptions import WebRunnerException


class DstBoundaryError(WebRunnerException):
    """Raised when DST boundary invariants are violated."""


class Transition(str, Enum):
    """The direction of a DST change: a gap in local time or a repeated hour."""
    SPRING_FORWARD = "spring_forward"   # gap — local time skips ahead
    FALL_BACK = "fall_back"             # overlap — local time repeats


@dataclass
class DstBoundary:
    """One DST change of a time zone: the UTC instant and the UTC offsets before and after it."""
    moment_utc: datetime
    transition: Transition
    offset_before: timedelta
    offset_after: timedelta
    tz_name: str = "UTC"

    @property
    def shift(self) -> timedelta:
        """How far the UTC offset moves at this boundary (``offset_after - offset_before``)."""
        return self.offset_after - self.offset_before


def _zone(tz_name: str) -> ZoneInfo:
    """The zone called ``tz_name``; ``DstBoundaryError`` when there is none."""
    try:
        return ZoneInfo(tz_name)
    except Exception as error:
        raise DstBoundaryError(
            f"unknown timezone: {tz_name!r} (on Windows, install tzdata)") from error


# Offsets are compared this far apart; no zone changes its offset twice within it.
_SCAN_STEP = timedelta(days=1)
# Not ZoneInfo("UTC"): that needs a time zone database, which Windows does not have without tzdata.
_UTC = timezone.utc


def _offset_at(tz: ZoneInfo, moment_utc: datetime) -> timedelta:
    return moment_utc.astimezone(tz).utcoffset() or timedelta(0)


def _change_between(tz: ZoneInfo, before: datetime, after: datetime) -> datetime:
    """The first second in ``(before, after]`` with the offset of ``after``, which ``before`` does not have."""
    new_offset = _offset_at(tz, after)
    while after - before > timedelta(seconds=1):
        middle = before + timedelta(seconds=(after - before) // timedelta(seconds=2))
        if _offset_at(tz, middle) == new_offset:
            after = middle
        else:
            before = middle
    return after


def find_boundaries(
    tz_name: str, start_year: int, end_year: int,
) -> list[DstBoundary]:
    """Every change of the UTC offset in ``[start_year, end_year]`` (local years), at its exact instant."""
    if not isinstance(tz_name, str) or not tz_name:
        raise DstBoundaryError("tz_name must be non-empty string")
    if start_year > end_year:
        raise DstBoundaryError("start_year must be <= end_year")
    if end_year - start_year > 10:
        raise DstBoundaryError("range too large (>10 years)")
    tz = _zone(tz_name)

    # The scan runs in UTC: a wall clock repeats an hour at a fall-back, which put the change an hour late.
    boundaries: list[DstBoundary] = []
    cursor = datetime(start_year, 1, 1, tzinfo=tz).astimezone(_UTC)
    end = datetime(end_year, 12, 31, 23, 59, 59, tzinfo=tz).astimezone(_UTC)
    offset = _offset_at(tz, cursor)
    while cursor < end:
        following = min(cursor + _SCAN_STEP, end)
        new_offset = _offset_at(tz, following)
        if new_offset != offset:
            boundaries.append(DstBoundary(
                moment_utc=_change_between(tz, cursor, following),
                transition=Transition.SPRING_FORWARD if new_offset > offset else Transition.FALL_BACK,
                offset_before=offset,
                offset_after=new_offset,
                tz_name=tz_name,
            ))
        cursor, offset = following, new_offset
    return boundaries


def is_nonexistent_local_time(
    tz_name: str, wall_clock: datetime,
) -> bool:
    """True if the given naive datetime falls in a spring-forward gap."""
    if wall_clock.tzinfo is not None:
        raise DstBoundaryError(
            "wall_clock must be a naive datetime (no tzinfo)"
        )
    tz = _zone(tz_name)
    localized = wall_clock.replace(tzinfo=tz)
    # round-trip through UTC; if naive minute disappears, the resulting
    # local time will differ from the input.
    round_tripped = localized.astimezone(_UTC).astimezone(tz)
    return round_tripped.replace(tzinfo=None) != wall_clock


def is_ambiguous_local_time(tz_name: str, wall_clock: datetime) -> bool:
    """True if the given naive datetime falls in a fall-back overlap.

    A time inside a spring-forward gap also has two candidate offsets, but it happens zero times,
    not twice: it is nonexistent, not ambiguous.
    """
    if wall_clock.tzinfo is not None:
        raise DstBoundaryError(
            "wall_clock must be a naive datetime (no tzinfo)"
        )
    tz = _zone(tz_name)
    earlier = wall_clock.replace(tzinfo=tz, fold=0)
    later = wall_clock.replace(tzinfo=tz, fold=1)
    if earlier.utcoffset() == later.utcoffset():
        return False
    return not is_nonexistent_local_time(tz_name, wall_clock)


@dataclass
class ScheduledFire:
    """One firing of a scheduled job: the UTC instant and the local wall-clock label it corresponds to."""
    moment_utc: datetime
    local_label: str


def expected_fires_around_boundary(
    boundary: DstBoundary, wall_clock_hour: int = 2, wall_clock_minute: int = 30,
) -> list[ScheduledFire]:
    """For a "daily 02:30 local" job, return what should fire on the day of ``boundary``.

    Nothing when that wall-clock time falls in the gap of a spring-forward day, two fires (``fold=0``
    then ``fold=1``) when it falls in the overlap of a fall-back day, and one fire otherwise.
    """
    if not 0 <= wall_clock_hour <= 23 or not 0 <= wall_clock_minute <= 59:
        raise DstBoundaryError("wall_clock_hour/minute out of range")
    tz = _zone(boundary.tz_name)
    moment_local = boundary.moment_utc.astimezone(tz)
    day = moment_local.date()
    naive = datetime(day.year, day.month, day.day,
                     wall_clock_hour, wall_clock_minute)
    if is_nonexistent_local_time(boundary.tz_name, naive):
        # The wall-clock minute disappears: no fire that day.
        return []
    if not is_ambiguous_local_time(boundary.tz_name, naive):
        return [ScheduledFire(moment_utc=naive.replace(tzinfo=tz).astimezone(_UTC),
                              local_label=naive.isoformat())]
    # The same wall-clock minute happens twice.
    return [
        ScheduledFire(moment_utc=naive.replace(tzinfo=tz, fold=0)
                      .astimezone(_UTC),
                      local_label=f"{naive.isoformat()} (fold=0)"),
        ScheduledFire(moment_utc=naive.replace(tzinfo=tz, fold=1)
                      .astimezone(_UTC),
                      local_label=f"{naive.isoformat()} (fold=1)"),
    ]


def assert_no_duplicate_fires(fires: Sequence[datetime]) -> None:
    """Reject schedule output that fires twice on the same UTC instant."""
    seen = set()
    for f in fires:
        if not isinstance(f, datetime) or f.tzinfo is None:
            raise DstBoundaryError("fires must be tz-aware datetimes")
        key = f.astimezone(_UTC)
        if key in seen:
            raise DstBoundaryError(
                f"duplicate fire at {key.isoformat()}"
            )
        seen.add(key)


def assert_fired_around(
    fires: Sequence[datetime],
    expected_utc: datetime,
    tolerance: timedelta = timedelta(minutes=1),
) -> None:
    """At least one fire must be within ``tolerance`` of expected."""
    if expected_utc.tzinfo is None:
        raise DstBoundaryError("expected_utc must be tz-aware")
    for f in fires:
        if abs(f.astimezone(_UTC) - expected_utc) <= tolerance:
            return
    raise DstBoundaryError(
        f"no fire within {tolerance} of {expected_utc.isoformat()}"
    )
