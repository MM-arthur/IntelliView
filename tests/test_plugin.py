# -*- coding: utf-8 -*-
"""IntelliView 插件自检脚本：python tests/test_plugin.py（或直接 pytest）

在临时目录上构造真实 PluginStorage/MediaStore，端到端验证
6 个工具、PRE_DISPATCH 画像钩子与全部 JSON Schema。
需要 QwenPaw SDK（pip install qwenpaw）；未安装时整文件跳过。
"""

import asyncio
import json
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import pytest

pytest.importorskip("qwenpaw", reason="QwenPaw SDK 未安装，跳过插件适配器测试")
jsonschema = pytest.importorskip("jsonschema", reason="jsonschema 未安装")

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "intelliview-plugin"))

from main import Plugin  # noqa: E402
from qwenpaw.plugins.storage import MediaStore, PluginStorage  # noqa: E402
from qwenpaw.plugins.tools import ToolSpec  # noqa: E402

from intelliview_core import DIMENSIONS, IntelliView  # noqa: E402


class FakeLogger:
    def info(self, *args, **kwargs):
        pass

    def warning(self, *args, **kwargs):
        pass

    def error(self, *args, **kwargs):
        pass


class FakeContext:
    def __init__(self, root: str):
        self.storage = PluginStorage(Path(root), lambda: None)
        self.media = MediaStore(self.storage, "http://127.0.0.1:8088/media")
        self.logger = FakeLogger()


def text_of(result) -> str:
    return result.text


def session_payload(position="后端开发工程师", shift=0):
    base = [7, 8, 6, 7, 6]
    return {
        "position": position,
        "company": "字节跳动",
        "interview_type": "mock",
        "questions": [
            {
                "question": "介绍 Redis 的持久化机制",
                "category": "技术深度",
                "answer_summary": "说出 RDB 与 AOF，混淆了混合持久化",
                "flaw": "混淆了混合持久化",
                "model_answer": "RDB 快照 + AOF 日志 + 4.0 混合持久化，各自触发时机与取舍",
                "rating": 5,
                "follow_ups": ["AOF 重写期间写入怎么办？"],
            },
            {
                "question": "设计一个短链接服务",
                "category": "系统设计",
                "answer_summary": "给出哈希 + 基表方案，讨论了冲突",
                "rating": 7,
            },
        ],
        "scores": {dim: min(10, base[i] + shift) for i, dim in enumerate(DIMENSIONS)},
        "strengths": ["系统设计思路清晰"],
        "weaknesses": ["Redis 持久化机制混淆", "缓存穿透应对不完整"],
        "advice": "复习 Redis 持久化与缓存异常场景，两周后再来一轮。",
    }


async def test_register_schemas():
    specs = Plugin()._tool_specs()
    names = [spec.name for spec in specs]
    assert names == [
        "save_interview_session",
        "load_user_profile",
        "generate_interview_report",
        "build_question_bank",
        "list_interview_history",
        "render_report_card",
        "create_error_card",
        "drill_weaknesses",
        "update_error_card",
    ], names
    for spec in specs:
        assert isinstance(spec, ToolSpec)
        jsonschema.Draft202012Validator.check_schema(spec.input_schema)

    class Stub:
        def register_skills(self, spec):
            self.skill = spec

        def register_prompt(self, spec):
            self.prompt = spec

        def register_hook(self, spec):
            self.hook = spec

        def register_tool(self, spec):
            return spec

    stub = Stub()
    Plugin().register(stub)
    assert stub.hook.phase.value == "pre_dispatch"
    print("PASS  register: 9 tools, hook=pre_dispatch, all schemas valid")


