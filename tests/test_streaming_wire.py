# -*- coding: utf-8 -*-
"""用真实的 openai SDK 对着本地 OpenAI-compatible 假服务器验证流式链路：
SSE chunk 的真实形状（ChatCompletionChunk / ChoiceDeltaToolCall）、
工具调用参数跨 chunk 拼接、端点拒绝 stream=True 时自动回退。
"""

import asyncio
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

openai = pytest.importorskip("openai", reason="openai SDK 未安装，跳过真实 SDK 流式链路测试")
cli = pytest.importorskip("cli")


def _chunk(delta: dict, finish=None, call_id="chatcmpl-1") -> str:
    return "data: " + json.dumps(
        {
            "id": call_id,
            "object": "chat.completion.chunk",
            "created": 1700000000,
            "model": "fake",
            "choices": [{"index": 0, "delta": delta, "finish_reason": finish}],
        },
        ensure_ascii=False,
    ) + "\n\n"


class _Handler(BaseHTTPRequestHandler):
    scenario = "text"
    reject_stream = False

    def log_message(self, *_args):  # 静音
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        assert self.path == "/v1/chat/completions"
        if self.reject_stream and body.get("stream"):
            payload = json.dumps(
                {"error": {"message": "stream is not supported", "type": "invalid_request_error", "code": 400}},
            ).encode("utf-8")
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        if not body.get("stream"):
            payload = json.dumps(
                {
                    "id": "chatcmpl-1",
                    "object": "chat.completion",
                    "created": 1700000000,
                    "model": "fake",
                    "choices": [
                        {
                            "index": 0,
                            "message": {"role": "assistant", "content": "非流式回复"},
                            "finish_reason": "stop",
                        }
                    ],
                },
                ensure_ascii=False,
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        has_tool_result = any(m.get("role") == "tool" for m in body["messages"])
        if self.scenario == "tool" and not has_tool_result:
            events = [
                _chunk({"role": "assistant", "tool_calls": [
                    {"index": 0, "id": "call_1", "type": "function",
                     "function": {"name": "load_user_profile", "arguments": ""}},
                ]}),
                _chunk({"tool_calls": [
                    {"index": 0, "function": {"arguments": '{"lim'}},
                ]}),
                _chunk({"tool_calls": [
                    {"index": 0, "function": {"arguments": 'it": 2}'}},
                ]}, finish="tool_calls"),
            ]
        else:
            events = [
                _chunk({"role": "assistant", "content": "你好"}),
                _chunk({"content": "，世界"}),
                _chunk({}, finish="stop"),
            ]
        payload = ("".join(events) + "data: [DONE]\n\n").encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


@pytest.fixture
def fake_openai_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}/v1"
    finally:
        server.shutdown()
        server.server_close()


def _run(base_url, tmp_path, **overrides):
    client = openai.OpenAI(api_key="test-key", base_url=base_url, max_retries=0)
    out, pieces = [], []
    kwargs = dict(
        opening_message="hi",
        input_fn=lambda prompt: "quit",
        print_fn=out.append,
        stream_fn=pieces.append,
        save_transcript=False,
    )
    kwargs.update(overrides)
    messages = asyncio.run(cli.chat_loop(client, "fake", cli.LocalContext(tmp_path), **kwargs))
    return messages, out, pieces


def test_real_sdk_streams_text(fake_openai_server, tmp_path):
    _Handler.scenario, _Handler.reject_stream = "text", False
    messages, out, pieces = _run(fake_openai_server, tmp_path)
    assert pieces == ["IntelliView: ", "你好", "，世界"]
    assert messages[-1] == {"role": "assistant", "content": "你好，世界"}
    assert out[-1] == "", "流式结束后补换行"


def test_real_sdk_streams_tool_calls_then_text(fake_openai_server, tmp_path):
    _Handler.scenario, _Handler.reject_stream = "tool", False
    messages, _out, pieces = _run(fake_openai_server, tmp_path)
    assistant = messages[2]
    assert assistant["tool_calls"][0]["function"] == {
        "name": "load_user_profile", "arguments": '{"limit": 2}',
    }
    assert messages[3]["role"] == "tool"
    assert "用户面试画像" in messages[3]["content"], "真实引擎处理了工具调用"
    assert messages[-1]["content"] == "你好，世界"
    assert pieces == ["IntelliView: ", "你好", "，世界"], "只有最终文本被流式输出"


def test_real_sdk_falls_back_when_stream_rejected(fake_openai_server, tmp_path):
    _Handler.scenario, _Handler.reject_stream = "text", True
    messages, out, pieces = _run(fake_openai_server, tmp_path)
    assert any("不支持流式" in line for line in out)
    assert "IntelliView: 非流式回复" in out
    assert pieces == [], "回退后不应再走流式出口"
    assert messages[-1] == {"role": "assistant", "content": "非流式回复"}


def test_real_sdk_non_stream_mode(fake_openai_server, tmp_path):
    _Handler.scenario, _Handler.reject_stream = "text", False
    messages, out, pieces = _run(fake_openai_server, tmp_path, stream=False)
    assert "IntelliView: 非流式回复" in out
    assert pieces == []
    assert messages[-1]["content"] == "非流式回复"
