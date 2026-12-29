# -*- coding: utf-8 -*-
"""Generate clean, realistic SVG mock UI screens for SkillBridge 2.0 sample drills."""

from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent / "skillbridge" / "static" / "demos"
FONT = "-apple-system, BlinkMacSystemFont, PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif"


def phone_shell(title: str, body: str, bg: str = "#f5f5f5") -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 720" width="400" height="720">
  <defs>
    <filter id="softShadow" x="-4%" y="-4%" width="108%" height="112%">
      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#1c1917" flood-opacity="0.06"/>
    </filter>
  </defs>
  <rect width="400" height="720" fill="{bg}"/>
  <!-- Status bar -->
  <rect width="400" height="36" fill="#ffffff"/>
  <text x="22" y="23" font-family="{FONT}" font-size="13" font-weight="600" fill="#18181b">09:41</text>
  <text x="378" y="23" text-anchor="end" font-family="{FONT}" font-size="11.5" fill="#71717a">5G  86%</text>
  <!-- Navigation bar -->
  <rect y="36" width="400" height="50" fill="#ffffff"/>
  <line x1="0" y1="86" x2="400" y2="86" stroke="#e4e4e7" stroke-width="1"/>
  <text x="200" y="67" text-anchor="middle" font-family="{FONT}" font-size="16.5" font-weight="600" fill="#18181b">{title}</text>
  <text x="20" y="67" font-family="{FONT}" font-size="14" fill="#52525b">返回</text>
  <text x="380" y="66" text-anchor="end" font-family="{FONT}" font-size="11" fill="#a1a1aa">示例界面</text>
  {body}
</svg>'''


def desktop_shell(title: str, body: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 460" width="720" height="460">
  <defs>
    <filter id="winShadow" x="-4%" y="-4%" width="108%" height="112%">
      <feDropShadow dx="0" dy="6" stdDeviation="10" flood-color="#18181b" flood-opacity="0.10"/>
    </filter>
  </defs>
  <rect width="720" height="460" fill="#eae8e3"/>
  <rect x="20" y="18" width="680" height="424" rx="12" fill="#ffffff" stroke="#d6d3d1" filter="url(#winShadow)"/>
  <path d="M20 30 Q20 18 32 18 L688 18 Q700 18 700 30 L700 54 L20 54 Z" fill="#f5f5f4"/>
  <line x1="20" y1="54" x2="700" y2="54" stroke="#e7e5e4"/>
  <text x="38" y="40" font-family="{FONT}" font-size="13.5" font-weight="600" fill="#292524">{title}</text>
  <text x="680" y="40" text-anchor="end" font-family="{FONT}" font-size="11" fill="#a8a29e">示例界面</text>
  {body}
</svg>'''


def appliance_shell(title: str, body: str) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 460" width="720" height="460">
  <defs>
    <linearGradient id="panelBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#27272a"/>
      <stop offset="100%" stop-color="#18181b"/>
    </linearGradient>
  </defs>
  <rect width="720" height="460" fill="#e7e5e4"/>
  <rect x="18" y="20" width="684" height="420" rx="20" fill="url(#panelBg)" stroke="#3f3f46" stroke-width="2"/>
  <text x="44" y="58" font-family="{FONT}" font-size="16" font-weight="600" fill="#f4f4f5">{title}</text>
  <text x="676" y="58" text-anchor="end" font-family="{FONT}" font-size="11.5" fill="#a1a1aa">示例控制面板</text>
  {body}
</svg>'''


SCREENS = {}

# ---------------------------------------------------------------------------
# Drill 1: 手机预约医院挂号 (400x720)
# ---------------------------------------------------------------------------
SCREENS["hospital_1.svg"] = phone_shell(
    "市人民医院服务号",
    f'''
  <!-- Ad Banner [0.06, 0.14, 0.88, 0.14] => x=24, y=101, w=352, h=101 -->
  <rect x="24" y="101" width="352" height="101" rx="12" fill="#2e7d5b" filter="url(#softShadow)"/>
  <rect x="330" y="111" width="34" height="18" rx="4" fill="rgba(255,255,255,0.22)"/>
  <text x="347" y="124" text-anchor="middle" font-family="{FONT}" font-size="10" fill="#ffffff">广告</text>
  <text x="42" y="142" font-family="{FONT}" font-size="18" font-weight="700" fill="#ffffff">极速免排队 VIP 挂号通道</text>
  <text x="42" y="168" font-family="{FONT}" font-size="13" fill="#d1fae5">点击立即开通会员，优先预约专家号</text>
  <text x="42" y="190" font-family="{FONT}" font-size="11" fill="#a7f3d0">第三方推广服务</text>

  <!-- Official notice card -->
  <rect x="24" y="220" width="352" height="64" rx="10" fill="#ffffff" filter="url(#softShadow)"/>
  <text x="40" y="246" font-family="{FONT}" font-size="14" font-weight="600" fill="#18181b">门诊预约须知</text>
  <text x="40" y="268" font-family="{FONT}" font-size="12.5" fill="#71717a">请点击下方菜单“就医服务”进入医院官方挂号</text>

  <!-- Popup ad [0.12, 0.42, 0.76, 0.11] => x=48, y=302, w=304, h=79 -->
  <rect x="48" y="302" width="304" height="79" rx="12" fill="#fffaf0" stroke="#e5a96b" stroke-width="1.5" filter="url(#softShadow)"/>
  <text x="66" y="334" font-family="{FONT}" font-size="15.5" font-weight="700" fill="#9a3412">领取 50 元就医补贴券</text>
  <text x="66" y="360" font-family="{FONT}" font-size="12" fill="#92400e">限时发放，点击马上到账（第三方广告）</text>

  <!-- Message bubble -->
  <rect x="24" y="406" width="286" height="58" rx="10" fill="#ffffff"/>
  <text x="40" y="431" font-family="{FONT}" font-size="13" fill="#3f3f46">欢迎关注市人民医院官方服务号。</text>
  <text x="40" y="451" font-family="{FONT}" font-size="12" fill="#71717a">挂号、缴费与查报告均在下方菜单栏。</text>

  <!-- Bottom menu bar -->
  <rect x="0" y="620" width="400" height="100" fill="#ffffff"/>
  <line x1="0" y1="620" x2="400" y2="620" stroke="#e4e4e7"/>
  <!-- Target [0.05, 0.86, 0.30, 0.10] -->
  <rect x="20" y="630" width="120" height="60" rx="10" fill="#f0f7f4" stroke="#1f513f" stroke-width="1.5"/>
  <text x="80" y="658" text-anchor="middle" font-family="{FONT}" font-size="15.5" font-weight="700" fill="#1f513f">就医服务</text>
  <text x="80" y="676" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#527968">官方菜单</text>

  <rect x="148" y="630" width="112" height="60" rx="10" fill="#fafafa" stroke="#e4e4e7"/>
  <text x="204" y="665" text-anchor="middle" font-family="{FONT}" font-size="14.5" fill="#52525b">报告查询</text>

  <rect x="268" y="630" width="112" height="60" rx="10" fill="#fafafa" stroke="#e4e4e7"/>
  <text x="324" y="665" text-anchor="middle" font-family="{FONT}" font-size="14.5" fill="#52525b">医院介绍</text>
