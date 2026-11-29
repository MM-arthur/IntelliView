## 变更说明

<!-- 题库 PR：改了哪个岗位包 / 新增了什么岗位 -->

### 题库 PR Checklist（改了 questions/ 必勾）

- [ ] 通过 `python cli.py bank validate questions/xxx.json`
- [ ] `id` 全局唯一（小写/数字/连字符）
- [ ] 题量 8-12，且 easy / medium / hard 三档都有
- [ ] 每题都有 `follow_up`，且追问有区分度（能挖出知识边界，不是背诵检查）
- [ ] 没有 LeetCode 原题或某公司泄露面经
- [ ] 更新了 `questions/README.md` 的包列表（如有新增包）

### 代码 PR Checklist

- [ ] `pip install ".[cli,mcp,dev]"` 后本地跑过 `pytest` 与 `ruff check .`（CI 会跑同一套）
- [ ] 引擎保持零 SDK 依赖；适配器改动不引入宿主知识
- [ ] 若改了 `intelliview_core.py` 的 `__version__`，同步更新 `pyproject.toml` / `plugin.json` / `CHANGELOG.md`（有测试守护）
