Checks and mocks by theme
=========================

WebRunner contains many small libraries. Each one checks or replaces a single thing, and you import only what you need. This
page lists the ones that have no chapter of their own.

Import the functions from the theme named with each table. When several libraries use the same name, the theme puts the
library's name in front, as in ``notifications_audit_parse_log``. You can also import from the module inside the library's
package in ``je_web_runner.utils``, as the example below does.

Most libraries have commands for action files too, which start with the library's name:
``WR_notifications_audit_install``, for example. ``docs/reference/command_reference.md`` lists them.

.. contents:: On this page
   :local:
   :depth: 1

How to use one
--------------

Many work in three steps: put a script in the page, use the page, then read and check what the script recorded.

.. code-block:: python

    from je_web_runner import get_webdriver_manager
    from je_web_runner.utils.notifications_audit.audit import (
        HARVEST_SCRIPT, assert_no_prompt_without_gesture, build_install_script, parse_log,
    )

    wrapper = get_webdriver_manager("chrome").webdriver_wrapper
    wrapper.add_script_to_evaluate_on_new_document(build_install_script())
    wrapper.to_url("https://example.com")

    log = parse_log(wrapper.execute_script(HARVEST_SCRIPT))
    assert_no_prompt_without_gesture(log)

The parsing and checking functions need no browser. You can use them with data from anywhere.

A check that fails raises the library's own exception, a subclass of ``WebRunnerException``.

Browser features
----------------

Import from ``je_web_runner.api.web_platform``.

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Library
     - Use
   * - ``websocket_assert``
     - Record WebSocket messages; check count, content, JSON shape and replies
   * - ``sse_assert``
     - Read a Server-Sent Events stream; check count, data and rising ids
   * - ``webtransport_assert``
     - Record WebTransport datagrams and streams
   * - ``webrtc_assert``
     - Check the state, tracks and packet loss of a WebRTC connection
   * - ``indexed_db_explorer``
     - Read an IndexedDB database; check stores and records; compare two states
   * - ``storage_buckets``
     - Check that Storage Buckets are separate and durable
   * - ``cookie_store_api``
     - Read cookies and change events through ``cookieStore``
   * - ``file_system_access``
     - Replace the file pickers and record what the page writes
   * - ``cross_tab_sync``
     - Check that a change in one tab reaches the others
   * - ``web_locks``
     - Check how several tabs share a Web Lock
   * - ``notifications_audit``
     - Check when a page asks for notification permission and what it shows
   * - ``web_push_assert``
     - Check a push subscription and the notification it shows
   * - ``background_sync_assert``
     - Check registration, retries and the last chance of Background Sync
   * - ``speculation_rules``
     - Check which pages are prefetched or prerendered, and that nothing runs twice
   * - ``popover_assert``
     - Check opening and closing of ``<dialog>`` and popovers
   * - ``view_transitions``
     - Check the duration and layout shift of view transitions
   * - ``wake_lock_assert``
     - Find wake locks that were not released or not taken again
   * - ``pip_assert``
     - Check entering, leaving and size of picture-in-picture
   * - ``web_share_assert``
     - Record ``navigator.share`` calls; check the fallback
   * - ``compression_streams``
     - Check that compressed data comes back unchanged, and its ratio
   * - ``compute_pressure``
     - Send fake load states; check how the page reacts
   * - ``time_freezer``
     - Freeze or slow down the clock of the page
   * - ``speech_api_assert``
     - Replace speech output and recognition; check what was said
   * - ``webgpu_pixel_verify``
     - Read pixels from a WebGPU canvas and compare them
   * - ``webcodecs_assert``
     - Check codec, size, key frames and frame rate of WebCodecs chunks
   * - ``webhid_mock``
     - A fake WebHID device
   * - ``webusb_mock``
     - A fake WebUSB device
   * - ``webserial_mock``
     - A fake Web Serial port
   * - ``webauthn_mock``
     - Fixed passkey answers for ``navigator.credentials``
   * - ``credential_management``
     - Fake saved passwords and federated logins
   * - ``payment_request_assert``
     - Fake payment sheet; check amounts, currency and completion
   * - ``three_d_secure_flow``
     - Check the paths of a 3-D Secure payment

Security and privacy checks
---------------------------

