"""
讀取記錄資料中的數值欄位
Read the numeric fields of recorded data (what a page script, a DevTools event or a trace file gives): a
missing or empty value is the default, and one that is no number raises the caller's own exception type
instead of a bare ``ValueError`` or ``TypeError``.
"""
from __future__ import annotations

from typing import Any, Callable, Mapping, TypeVar

_Number = TypeVar("_Number", int, float)


def _converted(record: Mapping[str, Any], name: str, error: type[Exception],
               convert: Callable[[Any], _Number], default: _Number) -> _Number:
    value = record.get(name)
    if not value:  # missing, None, "" and 0 alike, as ``value or default`` read them
        return default
    try:
        return convert(value)
    except (TypeError, ValueError, OverflowError) as failure:
        raise error(f"{name} must be a number, got {value!r}") from failure


def float_field(record: Mapping[str, Any], name: str, error: type[Exception], default: float = 0.0) -> float:
    """
    ``record[name]`` as a float.

    :param error: the exception class raised when the value is not a number
    :param default: the result for a missing or empty value (zero included)
    """
    return _converted(record, name, error, float, float(default))


def int_field(record: Mapping[str, Any], name: str, error: type[Exception], default: int = 0) -> int:
    """
    ``record[name]`` as an int; a fraction is cut off.

    :param error: the exception class raised when the value is not a number
    :param default: the result for a missing or empty value (zero included)
    """
    return _converted(record, name, error, int, default)
