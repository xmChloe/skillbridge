# -*- coding: utf-8 -*-
"""SQLite connection, schema bootstrap, honest sample seed data, and analytics queries."""

from __future__ import annotations

import json
import os
import sqlite3
import sys
from contextlib import contextmanager
from pathlib import Path

from .auth import hash_password

if getattr(sys, "frozen", False):
    RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent)) / "skillbridge"
    DATA_DIR = Path(sys.executable).resolve().parent / "data"
else:
    RESOURCE_DIR = Path(__file__).resolve().parent
    DATA_DIR = RESOURCE_DIR / "data"

DB_PATH = Path(os.environ.get("SKILLBRIDGE_DB", DATA_DIR / "skillbridge.db"))
UPLOAD_DIR = Path(os.environ.get("SKILLBRIDGE_UPLOADS", DATA_DIR / "uploads"))
SCHEMA_PATH = RESOURCE_DIR / "schema.sql"


@contextmanager
def db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    with db() as conn:
        # Handle upgrading an old v1 database gracefully if it lacks v2 columns/tables.
        existing_tables = {
            row["name"]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            ).fetchall()
        }
        if "users" in existing_tables and "drills" not in existing_tables:
            # Backup-safe schema upgrade: check if users has bio/is_sample
            cols = {
                row["name"]
                for row in conn.execute("PRAGMA table_info(users)").fetchall()
            }
            if "bio" not in cols:
                conn.execute("ALTER TABLE users ADD COLUMN bio TEXT NOT NULL DEFAULT ''")
            if "is_sample" not in cols:
                conn.execute(
                    "ALTER TABLE users ADD COLUMN is_sample INTEGER NOT NULL DEFAULT 0"
                )
        conn.executescript(schema)
        _seed_if_empty(conn)


def reset_db() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()
    init_db()


