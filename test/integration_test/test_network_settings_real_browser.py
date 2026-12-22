"""
The network settings of both backends change what a real browser does, not only what it answers.

Chrome answers a network setting with success and ignores it while its ``Network`` domain is disabled, so a
test that looks at the DevTools call alone passes for a command that does nothing. Each test here asks the
page or the server. A backend whose browser cannot start skips.
"""
import json
import threading
import unittest
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from je_web_runner.utils.executor.action_executor import executor
from je_web_runner.webdriver.webdriver_wrapper import webdriver_wrapper_instance

_PAGE, _TEXT = "text/html", "text/plain"
_WORKER = """
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (event) => event.waitUntil(clients.claim()));
self.addEventListener('fetch', (event) => {
  if (event.request.url.endsWith('/probe')) event.respondWith(new Response('worker'));
});
"""
_ANSWERS = {"/probe": (_TEXT, "network"), "/cached": (_TEXT, "cached"), "/worker.js": ("text/javascript", _WORKER)}
_FETCH = """
const start = performance.now();
return fetch(PATH).then((answer) => answer.text())
  .then((text) => [text, performance.now() - start], () => ['refused', 0]);
"""
_REGISTER = """
const claimed = new Promise((done) => navigator.serviceWorker.addEventListener('controllerchange', done));
return navigator.serviceWorker.register('/worker.js').then(() => claimed).then(() => true);
"""


class _Site(BaseHTTPRequestHandler):
    """Counts the requests; ``/headers`` answers with the ones it got, ``/cached`` may be cached."""

    requests: Counter = Counter()

    def do_GET(self):  # noqa: N802  # the name http.server calls
        """Answer the path."""
        self.requests[self.path] += 1
        kind, text = _ANSWERS.get(self.path, (_PAGE, "<!DOCTYPE html><title>Settings</title>"))
        if self.path == "/headers":
            kind, text = _TEXT, json.dumps({name.lower(): value for name, value in self.headers.items()})
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "max-age=600" if self.path == "/cached" else "no-store")
        self.send_header("Content-Length", str(len(text)))
        self.end_headers()
        self.wfile.write(text.encode())

    def log_message(self, format, *args):  # noqa: A002  # pylint: disable=redefined-builtin  # http.server's name
        """Keep the test output quiet."""


class _NetworkSettings:
    """The tests; a subclass per backend starts the browser and says how to load a page and run a script."""

    prefix = "WR_"

    def _start(self):
        raise NotImplementedError

    def _load(self, url):
        raise NotImplementedError

    def _script(self, body):
        raise NotImplementedError

    def setUp(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), _Site)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join, 10)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.url = f"http://127.0.0.1:{server.server_address[1]}/"
        try:
            self._start()
        except Exception as error:  # whatever keeps this browser from starting here
            raise unittest.SkipTest(f"the browser is not available: {error!r}") from error
        self._load(self.url)

    def _run(self, command, **arguments):
        record, failed = executor.collect_action_results([[self.prefix + command, arguments]])
        self.assertEqual(failed, [], record)

    def _fetch(self, path):
        return self._script(_FETCH.replace("PATH", json.dumps(path)))

    def test_extra_headers_are_sent(self):
        self._run("set_extra_http_headers", headers={"X-Run": "7"})
        self.assertEqual(json.loads(self._fetch("/headers")[0]).get("x-run"), "7")

    def test_the_cache_can_be_switched_off_and_on(self):
        before = _Site.requests["/cached"]
        counts = []
        for disabled in (False, True, False):
            self._run("set_cache_disabled", disabled=disabled)
            self._fetch("/cached")
            self._fetch("/cached")
            counts.append(_Site.requests["/cached"] - before)
        self.assertEqual(counts, [1, 3, 3])

    def test_blocked_urls_are_not_loaded(self):
        self._run("block_urls", patterns=["*/probe"])
        self.assertEqual(self._fetch("/probe")[0], "refused")
        self._run("unblock_urls")
        self.assertEqual(self._fetch("/probe")[0], "network")

    def test_throttling_and_offline(self):
        self._run("throttle", preset="offline")
        self.assertEqual(self._fetch("/probe")[0], "refused")
        self._run("throttle", preset="slow_3g")
        text, slow = self._fetch("/probe")
        self.assertEqual(text, "network")
        self.assertGreater(slow, 300)
        self._run("throttle_clear")
        self.assertLess(self._fetch("/probe")[1], slow)

    def test_the_service_worker_is_bypassed(self):
        self.assertIs(self._script(_REGISTER), True)
        self.assertEqual(self._fetch("/probe")[0], "worker")
        for bypass, answer in ((True, "network"), (False, "worker")):
            self._run("sw_bypass", bypass=bypass)
            self._load(self.url)
            self.assertEqual(self._fetch("/probe")[0], answer)


class TestNetworkSettingsOnSelenium(_NetworkSettings, unittest.TestCase):

    def _start(self):
        webdriver_wrapper_instance.set_driver("chrome", options=["--headless=new"])
        self.addCleanup(webdriver_wrapper_instance.quit)

    def _load(self, url):
        webdriver_wrapper_instance.current_webdriver.get(url)

    def _script(self, body):
        return webdriver_wrapper_instance.current_webdriver.execute_script(body)

    def test_network_conditions(self):
        self._run("set_network_conditions", latency=500)
        self.assertGreaterEqual(self._fetch("/probe")[1], 450)


class TestNetworkSettingsOnPlaywright(_NetworkSettings, unittest.TestCase):

    prefix = "WR_pw_"

    def _start(self):
        from je_web_runner.webdriver.playwright_wrapper import playwright_wrapper_instance
        self.browser = playwright_wrapper_instance
        self.browser.launch(browser="chromium", headless=True)
        self.addCleanup(self.browser.quit)

    def _load(self, url):
        self.browser.page.goto(url)

    def _script(self, body):
        return self.browser.page.evaluate(f"() => {{{body}}}")


if __name__ == "__main__":
    unittest.main()
