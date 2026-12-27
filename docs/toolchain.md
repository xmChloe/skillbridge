# 工具链与环境配置

> 目标：证明“需求 → 设计 → AI 实现 → Git/PR → 测试/CI”不是写在 README 里的口号，而是有真实配置和运行记录。

## 1. 工具链总览

| 环节 | 工具 | 本仓库中的证据 |
|---|---|---|
| 需求 / 任务 | GitHub Issues + status 标签 | [Issues 1—6](https://github.com/xmChloe/skillbridge/issues)，全部带 Given-When-Then |
| 开发环境 | VS Code + Git + GitHub | [`.vscode/settings.json`](../.vscode/settings.json)、[`.vscode/extensions.json`](../.vscode/extensions.json) |
| AI 编程助手 | DeepSeek Harness（AI coding agent） | [`prompt_contract.md`](../prompt_contract.md)、[`.cursorrules`](../.cursorrules) |
| 后端 | Python 3.8+ / stdlib `wsgiref` / SQLite / Jinja2 | [`skillbridge/`](../skillbridge/) |
| 测试 | PyTest + pytest-cov | [`tests/`](../tests/)、[`pyproject.toml`](../pyproject.toml) |
| CI | GitHub Actions | [`.github/workflows/ci.yml`](../.github/workflows/ci.yml)、[Actions 运行记录](https://github.com/xmChloe/skillbridge/actions) |

## 2. VS Code 配置

本仓库提供可直接使用的 workspace 设置：

- `python.testing.pytestEnabled`: 打开测试面板即可发现 `tests/`。
- `python.testing.pytestArgs`: 默认只跑 `tests/`。
- `python.analysis.typeCheckingMode`: `basic`，在编辑时提示明显类型问题。
- `files.encoding`: UTF-8，避免 Windows 默认编码造成中文乱码。
- `editor.formatOnSave`: 保存时格式化。
- 推荐扩展：Python、Pylance、GitHub Pull Requests。

打开方式：

```bash
code D:\skillBridge
```

然后在 VS Code 的 Testing 面板里运行 `tests/`，或直接看底部 Problems / Test Results。

## 3. AI 协作规范

`prompt_contract.md` 是全局契约，规定：

- Python 3.8 兼容，禁止 `Path.is_relative_to` 等 3.9+ API。
- 不引入 Flask/Django，不扩大范围。
- 每个改动必须对应 Given-When-Then。
- AI 生成后必须由人读 diff、跑测试、看 CI。
- PR 描述写清 AI 贡献比例。

`.cursorrules` 是同一套规则的短版本，方便 AI 助手在每次编辑前加载。

## 4. 测试与覆盖率

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q
```

当前本地结果：

```text
20 passed
TOTAL 73%
```

覆盖的核心路径：

- `tests/test_auth.py`：密码哈希、畸形哈希、Session token、开放重定向。
- `tests/test_helpers.py`：标签归一化、整数解析、HTTP 状态短语。
- `tests/test_db.py`：演示数据、徽章幂等。
- `tests/test_routes.py`：未登录跳转、登录、发布表单 CSRF、步骤 3—7 边界、开始学习、提交证据、作者反馈幂等、作者搜索、注册跳转。

`pyproject.toml` 中设置了 `--cov-fail-under=60`，覆盖率低于 60% 时 CI 直接失败。

## 5. GitHub Actions 绿灯

![GitHub Actions success](actions-success.png)

- 运行链接：<https://github.com/xmChloe/skillbridge/actions/runs/47739915991>
- 矩阵：Python 3.8 / 3.12
- 结果：2 jobs completed，Success

> 截图是未登录访问公开仓库时的 Actions 页面，能看到两个 Python 版本的 job 都通过。

## 6. Git / PR 证据

- 规范提交：`git log --oneline`
- 特性分支：`feat/quality-gate`
- PR：#7 `test: add core unit tests and document the AI-native workflow`
- PR 描述包含 AI 贡献比例、验证命令和 `Closes #1 ... #6`

## 7. 本地运行

```bash
python run.py
```

打开 <http://127.0.0.1:8000>：

- 课程码：`BRIDGE2026`
- 账号：`小李` / `123456`
- 其他账号：`王阿姨`、`陈伯`、`林琳`，密码都是 `123456`

## 8. 已知限制

- 单人项目，PR 没有第二人 review；人工 Gate 由提交者自己执行。
- 覆盖率 73%，主要缺口在应用启动、静态文件服务和部分页面的异常分支。
- GitHub Actions 的 Node 20 弃用提示是平台级 warning，不影响测试结果。
