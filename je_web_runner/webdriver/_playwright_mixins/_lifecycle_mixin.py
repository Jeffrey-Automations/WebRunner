"""瀏覽器的啟動、context 與結束 / Launching a browser, opening its contexts and quitting."""
from __future__ import annotations

from typing import Any

from je_web_runner.utils.logging.loggin_instance import web_runner_logger
from je_web_runner.webdriver._playwright_mixins._common import BROWSER_NOT_LAUNCHED, PlaywrightBackendError, recorded
from je_web_runner.webdriver._playwright_mixins._host import _PlaywrightHost


class _LifecycleMixin(_PlaywrightHost):  # pylint: disable=too-many-instance-attributes  # one session's state
    """The state of one browser session, from launch to quit.

    Finding the Playwright runtime is not here: ``PlaywrightWrapper._browser_type`` calls
    ``playwright_wrapper._require_playwright``, which other projects replace by that path.
    """

    def _reset_state(self) -> None:
        """Forget the browser, context, pages and every setting (start, and after quit)."""
        self._browser = None
        self._context = None
        self._pages: list[Any] = []
        self._page_index: int = -1
        # The merged options every new context gets (see _ContextMixin), and which
        # of them came from the current device descriptor.
        self._context_options: dict[str, Any] = {}
        self._emulation_keys: set[str] = set()
        # True for an adopted context (connect_over_cdp, launch_persistent): no rebuilds.
        self._fixed_context = False
        # Tracing options while a trace is being recorded (see _RecordingMixin), else None.
        self._trace_options: dict[str, Any] | None = None
        # Init scripts, URL blocks and the cache-off route, re-applied to every rebuilt context.
        self._init_scripts: list[str] = []
        self._blocked_urls: list[Any] = []
        self._cache_route: Any = None
        # The selected iframe (None: the page) and the dialog policy (see _ScopeMixin).
        self._frame: Any = None
        self._dialog_policy: tuple[str, str | None] | None = None
        self._dialog_pages: list[Any] = []
        self._last_dialog: dict[str, Any] | None = None

    @property
    def page(self) -> Any:
        """The current page; raises ``PlaywrightBackendError`` when no page is open."""
        if not self._pages or self._page_index < 0:
            raise PlaywrightBackendError("Playwright page not launched; call launch() first")
        return self._pages[self._page_index]

    @property
    def context(self) -> Any:
        """The browser context; raises ``PlaywrightBackendError`` before a launch."""
        if self._context is None:
            raise PlaywrightBackendError("Playwright context not started; call launch() first")
        return self._context

    @property
    def browser(self) -> Any:
        """The browser; raises ``PlaywrightBackendError`` before a launch."""
        if self._browser is None:
            raise PlaywrightBackendError(BROWSER_NOT_LAUNCHED)
        return self._browser

    @recorded(hidden=("context_options", "launch_options"))
    def launch(
        self,
        browser: str = "chromium",
        headless: bool = True,
        record_har_path: str | None = None,
        record_har_content: str = "omit",
        context_options: dict[str, Any] | None = None,
        **launch_options: Any,
    ) -> None:
        """
        啟動指定瀏覽器；可選擇於 context 開啟 HAR 錄製
        Launch the requested browser. ``context_options`` go to every context this
        wrapper creates (``user_agent``, ``viewport``, ``locale``, ``storage_state``,
        ``record_video_dir`` …); ``record_har_path`` starts HAR recording, with
        ``record_har_content`` ``"omit"`` / ``"embed"`` / ``"attach"``. Other keyword
        arguments go to ``browser_type.launch``.
        """
        web_runner_logger.info(f"playwright launch: browser={browser}, headless={headless}")
        self._browser = self._browser_type(browser).launch(headless=headless, **launch_options)
        self._context_options = dict(context_options or {})
        self._emulation_keys = set()
        if record_har_path:
            self._context_options.update({"record_har_path": record_har_path, "record_har_content": record_har_content})
        self._context = self._open_context()
        self._reset_pages(self._context.new_page())
        self._register_session()

    def _register_session(self) -> None:
        """Count the first browser as session 0 (``new_browser`` adds the next ones)."""
        if not self._sessions:
            self._sessions = [None]
            self._session_index = 0

    def _stop_runtime(self) -> None:
        if self._playwright is not None:
            self._playwright.stop()
        self._playwright = None

    def _open_context(self, storage_state: Any = None) -> Any:
        """Create a context with the merged options (plus ``storage_state`` carried from the last one)."""
        kwargs = dict(self._context_options)
        if storage_state is not None:
            kwargs["storage_state"] = storage_state
        context = self._browser.new_context(**kwargs)
        context.on("page", self._track_page)
        self._reapply_context_setup(context)
        self._restart_tracing(context)
        return context

    @recorded()
    def quit(self) -> None:
        """
        關閉所有瀏覽器並停止 Playwright
        Close every browser this wrapper opened (for ``connect_over_cdp``: disconnect,
        leaving it running; for a persistent profile: close its context), then stop
        the runtime.
        """
        web_runner_logger.info("playwright quit")
        try:
            self._close_current()
            for state in self._sessions:
                if state is not None:
                    self._restore(state)
                    self._close_current()
        finally:
            self._sessions = []
            self._session_index = -1
            self._reset_state()
            self._stop_runtime()
