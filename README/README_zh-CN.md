# WebRunner

<p align="center">
  <strong>以 Python 或 JSON 动作文件驱动的网页自动化与测试，使用 Selenium 或 Playwright。</strong>
</p>

<p align="center">
  <a href="https://pypi.org/project/je-web-runner/"><img src="https://img.shields.io/pypi/v/je_web_runner" alt="PyPI Version"></a>
  <a href="https://pypi.org/project/je-web-runner/"><img src="https://img.shields.io/pypi/pyversions/je_web_runner" alt="Python Version"></a>
  <a href="https://github.com/Jeffrey-Automations/WebRunner/blob/main/LICENSE"><img src="https://img.shields.io/github/license/Jeffrey-Automations/WebRunner" alt="License"></a>
  <a href="https://webrunner.readthedocs.io/en/latest/"><img src="https://readthedocs.org/projects/webrunner/badge/?version=latest" alt="Documentation Status"></a>
</p>

<p align="center">
  <a href="../README.md">English</a> |
  <a href="README_zh-TW.md">繁體中文</a>
</p>

---

WebRunner（`je_web_runner`）运行浏览器测试与自动化。你以 JSON 动作文件或 Python 描述步骤，WebRunner 负责操作浏览器、记录每个步骤并写出报告。默认后端是 Selenium，Playwright 是可选的。

