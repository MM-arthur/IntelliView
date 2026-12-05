# Directory submissions

## awesome-mcp-servers

- Repo: <https://github.com/punkpeye/awesome-mcp-servers>
- 先看 README 里对应分区的现有格式，再把下面这一行加进去：

```markdown
- [IntelliView](https://github.com/MM-arthur/IntelliView) - AI interview coach that turns wrong answers into error cards, spaced-repetition variant drills, and a self-contained HTML report card. MCP / CLI / plugin, 100% local JSON.
```

- PR title: `Add IntelliView`
- PR body: 一段项目说明 + `pip install ".[mcp]"` 安装方式，不要只贴链接。

## HelloGitHub

- 入口：<https://hellogithub.com/>，页面右上角「项目推荐 / 提交项目」
- 提交文案：

```text
IntelliView 是一个开源 AI 面试教练，核心是「答错的题不会忘」：模拟面试后，评分 ≤6 的题自动变成错题卡，按 1/3/7/14 天间隔重复重测，重考的是变体题（换场景 / 换数字 / 反着问），60 秒限时，防止背答案。

每次面试结束生成自包含 HTML 报告卡：雷达图、维度条、优势 / 弱点、进步曲线、逐题明细。13 个开源岗位题包（Java / Go / 前端 / 算法 / ML / 产品 / 英文行为面，以及 Agent 系统设计 / AI Coding / Agent 评测 / RAG 语义层）。

数据 100% 本地 JSON，零部署；支持 MCP（Claude / Cursor / Codex）、CLI、QwenPaw 插件三种运行方式，任意 OpenAI 兼容端点。MIT 协议。
```

## 阮一峰《科技爱好者周刊》

- 投稿：<https://github.com/ruanyf/weekly/issues>
- 标题：

```text
[项目推荐] IntelliView：会记住你错题的开源 AI 面试教练
```

- 正文：

```text
IntelliView 是一个开源 AI 面试教练，解决「AI 模拟面试聊完就忘」的问题：

- 评分 ≤6 的题自动进入错题本，记录丢分点与参考答案要点
- 1/3/7/14 天间隔重复，重考变体题（换场景 / 换数字 / 反着问），60 秒限时
- 连续答对 3 次才算掌握，答错重置
- 面试结束生成自包含 HTML 报告卡：雷达图 + 维度条 + 进步曲线 + 逐题明细
- 13 个开源岗位题包，包含 AI 工程方向（Agent 系统设计 / AI Coding / Agent 评测 / RAG 语义层）

数据 100% 本地 JSON，零部署；MCP / CLI / QwenPaw 插件三种运行方式，任意 OpenAI 兼容端点。MIT 协议。

项目地址：https://github.com/MM-arthur/IntelliView
```

## MCP directories

- mcp.so: <https://mcp.so/>
- Glama: <https://glama.ai/mcp/servers>
- Smithery: <https://smithery.ai/>
- PulseMCP: <https://www.pulsemcp.com/>

**English description**

```text
IntelliView is an open-source AI interview coach that turns wrong answers into error cards, spaced-repetition variant re-drills, and a self-contained HTML report card. It runs as an MCP server (Claude / Cursor / Codex), a CLI, or a plugin, keeps all data in local JSON, and works with any OpenAI-compatible endpoint. 13 open question packs, including AI-engineering topics.
```

**Chinese description**

```text
IntelliView 是开源 AI 面试教练：答错的题自动变错题卡，1/3/7/14 天变体重测，面试结束生成自包含 HTML 报告卡。数据 100% 本地 JSON，支持 MCP / CLI / 插件，任意 OpenAI 兼容端点。13 个开源岗位题包，含 AI 工程方向。
```

## MCP Registry (after PyPI)

PyPI 发布后再提交 MCP Registry：`server.json` 里的 `packages` 需要指向真实存在的 PyPI 包。按官方 schema 生成，不要手写猜测字段：

- <https://modelcontextprotocol.io/registry/about>
- <https://github.com/modelcontextprotocol/registry>

提交前先确认 `pip install intelliview` 能装，`intelliview-mcp` 命令能启动。