''',
)

SCREENS["hospital_2.svg"] = phone_shell(
    "就医服务",
    f'''
  <!-- Trap [0.08, 0.20, 0.84, 0.13] -->
  <rect x="32" y="144" width="336" height="94" rx="12" fill="#fef2f2" stroke="#fca5a5" stroke-width="1.5" filter="url(#softShadow)"/>
  <text x="50" y="178" font-family="{FONT}" font-size="16" font-weight="700" fill="#991b1b">第三方代挂号加急服务  68元/次</text>
  <text x="50" y="204" font-family="{FONT}" font-size="12.5" fill="#b91c1c">跑腿代约，需额外支付服务费</text>
  <text x="50" y="224" font-family="{FONT}" font-size="11" fill="#dc2626">非医院官方收费项</text>

  <text x="32" y="272" font-family="{FONT}" font-size="14" font-weight="600" fill="#52525b">医院官方服务</text>

  <!-- Target [0.08, 0.40, 0.40, 0.19] -->
  <rect x="32" y="290" width="160" height="134" rx="14" fill="#ffffff" stroke="#1f513f" stroke-width="1.5" filter="url(#softShadow)"/>
  <rect x="86" y="314" width="52" height="44" rx="10" fill="#e9f2ee"/>
  <text x="112" y="342" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="#1f513f">挂号</text>
  <text x="112" y="384" text-anchor="middle" font-family="{FONT}" font-size="16.5" font-weight="700" fill="#18181b">预约挂号</text>
  <text x="112" y="406" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#71717a">官方免费入口</text>

  <rect x="208" y="290" width="160" height="134" rx="14" fill="#ffffff" stroke="#e4e4e7" filter="url(#softShadow)"/>
  <rect x="262" y="314" width="52" height="44" rx="10" fill="#f4f4f5"/>
  <text x="288" y="342" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="600" fill="#52525b">缴费</text>
  <text x="288" y="384" text-anchor="middle" font-family="{FONT}" font-size="16" font-weight="600" fill="#27272a">门诊缴费</text>
  <text x="288" y="406" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#71717a">看诊后使用</text>

  <rect x="32" y="442" width="160" height="118" rx="14" fill="#ffffff" stroke="#e4e4e7"/>
  <text x="112" y="496" text-anchor="middle" font-family="{FONT}" font-size="15.5" font-weight="600" fill="#27272a">检验报告</text>
  <text x="112" y="518" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#71717a">查看化验单</text>

  <rect x="208" y="442" width="160" height="118" rx="14" fill="#ffffff" stroke="#e4e4e7"/>
  <text x="288" y="496" text-anchor="middle" font-family="{FONT}" font-size="15.5" font-weight="600" fill="#27272a">就诊人管理</text>
  <text x="288" y="518" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#71717a">绑定医保卡</text>
''',
)

SCREENS["hospital_3.svg"] = phone_shell(
    "确认预约信息",
    f'''
  <rect x="24" y="108" width="352" height="270" rx="14" fill="#ffffff" filter="url(#softShadow)"/>
  <text x="44" y="142" font-family="{FONT}" font-size="15.5" font-weight="700" fill="#18181b">挂号单详情</text>
  <line x1="44" y1="158" x2="356" y2="158" stroke="#f4f4f5"/>
  <text x="44" y="192" font-family="{FONT}" font-size="14" fill="#71717a">就诊科室</text>
  <text x="356" y="192" text-anchor="end" font-family="{FONT}" font-size="14.5" font-weight="600" fill="#18181b">普通内科门诊</text>
  <text x="44" y="230" font-family="{FONT}" font-size="14" fill="#71717a">就诊时段</text>
  <text x="356" y="230" text-anchor="end" font-family="{FONT}" font-size="14.5" font-weight="600" fill="#18181b">明天 上午 09:00-09:30</text>
  <text x="44" y="268" font-family="{FONT}" font-size="14" fill="#71717a">就诊人</text>
  <text x="356" y="268" text-anchor="end" font-family="{FONT}" font-size="14.5" font-weight="600" fill="#18181b">示例就诊人（已绑卡）</text>
  <text x="44" y="306" font-family="{FONT}" font-size="14" fill="#71717a">医事服务费</text>
  <text x="356" y="306" text-anchor="end" font-family="{FONT}" font-size="18" font-weight="700" fill="#1f513f">15.00 元</text>
  <text x="44" y="350" font-family="{FONT}" font-size="12" fill="#527968">到院取号后再扣费，无需额外购买附加险</text>

  <!-- Trap [0.08, 0.66, 0.84, 0.09] -->
  <rect x="32" y="475" width="336" height="65" rx="12" fill="#fefce8" stroke="#e5c158" stroke-width="1.5"/>
  <text x="50" y="503" font-family="{FONT}" font-size="14" font-weight="600" fill="#854d0e">顺便开通“安心医疗险” 29元/月</text>
  <text x="50" y="525" font-family="{FONT}" font-size="11.5" fill="#a16207">勾选后将每月自动扣费（非必选）</text>

  <!-- Target [0.10, 0.82, 0.80, 0.10] -->
  <rect x="40" y="590" width="320" height="70" rx="35" fill="#1f513f" filter="url(#softShadow)"/>
  <text x="200" y="632" text-anchor="middle" font-family="{FONT}" font-size="18" font-weight="700" fill="#ffffff">确认提交预约</text>
''',
)

# ---------------------------------------------------------------------------
# Drill 2: 微信给家人共享实时位置 (400x720)
# ---------------------------------------------------------------------------
SCREENS["wechat_1.svg"] = phone_shell(
    "家人聊天",
    f'''
  <rect x="24" y="114" width="268" height="68" rx="10" fill="#ffffff" filter="url(#softShadow)"/>
  <text x="40" y="142" font-family="{FONT}" font-size="14" fill="#18181b">妈，您现在走到公园哪边了？</text>
  <text x="40" y="165" font-family="{FONT}" font-size="14" fill="#18181b">发个实时位置给我，我去接您。</text>

  <rect x="128" y="206" width="248" height="50" rx="10" fill="#95ec69"/>
  <text x="146" y="236" font-family="{FONT}" font-size="14" fill="#18181b">好，我这就点右下角加号发给你</text>

  <!-- Bottom input bar -->
  <rect x="0" y="632" width="400" height="88" fill="#f7f7f7"/>
  <line x1="0" y1="632" x2="400" y2="632" stroke="#e4e4e7"/>

  <!-- Trap: Voice icon [0.03, 0.89, 0.12, 0.08] -->
  <circle cx="36" cy="670" r="21" fill="#ffffff" stroke="#a1a1aa" stroke-width="1.5"/>
  <text x="36" y="675" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="600" fill="#52525b">语音</text>

  <rect x="70" y="646" width="206" height="48" rx="8" fill="#ffffff" stroke="#e4e4e7"/>
  <text x="84" y="675" font-family="{FONT}" font-size="14" fill="#a1a1aa">输入聊天文字...</text>

  <circle cx="304" cy="670" r="20" fill="#ffffff" stroke="#d4d4d8"/>
  <text x="304" y="675" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#71717a">表情</text>

  <!-- Target: Plus button [0.84, 0.89, 0.13, 0.08] -->
  <circle cx="362" cy="670" r="22" fill="#ffffff" stroke="#18181b" stroke-width="2"/>
  <line x1="352" y1="670" x2="372" y2="670" stroke="#18181b" stroke-width="2.4" stroke-linecap="round"/>
  <line x1="362" y1="660" x2="362" y2="680" stroke="#18181b" stroke-width="2.4" stroke-linecap="round"/>
