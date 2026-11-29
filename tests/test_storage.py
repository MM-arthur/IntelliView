# -*- coding: utf-8 -*-
"""存储层与打包元数据自检：
原子写入 / 损坏 JSON 备份而非静默覆盖 / 版本号四处一致 / GBK 终端不崩。
"""

import asyncio
import io
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

try:
    from intelliview import intelliview_core as core
except ImportError:  # 仓库源码形态
    import intelliview_core as core


# ---------------------------------------------------------------------------
# 存储：原子写 + 损坏备份
# ---------------------------------------------------------------------------


def test_atomic_write_leaves_no_tmp_files(tmp_path):
    storage = core.LocalStorage(tmp_path)
    asyncio.run(storage.awrite_json("sessions/index.json", [{"id": "a"}]))
    asyncio.run(storage.awrite_bytes("profile.md", "# 画像".encode()))

    assert json.loads(
        (tmp_path / "sessions" / "index.json").read_text(encoding="utf-8"),
    ) == [{"id": "a"}]
    assert not list(tmp_path.rglob("*.tmp")), "写入完成后不应残留 .tmp 文件"


def test_corrupt_json_is_backed_up_instead_of_overwritten(tmp_path):
    target = tmp_path / "error_cards.json"
    target.write_text("{ this is not json", encoding="utf-8")
    storage = core.LocalStorage(tmp_path)

    assert asyncio.run(storage.aread_json("error_cards.json", [])) == []

    backups = list(tmp_path.glob("error_cards.json.corrupt-*"))
    assert len(backups) == 1, backups
    assert "not json" in backups[0].read_text(encoding="utf-8")
    assert not target.exists(), "损坏文件应被挪走，而不是留在原地等下一次写入覆盖"

    # 下一次写入从空数据开始，备份仍在，用户数据可事后找回
    asyncio.run(storage.awrite_json("error_cards.json", [{"id": "new"}]))
    assert len(list(tmp_path.glob("error_cards.json.corrupt-*"))) == 1
    assert json.loads(target.read_text(encoding="utf-8")) == [{"id": "new"}]


def test_engine_recovers_from_corrupt_cards(tmp_path):
    """引擎路径：损坏的错题本不会让 create_error_card 崩溃或吞掉备份。"""
    (tmp_path / "error_cards.json").write_text("[{broken", encoding="utf-8")
    ctx = core.LocalContext(tmp_path)
    result = asyncio.run(
        core.IntelliView().create_error_card(
            ctx, {"question": "讲讲 Redis 持久化", "category": "Redis"},
        ),
    )
    assert not result.is_error and "已创建" in result.text
    assert list(tmp_path.glob("error_cards.json.corrupt-*"))
    cards = json.loads((tmp_path / "error_cards.json").read_text(encoding="utf-8"))
    assert len(cards) == 1 and cards[0]["category"] == "Redis"


def test_bad_rating_does_not_break_card_merge():
    """LLM 偶尔会把 rating 传成字符串/脏值，不能让整次存档失败。"""
    cards, updates = core._merge_error_cards(
        [],
        {
            "id": "s1",
            "questions": [
                {"question": "Q1 题目", "rating": "abc"},
                {"question": "Q2 题目", "rating": "5"},
                {"question": "Q3 题目", "rating": None},
            ],
        },
    )
    assert [c["question"] for c in cards] == ["Q2 题目"]
    assert updates and updates[0][0] == "new"


def _session(position: str) -> dict:
    return {
        "position": position,
        "questions": [
            {"question": f"{position} 讲讲缓存穿透", "category": "缓存", "rating": 5},
        ],
        "scores": {dim: 6 for dim in core.DIMENSIONS},
        "advice": "再练",
    }