def _seed_if_empty(conn) -> None:
    course_count = conn.execute("SELECT COUNT(*) AS n FROM courses").fetchone()["n"]
    if not course_count:
        conn.execute(
            "INSERT INTO courses (id, code, name, description) VALUES (1, ?, ?, ?)",
            (
                "BRIDGE2026",
                "SkillBridge 实用技能演练空间（示例）",
                "面向长辈与同学的零风险操作模拟演练与避坑共创空间（本地示例数据）。",
            ),
        )

    user_count = conn.execute("SELECT COUNT(*) AS n FROM users").fetchone()["n"]
    if not user_count:
        demo_hash = hash_password("123456")
        users = [
            (1, 1, "小李", "示例创作者账号（整理手机与电脑避坑演练）", 1),
            (2, 1, "王阿姨", "示例体验账号（常用大字语音模式练习手机操作）", 1),
            (3, 1, "林琳", "示例创作者账号（整理校园与软件防捆绑演练）", 1),
        ]
        for uid, cid, name, bio, is_sample in users:
            conn.execute(
                """INSERT INTO users (id, course_id, name, password_hash, bio, is_sample)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (uid, cid, name, demo_hash, bio, is_sample),
            )

    drill_count = conn.execute("SELECT COUNT(*) AS n FROM drills").fetchone()["n"]
    if drill_count:
        return

    # 4 honest sample drills (is_sample = 1).
    # IMPORTANT: ZERO fake practice_runs and ZERO fake click_events are seeded!
    sample_drills = [
        {
            "id": 1,
            "author_id": 1,
            "title": "【示例】手机预约医院挂号：识破广告弹窗",
            "category": "phone",
            "audience": "长辈 / 首次网上挂号",
            "summary": "用零风险模拟手机屏练一遍医院公众号挂号：避开顶部的假 VIP 广告、领红包弹窗与附加扣费保险，准确找到官方免费挂号入口。",
            "tags": "医院挂号,防广告,长辈手机",
            "bilibili_url": "",
            "bilibili_bvid": "",
            "bilibili_p": 1,
            "bilibili_t": 0,
            "steps": [
                {
                    "title": "第 1 步：避开广告，点底部官方“就医服务”",
                    "instruction": "进入医院公众号后，忽略上面的绿色广告和红包弹窗，点击屏幕最左下角的【就医服务】。",
                    "image_path": "/static/demos/hospital_1.svg",
                    "target_x": 0.05,
                    "target_y": 0.86,
                    "target_w": 0.30,
                    "target_h": 0.10,
                    "success_msg": "找得很准！底部菜单才是医院真正的官方入口。",
                    "hint_text": "看屏幕最底下一排的左边第一个按钮“就医服务”。",
                    "traps": [
                        {
                            "x": 0.06,
                            "y": 0.14,
                            "w": 0.88,
                            "h": 0.14,
                            "label": "假VIP挂号广告",
                            "warning": "小心！右上角写着“广告”二字，这是第三方诱导开通会员的推广，千万别点！真正入口在最底下。",
                        },
                        {
                            "x": 0.12,
                            "y": 0.42,
                            "w": 0.76,
                            "h": 0.11,
                            "label": "虚假看病红包弹窗",
                            "warning": "别点这个红包！这是诱导点击的第三方广告，正规医院挂号在屏幕最下方菜单栏。",
                        },
                    ],
                },
                {
                    "title": "第 2 步：避开收费代挂，点“预约挂号”",
                    "instruction": "避开上方收费 68 元的第三方代挂横幅，点击下方医院官方服务里的【预约挂号】卡片。",
                    "image_path": "/static/demos/hospital_2.svg",
                    "target_x": 0.08,
                    "target_y": 0.40,
                    "target_w": 0.40,
                    "target_h": 0.19,
                    "success_msg": "太棒了！成功避开代挂收费陷阱，进入正规挂号页。",
                    "hint_text": "在“医院官方服务”下面，点击左边的蓝色日历图标“预约挂号”。",
                    "traps": [
                        {
                            "x": 0.08,
                            "y": 0.20,
                            "w": 0.84,
                            "h": 0.13,
                            "label": "第三方收费代挂(¥68)",
                            "warning": "注意！这是第三方收费跑腿代挂，要多收 68 元！医院官方预约挂号是免费的，在下面第一张卡片。",
                        }
                    ],
                },
                {
                    "title": "第 3 步：不买附加险，直接“确认提交预约”",
                    "instruction": "核对科室与时间无误后，不要点黄色框里的按月扣费医疗险，直接点最下方蓝色按钮【确认提交预约】。",
                    "image_path": "/static/demos/hospital_3.svg",
                    "target_x": 0.10,
                    "target_y": 0.82,
                    "target_w": 0.80,
                    "target_h": 0.10,
                    "success_msg": "全部通关！你已经能安全、独立地在手机上完成官方预约挂号。",
                    "hint_text": "直接点击屏幕最底部的蓝色大按钮“确认提交预约”。",
                    "traps": [
                        {
                            "x": 0.08,
                            "y": 0.66,
                            "w": 0.84,
                            "h": 0.09,
                            "label": "诱导自动续费保险",
                            "warning": "别勾选这个！勾选后会每月自动扣 29 元保费，挂号完全不需要买这个保险，直接点下面的蓝色提交按钮。",
                        }
                    ],
                },
            ],
            "sample_tip": (
                1,
                "华为 / 微信通用",
                "【示例贴士】如果在医院公众号底部没看到“就医服务”菜单，而是打字框，先点左下角的“小键盘图标”就能切换回底部菜单。",
            ),
        },
        {
            "id": 2,
            "author_id": 1,
            "title": "【示例】微信给家人共享实时位置",
            "category": "phone",
            "audience": "长辈 / 防走散",
            "summary": "反复练习如何打开聊天栏加号、找到“位置”图标，并分清“发送位置”与“共享实时位置”，不再怕误点到红包或转账。",
            "tags": "微信,实时位置,防走散",
            "bilibili_url": "",
            "bilibili_bvid": "",
            "bilibili_p": 1,
            "bilibili_t": 0,
            "steps": [
                {
                    "title": "第 1 步：点击聊天栏右下角“+”号",
                    "instruction": "打开和家人的聊天窗口，找到最底下一排最右边的圆圈【+】号点一下。",
                    "image_path": "/static/demos/wechat_1.svg",
                    "target_x": 0.84,
                    "target_y": 0.89,
                    "target_w": 0.13,
                    "target_h": 0.08,
                    "success_msg": "点对了！加号里面藏着位置、照片和视频通话。",
                    "hint_text": "看屏幕最右下角，有一个带圆圈的“+”号按钮。",
                    "traps": [
                        {
                            "x": 0.03,
                            "y": 0.89,
                            "w": 0.12,
                            "h": 0.08,
                            "label": "发语音按钮",
                            "warning": "左边这个是发语音说话的，发位置要点击最右下角的“+”号按钮哦。",
                        }
                    ],
                },
                {
                    "title": "第 2 步：在功能面板里点“位置”",
                    "instruction": "展开的菜单里有两排图标，避开第二排的红包和转账，点击第一排最右边的【位置】图标。",
                    "image_path": "/static/demos/wechat_2.svg",
                    "target_x": 0.74,
                    "target_y": 0.62,
                    "target_w": 0.21,
                    "target_h": 0.15,
                    "success_msg": "很准确！接下来只需要选对共享方式。",
                    "hint_text": "在展开面板第一排最右边，找红色图钉图标“位置”。",
                    "traps": [
                        {
                            "x": 0.05,
                            "y": 0.79,
                            "w": 0.42,
                            "h": 0.15,
                            "label": "红包 / 转账误点区",
                            "warning": "停一下！第二排左边是【红包】和【转账】，会涉及花钱，发位置要点第一排最右边的“位置”！",
                        }
                    ],
                },
                {
                    "title": "第 3 步：选择“共享实时位置”",
                    "instruction": "为了让家人边走边看到你在哪，请点击绿色框里的【共享实时位置】，而不是上面的静态“发送位置”。",
                    "image_path": "/static/demos/wechat_3.svg",
                    "target_x": 0.06,
                    "target_y": 0.82,
                    "target_w": 0.88,
                    "target_h": 0.10,
                    "success_msg": "通关成功！现在家人能实时看到你的位置并来接你了。",
                    "hint_text": "选择下面绿色的那一行“共享实时位置”。",
                    "traps": [
                        {
                            "x": 0.06,
                            "y": 0.70,
                            "w": 0.88,
                            "h": 0.10,
                            "label": "静态“发送位置”",
                            "warning": "上面这个“发送位置”只会发一个不动的地点，你走动时家人看不到变化。请点下面的“共享实时位置”！",
                        }
                    ],
                },
            ],
            "sample_tip": (
                2,
                "微信通用",
                "【示例贴士】如果第一页找不到“位置”图标，在展开的图标区往左滑一页，或者先开启手机的“定位服务/GPS”。",
            ),
        },
        {
            "id": 3,
            "author_id": 1,
            "title": "【示例】家用滚筒洗衣机：一键开启标准洗",
            "category": "appliance",
            "audience": "长辈 / 家里新换家电",
            "summary": "模拟真实滚筒洗衣机面板（也可拍照上传自家家电实拍图）：牢记“先开机 → 选标准洗 → 按启动”，避开会锁死面板的童锁和伤衣服的 95°C 筒自洁。",
            "tags": "洗衣机,家电面板,防误按",
            "bilibili_url": "",
            "bilibili_bvid": "",
            "bilibili_p": 1,
            "bilibili_t": 0,
            "steps": [
                {
                    "title": "第 1 步：按下右下角“电源”开机",
                    "instruction": "放入衣服和洗衣液并关好机门后，先点击面板最右下角的圆形【电源】键开机。",
                    "image_path": "/static/demos/washer_1.svg",
                    "target_x": 0.79,
                    "target_y": 0.60,
                    "target_w": 0.14,
                    "target_h": 0.22,
                    "success_msg": "开机成功！屏幕亮起来了，下一步选洗衣模式。",
                    "hint_text": "看面板最右下角的圆形按钮“电源”。",
                    "traps": [
                        {
                            "x": 0.07,
                            "y": 0.22,
                            "w": 0.16,
                            "h": 0.18,
                            "label": "童锁误按",
                            "warning": "别按童锁！长按童锁会把整块面板锁死，其他按键都会失灵。先点右下角的【电源】键。",
                        },
                        {
                            "x": 0.26,
                            "y": 0.22,
                            "w": 0.19,
                            "h": 0.18,
                            "label": "95°C高温筒自洁",
                            "warning": "千万别选 95°C 筒自洁！那是空桶高温消毒用的，放了衣服会把衣服烫坏缩水！",
                        },
                    ],
                },
                {
                    "title": "第 2 步：选择常用“标准洗”",
                    "instruction": "日常棉麻衣物，直接点击左下方最宽的【标准洗】按钮（约 48 分钟）。",
                    "image_path": "/static/demos/washer_2.svg",
                    "target_x": 0.08,
                    "target_y": 0.54,
                    "target_w": 0.20,
                    "target_h": 0.22,
                    "success_msg": "已选中“标准洗”！最后只需按启动键。",
                    "hint_text": "看面板左下方写着“标准洗”的大方块。",
                    "traps": [
                        {
                            "x": 0.26,
                            "y": 0.22,
                            "w": 0.19,
                            "h": 0.18,
                            "label": "95°C高温筒自洁",
                            "warning": "这是空桶高温清洗模式，放了衣服会烫坏！请选下面左边的【标准洗】。",
                        }
                    ],
                },
                {
                    "title": "第 3 步：按下“启动”开始洗衣",
                    "instruction": "屏幕已显示 0:48，点击电源键左边的蓝色大圆钮【启动/暂停】即可开始洗衣服。",
                    "image_path": "/static/demos/washer_3.svg",
                    "target_x": 0.61,
                    "target_y": 0.56,
                    "target_w": 0.15,
                    "target_h": 0.26,
                    "success_msg": "搞定啦！洗衣机已按标准洗启动，完全没按错。",
                    "hint_text": "点击右边两个圆形按钮里靠左的蓝色【启动】按钮。",
                    "traps": [
                        {
                            "x": 0.79,
                            "y": 0.60,
                            "w": 0.14,
                            "h": 0.22,
                            "label": "误按电源关机",
                            "warning": "再按【电源】键就会把机器直接关机啦！要按它左边的蓝色【启动】键。",
                        }
                    ],
                },
            ],
            "sample_tip": (
                1,
                "家电通用",
                "【示例贴士】你可以直接拿手机拍一张自家洗衣机或空调遥控器的照片，在“制作演练”里拖框标注，做成家里专属卡片。",
            ),
        },
        {
            "id": 4,
            "author_id": 3,
            "title": "【示例】Windows 装软件：避开流氓捆绑全家桶",
            "category": "campus",
            "audience": "大学生 / 电脑新手",
            "summary": "同学装软件最常踩的坑：别被正中央巨大的绿色“极速安装”骗了！亲手练一遍如何展开“自定义安装”并取消隐蔽捆绑勾选，实现纯净安装。",
            "tags": "电脑装软件,防捆绑,同学避坑",
            "bilibili_url": "",
            "bilibili_bvid": "",
            "bilibili_p": 1,
            "bilibili_t": 0,
            "steps": [
                {
                    "title": "第 1 步：别点大绿按钮，点右下角“自定义安装”",
                    "instruction": "装国产常见工具软件时，先忽略中间醒目的“极速一键安装”，点击右下角不起眼的灰色【自定义安装】。",
                    "image_path": "/static/demos/installer_1.svg",
                    "target_x": 0.72,
                    "target_y": 0.80,
                    "target_w": 0.22,
                    "target_h": 0.10,
                    "success_msg": "老司机操作！点开自定义选项就能揪出隐藏捆绑。",
                    "hint_text": "看安装窗口最右下角灰色的“自定义安装 ▾”。",
                    "traps": [
                        {
                            "x": 0.24,
                            "y": 0.44,
                            "w": 0.52,
                            "h": 0.16,
                            "label": "“极速一键安装”捆绑陷阱",
                            "warning": "中招啦！大绿按钮会自动装进安全卫士、导航浏览器并篡改你的首页！请点右下角的【自定义安装】。",
                        }
                    ],
                },
                {
                    "title": "第 2 步：先取消勾选捆绑全家桶",
                    "instruction": "先不要急着点“立即开始安装”，先点击红框里默认打勾的【免费安装 XX 安全卫士...】把它取消勾选！",
                    "image_path": "/static/demos/installer_2.svg",
                    "target_x": 0.08,
                    "target_y": 0.54,
                    "target_w": 0.82,
                    "target_h": 0.12,
                    "success_msg": "干得漂亮！捆绑软件的勾已经去掉了。",
                    "hint_text": "点击中间红色框里写着“免费安装 XX 安全卫士”的那一行取消勾选。",
                    "traps": [
                        {
                            "x": 0.26,
                            "y": 0.76,
                            "w": 0.48,
                            "h": 0.13,
                            "label": "未取消勾选就点安装",
                            "warning": "等等！上面“免费安装 XX 安全卫士并锁定首页”的勾还没取消呢，现在点安装还是会中招！",
                        }
                    ],
                },
                {
                    "title": "第 3 步：确认无捆绑后点“开始纯净安装”",
                    "instruction": "确认已取消全部捆绑项，忽略左下角加速器推广广告，点击中间绿色的【开始纯净安装】。",
                    "image_path": "/static/demos/installer_3.svg",
                    "target_x": 0.26,
                    "target_y": 0.76,
                    "target_w": 0.48,
                    "target_h": 0.13,
                    "success_msg": "纯净安装通关！以后帮自己和室友装软件再也不怕全家桶。",
                    "hint_text": "点击底部正中央的绿色按钮“开始纯净安装”。",
                    "traps": [
                        {
                            "x": 0.05,
                            "y": 0.84,
                            "w": 0.20,
                            "h": 0.10,
                            "label": "左下角推广广告",
                            "warning": "左下角是顺带塞进来的加速器广告，不要点！点中间的“开始纯净安装”。",
                        }
                    ],
                },
            ],
            "sample_tip": (
                1,
                "Windows 10 / 11",
                "【示例贴士】装开源或学习软件建议优先从官网/GitHub Releases 下载，避开搜索结果前排带“广告”标的第三方下载站。",
            ),
        },
        {
            "id": 5,
            "author_id": 1,
            "title": "【示例】电脑办公入门：新建并安全保存工作文档",
            "category": "office",
            "audience": "零基础学电脑 / 求职入门",
            "summary": "专为第一次用电脑处理工作文档的人设计：从桌面打开文档软件、写完先点“文件”保存而不是直接点关闭，并存到好找的“工作资料”文件夹。",
            "tags": "电脑入门,办公文档,保存文件",
            "bilibili_url": "",
            "bilibili_bvid": "",
            "bilibili_p": 1,
            "bilibili_t": 0,
            "steps": [
                {
                    "title": "第 1 步：在桌面打开“文字文档”软件",
                    "instruction": "避开左上角的回收站，点击桌面左侧深绿色图标【文字文档】新建一份文件。",
                    "image_path": "/static/demos/office_1.svg",
                    "target_x": 0.05,
                    "target_y": 0.44,
                    "target_w": 0.18,
                    "target_h": 0.24,
                    "success_msg": "打开成功！接下来进入文档编辑画面。",
                    "hint_text": "看桌面最左边中间那块写着 DOC 文字文档的图标。",
                    "traps": [
                        {
                            "x": 0.05,
                            "y": 0.16,
                            "w": 0.16,
                            "h": 0.22,
                            "label": "回收站",
                            "warning": "这是回收站，专门放删掉的文件，新建工作文档要点击下面的【文字文档】图标。",
                        }
                    ],
                },
                {
                    "title": "第 2 步：写完内容先点左上角“文件”保存",
                    "instruction": "打完工作记录后，千万别直接点右上角“关闭窗口”，请先点击左上角深绿色的【文件】按钮。",
                    "image_path": "/static/demos/office_2.svg",
                    "target_x": 0.04,
                    "target_y": 0.13,
                    "target_w": 0.11,
                    "target_h": 0.09,
                    "success_msg": "很稳妥！先点文件保存，打过的字才不会丢。",
                    "hint_text": "看软件窗口最左上角的深绿色【文件】按钮。",
                    "traps": [
                        {
                            "x": 0.85,
                            "y": 0.13,
                            "w": 0.11,
                            "h": 0.09,
                            "label": "未保存直接关闭",
                            "warning": "先别点关闭窗口！内容还没保存，直接关闭会让刚才辛辛苦苦打的字全部丢失，请先点左上角【文件】。",
                        }
                    ],
                },
                {
                    "title": "第 3 步：确认存到“工作资料”并点击“保存”",
                    "instruction": "左侧已选中“桌面 / 工作资料”，不要改存到系统临时目录，直接点击右下角深绿色【保存】按钮。",
                    "image_path": "/static/demos/office_3.svg",
                    "target_x": 0.78,
                    "target_y": 0.78,
                    "target_w": 0.16,
                    "target_h": 0.10,
                    "success_msg": "太棒了！文档已经安全保存好，以后在桌面【工作资料】里一眼就能找到。",
                    "hint_text": "看窗口最右下角的深绿色【保存】按钮。",
                    "traps": [
                        {
                            "x": 0.04,
                            "y": 0.54,
                            "w": 0.25,
                            "h": 0.12,
                            "label": "误选系统临时目录",
                            "warning": "不要存进 C 盘临时目录里，以后会找不到文件！已经选好【桌面 / 工作资料】，直接点右下角【保存】。",
                        },
                        {
                            "x": 0.63,
                            "y": 0.78,
                            "w": 0.13,
                            "h": 0.10,
                            "label": "误点取消",
                            "warning": "点【取消】不会保存文件哦，请点击它右边的深绿色【保存】按钮。",
                        },
                    ],
                },
            ],
            "sample_tip": (
                2,
                "电脑办公通用",
                "【示例贴士】平时在电脑里打字时，每写完一段也可以同时按键盘上的 Ctrl + S 快捷键随时保存，不用担心突然断电丢稿。",
            ),
        },
        {
            "id": 6,
            "author_id": 3,
            "title": "【示例】前沿 AI 工具上手：获取密钥与本机安全配置",
            "category": "campus",
            "audience": "大学生 / 首次接触 AI 与前沿软件",
            "summary": "自学 Codex、Orange、Hermes 等前沿工具时常卡在英文后台、密钥复制与环境配置。用 3 步模拟演练练熟 API Key 获取与防泄露原则。",
            "tags": "AI工具,Codex,环境配置,防泄露",
            "bilibili_url": "",
            "bilibili_bvid": "",
            "bilibili_p": 1,
            "bilibili_t": 0,
            "steps": [
                {
                    "title": "第 1 步：在控制台左侧找到“API Keys / 密钥管理”",
                    "instruction": "避开右上角付费订阅和左下角红色注销按钮，点击左侧菜单的【API Keys / 密钥管理】。",
                    "image_path": "/static/demos/ai_tool_1.svg",
                    "target_x": 0.05,
                    "target_y": 0.36,
                    "target_w": 0.24,
                    "target_h": 0.12,
                    "success_msg": "定位准确！大多数 AI 开发与命令行工具的密钥入口都在这里。",
                    "hint_text": "看左侧栏第二个带绿框的选项“API Keys / 密钥管理”。",
                    "traps": [
                        {
                            "x": 0.05,
                            "y": 0.72,
                            "w": 0.24,
                            "h": 0.11,
                            "label": "误点注销账号",
                            "warning": "千万别点左下角红色的 Delete Account，那是注销账号！请点上方绿框的【API Keys / 密钥管理】。",
                        },
                        {
                            "x": 0.64,
                            "y": 0.32,
                            "w": 0.30,
                            "h": 0.13,
                            "label": "企业版付费订阅",
                            "warning": "个人学习不需要升级企业订阅，直接点击左侧的【API Keys / 密钥管理】即可。",
                        },
                    ],
                },
                {
                    "title": "第 2 步：关闭窗口前先点击“复制密钥”",
                    "instruction": "新生成的密钥通常只展示这一次，不要直接点关闭，请先点击右下角深绿色的【复制密钥】。",
                    "image_path": "/static/demos/ai_tool_2.svg",
                    "target_x": 0.76,
                    "target_y": 0.76,
                    "target_w": 0.18,
                    "target_h": 0.10,
                    "success_msg": "已安全复制！接下来把它配到本机环境里。",
                    "hint_text": "点击弹窗最右下角的深绿色【复制密钥】按钮。",
                    "traps": [
                        {
                            "x": 0.58,
                            "y": 0.76,
                            "w": 0.16,
                            "h": 0.10,
                            "label": "未复制直接关闭",
                            "warning": "先别直接关闭！关闭后通常再也看不到这串完整密钥，只能重新生成。请点右边的【复制密钥】。",
                        }
                    ],
                },
                {
                    "title": "第 3 步：仅保存到本机环境，绝不写入公开代码",
                    "instruction": "避开把密钥明文写进代码提交 GitHub 的高危误操作，点击右下角【仅保存到本机环境并测试连接】。",
                    "image_path": "/static/demos/ai_tool_3.svg",
                    "target_x": 0.52,
                    "target_y": 0.76,
                    "target_w": 0.40,
                    "target_h": 0.11,
                    "success_msg": "通关成功！你已掌握前沿 AI 工具从密钥获取到本机安全配置的关键步骤。",
                    "hint_text": "点击底部右侧的深绿色按钮【仅保存到本机环境并测试连接】。",
                    "traps": [
                        {
                            "x": 0.08,
                            "y": 0.54,
                            "w": 0.84,
                            "h": 0.12,
                            "label": "密钥明文提交公开仓库",
                            "warning": "高危操作！把 API Key 明文写进源码并提交到公开仓库会被自动扫描盗刷，请选右下角【仅保存到本机环境】。",
                        }
                    ],
                },
            ],
            "sample_tip": (
                1,
                "前沿软件 / AI 工具通用",
                "【示例贴士】像 Codex、Hermes、Orange 等前沿工具初次自学最容易卡在英文界面、账号授权和环境变量，把踩过的配置流程做成 3 步演练，同学 1 分钟就能上手。",
            ),
        },
        {
            "id": 7,
            "author_id": 1,
            "title": "【示例】鸿蒙 Hi3861 照明实验预习：避开 4 个高频卡点",
            "category": "appliance",
            "audience": "智慧校园 / 硬件实验课学生",
            "summary": "提炼自《智慧校园建设与管理》鸿蒙自习空间照明实验（43 步实践）：课前练熟 2.4 GHz 热点频段、MQTT 1883 端口、开发板 NFC 线圈写网与烧录复位键。",
            "tags": "Hi3861,鸿蒙开发板,MQTT,实验预习",
            "bilibili_url": "",
            "bilibili_bvid": "",
            "bilibili_p": 1,
            "bilibili_t": 0,
            "steps": [
                {
                    "title": "第 1 步：移动热点网络频带必须选 2.4 GHz",
                    "instruction": "在 Windows 移动热点属性里，不要保留默认“任何可用频率”也不要选 5 GHz，点击【2.4 GHz】。",
                    "image_path": "/static/demos/hi3861_1.svg",
                    "target_x": 0.10,
                    "target_y": 0.52,
                    "target_w": 0.80,
                    "target_h": 0.14,
                    "success_msg": "选对了！Hi3861 模组只支持 2.4 GHz 频段，配网第一坑顺利避开。",
                    "hint_text": "点击中间深绿色框里的“2.4 GHz”。",
                    "traps": [
                        {
                            "x": 0.10,
                            "y": 0.34,
                            "w": 0.80,
                            "h": 0.14,
                            "label": "未锁定频带(任何可用频率)",
                            "warning": "保留“任何可用频率”时系统可能切到 5 GHz，导致开发板 OLED 一直显示 wifi no！请明确选【2.4 GHz】。",
                        },
                        {
                            "x": 0.10,
                            "y": 0.70,
                            "w": 0.80,
                            "h": 0.14,
                            "label": "误选 5 GHz 频段",
                            "warning": "Hi3861 不支持 5 GHz 热点，选这里开发板永远连不上网！请选上面的【2.4 GHz】。",
                        },
                    ],
                },
                {
                    "title": "第 2 步：核对云端设备接入端口，选 MQTT (1883)",
                    "instruction": "在云平台实例“接入信息”里，本实验固件走普通 TCP 接入，请避开 MQTTS (8883)，点击【MQTT (1883)】。",
                    "image_path": "/static/demos/hi3861_2.svg",
                    "target_x": 0.34,
                    "target_y": 0.57,
                    "target_w": 0.56,
                    "target_h": 0.18,
                    "success_msg": "核对准确！记下这行对应的设备侧域名和 1883 端口。",
                    "hint_text": "点击右侧下方深绿色框里的“MQTT (1883)”。",
                    "traps": [
                        {
                            "x": 0.34,
                            "y": 0.34,
                            "w": 0.56,
                            "h": 0.18,
                            "label": "误选 MQTTS (8883)",
                            "warning": "8883 是 TLS 加密端口，本实验普通 TCP 固件直连会失败并停在 mqtt ser no！请选下方【MQTT (1883)】。",
                        }
                    ],
                },
                {
                    "title": "第 3 步：找准 Hi3861 开发板的 NFC 线圈写入 Wi-Fi",
                    "instruction": "开发板通电后，手机 NFC 感应区要贴近板子左侧的【NFC 线圈】方框，不要贴到风扇或主芯片上。",
                    "image_path": "/static/demos/hi3861_3.svg",
                    "target_x": 0.10,
                    "target_y": 0.40,
                    "target_w": 0.28,
                    "target_h": 0.30,
                    "success_msg": "位置很准！贴紧保持不动，手机提示写入成功后再移开。",
                    "hint_text": "点击开发板左侧 OLED 屏幕正下方的方框“NFC 线圈”。",
                    "traps": [
                        {
                            "x": 0.43,
                            "y": 0.20,
                            "w": 0.33,
                            "h": 0.39,
                            "label": "误贴风扇/蜂鸣器区",
                            "warning": "这里是散热风扇和蜂鸣器模块，没有 NFC 天线！请贴开发板左侧的【NFC 线圈】。",
                        },
                        {
                            "x": 0.43,
                            "y": 0.62,
                            "w": 0.33,
                            "h": 0.26,
                            "label": "误贴主控芯片区",
                            "warning": "下方是 Hi3861 主控芯片，手机贴这里写不进 Wi-Fi 记录！请贴左侧【NFC 线圈】。",
                        },
                    ],
                },
                {
                    "title": "第 4 步：烧录提示等待连接时，短按“复位按键 (RESET)”",
                    "instruction": "终端出现 Connecting, please reset device... 时，保持供电，短按开发板底边中间的【复位按键 (RESET)】一次。",
                    "image_path": "/static/demos/hi3861_4.svg",
                    "target_x": 0.36,
                    "target_y": 0.60,
                    "target_w": 0.26,
                    "target_h": 0.25,
                    "success_msg": "预习全部通关！烧录出现 SUCCESS 后再短按一次复位，即可按 OLED 提示依次验证 wifi / mqtt 状态。",
                    "hint_text": "点击开发板底边正中间深绿色的【复位按键 (RESET)】。",
                    "traps": [
                        {
                            "x": 0.08,
                            "y": 0.60,
                            "w": 0.24,
                            "h": 0.25,
                            "label": "误拨电源开关 OFF",
                            "warning": "千万别把电源拨到 OFF！断电会直接让串口断开、烧录失败。请短按中间的【复位按键 (RESET)】。",
                        },
                        {
                            "x": 0.66,
                            "y": 0.60,
                            "w": 0.25,
                            "h": 0.25,
                            "label": "误按用户按键 KEY2",
                            "warning": "右侧是用户自定义功能键，不会触发 HiBurn 烧录握手！请按中间的【复位按键 (RESET)】。",
                        },
                    ],
                },
            ],
            "sample_tip": (
                4,
                "Hi3861 排查速记",
                "【示例贴士】修改 BUILD.gn 时记得用 # 注释掉旧实验只留 smartLamp；烧录后按 OLED 顺序排错：wifi no 查 2.4G 热点与 NFC，mqtt ser no 查 IPv4 与 1883，mqtt cli no 查设备鉴权参数。",
            ),
        },
    ]

    for drill in sample_drills:
        conn.execute(
            """INSERT INTO drills
               (id, author_id, title, category, audience, summary, tags,
                bilibili_url, bilibili_bvid, bilibili_p, bilibili_t, is_sample)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)""",
            (
                drill["id"],
                drill["author_id"],
                drill["title"],
                drill["category"],
                drill["audience"],
                drill["summary"],
                drill["tags"],
                drill["bilibili_url"],
                drill["bilibili_bvid"],
                drill["bilibili_p"],
                drill["bilibili_t"],
            ),
        )
        step_ids = {}
        for idx, step in enumerate(drill["steps"], start=1):
            cur = conn.execute(
                """INSERT INTO drill_steps
                   (drill_id, step_order, title, instruction, image_path,
                    target_x, target_y, target_w, target_h, success_msg, hint_text, traps_json)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    drill["id"],
                    idx,
                    step["title"],
                    step["instruction"],
                    step["image_path"],
                    step["target_x"],
                    step["target_y"],
                    step["target_w"],
                    step["target_h"],
                    step["success_msg"],
                    step["hint_text"],
                    json.dumps(step["traps"], ensure_ascii=False),
                ),
            )
            step_ids[idx] = cur.lastrowid

        tip_step_order, device_tag, tip_content = drill["sample_tip"]
        conn.execute(
            """INSERT INTO step_tips
               (drill_id, step_id, author_id, device_tag, content, helpful_count, is_sample)
               VALUES (?, ?, ?, ?, ?, 0, 1)""",
            (
                drill["id"],
                step_ids[tip_step_order],
                drill["author_id"],
                device_tag,
                tip_content,
            ),
        )


