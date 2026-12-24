# Markdown链接核对 · WorkBuddy 上架资料

**1.1.0 本地自测通过；桌面未测；新版未提审/未发布。**

| 字段 | 内容 |
|---|---|
| 名称 | Markdown链接核对 / Markdown Handoff Link Reviewer |
| 类目 | 10-ProjectQuality · 项目质量；建议工具 → 办公，后台未核。 |
| 角色 | 文档负责人、研发交付、内部培训、项目资料维护 |
| 输入 / 输出 | 一个明确本地根、1–12 份点名 Markdown，根外新 Markdown + JSON，按小节及链接块给证据。 |
| 权限 | Python 3.10+ 内置固定 MIT 依赖，无外网、账号及连接器。默认只读，仅用户明确授权时注释写回其指定源。 |
| 头像 | [原创 PNG 512×512](assets/markdown-link-handoff.png) |
| 验收 | 最终 ZIP 双环境各 63 项；同样本锚点状态 0/5 → 5/5，小节 0/3 → 3/3，写回 0 → 5，未测实际桌面。 |

**中文短描述**：核对 Markdown 本地链接、图片和标题锚点，按小节列覆盖与异常，可经授权写回状态。

**英文短描述**：Check local Markdown links, images and heading anchors, summarize section coverage, and annotate explicitly authorized files.

**长描述**：确定用户指定的交付根和文档，检查本地路径、受支持的标题锚点和小节覆盖；分别列事实、未核及方法。默认不动原件、不访问网站；明确授权的单份 Markdown 可在对应块后添加核对注释，原链接与标题不改。不保证实际页面可打开或图片可显示。

## 3 条快捷提示
1. 跑自带的合成交付目录，只告诉我哪些行块的路径缺失、写法不一致或没有检查。
2. 核对刚搬到手册目录的两个 Markdown，只查我点名的文件和本地相对路径，不贴原文。
3. 核对我指定文档的路径和标题锚点，按小节统计已核、部分检查、未核；默认只生成报告。

- [专家 ZIP](../../experts/markdown-link-handoff/markdown-link-handoff-1.1.0.zip)
- [同级使用说明](../../experts/markdown-link-handoff/README.md)
- [验收](../qa/markdown-link-handoff/README.md)
- [固定基准](../qa/markdown-link-handoff/review-benchmark/README.md)
- [类目总表](README.md)
