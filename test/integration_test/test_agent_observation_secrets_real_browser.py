"""
``BrowserSession.observe`` leaves out text under ``[data-secret]``, on a real headless Chromium.

The page marks text in every place an observation reads it from: the body, a block, an inline
element, a button, a label, and an iframe. Skips when Playwright cannot start.
"""
import unittest

from je_web_runner.utils.agent.browser import BrowserSession

_MARKED = """<body><h1>Title</h1><p>before <b data-secret>SECRET-inline</b> after</p>
<div data-secret><p>SECRET-block</p><button id=inside>SECRET-button</button></div>
<button id=mixed>Show <span data-secret>SECRET-part</span></button>
<label for=field>Name <i data-secret>SECRET-label</i></label><input id=field>
<label data-secret for=other>SECRET-whole-label</label><input id=other placeholder=Other>
<p style="display:none">HIDDEN <b data-secret>SECRET-hidden</b></p>
<div style="visibility:hidden">INVISIBLE <b data-secret>SECRET-invisible</b></div>
<script>window.x = 'SCRIPT-TEXT'</script><p id=last>last</p></body>"""
_PLAIN = "<body><h1>Title</h1><p>one <b>two</b></p><button id=go>Go</button><p>three</p></body>"


class TestObservationSecrets(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        try:
            from playwright.sync_api import sync_playwright
            cls.playwright = sync_playwright().start()
        except Exception as error:  # pylint: disable=broad-except
            raise unittest.SkipTest(f"Playwright is not available: {error!r}") from error
        try:
            cls.browser = cls.playwright.chromium.launch(headless=True)
        except Exception as error:  # pylint: disable=broad-except
            cls.playwright.stop()
            raise unittest.SkipTest(f"Chromium cannot start: {error!r}") from error

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def observe(self, html):
        page = self.browser.new_page()
        self.addCleanup(page.close)
        page.set_content(html)
        return page, BrowserSession(page, "playwright").observe()

    def test_marked_text_is_absent_and_the_rest_stays(self):
        _page, seen = self.observe(_MARKED)
        self.assertNotIn("SECRET", str(seen))
        for text in ("HIDDEN", "INVISIBLE", "SCRIPT-TEXT"):
            self.assertNotIn(text, seen["text"])
        for text in ("Title", "before", "after", "Show", "Name", "last"):
            self.assertIn(text, seen["text"])
        names = {item["selector"]: item["text"] for item in seen["elements"]}
        self.assertEqual(names['[id="inside"]'], "")
        self.assertEqual(names['[id="mixed"]'], "Show")
        self.assertEqual(names['[id="field"]'], "Name")
        self.assertEqual(names['[id="other"]'], "Other")

    def test_marked_text_in_an_iframe_is_absent(self):
        page = self.browser.new_page()
        self.addCleanup(page.close)
        page.set_content("<iframe id=f></iframe>")
        page.frames[1].set_content(_MARKED)
        seen = BrowserSession(page, "playwright").observe()
        self.assertEqual(len(seen["frames"]), 1)
        self.assertNotIn("SECRET", str(seen))
        self.assertIn("last", seen["frames"][0]["text"])

    def test_a_page_without_marks_keeps_plain_inner_text_and_is_not_changed(self):
        page, seen = self.observe(_PLAIN)
        self.assertEqual(seen["text"], page.evaluate("document.body.innerText"))
        marked, _seen = self.observe(_MARKED)
        before = marked.content()
        BrowserSession(marked, "playwright").observe()
        self.assertEqual(marked.content(), before)


if __name__ == "__main__":
    unittest.main()