本页说明入门所需的内容。完整手册有[繁体中文](../docs/source/Zh/zh_index.rst)与[英文](../docs/source/Eng/eng_index.rst)，并发布在 [Read the Docs](https://webrunner.readthedocs.io/en/latest/)。

<p align="center">
  <a href="https://cdn.jsdelivr.net/gh/Jeffrey-Automations/WebRunner@dev/docs/source/_static/intro/intro_zh-CN.mp4"><img src="https://raw.githubusercontent.com/Jeffrey-Automations/WebRunner/dev/docs/source/_static/intro/poster_zh-CN.png" alt="介绍视频，70 秒，无声：动作文件在浏览器中运行，一项检查失败，报告说明原因" width="860"></a>
</p>

## 目录

- [功能](#功能)
- [安装](#安装)
- [快速开始](#快速开始)
- [动作文件](#动作文件)
- [后端](#后端)
- [命令行](#命令行)
- [报告与诊断](#报告与诊断)
- [在 CI 中运行](#在-ci-中运行)
- [编辑器、MCP 与 AI](#编辑器mcp-与-ai)
- [测试函数库](#测试函数库)
- [安全](#安全)
- [示例](#示例)
- [公开 API 与弃用政策](#公开-api-与弃用政策)
- [文档](#文档)
- [开发](#开发)
- [支持的浏览器与平台](#支持的浏览器与平台)
- [许可证](#许可证)

## 功能

- **动作文件。** 一个测试就是一份 `WR_*` 命令的 JSON 列表，支持变量、条件、循环、setup 与 teardown、数据集，以及调用其他文件。相同的命令也能在 Python 中使用。
- **两个后端。** 同一份动作文件可以在 Selenium 上运行，加上 `--backend playwright` 则在 Playwright 上运行。
- **测试运行。** 标签、依赖、并行 worker、分片、只重新运行失败的文件，以及按变更内容挑选测试。
- **报告。** HTML、JSON、XML、JUnit XML、Allure，以及单个文件的交互式 HTML 报告。
- **诊断。** 每个失败的截图、zip 失败包或 Playwright trace，以及重试、OpenTelemetry span 与两个仪表板。
- **浏览器以外的检查。** HTTP、GraphQL、gRPC 与数据库检查、无障碍、性能预算、安全响应头、视觉对比、不稳定测试跟踪等，都能从动作文件调用。
- **工具。** Linter、格式化工具、录制器、供编辑器使用的语言服务器、pytest 插件、GitHub Action，以及供 AI 客户端使用的 MCP 服务器。

## 安装

需要 Python **3.11 或更新版本**。

```bash
pip install je_web_runner        # 稳定版
pip install je_web_runner_dev    # 跟随 dev 分支
```

可选的包，只有使用对应功能时才需要：

| 安装 | 用途 |
|---|---|
| `pip install playwright`，再运行 `python -m playwright install` | Playwright 后端（`WR_pw_*`）、异步运行（`WR_apw_*`） |
| `pip install je_web_runner[autocontrol]` | 通过 AutoControl 使用真实的鼠标、键盘与屏幕（`WR_ac_*`） |
| `pip install Appium-Python-Client` | 移动设备会话（`WR_appium_*`） |
| `pip install sqlalchemy` | 数据库检查（`WR_db_*`） |
| `pip install faker` | 随机测试数据（`WR_faker_*`） |
| `pip install testcontainers` | 用完即弃的 Postgres 与 Redis（`WR_tc_*`） |
| `pip install locust` | 负载测试（`WR_locust_*`） |
| `pip install opentelemetry-sdk` | 每个动作一个 trace span |
| `pip install websocket-client` | 背景 CDP 事件监听器 |
| `pip install tzdata` | 在 Windows 上使用命名时区（`WR_dst_boundary_test_*`） |

## 快速开始

### 使用动作文件

将以下内容保存为 `hello.json`：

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

运行并写出报告：

```bash
webrunner -e hello.json --report hello
```

`webrunner` 与 `python -m je_web_runner` 相同。有动作失败时，结束代码为 1。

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

### 创建项目

```bash
webrunner --init my_tests
```

这会写出起始工作区：示例动作文件、供编辑器使用的 JSON schema、pre-commit hook 与 GitHub Actions 工作流。已存在的文件会保留。

## 动作文件

动作是一份列表：先是命令名称，然后是参数。

```python
["command"]                              # 没有参数
["command", {"key": "value"}]            # 关键字参数
["command", [arg1, arg2]]                # 位置参数
["command", [arg1], {"key": "value"}]    # 两者都有
```

文件可以是动作列表，也可以是带有运行设置的对象：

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

- **变量。** `${name}` 读取变量，`${ENV.KEY}` 读取环境变量，`${ROW.column}` 读取目前的数据列。`WR_set_var` 与 `WR_capture` 可保存值。
- **流程控制。** `WR_if`、`WR_for_each`、`WR_repeat`、`WR_while`、`WR_try` 与 `WR_retry_block`。条件是 JSON 对象，不是代码。
- **重复使用。** `WR_call_file` 以参数运行另一个文件。`--locators FILE` 加载命名定位器的文件。
- **数据集。** `meta.dataset` 或 `--dataset` 会为 CSV 或 JSON 的每一行运行一次文件。
- **失败。** 失败的动作会被记录，并继续运行下一个。`meta.fail_fast` 或 `--fail-fast` 会跳过其余动作，`teardown` 则一定会运行。

在 Python 中，`execute_action(actions)` 运行列表并返回结果的 dict，`execute_files([...])` 运行文件，`execute_one(["WR_get_title"])` 运行一个动作并返回它的值，失败时抛出例外。`add_command_to_executor({"my_step": func})` 可加入自己的命令。

完整语言请参阅[动作执行器页面](../docs/source/Zh/doc/action_executor/action_executor_doc.rst)。所有命令列在[命令参考](../docs/reference/command_reference.md)，也可以用 `webrunner --list-commands` 列出。

## 后端

| 后端 | 命令 | 说明 |
|---|---|---|
| Selenium（默认） | `WR_*` | Chrome、Chromium、Firefox、Edge、Safari、Internet Explorer；自建的 Selenium Grid |
| Playwright | `WR_pw_*` | Chromium、Firefox、WebKit；trace、录像、自动等待 |
| Playwright 异步 | `WR_apw_*` | `--parallel-mode async`：一个浏览器运行多个文件，每个文件一个 context |
| Appium | `WR_appium_*` | Android 与 iOS 会话，以 Selenium 命令操作 |

`--backend playwright` 会在运行前翻译 Selenium 动作文件，`--backend selenium` 则翻译 Playwright 动作文件。文件中有命令没有忠实的对应时，会拒绝运行，并在消息中列出每个这种命令。两个后端并不完全相同，[后端页面](../docs/source/Zh/doc/backends/backends_doc.rst)逐一比较各命令。

WebRunner 不包含商业浏览器云服务的连接器。请使用自建的 Selenium Grid（`docker/docker-compose.yml` 可启动一个）或本地的 Appium 服务器。

## 命令行

```bash
webrunner -e login.json                                    # 一个文件
webrunner -d actions                                       # 目录中的所有文件
webrunner -d actions --tag smoke --exclude-tag slow        # 按 meta.tags 挑选
webrunner -d actions --parallel 4 --parallel-mode process  # 并行运行，每个 worker 一个进程
webrunner -d actions --shard 1/4                           # 四个固定分片之一
webrunner -d actions --ledger ledger.json                  # 记录每个文件通过或失败
webrunner -d actions --rerun-failed ledger.json            # 只运行上次失败的文件
webrunner -d actions --changed-since origin/main           # 有变更的文件，以及共用其定位器的文件
webrunner -d actions --env staging --var retries=3         # .env.staging 与一个变量
webrunner -d actions --report out/run --report-format html,junit
webrunner -e login.json --step                             # 每个动作前暂停
webrunner --lint actions                                   # 不运行，只找出错误
webrunner --format actions                                 # 标准排版
```

并行运行浏览器时，请使用 `--parallel-mode process` 或 `async`：默认的 thread 模式会让所有 worker 共用一个浏览器。

默认值可以写在 `webrunner.toml`，或 `pyproject.toml` 的 `[tool.webrunner]` 之下。命令行标志优先于文件：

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

传给 `--config`、`--init`、`--report`、`--merge-reports`、`--export-schema`、`--lint` 与 `--format` 的路径必须位于工作目录内。所有标志请参阅[命令行页面](../docs/source/Zh/doc/cli/cli_doc.rst)与 `webrunner --help`。

## 报告与诊断

`--report BASE` 会开启记录并写出报告，`--report-format` 选择格式。

| 格式 | 文件 |
|---|---|
| `json` | `BASE_success.json`、`BASE_failure.json` |
| `html` | `BASE.html` |
| `xml` | `BASE_success.xml`、`BASE_failure.xml` |
| `junit` | `BASE_junit.xml` |
| `allure` | `BASE_allure/` |
| `interactive` | `BASE_interactive.html`：步骤时间轴，含截图、断言差异、网络瀑布图与无障碍问题 |

报告列出每一个步骤：操作浏览器的调用，以及没有操作浏览器的命令，例如 `WR_assert_var` 或 HTTP 检查。在 `webrunner.toml` 设置 `failure_screenshot_dir` 后，交互式报告也会包含失败时的截图：

<p align="center">
  <img src="https://raw.githubusercontent.com/Jeffrey-Automations/WebRunner/dev/docs/source/_static/intro/report.png" alt="交互式报告：失败的 WR_assert_var 步骤，含预期值、实际值与页面截图" width="720">
</p>

`--merge-reports OUT BASE...` 合并多个分片的报告。`--failure-bundle DIR` 会为每个失败的动作写出 zip，内含动作、错误、截图与页面的 HTML。

重试、失败截图、OpenTelemetry、实时与历史仪表板，以及回放工作室，请参阅[可观测性页面](../docs/source/Zh/doc/observability/observability_doc.rst)。

<p align="center">
  <img src="https://raw.githubusercontent.com/Jeffrey-Automations/WebRunner/dev/docs/source/_static/intro/dashboard.png" alt="历史仪表板：36 次运行、通过率 88.9%、通过、失败与不稳定的测试，以及每日通过率" width="720">
</p>

WebRunner 将警告与错误写入 `~/.je_web_runner/logs/WEBRunner.log`。`WEBRUNNER_LOG_PATH` 可指定另一个文件，`WEBRUNNER_LOG_DIR` 可指定另一个目录。

## 在 CI 中运行

**GitHub Actions。** 本仓库本身也是一个 action：

```yaml
- uses: actions/checkout@<commit sha>
- uses: Jeffrey-Automations/WebRunner@<commit sha>
  with:
    actions-dir: actions
    report: reports/run
    shard: 1/4
```

**pytest。** 安装 WebRunner 时会加入 pytest 插件。项目指定动作文件之前，它不会有任何作用。指定后，每个文件就是一个测试：

```toml
[tool.pytest.ini_options]
webrunner_action_paths = ["actions"]
```

**容器。** 每个正式版都会发布一个包含 Chromium 与 WebRunner 的镜像：

```bash
docker run --rm --shm-size=1g -v "$PWD:/work" ghcr.io/jeffrey-automations/webrunner-runner -d actions --report reports/run
```

输入、选项与示例请参阅 [CI 页面](../docs/source/Zh/doc/ci/ci_doc.rst)。

## 编辑器、MCP 与 AI

- **编辑器支持。** `webrunner-lsp` 是动作文件的语言服务器，提供补全、说明、检查、快速修复与格式化，请参阅[编辑器设置](../docs/ide/action-lsp.md)。没有语言客户端的编辑器，可使用 `--export-schema` 写出的 JSON schema。
- **MCP 服务器。** `webrunner-mcp` 让 MCP 客户端编写、检查并运行动作文件。默认工具列表（31 个工具）包含 `webrunner_run_actions`，涵盖全部 1206 个 `WR_*` 命令，但安全政策拒绝的除外。请参阅 [MCP 页面](../docs/source/Zh/doc/mcp_claude/mcp_claude_doc.rst)。
- **录制器。** `WR_recorder_start` 与 `WR_recorder_save` 将点击与输入转成动作文件。密码与其他敏感的值会被屏蔽。
- **本地浏览器代理。** `webrunner --agent-task task.json` 运行任务，并由程序检查成功条件。自动规划需要本地的 Ollama 模型，固定步骤则不需要模型。请参阅[本地代理](../docs/source/Zh/doc/integrations/local_agent_doc.rst)。
- **Issue worker。** `webrunner-issue-worker` 以本地模型将加上标签的 GitHub 或 Jira issue 转成待审查的 pull request。请参阅[设置指南](../docs/source/Zh/doc/integrations/issue_worker_doc.rst)。
- **LLM 辅助。** 定位器建议、失败摘要，以及用自然语言生成草稿。WebRunner 没有内置 LLM 客户端：`set_llm_callable(fn)` 接受任何由提示生成文本的函数。

## 测试函数库

`je_web_runner.api` 将辅助函数库按主题分组。全部都能导入，而且几乎都有对应的 `WR_*` 命令。[函数库索引](../docs/reference/utils_index.md)以一行说明每个函数库。

| 主题 | 内容 |
|---|---|
| `accessibility_i18n` | 屏幕阅读器顺序、强制色彩、伪本地化、从右到左的布局、OCR |
| `ai` | LLM 辅助、测试修复、失败分诊，以及 RAG、工具调用与幻觉的检查 |
| `api_testing` | HTTP、OAuth、GraphQL、gRPC、OpenAPI 漂移、限流、分页、HAR 工具 |
| `audit` | CORS、CSP、cookie、点击劫持、开放重定向、TLS、子资源完整性、密钥、SBOM |
| `authoring` | 格式化工具、Markdown 转动作、模板、Selenium 转 Playwright、工作区生成器 |
| `debugging` | 跨浏览器比较、pull request 评论、浏览器扩展功能测试 |
| `diagnostics` | OpenTelemetry 桥接、后端日志关联、控制台错误预算 |
| `frontend` | 设备模拟、地理位置与地区、标签页、shadow DOM、Storybook |
| `governance` | 不稳定的测试、隔离、负责人、测试债务、成本、pull request 风险、合并门禁 |
| `infra` | 驱动程序版本锁定、Kubernetes Job、pipeline、环境锁定文件、监视模式 |
| `messaging` | 邮件、推送、一次性验证码、webhook、消息队列、聊天摘要 |
| `mobile`、`mobile_pwa` | Appium 手势；触摸、viewport、虚拟键盘、下拉刷新 |
| `networking` | API 模拟、契约测试、模拟服务、HAR 回放 |
| `observability` | 时间轴、失败包、trace 录制、OTLP 导出、CDP 录制 |
| `orchestration` | A/B 运行、角色、多用户、功能开关、混沌测试、数据集、数据库快照 |
| `performance` | Web Vitals、Lighthouse、bundle 与第三方预算、负载测试 |
| `platform` | CDP、BiDi、Chrome 配置文件、扩展功能、Selenium Grid、AutoControl |
| `quality` | 无障碍与性能趋势、失败聚类、预算 |
| `reliability` | 按失败类型重试、浏览器池、智能等待、节流 |
| `security` | 个人数据扫描、许可证、CSP 报告、cookie 同意、请求头篡改 |
| `test_data` | 数据库测试数据、录制与回放、表单填写 |
| `tooling` | 录制器、schema、Page Object 生成器、回放工作室、仪表板 |
| `web_platform` | WebSocket、SSE、WebRTC、存储、service worker、WebAuthn、付款、设备 API |

```python
from je_web_runner.api import quality, security
```

## 安全

动作文件可以操作浏览器并调用其他系统，所以请把不是你写的动作文件，当成不是你写的脚本来看待。

- `executor.set_allow_arbitrary_script(False)` 会拒绝运行 JavaScript 或原始 CDP 的命令。
- `WR_add_package_to_executor` 会拒绝宿主程序没有以 `executor.allow_packages(...)` 列出的所有 Python 包。
- TCP 服务器默认绑定 `localhost`，而且没有身份验证。对外开放前，请传入 `auth_token`、`certfile` 与 `keyfile`。
- MCP 运行工具会拒绝加载包、重新打开脚本闸门、连接到参数指定的主机、启动进程或操作桌面的命令。`WEBRUNNER_MCP_ROOT` 限制它们能读写哪些文件。

报告漏洞的方式请参阅 [SECURITY.md](../SECURITY.md)。

## 示例

| 文件 | 示范内容 |
|---|---|
| `examples/quick_smoke.json` | 最小的实用动作文件 |
| `examples/intro/checkout.json` | 介绍视频中的商店测试，含所用的页面 |
| `examples/flow/suite.json` | 变量、循环、条件、setup 与 teardown、调用文件；使用本地页面，不需要网络 |
| `examples/google_search.py` | 同意对话框、输入、读取结果 |
| `examples/form_submit.py` | 以测试数据填写表单，并比较浏览器状态 |
| `examples/smart_wait_demo.py` | 等待请求与页面变化、内存增长 |
| `examples/fanout_demo.py` | 并行 HTTP 检查 |
| `examples/pii_redact_demo.py` | 找出并屏蔽个人数据 |
| `examples/agent_form.json` | 本地代理的任务 |
| `examples/managed_readonly_review.py` | 供宿主程序使用、受政策限制的浏览器会话 |
| `examples/ci/webrunner-shards.yml` | 使用分片并合并报告的 GitHub Actions 工作流 |

运行方式请参阅[示例页面](../docs/source/Zh/doc/cookbook/cookbook_doc.rst)。

## 公开 API 与弃用政策

其他程序可以依赖以下项目，本政策也只涵盖这些项目：

| 接口 | 涵盖范围 |
| --- | --- |
| 顶层名称 | `je_web_runner.__all__` 列出的所有名称（`from je_web_runner import …`） |
| CLI | `python -m je_web_runner` 的标志，包括原有的 `-e/--execute_file`、`-d/--execute_dir` 与 `--execute_str`（含 Windows 上双重编码的 JSON） |
| 动作 JSON | 注册在 `executor.event_dict` 的 `WR_*` 命令名称，以及动作文件顶层的 `webdriver_wrapper` / `meta` 键 |
| Socket 服务器 | `start_web_runner_socket_server`、`send_command`、`read_frame`、`encode_frame` 与长度前缀的帧格式 |
| 支持的模块路径 | `je_web_runner.utils.executor.action_executor`（`executor`、`execute_one`）、`je_web_runner.utils.logging.loggin_instance`（`web_runner_logger`、`WebRunnerLoggingHandler`）、`je_web_runner.webdriver.webdriver_wrapper`（`WebDriverWrapper`、`webdriver_wrapper_instance`，以及供 patch 的 `_options_dict` / `_webdriver_dict` / `_webdriver_manager_dict`） |

支持这三个模块路径，是因为有其他仓库导入它们。其中任何一个消失时，`test/unit_test/test_public_api.py` 就会失败。

其他一切都可能在任何版本中改变：`je_web_runner.utils` 下的其他模块、以下划线开头的名称（上述供 patch 的名称除外）、报告文件的结构，以及日志格式。

淘汰公开项目时：

1. 先推出替代项目，旧名称保留为别名。
2. 别名会发出 `DeprecationWarning` 并指出替代项目，发行说明也会说明。
3. 别名至少再保留两个版本，移除它的版本会在发行说明中注明。
4. `architecture.md` §6 的跨项目契约，只会与使用它的项目一起变更。

较旧的命令名称（`WR_get_webdriver_manager`、`WR_SaveTestObject`、`WR_quit` 等）仍然有效。`webrunner --migrate actions` 会将它们改写为目前的名称，加上 `--migrate-dry-run` 则只列出变更。

## 文档

| 文档 | 用途 |
|---|---|
| [手册（繁体中文）](../docs/source/Zh/zh_index.rst) · [Manual (English)](../docs/source/Eng/eng_index.rst) | WebRunner 各部分的指南 |
| [命令参考](../docs/reference/command_reference.md) | 所有 `WR_*` 命令与其参数 |
| [函数库索引](../docs/reference/utils_index.md) | 每个辅助函数库的一行说明 |
| [动作文件 schema](../docs/reference/webrunner-action-schema.json) | 供编辑器与验证工具使用的 JSON schema |
| [architecture.md](../architecture.md) | 分层、主要流程、扩展点、与其他项目的契约 |
| [docs/updates](../docs/updates/README.md) | 各月份的变更内容 |

## 开发

```bash
pip install -r requirements.txt -r dev_requirements.txt
python -m pytest test/unit_test           # 不需要浏览器
python -m pytest test/integration_test    # 本地服务器、SQLite 与子进程
```

`test/e2e_test` 需要 Selenium Grid：在 `docker/` 运行 `docker compose up -d`，并设置 `WEBRUNNER_E2E_HUB`。分支与检查请参阅 [CONTRIBUTING.md](../CONTRIBUTING.md)。

## 支持的浏览器与平台

| 浏览器 | Selenium 名称 | Playwright 名称 |
|---|---|---|
| Google Chrome | `chrome` | `chromium` |
| Chromium | `chromium` | `chromium` |
| Mozilla Firefox | `firefox` | `firefox` |
| Microsoft Edge | `edge` | `chromium` |
| Apple Safari | `safari` | `webkit`（是引擎，不是 Safari 本身） |
| Internet Explorer | `ie` | 不提供 |

支持 Windows、macOS、Linux 与 Raspberry Pi。

## 许可证

[MIT](../LICENSE)