Import from ``je_web_runner.api.audit``.

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Library
     - Use
   * - ``mixed_content_audit``
     - Find HTTP resources on HTTPS pages
   * - ``clickjacking_audit``
     - Check whether other sites can frame the page
   * - ``open_redirect_detector``
     - Try redirect parameters with addresses of another host
   * - ``sri_verify``
     - Check the ``integrity`` hashes of scripts and styles
   * - ``coop_coep_audit``
     - Check the headers that ``crossOriginIsolated`` needs
   * - ``cors_matrix``
     - Try CORS requests from several origins
   * - ``csp_violation_parser``
     - Read CSP violation reports
   * - ``hsts_preload_audit``
     - Check whether HSTS meets the preload list's rules
   * - ``tls_cipher_audit``
     - Check the TLS version, cipher and certificate of a server
   * - ``cookie_scope_abuse``
     - Find session cookies with a wide scope or missing flags
   * - ``cookie_chips_audit``
     - Check partitioned third-party cookies
   * - ``dom_xss_taint``
     - Follow input from the page to dangerous DOM calls
   * - ``oauth_pkce_replay``
     - Check that a used OAuth state or PKCE verifier is refused
   * - ``token_leak_detector``
     - Find tokens and keys in HAR files, logs and responses
   * - ``consent_audit``
     - Find cookies set before consent or after refusal
   * - ``pii_in_screenshot``
     - Find personal data in screenshots
   * - ``sbom_diff``
     - Compare two CycloneDX SBOM files
   * - ``webhook_signature_verify``
     - Check GitHub, Stripe, Slack and generic webhook signatures

Performance
-----------

Import from ``je_web_runner.api.performance``.

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Library
     - Use
   * - ``inp_tracker``
     - Measure Interaction to Next Paint
   * - ``long_animation_frame``
     - Find slow animation frames and the scripts behind them
   * - ``hydration_check``
     - Find differences between server and client HTML
   * - ``hydration_streaming``
     - Check when each part of a streamed page arrives
   * - ``bundle_budget``
     - Limit the size of scripts, styles, images and fonts
   * - ``bundle_diff_pr``
     - Compare the bundles of two builds
   * - ``third_party_budget``
     - Limit requests, size and blocking time of other vendors
   * - ``third_party_block_test``
     - Check that the page works when a vendor is blocked
   * - ``lcp_image_audit``
     - Check that the largest image is loaded early
   * - ``font_loading_strategy``
     - Check how fonts load and what is shown before
   * - ``resource_hints_audit``
     - Find unused or wrong ``preload`` and ``preconnect`` hints
   * - ``critical_css_audit``
     - Check inline CSS and style sheets that block rendering
   * - ``lighthouse_regression``
     - Compare Lighthouse scores with a baseline
   * - ``memory_pressure_emulate``
     - Run with little memory or a slow CPU

API testing
-----------

Import from ``je_web_runner.api.api_testing``.

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Library
     - Use
   * - ``graphql_n_plus_1``
     - Find N+1 queries behind a GraphQL request
   * - ``grpc_tester``
     - Record gRPC calls; read and write gRPC-Web messages
   * - ``grpc_streaming_assert``
     - Check the messages of a gRPC stream
   * - ``idempotency_check``
     - Send a request twice and compare the results
   * - ``pagination_audit``
     - Read all pages; find duplicates, loops and wrong order
   * - ``rate_limit_assert``
     - Check 429 answers and the rate limit headers
   * - ``openapi_drift``
     - Compare a running API with its OpenAPI description
   * - ``openapi_to_e2e``
     - Write action files from an OpenAPI description
   * - ``har_to_openapi``
     - Draft an OpenAPI description from a HAR file
   * - ``api_version_compat``
     - Check that an old client still works with a new server

Mail, push and messages
-----------------------

Import from ``je_web_runner.api.messaging``.

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Library
     - Use
   * - ``email_render``
     - Fetch test mail and take screenshots of it
   * - ``email_deliverability``
     - Check SPF, DKIM, DMARC and unsubscribe headers
   * - ``inbox_render_outlook``
     - Find HTML that Outlook, Gmail or Apple Mail cannot show
   * - ``push_delivery``
     - Check the size and fields of FCM and APNs messages
   * - ``otp_interceptor``
     - Wait for a one-time code by mail or SMS
   * - ``webhook_receiver``
     - A local server that receives webhooks during a test
   * - ``mq_assert``
     - Check messages published to a queue
   * - ``slack_digest``
     - Build a summary for Slack or Teams

Accessibility and languages
---------------------------

Import from ``je_web_runner.api.accessibility_i18n``.

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Library
     - Use
   * - ``screen_reader_runner``
     - Read the page in the order of a screen reader; find elements without a name
   * - ``wcag22_touch_target``
     - Find targets that are too small (WCAG 2.2, 2.5.8)
   * - ``forced_colors_mode``
     - Check dark mode, reduced motion and forced colours
   * - ``rtl_layout_verify``
     - Check right-to-left layouts
   * - ``pseudo_localization``
     - Find texts that were not made translatable
   * - ``number_currency_locale``
     - Check number, currency and date formats
   * - ``dst_boundary_test``
     - Find missing or repeated hours when the clocks change
   * - ``ocr_assert``
     - Check text inside pictures and canvases
   * - ``visual_ai``
     - Compare pictures by perceptual hash

Mobile web
----------

Import from ``je_web_runner.api.mobile_pwa``.

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Library
     - Use
   * - ``touch_gesture``
     - Build tap, swipe, pinch and long-press gestures
   * - ``viewport_audit``
     - Check the viewport tag, safe areas and zooming
   * - ``virtual_keyboard``
     - Check that a focused field stays visible above the keyboard
   * - ``pull_to_refresh``
     - Check a pull-to-refresh handler

Language models
---------------

