"""
Visual diff 本機審視 UI：side-by-side baseline / current，一鍵 accept。
Local visual-diff review server. Walks ``baseline_dir`` / ``current_dir``
for matching ``*.png`` files and renders an HTML page that places each
pair side-by-side. Clicking *Accept* copies the current PNG over the
baseline.

Designed to pair with :mod:`visual_regression` outputs.
"""
from __future__ import annotations

import html as _html
import ipaddress
import shutil
import socket
import threading
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any, Callable
from urllib.parse import parse_qs, urlparse, urlsplit

from je_web_runner.utils.exception.exceptions import WebRunnerException
from je_web_runner.utils.logging.loggin_instance import web_runner_logger
from je_web_runner.utils.socket_server.background_server import BackgroundServer


class VisualReviewError(WebRunnerException):
    """Raised when accept / list operations fail."""


@dataclass
class _Pair:
    name: str
    baseline: Path | None
    current: Path | None
    status: str  # "match" | "diff" | "missing-baseline" | "missing-current"


def _pairs(baseline_dir: Path, current_dir: Path) -> list[_Pair]:
    baseline_files = {p.name: p for p in baseline_dir.glob("*.png")} if baseline_dir.is_dir() else {}
    current_files = {p.name: p for p in current_dir.glob("*.png")} if current_dir.is_dir() else {}
    names = sorted(set(baseline_files) | set(current_files))
    pairs: list[_Pair] = []
    for name in names:
        baseline = baseline_files.get(name)
        current = current_files.get(name)
        if baseline and current:
            same = baseline.read_bytes() == current.read_bytes()
            status = "match" if same else "diff"
        elif baseline is None:
            status = "missing-baseline"
        else:
            status = "missing-current"
        pairs.append(_Pair(name=name, baseline=baseline, current=current, status=status))
    return pairs


def list_diffs(baseline_dir: str, current_dir: str) -> list[dict[str, str]]:
    """Return ``[{name, status}]`` for every paired snapshot."""
    pairs = _pairs(Path(baseline_dir), Path(current_dir))
    return [{"name": p.name, "status": p.status} for p in pairs]


def accept_baseline(baseline_dir: str, current_dir: str, name: str) -> Path:
    """
    Copy ``current_dir/name`` over ``baseline_dir/name`` (creating dir).
    """
    if not name or "/" in name or "\\" in name or name.startswith(".."):
        raise VisualReviewError(f"unsafe baseline name: {name!r}")
    current = Path(current_dir) / name
    baseline_target = Path(baseline_dir) / name
    if not current.is_file():
        raise VisualReviewError(f"current file missing: {current}")
    baseline_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(current, baseline_target)
    return baseline_target


_INDEX_HTML = """
<!doctype html>
<html><head><meta charset='utf-8'><title>WebRunner visual review</title>
<style>
  body{{font-family:-apple-system,Segoe UI,sans-serif;margin:1.5rem;}}
  table{{border-collapse:collapse;width:100%;}}
  th,td{{border:1px solid #ccc;padding:.4rem;vertical-align:top;}}
  img{{max-width:380px;display:block;}}
  .diff{{background:#fff7ed;}}
  .match{{background:#ecfdf5;}}
  .missing-baseline,.missing-current{{background:#fef2f2;}}
  form{{display:inline;}}
</style></head>
<body>
  <h1>Visual review</h1>
  <p>baseline: <code>{baseline}</code><br/>current: <code>{current}</code></p>
  <table>
    <thead><tr><th>Name</th><th>Status</th><th>Baseline</th><th>Current</th><th>Action</th></tr></thead>
    <tbody>{rows}</tbody>
  </table>
</body></html>
"""


def _row_html(pair: _Pair) -> str:
    baseline_img = (
        f"<img src='/img/baseline/{_html.escape(pair.name)}' alt='baseline'/>"
        if pair.baseline else "<em>missing</em>"
    )
    current_img = (
        f"<img src='/img/current/{_html.escape(pair.name)}' alt='current'/>"
        if pair.current else "<em>missing</em>"
    )
    accept_btn = ""
    if pair.status in {"diff", "missing-baseline"} and pair.current is not None:
        accept_btn = (
            f"<form method='POST' action='/accept'>"
            f"<input type='hidden' name='name' value='{_html.escape(pair.name)}'/>"
            f"<button type='submit'>Accept current as baseline</button></form>"
        )
    return (
        f"<tr class='{pair.status}'>"
        f"<td>{_html.escape(pair.name)}</td>"
        f"<td>{pair.status}</td>"
        f"<td>{baseline_img}</td>"
        f"<td>{current_img}</td>"
        f"<td>{accept_btn}</td>"
        f"</tr>"
    )


def render_index(baseline_dir: str, current_dir: str) -> str:
    """回傳審視頁面的 HTML
    Return the review page HTML: one row per snapshot pair found in the two
    directories, or a placeholder row when there is none.
    """
    pairs = _pairs(Path(baseline_dir), Path(current_dir))
    rows = "".join(_row_html(p) for p in pairs) or "<tr><td colspan='5'><em>No snapshots</em></td></tr>"
    return _INDEX_HTML.format(
        baseline=_html.escape(str(Path(baseline_dir).resolve())),
        current=_html.escape(str(Path(current_dir).resolve())),
        rows=rows,
    )