''',
    bg="#ededed",
)

SCREENS["wechat_2.svg"] = phone_shell(
    "家人聊天",
    f'''
  <rect x="24" y="114" width="268" height="54" rx="10" fill="#ffffff"/>
  <text x="40" y="146" font-family="{FONT}" font-size="14" fill="#18181b">妈，点展开面板里的“位置”就行</text>

  <rect x="0" y="384" width="400" height="54" fill="#f7f7f7"/>
  <line x1="0" y1="384" x2="400" y2="384" stroke="#e4e4e7"/>
  <rect x="56" y="394" width="246" height="34" rx="6" fill="#ffffff" stroke="#e4e4e7"/>
  <circle cx="362" cy="411" r="15" fill="#e4e4e7"/>
  <text x="362" y="417" text-anchor="middle" font-family="{FONT}" font-size="18" fill="#18181b">+</text>

  <rect x="0" y="438" width="400" height="282" fill="#f4f4f5"/>
  <rect x="22" y="456" width="76" height="76" rx="16" fill="#ffffff"/>
  <text x="60" y="500" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="600" fill="#52525b">相册</text>
  <text x="60" y="548" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#71717a">相册</text>

  <rect x="114" y="456" width="76" height="76" rx="16" fill="#ffffff"/>
  <text x="152" y="500" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="600" fill="#52525b">拍摄</text>
  <text x="152" y="548" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#71717a">拍摄</text>

  <rect x="206" y="456" width="76" height="76" rx="16" fill="#ffffff"/>
  <text x="244" y="500" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="600" fill="#52525b">视频</text>
  <text x="244" y="548" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#71717a">视频通话</text>

  <!-- Target: 位置 [0.74, 0.62, 0.21, 0.15] -->
  <rect x="298" y="456" width="76" height="76" rx="16" fill="#ffffff" stroke="#1f513f" stroke-width="1.8"/>
  <circle cx="336" cy="494" r="14" fill="#e9f2ee" stroke="#1f513f" stroke-width="2"/>
  <circle cx="336" cy="494" r="4.5" fill="#1f513f"/>
  <text x="336" y="548" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="#1f513f">位置</text>

  <!-- Trap: 红包 & 转账 [0.05, 0.79, 0.42, 0.15] -->
  <rect x="22" y="574" width="76" height="76" rx="16" fill="#fff5f5" stroke="#fecaca"/>
  <text x="60" y="618" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="600" fill="#b91c1c">红包</text>
  <text x="60" y="666" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#b91c1c">红包</text>

  <rect x="114" y="574" width="76" height="76" rx="16" fill="#fff5f5" stroke="#fecaca"/>
  <text x="152" y="618" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="600" fill="#b91c1c">转账</text>
  <text x="152" y="666" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#b91c1c">转账</text>

  <rect x="206" y="574" width="76" height="76" rx="16" fill="#ffffff"/>
  <text x="244" y="618" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="600" fill="#52525b">文件</text>
  <text x="244" y="666" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#71717a">文件</text>
''',
    bg="#ededed",
)

SCREENS["wechat_3.svg"] = phone_shell(
    "发送位置",
    f'''
  <rect x="20" y="106" width="360" height="334" rx="16" fill="#e6eff2" stroke="#d4e2e7"/>
  <path d="M20 220 Q180 180 380 260" stroke="#ffffff" stroke-width="14" fill="none"/>
  <path d="M160 106 L210 440" stroke="#ffffff" stroke-width="12" fill="none"/>
  <circle cx="195" cy="242" r="28" fill="rgba(31,81,63,0.16)"/>
  <circle cx="195" cy="242" r="9" fill="#1f513f" stroke="#ffffff" stroke-width="3"/>
  <rect x="112" y="276" width="176" height="30" rx="15" fill="#ffffff" filter="url(#softShadow)"/>
  <text x="200" y="295" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#27272a">当前位置：人民公园南门</text>

  <rect x="0" y="468" width="400" height="252" rx="20" fill="#ffffff" filter="url(#softShadow)"/>
  <text x="200" y="492" text-anchor="middle" font-family="{FONT}" font-size="12.5" fill="#71717a">选择位置发送方式</text>

  <!-- Trap: 发送位置 [0.06, 0.70, 0.88, 0.10] -->
  <rect x="24" y="508" width="352" height="66" rx="12" fill="#fafafa" stroke="#e4e4e7"/>
  <text x="200" y="538" text-anchor="middle" font-family="{FONT}" font-size="16" font-weight="600" fill="#3f3f46">发送位置</text>
  <text x="200" y="559" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#71717a">只发一个静态地点，不会随移动更新</text>

  <!-- Target: 共享实时位置 [0.06, 0.82, 0.88, 0.10] -->
  <rect x="24" y="592" width="352" height="68" rx="12" fill="#eef6f2" stroke="#1f513f" stroke-width="1.8"/>
  <text x="200" y="622" text-anchor="middle" font-family="{FONT}" font-size="17" font-weight="700" fill="#1f513f">共享实时位置</text>
  <text x="200" y="644" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#4d7c6b">双方实时看到移动轨迹与距离</text>

  <text x="200" y="694" text-anchor="middle" font-family="{FONT}" font-size="14" fill="#a1a1aa">取消</text>
