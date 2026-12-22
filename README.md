# WebRunner

<p align="center">
  <strong>Web automation and testing driven by Python or by JSON action files, on Selenium or Playwright.</strong>
</p>

<p align="center">
  <a href="https://pypi.org/project/je-web-runner/"><img src="https://img.shields.io/pypi/v/je_web_runner" alt="PyPI Version"></a>
  <a href="https://pypi.org/project/je-web-runner/"><img src="https://img.shields.io/pypi/pyversions/je_web_runner" alt="Python Version"></a>
  <a href="https://github.com/Jeffrey-Automations/WebRunner/blob/main/LICENSE"><img src="https://img.shields.io/github/license/Jeffrey-Automations/WebRunner" alt="License"></a>
  <a href="https://webrunner.readthedocs.io/en/latest/"><img src="https://readthedocs.org/projects/webrunner/badge/?version=latest" alt="Documentation Status"></a>
</p>

<p align="center">
  <a href="README/README_zh-TW.md">繁體中文</a> |
  <a href="README/README_zh-CN.md">简体中文</a>
</p>

---

WebRunner (`je_web_runner`) runs browser tests and automation. You describe the steps in a JSON action file or
in Python; WebRunner drives the browser, records every step and writes the reports. Selenium is the default
backend and Playwright is optional.

