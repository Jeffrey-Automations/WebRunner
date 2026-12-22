"""
從 action JSON 自動標記 smoke / regression / perf / security / a11y / data。
Tagging tests by hand goes out of date fast. This module reads the
action list and picks tags based on what the test actually *does*:

* navigate + any assert command, up to 8 actions → smoke; more → regression
* performance, web-vitals, lighthouse and animation-frame commands → perf
* the auth, CSP, SRI, XSS, CORS, TLS, cookie-scope … audits → security
* payment and 3-D Secure commands → payment
* a11y_* / screen_reader_* / touch-target commands → a11y
* 40 actions or more that type or assert → data_driven

The commands of every backend count (``WR_``, ``WR_pw_``, ``WR_apw_``).

Actions are read in the shape the executor runs, ``["WR_name", {...}]``, the
ones inside blocks (``WR_if``, the loops, ``WR_try`` …) included; the older
``{"WR_name": ...}`` objects are still read. A file may be the list itself or
an object document with the list under ``webdriver_wrapper``.

Heuristic is deliberately conservative; teams override via
``rules=[...custom_rules]``.
"""
from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, Sequence

from je_web_runner.utils.exception.exceptions import WebRunnerException
from je_web_runner.utils.flow.structure import ACTION_LIST_KEY, action_list
from je_web_runner.utils.linter.flow_rules import every_action


class TestCategorizerError(WebRunnerException):
    """Raised on malformed action JSON or invalid rules."""

    __test__ = False  # domain exception, not a pytest test class


# ---------- rule model -------------------------------------------------

@dataclass(frozen=True)
class Rule:
    """One categorisation rule."""

    tag: str
    matcher: Callable[[list[dict[str, Any]]], bool]


def action_names(actions: list[Any]) -> list[str]:
    """
    The command names of ``actions``: those of the ``["WR_name", ...]`` lists, the ones inside blocks
    included, and those of the one-key ``{"WR_name": ...}`` objects.
    """
    names = [action[0] for _, action in every_action(actions)]
    names.extend(next(iter(action)) for action in actions
                 if isinstance(action, dict) and len(action) == 1 and isinstance(next(iter(action)), str))
    return names


def _has_any(action_name_pattern: str) -> Callable[[list[dict[str, Any]]], bool]:
    regex = re.compile(action_name_pattern)

    def _check(actions: list[dict[str, Any]]) -> bool:
        return any(regex.search(name) for name in action_names(actions))
    return _check


def _action_count_at_least(n: int) -> Callable[[list[dict[str, Any]]], bool]:
    def _check(actions: list[dict[str, Any]]) -> bool:
        return len(actions) >= n
    return _check


def _and(*matchers: Callable[[list[dict[str, Any]]], bool]) -> Callable[[list[dict[str, Any]]], bool]:
    def _check(actions: list[dict[str, Any]]) -> bool:
        return all(m(actions) for m in matchers)
    return _check


_ANY_BACKEND = r"^WR_(?:a?pw_)?"
_NAVIGATION = _ANY_BACKEND + r"(?:to_url|goto)$"
# "assert" as a word anywhere in the name: WR_assert_title, WR_element_assert, WR_http_assert_status.
_ASSERTION = r"^WR_(?:\w+_)?assert(?:_|$)"
_TYPING = _ANY_BACKEND + r"(?:input_to_element|element_input|fill|type_text)$"

