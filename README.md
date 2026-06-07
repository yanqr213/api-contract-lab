# API Contract Lab

API Contract Lab 是一个本地优先的 OpenAPI/HTTP API 契约测试工具。它用 JSON 契约描述端点、请求、响应状态码和响应断言，然后通过 CLI 运行真实 HTTP 请求，输出 JSON 或 Markdown 报告。

它面向后端工程师、SDK 维护者、QA 和小团队，适合放进本地开发、CI、发布前冒烟测试和第三方 API 兼容性检查流程。

## 特性

- 零运行时依赖：核心功能只使用 Python 标准库。
- 真实 HTTP runner：支持 `GET`、`POST`、headers、JSON body、timeout。
- 契约驱动：使用 JSON 文件定义 API 契约，附带 JSON Schema。
- 断言能力：支持状态码、JSON path 等值、JSON path 存在、JSON 类型、正文包含、header 等值。
- 报告输出：支持机器可读 JSON 和人类可读 Markdown。
- 运行控制：支持 `--fail-fast`。
- 示例服务：内置本地 sample HTTP server，方便试跑和测试。
- 测试覆盖：parser、assertion、runner、本地 HTTP server、reporter、CLI。

## 安装

需要 Python 3.9+。

```bash
python -m pip install -e .
```

安装后可以运行：

```bash
api-contract-lab doctor
api-contract-lab doctor --json
```

也可以不安装，直接在项目根目录运行：

```bash
python -m api_contract_lab.cli doctor
```

## 快速开始

启动示例 API：

```bash
api-contract-lab sample-server --port 18080
```

在另一个终端运行示例契约：

```bash
api-contract-lab run examples/sample-contract.json
```

输出 JSON 报告：

```bash
api-contract-lab run examples/sample-contract.json --json
```

写入 Markdown 报告：

```bash
api-contract-lab run examples/sample-contract.json --format markdown --output reports/sample-report.md
```

失败即停止：

```bash
api-contract-lab run examples/failing-contract.json --fail-fast
```

## 契约格式

当前版本支持 JSON 契约。YAML 是计划中的扩展点；为了保持零依赖，项目暂未内置 PyYAML。

最小契约：

```json
{
  "version": "1",
  "name": "my-api-contract",
  "base_url": "http://127.0.0.1:18080",
  "timeout": 3,
  "headers": {
    "User-Agent": "api-contract-lab"
  },
  "cases": [
    {
      "name": "health endpoint",
      "request": {
        "method": "GET",
        "path": "/health"
      },
      "expect_status": 200,
      "assertions": [
        { "type": "json_path_equals", "path": "$.ok", "expected": true }
      ]
    }
  ]
}
```

字段说明：

| 字段 | 说明 |
| --- | --- |
| `name` | 契约名称，会出现在报告中 |
| `base_url` | 请求基础地址 |
| `headers` | 契约级默认 headers |
| `timeout` | 默认超时时间，单位秒 |
| `cases` | 测试用例数组 |
| `request.method` | 支持 `GET` 和 `POST` |
| `request.path` | 相对路径或完整 URL |
| `request.headers` | 用例级 headers，会覆盖同名默认 header |
| `request.body` | POST JSON body |
| `expect_status` | 期望状态码，支持整数或整数数组 |
| `assertions` | 响应断言数组 |

完整结构可参考 [schemas/contract.schema.json](schemas/contract.schema.json)。

## 断言类型

### `json_path_equals`

检查 JSON path 的值是否等于期望值。

```json
{ "type": "json_path_equals", "path": "$.user.id", "expected": 1 }
```

### `json_path_exists`

检查 JSON path 是否存在。

```json
{ "type": "json_path_exists", "path": "$.data.items[0]" }
```

### `json_path_type`

检查 JSON path 对应值的类型。支持 `string`、`number`、`integer`、`boolean`、`object`、`array`、`null`。

```json
{ "type": "json_path_type", "path": "$.name", "expected": "string" }
```

### `body_contains`

检查响应正文文本是否包含指定字符串。