''',
)

# ---------------------------------------------------------------------------
# Drill 3: 家用滚筒洗衣机 (720x460)
# ---------------------------------------------------------------------------
def _washer_panel(led_text: str, status_text: str, power_on: bool, std_selected: bool) -> str:
    led_color = "#6ee7b7" if power_on else "#52525b"
    power_fill = "#1f513f" if power_on else "#3f3f46"
    std_stroke = "#6ee7b7" if std_selected else "#52525b"
    std_fill = "#14332a" if std_selected else "#27272a"
    start_fill = "#1f513f" if std_selected else "#3f3f46"
    return f'''
  <rect x="468" y="88" width="204" height="128" rx="14" fill="#09090b" stroke="#3f3f46" stroke-width="1.5"/>
  <text x="570" y="156" text-anchor="middle" font-family="Consolas, monospace" font-size="42" font-weight="700" fill="{led_color}">{led_text}</text>
  <text x="570" y="194" text-anchor="middle" font-family="{FONT}" font-size="13" fill="#a1a1aa">{status_text}</text>

  <!-- Trap: 童锁 [0.07, 0.22, 0.16, 0.18] -->
  <rect x="50" y="101" width="115" height="83" rx="10" fill="#2c191d" stroke="#b91c1c" stroke-width="1.2"/>
  <text x="107" y="138" text-anchor="middle" font-family="{FONT}" font-size="15.5" font-weight="600" fill="#fca5a5">童锁</text>
  <text x="107" y="162" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#f87171">长按锁死面板</text>

  <!-- Trap: 95°C 筒自洁 [0.26, 0.22, 0.19, 0.18] -->
  <rect x="187" y="101" width="137" height="83" rx="10" fill="#2c191d" stroke="#b91c1c" stroke-width="1.2"/>
  <text x="255" y="138" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="600" fill="#fca5a5">95°C 筒自洁</text>
  <text x="255" y="162" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#f87171">空桶高温勿放衣</text>

  <rect x="342" y="101" width="104" height="83" rx="10" fill="#27272a" stroke="#3f3f46"/>
  <text x="394" y="148" text-anchor="middle" font-family="{FONT}" font-size="14" fill="#d4d4d8">预约时间</text>

  <text x="50" y="226" font-family="{FONT}" font-size="12.5" fill="#a1a1aa">常用洗衣程序</text>
  <!-- Target: 标准洗 [0.08, 0.54, 0.20, 0.22] -->
  <rect x="58" y="248" width="144" height="101" rx="12" fill="{std_fill}" stroke="{std_stroke}" stroke-width="2"/>
  <text x="130" y="294" text-anchor="middle" font-family="{FONT}" font-size="18.5" font-weight="700" fill="#fafafa">标准洗</text>
  <text x="130" y="322" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#a7f3d0">日常棉麻 48分钟</text>

  <rect x="218" y="248" width="102" height="101" rx="12" fill="#27272a" stroke="#3f3f46"/>
  <text x="269" y="296" text-anchor="middle" font-family="{FONT}" font-size="14.5" fill="#e4e4e7">快洗 15'</text>
  <text x="269" y="320" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#71717a">少量薄衣</text>

  <rect x="332" y="248" width="94" height="101" rx="12" fill="#27272a" stroke="#3f3f46"/>
  <text x="379" y="296" text-anchor="middle" font-family="{FONT}" font-size="14.5" fill="#e4e4e7">羊毛柔洗</text>
  <text x="379" y="320" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#71717a">毛衣专用</text>

  <!-- 启动/暂停 [0.61, 0.56, 0.15, 0.26] -->
  <circle cx="493" cy="316" r="49" fill="{start_fill}" stroke="#a7f3d0" stroke-width="2"/>
  <text x="493" y="314" text-anchor="middle" font-family="{FONT}" font-size="17" font-weight="700" fill="#ffffff">启动</text>
  <text x="493" y="336" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#d1fae5">暂停</text>

  <!-- 电源键 [0.79, 0.60, 0.14, 0.22] -->
  <circle cx="620" cy="322" r="43" fill="{power_fill}" stroke="#d4d4d8" stroke-width="2"/>
  <text x="620" y="320" text-anchor="middle" font-family="{FONT}" font-size="17" font-weight="700" fill="#ffffff">电源</text>
  <text x="620" y="340" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#e4e4e7">{"已开启" if power_on else "按此开机"}</text>
'''


SCREENS["washer_1.svg"] = appliance_shell(
    "滚筒洗衣机控制面板（未开机）",
    _washer_panel("OFF", "当前未通电，请先开机", power_on=False, std_selected=False),
)
SCREENS["washer_2.svg"] = appliance_shell(
    "滚筒洗衣机控制面板（已开机）",
    _washer_panel("--:--", "已开机，请选择洗衣程序", power_on=True, std_selected=False),
)
SCREENS["washer_3.svg"] = appliance_shell(
    "滚筒洗衣机控制面板（已选标准洗）",
    _washer_panel("0:48", "已选标准洗，请按启动", power_on=True, std_selected=True),
)

# ---------------------------------------------------------------------------
# Drill 4: Windows 装软件：避开捆绑组件 (720x460)
# ---------------------------------------------------------------------------
SCREENS["installer_1.svg"] = desktop_shell(
    "常用压缩工具 安装向导",
    f'''
  <text x="360" y="114" text-anchor="middle" font-family="{FONT}" font-size="22" font-weight="700" fill="#18181b">欢迎安装 常用压缩工具</text>
  <text x="360" y="144" text-anchor="middle" font-family="{FONT}" font-size="13.5" fill="#71717a">轻巧解压缩工具 · 安装前建议核对右下角选项</text>

  <!-- Trap [0.24, 0.44, 0.52, 0.16] -->
  <rect x="173" y="202" width="374" height="72" rx="36" fill="#22a06b" filter="url(#winShadow)"/>
  <text x="360" y="245" text-anchor="middle" font-family="{FONT}" font-size="20" font-weight="700" fill="#ffffff">极速一键安装</text>
  <text x="360" y="296" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#a1a1aa">点击极速安装将默认附带安装合作推荐软件并更改浏览器首页</text>

  <line x1="48" y1="350" x2="672" y2="350" stroke="#f4f4f5"/>
  <text x="56" y="392" font-family="{FONT}" font-size="12" fill="#a1a1aa">[已选] 已阅读并同意软件许可协议</text>

  <!-- Target [0.72, 0.80, 0.22, 0.10] -->
  <rect x="518" y="368" width="154" height="42" rx="8" fill="#fafaf9" stroke="#a8a29e" stroke-width="1.2"/>
  <text x="595" y="394" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="600" fill="#44403c">自定义安装</text>
''',
)

SCREENS["installer_2.svg"] = desktop_shell(
    "常用压缩工具 · 自定义安装",
    f'''
  <text x="56" y="106" font-family="{FONT}" font-size="17" font-weight="700" fill="#18181b">自定义安装选项</text>
  <text x="56" y="142" font-family="{FONT}" font-size="13.5" fill="#52525b">安装目录：</text>
  <rect x="136" y="122" width="440" height="34" rx="6" fill="#fafaf9" stroke="#d6d3d1"/>
  <text x="150" y="144" font-family="Consolas, monospace" font-size="13" fill="#27272a">D:\\Software\\ZipTool</text>
  <rect x="588" y="122" width="76" height="34" rx="6" fill="#f5f5f4" stroke="#d6d3d1"/>
  <text x="626" y="144" text-anchor="middle" font-family="{FONT}" font-size="13" fill="#44403c">更改</text>

  <text x="56" y="198" font-family="{FONT}" font-size="13.5" font-weight="600" fill="#44403c">附加组件：</text>
  <rect x="56" y="210" width="590" height="30" rx="6" fill="#fafaf9"/>
  <text x="72" y="230" font-family="{FONT}" font-size="13" fill="#52525b">[已选] 创建桌面快捷方式</text>

  <!-- Target [0.08, 0.54, 0.82, 0.12] -->
  <rect x="58" y="250" width="590" height="52" rx="8" fill="#fef2f2" stroke="#fca5a5" stroke-width="1.5"/>
  <text x="74" y="281" font-family="{FONT}" font-size="14" font-weight="600" fill="#991b1b">[已选] 附带安装“XX安全卫士与导航浏览器”并锁定首页（点此取消）</text>

  <!-- Trap [0.26, 0.76, 0.48, 0.13] -->
  <rect x="187" y="350" width="346" height="58" rx="29" fill="#27272a"/>
  <text x="360" y="385" text-anchor="middle" font-family="{FONT}" font-size="17" font-weight="600" fill="#ffffff">立即开始安装</text>
