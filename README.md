# SkillBridge 技能桥

> 软件工程课程大作业 · **AI 原生软件工程工作流构建与实践**

[![CI](https://github.com/xmChloe/skillbridge/actions/workflows/ci.yml/badge.svg)](https://github.com/xmChloe/skillbridge/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.8%20%7C%203.12-6e514a)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-pytest-6e514a)](tests/)
[![Coverage](https://img.shields.io/badge/coverage-68%25-6e514a)](docs/toolchain.md)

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
| 测试 | PyTest + pytest-cov | 20 个测试；覆盖率 68%，CI 门槛 60% |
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

解压 `SkillBridge_Windows软件包_最终版.zip`，在文件夹里双击 `SkillBridge.exe`。会弹出一个黑色提示窗口显示地址与账号，同时自动打开系统默认浏览器显示登录页；数据保存在同目录 `data/`。若浏览器未自动弹出，手动访问 <http://127.0.0.1:8000>。关闭黑色窗口即可退出。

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

当前 20 个测试，覆盖率 68%，CI 门槛 60%：

- `tests/test_auth.py`：密码哈希、畸形哈希、Session token、`safe_next` 开放重定向
- `tests/test_helpers.py`：标签归一化、整数解析、HTTP 状态短语
- `tests/test_db.py`：演示数据初始化、徽章规则幂等
- `tests/test_routes.py`：未登录跳转、登录、开始学习、提交证据、作者反馈、CSRF 拒绝、发布表单 CSRF 与步骤边界、反馈幂等、作者搜索、注册跳转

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

| 作业要求 | 权重 | 本项目证据 |
|---|---|---|
| 任务 1：工作流图 | 20% | [`docs/workflow.png`](docs/workflow.png) / [`workflow.mmd`](docs/workflow.mmd)：5 阶段 + 5 个人工 Gate，明确每阶段 AI 与人的分工 |
| 任务 2：工具链与环境 | 30% | GitHub Issues + `status:done` 标签看板、`.vscode/` + Git + GitHub、DeepSeek Harness、PyTest + pytest-cov、GitHub Actions 双版本；全局规范见 `prompt_contract.md` 与 `.cursorrules` |
| 任务 3：微型项目 | 30% | [`prompt_contract.md`](prompt_contract.md) 的 6 组 Given-When-Then；5+ Conventional Commits；特性分支 → PR #7 / #8 / #9 → `main`；20 个测试、覆盖率 68% |
| 任务 4：反思报告 | 20% | [`docs/Reflection.md`](docs/Reflection.md)：约 1335 字，回答提效、翻车、角色认知三问，含 `Path.is_relative_to` 真实案例 |

2026-12-16 补充完善：发布/编辑 POST 补上 CSRF 校验；步骤改为严格 3—7 行；重复反馈改为更新原记录；课程广场支持按作者搜索；注册成功后按契约跳转登录页。对应新增 5 个路由测试，测试总数从 15 增至 20，覆盖率从 62% 升至 73%（后续加入便携版启动逻辑后为 68%，仍高于 60% 门槛）。
2026-12-21 / 12-27 便携版修复：放弃会白屏的 Edge `--app` 窗口，改用 `os.startfile` 打开系统默认浏览器；改为可见控制台窗口并同步输出启动提示与日志，加入端口占用检测，双击即有明确反馈。

## 明确不做

开放注册、管理员后台、自动配对、时间币、支付、聊天、地图、线下预约、实名认证、保险。这些会把课程作业拖成一个人做不完的创业方案，也会削弱“课程码封闭 + 异步”的可行性。

---

# 工作台与工作区总览

> 这一节是本地工程的“全景说明”：上半部分讲用户看到的“我的工作台”，下半部分讲 `D:\skillBridge` 里的全部内容。

## 一、工作台（登录后的 `/` 页面）

工作台是学员登录后的主入口。只有一个角色：**学员**；同一个人既能发布微课，也能学别人的微课。

### 页面结构

**顶部**

- `我的工作台`
- `你好，{姓名}`
- 当前课程名 + 课程码
- 按钮：`发布微课` → `/lessons/new`；`逛课程广场` → `/lessons`

**四个统计卡片**

| 卡片 | 含义 |
|---|---|
| 我发布的微课 | 我作为作者发布的微课数 |
| 我完成的微课 | 我学完并收到反馈的微课数 |
| 我收到的反馈 | 别人学我的微课后给出的反馈数 |
| 我的徽章 | 我获得的徽章数 |

**左侧**

- **继续学习**：进行中的学习记录，点进 `/learning/{id}`；右上角“全部记录”到学习档案。
- **推荐微课**：课程广场里的微课卡片；“更多”到课程广场。

**右侧**

- **待我反馈**：别人提交证据、等我反馈的学习记录；点进 `/learning/{id}/feedback`，右上角显示待反馈份数。
- **我的微课**：我发布的微课，显示类型、标题、多少条学习记录、发布时间。
- **我的徽章**：已获得徽章，如“初次开课”“学有所成”“教学相长”。

**底部**

```text
01 发布：把一件事拆成 3—7 步，写清任务和证据。
02 互学：在课程广场挑一节别人的微课，异步完成。
03 反馈：提交证据，作者给出 3 个问题反馈，学习完成。
```

### 工作台背后的数据

来自 SQLite 的 7 张表：

```text
courses / users / sessions / lessons / learning_records / feedbacks / badges
```

学习状态：

```text
started → submitted → completed
```

### 当前演示数据

重置数据库后，`小李` 登录可以看到：

- 我发布的微课：1
- 我完成的微课：1
- 我收到的反馈：1
- 我的徽章：3
- 继续学习：木工入门
- 待我反馈：1 份
- 推荐微课：手机挂号
- 我的微课：微信发送实时位置

## 二、工作区（`D:\skillBridge`）

### 源码 `skillbridge\`

```text
app.py          WSGI 路由、页面处理、登录态、静态文件
auth.py         PBKDF2 密码哈希、Session、CSRF、Cookie
db.py           SQLite 连接、建表、演示数据、徽章规则
schema.sql      7 张表结构
static/         logo.png、style.css
templates/      13 个 Jinja2 模板
data/           skillbridge.db（自动生成）
```

### 测试 `tests\`

| 文件 | 覆盖内容 |
|---|---|
| `test_auth.py` | 密码哈希、畸形哈希、Session token、开放重定向 |
| `test_helpers.py` | 标签归一化、整数解析、HTTP 状态短语 |
| `test_db.py` | 演示数据、徽章幂等 |
| `test_routes.py` | 登录跳转、发布表单 CSRF、步骤边界、开始学习、提交证据、作者反馈幂等、作者搜索、注册跳转 |
| `smoke_test.py` | 15 步 HTTP 冒烟测试 |

当前结果：**20 passed，覆盖率 68%，CI 门槛 60%**（Python 3.12 本地复测）。

### 文档 `docs\`

- `Reflection.md`：反思报告，约 1335 个中文字
- `toolchain.md`：工具链配置和证据
- `workflow.png` / `workflow-slide.png`：工作流图
- `workflow.mmd`：Mermaid 源文件
- `screenshot-dashboard.png`：工作台截图
- `actions-success.png` / `actions-success-crop.png`：Actions 绿灯截图
- `issues\01-auth.md` ～ `06-portfolio.md`：6 个 Issue 正文底稿

### 工程配置

| 文件 | 作用 |
|---|---|
| `prompt_contract.md` | AI 协作契约：Given-When-Then、Python 3.8 约束、Definition of Done |
| `.cursorrules` | AI 行为边界短规则 |
| `pyproject.toml` | pytest 路径、pythonpath、覆盖率 60% 门槛 |
| `requirements.txt` | Jinja2 |
| `requirements-dev.txt` | pytest、pytest-cov、requests |
| `.github/workflows/ci.yml` | Python 3.8 / 3.12 双版本 CI |
| `.vscode/settings.json` | pytest 发现、UTF-8、格式化 |
| `.vscode/extensions.json` | Python / Pylance / GitHub PR 扩展 |
| `run.py` / `reset_db.py` | 启动 / 重置演示数据 |
| `build_package.py` | 生成源码 ZIP |
| `LICENSE` | MIT |

### 构建脚本 `build\`

- `build_final_pptx.py`：生成最终 10 页 PPT
- `build_final_script.py`：生成最终 8 分钟讲稿
- `deck_helpers.py`：PPT 共用样式
- `make_workflow.py`：生成工作流图
- `package_windows.py`：打包 Windows 便携版 ZIP
- `SkillBridge.spec`：PyInstaller 配置
- `build_env_pptx.py` / `build_env_script.py`：旧环境汇报生成脚本

### 最终交付物

| 文件 | 用途 |
|---|---|
| `SkillBridge_Windows软件包_最终版.zip` | Windows 便携版，解压双击 `SkillBridge.exe` |
| `dist_onedir\SkillBridge\` | 可直接运行的软件文件夹 |
| `SkillBridge_微课互学系统_源码.zip` | 完整源码、测试、文档、CI 配置 |
| `SkillBridge_课程大作业汇报.pptx` | 最终 10 页汇报 PPT |
| `SkillBridge_课程大作业汇报.pdf` | 可直接放映的 PDF |
| `SkillBridge_课程大作业汇报_讲稿.docx` | 8 分钟逐页讲稿 |
| `SkillBridge_课程大作业汇报_讲稿.pdf` | 讲稿 PDF 版 |

旧的环境汇报 PPT 已删除，避免拿错文件。

## 三、Git / GitHub 状态

- 远端：<https://github.com/xmChloe/skillbridge>
- 主分支：`main`
- 已合并 PR：
  - PR #7：核心单元测试 + AI 工作流文档
  - PR #8：路由测试 + 覆盖率门禁 + 工具链文档
- Issues #1—#6 已关闭，带 `status:done` 标签
- GitHub Actions：Python 3.8 / 3.12 双版本通过
- 线上仓库包含 `README.md`、`prompt_contract.md`、`docs/`、`tests/`、`.github/`

## 四、当前状态

- 演示课程码：`BRIDGE2026`
- 演示账号：`小李` / `123456`
- 其他账号：`王阿姨`、`陈伯`、`林琳`
- 数据文件：`skillbridge\data\skillbridge.db`
- GitHub `main` 为已发布的最终线上版本；契约落地、测试补充与便携版修复通过 PR #9 合并回 `main`。
- 本轮新增进展汇报稿在 `SkillBridge_课程大作业_进展汇报/` 目录，最终汇报稿根据老师评价再更新。
- `.acl-recovery` 是 DSH 的隐藏恢复目录，不是项目内容
