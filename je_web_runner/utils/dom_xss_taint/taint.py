"""
DOM-based XSS taint tracking (lightweight, heuristic).

Real DOM XSS taint analysis needs a JS-AST walker; this module gives you
the next best thing: a JS instrumentation snippet that records each
write of a canary string into a "sink", plus Python assertions over the
recorded pairs.

* **Sources** are yours to fill: put a canary (``make_canaries``) into
  ``location.hash``, a query parameter, a cookie, a ``postMessage``
  payload. The script does not watch reads.
* **Sinks** monitored: ``innerHTML``, ``outerHTML``, ``document.write``,
  ``eval``, ``Function`` (with or without ``new``), ``setAttribute`` of an
  ``on...`` handler, and ``script.src`` (property or attribute).
"""
from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass
from typing import Any, Iterable, Sequence

from je_web_runner.utils.exception.exceptions import WebRunnerException


class DomXssTaintError(WebRunnerException):
    """Raised when a tainted source reaches a sink."""


INSTALL_SCRIPT = r"""
(function (canaries) {
  if (window.__wr_taint__) return;
  const findings = [];
  function check(value, sink) {
    if (typeof value !== 'string') return;
    for (const c of canaries) {
      if (value.indexOf(c) !== -1) {
        findings.push({sink, canary: c, snippet: value.slice(0, 200)});
        return;
      }
    }
  }
  // innerHTML / outerHTML
  ['innerHTML', 'outerHTML'].forEach((prop) => {
    const desc = Object.getOwnPropertyDescriptor(Element.prototype, prop);
    if (!desc || !desc.set) return;
    Object.defineProperty(Element.prototype, prop, {
      set(v) { check(v, prop); desc.set.call(this, v); },
      get() { return desc.get.call(this); },
      configurable: true,
    });
  });
  // document.write
  const origWrite = document.write.bind(document);
  document.write = function (...parts) {
    parts.forEach((part) => check(part, 'document.write'));
    return origWrite(...parts);
  };
  // setAttribute('on...') / script.src
  const origSetAttribute = Element.prototype.setAttribute;
  Element.prototype.setAttribute = function (name, value) {
    const attribute = String(name).toLowerCase();
    if (attribute.startsWith('on')) check(value, 'setAttribute');
    if (attribute === 'src' && this instanceof HTMLScriptElement) check(value, 'script.src');
    return origSetAttribute.apply(this, arguments);
  };
  const scriptSrc = Object.getOwnPropertyDescriptor(HTMLScriptElement.prototype, 'src');
  Object.defineProperty(HTMLScriptElement.prototype, 'src', {
    set(v) { check(v, 'script.src'); scriptSrc.set.call(this, v); },
    get() { return scriptSrc.get.call(this); },
    configurable: true,
  });
  // eval / Function
  const origEval = window.eval;
  window.eval = function (s) { check(s, 'eval'); return origEval(s); };
  const origFn = window.Function;
  // A proxy keeps ``Function.prototype`` and ``instanceof``: chromedriver's own scripts, and a page's, use them.
  const watchCode = (args) => args.forEach((a) => check(a, 'Function'));
  window.Function = new Proxy(origFn, {
    apply(target, self, args) { watchCode(args); return Reflect.apply(target, self, args); },
    construct(target, args, newTarget) { watchCode(args); return Reflect.construct(target, args, newTarget); },
  });
  window.__wr_taint__ = {
    drain: function () { return findings.splice(0); },
  };
})(arguments[0]);
"""


@dataclass
class TaintFinding:
    """A canary value that reached a dangerous sink."""
    sink: str
    canary: str
    snippet: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Return the finding as a plain dict."""
        return asdict(self)


def make_canaries(test_name: str) -> list[str]:
    """Generate a couple of unique sentinel strings to inject as source
    values (location.hash, postMessage payload, etc.).

    The suffix is derived from ``test_name`` alone, so every process and every run gets the same two.
    """
    if not isinstance(test_name, str) or not test_name:
        raise DomXssTaintError("test_name must be non-empty")
    digest = hashlib.sha256(test_name.encode("utf-8")).hexdigest()
    return [
        f"WRXSS-{test_name}-A-{digest[:6]}",
        f"WRXSS-{test_name}-B-{digest[6:12]}",
    ]


def parse_findings(payload: Any) -> list[TaintFinding]:
    """Build the findings from the page's payload, skipping entries without a sink or a canary."""
    if not isinstance(payload, list):
        raise DomXssTaintError("payload must be a list")
    out: list[TaintFinding] = []
    for raw in payload:
        if not isinstance(raw, dict):
            continue
        sink = str(raw.get("sink") or "")
        canary = str(raw.get("canary") or "")
        if not sink or not canary:
            continue
        out.append(TaintFinding(
            sink=sink, canary=canary,
            snippet=str(raw.get("snippet") or ""),
        ))
    return out


def assert_no_taint(findings: Iterable[TaintFinding]) -> None:
    """Raise ``DomXssTaintError`` when any canary reached a sink."""
    items = list(findings)
    if items:
        details = [f"{f.canary} → {f.sink}" for f in items[:5]]
        raise DomXssTaintError(
            f"{len(items)} tainted source→sink pair(s) observed: {details}"
        )


def assert_only_safe_sinks(
    findings: Iterable[TaintFinding], *, allowed_sinks: Sequence[str],
) -> None:
    """For pages that intentionally write user content into ``innerHTML``
    via a trusted sanitiser, allow specific sinks."""
    allowed = set(allowed_sinks)
    forbidden = [f for f in findings if f.sink not in allowed]
    if forbidden:
        raise DomXssTaintError(
            f"taint reached non-allowed sink(s): "
            f"{sorted({f.sink for f in forbidden})}"
        )
