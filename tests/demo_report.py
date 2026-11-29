# -*- coding: utf-8 -*-
"""生成演示用 HTML 报告卡到 .screenshots/demo-report.html"""

import asyncio
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "intelliview-plugin"))
sys.path.insert(0, str(ROOT / "tests"))

from main import Plugin  # noqa: E402
from test_plugin import FakeContext, session_payload  # noqa: E402


async def main():
    out = Path(__file__).resolve().parents[1] / ".screenshots"
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        plugin = Plugin()
        ctx = FakeContext(td)
        for shift in (-2, -1, 0):
            payload = session_payload(shift=shift)
            saved = await plugin.save_interview_session(ctx, payload)
        sid = saved.metadata["session_id"]
        await plugin.render_report_card(ctx, {"session_id": sid})
        html_path = Path(td) / "reports" / f"{sid}.html"
        (out / "demo-report.html").write_text(
            html_path.read_text(encoding="utf-8"), encoding="utf-8",
        )
        print(f"demo written: {out / 'demo-report.html'}")


if __name__ == "__main__":
    asyncio.run(main())