async def test_save_and_profile():
    with tempfile.TemporaryDirectory() as td:
        engine = IntelliView()
        ctx = FakeContext(td)
        result = await engine.save_interview_session(ctx, session_payload())
        assert not result.is_error, text_of(result)
        md = text_of(result)
        assert "面试已存档" in md and "（无历史）" in md
        sid = result.metadata["session_id"]
        root = Path(td)
        assert (root / "sessions" / f"{sid}.json").exists()
        assert (root / "sessions" / f"{sid}.md").exists()
        assert (root / "sessions" / "index.json").exists()
        assert (root / "profile.json").exists()
        profile = json.loads((root / "profile.json").read_text(encoding="utf-8"))
        assert profile["interview_count"] == 1
        assert profile["latest_session_id"] == sid
        assert "Redis 持久化机制混淆" in profile["weakness_frequency"]
        result2 = await engine.save_interview_session(ctx, session_payload(shift=1))
        assert "↑" in text_of(result2)
        profile2 = json.loads((root / "profile.json").read_text(encoding="utf-8"))
        assert profile2["interview_count"] == 2
        assert len(profile2["trend"]) == 2
        print(f"PASS  save_interview_session: {sid} + 第二次对比箭头")


async def test_load_profile():
    with tempfile.TemporaryDirectory() as td:
        engine = IntelliView()
        ctx = FakeContext(td)
        empty = await engine.load_user_profile(ctx, {})
        assert "暂无面试档案" in text_of(empty)
        await engine.save_interview_session(ctx, session_payload())
        loaded = text_of(await engine.load_user_profile(ctx, {}))
        assert "累计 1 次面试" in loaded
        assert "高频弱点" in loaded
        assert "最弱维度" in loaded
        print("PASS  load_user_profile: 空档案引导 + 画像内容")


async def test_generate_report():
    with tempfile.TemporaryDirectory() as td:
        engine = IntelliView()
        ctx = FakeContext(td)
        report = text_of(
            await engine.generate_interview_report(
                ctx,
                {
                    "position": "后端开发工程师",
                    "scores": {d: 6 for d in DIMENSIONS},
                    "advice": "继续刷题",
                },
            ),
        )
        assert "（暂无历史）" in report
        await engine.save_interview_session(ctx, session_payload())
        report2 = text_of(
            await engine.generate_interview_report(
                ctx,
                {
                    "position": "后端开发工程师",
                    "scores": {d: 9 for d in DIMENSIONS},
                    "advice": "不错",
                    "weaknesses": ["仍需巩固 Redis"],
                },
            ),
        )
        assert "vs 历史均分" in report2 and "↑" in report2
        print("PASS  generate_interview_report: 历史对比表格")


async def test_question_bank():
    with tempfile.TemporaryDirectory() as td:
        engine = IntelliView()
        ctx = FakeContext(td)
        questions = [
            {
                "question": f"Q{i}：讲解 MySQL 索引结构",
                "category": "数据库",
                "difficulty": "medium",
                "follow_up": "为什么用 B+ 树不用跳表？",
            }
            for i in range(3)
        ]
        result = await engine.build_question_bank(
            ctx,
            {
                "position": "后端开发工程师",
                "jd_text": "负责高并发服务端开发…",
                "key_points": ["MySQL", "Redis", "高并发"],
                "questions": questions,
            },
        )
        md = text_of(result)
        assert "题库已生成并激活" in md and "考点" in md
        root = Path(td)
        banks = json.loads(
            (root / "question_banks" / "index.json").read_text(encoding="utf-8"),
        )
        assert banks[0]["question_count"] == 3
        profile = json.loads((root / "profile.json").read_text(encoding="utf-8"))
        bank_id = banks[0]["id"]
        assert profile["active_question_bank"] == bank_id
        loaded = text_of(await engine.load_user_profile(ctx, {}))
        assert "当前激活题库" in loaded

        # 同一岗位 + 同一题目再建一次：复用原题库 ID，index 不增长
        again = text_of(await engine.build_question_bank(ctx, {
            "position": "后端开发工程师", "jd_text": "换了 JD 文案也没关系",
            "key_points": ["MySQL"], "questions": questions,
        }))
        assert "已存在，已重新激活" in again and bank_id in again
        banks_again = json.loads(
            (root / "question_banks" / "index.json").read_text(encoding="utf-8"),
        )
        assert len(banks_again) == 1 and banks_again[0]["id"] == bank_id

        # 题目变了 → 视为新题库
        changed = list(questions) + [{
            "question": "Q4：讲解 MVCC", "category": "数据库", "difficulty": "hard",
        }]
        third = text_of(await engine.build_question_bank(ctx, {
            "position": "后端开发工程师", "questions": changed,
        }))
        assert "题库已生成并激活" in third
        banks_third = json.loads(
            (root / "question_banks" / "index.json").read_text(encoding="utf-8"),
        )
        assert len(banks_third) == 2
        print(f"PASS  build_question_bank: {bank_id} 已激活并出现在画像")


