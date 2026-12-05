# English launch copy

> Rules: post as a native user, not a marketer. Read each community's self-promo rules first.
> Ask for feedback, not stars. Include one link, in the post body or the first comment.

## Show HN

**Title**

```text
Show HN: IntelliView – an interview coach that remembers what you got wrong
```

**Text**

```text
Hi HN,

I built an open-source interview coach around a simple loop: mock interview → failed questions become error cards → 1/3/7/14-day variant re-drills → a self-contained HTML report card.

Most "AI mock interview" tools are a chat window. The conversation is the product, and it's gone when you close the tab. I wanted the data to outlive the chat: every answer is scored, low-scoring questions become cards, and the next session starts from what you actually got wrong — with variant questions (new scenario / new numbers / inverted framing) so you can't memorize the answer.

It's 100% local JSON, no server, no account. It runs as an MCP server (Claude/Cursor/Codex), a CLI, or a plugin. 13 open question packs, including AI-engineering topics (agent systems, AI coding, agent evaluation, RAG/semantic layer).

60-second preview, no API key:

git clone https://github.com/MM-arthur/IntelliView.git
cd IntelliView && pip install . && intelliview demo

The report card is a single HTML file: radar, dimension bars, strengths/weaknesses, progress curve, per-question transcript. I'd especially like feedback on the scoring rubric and whether the variant questions actually feel different enough.

https://github.com/MM-arthur/IntelliView
```

## Reddit — r/LocalLLaMA

**Title**

```text
I built a local-first interview coach that turns wrong answers into spaced-repetition drills (MCP / CLI, no server)
```

**Text**

```text
I wanted a mock-interview tool that doesn't forget me after the chat ends, so I built one.

IntelliView is an open-source interview training loop:
- mock interview with 5-dimension scoring
- questions rated ≤6 become error cards with the exact failure point
- 1/3/7/14-day spaced repetition, but the re-test is a variant question (new scenario / new numbers / inverted framing), not the same prompt
- 60-second timer, one shot
- every session ends with a self-contained HTML report card (radar + dimension bars + progress curve)

Everything is local JSON. It works as an MCP server (Claude/Cursor/Codex), a CLI, or a plugin. Any OpenAI-compatible endpoint works — Ollama, LM Studio, Moonshot, DeepSeek, OpenAI. 13 question packs, including AI-engineering ones (agent systems, AI coding, agent evaluation, RAG/semantic layer).

No API key needed for the demo:

git clone https://github.com/MM-arthur/IntelliView.git
cd IntelliView && pip install . && intelliview demo

Repo: https://github.com/MM-arthur/IntelliView

Happy to answer questions about the error-card data model or the scoring rubric.
```

## Product Hunt

**Tagline** (≤ 60 chars)

```text
The interview coach that remembers your mistakes
```

**Description** (≤ 260 chars)

```text
Open-source interview training loop: mock interview → error cards → spaced-repetition variant re-drills → HTML report card. 100% local JSON, MCP / CLI / plugin. 13 question packs, including AI engineering.
```

**First comment (maker)**

```text
Hi Product Hunt! I'm the maker of IntelliView.

I built it because every "AI mock interview" I tried forgot me the moment I closed the tab. The chat was useful, but the mistakes disappeared. IntelliView turns the interview into data: every answer is scored, low-scoring questions become error cards, and the next session starts from what you actually got wrong.

The re-test is deliberately a variant question — new scenario, new numbers, inverted framing — so you can't just memorize the answer. The report card is a single self-contained HTML file you can keep or print.

It's 100% local JSON, works with any OpenAI-compatible endpoint (Ollama / LM Studio / Moonshot / DeepSeek / OpenAI), and runs as an MCP server, a CLI, or a plugin. The demo needs no API key:

git clone https://github.com/MM-arthur/IntelliView.git
cd IntelliView && pip install . && intelliview demo

I'd love feedback on the scoring rubric and the variant questions. What would make this useful enough to use before your next interview?
```

**Topics**

```text
AI, Productivity, Developer Tools, Education
```

## dev.to / Medium

**Title**

```text
I deleted 300 files and kept 3: building an interview coach that remembers mistakes
```

**Outline**

1. The first version: FastAPI + Vue + LangGraph + FAISS + Whisper + YOLO, 300+ files, 74 tests green.
2. The mistake: the code was mostly glue, and none of it was the product.
3. The cut: delete the runtime, keep the domain logic — error cards, spaced repetition, variant questions, report card.
4. The result: one zero-SDK engine, three thin adapters (MCP / CLI / plugin), local JSON.
5. What I learned: conversation produces data, data produces assets, assets drive personalization.
6. Try it: `intelliview demo`, no API key.

## X / LinkedIn

**Post 1**

```text
Most AI mock-interview tools forget you when the chat ends.

I built one that doesn't:
→ answers scored
→ low scores become error cards
→ 1/3/7/14-day variant re-drills
→ HTML report card

100% local JSON. MCP / CLI / plugin.

https://github.com/MM-arthur/IntelliView
```

**Post 2**

```text
The re-test isn't the same question.

It's a variant: new scenario, new numbers, inverted framing. You can't memorize your way through it.

That's the whole point of IntelliView: practice the mistake, not the answer.

https://github.com/MM-arthur/IntelliView
```

**Post 3**

```text
60 seconds, no API key:

git clone https://github.com/MM-arthur/IntelliView.git
cd IntelliView && pip install . && intelliview demo

You'll see a mock interview, an error deck, and a report card.

If you're preparing for interviews, I'd love your feedback.
```