def get_drill_stats(conn, drill_id: int) -> dict:
    """Compute 100% real (non-fabricated) run and click analytics for a drill."""
    run_row = conn.execute(
        """SELECT COUNT(*) AS total_runs,
                  SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) AS passed_runs,
                  SUM(CASE WHEN mode = 'exam' THEN 1 ELSE 0 END) AS exam_runs,
                  SUM(CASE WHEN mode = 'exam' AND passed = 1 THEN 1 ELSE 0 END) AS exam_passed
           FROM practice_runs
           WHERE drill_id = ? AND completed_at IS NOT NULL""",
        (drill_id,),
    ).fetchone()

    click_row = conn.execute(
        """SELECT COUNT(*) AS total_clicks,
                  SUM(CASE WHEN outcome = 'hit' THEN 1 ELSE 0 END) AS hit_clicks,
                  SUM(CASE WHEN outcome = 'trap' THEN 1 ELSE 0 END) AS trap_clicks,
                  SUM(CASE WHEN outcome = 'miss' THEN 1 ELSE 0 END) AS miss_clicks
           FROM click_events
           WHERE drill_id = ?""",
        (drill_id,),
    ).fetchone()

    total_runs = run_row["total_runs"] or 0
    passed_runs = run_row["passed_runs"] or 0
    exam_runs = run_row["exam_runs"] or 0
    exam_passed = run_row["exam_passed"] or 0

    return {
        "total_runs": total_runs,
        "passed_runs": passed_runs,
        "pass_rate": round(passed_runs * 100.0 / total_runs, 1) if total_runs else None,
        "exam_runs": exam_runs,
        "exam_passed": exam_passed,
        "exam_pass_rate": round(exam_passed * 100.0 / exam_runs, 1) if exam_runs else None,
        "total_clicks": click_row["total_clicks"] or 0,
        "hit_clicks": click_row["hit_clicks"] or 0,
        "trap_clicks": click_row["trap_clicks"] or 0,
        "miss_clicks": click_row["miss_clicks"] or 0,
    }