async def test_history():
    with tempfile.TemporaryDirectory() as td:
        engine = IntelliView()
        ctx = FakeContext(td)
        await engine.save_interview_session(ctx, session_payload())
        await engine.save_interview_session(ctx, session_payload(shift=1))
        history = text_of(await engine.list_interview_history(ctx, {}))
        assert "共 2 次" in history and "均分曲线" in history
        filtered = text_of(
            await engine.list_interview_history(ctx, {"position": "算法"}),
        )
        assert "暂无面试档案" in filtered
        print("PASS  list_interview_history: 表格 + 曲线 + 过滤")


async def test_render_report_card():
    with tempfile.TemporaryDirectory() as td:
        engine = IntelliView()
        ctx = FakeContext(td)
        saved = await engine.save_interview_session(ctx, session_payload())
        sid = saved.metadata["session_id"]
        rendered = await engine.render_report_card(ctx, {"session_id": sid})
        assert not rendered.is_error, text_of(rendered)
        assert rendered.attachment is not None
        assert rendered.attachment.mime_type == "text/html"
        html_files = list((Path(td) / "reports").glob("*.html"))
        assert len(html_files) == 1
        content = html_files[0].read_text(encoding="utf-8")
        assert "<svg" in content and "polygon" in content
        assert "能力雷达" in content and "历史进步曲线" in content
        again = await engine.render_report_card(ctx, {"session_id": sid})
        assert not again.is_error
        bad = await engine.render_report_card(ctx, {})
        assert bad.is_error
        print(f"PASS  render_report_card: {html_files[0].name} + 附件 + 参数校验")


async def test_profile_hook():
    with tempfile.TemporaryDirectory() as td:
        engine = IntelliView()
        ctx = FakeContext(td)
        none_result = await engine.inject_profile(ctx)
        assert not none_result
        await engine.save_interview_session(ctx, session_payload())
        injected = await engine.inject_profile(ctx)
        assert injected
        content = injected[0]
        assert "用户画像" in content and "最弱维度" in content
        assert "save_interview_session" in content
        print("PASS  inject_profile: 无档案不注入 / 有档案注入画像")


async def test_error_cards_auto():
    with tempfile.TemporaryDirectory() as td:
        engine = IntelliView()
        ctx = FakeContext(td)
        saved = await engine.save_interview_session(ctx, session_payload())
        md = text_of(saved)
        assert "错题卡" in md and "明日首次复习" in md
        cards = json.loads(
            (Path(td) / "error_cards.json").read_text(encoding="utf-8"),
        )
        # payload 中 Q1 rating=5（≤6 入卡），Q2 rating=7（不入）
        assert len(cards) == 1, cards
        card = cards[0]
        assert "Redis" in card["question"]
        assert card["flaw"] == "混淆了混合持久化"
        assert card["model_answer"].startswith("RDB 快照")
        assert card["status"] == "active"
        assert card["fail_count"] == 1
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        assert card["due_date"] == tomorrow
        # 再存一次同题 → 去重重置
        await engine.save_interview_session(ctx, session_payload())
        cards2 = json.loads(
            (Path(td) / "error_cards.json").read_text(encoding="utf-8"),
        )
        assert len(cards2) == 1
        assert cards2[0]["fail_count"] == 2
        assert "到期重置" in text_of(
            await engine.save_interview_session(ctx, session_payload()),
        )
        print(f"PASS  auto error cards: {card['id']} 生成/去重/评分≤6 过滤")


