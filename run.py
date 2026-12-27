# -*- coding: utf-8 -*-
"""Start SkillBridge.

Source mode:  python run.py
Frozen mode: double-click SkillBridge.exe; a console window shows the address
             while the system browser opens automatically.
"""

import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    # Show startup info in the visible console AND keep a log next to the exe.
    log_path = Path(sys.executable).with_name("SkillBridge.log")
    _log = open(log_path, "a", encoding="utf-8", buffering=1)

    class _Tee:
        def __init__(self, console, log):
            self.console = console
            self.log = log

        def write(self, text):
            for stream in (self.console, self.log):
                try:
                    stream.write(text)
                    stream.flush()
                except Exception:
                    pass

        def flush(self):
            for stream in (self.console, self.log):
                try:
                    stream.flush()
                except Exception:
                    pass

    if hasattr(sys.__stdout__, "reconfigure"):
        try:
            sys.__stdout__.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    sys.stdout = _Tee(sys.__stdout__, _log)
    sys.stderr = _Tee(sys.__stderr__, _log)

from skillbridge.app import main  # noqa: E402

if __name__ == "__main__":
    main()
