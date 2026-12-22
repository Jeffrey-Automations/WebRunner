Browser internals
=================

Direct access to parts of the browser that normal commands do not reach. Function names are relative to
``je_web_runner.utils``.

.. list-table::
   :header-rows: 1
   :widths: 24 38 38

   * - Topic
     - Commands
     - Notes
   * - DevTools (CDP)
     - ``WR_cdp``, ``WR_execute_cdp_cmd``, ``WR_pw_cdp``
     - Chromium only. Refused when the script gate is closed. The ``Network`` domain is enabled for the
       settings that need it, such as ``Network.setExtraHTTPHeaders``.
   * - Storage
     - ``WR_local_storage_*``, ``WR_session_storage_*``, ``WR_indexed_db_drop``
     - The same names exist with ``WR_pw_``
   * - Service workers
     - ``WR_sw_unregister``, ``WR_sw_clear_caches``, ``WR_sw_bypass``
     - The same names exist with ``WR_pw_``
   * - Console and network
     - ``WR_event_capture_start``, ``WR_console_messages``, ``WR_network_responses``
     - Selenium needs a browser started with ``enable_bidi``
   * - Shadow DOM
     - ``WR_shadow_query``, ``WR_pw_shadow_query``
     - Selectors of the hosts, from the outside in, then one inside the last shadow root
   * - Frames
     - ``WR_iframe_switch_chain``, ``WR_pw_switch_to_frame``
     - Nested frames in one step
   * - Files
     - ``WR_upload_file``, ``WR_wait_for_download``, ``WR_pw_download``
     - Set ``WR_set_download_directory`` first on Selenium
   * - Extensions
     - ``WR_chrome_options_with_extension``, ``WR_pw_launch_persistent``
     - Chromium
   * - Passkeys
     - ``WR_webauthn_enable``, ``WR_webauthn_add_credential``
     - A virtual authenticator, Chromium only

Devices, places and tabs
------------------------

.. list-table::
   :header-rows: 1
   :widths: 48 52

   * - Function or command
     - Use
   * - ``WR_emulate_device``, ``WR_pw_emulate``
     - Behave like a named phone or tablet; ``WR_list_devices`` prints the names
   * - ``device_emulation.presets.apply_to_chrome_options(options, name)``
     - The same for Chrome options you build yourself
   * - ``WR_geo_locale_apply``
     - Set location, time zone and language together
   * - ``multi_tab.choreographer.TabChoreographer()`` (``WR_multi_tab_*``)
     - Give tabs names and switch by name. Selenium only.

Recording and comparing
-----------------------

.. list-table::
   :header-rows: 1
   :widths: 48 52

   * - Function or class
     - Use
   * - ``cdp_tap.tap.CdpRecorder(path).attach(driver)``, ``CdpReplayer``
     - Write every CDP call to a file and play it back
   * - ``cross_browser.parity.diff_runs(runs)``, ``assert_parity(report)``
     - Compare the results of several browsers
   * - ``state_diff.diff.capture_state(driver)``, ``diff_states(before, after)``
     - What changed in cookies and storage
   * - ``storybook.visual_snapshots.capture_story_snapshots(...)``
     - A screenshot of each story, compared with a baseline
   * - ``dom_traversal.shadow_pierce.find_first(driver, selector)``
     - Search through all open shadow roots

CDP and BiDi from Python
------------------------

``CDPEventListener`` receives DevTools events in the background. It needs ``websocket-client``:

.. code-block:: python

    from je_web_runner import CDPEventListener

    with CDPEventListener.from_driver(driver) as listener:
        listener.on("Fetch.requestPaused", on_paused)
        listener.send("Fetch.enable", {"patterns": [{"urlPattern": "*"}]})

``record_trace`` writes a performance trace that opens in the DevTools Performance panel:

.. code-block:: python

    from je_web_runner import record_trace

    record_trace(driver, "perf.json", categories=["devtools.timeline", "loading"], duration=10.0)

Network handlers through W3C BiDi work on Chrome, Edge and Firefox. Start the browser with ``enable_bidi=True``:

.. code-block:: python

    from je_web_runner import bidi_add_request_handler, bidi_clear_network_handlers

    bidi_add_request_handler(driver, lambda request: print(request.url))
    bidi_clear_network_handlers(driver)