def get_drill_heatmap(conn, drill_id: int) -> dict:
    """Aggregate real click coordinates and top traps per step for a drill."""
    steps = [
        dict(row)
        for row in conn.execute(
            "SELECT * FROM drill_steps WHERE drill_id = ? ORDER BY step_order ASC",
            (drill_id,),
        ).fetchall()
    ]
    clicks = [
        dict(row)
        for row in conn.execute(
            """SELECT step_id, x, y, outcome, trap_label, created_at
               FROM click_events
               WHERE drill_id = ?
               ORDER BY id DESC LIMIT 500""",
            (drill_id,),
        ).fetchall()
    ]

    by_step = {}
    for c in clicks:
        by_step.setdefault(c["step_id"], []).append(c)

    step_reports = []
    trap_tally = {}
    for step in steps:
        pts = by_step.get(step["id"], [])
        hits = sum(1 for p in pts if p["outcome"] == "hit")
        traps = sum(1 for p in pts if p["outcome"] == "trap")
        misses = sum(1 for p in pts if p["outcome"] == "miss")
        for p in pts:
            if p["outcome"] == "trap" and p["trap_label"]:
                key = f"第 {step['step_order']} 步 · {p['trap_label']}"
                trap_tally[key] = trap_tally.get(key, 0) + 1
        step_reports.append(
            {
                "id": step["id"],
                "step_order": step["step_order"],
                "title": step["title"],
                "image_path": step["image_path"],
                "target": {
                    "x": step["target_x"],
                    "y": step["target_y"],
                    "w": step["target_w"],
                    "h": step["target_h"],
                },
                "traps": json.loads(step["traps_json"] or "[]"),
                "hits": hits,
                "trap_hits": traps,
                "misses": misses,
                "total": len(pts),
                "points": [
                    {"x": p["x"], "y": p["y"], "outcome": p["outcome"], "trap_label": p["trap_label"]}
                    for p in pts
                ],
            }
        )

    top_traps = sorted(
        [{"label": k, "count": v} for k, v in trap_tally.items()],
        key=lambda item: item["count"],
        reverse=True,
    )
    return {
        "stats": get_drill_stats(conn, drill_id),
        "steps": step_reports,
        "top_traps": top_traps,
    }
