"""
翻譯表的共用型別與數值轉換
What the modules of the translation table share: the shape of an entry and the value conversions.

An entry of the table is a :class:`Rule` (one command becomes one command) or a builder function (it gets
the action's arguments by the Selenium parameter names and returns the Playwright actions, or raises
:class:`Untranslatable`). :mod:`~je_web_runner.utils.sel_to_pw.backend_rules` explains how they are read.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping

Action = list[Any]
Builder = Callable[[dict[str, Any]], list[Action]]
_PLACEHOLDER = re.compile(r"\$\{[A-Za-z_]")


class Untranslatable(Exception):
    """One action cannot be translated; the message is the reason."""


@dataclass(frozen=True)
class Conversion:
    """How an argument value changes: ``forward`` to Playwright, ``backward`` to Selenium."""

    forward: Callable[[Any], Any]
    backward: Callable[[Any], Any] | None = None


@dataclass(frozen=True)
class Rule:  # pylint: disable=too-many-instance-attributes  # one per way the two commands can differ
    """One Selenium command that becomes one Playwright command (see ``backend_rules``)."""

    target: str
    rename: Mapping[str, str] = field(default_factory=dict)
    convert: Mapping[str, Conversion] = field(default_factory=dict)
    add: Mapping[str, Any] = field(default_factory=dict)
    defaults: Mapping[str, Any] = field(default_factory=dict)
    # Selenium arguments filled when a Playwright action leaves them out (the other direction of ``defaults``).
    inverse_defaults: Mapping[str, Any] = field(default_factory=dict)
    inverse: bool = True
    # Whether a Playwright action must carry the arguments of ``add`` to be read backwards.
    inverse_needs_add: bool = True


def number(value: Any, what: str) -> float:
    """``value`` when it is a literal number; a ``${placeholder}`` or anything else cannot be converted."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise Untranslatable(f"{what} must be a literal number to be converted, got {value!r}")
    return value


def text(value: Any, what: str) -> str:
    """``value`` when it is text."""
    if not isinstance(value, str):
        raise Untranslatable(f"{what} must be text, got {value!r}")
    return value


def known_text(value: Any, what: str, instead: str) -> str:
    """Text that is sent key by key, so it cannot hold a ``${placeholder}``; ``instead`` is a command that can."""
    if _PLACEHOLDER.search(text(value, what)):
        raise Untranslatable(f"{what} is sent key by key, so it must be known, got {value!r}; {instead} translates "
                             "with a ${placeholder}")
    return value


def flag(args: Mapping[str, Any], name: str, default: bool) -> bool:
    """The switch ``name``; what it does decides the translation, so a ``${placeholder}`` is refused."""
    value = args.get(name, default)
    if not isinstance(value, bool):
        raise Untranslatable(f"{name} must be a literal true or false to be converted, got {value!r}")
    return value


def items(value: Any, what: str) -> list[Any]:
    """``value`` when it is a list; None is an empty one."""
    if value is None:
        return []
    if not isinstance(value, (list, tuple)):
        raise Untranslatable(f"{what} must be a literal list to be converted, got {value!r}")
    return list(value)


def _tidy(value: float) -> float:
    rounded = round(value, 6)
    return int(rounded) if float(rounded).is_integer() else rounded


def seconds_to_ms(value: Any) -> float:
    """Selenium waits in seconds, Playwright in milliseconds."""
    return _tidy(number(value, "a time in seconds") * 1000)


def ms_to_seconds(value: Any) -> float:
    """The other direction of :func:`seconds_to_ms`."""
    return _tidy(number(value, "a time in milliseconds") / 1000)


def _limited(convert: Callable[[Any], float]) -> Callable[[Any], float]:
    """``convert`` for a timeout: 0 means opposite things on the two backends, so it is refused."""
    def converted(value: Any) -> float:
        if number(value, "a timeout") == 0:
            raise Untranslatable("a timeout of 0 checks once on Selenium and waits without limit on Playwright; "
                                 "give the time to wait")
        return convert(value)
    return converted


def _negated(value: Any) -> bool:
    if not isinstance(value, bool):
        raise Untranslatable(f"the choice must be a literal true or false to be converted, got {value!r}")
    return not value


SECONDS = Conversion(seconds_to_ms, ms_to_seconds)
# A time to wait at most, as opposed to a time to pause.
TIMEOUT = Conversion(_limited(seconds_to_ms), _limited(ms_to_seconds))
# A switch the two backends name for opposite things (``merge`` and ``replace``).
NEGATED = Conversion(_negated, _negated)
