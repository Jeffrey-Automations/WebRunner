# docs/updates: update log index

`progress.md` holds only work that is **not done yet**. Everything that *was* done (what changed, measured numbers, decisions, snapshots) is recorded here: **one batch file per month**, one entry per piece of work, each entry with a fixed-format ID and tags, and one row per entry in the index below.

> No TODOs here. If an entry mentions something still open, it only points to it (e.g. "open item: `progress.md` #3"); the item itself lives in `progress.md`.

## How to query

Run from the repository root:

| To find | Command |
|---|---|
| every entry, one line each | `rg -n "^## U-2" docs/updates` |
| entries of one type | `rg -n "^## U-2.*#done" docs/updates` |
| entries with a topic tag | `rg -n "^## U-2.*#<tag>" docs/updates` |
| one day or one month | `rg -n "^## U-202609" docs/updates` |
| the full text of one entry | `rg -n -A 60 "^## U-20260922-01" docs/updates` |
| any keyword | `rg -n "keyword" docs/updates` |

Without `rg`: `git grep -n "^## U-2" -- docs/updates`, or in PowerShell `Select-String -Path docs/updates/*.md -Pattern '^## U-2'`.

## Entry format

```markdown
## U-YYYYMMDD-NN · YYYY-MM-DD · one-line title · #type #topic

- **What**: ...
- **Result / numbers**: ...
- **Files**: `path` ...
- **Evidence**: commit, file:line, link ...
- **Open items**: none / see `progress.md` ...
```

- **ID**: `U-` + date + two-digit sequence for that day. IDs are never renumbered or reused, so code comments and other documents can cite them.
- **Type tag** (exactly one): `#done` finished `progress.md` item, `#snapshot` measurement or inventory, `#decision`, `#incident`, `#migration`, `#docs`, `#release`.
- Topic tags are free-form (`#mcp`, `#wayland`, ...).
- Keep conclusions, numbers, files and evidence; drop the reasoning trail and dead ends.

## Batch rules

1. One file per month: `docs/updates/YYYY-MM.md`. Append new entries at the end.
2. Over about 800 lines, continue in `YYYY-MM-b.md` (then `-c`) and list it in the batch table below.
3. **Claim the ID under a lock.** Several sessions may write this log at the same time (for example parallel autonomous runs), and without a lock two of them pick the same number:
   1. `mkdir docs/updates/.id-lock`. Creating a directory is atomic, so only one writer succeeds. If it already exists, someone else is claiming: wait a few seconds and retry. A lock older than 10 minutes is stale and may be removed.
   2. Find the day's last number with `rg -n "^## U-YYYYMMDD" docs/updates` and write the heading line and the index row.
   3. `rmdir docs/updates/.id-lock`, then fill in the body. Git never tracks the empty lock directory.
   4. Before committing, `rg -c "^## U-<your ID>" docs/updates` must report one match in total. If not, renumber your entry under the lock and fix its index row. Whoever merges a branch renumbers entries that reuse an ID.
4. **One line per index row**: title only (about 60 characters), no summary.
5. Never rewrite a recorded entry. Correct it with a new `#decision` or `#incident` entry and add "→ corrected in U-..." to the old one.

## When a `progress.md` item is done

In the same commit: delete the item from `progress.md`, add a `#done` entry here that names it, and add its index row.

---

## Index (newest first)

