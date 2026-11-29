# -*- coding: utf-8 -*-
"""CLI 自检：python tests/test_cli.py

用 fake OpenAI client 离线验证 function-calling 循环：LLM 发起
create_error_card 工具调用 → 引擎落盘 → 结果回填 → 最终文本。
"""

import asyncio
import io
import json
import os
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import cli  # noqa: E402

try:  # pip 安装后的形态 / 仓库源码形态（与 cli.py 的双导入保持一致）
    from intelliview.intelliview_core import DIMENSIONS, LocalContext  # noqa: E402
except ImportError:
    from intelliview_core import DIMENSIONS, LocalContext  # noqa: E402


# ---- fake OpenAI SDK -------------------------------------------------------

class FakeFunction:
    def __init__(self, name, arguments):
        self.name = name
        self.arguments = arguments


class FakeToolCall:
    def __init__(self, call_id, name, arguments):
        self.id = call_id
        self.function = FakeFunction(name, arguments)


class FakeMessage:
    def __init__(self, content="", tool_calls=None):
        self.content = content
        self.tool_calls = tool_calls


class FakeChoice:
    def __init__(self, message):
        self.message = message


class FakeResponse:
    def __init__(self, message):
        self.choices = [FakeChoice(message)]


class FakeCompletions:
    def __init__(self, responses):
        self._responses = list(responses)

    def create(self, **kwargs):
        assert kwargs.get("tools"), "tools must be passed to the LLM"
        return self._responses.pop(0)


class FakeChat:
    def __init__(self, responses):
        self.completions = FakeCompletions(responses)


class FakeClient:
    def __init__(self, responses):
        self.chat = FakeChat(responses)


CARD_ARGS = json.dumps(
    {
        "question": "MySQL 什么情况下索引会失效？",
        "category": "数据库",
        "flaw": "只说了前缀匹配，漏了隐式类型转换",
        "my_answer": "like 前缀会失效",
        "model_answer": "前缀 like、隐式类型转换、函数包裹、最左前缀不满足等",
    },
    ensure_ascii=False,
)


def test_tool_roundtrip():
    with tempfile.TemporaryDirectory() as td:
        client = FakeClient(
            [
                FakeResponse(
                    FakeMessage(
                        tool_calls=[
                            FakeToolCall("call_1", "create_error_card", CARD_ARGS),
                        ],
                    )
                ),
                FakeResponse(FakeMessage("已入卡，明天到期，记得来特训。")),
            ]
        )
        ctx = LocalContext(td)
        out = io.StringIO()
        messages = asyncio.run(
            cli.chat_loop(
                client, "fake-model", ctx,
                opening_message="把这道题记入错题本",
                input_fn=lambda prompt: "quit",
                print_fn=lambda text: out.write(str(text) + "\n"),
                stream=False,
                save_transcript=False,
            ),
        )

        cards = json.loads(
            (Path(td) / "error_cards.json").read_text(encoding="utf-8"),
        )
        assert len(cards) == 1, cards
        assert cards[0]["question"].startswith("MySQL")
        assert cards[0]["status"] == "active"
        assert cards[0]["due_date"], "card must be scheduled"

        # 第二条消息（index 3）必须是回填给 LLM 的 tool 结果
        tool_msg = messages[3]
        assert tool_msg["role"] == "tool"
        assert tool_msg["tool_call_id"] == "call_1"
        assert "错题卡已创建" in tool_msg["content"]
        assert "已入卡" in out.getvalue()
        print("PASS  CLI: tool-call roundtrip（错题卡落盘 + 结果回填）")