```json
{ "type": "body_contains", "expected": "created" }
```

### `header_equals`

检查响应 header 是否等于期望值。header 名建议使用小写。

```json
{ "type": "header_equals", "field": "content-type", "expected": "application/json; charset=utf-8" }
```

## JSON Path 支持范围

当前内置轻量 JSON path reader，支持：

- 根节点 `$`
- 对象字段：`$.user.name`
- 数组索引：`$.items[0].id`

暂不支持通配符、过滤器、切片和递归查找。

## CLI

```bash
api-contract-lab --help
api-contract-lab doctor [--json]
api-contract-lab run CONTRACT [--format json|markdown] [--json] [--output PATH] [--fail-fast]
api-contract-lab sample-server [--host 127.0.0.1] [--port 18080]
```

退出码：

| 退出码 | 含义 |
| --- | --- |
| `0` | 契约通过，或诊断命令成功 |
| `1` | 契约运行完成但存在失败用例 |
| `2` | 契约文件无效或 CLI 使用错误 |

## 报告

JSON 报告适合 CI 和自动化系统读取：

```bash
api-contract-lab run examples/sample-contract.json --json
```

Markdown 报告适合发给团队或贴到 issue/PR：

```bash
api-contract-lab run examples/sample-contract.json --output reports/sample-report.md
```

## 开发

安装为可编辑包后运行测试：

```bash
python -m pip install -e .
python -m unittest discover -s tests
```

项目结构：

```text
src/api_contract_lab/
  assertions.py      响应断言
  cli.py             命令行入口
  contract.py        契约加载与校验
  json_path.py       轻量 JSON path reader
  reporter.py        JSON/Markdown 报告
  runner.py          HTTP runner
  sample_server.py   示例本地 HTTP 服务
```

## 安全与隐私

API Contract Lab 本身不需要 token，也不会读取 GitHub token 或其它平台 token。契约中的 headers 会被原样发送到目标 API，因此请不要把真实密钥提交到仓库。建议通过本地未提交的契约文件或 CI secret 注入敏感 header。

## 路线图

- YAML 契约支持，可选依赖 PyYAML。
- 更完整的 OpenAPI 导入与契约生成。
- 更多断言：正则匹配、数值范围、数组长度、JSON Schema 子校验。
- JUnit XML 报告。
- header 和 body 的敏感字段脱敏策略。

---

## English

API Contract Lab is a local-first OpenAPI/HTTP API contract testing CLI. It reads JSON contract files, sends real HTTP requests, evaluates response assertions, and writes JSON or Markdown reports.

It is designed for backend engineers, SDK maintainers, QA engineers, and small teams who need lightweight API compatibility checks in local development or CI.

### Features

- Zero runtime dependencies: the core uses only the Python standard library.
- Real HTTP execution with `GET`, `POST`, headers, JSON body, and timeouts.
- JSON contract format with a bundled JSON Schema.
- Assertions for status code, JSON path equality, JSON path existence, JSON value type, body text, and headers.
- JSON and Markdown reports.
- `--fail-fast` execution mode.
- Built-in sample local HTTP server.
- Tests for parser, assertions, runner, reporter, and CLI.

### Install

```bash
python -m pip install -e .
```

### Quick Start

Run the sample server:

```bash
api-contract-lab sample-server --port 18080
```

Run the sample contract:

```bash
api-contract-lab run examples/sample-contract.json
```

Generate JSON:

```bash
api-contract-lab run examples/sample-contract.json --json
```

Generate Markdown:

```bash
api-contract-lab run examples/sample-contract.json --format markdown --output reports/sample-report.md
```

### Contract Format

The current release supports JSON contracts only. YAML support is intentionally left as a future extension to keep the tool dependency-free.

See [examples/sample-contract.json](examples/sample-contract.json) and [schemas/contract.schema.json](schemas/contract.schema.json).

### Development

```bash
python -m pip install -e .
python -m unittest discover -s tests
```

API Contract Lab does not require authentication and does not read GitHub tokens. Do not commit real secrets in contract files.
