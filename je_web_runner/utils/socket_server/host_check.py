"""
本機 HTTP 伺服器的 Host 檢查
Refuses requests addressed to a name that is not this machine's (DNS rebinding).
"""
from __future__ import annotations

import ipaddress
import socket
from urllib.parse import urlsplit

FOREIGN_HOST_STATUS = 403
FOREIGN_HOST_BODY = b"unknown host refused"


def is_foreign_host(host_header: str | None, bound_host: str) -> bool:
    """
    True when the request was addressed to a name that is not this machine's.

    A page of another site can point its own DNS name at 127.0.0.1 (DNS rebinding); the browser then sends
    that name as ``Host``, and as a matching ``Origin``. An address cannot be rebound, so any IP address is
    let through, as are ``localhost``, the name of this machine and the host the server was started with. A
    client that sends no ``Host`` is not a browser.
    """
    if not host_header:
        return False
    try:
        name = urlsplit(f"//{host_header}").hostname or ""
    except ValueError:
        return True
    if name in {"localhost", bound_host.lower(), socket.gethostname().lower()}:
        return False
    try:
        ipaddress.ip_address(name)
    except ValueError:
        return True
    return False
