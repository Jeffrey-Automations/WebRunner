"""
Virtual (on-screen) keyboard show/hide impact assertions.

When iOS / Android shows the soft keyboard, the visual viewport shrinks
and the layout viewport may or may not. Common bugs:

* Sticky-bottom CTA gets hidden behind the keyboard.
* Modal scrolls *under* the keyboard instead of resizing.
* ``window.visualViewport`` listener never fires (page assumes resize
  event only).

This module ships the harvest JS to read ``visualViewport`` before/after
the keyboard appears, plus assertions to verify the layout reacted.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

from je_web_runner.utils.exception.exceptions import WebRunnerException
from je_web_runner.utils.json.number_field import float_field


class VirtualKeyboardError(WebRunnerException):
    """Raised on assertion failure or malformed input."""


# The body of a function, as Selenium's ``execute_script`` runs one: ``execute_script(HARVEST_SCRIPT)``
# returns the value. It is stored on ``arguments`` first, and the text starts with that statement, so the
# script gives the same value when a caller writes ``"return "`` in front of it.
HARVEST_SCRIPT = r"""arguments.harvested = (function () {
  const vv = window.visualViewport;
  const cs = getComputedStyle(document.documentElement);
  return {
    viewport_width: vv ? vv.width : window.innerWidth,
    viewport_height: vv ? vv.height : window.innerHeight,
    scale: vv ? vv.scale : 1,
    offset_top: vv ? vv.offsetTop : 0,
    keyboard_inset: cs.getPropertyValue('--keyboard-inset-height') || '',
  };
})();
return arguments.harvested;
"""


@dataclass
class ViewportSnapshot:
    """The visual viewport's size, scale, top offset and keyboard inset at one moment."""
    viewport_width: float = 0
    viewport_height: float = 0
    scale: float = 1
    offset_top: float = 0
    keyboard_inset: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Return the fields as a plain dict for JSON output."""
        return asdict(self)


def parse_snapshot(payload: Any) -> ViewportSnapshot:
    """Build a ``ViewportSnapshot`` from the dict read in the page, with 0 (scale 1) for
    missing numbers. Raises ``VirtualKeyboardError`` when the payload is not a dict.
    """
    if not isinstance(payload, dict):
        raise VirtualKeyboardError("payload must be a dict")
    return ViewportSnapshot(
        viewport_width=float_field(payload, "viewport_width", VirtualKeyboardError),
        viewport_height=float_field(payload, "viewport_height", VirtualKeyboardError),
        scale=float_field(payload, "scale", VirtualKeyboardError, default=1),
        offset_top=float_field(payload, "offset_top", VirtualKeyboardError),
        keyboard_inset=str(payload.get("keyboard_inset") or ""),
    )


def assert_keyboard_shrunk(
    *, before: ViewportSnapshot, after: ViewportSnapshot,
    min_height_delta_px: float = 100,
) -> None:
    """``after`` must be at least ``min_height_delta_px`` shorter."""
    if min_height_delta_px <= 0:
        raise VirtualKeyboardError("min_height_delta_px must be positive")
    delta = before.viewport_height - after.viewport_height
    if delta < min_height_delta_px:
        raise VirtualKeyboardError(
            f"visualViewport only shrank by {delta:.0f}px, expected "
            f">= {min_height_delta_px}px — keyboard probably didn't show"
        )


def assert_keyboard_inset_set(snap: ViewportSnapshot) -> None:
    """The page should mirror keyboard inset into a CSS custom property
    so its layout can react."""
    raw = (snap.keyboard_inset or "").strip()
    if not raw or raw in ("0", "0px"):
        raise VirtualKeyboardError(
            "--keyboard-inset-height is unset or zero — layout cannot adapt"
        )


@dataclass
class FocusedElementBox:
    """Selector and vertical extent (top, bottom) of the focused element."""
    selector: str = ""
    top: float = 0
    bottom: float = 0


def assert_focused_visible(
    *, after: ViewportSnapshot, focused: FocusedElementBox,
) -> None:
    """The element currently focused (e.g. ``<input>``) must sit above
    the on-screen keyboard."""
    if focused.bottom > after.viewport_height + after.offset_top:
        raise VirtualKeyboardError(
            f"focused element {focused.selector!r} bottom={focused.bottom}px "
            f"is hidden behind keyboard "
            f"(visible viewport ends at {after.viewport_height + after.offset_top}px)"
        )
