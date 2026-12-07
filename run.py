# -*- coding: utf-8 -*-
"""Start SkillBridge.

Source mode:  python run.py
Frozen mode: double-click SkillBridge.exe; a browser opens automatically.
"""

import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    # Windowed builds have no console; keep a small log next to the exe.
    log_path = Path(sys.executable).with_name("SkillBridge.log")
    sys.stdout = open(log_path, "a", encoding="utf-8", buffering=1)
    sys.stderr = sys.stdout

from skillbridge.app import main  # noqa: E402

if __name__ == "__main__":
    main()