This page covers what you need to start. The full manual is in
[English](docs/source/Eng/eng_index.rst) and [Traditional Chinese](docs/source/Zh/zh_index.rst), and is published
on [Read the Docs](https://webrunner.readthedocs.io/en/latest/).

<p align="center">
  <a href="https://cdn.jsdelivr.net/gh/Jeffrey-Automations/WebRunner@dev/docs/source/_static/intro/intro_en.mp4"><img src="https://raw.githubusercontent.com/Jeffrey-Automations/WebRunner/dev/docs/source/_static/intro/poster_en.png" alt="Introduction video, 70 seconds, no sound: an action file runs in a browser, a check fails, and the report shows why" width="860"></a>
</p>

## Table of Contents

- [What it does](#what-it-does)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Action Files](#action-files)
- [Backends](#backends)
- [Command Line](#command-line)
- [Reports and Diagnostics](#reports-and-diagnostics)
- [Running in CI](#running-in-ci)
- [Editors, MCP and AI](#editors-mcp-and-ai)
- [Testing Libraries](#testing-libraries)
- [Security](#security)
- [Examples](#examples)
- [Public API & Deprecation Policy](#public-api--deprecation-policy)
- [Documentation](#documentation)
- [Development](#development)
- [Supported Browsers and Platforms](#supported-browsers-and-platforms)
- [License](#license)

## What it does

- **Action files.** A test is a JSON list of `WR_*` commands with variables, conditions, loops, setup and
  teardown, datasets, and calls to other files. The same commands work from Python.
- **Two backends.** The same action file can run on Selenium or, with `--backend playwright`, on Playwright.
- **Test runs.** Tags, dependencies, parallel workers, shards, re-running only what failed, and selecting tests by
  what a change touched.
- **Reports.** HTML, JSON, XML, JUnit XML, Allure, and a self-contained interactive HTML report.
- **Diagnostics.** A screenshot, a zip bundle or a Playwright trace for each failure, retries, OpenTelemetry spans,
  and two dashboards.
- **Checks beyond the browser.** HTTP, GraphQL, gRPC and database checks, accessibility, performance budgets,
  security headers, visual comparison, flaky-test tracking and more, each callable from an action file.
- **Tooling.** A linter, a formatter, a recorder, a language server for editors, a pytest plugin, a GitHub Action,
  and an MCP server for AI clients.

## Installation

Python **3.11 or later** is required.

```bash
pip install je_web_runner        # stable
pip install je_web_runner_dev    # follows the dev branch
```

Optional packages, each needed only for its own feature:

| Install | For |
|---|---|
| `pip install playwright`, then `python -m playwright install` | Playwright backend (`WR_pw_*`), async runs (`WR_apw_*`) |
| `pip install je_web_runner[autocontrol]` | Real mouse, keyboard and screen through AutoControl (`WR_ac_*`) |
| `pip install Appium-Python-Client` | Mobile sessions (`WR_appium_*`) |
| `pip install sqlalchemy` | Database checks (`WR_db_*`) |
| `pip install faker` | Random test data (`WR_faker_*`) |
| `pip install testcontainers` | Throwaway Postgres and Redis (`WR_tc_*`) |
| `pip install locust` | Load tests (`WR_locust_*`) |
| `pip install opentelemetry-sdk` | A trace span per action |
| `pip install websocket-client` | The background CDP event listener |
| `pip install tzdata` | Named time zones on Windows (`WR_dst_boundary_test_*`) |

## Quick Start

### With an action file

Save this as `hello.json`:

```json
[
  ["WR_new_driver", {"webdriver_name": "chrome", "options": ["--headless=new"]}],
  ["WR_to_url", {"url": "https://www.selenium.dev/selenium/web/web-form.html"}],
  ["WR_assert_title", {"value": "Web form"}],
  ["WR_find_element_by", {"selector": "#my-text-id"}],
  ["WR_element_input", {"input_value": "hello"}],
  ["WR_element_submit"],
  ["WR_wait_for_element", {"selector": "#message"}],
  ["WR_capture", {"name": "message", "action": ["WR_element_inner_text"]}],
  ["WR_assert_var", {"var": "message", "op": "eq", "value": "Received!"}],
  ["WR_quit_all"]
]
```

Run it and write the reports:

```bash
webrunner -e hello.json --report hello
```

`webrunner` is the same as `python -m je_web_runner`. It exits with status 1 when an action failed.

### With Python

```python
from je_web_runner import TestObject, get_webdriver_manager, web_element_wrapper

manager = get_webdriver_manager("chrome", options=["--headless=new"])
browser = manager.webdriver_wrapper

browser.to_url("https://www.selenium.dev/selenium/web/web-form.html")
browser.find_element(TestObject("#my-text-id", "css selector"))
web_element_wrapper.input_to_element("hello")
web_element_wrapper.submit()

browser.wait_for_element("#message")
print(web_element_wrapper.inner_text())     # Received!

manager.quit()
```

### Starting a project

```bash
webrunner --init my_tests
```

This writes a starter workspace: a sample action file, the JSON schema for your editor, a pre-commit hook and a
GitHub Actions workflow. Files that already exist are kept.

## Action Files

An action is a list: the command name, then its arguments.

```python
["command"]                              # no arguments
["command", {"key": "value"}]            # keyword arguments
["command", [arg1, arg2]]                # positional arguments
["command", [arg1], {"key": "value"}]    # both
```

A file is either a list of actions or an object that also carries settings for the run:

```json
{
  "meta": {
    "tags": ["smoke"],
    "vars": {"base": "${ENV.BASE_URL}"},
    "setup": [["WR_new_driver", {"webdriver_name": "chrome"}]],
    "teardown": [["WR_quit_all"]],
    "fail_fast": true
  },
  "webdriver_wrapper": [
    ["WR_call_file", {"path": "login.json", "params": {"user": "alice"}}],
    ["WR_for_each", {"items": ["/cart", "/orders"], "var": "path", "do": [
      ["WR_to_url", {"url": "${base}${path}"}],
      ["WR_wait_for_ready_state"]
    ]}],
    ["WR_capture", {"name": "title", "action": ["WR_get_title"]}],
    ["WR_assert_var", {"var": "title", "op": "contains", "value": "Orders"}]
  ]
}
```

- **Variables.** `${name}` reads a variable, `${ENV.KEY}` an environment variable, `${ROW.column}` the current
  dataset row. `WR_set_var` and `WR_capture` store values.
- **Control flow.** `WR_if`, `WR_for_each`, `WR_repeat`, `WR_while`, `WR_try` and `WR_retry_block`. Conditions are
  JSON objects, never code.
- **Reuse.** `WR_call_file` runs another file with parameters. `--locators FILE` loads a file of named locators.
- **Datasets.** `meta.dataset` or `--dataset` runs a file once per CSV or JSON row.
- **Failures.** A failed action is recorded and the next one runs. `meta.fail_fast` or `--fail-fast` skips the rest;
  `teardown` always runs.

From Python, `execute_action(actions)` runs a list and returns a dict of results, `execute_files([...])` runs
files, and `execute_one(["WR_get_title"])` runs one action, returns its value and raises when it fails.
`add_command_to_executor({"my_step": func})` adds your own command.

The complete language is in the [action executor page](docs/source/Eng/doc/action_executor/action_executor_doc.rst).
Every command is listed in the [command reference](docs/reference/command_reference.md), or with
`webrunner --list-commands`.

## Backends

| Backend | Commands | Notes |
|---|---|---|
| Selenium (default) | `WR_*` | Chrome, Chromium, Firefox, Edge, Safari, Internet Explorer; self-hosted Selenium Grid |
| Playwright | `WR_pw_*` | Chromium, Firefox, WebKit; traces, video, automatic waiting |
| Playwright, async | `WR_apw_*` | `--parallel-mode async`: many files in one browser, one context per file |
| Appium | `WR_appium_*` | Android and iOS sessions, driven by the Selenium commands |

`--backend playwright` translates Selenium action files before they run, and `--backend selenium` translates Playwright
ones. A file with a command that has no faithful equivalent is refused, and the message names each such command. The two
backends are not identical;
the [backends page](docs/source/Eng/doc/backends/backends_doc.rst) compares them command by command.

WebRunner does not include connectors for commercial browser clouds. Use a self-hosted Selenium Grid
(`docker/docker-compose.yml` starts one) or a local Appium server.

## Command Line

```bash
webrunner -e login.json                                    # one file
webrunner -d actions                                       # every file in a directory
webrunner -d actions --tag smoke --exclude-tag slow        # select by meta.tags
webrunner -d actions --parallel 4 --parallel-mode process  # parallel, one process per worker
webrunner -d actions --shard 1/4                           # one of four deterministic shards
webrunner -d actions --ledger ledger.json                  # record pass or fail per file
webrunner -d actions --rerun-failed ledger.json            # run only what failed last time
webrunner -d actions --changed-since origin/main           # files changed, and files sharing their locators
webrunner -d actions --env staging --var retries=3         # .env.staging and a variable
webrunner -d actions --report out/run --report-format html,junit
webrunner -e login.json --step                             # pause before each action
webrunner --lint actions                                   # find mistakes without running
webrunner --format actions                                 # canonical layout
```

Use `--parallel-mode process` or `async` for parallel browser runs: the default thread mode shares one browser
between workers.

Defaults can live in `webrunner.toml`, or under `[tool.webrunner]` in `pyproject.toml`. A flag wins over the file:

```toml
env = "staging"
fail_fast = true
retries = 1
report = "reports/run"
parallel = 4
parallel_mode = "process"

[vars]
base = "${ENV.BASE_URL}"
```

Paths given to `--config`, `--init`, `--report`, `--merge-reports`, `--export-schema`, `--lint` and `--format` must
lie inside the working directory. Every flag is described on the [CLI page](docs/source/Eng/doc/cli/cli_doc.rst) and
in `webrunner --help`.

## Reports and Diagnostics

`--report BASE` turns recording on and writes the reports; `--report-format` chooses them.

| Format | Files |
|---|---|
| `json` | `BASE_success.json`, `BASE_failure.json` |
| `html` | `BASE.html` |
| `xml` | `BASE_success.xml`, `BASE_failure.xml` |
| `junit` | `BASE_junit.xml` |
| `allure` | `BASE_allure/` |
| `interactive` | `BASE_interactive.html`: a step timeline with screenshots, assertion diffs, network waterfall and accessibility findings |

The reports list every step: the calls that drove the browser, and each command that made none, such as `WR_assert_var`
or an HTTP check. The interactive report also holds the failure screenshots when `failure_screenshot_dir` is set in
`webrunner.toml`:

<p align="center">
  <img src="https://raw.githubusercontent.com/Jeffrey-Automations/WebRunner/dev/docs/source/_static/intro/report.png" alt="Interactive report: a failed WR_assert_var step with the expected and actual value and a screenshot of the page" width="720">
</p>

`--merge-reports OUT BASE...` joins the reports of several shards. For each failed action, `--failure-bundle DIR`
writes a zip with the action, the error, a screenshot and the page's HTML.

Retries, failure screenshots, OpenTelemetry, the live and history dashboards and the replay studio are on the
[observability page](docs/source/Eng/doc/observability/observability_doc.rst).

<p align="center">
  <img src="https://raw.githubusercontent.com/Jeffrey-Automations/WebRunner/dev/docs/source/_static/intro/dashboard.png" alt="History dashboard: 36 runs, pass rate 88.9%, passed, failed and flaky tests, and the pass rate by day" width="720">
</p>

WebRunner logs warnings and errors to `~/.je_web_runner/logs/WEBRunner.log`. `WEBRUNNER_LOG_PATH` names another file
and `WEBRUNNER_LOG_DIR` another directory.

## Running in CI

**GitHub Actions.** This repository is also an action:

```yaml
- uses: actions/checkout@<commit sha>
- uses: Jeffrey-Automations/WebRunner@<commit sha>
  with:
    actions-dir: actions
    report: reports/run
    shard: 1/4
```

**pytest.** Installing WebRunner adds a pytest plugin that stays inactive until a project names its action files.
Each file is then one test:

```toml
[tool.pytest.ini_options]
webrunner_action_paths = ["actions"]
```

**Containers.** Every stable release is published as an image with Chromium and WebRunner:

```bash
docker run --rm --shm-size=1g -v "$PWD:/work" ghcr.io/jeffrey-automations/webrunner-runner -d actions --report reports/run
```

Inputs, options and examples are on the [CI page](docs/source/Eng/doc/ci/ci_doc.rst).

## Editors, MCP and AI

- **Editor support.** `webrunner-lsp` is a language server for action files: completion, hover, diagnostics, quick
  fixes and formatting. See [editor setup](docs/ide/action-lsp.md). `--export-schema` writes a JSON schema for
  editors without a language client.
- **MCP server.** `webrunner-mcp` lets an MCP client write, check and run action files. The default tool list (31 tools)
  includes `webrunner_run_actions`, which covers all 1206 `WR_*` commands except those the security policy
  refuses. See [the MCP page](docs/source/Eng/doc/mcp_claude/mcp_claude_doc.rst).
- **Recorder.** `WR_recorder_start` and `WR_recorder_save` turn clicks and typing into an action file. Passwords and
  other sensitive values are masked.
- **Local browser agent.** `webrunner --agent-task task.json` runs a task whose success conditions are checked by
  code. Planning needs a local Ollama model; fixed steps need no model. See
  [local agents](docs/source/Eng/doc/integrations/local_agent_doc.rst).
- **Issue worker.** `webrunner-issue-worker` turns labelled GitHub or Jira issues into reviewed pull requests with a
  local model. See [the setup guide](docs/source/Eng/doc/integrations/issue_worker_doc.rst).
- **LLM helpers.** Locator suggestions, failure summaries and drafts from plain language. WebRunner has no built-in
  LLM client: `set_llm_callable(fn)` takes any function from prompt to text.

## Testing Libraries

`je_web_runner.api` groups the helper libraries by theme. All of them can be imported, and almost all have `WR_*`
commands. The [library index](docs/reference/utils_index.md) describes each one in a line.

| Theme | Contents |
|---|---|
| `accessibility_i18n` | Screen-reader order, forced colours, pseudo-localisation, right-to-left layout, OCR |
| `ai` | LLM helpers, test repair, failure triage, checks for RAG, tool calls and hallucination |
| `api_testing` | HTTP, OAuth, GraphQL, gRPC, OpenAPI drift, rate limits, pagination, HAR tools |
| `audit` | CORS, CSP, cookies, clickjacking, open redirects, TLS, subresource integrity, secrets, SBOM |
| `authoring` | Formatter, Markdown to actions, templates, Selenium to Playwright, workspace starter |
| `debugging` | Cross-browser comparison, pull-request comments, browser extension harness |
| `diagnostics` | OpenTelemetry bridge, backend log correlation, console error budget |
| `frontend` | Device emulation, geolocation and locale, tabs, shadow DOM, Storybook |
| `governance` | Flaky tests, quarantine, owners, test debt, cost, pull-request risk, merge gates |
| `infra` | Driver pinning, Kubernetes jobs, pipelines, environment lock files, watch mode |
| `messaging` | Email, push, one-time passwords, webhooks, message queues, chat digests |
| `mobile`, `mobile_pwa` | Appium gestures; touch, viewport, virtual keyboard, pull to refresh |
| `networking` | API mocks, contract tests, mock services, HAR replay |
| `observability` | Timelines, failure bundles, trace recording, OTLP export, CDP recording |
| `orchestration` | A/B runs, personas, several users, feature flags, chaos, datasets, database snapshots |
| `performance` | Web Vitals, Lighthouse, bundle and third-party budgets, load tests |
| `platform` | CDP, BiDi, Chrome profiles, extensions, Selenium Grid, AutoControl |
| `quality` | Accessibility and performance trends, failure clustering, budgets |
| `reliability` | Retry by failure type, browser pool, smart waits, throttling |
| `security` | Personal data scanning, licences, CSP reports, cookie consent, header tampering |
| `test_data` | Database fixtures, record and replay, form filling |
| `tooling` | Recorder, schema, page-object generator, replay studio, dashboards |
| `web_platform` | WebSocket, SSE, WebRTC, storage, service workers, WebAuthn, payments, device APIs |

```python
from je_web_runner.api import quality, security
```

## Security

An action file can drive a browser and call other systems, so treat a file you did not write like a script you did
not write.

- `executor.set_allow_arbitrary_script(False)` refuses commands that run JavaScript or raw CDP.
- `WR_add_package_to_executor` refuses every Python package the host program did not list with
  `executor.allow_packages(...)`.
- The TCP server binds `localhost` and has no authentication by default. Pass `auth_token`, `certfile` and `keyfile`
  before exposing it.
- The MCP run tools refuse commands that load packages, reopen the script gate, contact a host named in an argument,
  start a process or reach the desktop. `WEBRUNNER_MCP_ROOT` limits which files they read and write.

Report a vulnerability as described in [SECURITY.md](SECURITY.md).

## Examples

| File | Shows |
|---|---|
| `examples/quick_smoke.json` | The smallest useful action file |
| `examples/intro/checkout.json` | The shop test of the introduction video, with its page |
| `examples/flow/suite.json` | Variables, loops, conditions, setup and teardown, called files; local pages, no network |
| `examples/google_search.py` | Consent dialog, typing, reading results |
| `examples/form_submit.py` | Filling a form from a fixture, comparing browser state |
| `examples/smart_wait_demo.py` | Waiting for requests and page changes, memory growth |
| `examples/fanout_demo.py` | Parallel HTTP checks |
| `examples/pii_redact_demo.py` | Finding and masking personal data |
| `examples/agent_form.json` | A local agent task |
| `examples/managed_readonly_review.py` | A policy-bound browser session for a host program |
| `examples/ci/webrunner-shards.yml` | A sharded GitHub Actions workflow with merged reports |

How to run them is on the [examples page](docs/source/Eng/doc/cookbook/cookbook_doc.rst).

## Public API & Deprecation Policy

Other code may depend on these, and only these are covered by the policy:

| Surface | What it covers |
| --- | --- |
| Top-level names | Everything listed in `je_web_runner.__all__` (`from je_web_runner import …`) |
| CLI | `python -m je_web_runner` flags, including the original `-e/--execute_file`, `-d/--execute_dir` and `--execute_str` (Windows double-encoded JSON included) |
| Action JSON | The `WR_*` command names registered in `executor.event_dict`, and the `webdriver_wrapper` / `meta` top-level keys of an action file |
| Socket server | `start_web_runner_socket_server`, `send_command`, `read_frame`, `encode_frame` and the length-prefixed framing |
| Supported module paths | `je_web_runner.utils.executor.action_executor` (`executor`, `execute_one`), `je_web_runner.utils.logging.loggin_instance` (`web_runner_logger`, `WebRunnerLoggingHandler`), `je_web_runner.webdriver.webdriver_wrapper` (`WebDriverWrapper`, `webdriver_wrapper_instance`, the `_options_dict` / `_webdriver_dict` / `_webdriver_manager_dict` patch targets) |

The three module paths are supported because other repositories import them.
`test/unit_test/test_public_api.py` fails if one disappears.

Everything else can change in any release: other modules under `je_web_runner.utils`, names with a leading
underscore apart from the patch targets above, the shape of report files, and the log format.

To retire something public:

1. The replacement ships first, and the old name stays as an alias.
2. The alias raises `DeprecationWarning` naming the replacement, and the release notes say so.
3. The alias stays for at least two further releases, and the release that removes it says so.
4. A cross-project contract in `architecture.md` §6 changes only together with the project that uses it.

The older command names (`WR_get_webdriver_manager`, `WR_SaveTestObject`, `WR_quit` and others) still work.
`webrunner --migrate actions` rewrites them to the current names; add `--migrate-dry-run` to only list the changes.

## Documentation

| Read | For |
|---|---|
| [Manual (English)](docs/source/Eng/eng_index.rst) · [手冊（繁體中文）](docs/source/Zh/zh_index.rst) | Guides to every part of WebRunner |
| [Command reference](docs/reference/command_reference.md) | Every `WR_*` command with its arguments |
| [Library index](docs/reference/utils_index.md) | Every helper library in one line |
| [Action file schema](docs/reference/webrunner-action-schema.json) | JSON schema for editors and validators |
| [architecture.md](architecture.md) | Layers, main flows, extension points, contracts with other projects |
| [docs/updates](docs/updates/README.md) | What changed, by month |

## Development

```bash
pip install -r requirements.txt -r dev_requirements.txt
python -m pytest test/unit_test           # no browser needed
python -m pytest test/integration_test    # local servers, SQLite and subprocesses
```

`test/e2e_test` needs a Selenium Grid: run `docker compose up -d` in `docker/` and set `WEBRUNNER_E2E_HUB`. See
[CONTRIBUTING.md](CONTRIBUTING.md) for branches and checks.

## Supported Browsers and Platforms

| Browser | Selenium name | Playwright name |
|---|---|---|
| Google Chrome | `chrome` | `chromium` |
| Chromium | `chromium` | `chromium` |
| Mozilla Firefox | `firefox` | `firefox` |
| Microsoft Edge | `edge` | `chromium` |
| Apple Safari | `safari` | `webkit` (the engine, not Safari itself) |
| Internet Explorer | `ie` | not available |

Windows, macOS, Linux and Raspberry Pi.

## License

[MIT](LICENSE)
