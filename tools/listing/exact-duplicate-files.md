# 同内容重复文件定位 · WorkBuddy 上架资料

> 不单独提报。请使用 [文件查重、改名与分类整理](../../skills/rename-plan-preflight/README.md)。此处保留历史验收资料。

**本地自测通过；WorkBuddy 桌面未测；未提审/未发布。**

| 字段 | 内容 |
|---|---|
| 类型/版本 | Skill · exact-duplicate-files · 1.0.0 |
| 显示名（中 / 英） | 同内容重复文件定位 / Exact Duplicate File Finder |
| 服务类目 | 建议工具 → 办公；实际主体、三级类目和后台表单待核。Skill 不填专家行业编号。 |
| 角色/行业 | 行政档案、项目交付、资料整理、个人备份；适用于跨行业文件整理。 |
| 触发 | 找完全相同的文件／区分同内容副本与硬链接／整理资料前核对。 |
| 输入/输出 | 一个明确的本地根、最多512项文件相对路径 JSON → 新本地目录中的编号 JSON 和 Markdown。 |
| 权限/依赖 | Python 3.10+ 标准库；读取明确选择的普通文件与本地清单，写新报告目录；不联网、修改原件、读取私人账号或自动清理。 |
| 头像/素材 | [原创 512×512 PNG](assets/exact-duplicate-files.png)；[演示报告](../qa/exact-duplicate-files/expected/report.md)。额外封面或截图、正式主体字段未核。 |
| 验收 | 最终 ZIP 31 项本地合成测试，Linux Python 3.12/3.13 各通过，桌面未测。 |

**中文短描述**：仅核对明确指定的本地文件，用完整哈希和逐字节比较定位同内容组，区分硬链接等同一文件入口，不删除原件。

**英文短描述**：Find byte-identical files in an explicit local selection, distinguish aliases of the same file, and make no source changes.

**中文长描述**：备份、资料整理或项目交接前，只针对用户确认清单的本地文件，使用完整 SHA-256 和逐字节核对生成同内容组，明确区分同一身份的额外入口及不可核项。只写匿名新报告，不扫描全盘、不上传、不删除或估算释放空间。

**英文长描述**：Compare an explicit selection of local regular files by complete SHA-256 and byte equality. Separate independently identified copies, aliases of the same file, and unchecked entries. Write an anonymous local report; never delete, move, link, or upload source files.

## 合成示例与触发语

1. 跑内置重复文件样例，告诉我哪些文件内容相同，哪些只是同一文件的另一入口，哪些还没核对。
2. 核对我确认的文件清单，找出完全相同的副本，忽略文件名和时间，不改动原件。
3. 整理资料前，按完整内容找重复组，保留缺失、链接、权限异常等待核项，不算可释放空间。

- [Skill ZIP](../../skills/exact-duplicate-files/exact-duplicate-files-1.0.0.zip)
- [同级使用说明](../../skills/exact-duplicate-files/README.md)
- [验收脚本和方法](../qa/exact-duplicate-files/README.md)
- [类目规范总表](README.md)