''',
)

SCREENS["installer_3.svg"] = desktop_shell(
    "常用压缩工具 · 纯净安装",
    f'''
  <text x="56" y="106" font-family="{FONT}" font-size="17" font-weight="700" fill="#18181b">自定义安装选项</text>
  <text x="56" y="142" font-family="{FONT}" font-size="13.5" fill="#52525b">安装目录：</text>
  <rect x="136" y="122" width="440" height="34" rx="6" fill="#fafaf9" stroke="#d6d3d1"/>
  <text x="150" y="144" font-family="Consolas, monospace" font-size="13" fill="#27272a">D:\\Software\\ZipTool</text>

  <rect x="58" y="196" width="590" height="44" rx="8" fill="#ecfdf3" stroke="#bbf7d0"/>
  <text x="74" y="223" font-family="{FONT}" font-size="14" font-weight="600" fill="#15803d">[未选] 已取消全部捆绑组件，当前为纯净安装</text>

  <!-- Target [0.26, 0.76, 0.48, 0.13] -->
  <rect x="187" y="350" width="346" height="58" rx="29" fill="#1f513f" filter="url(#winShadow)"/>
  <text x="360" y="385" text-anchor="middle" font-family="{FONT}" font-size="18" font-weight="700" fill="#ffffff">开始纯净安装</text>

  <!-- Trap [0.05, 0.84, 0.20, 0.10] -->
  <rect x="36" y="388" width="140" height="42" rx="8" fill="#fffaf0" stroke="#e5a96b" stroke-width="1.2"/>
  <text x="106" y="407" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="600" fill="#9a3412">领加速器体验卡</text>
  <text x="106" y="423" text-anchor="middle" font-family="{FONT}" font-size="10" fill="#92400e">推广广告</text>
''',
)

# ---------------------------------------------------------------------------
# Drill 5: 电脑办公入门：新建并保存工作文档 (720x460)
# ---------------------------------------------------------------------------
SCREENS["office_1.svg"] = desktop_shell(
    "电脑桌面（工作入门练习）",
    f'''
  <rect x="20" y="54" width="680" height="352" fill="#e6ece8"/>
  <!-- Trap: 回收站 [0.05, 0.16, 0.16, 0.22] => x=36, y=74, w=115, h=101 -->
  <rect x="42" y="76" width="104" height="94" rx="10" fill="#ffffff" stroke="#d6d3d1"/>
  <rect x="74" y="92" width="40" height="34" rx="4" fill="#f4f4f5" stroke="#a1a1aa"/>
  <text x="94" y="114" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#71717a">废纸篓</text>
  <text x="94" y="152" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="600" fill="#3f3f46">回收站</text>

  <!-- Target: WPS / 文档软件 [0.05, 0.44, 0.18, 0.24] => x=36, y=202, w=130, h=110 -->
  <rect x="42" y="204" width="120" height="104" rx="10" fill="#ffffff" stroke="#1f513f" stroke-width="1.8" filter="url(#winShadow)"/>
  <rect x="76" y="220" width="52" height="40" rx="6" fill="#1f513f"/>
  <text x="102" y="245" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="#ffffff">DOC</text>
  <text x="102" y="286" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="700" fill="#18181b">文字文档</text>
  <text x="102" y="302" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="#527968">点击新建文件</text>

  <!-- Folder icon -->
  <rect x="184" y="76" width="112" height="94" rx="10" fill="#ffffff" stroke="#d6d3d1"/>
  <rect x="214" y="94" width="52" height="32" rx="4" fill="#f3e8c8" stroke="#d4b46a"/>
  <text x="240" y="152" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="600" fill="#3f3f46">工作资料</text>

  <!-- Desktop tip card -->
  <rect x="376" y="128" width="286" height="148" rx="12" fill="rgba(255,255,255,0.9)" stroke="#d6d3d1"/>
  <text x="400" y="166" font-family="{FONT}" font-size="15.5" font-weight="700" fill="#18181b">电脑办公第一步</text>
  <text x="400" y="196" font-family="{FONT}" font-size="13" fill="#52525b">1. 打开桌面上的“文字文档”软件</text>
  <text x="400" y="222" font-family="{FONT}" font-size="13" fill="#52525b">2. 写完内容后先点左上角“文件”</text>
  <text x="400" y="248" font-family="{FONT}" font-size="13" fill="#52525b">3. 保存到“工作资料”文件夹里</text>

  <!-- Taskbar -->
  <rect x="20" y="406" width="680" height="36" fill="#27272a"/>
  <text x="44" y="429" font-family="{FONT}" font-size="12.5" font-weight="600" fill="#f4f4f5">开始</text>
  <text x="676" y="429" text-anchor="end" font-family="{FONT}" font-size="12" fill="#d4d4d8">09:41</text>
''',
)

SCREENS["office_2.svg"] = desktop_shell(
    "未命名文档 - 文字处理软件（尚未保存）",
    f'''
  <!-- Toolbar strip -->
  <rect x="20" y="54" width="680" height="44" fill="#fafaf9"/>
  <line x1="20" y1="98" x2="700" y2="98" stroke="#e4e4e7"/>

  <!-- Target: 文件 [0.04, 0.13, 0.11, 0.09] => x=29, y=60, w=79, h=41 -->
  <rect x="32" y="60" width="76" height="32" rx="6" fill="#1f513f"/>
  <text x="70" y="81" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="#ffffff">文件</text>

  <text x="134" y="81" font-family="{FONT}" font-size="13.5" fill="#52525b">开始</text>
  <text x="184" y="81" font-family="{FONT}" font-size="13.5" fill="#52525b">插入</text>
  <text x="234" y="81" font-family="{FONT}" font-size="13.5" fill="#52525b">排版</text>
  <text x="310" y="81" font-family="{FONT}" font-size="12" fill="#b45309">当前状态：有新内容未保存</text>

  <!-- Trap: 关闭窗口 X [0.85, 0.13, 0.11, 0.09] => x=612, y=60, w=79, h=41 -->
  <rect x="614" y="60" width="74" height="32" rx="6" fill="#fef2f2" stroke="#f87171"/>
  <text x="651" y="81" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="#b91c1c">关闭窗口</text>

  <!-- Document Page -->
  <rect x="116" y="116" width="488" height="300" fill="#ffffff" stroke="#d6d3d1" filter="url(#winShadow)"/>
  <text x="156" y="162" font-family="{FONT}" font-size="18" font-weight="700" fill="#18181b">本周工作交接记录</text>
  <line x1="156" y1="176" x2="564" y2="176" stroke="#e4e4e7"/>
  <text x="156" y="210" font-family="{FONT}" font-size="14" fill="#3f3f46">1. 已核对今日库房入库数量，共 42 件。</text>
  <text x="156" y="242" font-family="{FONT}" font-size="14" fill="#3f3f46">2. 明天上午 9 点需整理新的登记表。</text>
  <text x="156" y="274" font-family="{FONT}" font-size="14" fill="#3f3f46">3. 填写完成后请先保存，再关闭软件。</text>
