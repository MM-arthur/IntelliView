# -*- coding: utf-8 -*-
"""pytest 公共配置：保证仓库源码形态下也能直接 import 引擎。"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for path in (ROOT, ROOT / "intelliview-plugin"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