def test_free_commands():
    with tempfile.TemporaryDirectory() as td:
        # 先通过引擎造一条数据（模拟一次已存档的面试）
        ctx = LocalContext(td)
        engine = cli.IntelliView()
        scores = {d: 6 for d in DIMENSIONS}
        saved = asyncio.run(
            engine.save_interview_session(
                ctx,
                {
                    "position": "后端开发工程师",
                    "questions": [
                        {
                            "question": "讲讲 Redis 持久化",
                            "category": "缓存",
                            "answer_summary": "提到 RDB/AOF",
                            "flaw": "混淆混合持久化",
                            "model_answer": "RDB + AOF + 混合持久化",
                            "rating": 5,
                        }
                    ],
                    "scores": scores,
                    "strengths": ["基础扎实"],
                    "weaknesses": ["Redis 持久化"],
                    "advice": "复习 Redis。",
                },
            )
        )
        assert not saved.is_error

        for argv, expect in [
            (["profile"], "累计 1 次面试"),
            (["history"], "共 1 次"),
            (["cards"], "错题本"),
        ]:
            out = io.StringIO()
            with redirect_stdout(out):
                rc = cli.main(["--data-dir", td] + argv)
            assert rc == 0, (argv, out.getvalue())
            assert expect in out.getvalue(), (argv, expect)
            print(f"PASS  CLI: {argv[0]}")

        # report：从历史档案渲染 HTML
        index = json.loads(
            (Path(td) / "sessions" / "index.json").read_text(encoding="utf-8"),
        )
        sid = index[0]["id"]
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.main(["--data-dir", td, "report", sid])
        assert rc == 0, out.getvalue()
        assert "报告卡已生成" in out.getvalue()
        html_files = list((Path(td) / "reports").glob("*.html"))
        assert html_files and "<svg" in html_files[0].read_text(encoding="utf-8")
        print("PASS  CLI: report（HTML 报告卡渲染）")


def test_default_dispatch():
    parser = cli.build_parser()
    args = parser.parse_args(["chat", "帮我练 Redis"])
    assert args.message == ["帮我练 Redis"]

    # 无命令 → chat：会走 LLM 分支，因缺 API Key 以码 2 退出
    with tempfile.TemporaryDirectory() as td:
        for key in ("INTELLIVIEW_API_KEY", "OPENAI_API_KEY"):
            os.environ.pop(key, None)
        try:
            cli.main(["--data-dir", td])
            raise AssertionError("expected SystemExit for missing API key")
        except SystemExit as exc:
            assert exc.code == 2

        # 带自由文本同样进入 chat
        try:
            cli.main(["--data-dir", td, "练一下 Redis"])
            raise AssertionError("expected SystemExit for missing API key")
        except SystemExit as exc:
            assert exc.code == 2
    print("PASS  CLI: 默认命令派发（无命令 / 自由文本 → chat）")


def test_question_packs():
    packs = cli._discover_packs(str(Path(tempfile.mkdtemp())))
    ids = {str(pack.get("id")) for pack in packs}
    assert {"backend-python", "frontend-react", "algorithm-fundamentals"} <= ids
    errors = []
    for pack in packs:
        errors.extend(cli.validate_pack(pack, str(pack.get("id"))))
    assert not errors, errors
    print(f"PASS  CLI: {len(packs)} 个题包 schema 全部合法")


def test_bank_and_demo():
    with tempfile.TemporaryDirectory() as td:
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.main(["--data-dir", td, "bank", "list"])
        assert rc == 0
        assert "backend-python" in out.getvalue()

        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.main(["--data-dir", td, "bank", "use", "backend-python"])
        assert rc == 0, out.getvalue()
        assert "题库已生成并激活" in out.getvalue()

        # 同一题包再 use 一次：复用原题库，不重复建档
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.main(["--data-dir", td, "bank", "use", "backend-python"])
        assert rc == 0, out.getvalue()
        assert "已存在，已重新激活" in out.getvalue()
        banks = json.loads(
            (Path(td) / "question_banks" / "index.json").read_text(encoding="utf-8"),
        )
        assert len(banks) == 1, banks

        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.main(["--data-dir", td, "demo"])
        assert rc == 0, out.getvalue()
        assert "演示数据已写入" in out.getvalue()
        index = json.loads(
            (Path(td) / "sessions" / "index.json").read_text(encoding="utf-8"),
        )
        assert len(index) == 3
        dates = [entry["created_at"][:10] for entry in index]
        assert dates == sorted(dates), dates
        assert len(set(dates)) == 3, dates
        cards = json.loads(
            (Path(td) / "error_cards.json").read_text(encoding="utf-8"),
        )
        assert cards and cards[0]["due_date"] <= __import__("datetime").date.today().isoformat()
        assert list((Path(td) / "reports").glob("*.html"))
        print("PASS  CLI: bank use 激活题库 + demo 演示数据落盘")


if __name__ == "__main__":
    test_tool_roundtrip()
    test_free_commands()
    test_default_dispatch()
    test_question_packs()
    test_bank_and_demo()
    print()
    print("CLI ALL PASSED")
