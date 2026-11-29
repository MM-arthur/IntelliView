# -*- coding: utf-8 -*-
"""chat_loop 鲁棒性：瞬时错误自动重试、持续失败回到输入、工具循环上限、
空工具结果不崩、流式输出与回退、上下文裁剪、对话记录落盘、CLI 选项。
"""

import asyncio
import io
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

cli = pytest.importorskip("cli")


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


class FakeResponse:
    def __init__(self, message):
        self.choices = [SimpleNamespace(message=message)]


class ScriptedCompletions:
    """按脚本依次返回响应或抛异常；记录调用次数与每次收到的 messages。"""

    def __init__(self, outcomes):
        self._outcomes = list(outcomes)
        self.calls = 0
        self.seen = []

    def create(self, **kwargs):
        assert kwargs.get("tools"), "tools must be passed to the LLM"
        self.calls += 1
        self.seen.append(kwargs["messages"])
        outcome = self._outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


class StreamingCompletions:
    """stream=True 时按脚本返回 chunk 迭代器；否则把结果包成普通 response。"""

    def __init__(self, scripts):
        self._scripts = list(scripts)
        self.calls = []

    def create(self, **kwargs):
        assert kwargs.get("tools"), "tools must be passed to the LLM"
        streaming = bool(kwargs.get("stream"))
        self.calls.append(streaming)
        outcome = self._scripts.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        if streaming:
            if isinstance(outcome, str):
                outcome = [text_chunk(outcome)]
            return iter(outcome)
        return FakeResponse(FakeMessage(outcome if isinstance(outcome, str) else ""))


def text_chunk(text):
    return SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=text, tool_calls=None))])


def tool_chunk(index, call_id=None, name=None, arguments=None):
    call = SimpleNamespace(
        index=index, id=call_id,
        function=SimpleNamespace(name=name, arguments=arguments),
    )
    return SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content=None, tool_calls=[call]))])


def empty_chunk():
    return SimpleNamespace(choices=[])


class _FailingIterator:
    """先吐出若干 chunk，再抛异常，模拟流式中途断开。"""

    def __init__(self, chunks, error):
        self._chunks = list(chunks)
        self._error = error

    def __iter__(self):
        return self

    def __next__(self):
        if self._chunks:
            return self._chunks.pop(0)
        raise self._error


class StreamRejected(Exception):
    """模拟端点对 stream=True 返回 400。"""

    status_code = 400


class BadRequest(Exception):
    status_code = 400


def make_client(outcomes):
    return SimpleNamespace(chat=SimpleNamespace(completions=ScriptedCompletions(outcomes)))


def run_loop(client, tmp_path, **overrides):
    out = io.StringIO()
    kwargs = dict(
        opening_message="你好",
        input_fn=lambda prompt: "quit",
        print_fn=lambda text: out.write(str(text) + "\n"),
        stream=False,
        save_transcript=False,
    )
    kwargs.update(overrides)
    messages = asyncio.run(
        cli.chat_loop(client, "fake-model", cli.LocalContext(tmp_path), **kwargs),
    )
    return messages, out.getvalue()


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch):
    monkeypatch.setattr(cli.time, "sleep", lambda _seconds: None)


def test_transient_error_is_retried(tmp_path):
    client = make_client([ConnectionError("boom"), FakeResponse(FakeMessage("ok"))])
    messages, output = run_loop(client, tmp_path)
    assert client.chat.completions.calls == 2
    assert messages[-1] == {"role": "assistant", "content": "ok"}
    assert "重试" in output


def test_persistent_failure_returns_to_prompt(tmp_path):
    client = make_client([ConnectionError("a"), ConnectionError("b"), ConnectionError("c")])
    prompts = []

    def input_fn(prompt):
        prompts.append(prompt)
        return "quit"

    messages, output = run_loop(client, tmp_path, input_fn=input_fn)
    assert client.chat.completions.calls == 3
    assert prompts == ["你: "], "失败后应回到输入提示，而不是直接退出整场面试"
    assert not any(m["role"] == "assistant" for m in messages)
    assert messages[-1]["role"] == "system", "未得到回复的用户输入应被撤回"
    assert "已撤回" in output


