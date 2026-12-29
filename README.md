# SkillBridge 2.0 技能桥 · 零风险操作模拟演练台

> 软件工程课程大作业 · **AI 原生软件工程工作流构建与实践（v2.0 真实需求重构版）**

[![CI](https://github.com/xmChloe/skillbridge/actions/workflows/ci.yml/badge.svg)](https://github.com/xmChloe/skillbridge/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.8%20%7C%203.12-1d5744)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-23%20passed-1d5744)](tests/)
[![Coverage](https://img.shields.io/badge/coverage-81%25-1d5744)](docs/toolchain.md)

## 项目缘起与 v2.0 重构

在进展汇报中，老师指出 v1 纯文字微课与“交作业 → 作者打分”的闭环逻辑牵强、且与视频教程平台重复。复盘回到真实生活——身边许多长辈（包括零基础想学电脑找工作的父母）并不是找不到抖音或 B 站教程，而是**面对电脑和陌生界面时怕点错、怕误点广告、怕没保存就关掉文档，子女又忙且微信视频很难远程讲清**。

因此 SkillBridge 2.0 重构为**面向家庭、社区助老课堂与高校班级的 1 对 N 操作模拟演练制作与分发工具**：

- **谁来制作（供给端）**：子女、社区助老志愿者、班委助教等本来就需要反复教人、反复答疑的人，1 分钟上传截图并拖拽框出绿/红热区即可发布，替代微信里反复截图画红圈。
- **谁来使用（使用端）**：父母、长辈、同学**全程免登录**，点开即可在大字模式与语音朗读引导下反复练习，点错易错区会温和拦截提醒，点对推进下一步。
- **数据诚实原则**：内置 7 套演练（22 张高清离线矢量界面）、3 个演示账号与示例贴士均显式标注 **`示例`**；系统初始化后 `practice_runs = 0`、`click_events = 0`，不预置任何伪造的真实用户统计。

## 核心功能

1. **免登录演练目录**：按场景（电脑办公入门 / 手机日常 / 硬件与设备面板 / AI 与前沿软件）与关键词检索，内置 7 套离线可用的【示例】演练：
   - `【示例】电脑办公入门：新建并安全保存工作文档`（面向零基础学电脑、求职入门）
   - `【示例】鸿蒙 Hi3861 照明实验预习：避开 4 个高频卡点`（提炼自《智慧校园建设与管理》鸿蒙自习空间照明实验：2.4 GHz 热点、MQTT 1883、开发板 NFC 线圈、烧录复位键）
   - `【示例】前沿 AI 工具上手：获取密钥与本机安全配置`（面向大学生上手 Codex、Hermes、Orange 等前沿与专业软件）
   - `【示例】手机预约医院挂号：识破广告弹窗`
   - `【示例】微信给家人共享实时位置`
   - `【示例】家用滚筒洗衣机：一键开启标准洗`
   - `【示例】Windows 装软件：避开流氓捆绑全家桶`
2. **零风险互动演练台（`/drills/<id>/play`）**：
   - 归一化相对坐标 `[0, 1]` 命中判定：命中绿区推进下一步、误点红框陷阱震动拦截并语音提醒、空白误触提供方向引导；
   - **引导练习模式**（可高亮提示正确位置）与 **独立自测模式**（隐藏全部提示，检验独立掌握）；
   - 全局 **大字模式**（持久化）+ 浏览器原生 **语音朗读**（零外部 API）；
   - 可选关联参考讲解视频（安全白名单解析 BV 号、分 P 与起始秒数，离线优雅降级）。
3. **精简步骤速查卡（`/drills/<id>/card`）**：所有步骤一屏总览，标注绿框正确区与红框避坑区，支持逐句朗读与打印/导出 PDF。
4. **真实误点热力图（`/drills/<id>/heatmap`）**：在每步界面上叠加真实点击散点（绿=命中、红=踩坑、黄=误触），聚合独立通关率与高频误点统计。
5. **1 分钟可视化热区制作台（`/drills/new`）**：登录后可上传本地 PNG/JPG/WEBP 截图（魔数校验 + 3MB 上限 + 禁 SVG 防 XSS）或选用 15 张内置示例底图，鼠标拖拽标注绿/红热区并发布。
6. **按步骤操作贴士共创**：登录用户可针对具体步骤补充不同机型/系统的差异说明，支持“有用 +1”防重复投票。
7. **跨端 PWA + 家庭同 Wi-Fi 共享**：内置标准 PWA（`manifest.webmanifest` + `/sw.js`）与手机触屏拖拽标注（Pointer Events）；手机与电脑浏览器均可一键“安装到桌面”全屏使用，也支持 `python run.py --lan` 在家里同 Wi-Fi 共享，或直接以 `PORT` 环境变量部署到云服务器。

## 快速开始

### 手机与电脑通用（PWA 桌面安装）

- **电脑端**：运行后在 Chrome / Edge 点击导航栏“安装到桌面”（或地址栏安装图标），即可生成独立窗口应用；也可直接解压 Windows 便携包双击 `SkillBridge.exe`。
- **手机端（安卓 / 苹果通用）**：
  - 家里局域网：电脑运行 `python run.py --lan`（或便携包双击 `家庭同WiFi共享启动.bat`），手机连同一 Wi-Fi 打开提示的局域网网址；
  - 远程使用：将本仓库部署到任意支持 Python WSGI 的轻量云服务器（支持标准 `PORT` 环境变量与 `SKILLBRIDGE_HEADLESS=1`），在手机浏览器点“添加到主屏幕”即可像独立 App 一样全屏打开、直接拍照上传截图并用手指拖拽标注热区。

### 源码运行（Python 3.8+）

```bash
python -m pip install -r requirements.txt
python reset_db.py
python run.py
```

需要让家里其他设备在同一 Wi-Fi 下直接打开练习时：

```bash
python run.py --lan
```

打开 <http://127.0.0.1:8000>：

- **免登录演练**：打开首页直接点任意【示例】演练即可练习、看速查卡与热力图。
- **本地示例账号**：空间码 `BRIDGE2026`，账号 `小李` / `王阿姨` / `林琳`，密码 `123456`。

## 测试与质量保障

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m pytest -v
```

当前实测结果：**23 passed，总覆盖率 81%（80.76%，高于 60% CI 门禁）**，Python 3.8 与 Python 3.12 双版本同步通过：

- `tests/test_auth.py`（4）：PBKDF2 密码哈希、畸形哈希、Session/CSRF token、`safe_next` 开放重定向防护
- `tests/test_helpers.py`（3）：标签归一化、整数解析、HTTP 状态短语
- `tests/test_media.py`（5）：视频链接/BV 号/分 P/时间戳解析与非法外链拦截、PNG/JPG/WEBP 魔数校验与 SVG 防 XSS 拦截、点击坐标命中/陷阱拦截/方向提示、热区归一化
- `tests/test_db.py`（2）：5 套示例演练诚实校验（确认 0 条伪造点击）、真实点击热力图与通关率聚合
- `tests/test_routes.py`（9）：免登录浏览/筛选/演练/速查卡/热力图、防 `<script>` JSON 转义回归断言、完整匿名演练 API 与热力图联动、登录/注册校验、创建演练与视频嵌入、全站 CSRF 403、非作者越权 403、安全图片上传与路径穿越 404 防护、按步贴士共创与防重复投票、作者编辑/删除与退出登录

13 步 HTTP 端到端冒烟测试：

```bash
python run.py
python tests/smoke_test.py
```

## 目录结构

```text
skillbridge/              # 应用源码（Python 标准库 + Jinja2）
├── app.py                # WSGI 路由、页面处理、模拟器/上传 JSON API、LAN 启动支持
├── auth.py               # PBKDF2、Session、CSRF、Cookie
├── db.py                 # SQLite 建表、5 套诚实示例演练、真实热力图聚合
├── media.py              # 视频链接解析、图片魔数校验、multipart 解析、点击判定
├── schema.sql            # 9 张业务表
├── static/
│   ├── style.css         # 精装纸质操作手册 × 制图台视觉系统 + 大字模式 + 打印样式
│   ├── logo.png
│   └── demos/            # 15 张离线高清矢量模拟界面 SVG
└── templates/            # 10 个 Jinja2 模板
build/
└── generate_demo_svgs.py # 可复现生成 15 张示例模拟界面的脚本
tests/                    # 23 个 PyTest 用例 + 13 步 HTTP 冒烟测试
docs/
├── Reflection.md         # 反思与总结（含真实场景、v2 重构与三次排错复盘）
├── toolchain.md          # 工具链与测试证据
└── workflow.png / .mmd   # AI 原生五阶段工作流图
prompt_contract.md        # v2.0 全局 AI 协作契约（AC-01 ~ AC-07）
.cursorrules              # AI 行为边界规则
.github/workflows/ci.yml  # GitHub Actions Python 3.8 / 3.12 CI
```
