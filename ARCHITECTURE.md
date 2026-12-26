# Architecture

IntelliView is one host-agnostic engine with thin runtime adapters. The engine
owns the data model, the error-card scheduler, and the report renderer. The
adapters only translate host storage/logging/media into the context the engine
expects.

```text
┌──────────────┐   ┌──────────────┐   ┌──────────────────┐
│ QwenPaw      │   │ MCP client   │   │ Terminal         │
│ plugin       │   │ Claude/Cursor│   │ CLI              │
│ main.py      │   │ mcp_server.py│   │ cli.py           │
└──────┬───────┘   └──────┬───────┘   └────────┬─────────┘
       │                  │                    │
       └──────────────────┼────────────────────┘
                          ▼
                ┌───────────────────┐
                │ IntelliView engine │
                │ intelliview_core.py│
                └─────────┬─────────┘
                          │
          ┌───────────────┼────────────────┐
          ▼               ▼                ▼
    ┌──────────┐    ┌───────────┐   ┌────────────┐
    │ storage   │    │ media     │   │ logger     │
    │ JSON/bytes│    │ HTML/PNG  │   │ diagnostics│
    └──────────┘    └───────────┘   └────────────┘
```

## The engine boundary

`intelliview-plugin/intelliview_core.py` imports no host SDK. It exposes:

- `IntelliView` — the nine tool implementations.
- `EngineResult` — text, error flag, metadata, optional attachment.
- `LocalStorage` / `LocalMedia` / `LocalContext` — the file-based runtime used
  by the CLI and MCP server.
- `TOOL_DEFINITIONS` — the single JSON-schema source shared by every adapter.

Adapters must provide a duck-typed context:

```python
context.storage.aread_json(name, default=...)   # async
context.storage.awrite_json(name, value)        # async
context.storage.aread_bytes(name)               # async
context.storage.awrite_bytes(name, data)        # async
context.media.awrite(name, data, mime_type=...) # async, optional
context.logger.info(message)
context.logger.error(message)
```

This is why QwenPaw can use its own `PluginStorage` while the CLI and MCP use
`LocalStorage` on a local directory.

## Data model

All state lives under the data directory (`~/.intelliview` by default; override
with `--data-dir` or `INTELLIVIEW_HOME`).

```text
~/.intelliview/
├── sessions/
│   ├── index.json                 # one summary per interview
│   └── <session-id>.json/.md      # full record + readable archive
├── profile.json/.md               # rolling dimension averages, weaknesses, trend
├── error_cards.json               # active/mastered cards + due dates
├── question_banks/
│   ├── index.json
│   └── <bank-id>.json             # JD-generated or imported role packs
├── reports/<session-id>.html      # self-contained report card
├── transcripts/<chat-id>.json/.md # CLI conversation archive
└── question_packs/                # user-supplied packs (no PR needed)
```

The index is the source of truth for history; the profile is derived from it
and from each saved session. Writes are atomic (`tmp` + `os.replace`), and a
corrupt JSON file is moved aside as `*.corrupt-<timestamp>` before the engine
starts from empty data.

## Training loop

1. `save_interview_session` stores the session, updates the index/profile, and
   feeds every question rated `<= 6` into `_merge_error_cards`.
2. A new card is due the next day. An existing card with the same normalized
   question is reset: `pass_streak = 0`, `interval_days = 1`, `status = active`.
3. `drill_weaknesses` returns due cards and the 60-second / variant-question
   rules; it does not reveal the model answer before the user answers.
4. `update_error_card` applies the result:
   - pass → advance the interval ladder (`1, 3, 7, 14, 30, 60` days); three
     consecutive passes mark the card `mastered`.
   - fail → reset to tomorrow and increment `fail_count`.
5. `render_report_card` builds a single HTML file with inline SVG radar and
   trend charts. There are no external fonts, scripts, or network requests.

The current ladder is deliberately simple. The roadmap replaces it with FSRS or
SM-2 while keeping the on-disk card shape migratable.

## Report card

The report is rendered by `_render_html` from a session record plus the history
index. Every user/model string is HTML-escaped before insertion. The card is a
warm-paper editorial scorecard and fully self-contained; keeping it portable is a
feature, because users can archive or share it without a server.

## Runtime adapters

| Adapter | Entry point | Notes |
|---|---|---|
| CLI | `cli.py` (`intelliview`) | OpenAI-compatible function calling; optional streaming; transcript archive |
| MCP | `mcp_server.py` (`intelliview-mcp`) | stdio; exposes the nine engine tools |
| QwenPaw | `intelliview-plugin/main.py` | plugin tools, skill, prompt, and a pre-dispatch profile hook |

To add a host:

1. Implement the storage/media/logger context (or adapt the host's API).
2. Map each `TOOL_DEFINITIONS` entry to a host tool.
3. Call the matching `IntelliView` method with `context, arguments`.
4. Convert `EngineResult` into the host's tool result.
5. Keep the host SDK import inside the adapter, never in the engine.

## Design principles

- **Local-first** — no account, no telemetry, no required cloud service.
- **Zero-SDK engine** — the core can be tested without OpenAI, MCP, or QwenPaw.
- **One schema source** — `TOOL_DEFINITIONS` drives every adapter.
- **Graceful degradation** — `demo`, `profile`, `history`, `cards`, `bank`, and
  `report` work without an API key.
- **Explicit failure** — storage errors return `EngineResult(is_error=True)`
  instead of crashing the host.

## Security notes

JD text, résumés, custom question packs, and model output are untrusted. The
engine escapes HTML in the report card, but adapters should still treat tool
arguments as data, not instructions. API keys are read from the environment or
CLI flags and are never written to session files. See [SECURITY.md](SECURITY.md).

## Decision history

The project evolved from a LangGraph monolith to a multi-agent system, then to
a QwenPaw plugin, and finally to the engine + adapter shape. The full history and
the reasoning behind each move are in the
[CHANGELOG appendix](CHANGELOG.md#附录--架构演化史). New architectural decisions
should be recorded there or in `docs/adr/` once the project has more than one
maintainer.
