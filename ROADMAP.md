# Roadmap

> **Status (2026-12):** Maintenance mode. This roadmap records the original
> direction; it is not an active commitment. See
> [README_zh.md](README_zh.md) for the retrospective.

IntelliView is the interview training loop that remembers your mistakes:
mock interview → error cards → spaced re-drills → visual report card.

The roadmap is intentionally small. The project is local-first, solo-maintained,
and most useful when it stays simple. Priorities are ordered by impact on the
first successful session, not by novelty.

## Now — launch hardening (v0.9.x)

- [x] v0.9 CLI: streaming, transcript persistence, context budget, bank dedup
- [ ] Publish `intelliview` to PyPI; one-line install with `pip`, `pipx`, or `uvx`
- [ ] Publish `intelliview-mcp` entrypoint and a one-line MCP config
- [ ] Add `intelliview doctor`: check data directory, API key, endpoint, model,
      and optional extras without making a network call
- [ ] Provider presets for Moonshot, DeepSeek, Qwen, Ollama, and OpenAI
- [ ] Fix the remaining first-run paper cuts in the README quick start
- [ ] Community files: contributing guide, security policy, roadmap, architecture

## Next — make the loop visible (v0.10)

- [ ] **Local Web UI** (`intelliview ui`): due cards, review queue, radar chart,
      trend line, transcript browser, and question-pack browser. No accounts, no
      cloud; the server binds to localhost.
- [ ] **Résumé + JD → plan**: parse a local résumé PDF and a pasted JD, generate
      a targeted question set and a 7-day practice plan.
- [ ] **FSRS / SM-2 scheduling**: replace the fixed 1/3/7/14 ladder with a real
      memory model, desired-retention setting, migration from existing cards,
      and a due-date calendar.
- [ ] **Shareable report card**: export a PNG or print-friendly PDF from the
      self-contained HTML report.
- [ ] **Anki / Obsidian export**: error cards as `.apkg`, Markdown notes, CSV,
      and JSON.
- [ ] **English UI / report card**: `--lang en` with an English persona and
      report template.

## Later — ecosystem and proof (v1.0)

- [ ] **Voice mode**: 60-second spoken answers, local or remote STT, and the
      same scoring loop.
- [ ] **Scoring-consistency benchmark**: run the same answers through several
      models and publish a leaderboard for interview-score reliability.
- [ ] **Question-pack marketplace**: a validated community pack index with
      ratings, difficulty, and role tags.
- [ ] **More runtime adapters**: Telegram, Slack, WeChat, or a local web host.

## Non-goals

- Cloud accounts, team dashboards, or a hosted SaaS.
- Live interview assistance or cheating tooling.
- Hidden telemetry or growth dark patterns.
- A second proprietary scoring engine that cannot be inspected locally.

## How to influence the roadmap

Open an issue with the use case, the command you expected, and what "better"
would look like. For a bug, include your OS, Python version, and a minimal
reproduction. For a new runtime, show the host's storage/message API first —
the engine is already host-agnostic.
