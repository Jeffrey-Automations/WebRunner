# WebRunner

<p align="center">
  <strong>以 Python 或 JSON 動作檔驅動的網頁自動化與測試，使用 Selenium 或 Playwright。</strong>
</p>

<p align="center">
  <a href="https://pypi.org/project/je-web-runner/"><img src="https://img.shields.io/pypi/v/je_web_runner" alt="PyPI Version"></a>
  <a href="https://pypi.org/project/je-web-runner/"><img src="https://img.shields.io/pypi/pyversions/je_web_runner" alt="Python Version"></a>
  <a href="https://github.com/Jeffrey-Automations/WebRunner/blob/main/LICENSE"><img src="https://img.shields.io/github/license/Jeffrey-Automations/WebRunner" alt="License"></a>
  <a href="https://webrunner.readthedocs.io/en/latest/"><img src="https://readthedocs.org/projects/webrunner/badge/?version=latest" alt="Documentation Status"></a>
</p>

<p align="center">
  <a href="../README.md">English</a> |
  <a href="README_zh-CN.md">简体中文</a>
</p>

---

WebRunner（`je_web_runner`）執行瀏覽器測試與自動化。你以 JSON 動作檔或 Python 描述步驟，WebRunner 負責操作瀏覽器、記錄每個步驟並寫出報告。預設後端是 Selenium，Playwright 為選用。

