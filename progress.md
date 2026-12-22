# progress.md: WebRunner

Outstanding work only. When an item is done, delete it in the same commit and add a `#done` entry to `docs/updates/` (format and query commands: `docs/updates/README.md`). No finished items, no history, no rules (rules live in `CLAUDE.md`).
Item numbers (`#n`) are never reused. Tags: [DECIDE] needs the owner's decision, [BLOCKED] waits on something else, [UNVERIFIED] observed but not confirmed.
Cross-repo and workspace items live in `D:\Codes\progress.md` (relevant here: X-6, X-12, X-13, X-27).

## Open

- **#20** Two-way bridge with AutoControl (`je_auto_control`, AutoControlGUI repo; workspace X-27), what is left: [BLOCKED: needs a desktop nobody is using, with no Jeffrey_RPA batch and no other window able to come in front of Chrome] run `test/integration_test/test_autocontrol_native_desktop.py` with `WEBRUNNER_NATIVE_DESKTOP_TESTS=1` and `je_auto_control` 0.0.225 or newer (the first release with `AC_write_secret`; the local AutoControlGUI working tree is still on an older commit and has to be pulled, or the release installed, first). `WR_ac_click_element_native`, `WR_ac_fill_native_file_dialog` and `WR_ac_assert_image_on_screen` have not yet passed on a real desktop, and `WR_ac_basic_auth` has passed there once. The test also checks the page-to-screen mapping against where AutoControl finds the same element's image.

- **#21** [UNVERIFIED] Deferred at the owner's request: do not start or resume the 24-hour acceptance without a new explicit instruction. Remaining acceptance is the full 24-hour run in `scripts/verify_issue_worker.py`, including its final container/browser gates, against unchanged sources. Interrupted evidence is retained at `D:/WebRunnerValidation/runtime-20261023/attempt-04`; any resumed run needs a fresh attempt directory. Short or interrupted runs do not substitute for full-duration acceptance.

- **#22** [DECIDE] Managed browser integration for AutoControlGUI. Completion review, skill publication, the REST service and the command line read the task's original page through `freeze_readonly()` (contract 1), verified in a real Chromium on a loopback page (AutoControlGUI `test/integrated_test/agent_browser/`, its U-20261222-20). Left, all on that side: the owner chooses where the production helper lives and its host profile (proposal in its deployment plan, section 5), then deployment and rollback; pages outside loopback and long sessions. The 24-hour acceptance stays deferred.

- **#37** [TODO] What `--backend` does not cover yet (U-20261116-33, -42, -43, -45, U-20261222-13): a list that another command runs is translated when it runs, not at load; from Playwright to Selenium, the cookie commands act on the current page instead of the context and extra headers replace instead of merge (both in the backends page); the builder rows have no Playwright-to-Selenium inverse; 54 Selenium commands have no Playwright equivalent and are refused with their reason (`utils/sel_to_pw/backend_refusals.py`).

- **#38** [BLOCKED: owner] Make the package `webrunner-runner` public (organisation, Packages, package settings, Change visibility). `0.0.99` and `latest` are pushed (U-20261222-14), but a new package starts private and there is no API for its visibility, so a pull without a login is refused. The last step of `publish_runner_image.yml` fails until then.
