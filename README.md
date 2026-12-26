# IntelliView — The Interview Coach That Remembers Your Mistakes

> **Why this project stopped**
>
> I don't think this project needs continued feature work.
>
> - **Business**: interview assistants, personal assistants, and even full-simulation
>   interview products are already crowded. The differentiation window is closing.
> - **Interview format**: whether the old programmer interview format survives is
>   uncertain. Betting a product on one interview format is a long-term risk.
> - **Technology**: the project already went through LangChain / LangGraph, building
>   my own agent, using mature open-source agents, and finally skills / plugins.
>   It has verified what it set out to verify.
>
> So this README is a retrospective, not a growth pitch: business thinking, technical
> evolution, and how one human + several personal agents used git as a virtual team.
> Product usage and introduction are at the end.
>
> **Status:** v0.9.0, maintenance mode. The code is runnable and documented; there is
> no active feature work.

[中文](./README_zh.md) · [Changelog](./CHANGELOG.md) · [MIT License](./LICENSE)

[![CI](https://github.com/MM-arthur/IntelliView/actions/workflows/ci.yml/badge.svg)](https://github.com/MM-arthur/IntelliView/actions/workflows/ci.yml)
[![Question packs](https://img.shields.io/badge/question%20packs-13-green)](questions/README.md)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow)](LICENSE)

![IntelliView CLI demo](docs/assets/demo-en.gif)

Order of this document: why it stopped → business thinking → technical evolution →
the virtual team (including GitHub issue collaboration) → project usage.

---

## 1. Why it stopped

The project reached v0.9.0 and then stopped. That is not a failure; it is the end of
one exploration phase.

- **The market is crowded.** Interview assistants, personal assistants, and full
  simulation products are already common; the differentiation window is narrowing.
- **The interview format is changing.** Whether the old programmer interview format
  survives is uncertain. Betting a product on one format is a long-term risk.
- **The product shape is developer-first.** CLI / MCP is a high barrier for job
  seekers; the people who need it most are not necessarily on GitHub.
- **Distribution is not a code problem.** Code quality, tests, and a beautiful report
  card do not automatically bring users. Content, channels, and install friction are
  a separate problem.
- **The project's role.** It has already served its purpose as a personal work /
  open-source case study: it validated the "error-card loop" product hypothesis and
  produced a reusable architecture and agent-collaboration playbook. More features
  have low marginal value.

So it is kept as a **completed, runnable, readable work**, not as a growth project.

---

## 2. Business thinking

### 2.1 The pain

- **AI mock interviews forget.** The chat is useful, but close the window and the
  mistakes, the next practice focus, and the reasoning are gone.
- **Leetcode and interviews are disconnected.** You can grind hundreds of problems
  and still freeze when the interviewer changes the scenario or the numbers.
- **No pressure simulation.** You can think slowly at home; the interview gives you
  60 seconds.
- **No data.** After 30 practice sessions you still don't know whether your weakness
  is cache consistency or project storytelling.

So IntelliView was never "a better chat interviewer". It was "a training system that
remembers your mistakes".

### 2.2 The core bet: conversation produces data, data produces assets

> **Conversation produces data, data produces assets, assets drive personalization.**

A chat-only interview is a one-time consumption. Persist every session, turn low
scores into error cards, aggregate sessions into a profile, and the next conversation
can start from "what you got wrong last time". That is the structural difference from
a generic chat wrapper.

### 2.3 Product shape: core engine + thin adapters + generated artifacts

> **Core engine (pure logic) + thin adapters (QwenPaw / MCP / CLI) + generated
> artifacts (HTML report card).**

- Reasoning loop, memory, channels, sandbox, scheduling: the host / agent framework
  should provide these; don't rewrite them.
- Domain logic (error cards, spaced repetition, variant questions, scoring anchors,
  report layout): this is what must be written.
- The UI is the chat window; rich output is a generated artifact. A new runtime only
  needs a few hundred lines of adapter.

That is also why the project went from a 300+ file full-stack shape (including
frontend, dependencies, and build artifacts) down to one engine + three thin adapters.

### 2.4 If I did it again

- **Build the loop first, not the stack.** Of the 300+ files, the valuable parts were
  the error cards, spaced repetition, and report card; those survived into v3/v4.
- **Validate distribution before adding features.** If I restarted, I would publish
  content, ship PyPI, and find 10 real users at v0.3, not v0.9.
- **Narrow niche first, 13 packs later.** One excellent role pack spreads better than
  13 shallow ones.
- **Web UI / one-line install earlier.** CLI / MCP is for developers; job seekers need
  a browser.
- **Agent collaboration needs contracts.** Issues / OpenSpec / task tables matter more
  than letting agents freestyle.

---

## 3. Technical evolution

Every version answered the same question:

> **To build the interview training loop, which code must we write ourselves?**

### 3.0 Timeline

| Stage | Time | Shape | Key tech | Result / lesson |
|---|---|---|---|---|
| Exploration | 2025.03–2025.09 | LangChain / LangGraph experiments | output parser, prompt, RAG, ReAct | Learn how agents run |
| v1 | 2026.01–2026.06 | LangGraph monolith + FastAPI + Vue3 | 11 nodes, AG-UI, SqliteSaver, FAISS, multimodal | 74/74 tests, but 300+ files of glue |
| v2 | 2026.06 | Multi-agent orchestration | Planner / Worker / Reporter, Send API, 14 tools | Richer output, more complexity |
| v3 | 2026.11 | QwenPaw plugin fork | Skill + Hooks + Tools | Delete the self-built runtime, 3 files left |
| v4 | 2026.11–2026.12 | One engine + three adapters + data flywheel | zero-SDK engine, MCP, CLI, local JSON | 13 packs, 56 tests, v0.9.0 |

### 3.1 Exploration (2025.03–2025.09)

It started as a LangChain experiment: output parser, prompt, LLM, chain; then a
LangGraph agent; then RAG; then a ReAct agent. No product shape yet — just learning:

- how to organize an agent reasoning loop;
- how to plug in RAG;
- how to make tool calls stable;
- how to isolate session state.

Those experiments became the v1 foundation and planted the "write everything
yourself" seed.

### 3.2 v1: LangGraph monolith — write everything

```text
FastAPI backend + Vue3 frontend + LangGraph 11-node graph + AG-UI WebSocket
SqliteSaver session persistence + FAISS private knowledge base + Tavily search
Funasr/Whisper speech + PaddleOCR + YOLOv8n behavior analysis
```

`AgentSingleton` compiled the graph once at startup; `SessionManager` assigned a
per-`session_id` SqliteSaver; the frontend received events over AG-UI WebSocket.
It was feature-complete and passed 74/74 tests.

But every layer was glue:

- orchestration, sessions, multimodal, protocol, frontend — all self-maintained;
- a Windows torch `shm.dll` crash took two days to debug — unrelated to interview
  training;
- less than 10% of the 300+ files was actual domain logic.

**Lesson: feature-complete ≠ valuable.** The largest code volume is often not the
largest user value.

### 3.3 v2: multi-agent orchestration — trading complexity for extensibility, failed

v2 added a second graph on top of v1:

```text
user request → Planner splits 1-5 sub-tasks
   → Send API fans out Worker 1..N (parallel)
       → ReAct + 14 tools (reusing v1 nodes)
   → Reporter aggregates a Markdown report
```

| Building block | Role |
|---|---|
| Plan-and-Execute | Planner splits 1-5 sub-tasks once |
| Send API | Fan out N Worker subgraphs in parallel |
| Subgraph | Worker logic is one node from the main graph's view |
| ReAct (conditional edges) | observe → act → observe loop |
| Pydantic State | Type-safe state + business methods |
| AG-UI protocol | Standardized frontend/backend events |

Output was richer, but complexity went up. The uncomfortable realization:

> **Orchestration is not value.** Users don't want "N agents in parallel"; they want
> "the question I got wrong last time, not wrong again".

### 3.4 v3: QwenPaw plugin fork — delete the self-built runtime

v3 was a clean cut: delete the entire LangGraph / FastAPI / Vue / torch stack and
rewrite as a host-agent plugin, leaving 3 files:

```text
intelliview-plugin/
├── plugin.json                 # manifest
├── main.py                     # register skills / persona / tools
└── skills/intelliview/SKILL.md # interview modes and scoring anchors
```

The host provides the reasoning loop, three-layer memory, channels, sandbox, and
scheduling. The plugin contributes only the domain delta:

| Plugin contribution | What it is |
|---|---|
| Skill | 8 interview modes: question / follow-up / scoring strategy |
| Hooks | Profile injection + due-card nagging |
| Tools | 9 domain tools (archive / profile / report / error cards / bank) |

**v1 → v3 disposition:**

| v1 capability | Disposition |
|---|---|
| LangGraph 11-node orchestration | ❌ Deleted — host reasoning loop replaces it |
| FastAPI + WebSocket + Vue3 | ❌ Deleted — chat window is the UI |
| SqliteSaver session persistence | ❌ Deleted — host memory replaces it |
| FAISS personal RAG | ❌ Deleted (deferred) — structured profile solves personalization more precisely |
| Whisper / PaddleOCR / YOLOv8 | ❌ Deleted (deferred) — wait for host tooling |
| Tavily search | ❌ Deleted — host provides it |
| Mock interview / review / career planning | ✅ **Kept** — this is the domain logic |

The interesting finding: **what survived was exactly the part "others can't write,
only this domain needs".**

### 3.5 v4: one engine + three thin adapters + data flywheel

Then the engine was extracted from the host plugin into a pure-logic core, wrapped in
three thin adapters:

```text
            ┌─ QwenPaw adapter (skills + hooks + tools)
intelliview_core.py ─┼─ MCP adapter (Claude / Cursor / Codex)
(zero SDK deps)      └─ CLI adapter (pip install, terminal)
        │
        ├→ ~/.intelliview (sessions / profile / cards / banks / reports)
        └→ Generated artifact: self-contained HTML report card
```

The real product value is the v0.2 data foundation and the v0.3 error-card loop:

1. Every interview is persisted (JSON + Markdown).
2. Questions rated ≤6 become error cards (failure point + model answer).
3. 1 → 3 → 7 → 14-day spaced re-drills, with **variant questions** (new scenario /
   new numbers / inverted framing), 60-second limit.
4. Three passes in a row = mastered; a fail resets to tomorrow.
5. Session end → archive + profile + **HTML report card** (radar + dimension bars +
   trend line).

One sentence for the four evolutions:

> **Conversation produces data, data produces assets, assets drive personalization.**

And the product-shape bet for the agent era:

> **Core engine (pure logic) + thin adapters (MCP / CLI / plugin) + generated
> artifacts (HTML report card).**

### 3.6 Ledger

| Stage | Time | Shape | Files | Maintenance surface | One-liner |
|---|---|---|---|---|---|
| v1 | 2026.01–06 | LangGraph monolith + FastAPI + Vue | 300+ | full-stack, self-managed | Everything exists, everything breaks |
| v2 | 2026.06 | Multi-agent (Planner / Workers / Reporter) | 300+ ↑ | more complex | Orchestration ≠ value |
| v3 | 2026.11 | QwenPaw plugin | 3 | only domain logic | Cut to what only you can write |
| v4 | 2026.11–12 | Engine + three adapters + data flywheel | core 7 | one engine, thin adapters | Conversation → data → personalization |

### 3.7 Reusable technical conclusions

- **Pure-logic core.** `intelliview_core.py` has zero SDK dependencies and can be
  tested without OpenAI / MCP / QwenPaw.
- **Thin adapters.** QwenPaw / MCP / CLI only translate protocols and inject context;
  a new runtime doesn't touch the engine.
- **One schema.** `TOOL_DEFINITIONS` is the single source of truth for all 9 tools.
- **Generated artifacts.** The report card is a self-contained HTML file; no server,
  no external fonts/scripts; archive, print, or share it.
- **Local JSON + atomic writes.** No account, no telemetry, no required cloud service;
  corrupt JSON is backed up before starting from empty data.
- **Don't mistake orchestration for the product.** Orchestration is a means; user
  value is the data and re-drills in the loop.

---

## 4. The virtual team: one human + several personal agents

This project was not written by one person alone. It was a **virtual team organized
through git**:

- **Arthur** (human owner): product direction, requirements, keys, review/merge,
  final decisions.
- **Claude Code**: early v1 core.
- **Nova (OpenClaw)**: persistence, intent routing, Docker, MCP tool system, v2
  production wiring.
- **Vega (Hermes Agent / Nous Research)**: multi-agent v2, Send API, 14 tools,
  OpenSpec.
- **MiniMax / GLM**: model/agent contributions at different stages.

### 4.1 Team

| Member | Identity | Joined | Main contributions | Model / runtime |
|---|---|---|---|---|
| **Arthur** (MM-arthur) | Human owner | — | Product direction, requirements, keys, review/merge, final decisions | — |
| **Claude Code** | Agent | early | v1 core: 11-node graph, RAG, voice/OCR/YOLO, AG-UI, UI | Moonshot / Funasr / PaddleOCR / FAISS |
| **Nova** (OpenClaw) | Agent | 2026.04 | SqliteSaver persistence, intent routing, UI, Docker, MCP tools, Skill loading, v2 production wiring | Moonshot |
| **Vega** (Hermes Agent) | Agent | 2026.06 | Multi-agent v2 (Planner/Worker/Reporter, Send API, 14 tools), RAG wrapper, OpenSpec, architecture survey | Moonshot |
| **MiniMax-M3 / GLM** | Model / Agent | early / 2026.11 | Eval/generation model; v3 plugin, v0.4 engine extraction + MCP | — |

### 4.2 Git as the coordination layer

Git history is the team's shared memory:

- **Commit prefixes**: `[Nova]` / `[Vega]` mark who did what and which workflow.
- **Co-Authored-By**: every agent commit carries a collaborator trailer.
- **Separate author identities**: `nova@openclaw.ai`, `vega@hermes.nousresearch.com`;
  agent contributions are visible in `git shortlog`.
- **README badges + milestones**: each agent's joining date and contribution are
  documented, not hidden.
- **Issues as contracts**: background, goal, acceptance criteria, owner, related
  people — agents implement against the issue.
- **OpenSpec as design doc**: proposal / spec / design / tasks; `openspec validate`
  checks SHALL/MUST keywords.
- **Task table + decision points**: Vega's research notes list "3 options, which one
  I recommend, which points need Nova + Arthur to decide".
- **Disjoint write scopes + one integrator**: agents write separate modules; Arthur
  owns product judgment and final merge.
- **Push is human-approved**: a local commit is not a push. Issue #3 explicitly says
  "Per project COLLAB_SOP, push requires Arthur's explicit approval".
- **Internal material stays out**: Vega's research notes were first written in
  `docs/research`, then removed from the public repo in commit `2ce5e6b` once
  confirmed as internal.

### 4.3 Issue-driven collaboration: #1 / #3 / #4

There was no traditional PR review. GitHub issues were the contracts between agents.
The real collaboration issues are #1, #3, #4; #5–#9 are Dependabot and not part of
this virtual-team story.

| Issue | Goal | Owner | Outcome |
|---|---|---|---|
| **#1** | Incremental FAISS index update for RAG | Nova | Vega implemented `add_document()` + write buffer; the commit deliberately did **not** write `Closes #1`, leaving closure to Nova / Arthur |
| **#3** | Add Vega to README contributors | Arthur / Vega | Both READMEs updated; acceptance checklist; local commit not pushed until Arthur approved |
| **#4** | Multi-Agent v2: task decomposition + 5 Workers + Send/Subgraph | Vega | 6 implementation steps, 60/60 → 74/74; `Closes #4`; Nova did the production integration |

#### #1 RAG incremental update

Issue #1 was a standard engineering contract:

- **Background**: `src/rag/RAG.py` rebuilt the whole FAISS index on every add; slow,
  no support for large document sets.
- **Goal**: incremental update + persistence; write the FAISS index to disk; append
  vectors for new docs; expose load/save.
- **Acceptance**: `add_document()` < 100ms (vs > 1s); load the index after restart;
  update the README usage example.
- **Priority / effort**: medium; 2–3 hours.
- **Owner**: Nova; related Arthur, Nova.

Vega implemented it in commit `9be22f6`: `add_document()` single-entry wrapper +
write buffer (list + 50-entry / 5s TTL flush), `flush_pending_writes()`, `buffer_dirty`
persistence, and startup flush.

But the commit message says:

> **Do not write Closes #1 (let Nova/Arthur close it explicitly).**

A small but important collaboration detail: an agent can implement and self-test, but
**issue closure belongs to the owner**. The commit and issue closure happened in the
same time window, but closure was explicit, not auto-triggered by `Closes`.

#### #3 Vega joins contributors

Issue #3 was a docs task, but still treated as a contract:

- **Goal**: make the README reflect the real contributor ecosystem — Arthur, Nova
  (OpenClaw), Vega (Hermes Agent).
- **Background**: Vega is Arthur's second AI assistant on Hermes Agent; Nova runs on
  OpenClaw; both agents collaborate through git on the same repo as formal
  co-maintainers.
- **Changes**: four changes in both READMEs — header line, attribution badges,
  milestones, closing line.
- **Acceptance**: both READMEs updated; Chinese version in sync; no new dependencies
  or files; no broken badges.
- **Related**: local commit `0ea8c4f` was ready but not pushed; per `COLLAB_SOP`, push
  requires Arthur's explicit approval.

The final commit `811d474` was authored by Arthur with `Co-authored-by: Vega` and
`Closes #3`. Docs changes also deserve an issue + acceptance checklist; agents can
prepare, humans approve the release.

#### #4 Multi-Agent v2

Issue #4 was the most complete agent collaboration in the project:

- **Goal**: turn the single-agent serial flow into a multi-agent architecture.
- **Approach**: LangGraph Subgraph + Send; main graph `planner → subgraph → reporter`;
  Worker uses a ReAct loop inside the subgraph; Send API triggers 5 parallel workers.
- **Decisions**: LLM = project `custom_api_llm`; 5 workers; failure tolerance = 3
  retries + task transfer + fallback; replace the old `run_agent()`.
- **Steps**: Planner (~40 lines) → Worker ×5 template (~30) → Reporter (~30) →
  Subgraph + Send API (~30) → Driver integration (~20) → debug + acceptance tests
  (~30).
- **Path**: run a 1-worker demo first (planner → 1 worker → reporter), then add N.
- **Key constraints**: business features must not break; every existing entry point
  must be equivalent on the new architecture; old node → Tool must preserve output;
  regression tests + old-node-vs-new-Tool comparison.
- **References**: LangGraph Send API / Subgraph docs.

Vega did not write it in one shot. It was split into verifiable steps with OpenSpec:

| Commit | Content |
|---|---|
| `20a6251` | Planner / Worker / Reporter nodes |
| `86dc78d` | AgentState multi-agent fields |
| `577cb69` | OpenSpec change proposal (proposal / spec / design / tasks) |
| `35c6022` | Wrap `behavior_detection` as a Tool, run the 1-worker demo |
| `3ce14fd` | Complete v2: 14 tools + Subgraph + Send + Driver, `Closes #4` |
| `9043e46` | README documents Multi-Agent v2 architecture (#4 follow-up) |

Tests went from 60/60 to 74/74. Then Nova took over production integration (see 4.5).

### 4.4 OpenSpec: turning ideas into verifiable contracts

OpenSpec was the key alignment tool. Every change started with four documents:

```text
openspec/changes/<change>/
├── proposal.md   # why / what / out of scope / acceptance / risk
├── specs/        # SHALL / MUST requirements
├── design.md     # technical approach
└── tasks.md      # task table + order
```

For #4, the proposal said:

- **Why**: single-agent serial flow, no task decomposition, fails on error.
- **What Changes**: main graph 15 nodes → 3 nodes; worker_subgraph runs 5 workers in
  parallel via Send; 6 LLM/tool nodes become Tools; new `run_multi_agent()` coexists
  with old `run_agent()`.
- **Out of Scope**: no LLM replacement; don't touch the three career_intents nodes;
  no cross-platform sync / CI / Docker.
- **Acceptance**: 1-worker demo; 5-worker demo; old 15-node graph regression
  equivalence; old node vs new Tool same input → same output; failure tolerance; README
  architecture diagram.
- **Risk**: business breakage (regression tests), token cost ×5, debugging complexity.

`openspec validate` checks that SHALL/MUST keywords are present. Before writing code,
the agent has already written down what to do, what not to do, and how to verify it.
Arthur reviews the contract, not a pile of ambiguous code.

Nova's production integration proposal reused the same method:

- **Why**: v2 was an orphan module; `TOOL_REGISTRY` was not injected, `/api/v2/chat`
  was not wired, production was unusable.
- **What Changes**: new `integration.py` (`register_all_tools()` / `setup_v2()` /
  `is_v2_ready()`); call it at startup; add `POST /api/v2/chat` + `GET /api/v2/health`;
  new `test_integration.py`; README "enable v2" section.
- **Out of Scope**: don't change v1; don't make v2 the default; no frontend; no
  performance tuning.
- **Acceptance**: integration tests pass; existing 60/60 does not regress; E2E works;
  v1 paths unaffected.
- **Path**: proposal + spec + tasks → write tests (red) → write integration (green) →
  main/routes → pytest 60/60 + 4/4 → E2E → README → commit + wait for the push window.
- **Related**: no new issue; reuse #4 as a follow-up.

This is how two agents align on "what counts as done" without a human reviewing every
line.

### 4.5 A complete case: v2 from orphan to production

v2 was initially an orphan module. Vega had built Planner / Worker / Reporter and 14
Tools, but `TOOL_REGISTRY` was never injected into `worker._TOOL_DISPATCH`; the
production path failed with `tool 'web_search' not registered`. `/api/v2/chat` was not
wired either. v2 existed as a framework, not as a usable product.

Nova took over and did three things:

1. Added `src/agents/integration.py`: `register_all_tools()` + `setup_v2()` +
   `is_v2_ready()`, idempotent and fail-soft.
2. Called `setup_v2()` at FastAPI startup and added `POST /api/v2/chat` +
   `GET /api/v2/health`, coexisting with v1 endpoints.
3. Wrapped synchronous `run_multi_agent()` in `asyncio.to_thread()` to avoid blocking
   the event loop; added 14 integration tests.

Result: 74/74 tests pass, v1 does not regress, and v2 goes from "framework orphan" to
a callable production path.

The lesson: **agents can write modules in parallel, but integration needs a clear
owner.** Without integration, even beautiful modules are orphans.

### 4.6 Collaboration lessons

- **Agents are good at bounded, verifiable engineering tasks**: write a wrapper, add
  tests, do a migration. Product judgment and integration belong to humans.
- **Contracts beat freestyle**: issues / OpenSpec / task tables tell agents what to do,
  what not to do, and how to verify it.
- **Commit prefixes / Co-Authored-By make contributions traceable**: git history is
  team memory, not just code history.
- **Parallel work needs disjoint write scopes**: otherwise multiple agents touch the
  same code and merge costs explode.
- **Issue closure belongs to the owner**: Vega finished #1 but deliberately did not
  write `Closes #1`; that restraint is more credible than auto-closing.
- **Push timing is human-controlled**: a local commit is not a release; `COLLAB_SOP`
  requires Arthur's approval.
- **Internal material stays out**: research notes and internal SOPs don't go into the
  public repo; only reusable content does.
- **More agents ≠ stronger**: clear boundaries + one owner beat piling on agents.
- **A virtual team is a workflow, not an org chart**: human as tech lead / product
  owner, agents as specialized engineers, git as shared memory.

---

## 5. Project usage

> The retrospective is above; this section is "how to use it".

### 5.1 What it is

IntelliView is an open-source AI interview coach. The core is not "another chat"; it
is a **cumulative training loop**:

- **Mock interview**: 5-dimension 1-10 scoring (depth / expression / logic / project /
  fit).
- **Error cards**: questions rated ≤6 become cards with the failure point and model
  answer.
- **Spaced re-drills**: 1 → 3 → 7 → 14 days, with **variant questions** (new scenario /
  new numbers / inverted framing), 60-second limit.
- **Data**: session archive + user profile + recurring weaknesses + progress trend.
- **Report card**: self-contained HTML with radar, dimension bars, trend line,
  per-question transcript, coach's note.

13 open question packs (Java / Go / Python / frontend / algorithms / ML / product /
English behavioral, plus AI engineering: agent systems / AI coding / agent evaluation /
RAG semantic layer).
Three runtimes: MCP (Claude / Cursor / Codex), CLI, QwenPaw plugin. 100% local JSON;
nothing is uploaded.

### 5.2 Why it is not "yet another AI mock-interview wrapper"

| | Typical AI interview wrapper | IntelliView |
|---|---|---|
| Memory | Forgets after the chat | Failed questions (≤6/10) auto-become **error cards**, 1→3→7→14-day spaced repetition |
| Re-testing | Asks the same question | **Variants** — new scenario / new numbers / inverted framing (anti-memorization) |
| Pressure | None | **60-second timed** answers, one shot |
| Data | None | Session archive + user profile + recurring weaknesses + progress trend |
| Reports | A text blob | Self-contained **HTML report card**: radar chart + dimension bars + trend line |
| Customization | Generic questions | Paste a JD → targeted bank, **or one-command open role packs** |
| Runtimes | One | **QwenPaw plugin / MCP / CLI** (any agent, or just a terminal) |

### 5.3 Training loop

```text
Mock interview (5-dim 1-10 scoring: depth / expression / logic / project / fit)
   └─ questions rated ≤6 ──→ 🃏 error card (what was wrong + model answer)
                               └─ due next day, auto-nagged every conversation
                                     └─ ⚡ 3-minute drill: variant question + 60s timer
                                           ├─ pass → interval grows 3/7/14d (3 in a row = mastered)
                                           └─ fail → retry tomorrow
Session end ──→ 💾 archive (JSON+MD) + 🧑‍💼 profile + 📊 HTML report card
```

### 5.4 Architecture: one engine, many runtimes

```text
intelliview-plugin/
├── intelliview_core.py            # core engine: archive/profile/cards/bank/report (zero SDK deps)
├── __init__.py                    # intelliview package (engine shared by all runtimes)
├── main.py                        # QwenPaw adapter (skills/hook/9 tools)
└── skills/intelliview/SKILL.md    # 8 interview modes + scoring anchors
mcp_server.py                      # MCP adapter (Claude / Cursor / Codex…)
cli.py                             # CLI adapter (pip install → `intelliview` command)
pyproject.toml                     # packaging + console script + [cli]/[mcp] extras
questions/                         # open question packs (one JSON = one role, PR-friendly)
docs/assets/                       # demo GIF + report-card screenshot
```

The engine knows nothing about its host: QwenPaw and MCP each inject a duck-typed
`context` (storage / logger / media); all state is local JSON.

### 5.5 Data model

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

Writes are atomic (`tmp` + `os.replace`); a corrupt JSON file is moved aside as
`*.corrupt-<timestamp>` before the engine starts from empty data.

### 5.6 Report card

The report card is a **self-contained HTML** file: warm-paper editorial scorecard with
serif headings and a grade stamp:

- overall score and A/B/C/D grade;
- line-art radar + dimension bars;
- strengths / weaknesses;
- historical progress curve;
- per-question transcript;
- coach's note.

No external fonts, scripts, or network requests; archive it, print it, or send it to
the interviewer.

### 5.7 13 open question packs

Role packs live in [`questions/`](./questions/README.md): one JSON file = one role
(8-12 questions with follow-ups and difficulty). One command imports and activates a
pack; mock interviews then draw from it, and failed questions feed the error deck:

```powershell
intelliview bank list                  # 13 open packs + your custom ones
intelliview bank show backend-python   # preview
intelliview bank use backend-python    # import & activate
python cli.py bank validate questions  # contributor self-check
```

Custom packs without a PR: drop JSON into `~/.intelliview/question_packs/`.
Pack format and quality bar: [`questions/README.md`](./questions/README.md) +
[JSON schema](./questions/question-pack.schema.json).

### 5.8 Quick start

#### 60-second preview (no API key needed)

```powershell
git clone https://github.com/MM-arthur/IntelliView.git
cd IntelliView
pip install .
intelliview demo        # seeds demo interviews + error cards + renders the report card
```

![HTML report card](docs/assets/report-card.png)

#### Option A: MCP (any MCP client)

```powershell
git clone https://github.com/MM-arthur/IntelliView.git
cd IntelliView
pip install ".[mcp]"
```

Add to your Claude Desktop / Cursor / Codex MCP config:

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

Then just tell your agent: *"give me a mock interview"*, *"drill my error cards"*, or
*"interview me against this JD"*. Data lives in `~/.intelliview` by default (override
with `--data-dir`).

#### Option B: CLI (no agent host needed — just a terminal)

```powershell
git clone https://github.com/MM-arthur/IntelliView.git
cd IntelliView
pip install ".[cli]"     # LLM commands need the OpenAI SDK; demo still works without a key
set INTELLIVIEW_API_KEY=sk-...
intelliview              # free chat (default command)
intelliview interview    # a full mock interview
intelliview drill        # today's error-card drills
intelliview profile      # your profile — no LLM, reads local JSON
intelliview cards        # browse the error deck
intelliview history      # progress curve
intelliview bank use backend-python   # activate an open question pack
```

Any OpenAI-compatible endpoint works:

```powershell
set INTELLIVIEW_BASE_URL=https://your-endpoint/v1
set INTELLIVIEW_MODEL=your-model
```

LLM commands stream the reply token by token (tool calls included) and, when you
quit, save the full conversation to `<data-dir>/transcripts/chat-<id>.json` + `.md`
so the interview transcript is never lost. Knobs:

```powershell
intelliview interview --no-stream          # terminal / endpoint doesn't like streaming
intelliview interview --no-transcript      # don't keep the raw conversation
intelliview interview --max-context-tokens 16000   # small-context model: older turns
                                           # are dropped in whole rounds (system + your
                                           # first message always kept) instead of 400ing
```

#### Option C: QwenPaw plugin

```powershell
pip install qwenpaw
qwenpaw init --defaults
qwenpaw plugin install ./intelliview-plugin
qwenpaw          # TUI, or `qwenpaw app` for the web console
```

### 5.9 Tests / CI / packaging

- `pytest`: 56 cases (engine, storage, CLI, MCP e2e)
- `ruff check cli.py mcp_server.py intelliview-plugin tests`
- CI: Ubuntu + Python 3.12, ruff → pytest → question-pack validation → entrypoint smoke
- Packaging: `python -m build` + `twine check` pass; `pip install ".[cli,mcp]"` works

### 5.10 Project structure

```text
.
├── cli.py                        # CLI adapter
├── mcp_server.py                 # MCP adapter
├── intelliview-plugin/           # engine + QwenPaw adapter
│   ├── intelliview_core.py       # zero-SDK core engine
│   ├── main.py                   # plugin registration
│   └── skills/intelliview/SKILL.md
├── questions/                    # 13 open role packs + JSON schema
├── tests/                        # 56 cases
├── docs/assets/                  # demo GIF + report-card screenshot + social preview
├── pyproject.toml                # packaging + console scripts
├── ARCHITECTURE.md               # current architecture and data model
├── ROADMAP.md                    # original direction (record under maintenance mode)
└── CHANGELOG.md                  # full history + architecture appendix
```

### 5.11 Contributing / support / license / links

#### Contributing

- **Question banks**: add a pack in [`questions/`](./questions/README.md) — schema +
  validator + PR checklist ready.
- **Code**: `pip install -e ".[cli,mcp,dev]"` then `pytest` (56 cases: engine, storage,
  CLI, MCP e2e) and `ruff check cli.py mcp_server.py intelliview-plugin tests`; CI
  runs the same checks on Ubuntu.
- Start with the [`good first issue` label](https://github.com/MM-arthur/IntelliView/labels/good%20first%20issue).
- Read [`CONTRIBUTING.md`](./CONTRIBUTING.md) before opening a PR; architecture notes
  are in [`ARCHITECTURE.md`](./ARCHITECTURE.md).
- The engine/adapter boundary is clean — new runtime adapters welcome (Telegram /
  WeChat / Slack…).

#### Support

If IntelliView helped you prepare for an interview, please **star the repo** — it's
the only signal that tells other candidates this project is worth trying. Issues and
question-pack PRs are even better.

#### License

[MIT](./LICENSE) © MM-arthur

#### Project links

[`CHANGELOG.md`](./CHANGELOG.md) · [`ROADMAP.md`](./ROADMAP.md) ·
[`SECURITY.md`](./SECURITY.md) · [`CODE_OF_CONDUCT.md`](./CODE_OF_CONDUCT.md) ·
[MIT License](./LICENSE)

---

## 6. Credits

This project is also a record of a "one human + several personal agents" experiment:

| Member | Joined | Contributions |
|---|---|---|
| **Arthur** (owner) | — | Product direction, requirements, keys, review/merge |
| **Claude Code** | early | v1 core: 11-node graph, RAG, voice/OCR/YOLO, AG-UI, UI |
| **Nova** (OpenClaw) | 2026.04 | SqliteSaver persistence, intent routing, UI, Docker, MCP tools, v2 production wiring |
| **Vega** (Hermes Agent) | 2026.06 | Multi-agent v2, Send API, 14 tools, OpenSpec |
| **MiniMax / GLM** | early / 2026.11 | Model/agent contributions; plugin-era work, engine extraction + MCP |

**Arthur · Claude Code · Nova · Vega · MiniMax · GLM**

> The project stopped at v0.9.0, but the evolution was not wasted:
> from "write everything yourself" to "write only what others can't" — that is
> probably the sentence worth keeping.