本頁說明入門所需的內容。完整手冊有[繁體中文](../docs/source/Zh/zh_index.rst)與[英文](../docs/source/Eng/eng_index.rst)，並發佈在 [Read the Docs](https://webrunner.readthedocs.io/en/latest/)。

<p align="center">
  <a href="https://cdn.jsdelivr.net/gh/Jeffrey-Automations/WebRunner@dev/docs/source/_static/intro/intro_zh-TW.mp4"><img src="https://raw.githubusercontent.com/Jeffrey-Automations/WebRunner/dev/docs/source/_static/intro/poster_zh-TW.png" alt="介紹影片，70 秒，無聲：動作檔在瀏覽器中執行，一項檢查失敗，報告說明原因" width="860"></a>
</p>

## 目錄

- [功能](#功能)
- [安裝](#安裝)
- [快速開始](#快速開始)
- [動作檔](#動作檔)
- [後端](#後端)
- [命令列](#命令列)
- [報告與診斷](#報告與診斷)
- [在 CI 中執行](#在-ci-中執行)
- [編輯器、MCP 與 AI](#編輯器mcp-與-ai)
- [測試函式庫](#測試函式庫)
- [安全](#安全)
- [範例](#範例)
- [公開 API 與棄用政策](#公開-api-與棄用政策)
- [文件](#文件)
- [開發](#開發)
- [支援的瀏覽器與平台](#支援的瀏覽器與平台)
- [授權](#授權)

## 功能

- **動作檔。** 一個測試就是一份 `WR_*` 指令的 JSON 清單，支援變數、條件、迴圈、setup 與 teardown、資料集，以及呼叫其他檔案。相同的指令也能在 Python 中使用。
- **兩個後端。** 同一份動作檔可以在 Selenium 上執行，加上 `--backend playwright` 則在 Playwright 上執行。
- **測試執行。** 標籤、相依、平行 worker、分片、只重跑失敗的檔案，以及依變更內容挑選測試。
- **報告。** HTML、JSON、XML、JUnit XML、Allure，以及單一檔案的互動式 HTML 報告。
- **診斷。** 每個失敗的截圖、zip 失敗包或 Playwright trace，以及重試、OpenTelemetry span 與兩個儀表板。
- **瀏覽器以外的檢查。** HTTP、GraphQL、gRPC 與資料庫檢查、無障礙、效能預算、安全標頭、視覺比對、不穩定測試追蹤等，都能從動作檔呼叫。
- **工具。** Linter、格式化工具、錄製器、供編輯器使用的語言伺服器、pytest 外掛、GitHub Action，以及供 AI 用戶端使用的 MCP 伺服器。

## 安裝

需要 Python **3.11 或更新版本**。

```bash
pip install je_web_runner        # 穩定版
pip install je_web_runner_dev    # 跟隨 dev 分支
```

選用套件，只有使用對應功能時才需要：

| 安裝 | 用途 |
|---|---|
| `pip install playwright`，再執行 `python -m playwright install` | Playwright 後端（`WR_pw_*`）、非同步執行（`WR_apw_*`） |
| `pip install je_web_runner[autocontrol]` | 透過 AutoControl 使用真實的滑鼠、鍵盤與螢幕（`WR_ac_*`） |
| `pip install Appium-Python-Client` | 行動裝置工作階段（`WR_appium_*`） |
| `pip install sqlalchemy` | 資料庫檢查（`WR_db_*`） |
| `pip install faker` | 隨機測試資料（`WR_faker_*`） |
| `pip install testcontainers` | 用完即丟的 Postgres 與 Redis（`WR_tc_*`） |
| `pip install locust` | 負載測試（`WR_locust_*`） |
| `pip install opentelemetry-sdk` | 每個動作一個 trace span |
| `pip install websocket-client` | 背景 CDP 事件監聽器 |
| `pip install tzdata` | 在 Windows 上使用具名時區（`WR_dst_boundary_test_*`） |

## 快速開始

### 使用動作檔

將以下內容存成 `hello.json`：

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

執行並寫出報告：

```bash
webrunner -e hello.json --report hello
```

`webrunner` 與 `python -m je_web_runner` 相同。有動作失敗時，結束代碼為 1。

### 使用 Python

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

### 建立專案

```bash
webrunner --init my_tests
```

這會寫出起始工作區：範例動作檔、供編輯器使用的 JSON schema、pre-commit hook 與 GitHub Actions 工作流程。已存在的檔案會保留。

## 動作檔

動作是一份清單：先是指令名稱，再來是引數。

```python
["command"]                              # 沒有引數
["command", {"key": "value"}]            # 關鍵字引數
["command", [arg1, arg2]]                # 位置引數
["command", [arg1], {"key": "value"}]    # 兩者都有
```

檔案可以是動作清單，也可以是帶有執行設定的物件：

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

- **變數。** `${name}` 讀取變數，`${ENV.KEY}` 讀取環境變數，`${ROW.column}` 讀取目前的資料列。`WR_set_var` 與 `WR_capture` 可儲存值。
- **流程控制。** `WR_if`、`WR_for_each`、`WR_repeat`、`WR_while`、`WR_try` 與 `WR_retry_block`。條件是 JSON 物件，不是程式碼。
- **重複使用。** `WR_call_file` 以參數執行另一個檔案。`--locators FILE` 載入具名定位器的檔案。
- **資料集。** `meta.dataset` 或 `--dataset` 會為 CSV 或 JSON 的每一列執行一次檔案。
- **失敗。** 失敗的動作會被記錄，並繼續執行下一個。`meta.fail_fast` 或 `--fail-fast` 會略過其餘動作，`teardown` 則一定會執行。

在 Python 中，`execute_action(actions)` 執行清單並回傳結果的 dict，`execute_files([...])` 執行檔案，`execute_one(["WR_get_title"])` 執行一個動作並回傳它的值，失敗時拋出例外。`add_command_to_executor({"my_step": func})` 可加入自己的指令。

完整語言請見[動作執行器頁面](../docs/source/Zh/doc/action_executor/action_executor_doc.rst)。所有指令列在[指令參考](../docs/reference/command_reference.md)，也可以用 `webrunner --list-commands` 列出。

## 後端

| 後端 | 指令 | 說明 |
|---|---|---|
| Selenium（預設） | `WR_*` | Chrome、Chromium、Firefox、Edge、Safari、Internet Explorer；自架的 Selenium Grid |
| Playwright | `WR_pw_*` | Chromium、Firefox、WebKit；trace、錄影、自動等待 |
| Playwright 非同步 | `WR_apw_*` | `--parallel-mode async`：一個瀏覽器執行多個檔案，每個檔案一個 context |
| Appium | `WR_appium_*` | Android 與 iOS 工作階段，以 Selenium 指令操作 |

`--backend playwright` 會在執行前翻譯 Selenium 動作檔，`--backend selenium` 則翻譯 Playwright 動作檔。檔案中有指令沒有忠實的對應時，會拒絕執行，並在訊息中列出每個這種指令。兩個後端並不完全相同，[後端頁面](../docs/source/Zh/doc/backends/backends_doc.rst)逐一比較各指令。

WebRunner 不包含商業瀏覽器雲端的連接器。請使用自架的 Selenium Grid（`docker/docker-compose.yml` 可啟動一個）或本機的 Appium 伺服器。

## 命令列

```bash
webrunner -e login.json                                    # 一個檔案
webrunner -d actions                                       # 目錄中的所有檔案
webrunner -d actions --tag smoke --exclude-tag slow        # 依 meta.tags 挑選
webrunner -d actions --parallel 4 --parallel-mode process  # 平行執行，每個 worker 一個行程
webrunner -d actions --shard 1/4                           # 四個固定分片之一
webrunner -d actions --ledger ledger.json                  # 記錄每個檔案通過或失敗
webrunner -d actions --rerun-failed ledger.json            # 只執行上次失敗的檔案
webrunner -d actions --changed-since origin/main           # 有變更的檔案，以及共用其定位器的檔案
webrunner -d actions --env staging --var retries=3         # .env.staging 與一個變數
webrunner -d actions --report out/run --report-format html,junit
webrunner -e login.json --step                             # 每個動作前暫停
webrunner --lint actions                                   # 不執行，只找出錯誤
webrunner --format actions                                 # 標準排版
```

平行執行瀏覽器時，請使用 `--parallel-mode process` 或 `async`：預設的 thread 模式會讓所有 worker 共用一個瀏覽器。

預設值可以寫在 `webrunner.toml`，或 `pyproject.toml` 的 `[tool.webrunner]` 之下。命令列旗標優先於檔案：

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

傳給 `--config`、`--init`、`--report`、`--merge-reports`、`--export-schema`、`--lint` 與 `--format` 的路徑必須位於工作目錄內。所有旗標請見[命令列頁面](../docs/source/Zh/doc/cli/cli_doc.rst)與 `webrunner --help`。

## 報告與診斷

`--report BASE` 會開啟紀錄並寫出報告，`--report-format` 選擇格式。

| 格式 | 檔案 |
|---|---|
| `json` | `BASE_success.json`、`BASE_failure.json` |
| `html` | `BASE.html` |
| `xml` | `BASE_success.xml`、`BASE_failure.xml` |
| `junit` | `BASE_junit.xml` |
| `allure` | `BASE_allure/` |
| `interactive` | `BASE_interactive.html`：步驟時間軸，含截圖、斷言差異、網路瀑布圖與無障礙問題 |

報告列出每一個步驟：操作瀏覽器的呼叫，以及沒有操作瀏覽器的指令，例如 `WR_assert_var` 或 HTTP 檢查。在 `webrunner.toml` 設定 `failure_screenshot_dir` 後，互動式報告也會包含失敗時的截圖：

<p align="center">
  <img src="https://raw.githubusercontent.com/Jeffrey-Automations/WebRunner/dev/docs/source/_static/intro/report.png" alt="互動式報告：失敗的 WR_assert_var 步驟，含預期值、實際值與頁面截圖" width="720">
</p>

`--merge-reports OUT BASE...` 合併多個分片的報告。`--failure-bundle DIR` 會為每個失敗的動作寫出 zip，內含動作、錯誤、截圖與頁面的 HTML。

重試、失敗截圖、OpenTelemetry、即時與歷史儀表板，以及重播工作室，請見[可觀測性頁面](../docs/source/Zh/doc/observability/observability_doc.rst)。

<p align="center">
  <img src="https://raw.githubusercontent.com/Jeffrey-Automations/WebRunner/dev/docs/source/_static/intro/dashboard.png" alt="歷史儀表板：36 次執行、通過率 88.9%、通過、失敗與不穩定的測試，以及每日通過率" width="720">
</p>

WebRunner 將警告與錯誤寫入 `~/.je_web_runner/logs/WEBRunner.log`。`WEBRUNNER_LOG_PATH` 可指定另一個檔案，`WEBRUNNER_LOG_DIR` 可指定另一個目錄。

## 在 CI 中執行

**GitHub Actions。** 本儲存庫本身也是一個 action：

```yaml
- uses: actions/checkout@<commit sha>
- uses: Jeffrey-Automations/WebRunner@<commit sha>
  with:
    actions-dir: actions
    report: reports/run
    shard: 1/4
```

**pytest。** 安裝 WebRunner 時會加入 pytest 外掛。專案指定動作檔之前，它不會有任何作用。指定後，每個檔案就是一個測試：

```toml
[tool.pytest.ini_options]
webrunner_action_paths = ["actions"]
```

**容器。** 每個正式版都會發佈一個包含 Chromium 與 WebRunner 的映像檔：

```bash
docker run --rm --shm-size=1g -v "$PWD:/work" ghcr.io/jeffrey-automations/webrunner-runner -d actions --report reports/run
```

輸入、選項與範例請見 [CI 頁面](../docs/source/Zh/doc/ci/ci_doc.rst)。

## 編輯器、MCP 與 AI

- **編輯器支援。** `webrunner-lsp` 是動作檔的語言伺服器，提供補全、說明、檢查、快速修正與格式化，請見[編輯器設定](../docs/ide/action-lsp.md)。沒有語言用戶端的編輯器，可使用 `--export-schema` 寫出的 JSON schema。
- **MCP 伺服器。** `webrunner-mcp` 讓 MCP 用戶端撰寫、檢查並執行動作檔。預設工具清單（31 個工具）包含 `webrunner_run_actions`，涵蓋全部 1206 個 `WR_*` 指令，但安全政策拒絕的除外。請見 [MCP 頁面](../docs/source/Zh/doc/mcp_claude/mcp_claude_doc.rst)。
- **錄製器。** `WR_recorder_start` 與 `WR_recorder_save` 將點擊與輸入轉成動作檔。密碼與其他敏感的值會被遮蔽。
- **本地瀏覽器代理。** `webrunner --agent-task task.json` 執行任務，並由程式檢查成功條件。自動規劃需要本地的 Ollama 模型，固定步驟則不需要模型。請見[本地代理](../docs/source/Zh/doc/integrations/local_agent_doc.rst)。
- **Issue worker。** `webrunner-issue-worker` 以本地模型將加上標籤的 GitHub 或 Jira issue 轉成待審查的 pull request。請見[設定指南](../docs/source/Zh/doc/integrations/issue_worker_doc.rst)。
- **LLM 輔助。** 定位器建議、失敗摘要，以及由一般文字產生草稿。WebRunner 沒有內建 LLM 用戶端：`set_llm_callable(fn)` 接受任何由提示產生文字的函式。

## 測試函式庫

`je_web_runner.api` 將輔助函式庫依主題分組。全部都能匯入，而且幾乎都有對應的 `WR_*` 指令。[函式庫索引](../docs/reference/utils_index.md)以一行說明每個函式庫。

| 主題 | 內容 |
|---|---|
| `accessibility_i18n` | 螢幕閱讀器順序、強制色彩、偽在地化、由右至左的版面、OCR |
| `ai` | LLM 輔助、測試修復、失敗分流，以及 RAG、工具呼叫與幻覺的檢查 |
| `api_testing` | HTTP、OAuth、GraphQL、gRPC、OpenAPI 偏移、限流、分頁、HAR 工具 |
| `audit` | CORS、CSP、cookie、點擊劫持、開放式轉址、TLS、子資源完整性、機密、SBOM |
| `authoring` | 格式化工具、Markdown 轉動作、範本、Selenium 轉 Playwright、工作區產生器 |
| `debugging` | 跨瀏覽器比較、pull request 留言、瀏覽器擴充功能測試 |
| `diagnostics` | OpenTelemetry 橋接、後端日誌關聯、主控台錯誤預算 |
| `frontend` | 裝置模擬、地理位置與地區、分頁、shadow DOM、Storybook |
| `governance` | 不穩定的測試、隔離、負責人、測試債、成本、pull request 風險、合併閘門 |
| `infra` | 驅動程式釘選、Kubernetes Job、pipeline、環境鎖定檔、監看模式 |
| `messaging` | 郵件、推播、一次性驗證碼、webhook、訊息佇列、聊天摘要 |
| `mobile`、`mobile_pwa` | Appium 手勢；觸控、viewport、虛擬鍵盤、下拉重新整理 |
| `networking` | API 模擬、合約測試、模擬服務、HAR 重播 |
| `observability` | 時間軸、失敗包、trace 錄製、OTLP 匯出、CDP 錄製 |
| `orchestration` | A/B 執行、角色、多使用者、功能旗標、混沌測試、資料集、資料庫快照 |
| `performance` | Web Vitals、Lighthouse、bundle 與第三方預算、負載測試 |
| `platform` | CDP、BiDi、Chrome 設定檔、擴充功能、Selenium Grid、AutoControl |
| `quality` | 無障礙與效能趨勢、失敗分群、預算 |
| `reliability` | 依失敗類型重試、瀏覽器池、智慧等待、節流 |
| `security` | 個人資料掃描、授權、CSP 報告、cookie 同意、標頭竄改 |
| `test_data` | 資料庫測試資料、錄製與重播、表單填寫 |
| `tooling` | 錄製器、schema、Page Object 產生器、重播工作室、儀表板 |
| `web_platform` | WebSocket、SSE、WebRTC、儲存空間、service worker、WebAuthn、付款、裝置 API |

```python
from je_web_runner.api import quality, security
```

## 安全

動作檔可以操作瀏覽器並呼叫其他系統，所以請把不是你寫的動作檔，當成不是你寫的腳本來看待。

- `executor.set_allow_arbitrary_script(False)` 會拒絕執行 JavaScript 或原始 CDP 的指令。
- `WR_add_package_to_executor` 會拒絕宿主程式沒有以 `executor.allow_packages(...)` 列出的所有 Python 套件。
- TCP 伺服器預設綁定 `localhost`，而且沒有驗證。對外開放前，請傳入 `auth_token`、`certfile` 與 `keyfile`。
- MCP 執行工具會拒絕載入套件、重新開啟指令碼閘門、連線到引數指定的主機、啟動行程或操作桌面的指令。`WEBRUNNER_MCP_ROOT` 限制它們能讀寫哪些檔案。

回報漏洞的方式請見 [SECURITY.md](../SECURITY.md)。

## 範例

| 檔案 | 示範內容 |
|---|---|
| `examples/quick_smoke.json` | 最小的實用動作檔 |
| `examples/intro/checkout.json` | 介紹影片中的商店測試，含所用的頁面 |
| `examples/flow/suite.json` | 變數、迴圈、條件、setup 與 teardown、呼叫檔案；使用本機頁面，不需要網路 |
| `examples/google_search.py` | 同意對話框、輸入、讀取結果 |
| `examples/form_submit.py` | 以測試資料填寫表單，並比較瀏覽器狀態 |
| `examples/smart_wait_demo.py` | 等待請求與頁面變化、記憶體成長 |
| `examples/fanout_demo.py` | 平行 HTTP 檢查 |
| `examples/pii_redact_demo.py` | 找出並遮蔽個人資料 |
| `examples/agent_form.json` | 本地代理的任務 |
| `examples/managed_readonly_review.py` | 供宿主程式使用、受政策限制的瀏覽器工作階段 |
| `examples/ci/webrunner-shards.yml` | 使用分片並合併報告的 GitHub Actions 工作流程 |

執行方式請見[範例頁面](../docs/source/Zh/doc/cookbook/cookbook_doc.rst)。

## 公開 API 與棄用政策

其他程式可以依賴以下項目，本政策也只涵蓋這些項目：

| 介面 | 涵蓋範圍 |
| --- | --- |
| 頂層名稱 | `je_web_runner.__all__` 列出的所有名稱（`from je_web_runner import …`） |
| CLI | `python -m je_web_runner` 的旗標，包括原有的 `-e/--execute_file`、`-d/--execute_dir` 與 `--execute_str`（含 Windows 上雙重編碼的 JSON） |
| 動作 JSON | 註冊在 `executor.event_dict` 的 `WR_*` 指令名稱，以及動作檔頂層的 `webdriver_wrapper` / `meta` 鍵 |
| Socket 伺服器 | `start_web_runner_socket_server`、`send_command`、`read_frame`、`encode_frame` 與長度前綴的訊框格式 |
| 支援的模組路徑 | `je_web_runner.utils.executor.action_executor`（`executor`、`execute_one`）、`je_web_runner.utils.logging.loggin_instance`（`web_runner_logger`、`WebRunnerLoggingHandler`）、`je_web_runner.webdriver.webdriver_wrapper`（`WebDriverWrapper`、`webdriver_wrapper_instance`，以及供 patch 的 `_options_dict` / `_webdriver_dict` / `_webdriver_manager_dict`） |

支援這三個模組路徑，是因為有其他儲存庫匯入它們。其中任何一個消失時，`test/unit_test/test_public_api.py` 就會失敗。

其他一切都可能在任何版本中改變：`je_web_runner.utils` 下的其他模組、以底線開頭的名稱（上述供 patch 的名稱除外）、報告檔的結構，以及日誌格式。

淘汰公開項目時：

1. 先推出替代項目，舊名稱保留為別名。
2. 別名會發出 `DeprecationWarning` 並指出替代項目，發行說明也會說明。
3. 別名至少再保留兩個版本，移除它的版本會在發行說明中註明。
4. `architecture.md` §6 的跨專案合約，只會與使用它的專案一起變更。

較舊的指令名稱（`WR_get_webdriver_manager`、`WR_SaveTestObject`、`WR_quit` 等）仍然有效。`webrunner --migrate actions` 會將它們改寫為目前的名稱，加上 `--migrate-dry-run` 則只列出變更。

## 文件

| 文件 | 用途 |
|---|---|
| [手冊（繁體中文）](../docs/source/Zh/zh_index.rst) · [Manual (English)](../docs/source/Eng/eng_index.rst) | WebRunner 各部分的指南 |
| [指令參考](../docs/reference/command_reference.md) | 所有 `WR_*` 指令與其引數 |
| [函式庫索引](../docs/reference/utils_index.md) | 每個輔助函式庫的一行說明 |
| [動作檔 schema](../docs/reference/webrunner-action-schema.json) | 供編輯器與驗證工具使用的 JSON schema |
| [architecture.md](../architecture.md) | 分層、主要流程、擴充點、與其他專案的合約 |
| [docs/updates](../docs/updates/README.md) | 各月份的變更內容 |

## 開發

```bash
pip install -r requirements.txt -r dev_requirements.txt
python -m pytest test/unit_test           # 不需要瀏覽器
python -m pytest test/integration_test    # 本機伺服器、SQLite 與子行程
```

`test/e2e_test` 需要 Selenium Grid：在 `docker/` 執行 `docker compose up -d`，並設定 `WEBRUNNER_E2E_HUB`。分支與檢查請見 [CONTRIBUTING.md](../CONTRIBUTING.md)。

## 支援的瀏覽器與平台

| 瀏覽器 | Selenium 名稱 | Playwright 名稱 |
|---|---|---|
| Google Chrome | `chrome` | `chromium` |
| Chromium | `chromium` | `chromium` |
| Mozilla Firefox | `firefox` | `firefox` |
| Microsoft Edge | `edge` | `chromium` |
| Apple Safari | `safari` | `webkit`（是引擎，不是 Safari 本身） |
| Internet Explorer | `ie` | 不提供 |

支援 Windows、macOS、Linux 與 Raspberry Pi。

## 授權

[MIT](../LICENSE)
