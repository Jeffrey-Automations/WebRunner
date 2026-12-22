"""
送出 DevTools 命令前要先啟用的 domain
What a DevTools command needs before the browser acts on it.

Chrome accepts the settings of :data:`NETWORK_SETTINGS` while the ``Network`` domain is disabled, answers
with success and ignores them. Both backends send their commands through :func:`send_devtools`, which
enables the domain first.
"""
from __future__ import annotations

from typing import Any, Callable

NETWORK_SETTINGS = frozenset({
    "Network.emulateNetworkConditions",
    "Network.setBlockedURLs",
    "Network.setBypassServiceWorker",
    "Network.setCacheDisabled",
    "Network.setExtraHTTPHeaders",
})


def send_devtools(send: Callable[[str, dict[str, Any]], Any], method: str, params: dict[str, Any] | None = None) -> Any:
    """Send ``method`` with ``send`` (after ``Network.enable`` when it needs it) and return its result."""
    if method in NETWORK_SETTINGS:
        send("Network.enable", {})
    return send(method, params or {})
