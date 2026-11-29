# Contributing to IntelliView

Thanks for helping make interview practice actually stick. IntelliView is a
small, local-first project, so the best contributions are usually focused:
one question pack, one runtime adapter, one bug fix with a regression test.

## Ways to contribute

- **Question packs** — add a role pack under `questions/`. This is the easiest
  high-impact contribution and needs no Python changes.
- **Runtime adapters** — connect the same engine to another host (Telegram,
  Slack, WeChat, a web UI, …). The engine is host-agnostic by design.
- **Docs & examples** — clarify the README, add a recipe, or translate a
  question pack.
- **Bugs & edge cases** — open an issue with your OS, Python version, command,
  and a minimal reproduction. Regression tests are very welcome.
- **UX / report card** — the self-contained HTML report is intentionally
  dependency-free; improvements should stay offline and print-friendly.

## Dev setup

Python **3.10+** is required.

```bash
git clone https://github.com/MM-arthur/IntelliView.git
cd IntelliView
python -m venv .venv

# Windows PowerShell
. .venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

pip install -e ".[cli,mcp,dev]"
```

Run the checks before opening a PR:

```bash
pytest
ruff check cli.py mcp_server.py intelliview-plugin tests
python cli.py bank validate questions
```

On Windows, `intelliview demo` must keep working even when stdout is a GBK
pipe. If you touch CLI output or encoding, run the test suite in a Windows
shell or CI.

## Project map

```
intelliview-plugin/
├── intelliview_core.py            # host-agnostic engine + local storage
├── main.py                        # QwenPaw adapter (optional SDK)
└── skills/intelliview/SKILL.md    # interview modes + scoring anchors
mcp_server.py                      # MCP stdio adapter
cli.py                             # CLI adapter (chat / interview / drill / report)
questions/                         # open role packs (one JSON = one role)
tests/                             # engine, storage, CLI, MCP e2e
```

The engine never imports a host SDK. Adapters inject a duck-typed context
(`storage`, `media`, `logger`) and convert `EngineResult` into their host's
tool/message type. See [ARCHITECTURE.md](ARCHITECTURE.md) for the data model and
extension points.

## Adding a question pack

1. Copy `questions/backend-python.json` to `questions/<role-id>.json`.
2. Fill in `id`, `position`, `description`, `key_points`, and **8–12 questions**.
   Every question needs `question`, `category`, `difficulty`
   (`easy` / `medium` / `hard`), and a `follow_up` that probes a real boundary —
   not a recitation check.
3. Keep the pack original: do not copy LeetCode problems or leaked interview
   questions.
4. Validate locally:

   ```bash
   python cli.py bank validate questions/<role-id>.json
   ```

5. Open a PR and tick the checklist in
   [`questions/README.md`](questions/README.md).

## Code style

- Format with `ruff`; line length is 100.
- Add type hints for public functions and keep the engine free of SDK imports.
- Prefer small, pure helpers in `intelliview_core.py`; keep adapters thin.
- New behavior needs a test. Bug fixes should include a regression test that
  fails before the fix.
- Keep the CLI usable without an API key: `demo`, `profile`, `history`, `cards`,
  `bank`, and `report` must stay LLM-free.

## Pull requests

- Keep the change focused; one pack or one feature per PR is ideal.
- Fill in the PR template and link the relevant issue.
- Add a `CHANGELOG.md` entry under `Unreleased` for user-visible changes.
- Never commit API keys, `.env`, interview transcripts, or personal data.
- Make sure CI is green on Linux and Windows.

## Security and privacy

IntelliView is local-first and has no telemetry. Please read
[SECURITY.md](SECURITY.md) before working on anything that touches API keys,
file paths, untrusted JD/question-pack text, or HTML rendering.

## Good first issues

Looking for a starter task? Check the
[`good first issue` label](https://github.com/MM-arthur/IntelliView/labels/good%20first%20issue).
If nothing fits, open an issue describing what you want to work on.

## License

By contributing, you agree that your contributions will be licensed under the
[MIT License](LICENSE).