def test_tool_loop_is_capped(tmp_path):
    tool_call = FakeToolCall("call_x", "load_user_profile", "{}")
    client = make_client(
        [FakeResponse(FakeMessage(tool_calls=[tool_call]))] * (cli.MAX_TOOL_ROUNDS + 3)
        + [FakeResponse(FakeMessage("never reached"))],
    )
    prompts = []

    def input_fn(prompt):
        prompts.append(prompt)
        return "quit"

    messages, output = run_loop(client, tmp_path, input_fn=input_fn)
    assert client.chat.completions.calls == cli.MAX_TOOL_ROUNDS
    assert len(prompts) == 1
    assert str(cli.MAX_TOOL_ROUNDS) in output
    assert sum(1 for m in messages if m["role"] == "assistant") == cli.MAX_TOOL_ROUNDS


def test_empty_tool_result_does_not_crash(tmp_path, monkeypatch):
    async def empty_tool(*_args, **_kwargs):
        return ""

    monkeypatch.setattr(cli, "_call_engine", empty_tool)
    client = make_client(
        [
            FakeResponse(FakeMessage(tool_calls=[FakeToolCall("c1", "load_user_profile", "{}")])),
            FakeResponse(FakeMessage("done")),
        ],
    )
    messages, _ = run_loop(client, tmp_path)
    assert messages[-1]["content"] == "done"
    assert messages[3] == {"role": "tool", "tool_call_id": "c1", "content": ""}


def test_version_flag(capsys):
    with pytest.raises(SystemExit) as exc:
        cli.main(["--version"])
    assert exc.value.code == 0
    assert f"intelliview {cli.__version__}" in capsys.readouterr().out


def test_bare_help_shows_command_overview(capsys):
    """裸 --help 必须列出所有子命令，不能被默认派发成 `chat --help`。"""
    assert cli.main(["--help"]) == 0
    out = capsys.readouterr().out
    for command in ("interview", "drill", "profile", "history", "cards", "bank", "demo"):
        assert command in out
    assert "免 LLM 命令" in out


def test_client_error_is_not_retried(tmp_path):
    """401/400 这类客户端错误重试没有意义：只调一次就给出提示。"""
    client = make_client([BadRequest("Incorrect API key")])
    messages, output = run_loop(client, tmp_path)
    assert client.chat.completions.calls == 1
    assert "重试" not in output
    assert "请求失败" in output
    assert messages[-1]["role"] == "system"


# ---------------------------------------------------------------------------
# 流式输出
# ---------------------------------------------------------------------------


def test_streaming_text_is_emitted_incrementally(tmp_path):
    client = SimpleNamespace(
        chat=SimpleNamespace(completions=StreamingCompletions([[text_chunk("你好"), text_chunk("，世界")]])),
    )
    pieces = []
    out = io.StringIO()
    messages = asyncio.run(
        cli.chat_loop(
            client, "fake-model", cli.LocalContext(tmp_path),
            opening_message="hi", input_fn=lambda p: "quit",
            print_fn=lambda t: out.write(str(t) + "\n"),
            stream_fn=pieces.append, save_transcript=False,
        ),
    )
    assert client.chat.completions.calls == [True]
    assert pieces == ["IntelliView: ", "你好", "，世界"]
    assert messages[-1] == {"role": "assistant", "content": "你好，世界"}
    assert out.getvalue().endswith("\n"), "流式结束后要补换行"
    assert "IntelliView: " not in out.getvalue(), "流式模式下不应再整段打印一遍"


