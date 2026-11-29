# Security Policy

IntelliView is a local-first tool: interview archives, error cards, transcripts,
and API keys stay on the user's machine. There is no telemetry, no account
system, and no cloud service. This document covers what that means in practice
and how to report a problem.

## Supported versions

Security fixes are applied to the latest `master` and the latest tagged release.
Older versions may not receive backports.

## Report a vulnerability

Please use GitHub private vulnerability reporting:

**https://github.com/MM-arthur/IntelliView/security/advisories/new**

Do not open a public issue for a vulnerability that could expose API keys,
interview data, or allow arbitrary file writes. Include the affected version,
the command or MCP tool involved, a minimal reproduction, and the impact.

We will acknowledge reports on a best-effort basis, usually within 7–14 days.
There is no bug bounty program.

## Threat model

### What IntelliView handles

- **API keys** — read from `INTELLIVIEW_API_KEY`, `OPENAI_API_KEY`, `--api-key`,
  or a local `.env` if you use one. Never commit them.
- **Interview data** — session archives, transcripts, profiles, and error cards
  are written under the data directory (`~/.intelliview` by default).
- **Untrusted text** — job descriptions, résumé content, custom question packs,
  and model output can all contain prompt-injection or HTML payloads.
- **Local files** — report cards and transcripts are written to the data
  directory. The `--data-dir` / `INTELLIVIEW_HOME` value is user-controlled.

### What IntelliView does not do

- No telemetry, analytics, or crash reporting.
- No automatic uploads of interview data.
- No account, cloud sync, or remote execution.
- No live interview assistance or cheating features. IntelliView is a practice
  tool, not a real-time interview copilot.

## Safe-use guidance

- Keep `.env` out of version control. The repository `.gitignore` already
  excludes it.
- Use a dedicated data directory when testing (`--data-dir <temp-dir>`), and do
  not commit the contents.
- Review custom question packs before importing them; they are untrusted input
  to the model.
- If your model provider is remote, your prompts and answers are sent to that
  provider. Use a local OpenAI-compatible endpoint (for example Ollama) when
  working with sensitive material.
- Report cards are self-contained HTML and escape model/user text. If you change
  the renderer, add an HTML-injection regression test.

## Scope for reports

In scope:

- Arbitrary file write/read through `--data-dir`, question pack IDs, or report
  paths.
- API key leakage through logs, transcripts, error messages, or generated HTML.
- Prompt injection that causes the agent to exfiltrate local files or call
  tools outside the user's intent.
- HTML/JS injection in the report card.
- Supply-chain issues in packaged dependencies or release workflows.

Out of scope:

- A user intentionally pointing `--data-dir` at a directory they do not control.
- Model providers retaining data according to their own policies.
- Social-engineering attacks that do not involve an IntelliView defect.
