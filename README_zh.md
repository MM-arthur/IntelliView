# IntelliView — 答错的题，它会记仇

> **写在前面：这个项目为什么停在这里**
>
> 我认为这个项目没有继续更新的必要了。
>
> - **业务点**：面试助手、个人助理、甚至全程仿真面试都已经很多了，差异化窗口在收窄。
> - **面试形式**：未来还会不会有过去程序员这种面试形式，都不好说；把产品押注在单一面试形式上，长期风险高。
> - **技术**：从 LangChain / LangGraph，到自己搭 Agent，到用各家成熟的开源 Agent，再到 Skill / 插件——这一路发展过来，项目已经把想验证的东西验证完了。
>
> 所以这不是一份“求 star”的项目说明，而是一次完整的复盘：业务思考、技术演化、以及“一个人 + 多个个人 Agent”如何用 git 组成虚拟团队。项目本身的用法和介绍放在最后。
>
> **项目状态**：v0.9.0，维护模式。代码可运行、文档完整，但不再积极加功能。

[English](./README.md) · [更新日志](./CHANGELOG.md) · [MIT License](./LICENSE)

[![CI](https://github.com/MM-arthur/IntelliView/actions/workflows/ci.yml/badge.svg)](https://github.com/MM-arthur/IntelliView/actions/workflows/ci.yml)
[![Question packs](https://img.shields.io/badge/question%20packs-13-green)](questions/README.md)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow)](LICENSE)

![IntelliView CLI 演示](docs/assets/demo.gif)

本文顺序：为什么停 → 业务思考 → 技术演化 → 虚拟团队（含 GitHub issue 协作）→ 项目用法。

---

## 一、业务思考：为什么做，为什么停

### 1.1 痛点

做这个项目时，我看到的是一个很具体的问题：

- **AI 模拟面试聊完就忘。** 对话本身很有用，但关掉窗口，错在哪、下次练什么，全都不见了。
- **刷题和面试脱节。** 题库刷得再多，面试官换一个场景、换一组数字，还是答不好。
- **没有压力模拟。** 平时能慢慢想，面试时只有 60 秒。
- **没有数据沉淀。** 练了 30 场，还是不知道自己的弱点是「缓存一致性」还是「项目表达」。

所以 IntelliView 从第一天起就不是「做一个更会聊天的面试官」，而是「做一个记得住错题的训练系统」。

### 1.2 核心判断：对话产生数据，数据产生资产

这个项目最重要的产品判断是：

> **对话产生数据，数据产生资产，资产驱动个性化。**

一场面试如果只是聊完，它只是一次性消费。把每一场面试落盘成档案，把低分题变成错题卡，把历次表现聚合成画像，下一次对话就能从「你上次错在哪」开始——这才是相对普通 chat wrapper 的结构性差异。

### 1.3 产品形态判断：核心引擎 + 薄适配器 + 生成式产物

另一个判断是关于 agent 时代的产品形态：

> **核心引擎（纯逻辑）+ 薄适配器（QwenPaw / MCP / CLI）+ 生成式产物（HTML 报告卡）。**

- 推理循环、记忆、通道、沙箱、调度，这些是宿主 / Agent 框架该做的事，不该自己写。
- 领域逻辑（错题卡、间隔重复、变体出题、评分锚点、报告卡排版）才是必须自己写的部分。
- UI 是聊天窗口，富输出交给生成式工件；新增一个运行时，只需要写一个几百行的适配器。

这也是项目从 300+ 文件的全栈形态（含前端、依赖与构建产物），一路砍到「一个引擎 + 三个薄适配器」的原因。

### 1.4 为什么停在这里

项目停在 v0.9.0，不是失败，而是完成了一个阶段的探索。主要原因：

- **赛道拥挤。** 面试助手、个人助理、全程仿真面试已经很多，差异化窗口在收窄。
- **面试形式在变化。** 未来是否还存在「过去程序员这种面试形式」并不确定；把产品押注在单一面试形式上，长期风险高。
- **产品形态偏开发者。** CLI / MCP 对求职者门槛高；真正需要它的人不一定在 GitHub。
- **分发不是代码问题。** 代码质量、测试、报告卡都不会自然带来用户；内容、渠道、安装摩擦是另一套问题。
- **项目定位。** 它已经完成了作为个人作品 / 开源案例的使命：验证了「错题闭环」的产品假设，沉淀了一套可复用的架构与 Agent 协作经验。继续堆功能，边际收益很低。

所以现在把它作为一个**已完成、可运行、可阅读的作品**保留下来，而不是继续追增长。

### 1.5 如果重新做一次

- **先做闭环，不做全栈。** v1 的 300+ 文件里，真正有价值的是错题卡 / 间隔重复 / 报告卡；这些在 v3/v4 才被保留下来。
- **先验证分发，再扩功能。** 如果重来，会在 v0.3 就开始发内容、做 PyPI、找 10 个真实用户，而不是等到 v0.9。
- **先做窄 niche，再做 13 包。** 一个岗位包做透，比 13 个包都浅更容易传播。
- **Web UI / 一行安装更早。** CLI / MCP 是开发者形态；求职者需要浏览器打开就能用。
- **Agent 协作要有契约。** issue / OpenSpec / task table 比让 Agent 自由发挥更重要。

---

## 二、技术演化：从 LangChain 到一引擎多适配器

这个项目同时是一部架构演化史。每一版都在回答同一个问题：

> **为了把「面试训练闭环」做出来，哪些代码必须自己写？**

### 2.0 时间线

| 阶段 | 时间 | 形态 | 关键技术 | 结果 / 教训 |
|---|---|---|---|---|
| 探索期 | 2025.03–2025.09 | LangChain / LangGraph 实验 | output parser、prompt、RAG、ReAct | 先搞清楚 Agent 怎么跑 |
| v1 | 2026.01–2026.06 | LangGraph 单体 + FastAPI + Vue3 | 11 节点、AG-UI、SqliteSaver、FAISS、多模态 | 74/74 测试通过，但 300+ 文件全是 glue |
| v2 | 2026.06 | 多 Agent 编排 | Planner / Worker / Reporter、Send API、14 工具 | 输出更丰富，复杂度不降反升 |
| v3 | 2026.11 | QwenPaw 插件 fork | Skill + Hooks + Tools | 删除自建运行时，只剩 3 个文件 |
| v4 | 2026.11–2026.12 | 一引擎 + 三适配器 + 数据飞轮 | 零 SDK 引擎、MCP、CLI、本地 JSON | 13 个题包、56 tests、v0.9.0 |

### 2.1 探索期（2025.03–2025.09）

最初只是一个 LangChain 实验：output parser、prompt、LLM、chain，然后加 LangGraph agent，再让 RAG 跑起来，最后试了 ReAct Agent。这个阶段没有产品形态，主要是在搞清楚：

- Agent 的推理循环怎么组织；
- RAG 怎么接；
- 工具调用怎么稳定；
- 会话状态怎么隔离。

这些实验后来变成了 v1 的底座，也埋下了「什么都自己写」的种子。

### 2.2 v1：LangGraph 单体——什么都自己写

v1 是标准全栈形态：

```text
FastAPI 后端 + Vue3 前端 + LangGraph 编排（11 节点）+ AG-UI WebSocket 协议
SqliteSaver 会话持久化 + FAISS 私有知识库 + Tavily 搜索
Funasr/Whisper 语音 + PaddleOCR + YOLOv8n 行为分析
```

`AgentSingleton` 进程启动时编译一次图，`SessionManager` 按 `session_id` 分配独立 SqliteSaver；前端通过 AG-UI WebSocket 接收事件。功能很全，74/74 测试通过。

但每一层都在写 glue：

- orchestration、会话、多模态、协议、前端，全都是自己维护；
- Windows 上 torch 的 `shm.dll` 崩溃，排查了两天——这和「面试训练」毫无关系；
- 300+ 文件里，真正的领域逻辑不到 10%。

**教训：功能全 ≠ 有价值。** 代码量最大的部分，往往不是用户价值最大的部分。

### 2.3 v2：多 Agent 编排——用复杂度换扩展性，失败

v2 在 v1 之上叠加了第二张图：

```text
用户请求 → Planner 拆出 1-5 个子任务
   → Send API 扇出 Worker 1..N（并行）
       → ReAct + 14 工具（复用 v1 节点）
   → Reporter 聚合报告
```

| 构件 | 作用 |
|---|---|
| Plan-and-Execute | Planner 一次性拆出 1-5 个子任务 |
| Send API | 扇出 N 个 Worker 子图并行执行 |
| Subgraph | Worker 内部逻辑对主图只是一个节点 |
| ReAct（条件边） | observe → act → observe 循环 |
| Pydantic State | 类型安全状态 + 业务方法 |
| AG-UI 协议 | 前后端标准化事件 |

输出确实更丰富了，但复杂度不降反升。更关键的是，我意识到一个残酷的事实：

> **编排不是价值本身。** 用户要的不是「N 个 Agent 并行」，而是「上次答错的题，这次别再错」。

### 2.4 v3：QwenPaw 插件 fork——砍掉全部自建运行时

v3 是一刀流：把 LangGraph / FastAPI / Vue / torch 全栈**整体删除**，重写为宿主 Agent 框架的插件，只剩 3 个文件：

```text
intelliview-plugin/
├── plugin.json                 # manifest
├── main.py                     # 注册 skills / persona / tools
└── skills/intelliview/SKILL.md # 面试模式与评分锚点
```

推理循环、三层记忆、通道、沙箱、调度——全部交给宿主；插件只贡献领域增量：

| 插件贡献 | 是什么 |
|---|---|
| Skill | 8 种面试模式的出题 / 追问 / 评分策略 |
| Hooks | 画像注入 + 错题到期催练 |
| Tools | 9 个领域工具（存档 / 画像 / 报告 / 错题卡 / 题库） |

**v1 → v3 的去向清单：**

| v1 能力 | 去向 |
|---|---|
| LangGraph 11 节点编排 | ❌ 删除——宿主推理循环替代 |
| FastAPI + WebSocket + Vue3 | ❌ 删除——聊天窗口就是 UI |
| SqliteSaver 会话持久化 | ❌ 删除——宿主记忆系统替代 |
| FAISS 个人 RAG | ❌ 删除（暂缓）——结构化画像更精准地解决了「个性化」 |
| Whisper / PaddleOCR / YOLOv8 | ❌ 删除（暂缓）——等宿主生态提供工具 |
| Tavily 搜索 | ❌ 删除——宿主自带 |
| 模拟面试 / 复盘 / 职业规划 | ✅ **保留**——这才是领域逻辑 |

砍完之后一个有意思的发现：**留下来的部分，恰好全部是「别人写不了、只有这个领域需要」的。**

### 2.5 v4：一引擎 + 三薄适配器 + 数据飞轮

插件化之后又迭代了一步：把引擎从宿主插件里抽出来，成为纯逻辑核心，再套三个薄适配器：

```text
            ┌─ QwenPaw 适配器（skills + hooks + tools）
intelliview_core.py ─┼─ MCP 适配器（Claude / Cursor / Codex）
（零 SDK 依赖）      └─ CLI 适配器（pip install 后终端直接用）
        │
        ├→ ~/.intelliview（sessions / profile / cards / banks / reports）
        └→ 生成式产物：自包含 HTML 报告卡
```

真正的产品价值在 v0.2 起的**数据基座**与 v0.3 的**错题闭环**：

1. 每场面试落盘（JSON + Markdown）；
2. 评分 ≤6 的题自动生成错题卡（丢分点 + 参考答案要点）；
3. 1 → 3 → 7 → 14 天间隔重测，且是**变体题**（换场景 / 换数字 / 反着问），60 秒限时；
4. 连对 3 次 = 掌握，答错重置回 1 天；
5. 面试结束自动生成档案 + 画像 + **HTML 报告卡**（雷达图 + 维度条 + 趋势线）。

一句话总结这四次演化：

> **对话产生数据，数据产生资产，资产驱动个性化。**

以及 agent 时代的产品形态判断：

> **核心引擎（纯逻辑）+ 薄适配器（MCP / CLI / 插件）+ 生成式产物（HTML 报告卡）**

### 2.6 演化总账

| 阶段 | 时间 | 形态 | 文件量 | 维护面 | 一句话 |
|---|---|---|---|---|---|
| v1 | 2026.01–06 | LangGraph 单体 + FastAPI + Vue | 300+ | 全栈全自管 | 什么都有，什么都得自己修 |
| v2 | 2026.06 | 多 Agent（Planner / Workers / Reporter） | 300+ ↑ | 更复杂 | 编排 ≠ 价值 |
| v3 | 2026.11 | QwenPaw 插件 | 3 | 只剩领域逻辑 | 砍到只剩必须自己写的 |
| v4 | 2026.11–12 | 引擎 + 三适配器 + 数据飞轮 | 核心 7 | 引擎 1 份，适配器各薄 | 对话产生数据，数据驱动个性化 |

### 2.7 可复用的技术结论

- **核心引擎纯逻辑。** `intelliview_core.py` 零 SDK 依赖，可以在没有 OpenAI / MCP / QwenPaw 的情况下测试。
- **薄适配器。** QwenPaw / MCP / CLI 各自只做协议转换和上下文注入，新增运行时不需要改引擎。
- **一份 schema。** `TOOL_DEFINITIONS` 是 9 个工具的唯一定义源，所有适配器共享。
- **生成式产物。** 报告卡是自包含 HTML，不需要服务器，也不需要外部字体/脚本；用户可以归档、打印、分享。
- **本地 JSON + 原子写。** 没有账户、没有 telemetry、没有必需的云服务；损坏的 JSON 会先备份再按空数据处理。
- **不要把 orchestration 当产品。** 编排是手段，用户价值在闭环里的数据与重测。

---

## 三、虚拟团队：一个人 + 多个个人 Agent

这个项目不是一个人闷头写出来的。它更像一个**用 git 组织起来的虚拟团队**：

- **Arthur**（人类 owner）负责产品方向、需求、密钥、评审/合并和最终决策；
- **Claude Code** 负责早期 v1 核心；
- **Nova（OpenClaw）** 负责持久化、意图路由、Docker、MCP 工具系统、v2 生产接线；
- **Vega（Hermes Agent / Nous Research）** 负责多 Agent v2、Send API、14 工具、OpenSpec；
- **MiniMax / GLM** 等模型/Agent 在不同阶段参与生成、评估与插件化。

### 3.1 团队名单

| 成员 | 身份 | 加入 | 主要贡献 | 模型 / 运行时 |
|---|---|---|---|---|
| **Arthur**（MM-arthur） | 人类 owner | — | 产品方向、需求、密钥、评审/合并、最终决策 | — |
| **Claude Code** | Agent | 早期 | v1 核心：11 节点图、RAG、语音/OCR/YOLO、AG-UI、UI | Moonshot / Funasr / PaddleOCR / FAISS |
| **Nova**（OpenClaw） | Agent | 2026.04 | SqliteSaver 持久化、意图路由、UI 升级、Docker、MCP 工具系统、Skill 加载、v2 生产接线 | Moonshot |
| **Vega**（Hermes Agent） | Agent | 2026.06 | 多 Agent v2（Planner/Worker/Reporter、Send API、14 工具）、RAG wrapper、OpenSpec、架构调研 | Moonshot |
| **MiniMax-M3 / GLM** | 模型 / Agent | 早期 / 2026.11 | 评估/生成模型；v3 插件化、v0.4 引擎抽离 + MCP | — |

### 3.2 Git 上的协作机制

git history 就是这个虚拟团队的共享记忆。具体做法：

- **commit 前缀**：`[Nova]` / `[Vega]` 标出这条改动是谁做的、属于哪个工作流；
- **Co-Authored-By**：每条 agent 提交都带协作者 trailer，方便追溯；
- **独立 author identity**：`nova@openclaw.ai`、`vega@hermes.nousresearch.com`，让 agent 的贡献在 `git shortlog` 里可见；
- **README badges + milestones**：记录每个 agent 加入的时间与贡献，而不是把团队藏起来；
- **issue 作为契约**：背景、目标、验收标准、Owner、关联人写清楚，agent 按 issue 实施；
- **OpenSpec 作为设计文档**：proposal / spec / design / tasks 四件套，`openspec validate` 检查 SHALL/MUST 关键词；
- **task table + 决策点**：Vega 的调研笔记会写清楚「3 个方案对比、推荐哪个、哪些点需要 Nova + Arthur 拍板」；
- **disjoint write scopes + 单一 integrator**：agent 各写各的模块，Arthur 负责产品判断和最终合并，避免互相覆盖；
- **push 由人批准**：本地 commit 不等于 push。issue #3 里明确写了「Per project COLLAB_SOP, push requires Arthur's explicit approval」——agent 可以先做完，但上线时间由人控制；
- **内部材料不入库**：Vega 的调研笔记先写在 `docs/research`，确认是内部材料后用 commit `2ce5e6b` 从公开仓库移除。

### 3.3 Issue 驱动的协作：#1 / #3 / #4

这个项目没有走传统的 PR 评审，而是把 GitHub issue 当作 agent 之间的「合同」。仓库里真正的协作 issue 是 #1、#3、#4；后面的 #5–#9 是 Dependabot，不属于这段虚拟团队协作。

| Issue | 目标 | Owner | 结果 |
|---|---|---|---|
| **#1** | RAG 增量更新 FAISS 索引 | Nova | Vega 实现 `add_document()` + 写缓冲；commit 明确不写 `Closes #1`，把关闭权留给 Nova / Arthur |
| **#3** | 把 Vega 加进 README contributors | Arthur / Vega | 两个 README 同步；acceptance checklist；本地 commit 未 push，等 Arthur 批准 |
| **#4** | Multi-Agent v2：任务分解 + 5 Worker + Send/Subgraph | Vega | 6 步实施，60/60 → 74/74；`Closes #4`；Nova 后续接生产集成 |

#### #1 RAG 增量更新

Issue #1 是一份很标准的工程合同：

- **背景**：`src/rag/RAG.py` 每次添加文档都全量重建 FAISS 索引，效率低，不支持大文档库。
- **目标**：增量更新 + 持久化；FAISS index 写磁盘；新增文档只 append 向量；提供 load/save 接口。
- **验收**：`add_document()` 单次添加 < 100ms（当前 > 1s）；重启后能从磁盘 load 已建索引；README 更新使用示例。
- **优先级 / 工作量**：中；2–3 小时。
- **Owner**：Nova；关联 Arthur、Nova。

实际执行的是 Vega：commit `9be22f6` 加了 `add_document()` 单条包装 + 写缓冲（list 暂存 + 50 条 / 5 秒 TTL 批量 flush）、`flush_pending_writes()` 外部兜底、`buffer_dirty` 持久化与启动补 flush。

但 commit message 里特意写了一句：

> **不写 Closes #1（让 Nova/Arthur 显式关）**

这是一个很小但很重要的协作细节：agent 可以实现、可以自测，但**issue 的关闭权留给 owner**。commit 时间和 issue 关闭时间在同一窗口，但关闭是显式动作，不是 `Closes` 自动触发。

#### #3 Vega 加入 contributors

Issue #3 是一个 docs 任务，但同样按合同来：

- **Goal**：让 README 反映真实的贡献者生态——Arthur、Nova（OpenClaw）、Vega（Hermes Agent）。
- **Background**：Vega 是 Arthur 的第二个 AI assistant，跑在 Hermes Agent 上；Nova 跑在 OpenClaw 上；两个 agent 通过 git 在同一个仓库协作，是正式的 co-maintainers。
- **Changes**：两个 README 各改四处——header line、attribution badges、milestones、closing line。
- **Acceptance**：两个 README 都更新；中文版保持同步；不引入新依赖 / 新文件；不破坏 badge。
- **Related**：本地 commit `0ea8c4f` 已经做好，但还没 push；按 `COLLAB_SOP`，push 需要 Arthur 明确批准。

最终 commit `811d474` 由 Arthur 提交，带 `Co-authored-by: Vega`，并 `Closes #3`。这说明：**docs 改动也值得一个 issue + 验收清单；agent 可以准备，但发布由人批准。**

#### #4 Multi-Agent v2

Issue #4 是这个项目最完整的一次 agent 协作。Issue body 里写得很清楚：

- **目标**：单 Agent 串行流程改多 Agent 协作架构。
- **方案**：LangGraph Subgraph 包 Send；主图 `planner → subgraph → reporter`；subgraph 内部 Worker 用 ReAct 循环；Send API 触发 5 个 worker 并行。
- **决策**：LLM 用项目 `custom_api_llm`；Worker 数量 5；失败容忍 = 重试 3 次 + 任务转移 + Fallback；旧 `run_agent()` 直接替换。
- **实施步骤**：Planner 节点（~40 行）→ Worker ×5 模板（~30 行）→ Reporter 节点（~30 行）→ Subgraph 嵌套 + Send API（~30 行）→ Driver 集成（~20 行）→ 调试 + 验收测试（~30 行）。
- **路径**：先跑通 1 Worker demo（planner → 1 worker → reporter），再加 N。
- **关键约束**：业务功能不能挂；所有现有入口走新架构必须等价；原 node 改 Tool 后输出必须一致；必须做回归测试 + 原 node vs 新 Tool 对比。
- **参考**：LangGraph Send API / Subgraph 文档。

Vega 的执行不是“一口气写完”，而是按 OpenSpec 拆成可验收的小步：

| Commit | 内容 |
|---|---|
| `20a6251` | Planner / Worker / Reporter 节点 |
| `86dc78d` | AgentState 加多 Agent 字段 |
| `577cb69` | OpenSpec change proposal（proposal / spec / design / tasks） |
| `35c6022` | 把 `behavior_detection` 包成 Tool，先跑 1-Worker demo |
| `3ce14fd` | 完成 v2：14 个 Tool + Subgraph + Send + Driver，`Closes #4` |
| `9043e46` | README 补 Multi-Agent v2 架构（#4 follow-up） |

测试从 60/60 走到 74/74。然后 Nova 接手生产集成（见 3.5）。

### 3.4 OpenSpec：把「想法」变成可验收的契约

OpenSpec 是这个虚拟团队里最关键的“对齐工具”。每个变更不是直接开写，而是先有四件套：

```text
openspec/changes/<change>/
├── proposal.md   # why / what / out of scope / acceptance / risk
├── specs/        # SHALL / MUST 级别的要求
├── design.md     # 技术方案
└── tasks.md      # 任务表 + 顺序
```

以 #4 为例，proposal 里明确写了：

- **Why**：单 Agent 串行、无法拆任务、出错就 fail。
- **What Changes**：主图从 15 节点线性改 3 节点；worker_subgraph 内部 Send 并行 5 个 worker；原 6 个 LLM/Tool node 改成 Tool；新入口 `run_multi_agent()` 与旧 `run_agent()` 共存。
- **Out of Scope**：不替换 LLM、不改 career_intents 三个节点、不做双平台同步 / CI / Docker。
- **Acceptance**：1 Worker demo 跑通；5 Worker demo 跑通；旧 15 节点主图回归等价；原 node 改 Tool 后同 input 同 output；失败容忍；README 加架构图。
- **Risk**：业务挂（回归测试缓解）、Token 成本涨 5 倍、调试复杂。

`openspec validate` 会检查 SHALL/MUST 关键词是否齐全。这样 agent 在写代码之前，就已经把「做什么、不做什么、怎么验收」写清楚了；Arthur 评审的是契约，而不是一行行猜代码意图。

Nova 的生产集成 proposal 又复用了这套方法：

- **Why**：v2 是 orphan module，`TOOL_REGISTRY` 没注入，`/api/v2/chat` 没接，生产不可用。
- **What Changes**：新增 `integration.py`（`register_all_tools()` / `setup_v2()` / `is_v2_ready()`）；启动时调用；加 `POST /api/v2/chat` + `GET /api/v2/health`；新增 `test_integration.py`；README 加启用说明。
- **Out of Scope**：不改 v1、不把 v2 设为默认、不做前端、不做性能调优。
- **Acceptance**：集成测试全过；现有 60/60 不回归；E2E 跑通；v1 路径不受影响。
- **路径**：先写 proposal + spec + tasks → 写测试（红）→ 写 integration（绿）→ 改 main/routes → pytest 60/60 + 4/4 → E2E → README → commit + 等时间窗口推。
- **关联**：暂不开新 issue，复用 #4 作为 follow-up。

这套流程让两个 agent 可以在没有人类逐行评审的情况下，对齐「什么算完成」。

### 3.5 一个完整案例：v2 从 orphan 到 production

v2 最初是一个 orphan module。Vega 写好了 Planner / Worker / Reporter 和 14 个 Tool，但 `TOOL_REGISTRY` 没有注入 `worker._TOOL_DISPATCH`，生产路径一调用就报 `tool 'web_search' not registered`；`/api/v2/chat` 也没有接，v2 只是“框架存在”，不是“产品可用”。

Nova 接手后做了三件事：

1. 新增 `src/agents/integration.py`：`register_all_tools()` + `setup_v2()` + `is_v2_ready()`，幂等、fail-soft；
2. 在 FastAPI 启动时调用 `setup_v2()`，并新增 `POST /api/v2/chat` + `GET /api/v2/health`，与 v1 端点共存；
3. 把同步的 `run_multi_agent()` 包进 `asyncio.to_thread()`，避免阻塞事件循环；补 14 个集成测试。

结果：74/74 测试通过，v1 不回退，v2 从「框架孤儿」变成可调用的生产路径。

这个例子说明：**Agent 可以并行写模块，但整合需要一个明确的 owner。** 没有整合，再漂亮的模块也只是孤儿。

### 3.6 协作经验

- **Agent 擅长边界清晰、可验收的工程任务**：写一个 wrapper、补一组测试、做一次迁移；产品判断和整合必须由人负责。
- **契约比自由发挥重要**：issue / OpenSpec / task table 让 agent 知道「做什么、不做什么、怎么验收」。
- **commit prefix / Co-Author 让贡献可追溯**：git history 不只是代码历史，也是团队记忆。
- **并行需要 disjoint write scopes**：否则多个 agent 会改同一处，合并成本飙升。
- **issue 关闭权属于 owner**：Vega 完成 #1 的实现，但明确不写 `Closes #1`；这种“克制”比自动关闭更可信。
- **push 时间由人控制**：本地 commit 不等于上线；`COLLAB_SOP` 规定 push 需要 Arthur 批准。
- **内部材料不入库**：调研笔记、内部 SOP 不放进公开仓库；公开仓库只保留可复用的内容。
- **「更多 Agent」不等于更强**：清晰边界 + 一个 owner，比堆 agent 更有效。
- **虚拟团队不是组织图，而是工作流**：human as tech lead / product owner，agents as specialized engineers，git as shared memory。

---

## 四、项目用法与介绍

> 前面是复盘；这一节才是“怎么用”。

### 4.1 这个项目是什么

IntelliView 是一个开源的 AI 面试教练。它的核心不是「再陪你聊一场」，而是把面试变成一个**可积累的训练闭环**：

- **模拟面试**：五维 1-10 评分（技术深度 / 表达 / 逻辑 / 项目 / 岗位匹配）
- **错题卡**：评分 ≤6 的题自动入卡，记录丢分点与参考答案要点
- **间隔重测**：1 → 3 → 7 → 14 天，重考的是**变体题**（换场景 / 换数字 / 反着问），60 秒限时
- **数据沉淀**：面试档案 + 用户画像 + 高频弱点 + 进步曲线
- **报告卡**：自包含 HTML，雷达图 + 维度条 + 趋势线 + 逐题明细 + 教练建议

13 个开源岗位题包（Java / Go / Python / 前端 / 算法 / ML / 产品 / 英文行为面，以及 AI 工程方向：Agent 系统设计 / AI Coding / Agent 评测 / RAG 语义层）。
三种运行方式：MCP（Claude / Cursor / Codex）、CLI、QwenPaw 插件。数据 100% 本地 JSON，不上传任何服务器。

### 4.2 为什么不是「又一个 AI 模拟面试 wrapper」

| | 普通 AI 面试 wrapper | IntelliView |
|---|---|---|
| 记忆 | 聊完即散 | 答错/低分题自动进**错题卡**，1→3→7→14 天间隔重复 |
| 重测 | 原题重问 | **换场景 / 换数字 / 反着问**，防背答案 |
| 压力模拟 | 无 | **60 秒限时**一次成稿 |
| 数据 | 无 | 面试档案 + 用户画像 + 高频弱点 + 进步曲线 |
| 报告 | 一段文字 | 自包含 **HTML 报告卡**：雷达图 + 维度条 + 趋势线 + 逐题明细 |
| 定制 | 泛泛而问 | 粘贴 JD 生成题库，**或一条命令启用开源岗位包** |
| 运行时 | 单一 | **QwenPaw 插件 / MCP / CLI**（任何 Agent，或只用终端） |

### 4.3 训练闭环

```text
模拟面试（五维 1-10 评分：技术深度 / 表达 / 逻辑 / 项目 / 岗位匹配）
   └─ 评分 ≤6 的题 ──→ 🃏 错题卡（丢分点 + 参考答案要点）
                          └─ 次日到期，每次对话自动催练
                                └─ ⚡ 3 分钟特训：换角度出题 + 60 秒限时
                                      ├─ 通过 → 间隔升级 3/7/14 天（连续 3 次 = 掌握）
                                      └─ 失败 → 明日重测
面试结束 ──→ 💾 档案（sessions/ JSON+MD）+ 🧑‍💼 画像 + 📊 HTML 报告卡
```

### 4.4 架构：一个引擎，多个运行时

```text
intelliview-plugin/
├── intelliview_core.py            # 核心引擎：档案/画像/错题/题库/报告（零 SDK 依赖）
├── __init__.py                    # intelliview 包（所有运行时共享同一引擎）
├── main.py                        # QwenPaw 适配器（注册技能/钩子/9 工具）
└── skills/intelliview/SKILL.md    # 8 种面试模式与评分锚点
mcp_server.py                      # MCP 适配器（Claude / Cursor / Codex…）
cli.py                             # CLI 适配器（pip install 后得到 intelliview 命令）
pyproject.toml                     # 打包 + 命令行入口 + [cli]/[mcp] 可选依赖
questions/                         # 开源题库（一个 JSON = 一个岗位，PR 友好）
docs/assets/                       # 演示 GIF + 报告卡截图
```

核心引擎不知道宿主是谁：QwenPaw 与 MCP 各自注入满足鸭子类型的 `context`（storage / logger / media），所有状态落盘本地 JSON。

### 4.5 数据模型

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

写入是原子的（`tmp` + `os.replace`）；损坏的 JSON 会先备份为 `*.corrupt-<timestamp>`，再按空数据处理。

### 4.6 报告卡

报告卡是一个**自包含 HTML**：暖色纸张 + 衬线标题 + 成绩印章的 editorial scorecard，包含：

- 综合分与 A/B/C/D 等级；
- 线稿雷达图 + 维度条；
- 亮点 / 待攻克；
- 历史进步曲线；
- 逐题明细与 transcript；
- 教练建议。

没有外部字体、脚本或网络请求；可以直接归档、打印，或发给面试官。

### 4.7 13 个开源题包

岗位包放在 [`questions/`](./questions/README.md)：一个 JSON 文件 = 一个岗位（8-12 题，含追问与难度）。一条命令导入并激活，之后模拟面试按题库出题，答错的题照常进错题本：

```powershell
intelliview bank list                  # 13 个开源岗位包（AI 工程 / 通用技术）+ 自定义包
intelliview bank show backend-python   # 预览
intelliview bank use backend-python    # 导入并激活
python cli.py bank validate questions  # 贡献者自检
```

不想发 PR 也行：把 JSON 丢进 `~/.intelliview/question_packs/` 就会被发现。
题包格式与质量要求见 [`questions/README.md`](./questions/README.md) + [JSON Schema](./questions/question-pack.schema.json)。

### 4.8 快速开始

#### 60 秒预览（不需要 API Key）

```powershell
git clone https://github.com/MM-arthur/IntelliView.git
cd IntelliView
pip install .
intelliview demo        # 写入演示面试档案 + 错题卡 + 渲染 HTML 报告卡
```

![HTML 报告卡](docs/assets/report-card.png)

#### 方式 A：MCP（任何 MCP 客户端）

```powershell
git clone https://github.com/MM-arthur/IntelliView.git
cd IntelliView
pip install ".[mcp]"
```

在 Claude Desktop / Cursor / Codex 的 MCP 配置中加入：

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

然后直接对 Agent 说：**“来一场模拟面试”**、**“错题重测”**、**“按这个 JD 面我”**。
面试数据默认存 `~/.intelliview`（可用 `--data-dir` 改）。

#### 方式 B：CLI（不需要任何 Agent 宿主，有终端就行）

```powershell
git clone https://github.com/MM-arthur/IntelliView.git
cd IntelliView
pip install ".[cli]"     # LLM 命令需要 OpenAI SDK；demo 仍然免 key
set INTELLIVIEW_API_KEY=sk-...
intelliview              # 自由聊天（默认命令）
intelliview interview    # 一场完整模拟面试
intelliview drill        # 今天的错题特训
intelliview profile      # 用户画像（免 LLM，直读本地 JSON）
intelliview cards        # 查看错题本
intelliview history      # 进步曲线
intelliview bank use backend-python   # 启用开源题库（岗位包）
```

支持任意 OpenAI-compatible 端点：

```powershell
set INTELLIVIEW_BASE_URL=https://你的端点/v1
set INTELLIVIEW_MODEL=你的模型
```

LLM 命令默认**流式输出**（含 function calling），退出时把完整对话保存到
`<数据目录>/transcripts/chat-<id>.json` + `.md`，面试原话不再随终端关闭而丢失。可调项：

```powershell
intelliview interview --no-stream          # 终端 / 端点不支持流式时
intelliview interview --no-transcript      # 不保存对话原文
intelliview interview --max-context-tokens 16000   # 小上下文模型：超出预算时按整轮省略更早对话
                                           # （system 与你的第一条消息始终保留），而不是直接 400
```

#### 方式 C：QwenPaw 插件

```powershell
pip install qwenpaw
qwenpaw init --defaults
qwenpaw plugin install ./intelliview-plugin
qwenpaw          # TUI，或 qwenpaw app 走 Web 控制台
```

### 4.9 测试 / CI / 打包

- `pytest`：56 个用例（引擎 / 存储 / CLI / MCP 端到端）
- `ruff check cli.py mcp_server.py intelliview-plugin tests`
- CI：Ubuntu + Python 3.12，ruff → pytest → 题包校验 → 入口冒烟
- 打包：`python -m build` + `twine check` 通过；`pip install ".[cli,mcp]"` 可用

### 4.10 项目结构

```text
.
├── cli.py                        # CLI 适配器
├── mcp_server.py                 # MCP 适配器
├── intelliview-plugin/           # 引擎 + QwenPaw 适配器
│   ├── intelliview_core.py       # 零 SDK 核心引擎
│   ├── main.py                   # 插件注册
│   └── skills/intelliview/SKILL.md
├── questions/                    # 13 个开源岗位包 + JSON Schema
├── tests/                        # 56 个用例
├── docs/assets/                  # demo GIF + 报告卡截图 + 社交预览
├── pyproject.toml                # 打包 + console scripts
├── ARCHITECTURE.md               # 当前架构与数据模型
├── ROADMAP.md                    # 原始方向（维护模式下作为记录）
└── CHANGELOG.md                  # 完整版本史 + 架构演化附录
```

### 4.11 贡献 / 支持 / License / 链接

#### 贡献

- **题库贡献**：在 [`questions/`](./questions/README.md) 加一个岗位包——Schema、校验器、PR checklist 都已就绪
- **代码贡献**：`pip install -e ".[cli,mcp,dev]"` 后跑 `pytest` 与 `ruff check`；CI 在 Ubuntu 上跑同一套
- 从 [`good first issue` 标签](https://github.com/MM-arthur/IntelliView/labels/good%20first%20issue) 开始
- 提 PR 前先读 [`CONTRIBUTING.md`](./CONTRIBUTING.md)；架构说明见 [`ARCHITECTURE.md`](./ARCHITECTURE.md)
- 引擎与适配器边界清晰，欢迎新的运行时适配器（Telegram / 微信 / Slack…）

#### 支持这个项目

如果 IntelliView 帮到了你的面试准备，点个 **Star** 就是对作者最大的支持——这也是
其他求职者能找到它的唯一信号。提 Issue、贡献题包，更是求之不得。

#### License

[MIT](./LICENSE) © MM-arthur

#### 项目链接

[`CHANGELOG.md`](./CHANGELOG.md) · [`ROADMAP.md`](./ROADMAP.md) ·
[`SECURITY.md`](./SECURITY.md) · [`CODE_OF_CONDUCT.md`](./CODE_OF_CONDUCT.md) ·
[MIT License](./LICENSE)

---

## 五、致谢与协作记录

这个项目最特别的地方，是它记录了一段「一个人 + 多个个人 Agent」的协作实验：

| 成员 | 加入 | 贡献 |
|---|---|---|
| **Arthur**（仓库所有者） | — | 产品方向、密钥、需求把控、评审与合并 |
| **Claude Code** | 早期 | v1 核心：11 节点图、RAG、语音/OCR、UI |
| **Nova**（OpenClaw） | 2026.04 | SqliteSaver 持久化、意图路由、Docker、MCP 工具系统、v2 生产接线 |
| **Vega**（Hermes Agent） | 2026.06 | 多 Agent v2、Send API、14 工具并行、OpenSpec |
| **MiniMax / GLM** | 早期 / 2026.11 | 模型与插件化、引擎抽离 |

**Arthur · Claude Code · Nova · Vega · MiniMax · GLM**

> 项目停在 v0.9.0，但这条演化线没有白走：
> 从「什么都要自己写」，到「只写别人写不了的」——这大概是这个项目最值得留下的一句话。
