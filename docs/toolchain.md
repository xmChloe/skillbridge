# 工具链与环境配置（v2.0 更新）

> 目标：证明“需求契约 → 设计 → AI 实现 → Git/PR → 测试/CI”在 v1 到 v2.0 评审重构过程中持续落地运行。

## 1. 工具链总览

| 环节 | 工具 | 本仓库中的证据 |
|---|---|---|
| 需求 / 契约 | `prompt_contract.md` + GitHub Issues | AC-01 ～ AC-07 Given-When-Then，含 v2.0 诚实数据与安全约束 |
| 开发环境 | VS Code + Git + GitHub | [`.vscode/settings.json`](../.vscode/settings.json)、[`.vscode/extensions.json`](../.vscode/extensions.json) |
| AI 协作规范 | [`prompt_contract.md`](../prompt_contract.md) + [`.cursorrules`](../.cursorrules) | Python 3.8 兼容、零重型框架、CSRF 403、图片上传魔数校验 |
| 后端 | Python 3.8+ / stdlib `wsgiref` / `sqlite3` / `email.parser` / Jinja2 | [`skillbridge/`](../skillbridge/)（含 `media.py` 独立纯标准库模块） |
| 测试 | PyTest + pytest-cov | [`tests/`](../tests/)（24 个测试）、[`pyproject.toml`](../pyproject.toml)（60% 门槛） |
| CI | GitHub Actions | [`.github/workflows/ci.yml`](../.github/workflows/ci.yml)（Python 3.8 / 3.12 双版本矩阵） |

## 2. 测试与覆盖率（v2.0 本地实测）

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -v
```

当前实测结果（Python 3.12.7 + pytest 7.4.4 + pytest-cov 7.1.0）：

```text
skillbridge\auth.py   100%
skillbridge\media.py   87%
skillbridge\db.py      85%
skillbridge\app.py     77%
TOTAL                  81% (80.76%)
23 passed
```

Python 3.8.10 同步验证：
- `py_compile` 全量源码通过；
- 数据库初始化、B 站链接解析、`relative_to` 路径防护与 13 步 HTTP 冒烟测试全部通过（`ALL V2 SMOKE TESTS PASSED`）。

## 3. 安全与兼容性关键约束

- **Python 3.8 ～ 3.12 双兼容**：不使用 `Path.is_relative_to`、`str.removeprefix` 或已废弃的 `cgi` 模块；multipart 上传使用标准库 `email.parser.BytesParser` 解析。
- **CSRF 统一返回 403**：覆盖所有已登录写操作（创建/编辑/删除演练、上传图片、发布贴士、贴士点赞、退出登录）。
- **上传安全**：仅允许 PNG/JPG/WEBP 且校验文件头魔数、限制 3MB、拒绝 SVG 防 XSS，静态与上传文件服务均使用 `relative_to` 防止路径穿越并附带 `X-Content-Type-Options: nosniff`。
- **B 站外链白名单**：仅允许 `bilibili.com` 域名或标准 BV 号，拒绝任意外部链接与 `javascript:` 协议。
- **数据诚实性**：内置演练与账号均标记 `is_sample = 1` 并显示【示例】标签；数据库初始化后 `practice_runs` 与 `click_events` 均为 0 条，不伪造任何真实用户数据。
