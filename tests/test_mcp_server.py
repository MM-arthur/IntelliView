# -*- coding: utf-8 -*-
"""MCP server 端到端自检：python tests/test_mcp_server.py

以真实 stdio 子进程启动 mcp_server.py，走完整 MCP 握手 + 工具调用闭环。
"""

import asyncio
import json
import sys
import tempfile
from pathlib import Path

import pytest

pytest.importorskip("mcp", reason="mcp SDK 未安装，跳过 MCP 端到端测试")

from mcp import ClientSession, StdioServerParameters  # noqa: E402
from mcp.client.stdio import stdio_client  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

PAYLOAD = {
    "position": "后端开发工程师",
    "questions": [
        {
            "question": "介绍 Redis 的持久化机制",
            "category": "技术深度",
            "answer_summary": "说出 RDB 与 AOF，混淆了混合持久化",
            "flaw": "混淆了混合持久化",
            "model_answer": "RDB 快照 + AOF 日志 + 混合持久化，各自触发时机与取舍",
            "rating": 5,
        },
        {
            "question": "设计一个短链接服务",
            "category": "系统设计",
            "answer_summary": "给出哈希方案，讨论了冲突",
            "rating": 7,
        },
    ],
    "scores": {
        "技术深度": 6, "表达能力": 7, "逻辑结构": 6, "项目经验": 7, "岗位匹配": 6,
    },
    "strengths": ["系统设计思路清晰"],
    "weaknesses": ["Redis 持久化机制混淆"],
    "advice": "复习 Redis 持久化，两周后再来一轮。",
}


def text_of(result) -> str:
    return result.content[0].text


async def main():
    with tempfile.TemporaryDirectory() as td:
        params = StdioServerParameters(
            command=sys.executable,
            args=[str(ROOT / "mcp_server.py"), "--data-dir", td],
        )
        async with stdio_client(params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                tools = (await session.list_tools()).tools
                names = {t.name for t in tools}
                expected = {
                    "save_interview_session", "load_user_profile",
                    "generate_interview_report", "build_question_bank",
                    "list_interview_history", "render_report_card",
                    "create_error_card", "drill_weaknesses",
                    "update_error_card",
                }
                assert expected <= names, expected - names
                print(f"PASS  MCP: initialize + {len(tools)} tools listed")

                saved = await session.call_tool(
                    "save_interview_session", PAYLOAD,
                )
                md = text_of(saved)
                assert "面试已存档" in md and "错题卡" in md
                print("PASS  MCP: save_interview_session（含错题卡生成）")

                profile = text_of(await session.call_tool("load_user_profile", {}))
                assert "累计 1 次面试" in profile and "错题本" in profile
                print("PASS  MCP: load_user_profile（画像 + 错题本）")

                drill = text_of(await session.call_tool("drill_weaknesses", {}))
                assert "当前没有到期错题" in drill  # 明天才到期
                print("PASS  MCP: drill_weaknesses（无到期卡路径）")

                index = json.loads(
                    (Path(td) / "sessions" / "index.json").read_text(
                        encoding="utf-8",
                    ),
                )
                sid = index[0]["id"]
                card = json.loads(
                    (Path(td) / "error_cards.json").read_text(encoding="utf-8"),
                )[0]
                # 人为改成昨天到期，测出题
                from datetime import datetime, timedelta

                raw = json.loads(
                    (Path(td) / "error_cards.json").read_text(encoding="utf-8"),
                )
                raw[0]["due_date"] = (
                    datetime.now() + timedelta(days=-1)
                ).strftime("%Y-%m-%d")
                (Path(td) / "error_cards.json").write_text(
                    json.dumps(raw, ensure_ascii=False), encoding="utf-8",
                )
                drill2 = text_of(await session.call_tool("drill_weaknesses", {}))
                assert card["id"] in drill2 and "60 秒限时" in drill2
                print("PASS  MCP: drill_weaknesses（到期出题 + 规则）")

                updated = text_of(
                    await session.call_tool(
                        "update_error_card",
                        {"card_id": card["id"], "passed": True, "rating": 8},
                    ),
                )
                assert "连续 1/3" in updated
                print("PASS  MCP: update_error_card（间隔升级）")

                report = text_of(
                    await session.call_tool(
                        "render_report_card", {"session_id": sid},
                    ),
                )
                assert "报告卡已生成" in report
                html = list((Path(td) / "reports").glob("*.html"))[0]
                content = html.read_text(encoding="utf-8")
                assert "<svg" in content and "雷达" in content
                print(f"PASS  MCP: render_report_card（{html.name}）")

                history = text_of(
                    await session.call_tool("list_interview_history", {}),
                )
                assert "共 1 次" in history
                print("PASS  MCP: list_interview_history")
    print("")
    print("MCP E2E ALL PASSED")


async def test_mcp_e2e():
    """pytest 入口：真实 stdio 子进程完成握手 + 9 个工具闭环。"""
    await main()


if __name__ == "__main__":
    asyncio.run(main())
