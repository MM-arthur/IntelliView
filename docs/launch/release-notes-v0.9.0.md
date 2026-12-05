# IntelliView v0.9.0 — the interview coach that remembers your mistakes

**TL;DR:** A local-first interview training loop: mock interview → failed questions become error cards → 1/3/7/14-day variant re-drills → a self-contained HTML report card. 13 open question packs, runs as an MCP server, a CLI, or a QwenPaw plugin.

## Highlights

- **Streaming CLI output** — replies stream token by token; falls back automatically when an endpoint does not support streaming (`--no-stream` to disable).
- **Transcript persistence** — the full conversation is saved to `<data-dir>/transcripts/chat-<id>.json` + `.md` when you quit; your interview answers never disappear with the terminal.
- **Context budget** — long conversations are trimmed in whole rounds (system + first user message always kept, tool calls never split); `--max-context-tokens` / `INTELLIVIEW_MAX_CONTEXT_TOKENS` to tune.
- **Question-bank dedup** — importing the same pack twice re-uses the original bank ID instead of creating duplicates.
- **Redesigned report card** — warm-paper editorial scorecard: oversized score, A/B/C/D grade stamp, line-art radar, dimension bars, strengths/weaknesses, progress curve, per-question transcript, coach's note. Self-contained HTML, responsive, print-friendly.
- **13 question packs** — Java / Go / Python / frontend / algorithms / ML / product / English behavioral, plus AI-engineering packs: agent systems, AI coding, agent evaluation, RAG / semantic layer.
- **3 runtimes** — MCP (Claude / Cursor / Codex), CLI, QwenPaw plugin. 100% local JSON; no server, no account.
- **MCP dependency pinned** to `mcp>=1.2,<2` — mcp 2.x renamed `FastMCP` and would break the server.

## Install

From source (PyPI publish in progress):

```bash
git clone https://github.com/MM-arthur/IntelliView.git
cd IntelliView
pip install ".[cli]"
intelliview demo        # 60-second preview, no API key
```

MCP:

```bash
pip install ".[mcp]"
```

```json
{
  "mcpServers": {
    "intelliview": {
      "command": "intelliview-mcp",
      "args": ["--data-dir", "C:/intelliview-data"]
    }
  }
}
```

## Links

- README: <https://github.com/MM-arthur/IntelliView>
- Changelog: <https://github.com/MM-arthur/IntelliView/blob/master/CHANGELOG.md>
- Question packs: <https://github.com/MM-arthur/IntelliView/tree/master/questions>
- Issues: <https://github.com/MM-arthur/IntelliView/issues>

---

## 中文

**一句话：** 本地优先的面试训练闭环：模拟面试 → 答错的题自动变错题卡 → 1/3/7/14 天变体重测 → 自包含 HTML 报告卡。13 个开源岗位题包，MCP / CLI / QwenPaw 插件三种运行方式。

### 本次更新

- CLI 流式输出，端点不支持时自动回退
- 对话记录持久化，退出时保存完整 transcript（JSON + Markdown）
- 上下文预算：超限时按轮次裁剪，不拆散工具调用
- 题库导入去重，重复导入不会产生重复题库
- 报告卡视觉重做：暖色纸张 + 成绩印章 + 线稿雷达 + 维度条 + 趋势线 + 逐题明细
- 13 个岗位题包，含 AI 工程方向（Agent 系统设计 / AI Coding / Agent 评测 / RAG 语义层）
- MCP 依赖锁定 `mcp>=1.2,<2`，避免 2.x 的 `FastMCP` 改名导致服务崩溃

### 安装

见上方 Install；PyPI 发布后可 `pip install intelliview`。
