"""
LCP image preload audit.

If the Largest Contentful Paint element is an image, modern Core Web
Vitals best-practice is to preload it AND mark it ``fetchpriority="high"``.
This module:

* Parses an ``LCP`` candidate description (from
  ``PerformanceObserver('largest-contentful-paint')``).
* Cross-references the HTML/HAR to confirm the image URL appears in
  a ``<link rel="preload" as="image">`` tag or a ``Link:`` header.
* Checks ``loading="lazy"`` is NOT set on the LCP image (a very common
  bug after copy-paste from below-the-fold).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Sequence

from je_web_runner.utils.exception.exceptions import WebRunnerException
from je_web_runner.utils.json.number_field import float_field, int_field
from je_web_runner.utils.resource_hints_audit.hints import same_resource, tag_attributes


class LcpImageAuditError(WebRunnerException):
    """Raised when an LCP image best-practice fails."""


@dataclass
class LcpCandidate:
    """The image the browser reported as the Largest Contentful Paint element."""
    url: str
    element_tag: str = ""
    render_time_ms: float = 0
    size_px: int = 0     # rendered area in CSS px²


def parse_candidate(payload: Any) -> LcpCandidate:
    """Build an LcpCandidate from a dict; the URL is read from ``url`` or ``src``.

    Raises LcpImageAuditError when the payload is not a dict or has no URL.
    """
    if not isinstance(payload, dict):
        raise LcpImageAuditError("payload must be a dict")
    url = payload.get("url") or payload.get("src") or ""
    if not isinstance(url, str) or not url:
        raise LcpImageAuditError("payload missing 'url' (or 'src')")
    return LcpCandidate(
        url=url,
        element_tag=str(payload.get("element_tag") or ""),
        render_time_ms=float_field(payload, "render_time_ms", LcpImageAuditError),
        size_px=int_field(payload, "size_px", LcpImageAuditError),
    )


def _tags(html: str, tag: str) -> list[dict[str, str]]:
    if not isinstance(html, str):
        raise LcpImageAuditError("html must be a string")
    return tag_attributes(html, tag)


def _extract_preloaded_image_urls(html: str) -> list[str]:
    return [attributes["href"] for attributes in _tags(html, "link")
            if "preload" in attributes.get("rel", "").lower().split()
            and attributes.get("as", "").lower() == "image" and attributes.get("href")]


def _image_attribute(candidate: LcpCandidate, html: str, name: str) -> set[str]:
    """The values of ``name`` (lower case) on the ``<img>`` tags of ``html`` that show the LCP image."""
    return {attributes.get(name, "").lower() for attributes in _tags(html, "img")
            if attributes.get("src") and same_resource(candidate.url, attributes["src"])}


def assert_lcp_preloaded(
    candidate: LcpCandidate, html: str,
    *, link_header_urls: Sequence[str] = (),
) -> None:
    """Raise LcpImageAuditError unless the LCP image is preloaded, by a ``<link rel=preload>``
    in ``html`` or by one of ``link_header_urls``.

    A preloaded URL counts when it equals the LCP URL or one is the other's path tail
    (``/img/hero.jpg`` for ``https://cdn.test/img/hero.jpg``); ``not-hero.jpg`` is not ``hero.jpg``.
    """
    preloaded = set(_extract_preloaded_image_urls(html)) | set(link_header_urls)
    if not any(same_resource(candidate.url, u) for u in preloaded):
        raise LcpImageAuditError(
            f"LCP image {candidate.url!r} not in preload set "
            f"({len(preloaded)} preloaded image(s) declared)"
        )


def assert_lcp_not_lazy_loaded(
    candidate: LcpCandidate, html: str,
) -> None:
    """Raise LcpImageAuditError when the ``<img>`` tag of the LCP image in ``html`` has ``loading="lazy"``.

    The tag is found by its ``src``, written absolute or relative.
    """
    if "lazy" in _image_attribute(candidate, html, "loading"):
        raise LcpImageAuditError(
            f"LCP image {candidate.url!r} has loading=\"lazy\" — "
            "fetch will be deferred and LCP will be much later"
        )


def assert_fetchpriority_high(
    candidate: LcpCandidate, html: str,
) -> None:
    """Raise LcpImageAuditError unless the ``<img>`` tag of the LCP image in ``html`` has
    ``fetchpriority="high"``. The tag is found by its ``src``, written absolute or relative.
    """
    if "high" not in _image_attribute(candidate, html, "fetchpriority"):
        raise LcpImageAuditError(
            f"LCP image {candidate.url!r} has no fetchpriority=\"high\" — "
            "browser may downgrade its priority"
        )