async def test_drill_and_update():
    with tempfile.TemporaryDirectory() as td:
        engine = IntelliView()
        ctx = FakeContext(td)
        # 手动建卡（不依赖面试存档）
        created = text_of(
            await engine.create_error_card(
                ctx,
                {
                    "question": "MySQL 索引失效场景",
                    "category": "数据库",
                    "flaw": "只答出前 2 种",
                    "model_answer": "至少 6 种：函数计算/隐式转换/前导通配/或条件/类型不匹配/统计过期",
                },
            ),
        )
        assert "错题卡已创建" in created
        cards = json.loads(
            (Path(td) / "error_cards.json").read_text(encoding="utf-8"),
        )
        card_id = cards[0]["id"]
        # 明天到期，今天抽不到
        empty = text_of(await engine.drill_weaknesses(ctx, {}))
        assert "当前没有到期错题" in empty and "数据库" not in empty
        # 人为改成昨天到期
        cards[0]["due_date"] = (
            datetime.now() + timedelta(days=-1)
        ).strftime("%Y-%m-%d")
        (Path(td) / "error_cards.json").write_text(
            json.dumps(cards, ensure_ascii=False), encoding="utf-8",
        )
        drill = text_of(await engine.drill_weaknesses(ctx, {}))
        assert "错题特训" in drill and card_id in drill
        assert "换角度出题" in drill and "60 秒限时" in drill
        assert "已逾期 1 天" in drill
        # 第一次通过 → 3 天后复习
        updated = text_of(
            await engine.update_error_card(
                ctx, {"card_id": card_id, "passed": True, "rating": 8},
            ),
        )
        assert "连续 1/3" in updated and "3 天后" in updated
        cards = json.loads(
            (Path(td) / "error_cards.json").read_text(encoding="utf-8"),
        )
        assert cards[0]["interval_days"] == 3
        # 第二次通过 → 7 天后
        await engine.update_error_card(ctx, {"card_id": card_id, "passed": True})
        cards = json.loads(
            (Path(td) / "error_cards.json").read_text(encoding="utf-8"),
        )
        assert cards[0]["interval_days"] == 7 and cards[0]["pass_streak"] == 2
        # 第三次通过 → 掌握
        mastered = text_of(
            await engine.update_error_card(
                ctx, {"card_id": card_id, "passed": True},
            ),
        )
        assert "已掌握" in mastered
        cards = json.loads(
            (Path(td) / "error_cards.json").read_text(encoding="utf-8"),
        )
        assert cards[0]["status"] == "mastered"
        # 未通过路径：重置为 1 天
        await engine.update_error_card(
            ctx, {"card_id": card_id, "passed": False},
        )
        cards = json.loads(
            (Path(td) / "error_cards.json").read_text(encoding="utf-8"),
        )
        assert cards[0]["interval_days"] == 1 and cards[0]["pass_streak"] == 0
        missing = await engine.update_error_card(
            ctx, {"card_id": "card-nope", "passed": True},
        )
        assert missing.is_error
        print("PASS  drill & update: 间隔 1→3→7→掌握 → 失败重置 + 参数校验")


async def test_cards_in_profile_and_hook():
    with tempfile.TemporaryDirectory() as td:
        engine = IntelliView()
        ctx = FakeContext(td)
        # 只有错题卡、没有画像：钩子仍应提醒（闹钟独立于画像）
        await engine.create_error_card(
            ctx,
            {
                "question": "Redis 持久化机制",
                "category": "技术深度",
                "flaw": "混淆 RDB/AOF 触发时机",
            },
        )
        cards = json.loads(
            (Path(td) / "error_cards.json").read_text(encoding="utf-8"),
        )
        cards[0]["due_date"] = (
            datetime.now() + timedelta(days=-2)
        ).strftime("%Y-%m-%d")
        (Path(td) / "error_cards.json").write_text(
            json.dumps(cards, ensure_ascii=False), encoding="utf-8",
        )
        injected = await engine.inject_profile(ctx)
        assert injected
        content = injected[0]
        assert "错题提醒" in content and "错题重测" in content
        # load_user_profile 显示错题本统计（无画像时也显示）
        loaded = text_of(await engine.load_user_profile(ctx, {}))
        assert "错题本" in loaded and "1 张今日到期" in loaded
        print("PASS  错题闹钟: 钩子独立提醒 + 画像含错题本统计")


async def main():
    await test_register_schemas()
    await test_save_and_profile()
    await test_load_profile()
    await test_generate_report()
    await test_question_bank()
    await test_history()
    await test_render_report_card()
    await test_profile_hook()
    await test_error_cards_auto()
    await test_drill_and_update()
    await test_cards_in_profile_and_hook()
    print("")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    asyncio.run(main())