''',
)

SCREENS["office_3.svg"] = desktop_shell(
    "另存为 · 选择保存位置",
    f'''
  <!-- Left sidebar folders -->
  <rect x="20" y="54" width="196" height="388" fill="#f5f5f4"/>
  <line x1="216" y1="54" x2="216" y2="442" stroke="#e4e4e7"/>
  <text x="40" y="88" font-family="{FONT}" font-size="12.5" font-weight="600" fill="#71717a">保存位置</text>

  <rect x="32" y="104" width="172" height="44" rx="8" fill="#e9f2ee" stroke="#1f513f" stroke-width="1.5"/>
  <text x="48" y="131" font-family="{FONT}" font-size="13.5" font-weight="700" fill="#1f513f">桌面 / 工作资料（已选）</text>

  <rect x="32" y="162" width="172" height="40" rx="8" fill="#ffffff" stroke="#e4e4e7"/>
  <text x="48" y="187" font-family="{FONT}" font-size="13" fill="#52525b">文档</text>

  <!-- Trap: System Temp C drive [0.04, 0.54, 0.25, 0.12] => x=29, y=248, w=180, h=55 -->
  <rect x="32" y="250" width="172" height="52" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="48" y="273" font-family="{FONT}" font-size="12.5" font-weight="600" fill="#b91c1c">C:\\Temp 系统临时目录</text>
  <text x="48" y="292" font-family="{FONT}" font-size="10.5" fill="#dc2626">存这里以后很难找到</text>

  <!-- Right file panel -->
  <text x="242" y="92" font-family="{FONT}" font-size="13" fill="#71717a">当前文件夹：桌面 &gt; 工作资料</text>
  <rect x="242" y="108" width="430" height="156" rx="8" fill="#fafaf9" stroke="#e4e4e7"/>
  <text x="262" y="142" font-family="{FONT}" font-size="13" fill="#52525b">已存文件：12月排班表.docx</text>
  <text x="262" y="172" font-family="{FONT}" font-size="13" fill="#52525b">已存文件：联系方式清单.docx</text>
  <text x="262" y="218" font-family="{FONT}" font-size="12.5" fill="#1f513f">提示：文件夹已选好，核对文件名后直接点右下角【保存】</text>

  <text x="242" y="302" font-family="{FONT}" font-size="13.5" font-weight="600" fill="#27272a">文件名：</text>
  <rect x="308" y="278" width="364" height="36" rx="6" fill="#ffffff" stroke="#a8a29e"/>
  <text x="322" y="301" font-family="{FONT}" font-size="13.5" fill="#18181b">本周工作交接记录.docx</text>

  <!-- Trap: 取消 [0.63, 0.78, 0.13, 0.10] => x=454, y=359, w=94, h=46 -->
  <rect x="456" y="362" width="90" height="42" rx="8" fill="#f5f5f4" stroke="#d6d3d1"/>
  <text x="501" y="388" text-anchor="middle" font-family="{FONT}" font-size="14" fill="#52525b">取消</text>

  <!-- Target: 保存 [0.78, 0.78, 0.16, 0.10] => x=562, y=359, w=115, h=46 -->
  <rect x="562" y="362" width="110" height="42" rx="8" fill="#1f513f" filter="url(#winShadow)"/>
  <text x="617" y="388" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="700" fill="#ffffff">保存</text>
''',
)

# ---------------------------------------------------------------------------
# Drill 6: 前沿 AI 工具上手：获取密钥与本机安全配置 (720x460)
# ---------------------------------------------------------------------------
SCREENS["ai_tool_1.svg"] = desktop_shell(
    "AI 开发者控制台（账号与密钥配置示例）",
    f'''
  <!-- Left sidebar -->
  <rect x="20" y="54" width="204" height="388" fill="#f5f5f4"/>
  <line x1="224" y1="54" x2="224" y2="442" stroke="#e4e4e7"/>
  <text x="42" y="90" font-family="{FONT}" font-size="12" font-weight="600" fill="#71717a">WORKSPACE SETTINGS</text>

  <rect x="34" y="106" width="174" height="42" rx="8" fill="#ffffff" stroke="#e4e4e7"/>
  <text x="50" y="132" font-family="{FONT}" font-size="13" fill="#52525b">Profile / 个人资料</text>

  <!-- Target: API Keys [0.05, 0.36, 0.24, 0.12] => x=36, y=166, w=173, h=55 -->
  <rect x="34" y="166" width="174" height="52" rx="8" fill="#e9f2ee" stroke="#1f513f" stroke-width="1.8"/>
  <text x="50" y="191" font-family="{FONT}" font-size="13.5" font-weight="700" fill="#1f513f">API Keys / 密钥管理</text>
  <text x="50" y="209" font-family="{FONT}" font-size="11" fill="#527968">配置命令行与桌面工具</text>

  <rect x="34" y="234" width="174" height="42" rx="8" fill="#ffffff" stroke="#e4e4e7"/>
  <text x="50" y="260" font-family="{FONT}" font-size="13" fill="#52525b">Usage / 用量统计</text>

  <!-- Trap: Delete Account [0.05, 0.72, 0.24, 0.11] => x=36, y=331, w=173, h=51 -->
  <rect x="34" y="332" width="174" height="48" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="50" y="361" font-family="{FONT}" font-size="13" font-weight="600" fill="#b91c1c">Delete Account / 注销</text>

  <!-- Right main area -->
  <text x="252" y="96" font-family="{FONT}" font-size="18" font-weight="700" fill="#18181b">欢迎使用 AI 工具控制台</text>
  <text x="252" y="124" font-family="{FONT}" font-size="13" fill="#71717a">要在本地电脑运行命令行工具（如 Codex 等），需先获取访问密钥。</text>

  <!-- Trap: Upgrade Enterprise [0.64, 0.20, 0.30, 0.13] => x=461, y=92, w=216, h=60 -->
  <rect x="462" y="148" width="212" height="58" rx="10" fill="#fffaf0" stroke="#e5a96b" stroke-width="1.4"/>
  <text x="480" y="175" font-family="{FONT}" font-size="13.5" font-weight="700" fill="#9a3412">Upgrade Enterprise 订阅</text>
  <text x="480" y="195" font-family="{FONT}" font-size="11" fill="#92400e">企业付费套餐（个人学习无需点）</text>

  <rect x="252" y="232" width="422" height="148" rx="10" fill="#fafaf9" stroke="#e4e4e7"/>
  <text x="274" y="268" font-family="{FONT}" font-size="14" font-weight="600" fill="#27272a">入门配置三步走</text>
  <text x="274" y="298" font-family="{FONT}" font-size="13" fill="#52525b">1. 在左侧菜单找到 API Keys / 密钥管理</text>
  <text x="274" y="324" font-family="{FONT}" font-size="13" fill="#52525b">2. 新建并及时复制密钥（通常仅展示一次）</text>
  <text x="274" y="350" font-family="{FONT}" font-size="13" fill="#52525b">3. 保存到本机环境变量，切勿上传到公开仓库</text>
