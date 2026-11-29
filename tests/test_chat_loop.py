# -*- coding: utf-8 -*-
"""chat_loop 鲁棒性：瞬时错误自动重试、持续失败回到输入、工具循环上限、
空工具结果不崩、--version 可用。
"""

import asyncio
import io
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
    """按脚本依次返回响应或抛异常；记录调用次数。"""

    def __init__(self, outcomes):
        self._outcomes = list(outcomes)
        self.calls = 0

    def create(self, **kwargs):
        assert kwargs.get("tools"), "tools must be passed to the LLM"
        self.calls += 1
        outcome = self._outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


def make_client(outcomes):
    return SimpleNamespace(chat=SimpleNamespace(completions=ScriptedCompletions(outcomes)))


def run_loop(client, tmp_path, **overrides):
    out = io.StringIO()
    kwargs = dict(
        opening_message="你好",
        input_fn=lambda prompt: "quit",
        print_fn=lambda text: out.write(str(text) + "\n"),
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
