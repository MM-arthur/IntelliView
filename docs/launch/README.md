# IntelliView v0.9.0 发布清单

> 目标：7 天内把「0 曝光」变成「可测量的曝光」。Star 是滞后指标，先看访问量，再看转化。
> 本文件是维护者操作手册；对外文案见同目录的 `release-notes-v0.9.0.md`、`english-posts.md`、`directories.md`。

## 0. 现状（2026-12-05 实测）

| 指标 | 值 | 说明 |
|---|---|---|
| Stars | 1 | 基本只有自己 |
| Forks | 0 | — |
| GitHub Releases | 0 | tag `v0.9.0` 已推，但没有 Release 页 |
| Topics | 0 | GitHub 话题页不收录，搜索权重极低 |
| Discussions | 关闭 | 少一个留存入口 |
| PyPI | 404 | `pip install intelliview` 装不了 |
| 外部索引 | 0 | 搜索项目名 / 描述没有相关结果 |

**结论：这不是产品问题，是分发问题。** GitHub 不会自动推荐新仓库；1 star 是「零曝光」的正常结果，不是市场对项目的差评。

## 1. 只有你能做的 15 分钟（账号操作）

按顺序做完这一节，仓库才像一个「可以转发」的项目。

### 1.1 GitHub Release（2 分钟）

- 打开 <https://github.com/MM-arthur/IntelliView/releases/new?tag=v0.9.0>
- Title 填 `IntelliView v0.9.0 — the interview coach that remembers your mistakes`
- 正文粘贴 [`release-notes-v0.9.0.md`](./release-notes-v0.9.0.md)
- 勾选 `Set as the latest release`，Publish

### 1.2 Topics（1 分钟）

- 回到仓库首页，点右侧 **About** 旁边的 ⚙️
- 粘贴以下 topics（回车逐个添加，最多 20 个）：

```text
interview
mock-interview
ai-agent
mcp
llm
spaced-repetition
question-bank
anki
career
job-interview
claude
cursor
openai
python
local-first
```

- 顺手把 **Website** 设为仓库地址；没有独立官网就留空

### 1.3 Discussions（30 秒）

**Settings → General → Features →** 勾选 **Discussions**。

### 1.4 Social preview（1 分钟）

**Settings → General → Social preview →** 上传 `docs/assets/social-preview.png`。
这是链接在 X / LinkedIn / Telegram 里的预览图，1280×640。

### 1.5 关掉有风险的 Dependabot PR（1 分钟）

- 关闭 <https://github.com/MM-arthur/IntelliView/pull/9>：它把 `mcp` 放宽到 `<3`，会装到 2.x；2.x 把 `FastMCP` 改名为 `MCPServer`，MCP 服务会直接坏。
- 关闭 #6 / #7：旧 CI 矩阵的失败记录；当前 CI 不用这两个 action，等 PyPI 发布时再一起升级。
- #5 / #8 是 `checkout` / `setup-python` 的大版本升级，可合并也可先忽略，不是增长杠杆。

### 1.6 PyPI（10 分钟，强烈建议）

没有 PyPI，小红书来的用户装不上，物料再好也白搭。

```powershell
pip install -U build twine
python -m build
twine check dist/*
twine upload dist/*
```

- 没有账号：注册 <https://pypi.org/account/register/>，创建 API token（首次用 `entire account` scope）
- 上传用户名填 `__token__`，密码填 token
- 发完在干净环境验证：

```powershell
pip install intelliview
intelliview demo
```

- 之后 README 的安装命令可以从 `git clone + pip install .` 改成一行 `pip install intelliview`
- 如果走 GitHub trusted publishing：先在 PyPI 项目里配置 publisher，再给仓库设 `PYPI_PUBLISH=true`。`release.yml` 已加开关，默认只构建不发布，不会红。

### 1.7 三个 good first issue（5 分钟）

现在 README 写了 good first issue，但仓库 0 issue。开 3 个真实的：

- 为某个题包补 2 道追问（标注题包）
- 新增一个运行时适配器（Telegram / WeChat）
- 报告卡打印样式修复

每个都写清楚「做什么 / 验收标准 / 相关文件」，打 `good first issue` 标签。

## 2. 7 天发布节奏