| ID | Date | Title | Tags | Batch |
|---|---|---|---|---|
| U-20261223-03 | 2026-12-23 | A synthetic check that is down from the start alerts | #fix #monitoring #cross-project | [2026-12](2026-12.md) |
| U-20261223-02 | 2026-12-23 | Settle the SonarCloud findings of the release pull request | #fix #ci #security #quality #done | [2026-12](2026-12.md) |
| U-20261223-01 | 2026-12-23 | Record what is left when Firefox loses its window, and let the executor script fail | #test #ci #firefox #incident | [2026-12](2026-12.md) |
| U-20261222-17 | 2026-12-22 | The runner image can be pulled without a login | #docker #kubernetes #release #decision #done | [2026-12](2026-12.md) |
| U-20261222-16 | 2026-12-22 | Let two integration scripts fail when their browser commands do | #fix #test #ci #done | [2026-12](2026-12.md) |
| U-20261222-15 | 2026-12-22 | Translate files between the backends without a silent change of meaning, in both directions | #done #fix #backends #selenium #playwright | [2026-12](2026-12.md) |
| U-20261222-14 | 2026-12-22 | Publish the runner image of every stable release | #ci #docker #kubernetes #release #done | [2026-12](2026-12.md) |
| U-20261222-13 | 2026-12-22 | Make the network settings work on Selenium; same cookie and header scope on both backends | #fix #backends #selenium #playwright #cdp #done | [2026-12](2026-12.md) |
| U-20261222-12 | 2026-12-22 | Settle the remaining SonarCloud findings of the tests and a test that expired | #fix #test #quality #done | [2026-12](2026-12.md) |
| U-20261222-11 | 2026-12-22 | Stop the watch-process test from losing its worker to a half-second lease | #done #tests #ci | [2026-12](2026-12.md) |
| U-20261222-10 | 2026-12-22 | Add an introduction video and pictures to the READMEs and the manual | #docs #media #done | [2026-12](2026-12.md) |
| U-20261222-09 | 2026-12-22 | Put the failure picture and the compared values at the failed step | #fix #report #done | [2026-12](2026-12.md) |
| U-20261222-08 | 2026-12-22 | Fix the issue worker after the rename, a flaky browser test and the SonarCloud findings | #fix #quality #test #done | [2026-12](2026-12.md) |
| U-20261222-07 | 2026-12-22 | Close the open findings of the code review | #security #fix #test #done | [2026-12](2026-12.md) |
| U-20261222-06 | 2026-12-22 | Put every step in the reports | #fix #test #done | [2026-12](2026-12.md) |
| U-20261222-05 | 2026-12-22 | Rewrite the manual and the three READMEs | #docs #done | [2026-12](2026-12.md) |
| U-20261222-04 | 2026-12-22 | Make every locator spelling work on Selenium | #fix #test #done | [2026-12](2026-12.md) |
| U-20261222-03 | 2026-12-22 | Move the Playwright lifecycle into a mixin and clear the type errors | #refactor #quality #test #done | [2026-12](2026-12.md) |
| U-20261222-02 | 2026-12-22 | Fix the page scripts that failed in a real browser | #fix #test #done | [2026-12](2026-12.md) |
| U-20261222-01 | 2026-12-22 | Fix the library functions that gave a wrong answer or a wrong error | #fix #security #refactor #done | [2026-12](2026-12.md) |
| U-20261216-03 | 2026-12-16 | Keep the --report base and the --lint and --format targets inside the working directory | #fix #security | [2026-12](2026-12.md) |
| U-20261216-02 | 2026-12-16 | Settle the SonarCloud findings left on the dev to main pull request | #fix #quality | [2026-12](2026-12.md) |
| U-20261216-01 | 2026-12-16 | Keep file paths of config, init, schema and report merge inside the working directory | #fix #security #quality | [2026-12](2026-12.md) |
| U-20261126-01 | 2026-11-26 | Leave text under data-secret out of agent observations | #fix #security #agent | [2026-11](2026-11.md) |
| U-20261116-48 | 2026-11-16 | Settle the 89 library observations: fix the real ones with a failing test first | #fix #quality #security #done | [2026-11](2026-11.md) |
| U-20261116-47 | 2026-11-16 | Fence MCP runs to their root for writes; report writers fail on a failed write | #fix #security #mcp #reports | [2026-11](2026-11.md) |
| U-20261116-46 | 2026-11-16 | Use the downloaded driver; fail option builders and element screenshots properly | #fix #webdriver | [2026-11](2026-11.md) |
| U-20261116-45 | 2026-11-16 | Run the library commands on either backend | #feature #backends #playwright | [2026-11](2026-11.md) |
| U-20261116-44 | 2026-11-16 | Remove the duplicated blocks; Pylint, mypy and flake8 report nothing | #quality #lint #typing #fix #done | [2026-11](2026-11.md) |
| U-20261116-43 | 2026-11-16 | Fail a run whose report was not written; add the Playwright lookup twins | #fix #cli #feature #playwright #done | [2026-11](2026-11.md) |
| U-20261116-42 | 2026-11-16 | Translate the commands the flow example uses; run it on both backends | #feature #backends #fix | [2026-11](2026-11.md) |
| U-20261116-41 | 2026-11-16 | Clear Pylint except for duplicated blocks | #quality #lint #docs | [2026-11](2026-11.md) |
| U-20261116-40 | 2026-11-16 | Run the composite action and the runner image in a workflow | #ci #verification | [2026-11](2026-11.md) |
| U-20261116-39 | 2026-11-16 | Correct the note on MCP reports; state where the expansion plan stands | #correction #status | [2026-11](2026-11.md) |
| U-20261116-38 | 2026-11-16 | Check arguments in the schema; add failure bundles, file isolation and recorded assertions | #feature #schema #cli #recorder #fix | [2026-11](2026-11.md) |
| U-20261116-37 | 2026-11-16 | Clear the Sphinx warnings and give Pylint the project line limit | #quality #docs #lint | [2026-11](2026-11.md) |
| U-20261116-36 | 2026-11-16 | Offer MCP resources, prompts and three authoring tools | #feature #mcp #done | [2026-11](2026-11.md) |
| U-20261116-35 | 2026-11-16 | Add a composite GitHub Action, a runner container file and a default runner image name | #feature #ci #k8s | [2026-11](2026-11.md) |
| U-20261116-34 | 2026-11-16 | Add a pytest plugin, command plugins and console scripts for the servers | #feature #pytest #plugins #packaging | [2026-11](2026-11.md) |
| U-20261116-33 | 2026-11-16 | Run one action file on either backend with --backend | #feature #cli #backends #done | [2026-11](2026-11.md) |
| U-20261116-32 | 2026-11-16 | Add --step and WR_breakpoint | #feature #cli #flow | [2026-11](2026-11.md) |
| U-20261116-31 | 2026-11-16 | Record navigation, keys and selects; emit commands that replay | #feature #recorder #fix | [2026-11](2026-11.md) |
| U-20261116-30 | 2026-11-16 | Give the action JSON language server hover, cursor-aware completion, formatting and byte framing | #feature #lsp #fix | [2026-11](2026-11.md) |
| U-20261116-29 | 2026-11-16 | Fix the Playwright clock unit and where type_text types | #fix #playwright | [2026-11](2026-11.md) |
| U-20261116-28 | 2026-11-16 | Clear the type and lint debt of the utils subpackages | #quality #typing #lint | [2026-11](2026-11.md) |
| U-20261116-27 | 2026-11-16 | Clear the type and lint debt of the Selenium and Playwright wrappers | #quality #typing #webdriver | [2026-11](2026-11.md) |
| U-20261116-26 | 2026-11-16 | Async lists get their own variables, file, fail-fast and retries (closes #28) | #done #executor #async #flow | [2026-11](2026-11.md) |
| U-20261116-25 | 2026-11-16 | Library leads reported while the adapters were written | #snapshot #quality | [2026-11](2026-11.md) |
| U-20261116-24 | 2026-11-16 | Adapter commands: every utils subpackage reachable from action files (closes #30) | #done #executor #commands | [2026-11](2026-11.md) |
| U-20261116-23 | 2026-11-16 | utils index went stale when utils/cli gained a module | #incident #ci #docs | [2026-11](2026-11.md) |
| U-20261116-22 | 2026-11-16 | Shared locator file: logical names for elements (closes #29) | #done #cli #locators | [2026-11](2026-11.md) |
| U-20261116-21 | 2026-11-16 | JUnit suites per action file with times; --report-format; --merge-reports | #feature #cli #report | [2026-11](2026-11.md) |
| U-20261116-20 | 2026-11-16 | depends_on runs in the pool by level; fail-fast in the pools; --format and export flags | #feature #cli | [2026-11](2026-11.md) |
| U-20261116-19 | 2026-11-16 | Linter checks an action's arguments against its command's signature | #feature #linter | [2026-11](2026-11.md) |
| U-20261116-18 | 2026-11-16 | meta.dataset and --dataset: run an action file once per row | #feature #cli #flow #data | [2026-11](2026-11.md) |
| U-20261116-17 | 2026-11-16 | Directory runs had no defined file order outside Windows | #incident #ci #cli | [2026-11](2026-11.md) |
| U-20261116-16 | 2026-11-16 | Example files under parts/ were ignored by git and never committed | #incident #ci #examples | [2026-11](2026-11.md) |
| U-20261116-15 | 2026-11-16 | Project configuration file and CLI flags --var, --env, --fail-fast, --lint, --init | #feature #cli #config | [2026-11](2026-11.md) |
| U-20261116-14 | 2026-11-16 | Example: the action-file language against local pages | #docs #examples #flow | [2026-11](2026-11.md) |
| U-20261116-13 | 2026-11-16 | A failure the action list handled is not a failure in the reports | #bugfix #executor #report #flow | [2026-11](2026-11.md) |
| U-20261116-12 | 2026-11-16 | Linter and validator read the actions inside blocks | #feature #linter #flow | [2026-11](2026-11.md) |
| U-20261116-11 | 2026-11-16 | File meta: setup, teardown, vars, skip, retries; fail-fast | #feature #executor #flow | [2026-11](2026-11.md) |
| U-20261116-10 | 2026-11-16 | WR_call_file: run another action file with parameters | #feature #executor #flow | [2026-11](2026-11.md) |
| U-20261116-09 | 2026-11-16 | Control flow in action files: WR_if, loops, WR_try, WR_retry_block | #feature #executor #flow | [2026-11](2026-11.md) |
| U-20261116-08 | 2026-11-16 | Dev workflow failed three pushes on a fake process pool | #incident #ci #tests | [2026-11](2026-11.md) |
| U-20261116-07 | 2026-11-16 | Action variables: WR_set_var, WR_capture and ${name} placeholders | #feature #executor #flow | [2026-11](2026-11.md) |
| U-20261116-06 | 2026-11-16 | Correct four statements the code no longer matched | #docs | [2026-11](2026-11.md) |
| U-20261116-05 | 2026-11-16 | Register the commands md_authoring and the action templates emit | #bugfix #executor #authoring | [2026-11](2026-11.md) |
| U-20261116-04 | 2026-11-16 | --report turns recording on for the run | #bugfix #cli #report | [2026-11](2026-11.md) |
| U-20261116-03 | 2026-11-16 | Directory runs find action files in subdirectories | #bugfix #cli | [2026-11](2026-11.md) |
| U-20261116-02 | 2026-11-16 | Language server no longer crashes on lint findings | #bugfix #lsp | [2026-11](2026-11.md) |
| U-20261116-01 | 2026-11-16 | Plan the next expansion as progress items #28 to #32 | #decision #planning | [2026-11](2026-11.md) |
| U-20261102-02 | 2026-11-02 | Require Python 3.11 so every install gets Pillow 13 | #done #deps #security #ci | [2026-11](2026-11.md) |
| U-20261102-01 | 2026-11-02 | Raise the Pillow floor to 13.0.0 through je_auto_control 1.1.0 | #done #deps #security | [2026-11](2026-11.md) |
| U-20261101-02 | 2026-11-01 | Install the issue-worker image's review tools as wheels only | #bugfix #security #docker | [2026-11](2026-11.md) |
| U-20261101-01 | 2026-11-01 | Patch the dependencies named in Dependabot security alerts | #bugfix #deps #security #ci | [2026-11](2026-11.md) |
| U-20261025-01 | 2026-10-25 | Retain original managed context for permanent read-only review | #done #agent #verification | [2026-10-b](2026-10-b.md) |
| U-20261024-12 | 2026-10-24 | Record isolated helper runtime-inspection contract | #done #agent #integration | [2026-10-b](2026-10-b.md) |
| U-20261024-11 | 2026-10-24 | Record rooted AutoControl transfer consumer | #done #agent #integration | [2026-10-b](2026-10-b.md) |
| U-20261024-10 | 2026-10-24 | Add owned bounded browser transfers | #done #agent #transfers | [2026-10-b](2026-10-b.md) |
| U-20261024-08 | 2026-10-24 | Record AutoControl managed-session consumer binding | #done #agent #integration | [2026-10-b](2026-10-b.md) |
| U-20261024-07 | 2026-10-24 | Add isolated managed browser sessions | #done #agent #scope | [2026-10-b](2026-10-b.md) |
| U-20261024-06 | 2026-10-24 | Fence owned browser network destinations | #done #agent #scope | [2026-10-b](2026-10-b.md) |
| U-20261024-05 | 2026-10-24 | Defer full-duration acceptance at owner request | #decision #issues #acceptance | [2026-10](2026-10.md) |
| U-20261024-04 | 2026-10-24 | Pass both-source real local delivery and review acceptance | #snapshot #issues #runtime #acceptance | [2026-10](2026-10.md) |
| U-20261024-03 | 2026-10-24 | Expose applied diffs and historical baseline in coding feedback | #snapshot #issues #coding | [2026-10](2026-10.md) |
| U-20261024-02 | 2026-10-24 | Bind evidence names and cancel changed analysis jobs | #snapshot #issues #acceptance | [2026-10](2026-10.md) |
| U-20261024-01 | 2026-10-24 | Ground local coding actions and recover malformed edits | #snapshot #issues #runtime #fix | [2026-10](2026-10.md) |
| U-20261023-12 | 2026-10-23 | Verify real container isolation and browser acceptance | #snapshot #issues #runtime | [2026-10](2026-10.md) |
| U-20261023-11 | 2026-10-23 | Require observed runtime failures and same-PR local acceptance | #snapshot #issues #acceptance | [2026-10](2026-10.md) |
| U-20261023-10 | 2026-10-23 | Intake quality and local delivery history | #done #issues #triage #metrics | [2026-10](2026-10.md) |
| U-20261023-09 | 2026-10-23 | Requirement plans and browser acceptance | #done #issues #acceptance #browser | [2026-10](2026-10.md) |
| U-20261023-08 | 2026-10-23 | Durable same-PR review revisions | #done #issues #review | [2026-10](2026-10.md) |
| U-20261023-07 | 2026-10-23 | Issue worker readiness and Windows operations | #done #issues #operations #tests | [2026-10](2026-10.md) |
| U-20261023-06 | 2026-10-23 | Issue worker delivery, CLI and MCP | #done #issues #mcp #cli | [2026-10](2026-10.md) |
| U-20261023-05 | 2026-10-23 | Isolated local issue coding and validation | #done #issues | [2026-10](2026-10.md) |
| U-20261023-04 | 2026-10-23 | Durable GitHub and Jira issue intake | #done #issues | [2026-10](2026-10.md) |
| U-20261023-03 | 2026-10-23 | Agent CLI, MCP, reports and local examples | #done #agent #mcp #cli | [2026-10](2026-10.md) |
| U-20261023-02 | 2026-10-23 | Local agents with verified task completion | #done #agent | [2026-10](2026-10.md) |
| U-20261023-01 | 2026-10-23 | Remove commercial clients and harden browser waits | #done #automation | [2026-10](2026-10.md) |
| U-20261022-06 | 2026-10-22 | Retain SQLAlchemy support on Python 3.10 | #bugfix #deps #ci | [2026-10](2026-10.md) |
| U-20261022-01 | 2026-10-22 | Preserve complete dependency locks | #bugfix #deps #ci | [2026-10](2026-10.md) |
| U-20261022-02 | 2026-10-22 | Preserve complete dependency locks | #bugfix #deps #ci | [2026-10](2026-10.md) |
| U-20261022-03 | 2026-10-22 | Preserve complete dependency locks | #bugfix #deps #ci | [2026-10](2026-10.md) |
| U-20261022-04 | 2026-10-22 | Preserve complete dependency locks | #bugfix #deps #ci | [2026-10](2026-10.md) |
| U-20261022-05 | 2026-10-22 | Preserve complete dependency locks | #bugfix #deps #ci | [2026-10](2026-10.md) |
| U-20261011-02 | 2026-10-11 | Make Firefox option smoke failures fail CI | #done #ci | [2026-10](2026-10.md) |
| U-20261011-01 | 2026-10-11 | Repair stable release security and browser checks | #done #ci | [2026-10](2026-10.md) |
| U-20261008-01 | 2026-10-08 | The CLI exits 1 when the run failed; reports go below TestPioneer's artifact directory | #feature #cli #report #testpioneer | [2026-10](2026-10.md) |
| U-20261001-53 | 2026-10-01 | The publish jobs build with the locked setuptools instead of downloading the newest | #ci #security #X-13 | [2026-10](2026-10.md) |
| U-20261001-52 | 2026-10-01 | Dependabot watches the hash-locked requirements; a guard keeps the publish jobs on them | #ci #security #X-13 | [2026-10](2026-10.md) |
| U-20261001-51 | 2026-10-01 | The autocontrol extra asks for je_auto_control 0.0.225, the first release with AC_write_secret | #change #dependencies #autocontrol #X-27 | [2026-10](2026-10.md) |
| U-20261001-50 | 2026-10-01 | CI publishes je_web_runner_dev from the dev branch | #release #ci #X-13 | [2026-10](2026-10.md) |
| U-20261001-49 | 2026-10-01 | The integration check-value script stops comparing layout values that move when read | #fix #ci #tests | [2026-10](2026-10.md) |
| U-20261001-48 | 2026-10-01 | Checking WebDriver details no longer fails on Selenium 4 (application_cache) | #fix #selenium #ci | [2026-10](2026-10.md) |
| U-20261001-47 | 2026-10-01 | The action executor runs on je_action_core | #change #executor #refactor #L-6 | [2026-10](2026-10.md) |
| U-20261001-46 | 2026-10-01 | WR_ac_basic_auth: answer the browser's basic-auth dialog from env-var names through AC_write_secret | #done #autocontrol #security | [2026-10](2026-10.md) |
| U-20261001-45 | 2026-10-01 | A failed Selenium wrapper call fails its action by default | #done #selenium | [2026-10](2026-10.md) |
| U-20261001-44 | 2026-10-01 | The package gate refuses packages outside the allowlist by default | #done #security | [2026-10](2026-10.md) |
| U-20261001-43 | 2026-10-01 | WEBRunner.log leaves the cwd: env var, env dir or home, opened on first record | #done #logging | [2026-10](2026-10.md) |
| U-20261001-42 | 2026-10-01 | set_driver(install_driver=False): start a browser without webdriver-manager | #change #selenium #jeffrey-rpa | [2026-10](2026-10.md) |
| U-20261001-41 | 2026-10-01 | Repeated actions keep every result: record keys numbered #2, #3 | #done #executor | [2026-10](2026-10.md) |
| U-20261001-40 | 2026-10-01 | Async execution engine: asyncio, one browser context per action list, WR_apw_* | #done #async #playwright | [2026-10](2026-10.md) |
| U-20261001-39 | 2026-10-01 | Refactor: split the CLI parser into argument groups | #change #cli #refactor | [2026-10](2026-10.md) |
| U-20261001-38 | 2026-10-01 | Every workflow job has a timeout | #ci #tests | [2026-10](2026-10.md) |
| U-20261001-38 | 2026-10-01 | Impact-based selection on the command line: --affected-by, --changed-since | #done #cli #impact-analysis | [2026-10](2026-10.md) |
| U-20261001-37 | 2026-10-01 | Selenium failures lost their message in records and failure text | #incident #selenium #reports | [2026-10](2026-10.md) |
| U-20261001-36 | 2026-10-01 | Selenium wrapper failures: deprecation warning, opt-in raising | #done #selenium #deprecation | [2026-10](2026-10.md) |
| U-20261001-35 | 2026-10-01 | Facade themes for every utils subpackage; the api package loads themes lazily | #done #api | [2026-10](2026-10.md) |
| U-20261001-34 | 2026-10-01 | Interactive HTML report: timeline with screenshots, error diffs, waterfall, axe badges | #done #reports | [2026-10](2026-10.md) |
| U-20261001-33 | 2026-10-01 | Impact index cache: parse only the action files that changed | #done #performance #impact-analysis | [2026-10](2026-10.md) |
| U-20261001-32 | 2026-10-01 | WR_assert_web_vitals: one budget for LCP, CLS, INP and FCP | #done #performance | [2026-10](2026-10.md) |
| U-20261001-31 | 2026-10-01 | webrunner / web_runner console scripts | #done #cli #packaging | [2026-10](2026-10.md) |
| U-20261001-30 | 2026-10-01 | Selenium BiDi commands failed on Selenium 4.49: network.conn is gone | #incident #selenium #ci | [2026-10](2026-10.md) |
| U-20261001-29 | 2026-10-01 | WR_ac_click_element_native: page-to-screen mapping and a real mouse click | #change #autocontrol | [2026-10](2026-10.md) |
| U-20261001-28 | 2026-10-01 | Native file dialog and image-on-screen commands; basic auth blocked | #change #autocontrol | [2026-10](2026-10.md) |
| U-20261001-27 | 2026-10-01 | WR_ac_*: run AutoControl actions from WebRunner, refusing escalation | #change #autocontrol #security | [2026-10](2026-10.md) |
| U-20261001-26 | 2026-10-01 | execute_one: one action through the executor's gates, raising on failure | #change #api #autocontrol | [2026-10](2026-10.md) |
| U-20261001-25 | 2026-10-01 | Selenium event capture, HAR and response mocks over W3C BiDi | #done #selenium #bidi | [2026-10](2026-10.md) |
| U-20261001-24 | 2026-10-01 | Selenium twins: JSON waits, raw selectors, dialogs, check/hover/text, devices, permissions, clock | #change #selenium | [2026-10](2026-10.md) |
| U-20261001-23 | 2026-10-01 | Several Playwright browsers at once; one runtime for all launches | #change #playwright | [2026-10](2026-10.md) |
| U-20261001-22 | 2026-10-01 | Playwright callbacks, visual regression and recorder | #change #playwright | [2026-10](2026-10.md) |
| U-20261001-21 | 2026-10-01 | Playwright connect over CDP, browser server, persistent profile, downloads, cache switch | #change #playwright | [2026-10](2026-10.md) |
| U-20261001-20 | 2026-10-01 | Playwright frame scope, role/text lookup and dialog policy; real-browser check | #change #playwright | [2026-10](2026-10.md) |
| U-20261001-19 | 2026-10-01 | Playwright twins: cookies by name, submit, CSS value, page and element assertions | #change #playwright | [2026-10](2026-10.md) |
| U-20261001-18 | 2026-10-01 | Playwright twins: init script, URL blocking, page switching, PDF, scrolling, drag by offset | #change #playwright | [2026-10](2026-10.md) |
| U-20261001-17 | 2026-10-01 | Playwright trace and video commands; failed actions save the running trace | #done #playwright #observability | [2026-10](2026-10.md) |
| U-20261001-16 | 2026-10-01 | Playwright keeps one merged set of context options; rebuilds keep cookies and the page | #change #playwright | [2026-10](2026-10.md) |
| U-20261001-15 | 2026-10-01 | Aggregated dashboard redesign: status cards, trend chart, schedule and triage pages, live refresh | #done #dashboard #ui | [2026-10](2026-10.md) |
| U-20261001-14 | 2026-10-01 | Split the aggregated dashboard module; read the ledger once per summary | #refactor #dashboard | [2026-10](2026-10.md) |
| U-20261001-13 | 2026-10-01 | MCP server passes the official client's round trip in both eras | #done #mcp #tests | [2026-10](2026-10.md) |
| U-20261001-12 | 2026-10-01 | MCP server serves the stateless 2026-07-28 revision beside the handshake ones | #change #mcp | [2026-10](2026-10.md) |
| U-20261001-11 | 2026-10-01 | MCP caller policy: no package loading or script re-enabling; optional file root | #change #mcp #security | [2026-10](2026-10.md) |
| U-20261001-10 | 2026-10-01 | Package gate in front of WR_add_package_to_executor | #done #security #executor | [2026-10](2026-10.md) |
| U-20261001-09 | 2026-10-01 | MCP tools: titles, annotations, described closed schemas, argument checks, structuredContent | #change #mcp | [2026-10](2026-10.md) |
| U-20261001-08 | 2026-10-01 | Split the MCP server module; export Tool from the package | #refactor #mcp | [2026-10](2026-10.md) |
| U-20261001-07 | 2026-10-01 | MCP server negotiates 2024-11-05 to 2025-11-25; real version and instructions | #change #mcp | [2026-10](2026-10.md) |
| U-20261001-06 | 2026-10-01 | Playwright shortcuts take options, page steps reach reports, popups tracked; backend comparison table | #change #playwright #docs | [2026-10](2026-10.md) |
| U-20261001-05 | 2026-10-01 | Move the WR_* command table out of action_executor.py | #done #refactor #executor | [2026-10](2026-10.md) |
| U-20261001-04 | 2026-10-01 | Split PlaywrightWrapper into mixins under the 750-line limit | #refactor #playwright | [2026-10](2026-10.md) |
| U-20261001-03 | 2026-10-01 | Selenium→Playwright translator targets only registered commands | #change #playwright | [2026-10](2026-10.md) |
| U-20261001-02 | 2026-10-01 | MCP server: UTF-8 stdio, silent notifications, isError for tool failures | #change #mcp | [2026-10](2026-10.md) |
| U-20261001-01 | 2026-10-01 | Dashboard stylesheet loads under its own CSP; escaping and 500 fixes | #change #dashboard #security | [2026-10](2026-10.md) |
| U-20260925-02 | 2026-09-25 | Translated READMEs link back to the repository root | #docs #tests | [2026-09](2026-09.md) |
| U-20260925-01 | 2026-09-25 | Dependabot waits 7 days before proposing a new release | #ci #security #deps | [2026-09](2026-09.md) |
| U-20260924-01 | 2026-09-24 | Pin workflow actions by commit; keep checkout credentials only where a job pushes | #ci #security | [2026-09](2026-09.md) |
| U-20260923-20 | 2026-09-23 | One possibly-raising call per exception-test block (S5778) | #done #tests #sonar | [2026-09](2026-09.md) |
| U-20260923-19 | 2026-09-23 | Generated, layered index of the utils subpackages | #done #docs | [2026-09](2026-09.md) |
| U-20260923-18 | 2026-09-23 | Test workflows install a hash-locked ci.txt and test the checkout | #ci #security | [2026-09](2026-09.md) |
| U-20260923-17 | 2026-09-23 | Release 0.0.90 after Codacy's two test findings | #done #release #ci | [2026-09](2026-09.md) |
| U-20260923-06 | 2026-09-23 | Six text scanners made linear; SonarCloud status re-checked | #done #performance #security | [2026-09](2026-09.md) |
| U-20260923-12 | 2026-09-23 | README: one themed More Capabilities section | #docs | [2026-09](2026-09.md) |
| U-20260923-11 | 2026-09-23 | Release job installs locked tooling | #ci #security | [2026-09](2026-09.md) |
| U-20260923-10 | 2026-09-23 | Counts quoted in the docs are checked against the code | #done #docs #tests | [2026-09](2026-09.md) |
| U-20260923-09 | 2026-09-23 | Three email patterns made linear | #done #performance #security | [2026-09](2026-09.md) |
| U-20260923-08 | 2026-09-23 | The socket server no longer reads sys.argv | #change #socket #security | [2026-09](2026-09.md) |
| U-20260923-07 | 2026-09-23 | Ten small SonarCloud findings cleared | #done #quality | [2026-09](2026-09.md) |
| U-20260923-05 | 2026-09-23 | Dependabot targets dev; setup-python v7 | #done #ci #deps | [2026-09](2026-09.md) |
| U-20260923-04 | 2026-09-23 | Executor builtins become an allowlist | #done #security #executor | [2026-09](2026-09.md) |
| U-20260923-03 | 2026-09-23 | dev.toml back in step with pyproject.toml | #done #packaging | [2026-09](2026-09.md) |
| U-20260923-02 | 2026-09-23 | Write down the public API and the deprecation policy | #done #docs #api | [2026-09](2026-09.md) |
| U-20260923-01 | 2026-09-23 | Release 0.0.89 with the UTF-8 log encoding | #done #release | [2026-09](2026-09.md) |
| U-20260922-06 | 2026-09-22 | Regression test for the UTF-8 log encoding | #done #logging #tests | [2026-09](2026-09.md) |
| U-20260922-05 | 2026-09-22 | Open WEBRunner.log as UTF-8 | #done #logging #encoding | [2026-09](2026-09.md) |
| U-20260922-04 | 2026-09-22 | Contract test for the legacy CLI flags | #done #tests | [2026-09](2026-09.md) |
| U-20260922-03 | 2026-09-22 | Point project URLs at the current repository | #done #metadata | [2026-09](2026-09.md) |
| U-20260922-02 | 2026-09-22 | Stop tracking .idea/ | #done #housekeeping | [2026-09](2026-09.md) |
| U-20260922-01 | 2026-09-22 | Adopt progress/architecture/docs-updates rules | #docs #migration | [2026-09](2026-09.md) |

## Batches

| File | Period | Entries |
|---|---|---:|
| [2026-12.md](2026-12.md) | 2026-12 | 23 |
| [2026-11.md](2026-11.md) | 2026-11 | 52 |
| [2026-10-b.md](2026-10-b.md) | 2026-10 | 8 |
| [2026-10.md](2026-10.md) | 2026-10 | 80 |
| [2026-09.md](2026-09.md) | 2026-09 | 25 |

| U-20261024-09 | 2026-10-24 | Preserve complete managed browser readback | #done #agent #verification | [2026-10-b](2026-10-b.md) |