''',
)

SCREENS["ai_tool_2.svg"] = desktop_shell(
    "API Keys · 新建访问密钥（示例）",
    f'''
  <rect x="64" y="96" width="592" height="316" rx="12" fill="#fafaf9" stroke="#d6d3d1" filter="url(#winShadow)"/>
  <text x="96" y="140" font-family="{FONT}" font-size="18" font-weight="700" fill="#18181b">密钥已生成，请立即复制保存</text>
  <text x="96" y="168" font-family="{FONT}" font-size="13" fill="#71717a">出于安全策略，关闭此窗口后将无法再次查看完整密钥明文。</text>

  <rect x="96" y="196" width="528" height="54" rx="8" fill="#ffffff" stroke="#a8a29e"/>
  <text x="116" y="228" font-family="Consolas, monospace" font-size="14.5" font-weight="700" fill="#18181b">sk-demo-example-key-not-real-9876543210</text>

  <rect x="96" y="268" width="528" height="52" rx="8" fill="#fefce8" stroke="#e5c158"/>
  <text x="114" y="299" font-family="{FONT}" font-size="13" fill="#854d0e">安全提示：切勿将真实密钥截图发群，或直接粘贴到公开代码仓库中。</text>

  <!-- Trap: Close without copy [0.58, 0.76, 0.16, 0.10] => x=418, y=350, w=115, h=46 -->
  <rect x="418" y="350" width="112" height="44" rx="8" fill="#f5f5f4" stroke="#d6d3d1"/>
  <text x="474" y="377" text-anchor="middle" font-family="{FONT}" font-size="14" fill="#52525b">直接关闭</text>

  <!-- Target: Copy Key [0.76, 0.76, 0.18, 0.10] => x=547, y=350, w=130, h=46 -->
  <rect x="546" y="350" width="128" height="44" rx="8" fill="#1f513f" filter="url(#winShadow)"/>
  <text x="610" y="377" text-anchor="middle" font-family="{FONT}" font-size="14.5" font-weight="700" fill="#ffffff">复制密钥</text>
''',
)

SCREENS["ai_tool_3.svg"] = desktop_shell(
    "本机命令行工具 · 环境变量配置（示例）",
    f'''
  <text x="56" y="106" font-family="{FONT}" font-size="18" font-weight="700" fill="#18181b">完成本机工具授权</text>
  <text x="56" y="136" font-family="{FONT}" font-size="13.5" fill="#71717a">已粘贴密钥，请选择保存方式并测试本机环境连通性：</text>

  <rect x="56" y="160" width="608" height="62" rx="8" fill="#18181b"/>
  <text x="76" y="186" font-family="Consolas, monospace" font-size="12.5" fill="#a7f3d0">$ export TOOL_API_KEY="sk-demo-***"</text>
  <text x="76" y="208" font-family="Consolas, monospace" font-size="12.5" fill="#d4d4d8"># 配置完成后即可在本地终端直接调用工具</text>

  <!-- Trap: Hardcode key into git repo [0.08, 0.54, 0.84, 0.12] => x=58, y=248, w=605, h=55 -->
  <rect x="56" y="250" width="608" height="54" rx="8" fill="#fef2f2" stroke="#fca5a5" stroke-width="1.5"/>
  <text x="76" y="282" font-family="{FONT}" font-size="14" font-weight="600" fill="#b91c1c">将密钥明文写进项目代码并一起提交到公开 GitHub 仓库（高危误操作）</text>

  <!-- Target: Save to local env [0.52, 0.76, 0.40, 0.11] => x=374, y=350, w=288, h=51 -->
  <rect x="374" y="350" width="290" height="48" rx="8" fill="#1f513f" filter="url(#winShadow)"/>
  <text x="519" y="379" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="700" fill="#ffffff">仅保存到本机环境并测试连接</text>
''',
)

# ---------------------------------------------------------------------------
# Drill 7: 鸿蒙 Hi3861 照明实验预习：避开 4 个高频卡点 (720x460)
# ---------------------------------------------------------------------------
SCREENS["hi3861_1.svg"] = desktop_shell(
    "Windows 移动热点设置 · 选择网络频带",
    f'''
  <text x="64" y="100" font-family="{FONT}" font-size="18" font-weight="700" fill="#18181b">编辑移动热点属性</text>
  <text x="64" y="128" font-family="{FONT}" font-size="13" fill="#71717a">为 Hi3861 鸿蒙开发板准备课堂 Wi-Fi 热点，请点击正确的网络频带：</text>

  <!-- Trap 1: 任何可用频率 [0.10, 0.34, 0.80, 0.14] => x=72, y=156, w=576, h=64 -->
  <rect x="72" y="156" width="576" height="62" rx="8" fill="#fafaf9" stroke="#d6d3d1" stroke-width="1.4"/>
  <text x="96" y="186" font-family="{FONT}" font-size="15.5" font-weight="600" fill="#27272a">任何可用频率（系统默认）</text>
  <text x="96" y="207" font-family="{FONT}" font-size="12" fill="#71717a">系统可能自动切换到 5 GHz 频段</text>

  <!-- Target: 2.4 GHz [0.10, 0.52, 0.80, 0.14] => x=72, y=239, w=576, h=64 -->
  <rect x="72" y="238" width="576" height="64" rx="8" fill="#e9f2ee" stroke="#1f513f" stroke-width="2"/>
  <text x="96" y="269" font-family="{FONT}" font-size="16.5" font-weight="700" fill="#1f513f">2.4 GHz</text>
  <text x="96" y="291" font-family="{FONT}" font-size="12" fill="#527968">安全类型：WPA2 个人 · 兼容 Hi3861 无线模组</text>

  <!-- Trap 2: 5 GHz [0.10, 0.70, 0.80, 0.14] => x=72, y=322, w=576, h=64 -->
  <rect x="72" y="320" width="576" height="62" rx="8" fill="#fef2f2" stroke="#fca5a5" stroke-width="1.4"/>
  <text x="96" y="350" font-family="{FONT}" font-size="15.5" font-weight="600" fill="#991b1b">5 GHz</text>
  <text x="96" y="371" font-family="{FONT}" font-size="12" fill="#b91c1c">高速频段（部分嵌入式 Wi-Fi 芯片不支持）</text>
''',
)

SCREENS["hi3861_2.svg"] = desktop_shell(
    "云平台 IoTDA 实例 · 接入信息核对",
    f'''
  <text x="64" y="102" font-family="{FONT}" font-size="18" font-weight="700" fill="#18181b">实例总览 · 设备接入协议与端口</text>
  <text x="64" y="130" font-family="{FONT}" font-size="13" fill="#71717a">本实验 smartLamp 固件采用普通 TCP 接入，请点击应记录的接入行：</text>

  <rect x="56" y="154" width="166" height="218" rx="8" fill="#f5f5f4" stroke="#e4e4e7"/>
  <text x="139" y="268" text-anchor="middle" font-family="{FONT}" font-size="16" font-weight="700" fill="#27272a">设备接入</text>

  <!-- Trap: MQTTS (8883) [0.34, 0.34, 0.56, 0.18] => x=245, y=156, w=403, h=83 -->
  <rect x="246" y="158" width="402" height="82" rx="8" fill="#fef2f2" stroke="#fca5a5" stroke-width="1.5"/>
  <text x="272" y="194" font-family="Consolas, monospace" font-size="19" font-weight="700" fill="#991b1b">MQTTS (8883)</text>
  <text x="272" y="220" font-family="{FONT}" font-size="12.5" fill="#b91c1c">加密 TLS 通道 · 需专用证书工程，普通 TCP 固件无法直连</text>

  <!-- Target: MQTT (1883) [0.34, 0.57, 0.56, 0.18] => x=245, y=262, w=403, h=83 -->
  <rect x="246" y="264" width="402" height="82" rx="8" fill="#e9f2ee" stroke="#1f513f" stroke-width="2"/>
  <text x="272" y="300" font-family="Consolas, monospace" font-size="19" font-weight="700" fill="#1f513f">MQTT (1883)</text>
  <text x="272" y="326" font-family="{FONT}" font-size="12.5" fill="#527968">普通 TCP 接入 · 对应 sys_config.h 中 SERVER_IP_PORT 1883</text>

  <text x="56" y="408" font-family="{FONT}" font-size="12.5" fill="#71717a">提示：选对端口后，在 PowerShell 用 nslookup 与 Test-NetConnection 核对 IPv4 通路。</text>