def test_engine_is_reusable_across_event_loops(tmp_path):
    """脚本里常见的 `asyncio.run(engine.save(...))` 多次调用：锁不能绑死在第一个 loop。"""
    engine = core.IntelliView()
    ctx = core.LocalContext(tmp_path)
    first = asyncio.run(engine.save_interview_session(ctx, _session("后端")))
    second = asyncio.run(engine.save_interview_session(ctx, _session("前端")))
    assert not first.is_error and not second.is_error
    index = json.loads((tmp_path / "sessions" / "index.json").read_text(encoding="utf-8"))
    assert len(index) == 2


def test_concurrent_saves_keep_every_session(tmp_path):
    """并发存档：index / profile / 错题本的读-改-写串行化，一个都不能丢。"""

    async def scenario():
        engine = core.IntelliView()
        ctx = core.LocalContext(tmp_path)
        await asyncio.gather(
            *(engine.save_interview_session(ctx, _session(f"岗位{i}")) for i in range(10)),
            *(engine.create_error_card(ctx, {"question": f"并发错题 {i}"}) for i in range(5)),
        )
        index = await ctx.storage.aread_json("sessions/index.json", [])
        cards = await ctx.storage.aread_json("error_cards.json", [])
        assert len(index) == 10
        assert len(cards) == 10 + 5  # 10 张自动入卡 + 5 张手工卡，题目互不相同

    asyncio.run(scenario())


# ---------------------------------------------------------------------------
# 版本一致性（防再次漂移）
# ---------------------------------------------------------------------------


def test_version_is_consistent_everywhere():
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    match = re.search(r'^version\s*=\s*"([^"]+)"', pyproject, re.MULTILINE)
    assert match, "pyproject.toml 缺少 [project] version"
    assert match.group(1) == core.__version__, (
        f"pyproject {match.group(1)} != engine {core.__version__}"
    )

    plugin = json.loads(
        (ROOT / "intelliview-plugin" / "plugin.json").read_text(encoding="utf-8"),
    )
    assert plugin["version"] == core.__version__

    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    assert f"## [{core.__version__}]" in changelog, "CHANGELOG 需要当前版本的条目"


def test_report_footer_uses_engine_version():
    record = {
        "id": "demo",
        "created_at": "2026-01-01 00:00:00",
        "position": "后端",
        "scores": {dim: 7 for dim in core.DIMENSIONS},
        "questions": [],
    }
    html = core._render_html(record, [])
    assert f"IntelliView v{core.__version__}" in html
    assert "QwenPaw 插件生成" not in html, "报告卡由 CLI/MCP 生成时不能标成 QwenPaw"


# ---------------------------------------------------------------------------
# Windows GBK 终端：emoji 输出不能崩
# ---------------------------------------------------------------------------


def _gbk_stream():
    raw = io.BytesIO()
    return raw, io.TextIOWrapper(raw, encoding="gbk", errors="strict")


def test_configure_streams_replaces_unencodable(monkeypatch):
    cli = pytest.importorskip("cli")
    raw, stream = _gbk_stream()
    monkeypatch.setattr(sys, "stdout", stream)
    monkeypatch.setattr(sys, "stderr", stream)
    monkeypatch.setattr(sys, "stdin", stream)

    cli._configure_streams()
    print("🧑‍💼 画像 ✅")
    stream.flush()

    text = raw.getvalue().decode("gbk")
    assert "画像" in text
    assert "?" in text, "不可编码的 emoji 应被替换为 ?"


def test_demo_command_survives_gbk_pipe(tmp_path, monkeypatch):
    """复现线上问题：中文 Windows 下 stdout 为 GBK 管道时 demo 命令崩溃。"""
    cli = pytest.importorskip("cli")
    raw, stream = _gbk_stream()
    monkeypatch.setattr(sys, "stdout", stream)
    monkeypatch.setattr(sys, "stderr", stream)

    rc = cli.main(["--data-dir", str(tmp_path), "demo"])
    stream.flush()

    assert rc == 0
    assert "演示数据已写入" in raw.getvalue().decode("gbk")