class VisualReviewServer(BackgroundServer):
    """HTTP server that powers the review UI."""

    def __init__(
        self,
        baseline_dir: str,
        current_dir: str,
        host: str = "127.0.0.1",
        port: int = 0,
    ) -> None:
        self.baseline_dir = baseline_dir
        self.current_dir = current_dir
        self.host = host
        self.port = port
        self._server: HTTPServer | None = None
        self._thread: threading.Thread | None = None
        self.accepted: list[str] = []

    def start(self) -> str:
        """Serve the review UI from a daemon thread and return its base URL. With port 0
        the port chosen by the OS is stored in ``self.port``. Raises ``VisualReviewError``
        when the server is already started.
        """
        if self._server is not None:
            raise VisualReviewError("review server already started")
        handler = _make_handler(self)
        srv = HTTPServer((self.host, self.port), handler)
        self._serve_in_background(srv)
        web_runner_logger.info(
            f"visual_review listening on {self.host}:{self.port}"
        )
        return f"http://{self.host}:{self.port}"  # NOSONAR — local UI


_TEXT_PLAIN = "text/plain"


def _image_response(server: VisualReviewServer, request_path: str) -> tuple[int, bytes, str]:
    """Status, body and content type for an ``/img/<bucket>/<name>`` request."""
    bucket, _, name = request_path[5:].partition("/")  # strip "/img/"
    base = server.baseline_dir if bucket == "baseline" else server.current_dir
    target = (Path(base) / name).resolve()
    try:
        target.relative_to(Path(base).resolve())
    except ValueError:
        return 404, b"", _TEXT_PLAIN
    if not target.is_file():
        return 404, b"", _TEXT_PLAIN
    return 200, target.read_bytes(), "image/png"


def _is_foreign_host(host_header: str | None, bound_host: str) -> bool:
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


_FOREIGN_HOST_REFUSAL = (403, b"unknown host refused", _TEXT_PLAIN)


def _is_cross_site(headers: Any) -> bool:
    """True when a browser sent the request from a page of another origin.

    A browser names the page that submitted a form in ``Origin`` (``null`` for an opaque one) or,
    failing that, in ``Referer``; it must be the host and port this request was sent to. A client
    that sends neither header is not a browser and is let through.
    """
    source = headers.get("Origin") or headers.get("Referer")
    if not source:
        return False
    return urlparse(source).netloc.lower() != (headers.get("Host") or "").lower()


def _accept_from_form(server: VisualReviewServer, headers: Any, body: str) -> tuple[int, bytes, str] | None:
    """Accept the baseline named in the form ``body``; the refusal response, or None once accepted.

    A request a browser sent from a page of another origin, or to a name that is not this machine's, is
    refused with 403 and changes nothing.
    """
    if _is_foreign_host(headers.get("Host"), server.host):
        return _FOREIGN_HOST_REFUSAL
    if _is_cross_site(headers):
        return 403, b"cross-site request refused", _TEXT_PLAIN
    params = parse_qs(body)
    names = params.get("name") or []
    if not names:
        return 400, b"missing name", _TEXT_PLAIN
    try:
        accept_baseline(server.baseline_dir, server.current_dir, names[0])
    except VisualReviewError as error:
        return 400, str(error).encode("utf-8"), _TEXT_PLAIN
    server.accepted.append(names[0])
    return None


def _get_response(server: VisualReviewServer, host_header: str | None, target: str) -> tuple[int, bytes, str]:
    """
    Status, body and content type for ``GET target``: the index page or a baseline / current image, else 404;
    403 for a request that was addressed to a name that is not this machine's.
    """
    if _is_foreign_host(host_header, server.host):
        return _FOREIGN_HOST_REFUSAL
    path = urlparse(target).path
    if path in {"/", "/index.html"}:
        index = render_index(server.baseline_dir, server.current_dir)
        return 200, index.encode("utf-8"), "text/html; charset=utf-8"
    if path.startswith(("/img/baseline/", "/img/current/")):
        return _image_response(server, path)
    return 404, b"not found", _TEXT_PLAIN


def _make_handler(server: VisualReviewServer) -> Callable:

    class _ReviewHandler(BaseHTTPRequestHandler):

        def log_message(self, format, *args):  # pylint: disable=redefined-builtin
            return

        def _send(self, status: int, body: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):  # pylint: disable=invalid-name  # stdlib HTTP verb dispatch contract
            """Serve the index page or a baseline / current image; see ``_get_response``."""
            self._send(*_get_response(server, self.headers.get("Host"), self.path))

        def do_POST(self):  # pylint: disable=invalid-name  # stdlib HTTP verb dispatch contract
            """Handle ``POST /accept``: accept the snapshot named in the form body, then
            redirect to the index; a refused request gets the refusal's status and body.
            A form posted by a page of another origin, or addressed to a name that is not this
            machine's, is refused with 403.
            """
            if self.path != "/accept":
                self._send(404, b"not found", _TEXT_PLAIN)
                return
            length = int(self.headers.get("Content-Length") or 0)
            body = self.rfile.read(length).decode("utf-8") if length else ""
            refusal = _accept_from_form(server, self.headers, body)
            if refusal is not None:
                self._send(*refusal)
                return
            self.send_response(303)
            self.send_header("Location", "/")
            self.end_headers()

    return _ReviewHandler