Import from ``je_web_runner.api.ai``.

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Library
     - Use
   * - ``rag_grounding_assert``
     - Check that an answer is supported by its sources
   * - ``hallucination_probe``
     - Ask questions with known answers and count wrong ones
   * - ``tool_call_assert``
     - Check the names, order and arguments of tool calls
   * - ``streaming_chat_assert``
     - Check the first-token time and the gaps of a streamed answer
   * - ``prompt_injection_scanner``
     - Try known attack prompts and look for leaks
   * - ``prompt_drift_monitor``
     - Compare answers with a saved baseline
   * - ``llm_token_cost_tracker``
     - Count tokens and cost for each test
   * - ``multimodal_qa``
     - Ask a vision model about a screenshot
   * - ``failure_triage``
     - Ask for the likely cause of a failure, with evidence
   * - ``failure_narrator``
     - Describe a failure in plain words
   * - ``failure_auto_tag``
     - Tag a failure: timeout, locator, script error
   * - ``locator_hardener``
     - Find weak locators and ask for better ones
   * - ``test_auto_repair``
     - Suggest a repair from a failure and the code change
   * - ``edge_case_generator``
     - Suggest unusual variants of a test
   * - ``story_to_actions``
     - Draft an action file from a user story
   * - ``exploratory_ai``
     - Explore a page step by step and collect errors
   * - ``test_self_describe``
     - Describe an action file as Given / When / Then
   * - ``test_dedup_ai``
     - Find tests that do the same
   * - ``walkthrough_docs``
     - Write step-by-step instructions from a run
   * - ``pr_title_generator``
     - Suggest a title for a pull request

Managing a test suite
---------------------

Import from ``je_web_runner.api.governance``.

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Library
     - Use
   * - ``flake_detector``
     - Score unstable tests and set them aside
   * - ``quarantine_age_report``
     - Show how long tests have been set aside
   * - ``flakiness_graveyard``
     - Keep a history of tests set aside, returned and removed
   * - ``bug_repro_stability``
     - Repeat a failure to see how often it happens
   * - ``git_bisect_flake``
     - Find the commit that made a test fail
   * - ``repro_minimizer``
     - Shorten a failing action list to the steps that matter
   * - ``mutation_testing``
     - Change a test on purpose to see whether it notices
   * - ``failure_cluster_dbscan``
     - Group similar failure messages
   * - ``pr_risk_score``
     - Rate the risk of a pull request from 0 to 100
   * - ``pre_merge_gate_dsl``
     - Rules that decide whether a change may be merged
   * - ``commit_msg_trigger``
     - Read instructions such as ``[skip ci]`` from a commit message
   * - ``test_scheduler``
     - Choose the most useful tests for a time limit
   * - ``test_roi_scorer``
     - Compare what a test finds with what it costs
   * - ``test_cost_estimator``
     - Estimate machine time, cost and CO₂
   * - ``sla_tracker``
     - Count how many runs finish in time
   * - ``test_debt_dashboard``
     - List skipped tests and open notes
   * - ``test_owners_map``
     - Find the owner of a test from ``CODEOWNERS``
   * - ``test_blame_owner``
     - The same, with Git history as a fallback
   * - ``test_categorizer``
     - Tag tests by the commands they use
   * - ``test_naming_lint``
     - Check the names of tests
   * - ``test_dup_dry``
     - Find repeated steps in action files
   * - ``action_refactor_suggester``
     - Suggest improvements to an action file
   * - ``snapshot_diff_approval``
     - Accept or reject changed snapshots

Running and isolating tests
---------------------------

Import from ``je_web_runner.api.orchestration``.

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Library
     - Use
   * - ``persona_runner``
     - Run the same tests for several kinds of user
   * - ``flag_matrix``
     - Run combinations of feature flags
   * - ``chaos_hooks``
     - Go offline, slow down or reload during a test
   * - ``db_snapshot``
     - Undo database changes after each test

Finding causes
--------------

Import from ``je_web_runner.api.diagnostics``.

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Library
     - Use
   * - ``otel_bridge``
     - Send a trace id with every browser request
   * - ``backend_log_correlator``
     - Fetch the server logs of a trace id
   * - ``console_error_budget``
     - Limit JavaScript errors in the console

Browser and files
-----------------

Import from ``je_web_runner.api.platform``.

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Library
     - Use
   * - ``chrome_profile``
     - Work on a copy of a Chrome profile
   * - ``download_verify``
     - Check downloaded PDF, CSV, Excel and JSON files
   * - ``locator_health``
     - Rate all locators of a project

Tools
-----

Import from ``je_web_runner.api.tooling``.

.. list-table::
   :header-rows: 1
   :widths: 32 68

   * - Library
     - Use
   * - ``live_dashboard``
     - One page with runs, flaky tests and locators
   * - ``session_to_test``
     - Turn a recorded user session into an action file

See also
--------

* :doc:`../api_reference/api_reference` has the functions of each library.
* ``docs/reference/utils_index.md`` in the repository lists all libraries, including those with a chapter of their own.
