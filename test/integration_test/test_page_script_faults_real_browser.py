"""
Faults of the page scripts that only a real browser shows: IndexedDB databases that do not exist, getters on
``navigator``, requests the browser refuses, and Selenium's own scripts on an instrumented page.

Runs in headless Chromium through Playwright, and in Chrome through Selenium for the last part. Each half
skips when its browser is not available.
"""
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from je_web_runner.utils.background_sync_assert import sync as background_sync
from je_web_runner.utils.dom_xss_taint import taint
from je_web_runner.utils.indexed_db_explorer import explorer as indexed_db
from je_web_runner.utils.pip_assert import pip as pip_assert
from je_web_runner.utils.pull_to_refresh import refresh as pull_to_refresh
from je_web_runner.utils.webhid_mock import mock as webhid
from je_web_runner.utils.webserial_mock import mock as webserial

sync_api = pytest.importorskip("playwright.sync_api")

_FILES = {
    "/": (b"<!doctype html><title>faults</title><p id=x>x</p>", "text/html"),
    "/sw.js": (b"self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));", "text/javascript"),
}
# Selenium's execute_script: the script is a function body that gets ``arguments`` and returns its value.
_EXECUTE_SCRIPT = "([body, args]) => (new Function(body)).apply(null, args)"
_CANARY = "WRXSS-CANARY"


class _Handler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802 — http.server naming
        body, kind = _FILES.get(self.path, (b"", "text/plain"))
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args):
        return


def execute_script(page, script, *args):
    return page.evaluate(_EXECUTE_SCRIPT, [script, list(args)])


@pytest.fixture(scope="module")
def site():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}/"  # NOSONAR S5332 — local test server
    server.shutdown()
    server.server_close()


@pytest.fixture(scope="module")
def browser():
    with sync_api.sync_playwright() as driver:
        try:
            launched = driver.chromium.launch(headless=True)
        except Exception as error:  # no Chromium for Playwright here
            pytest.skip(f"Chromium cannot launch: {error!r}")
        yield launched
        launched.close()


@pytest.fixture
def page(browser, site):
    context = browser.new_context()
    context.set_default_timeout(5000)
    opened = context.new_page()
    opened.goto(site)
    yield opened
    context.close()


def _harvest(page, name):
    """The snapshot of the database ``name``; a script that never settles fails instead of blocking the test."""
    script = indexed_db.build_harvest_script(name)
    found = page.evaluate("(script) => Promise.race([(0, eval)(script),"
                          " new Promise((done) => setTimeout(() => done('never settled'), 3000))])", script)
    assert found != "never settled"
    return indexed_db.IdbSnapshot.from_dict(found)


# ---------- IndexedDB --------------------------------------------------------------------------------------

def test_a_database_that_does_not_exist_is_reported_and_not_created(page):
    snapshot = _harvest(page, "nowhere")
    assert (snapshot.exists, snapshot.stores) == (False, {})
    assert page.evaluate("async () => (await indexedDB.databases()).map((db) => db.name)") == []


def test_a_database_without_object_stores_is_empty(page):
    page.evaluate("""() => new Promise((done) => { const request = indexedDB.open('bare', 3);
        request.onsuccess = () => { request.result.close(); done(null); }; })""")
    snapshot = _harvest(page, "bare")
    assert (snapshot.exists, snapshot.version, snapshot.stores) == (True, 3, {})


def test_records_and_keys_of_every_store_are_read(page):
    page.evaluate("""() => new Promise((done) => { const request = indexedDB.open('shop', 1);
        request.onupgradeneeded = () => {
          request.result.createObjectStore('cart', {keyPath: 'id'}).put({id: 1, qty: 2});
          request.result.createObjectStore('log', {autoIncrement: true}).put('opened'); };
        request.onsuccess = () => { request.result.close(); done(null); }; })""")
    stores = _harvest(page, "shop").stores
    assert (stores["cart"].records, stores["cart"].keys) == ([{"id": 1, "qty": 2}], [1])
    assert (stores["log"].records, stores["log"].keys, stores["log"].auto_increment) == (["opened"], [1], True)


# ---------- device mocks -----------------------------------------------------------------------------------

def test_the_page_gets_the_fake_hid_device(page):
    spec = webhid.build_mock_device(1155, 22336, product_name="Probe").to_dict()
    execute_script(page, webhid.INSTALL_SCRIPT, [spec])
    names = page.evaluate("async () => (await navigator.hid.getDevices()).map((device) => device.productName)")
    assert names == ["Probe"]


def test_the_page_gets_the_fake_serial_port(page):
    execute_script(page, webserial.INSTALL_SCRIPT, {})
    page.evaluate("""async () => { const port = await navigator.serial.requestPort();
        await port.open({baudRate: 9600}); await port.writable.getWriter().write(new Uint8Array([79, 75])); }""")
    assert execute_script(page, "return window.__wr_serial__.drainOutbound();") == [[79, 75]]
    assert execute_script(page, "return window.__wr_serial__.openOpts();") == {"baudRate": 9600}


# ---------- requests the browser can refuse ------------------------------------------------------------------

@pytest.mark.parametrize("answer, registered", [
    ("Promise.reject(new Error('disabled'))", []), ("Promise.resolve()", ["outbox"])])