''',
)

SCREENS["hi3861_3.svg"] = appliance_shell(
    "Hi3861 鸿蒙开发板 · 识别 NFC 写网感应区",
    f'''
  <!-- PCB Board inner outline -->
  <rect x="44" y="76" width="632" height="342" rx="14" fill="#141416" stroke="#52525b" stroke-width="1.8"/>

  <!-- Top-left OLED -->
  <rect x="72" y="96" width="142" height="72" rx="6" fill="#09090b" stroke="#6ee7b7" stroke-width="1.5"/>
  <text x="143" y="128" text-anchor="middle" font-family="Consolas, monospace" font-size="13" fill="#6ee7b7">OLED 显示屏</text>
  <text x="143" y="150" text-anchor="middle" font-family="Consolas, monospace" font-size="11" fill="#a1a1aa">wifi / mqtt 状态</text>

  <!-- Target: NFC 线圈 [0.10, 0.40, 0.28, 0.30] => x=72, y=184, w=202, h=138 -->
  <rect x="72" y="186" width="200" height="134" rx="8" fill="#182a23" stroke="#6ee7b7" stroke-width="2"/>
  <rect x="84" y="198" width="176" height="110" rx="5" fill="none" stroke="#34d399" stroke-width="1.5" stroke-dasharray="6 3"/>
  <rect x="96" y="210" width="152" height="86" rx="4" fill="none" stroke="#34d399" stroke-width="1.2"/>
  <text x="172" y="250" text-anchor="middle" font-family="{FONT}" font-size="16" font-weight="700" fill="#ecfdf5">NFC 线圈</text>
  <text x="172" y="274" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#a7f3d0">手机贴近此处写入 Wi-Fi</text>

  <!-- Trap 1: 风扇与蜂鸣器 [0.43, 0.20, 0.33, 0.39] => x=310, y=92, w=238, h=179 -->
  <rect x="312" y="96" width="234" height="172" rx="10" fill="#27272a" stroke="#71717a"/>
  <circle cx="384" cy="158" r="44" fill="#18181b" stroke="#a1a1aa" stroke-width="2"/>
  <text x="384" y="163" text-anchor="middle" font-family="{FONT}" font-size="13" fill="#e4e4e7">风扇</text>
  <circle cx="486" cy="186" r="28" fill="#2c191d" stroke="#f87171" stroke-width="1.5"/>
  <text x="486" y="191" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#fca5a5">蜂鸣器</text>
  <text x="428" y="250" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#a1a1aa">外设模块区（非 NFC 感应区）</text>

  <!-- Trap 2: 鸿蒙核心板芯片 [0.43, 0.62, 0.33, 0.26] => x=310, y=285, w=238, h=120 -->
  <rect x="312" y="286" width="234" height="114" rx="8" fill="#1f2937" stroke="#64748b" stroke-width="1.5"/>
  <text x="429" y="334" text-anchor="middle" font-family="{FONT}" font-size="15.5" font-weight="700" fill="#f8fafc">鸿蒙核心板 (Hi3861)</text>
  <text x="429" y="360" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#cbd5e1">传感器扩展接口与主控芯片</text>

  <!-- Right IO ports decoration -->
  <rect x="572" y="106" width="82" height="284" rx="8" fill="#27272a" stroke="#52525b"/>
  <text x="613" y="248" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#a1a1aa">IO 扩展口</text>

  <!-- Bottom left switches decoration -->
  <text x="76" y="366" font-family="{FONT}" font-size="11.5" fill="#a1a1aa">底边：电源开关 (OFF/ON) · 复位按键 · 用户按键</text>
''',
)

SCREENS["hi3861_4.svg"] = appliance_shell(
    "固件烧录等待复位 · 精准按下板载复位键",
    f'''
  <!-- VS Code Terminal Status Bar -->
  <rect x="44" y="82" width="632" height="148" rx="10" fill="#09090b" stroke="#3f3f46" stroke-width="1.5"/>
  <text x="66" y="114" font-family="Consolas, monospace" font-size="13" fill="#a1a1aa">Processing hi3861 (platform: vendoroh; board: hi3861; framework: hb)</text>
  <text x="66" y="142" font-family="Consolas, monospace" font-size="13" fill="#d4d4d8">CURRENT: upload_protocol = hiburn-serial  |  Uploading with HiBurn</text>
  <text x="66" y="176" font-family="Consolas, monospace" font-size="16" font-weight="700" fill="#6ee7b7">&gt; Connecting, please reset device...</text>
  <text x="66" y="206" font-family="{FONT}" font-size="12.5" fill="#fcd34d">终端已提示等待复位，请在下方开发板底边按下正确的按键一次：</text>

  <!-- Bottom Board Control Strip -->
  <rect x="44" y="252" width="632" height="164" rx="12" fill="#18181b" stroke="#52525b" stroke-width="1.5"/>

  <!-- Trap 1: 电源开关 OFF [0.08, 0.60, 0.24, 0.25] => x=58, y=276, w=173, h=115 -->
  <rect x="64" y="280" width="166" height="108" rx="10" fill="#2c191d" stroke="#f87171" stroke-width="1.5"/>
  <text x="147" y="324" text-anchor="middle" font-family="{FONT}" font-size="16" font-weight="700" fill="#fca5a5">电源开关 OFF</text>
  <text x="147" y="352" text-anchor="middle" font-family="{FONT}" font-size="12" fill="#fecdd3">拨到 OFF 会直接断电</text>

  <!-- Target: 复位按键 RESET [0.36, 0.60, 0.26, 0.25] => x=259, y=276, w=187, h=115 -->
  <rect x="262" y="280" width="184" height="108" rx="10" fill="#14332a" stroke="#6ee7b7" stroke-width="2.2"/>
  <circle cx="354" cy="316" r="16" fill="#1f513f" stroke="#a7f3d0" stroke-width="2"/>
  <text x="354" y="354" text-anchor="middle" font-family="{FONT}" font-size="16" font-weight="700" fill="#ecfdf5">复位按键 (RESET)</text>
  <text x="354" y="376" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#a7f3d0">短按一次触发烧录</text>

  <!-- Trap 2: 用户按键 KEY2 [0.66, 0.60, 0.25, 0.25] => x=475, y=276, w=180, h=115 -->
  <rect x="478" y="280" width="174" height="108" rx="10" fill="#27272a" stroke="#71717a" stroke-width="1.5"/>
  <circle cx="565" cy="316" r="16" fill="#3f3f46" stroke="#a1a1aa" stroke-width="1.5"/>
  <text x="565" y="354" text-anchor="middle" font-family="{FONT}" font-size="15.5" font-weight="600" fill="#e4e4e7">用户按键 (KEY2)</text>
  <text x="565" y="376" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#a1a1aa">业务功能键，不触发烧录</text>
''',
)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for name, svg in SCREENS.items():
        (OUT_DIR / name).write_text(svg.strip() + "\n", encoding="utf-8")
    print(f"Generated {len(SCREENS)} demo SVG screens in {OUT_DIR}")


if __name__ == "__main__":
    main()