> 不要一天发完所有平台。每个平台都要「原生内容」，不是同一段链接复制 10 遍。

| 时间 | 动作 | 物料 |
|---|---|---|
| Day 0 | 完成第 1 节；PyPI 发布 | 本文件 |
| Day 1 | CSDN 长文（架构演化故事） | `.screenshots/promo/csdn-article.md` |
| Day 1 | 小红书 6 图 + 文案，评论区置顶链接 | `.screenshots/promo/xhs-copy.md` + `xhs/` |
| Day 2 | 掘金 / 知乎 同步长文（改标题，别原样搬） | CSDN 文改写 |
| Day 2 | 提交 HelloGitHub、阮一峰周刊 | [`directories.md`](./directories.md) |
| Day 3 | Show HN + r/LocalLLaMA | [`english-posts.md`](./english-posts.md) |
| Day 3 | Product Hunt Upcoming | 同上 |
| Day 4 | awesome-mcp-servers PR + mcp.so / glama / Smithery | [`directories.md`](./directories.md) |
| Day 5 | 20 条定向私信（面试博主 / CS 学长 / 职业教练） | 见 2.2 |
| Day 6–7 | 回收数据，决定第二轮 | 第 4 节 |

### 2.1 CSDN / 小红书

- 物料已经写好，直接发；不要继续改文案。
- CSDN：封面用 `docs/assets/social-preview.png`，正文配 `demo.gif` + `report-card.png`。
- 小红书：图片顺序 `01-cover → 02-pain → 03-report → 04-loop → 05-bank → 06-cta`；正文不能带外链，链接放评论区并置顶。
- 发布后 48 小时每条评论都回；前 10 条评论决定会不会进下一波流量池。

### 2.2 20 条定向私信

不要群发「求 star」。模板：

> 做了个开源面试教练，核心是答错的题自动变错题卡、1/3/7/14 天变体重测。看了你关于 XX 的内容，觉得你可能会有兴趣，想听听你会怎么挑题 / 怎么练。GitHub：...

目标：10 条真诚回复 > 100 个冷启动 star。

## 3. 物料索引

| 文件 | 用途 | 是否入库 |
|---|---|---|
| `release-notes-v0.9.0.md` | GitHub Release 正文 | 是 |
| `english-posts.md` | Show HN / Reddit / PH / dev.to | 是 |
| `directories.md` | awesome-mcp-servers / HelloGitHub / 阮一峰 / MCP 目录 | 是 |
| `.screenshots/promo/csdn-article.md` | CSDN 长文 | 否（首发后再入库） |
| `.screenshots/promo/xhs-copy.md` | 小红书文案 | 否 |
| `.screenshots/promo/xhs/*.png` | 小红书 6 图 | 否 |
| `docs/assets/social-preview.png` | 社交预览 / CSDN 封面 | 是 |
| `docs/assets/demo-en.gif` / `demo.gif` | 英文 / 中文演示 | 是 |

## 4. 数据回收：怎么判断下一步

发布后 48 小时和第 7 天各记一次：

| 指标 | 在哪看 | 健康 | 不健康 |
|---|---|---|---|
| GitHub 14 天访问量 | Insights → Traffic | > 100 | < 30 |
| 流量来源 | 同上 | 有 2–3 个稳定来源 | 只有 direct |
| Star 转化 | stars / views | 3–10% | < 1% |
| PyPI 下载 | pypistats.org/packages/intelliview | 有自然下载 | 0 |
| 帖子阅读 / 互动 | 平台后台 | 完播 / 收藏 > 5% | 没人看 |

判断：

- **访问量 = 0**：分发失败，继续发渠道，不要改代码。
- **访问量 > 0，star < 1%**：README 首屏 / 安装摩擦问题，改首屏。
- **有 star，没 issue / PR**：社区入口没打通，补 good first issue。
- **有 issue / PR**：进入贡献者飞轮，这时候再加功能。

## 5. 不要做的事

- 不要买 star / 互 star / 刷榜：GitHub 能识别，且会永久损害可信度。
- 不要同一天把所有平台发完：算法判 Spam。
- 不要只丢链接：每个平台都要原生内容。
- 不要在这 7 天里继续加功能：现在的瓶颈不是功能。
- 不要因为 1 star 否定项目：这是曝光问题，不是产品问题。
