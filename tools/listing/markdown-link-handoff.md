# Markdown链接核对 · WorkBuddy 上架资料

**本地自测通过；WorkBuddy 桌面未测；未提审/未发布。**

| 字段 | 内容 |
|---|---|
| 类型/版本 | Expert · markdown-link-handoff · 1.0.1 |
| 展示名（中 / 英） | Markdown链接核对 / Markdown Handoff Link Reviewer |
| 职业（中 / 英） | Markdown 本地引用与交付核对 / Markdown Reference and Handoff Review |
| 专家行业分类 | 10-ProjectQuality · 项目质量；包内规范与 Agent 字段一致。 |
| 服务类目 | 建议 工具 → 办公；未核后台实际表单、主体或三级项。 |
| 角色与行业 | 文档负责人、研发交付、内部培训、项目资料维护；跨行业 Markdown 文件与仓库文档。 |
| 触发 | 移动 Markdown 后检查链接 / 看本地图片引用 / 交付前找断链。 |
| 输入 / 输出 | 一个真实根目录、明确列出的 1–12 份 UTF-8 Markdown → 本地 Markdown 和 JSON 报告；仅文件编号、行块、类别、状态与覆盖。 |
| 权限和依赖 | 只读取指定源文档及用于核对的本地目标元数据，写根外新结果目录；Python 3.10+ 固定依赖；无外链打开、账号、连接器、OCR、云上传、文件重命名与改写。 |
| 头像 / 素材 | [同包原创 PNG 512×512](assets/markdown-link-handoff.png)；[合成输出预览](../qa/markdown-link-handoff/expected/report.md)。封面、演示截图、后台额外字段未核。 |
| 验收 | 最终 ZIP 47 项合成验收；桌面或市场未运行。 |

**中文短描述**：核对 Markdown 交付中的本地链接、图片和路径写法，标出缺失或未核位置，不联网也不改原件。

**英文短描述**：Review local Markdown links and image paths before handoff. Flag missing files, inconsistent casing, and unchecked items without network access or source edits.

**中文长描述**：把要交接的 Markdown 和附件放在一个明确的本地根目录。只核对用户点名的文件，找出本地图片及链接的路径缺失、命名错配、目录类型、越界及覆盖缺口。报告只写文件号与行块，不从目录猜源、不连网站、不打开目标、不改文件。即使路径存在，也不能推断锚点、图片显示或页面正常。

**英文长描述**：Review the Markdown files you explicitly select under a local handoff root. The report separates existing paths, missing targets, mismatched names, and unchecked items by document and block. It does not publish, render, follow links, modify sources, or include their content and destination values.

**标签**：Markdown 交付 / 本地相对路径 / 图片引用核对。

## 三条快捷提示（首条也是默认提示）

1. 跑自带的合成交付目录，只告诉我哪些行块的路径缺失、写法不一致或没有检查。
2. 核对刚搬到手册目录的两个 Markdown，只查我点名的文件和本地相对路径，不贴原文。
3. 复核这份 Markdown 的本地图片和参考链接，跳过网站、锚点和符号链接，不改文件。

- [专家 ZIP](../../experts/markdown-link-handoff/markdown-link-handoff-1.0.1.zip)
- [同级使用说明](../../experts/markdown-link-handoff/README.md)
- [验收说明、脚本、样例与预期](../qa/markdown-link-handoff/README.md)
- [类目规范总表](README.md)

本版修复上传名称上限：中文显示名用 `Markdown链接核对`（12 字，含英文）。包内代理、市场资料与召唤名称一致；平台旧版拒绝的字段已在最终 ZIP 复核，新版实际上传解析/审核仍须另验。