def test_streaming_tool_calls_are_assembled_across_chunks(tmp_path):
    scripts = [
        [
            tool_chunk(0, call_id="call_1", name="load_user_profile"),
            tool_chunk(0, arguments='{"limit"'),
            empty_chunk(),
            tool_chunk(0, arguments=': 3}'),
        ],
        "done",
    ]
    client = SimpleNamespace(chat=SimpleNamespace(completions=StreamingCompletions(scripts)))
    pieces = []
    messages, output = run_loop(
        client, tmp_path, stream=True, stream_fn=pieces.append,
    )
    assert client.chat.completions.calls == [True, True]
    assistant = messages[2]
    assert assistant["role"] == "assistant" and assistant["tool_calls"]
    call = assistant["tool_calls"][0]
    assert call["id"] == "call_1"
    assert call["function"]["name"] == "load_user_profile"
    assert call["function"]["arguments"] == '{"limit": 3}'
    assert messages[3]["role"] == "tool" and messages[3]["tool_call_id"] == "call_1"
    assert messages[-1]["content"] == "done"
    assert pieces == ["IntelliView: ", "done"], "工具调用阶段不流式输出参数"


def test_stream_interruption_after_partial_output_is_not_retried(tmp_path):
    """已经打出半句话再断开：不能自动重试（会重复输出），应撤回输入让用户重发。"""
    failing = _FailingIterator([text_chunk("这是半句话")], ConnectionError("reset"))
    client = SimpleNamespace(chat=SimpleNamespace(completions=StreamingCompletions([failing])))
    prompts = []
    messages, output = run_loop(
        client, tmp_path, stream=True, stream_fn=lambda _p: None,
        input_fn=lambda p: (prompts.append(p), "quit")[1],
    )
    assert client.chat.completions.calls == [True]
    assert prompts == ["你: "]
    assert "流式输出中断" in output
    assert not any(m["role"] == "assistant" for m in messages)


def test_stream_unsupported_falls_back_to_non_stream(tmp_path):
    client = SimpleNamespace(
        chat=SimpleNamespace(
            completions=StreamingCompletions([StreamRejected("stream is not supported"), "ok"]),
        ),
    )
    messages, output = run_loop(client, tmp_path, stream=True, stream_fn=lambda _p: None)
    assert client.chat.completions.calls == [True, False]
    assert "不支持流式" in output
    assert messages[-1] == {"role": "assistant", "content": "ok"}
    assert "IntelliView: ok" in output


# ---------------------------------------------------------------------------
# 上下文预算
# ---------------------------------------------------------------------------


def test_trim_messages_keeps_system_first_user_and_latest_turn():
    system = {"role": "system", "content": "S" * 50}
    first = {"role": "user", "content": "开场需求" + "x" * 400}
    turns = []
    for i in range(30):
        turns.append({"role": "user", "content": f"问题{i}" + "u" * 300})
        turns.append({"role": "assistant", "content": f"回答{i}" + "a" * 300})
    latest = {"role": "user", "content": "最新一句"}
    messages = [system, first, *turns, latest]

    same, dropped = cli._trim_messages(messages, 10**9)
    assert same is messages and dropped == 0

    trimmed, dropped = cli._trim_messages(messages, 2000)
    assert dropped > 0
    assert trimmed[0] is system
    assert trimmed[1] is first, "开场需求 / JD 必须固定保留"
    assert trimmed[2]["role"] == "system" and "已省略" in trimmed[2]["content"]
    assert trimmed[-1] is latest, "最新一轮永远保留"
    assert all(m["role"] != "tool" for m in trimmed[2:3]), "裁剪后不能以 tool 结果开头"
    roles = [m["role"] for m in trimmed[2:]]
    assert roles[0] == "system" and roles[1] in {"user", "assistant"}


def test_trim_messages_never_splits_tool_calls_from_results():
    system = {"role": "system", "content": "S"}
    first = {"role": "user", "content": "开场"}
    groups = []
    for i in range(20):
        groups.append({
            "role": "assistant", "content": "",
            "tool_calls": [{"id": f"c{i}", "type": "function",
                            "function": {"name": "load_user_profile", "arguments": "{}"}}],
        })
        groups.append({"role": "tool", "tool_call_id": f"c{i}", "content": "r" * 300})
    latest = {"role": "user", "content": "最新"}
    trimmed, dropped = cli._trim_messages([system, first, *groups, latest], 1500)
    assert dropped > 0
    for index, message in enumerate(trimmed):
        if message["role"] == "tool":
            previous = trimmed[index - 1]
            assert previous["role"] == "assistant" and previous.get("tool_calls"), (
                "tool 结果必须紧跟带 tool_calls 的 assistant"
            )
    assert trimmed[-1] is latest