DEFAULT_RULES: Sequence[Rule] = (
    # Smoke = "fast happy-path" — short test that navigates + asserts.
    Rule(tag="smoke", matcher=_and(
        _has_any(_NAVIGATION),
        _has_any(_ASSERTION),
        lambda actions: len(actions) <= 8,
    )),
    Rule(tag="regression", matcher=_and(
        _has_any(_NAVIGATION),
        _has_any(_ASSERTION),
        lambda actions: len(actions) > 8,
    )),
    Rule(tag="perf", matcher=_has_any(
        _ANY_BACKEND + r"(?:perf_|lighthouse_|loaf_|long_animation_frame_|inp_|cls_|(?:assert_)?web_vitals)",
    )),
    Rule(tag="a11y", matcher=_has_any(
        _ANY_BACKEND + r"(?:axe_|a11y_|screen_reader_|wcag22_)",
    )),
    Rule(tag="security", matcher=_has_any(
        _ANY_BACKEND + r"(?:csrf_|csp_|sri_|xss_|dom_xss_|auth_|sanitize_|hsts_|cors_|coop_coep_|clickjacking_"
                       r"|open_redirect_|tls_|cookie_scope_|token_leak_|mixed_content_|oauth_|audit_security_)",
    )),
    Rule(tag="payment", matcher=_has_any(
        _ANY_BACKEND + r"(?:stripe_|braintree_|paypal_|payment_|three_d_secure_)",
    )),
    Rule(tag="data_driven", matcher=_and(
        _action_count_at_least(40),
        _has_any(f"{_TYPING}|{_ASSERTION}"),
    )),
    Rule(tag="visual", matcher=_has_any(
        _ANY_BACKEND + r"(?:snapshot_|match_snapshot$|visual_|ocr_)",
    )),
    Rule(tag="api", matcher=_has_any(
        _ANY_BACKEND + r"(?:http_|api_|graphql_|grpc_|sse_|ws_|websocket_|webtransport_)",
    )),
)


# ---------- categorisation ---------------------------------------------

@dataclass
class CategoryAssignment:
    """Tag assignment for one test."""

    test_id: str
    tags: list[str] = field(default_factory=list)
    action_count: int = 0

    def to_dict(self) -> dict[str, Any]:
        """Return the fields as a plain dict for JSON output."""
        return asdict(self)


def categorize_actions(
    actions: list[dict[str, Any]],
    *,
    rules: Sequence[Rule] = DEFAULT_RULES,
) -> list[str]:
    """Return sorted list of tags that fire for ``actions``."""
    if not isinstance(actions, list):
        raise TestCategorizerError(
            f"actions must be a list, got {type(actions).__name__}"
        )
    for rule in rules:
        if not isinstance(rule, Rule):
            raise TestCategorizerError(
                f"rules entry must be Rule, got {type(rule).__name__}"
            )
    tags: set[str] = set()
    for rule in rules:
        try:
            if rule.matcher(actions):
                tags.add(rule.tag)
        except Exception as error:
            raise TestCategorizerError(
                f"matcher for tag {rule.tag!r} raised: {error!r}"
            ) from error
    return sorted(tags)


def categorize_file(
    path: str | Path,
    *,
    rules: Sequence[Rule] = DEFAULT_RULES,
) -> CategoryAssignment:
    """Load an action file (a list, or an object document), run rules, return :class:`CategoryAssignment`."""
    p = Path(path)
    if not p.exists():
        raise TestCategorizerError(f"file not found: {p}")
    try:
        actions = action_list(json.loads(p.read_text(encoding="utf-8")))
    except ValueError as error:
        raise TestCategorizerError(f"file not JSON: {error}") from error
    if actions is None:
        raise TestCategorizerError(f"{p} must contain a JSON list, or an object with one under {ACTION_LIST_KEY!r}")
    tags = categorize_actions(actions, rules=rules)
    return CategoryAssignment(
        test_id=str(p), tags=tags, action_count=len(actions),
    )


def categorize_dir(
    directory: str | Path,
    *,
    rules: Sequence[Rule] = DEFAULT_RULES,
) -> list[CategoryAssignment]:
    """Categorize every ``*.json`` in a directory (non-recursive)."""
    d = Path(directory)
    if not d.is_dir():
        raise TestCategorizerError(f"not a directory: {d}")
    return [categorize_file(child, rules=rules)
            for child in sorted(d.glob("*.json"))]


# ---------- aggregation -----------------------------------------------

@dataclass
class TagDistribution:
    """Aggregated tag counts across a suite."""

    total_tests: int = 0
    untagged_tests: int = 0
    by_tag: dict[str, int] = field(default_factory=dict)


def aggregate(assignments: Iterable[CategoryAssignment]) -> TagDistribution:
    """Count tests per tag, plus the total and the untagged ones.
    Raises ``TestCategorizerError`` when an item is not a ``CategoryAssignment``.
    """
    dist = TagDistribution()
    for a in assignments:
        if not isinstance(a, CategoryAssignment):
            raise TestCategorizerError(
                f"aggregate expects CategoryAssignment, got {type(a).__name__}"
            )
        dist.total_tests += 1
        if not a.tags:
            dist.untagged_tests += 1
            continue
        for tag in a.tags:
            dist.by_tag[tag] = dist.by_tag.get(tag, 0) + 1
    return dist
