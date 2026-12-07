# SkillBridge 技能桥

> 软件工程课程大作业 · **AI 原生软件工程工作流构建与实践**

[![CI](https://github.com/xmChloe/skillbridge/actions/workflows/ci.yml/badge.svg)](https://github.com/xmChloe/skillbridge/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.8%20%7C%203.12-6e514a)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-pytest-6e514a)](tests/)
[![Coverage](https://img.shields.io/badge/coverage-62%25-6e514a)](docs/toolchain.md)

SkillBridge 是一个**课程码封闭、纯在线、异步**的代际微课互学 Web 应用：学员可以发布一节微课，也可以学别人的微课；学完提交证据，作者给 3 个反馈，系统记录学习档案和徽章。

![SkillBridge 工作台](docs/screenshot-dashboard.png)

## 工作流架构

![AI 原生软件工程工作流](docs/workflow.png)

五个阶段、五个 Gate：

1. **需求分析与契约化**：把自然语言需求变成 Given-When-Then、数据约束和验收标准；人冻结范围。
2. **原型与设计**：AI 生成页面结构和状态草图；人确认字段、状态和异常路径。
3. **实现**：AI 在 VS Code 中小步生成；人读 diff、跑测试、检查边界。
4. **版本控制与协作**：Conventional Commits + Feature Branch + PR；人审查并合并。
5. **测试与质量保障**：AI 生成单元测试草稿；人确认覆盖，GitHub Actions 必须绿灯。

可编辑的 Mermaid 源文件在 [`docs/workflow.mmd`](docs/workflow.mmd)。

## 工具链

| 环节 | 工具 | 在本项目中的用途 |
|---|---|---|
| 需求 / 任务 | GitHub Issues + status 标签 | 6 个用户故事与 Given-When-Then 验收标准 |
| 开发环境 | VS Code + Git + GitHub | 本地编辑、分支、提交、PR |
| AI 编程助手 | DeepSeek Harness（AI coding agent） | 需求拆解、代码草稿、测试草稿、文档初稿 |
| 全局规范 | [`prompt_contract.md`](prompt_contract.md) + [`.cursorrules`](.cursorrules) | 技术约束、AI 行为边界、Definition of Done |
| 后端 | Python 3.8+、标准库 `wsgiref`、`sqlite3`、Jinja2 | 不引入 Flask/Django |
| 测试 | PyTest + pytest-cov | 15 个测试；覆盖率 62%，CI 门槛 60% |
| CI | GitHub Actions | Python 3.8 / 3.12 双版本跑 `pytest` + coverage |

工具链的具体配置、VS Code 设置和 Actions 截图见 [`docs/toolchain.md`](docs/toolchain.md)。

## 项目简介

- **问题**：年轻人想学做菜、缝纫、木工等实用手艺；长辈想学挂号、打车、防诈等数字工具。两边都有东西可以教，但缺少低门槛、可信的交换结构。
- **定位**：一门课一个课程码的封闭微课空间；不开放注册，不做线下约见。
- **用户**：一门课里的学员；不区分“老师”和“学生”，同一个人既能发布，也能学习。
- **闭环**：发布微课 → 课程广场 → 异步学习 → 提交证据 → 作者反馈 → 学习档案。

## 功能

1. 课程码注册 / 登录 / 退出。
2. 发布 / 编辑微课：目标、3—7 步、任务、证据、标签、类型。
3. 课程广场：关键词搜索、类型筛选、标签筛选。
4. 异步学习：开始学习 → 按步骤练习 → 提交文字/截图链接证据。
5. 作者反馈：讲清楚 / 能独立完成 / 愿意再学，3 个 1—5 分评分 + 一句话。
6. 学习档案：教过、学过、收到反馈、徽章。
7. 徽章：初次开课、学有所成、教学相长、好评老师。

## 快速开始

### Windows（无需 Python）

解压 `SkillBridge_Windows软件包_最终版.zip`，双击 `SkillBridge.exe`。软件会打开独立应用窗口，数据保存在同目录 `data/`。

- 课程码：`BRIDGE2026`
- 演示账号：`小李` / `123456`
- 其他账号：`王阿姨`、`陈伯`、`林琳`，密码都是 `123456`

### 源码运行

```bash
python -m pip install -r requirements.txt
python run.py
```

打开 <http://127.0.0.1:8000>。

## 测试

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -q
```

当前 15 个测试，覆盖率 62%，CI 门槛 60%：

- `tests/test_auth.py`：密码哈希、畸形哈希、Session token、`safe_next` 开放重定向
- `tests/test_helpers.py`：标签归一化、整数解析、HTTP 状态短语
- `tests/test_db.py`：演示数据初始化、徽章规则幂等
- `tests/test_routes.py`：未登录跳转、登录、开始学习、提交证据、作者反馈、CSRF 拒绝

手工集成测试（需要先启动服务）：

```bash
python run.py
python tests/smoke_test.py
```

CI 配置在 [`.github/workflows/ci.yml`](.github/workflows/ci.yml)，在 Python 3.8 和 3.12 上运行同一套 PyTest。

## GitHub 记录

- [Issues](https://github.com/xmChloe/skillbridge/issues)：6 个功能 Issue，含 Given-When-Then
- [Done 看板](https://github.com/xmChloe/skillbridge/issues?q=label%3Astatus%3Adone)：用 `status:done` 标签表示已完成列
- [Pull Requests](https://github.com/xmChloe/skillbridge/pulls)：特性分支 + PR 合并记录
- [Actions](https://github.com/xmChloe/skillbridge/actions)：Python 3.8 / 3.12 CI 绿灯

## 目录结构

```text
skillbridge/              # 应用源码
├── app.py                # WSGI 路由、页面处理
├── auth.py               # PBKDF2、Session、CSRF、Cookie
├── db.py                 # SQLite、建表、演示数据、徽章
├── schema.sql            # 7 张表
├── static/               # CSS 与 Logo
└── templates/            # Jinja2 模板
tests/                    # PyTest 单元测试 + smoke test
docs/
├── workflow.png          # 工作流图
├── workflow.mmd          # Mermaid 源文件
├── Reflection.md         # 1000+ 字反思报告
├── screenshot-dashboard.png
└── issues/               # Issue 正文底稿
prompt_contract.md        # 全局 AI 协作规范（Prompt as Contract）
.cursorrules              # AI 行为边界
.github/workflows/ci.yml  # GitHub Actions
run.py                    # 启动入口
reset_db.py               # 重置演示数据
```

## AI 协作说明

- AI 负责：需求拆解草稿、页面/模板初稿、SQL 与路由草稿、测试草稿、文档初稿。
- 人负责：范围冻结、数据模型、权限与安全边界、代码审查、兼容性修复、最终验收。
- 估计 AI 贡献：代码初稿约 70%；关键决策与验收由人完成。详细复盘见 [`docs/Reflection.md`](docs/Reflection.md)。

## 与作业要求的对应

| 作业要求 | 本项目对应 |
|---|---|
| 任务 1：工作流图 | [`docs/workflow.png`](docs/workflow.png)，5 阶段 + 5 个人工 Gate |
| 任务 2：工具链 | GitHub Issues/Projects、VS Code + Git + GitHub、DeepSeek Harness、PyTest、GitHub Actions |
| 任务 3：需求契约 | [`prompt_contract.md`](prompt_contract.md) 中的 Given-When-Then |
| 任务 3：规范提交 | 5+ Conventional Commits，见 `git log --oneline` |
| 任务 3：分支与 PR | `feat/quality-gate` → PR → `main` |
| 任务 3：自动化测试 | `tests/test_auth.py`、`tests/test_helpers.py`、`tests/test_db.py`，CI 双版本 |
| 任务 4：反思报告 | [`docs/Reflection.md`](docs/Reflection.md)，含真实翻车案例 |

## 明确不做

开放注册、管理员后台、自动配对、时间币、支付、聊天、地图、线下预约、实名认证、保险。这些会把课程作业拖成一个人做不完的创业方案，也会削弱“课程码封闭 + 异步”的可行性。