def test_chat_loop_trims_what_is_sent_to_the_model(tmp_path):
    lines = iter([f"问题{i}" + "u" * 600 for i in range(6)] + ["quit"])
    # 开场消息「你好」+ 6 条输入 = 7 次请求
    answers = [FakeResponse(FakeMessage("答" + "a" * 600)) for _ in range(7)]
    client = make_client(answers)
    messages, output = run_loop(
        client, tmp_path, input_fn=lambda p: next(lines), max_context_tokens=1500,
    )
    assert len(client.chat.completions.seen) == 7
    last_sent = client.chat.completions.seen[-1]
    assert last_sent[0]["role"] == "system"
    assert last_sent[1]["content"] == "你好", "首条用户消息固定保留"
    assert any(m["role"] == "system" and "已省略" in m["content"] for m in last_sent)
    assert len(last_sent) < len(messages), "送给模型的历史应少于完整对话"
    assert "上下文过长" in output
    assert len(messages) == 1 + 7 * 2, "完整 messages 不受裁剪影响"


# ---------------------------------------------------------------------------
# 对话记录
# ---------------------------------------------------------------------------


def test_transcript_is_written_on_exit(tmp_path):
    client = make_client([FakeResponse(FakeMessage("第一句回复"))])
    messages, output = run_loop(
        client, tmp_path, save_transcript=True,
        session_meta={"command": "interview"},
    )
    files = sorted(Path(tmp_path, "transcripts").glob("chat-*"))
    assert len(files) == 2, files
    data = json.loads(Path(tmp_path, "transcripts", files[0].name).read_text(encoding="utf-8"))
    assert data["command"] == "interview"
    assert data["turns"] == 1 and data["tool_calls"] == 0
    assert data["messages"] == messages
    md = Path(tmp_path, "transcripts", files[1].name).read_text(encoding="utf-8")
    assert "**你**：你好" in md and "**IntelliView**：第一句回复" in md
    assert "对话记录" in output and files[1].name in output


def test_transcript_disabled(tmp_path):
    client = make_client([FakeResponse(FakeMessage("ok"))])
    run_loop(client, tmp_path, save_transcript=False)
    assert not Path(tmp_path, "transcripts").exists()


def test_transcript_tool_calls_rendered(tmp_path):
    client = make_client(
        [
            FakeResponse(FakeMessage(tool_calls=[FakeToolCall("c1", "load_user_profile", "{}")])),
            FakeResponse(FakeMessage("done")),
        ],
    )
    run_loop(client, tmp_path, save_transcript=True)
    md_file = next(Path(tmp_path, "transcripts").glob("*.md"))
    md = md_file.read_text(encoding="utf-8")
    assert "调用工具 `load_user_profile`" in md
    assert "↳" in md


# ---------------------------------------------------------------------------
# CLI 选项
# ---------------------------------------------------------------------------


def test_llm_options_are_parsed():
    args = cli.build_parser().parse_args(
        ["interview", "--no-stream", "--no-transcript", "--max-context-tokens", "8000"],
    )
    assert args.no_stream and args.no_transcript
    assert args.max_context_tokens == 8000


def test_max_context_tokens_env(tmp_path, monkeypatch):
    monkeypatch.setenv("INTELLIVIEW_MAX_CONTEXT_TOKENS", "not-a-number")
    assert cli._env_int("INTELLIVIEW_MAX_CONTEXT_TOKENS", 123) == 123
    monkeypatch.setenv("INTELLIVIEW_MAX_CONTEXT_TOKENS", "4096")
    assert cli._env_int("INTELLIVIEW_MAX_CONTEXT_TOKENS", 123) == 4096