def test_a_sync_tag_counts_as_registered_once_the_browser_accepts_it(page, answer, registered):
    page.evaluate("async () => { await navigator.serviceWorker.register('/sw.js');"
                  " await navigator.serviceWorker.ready; }")
    page.evaluate(f"() => {{ SyncManager.prototype.register = () => {answer}; }}")
    execute_script(page, background_sync.INSTALL_SCRIPT)
    page.evaluate("""async () => { const registration = await navigator.serviceWorker.ready;
        await registration.sync.register('outbox').catch(() => null); }""")
    assert execute_script(page, "return window.__wr_bg_sync__.drainRegistered();") == registered


def _pip_events(page):
    log = pip_assert.parse_log(execute_script(page, "return window.__wr_pip__.drain();"))
    return [(event.kind, event.mode.value) for event in log.events]


def test_a_refused_picture_in_picture_request_is_no_enter(page):
    execute_script(page, pip_assert.INSTALL_SCRIPT)
    refused = page.evaluate("""async () => { const refused = [];
        await document.createElement('video').requestPictureInPicture().catch(() => refused.push('video'));
        if (window.documentPictureInPicture) {
          await documentPictureInPicture.requestWindow({width: 300}).catch(() => refused.push('document')); }
        return refused; }""")
    assert "video" in refused
    assert _pip_events(page) == []


def test_a_video_window_the_user_closes_is_an_exit(page):
    # The browser reports both ends with events on the video, whoever opened or closed the window.
    page.evaluate("""() => { HTMLVideoElement.prototype.requestPictureInPicture = function () {
        this.dispatchEvent(new Event('enterpictureinpicture', {bubbles: true}));
        return Promise.resolve({}); }; }""")
    execute_script(page, pip_assert.INSTALL_SCRIPT)
    page.evaluate("""async () => { const video = document.createElement('video');
        for (let round = 0; round < 2; round += 1) {
          await video.requestPictureInPicture();
          video.dispatchEvent(new Event('leavepictureinpicture', {bubbles: true})); } }""")
    assert _pip_events(page) == [("enter", "video"), ("exit", "video")] * 2


# ---------- pull to refresh ----------------------------------------------------------------------------------

@pytest.mark.parametrize("arguments", [[], [""], ["#missing"]])
def test_without_a_scroller_the_page_itself_is_read(page, arguments):
    page.evaluate("document.documentElement.style.overscrollBehaviorY = 'contain'")
    snapshot = pull_to_refresh.parse_snapshot(execute_script(page, pull_to_refresh.HARVEST_SCRIPT, *arguments))
    assert snapshot.overscroll_y == "contain"
    assert snapshot.scroller_height > 0


# ---------- DOM XSS taint ------------------------------------------------------------------------------------

@pytest.mark.parametrize("action, sink", [
    ("document.getElementById('x').innerHTML = value", "innerHTML"),
    ("document.getElementById('x').setAttribute('onclick', value)", "setAttribute"),
    ("document.getElementById('x').setAttribute('ONCLICK', value)", "setAttribute"),
    ("document.createElement('script').src = value", "script.src"),
    ("document.createElement('script').setAttribute('src', value)", "script.src"),
    ("document.write('<b>', value)", "document.write"),
    ("new Function('a', 'return \"' + value + '\"')", "Function"),
    ("Function('return \"' + value + '\"')", "Function"),
    ("window.eval('\"' + value + '\"')", "eval"),
])
def test_every_documented_sink_is_watched(page, action, sink):
    execute_script(page, taint.INSTALL_SCRIPT, [_CANARY])
    page.evaluate(f"(value) => {{ {action}; }}", _CANARY)
    findings = taint.parse_findings(execute_script(page, "return window.__wr_taint__.drain();"))
    assert [(finding.sink, finding.canary) for finding in findings] == [(sink, _CANARY)]


def test_the_watched_functions_still_work(page):
    execute_script(page, taint.INSTALL_SCRIPT, [_CANARY])
    assert page.evaluate("""(value) => { const script = document.createElement('script'); script.src = '/a.js';
        const box = document.getElementById('x'); box.setAttribute('title', value);
        return [script.getAttribute('src'), new URL(script.src).pathname, box.title,
                new Function('a', 'return a + 1')(1), (() => 1) instanceof Function,
                Function.prototype.bind === (() => 1).bind]; }""", _CANARY) == [
        "/a.js", "/a.js", _CANARY, 2, True, True]
    page.evaluate("document.write('<b id=b>', 'two', '</b>')")
    assert page.inner_text("#b") == "two"
    assert execute_script(page, "return window.__wr_taint__.drain();") == []


def test_selenium_can_still_run_async_scripts_on_an_instrumented_page(site):
    from selenium import webdriver
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    try:
        driver = webdriver.Chrome(options=options)
    except Exception as error:  # no Chrome or chromedriver here
        pytest.skip(f"Chrome for Selenium is not available: {error!r}")
    try:
        driver.set_script_timeout(5)
        driver.get(site)
        driver.execute_script(taint.INSTALL_SCRIPT, [_CANARY])
        assert driver.execute_async_script("arguments[arguments.length - 1](arguments[0] + 1);", 4) == 5
        assert driver.execute_script("return window.__wr_taint__.drain();") == []
    finally:
        driver.quit()
