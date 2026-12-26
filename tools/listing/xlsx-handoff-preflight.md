# Excel 发出前检查 · WorkBuddy 上架资料

> 独立入口已下架。请使用 [文件发出前查漏件和隐藏信息](../../experts/office-handoff-auditor/README.md)。此处保留历史验收资料。

**本地自测通过；WorkBuddy 桌面未测；已下架。**

| 字段 | 内容 |
|---|---|
| 类型/版本 | Skill · xlsx-handoff-preflight · 1.0.0 |
| 显示名（中/英） | Excel 发出前检查 / Excel Handoff Preflight |
| 服务类目 | 建议工具 → 办公；官方公开类别存在，未核后台。无专家行业 ID。 |
| 角色/行业 | 项目资料经办、行政、采购、财务报送；通用表格材料交付。 |
| 触发 | Excel 发出前检查 / 查隐藏工作表 / 看批注和对外链接在哪里。 |
| 输入/输出 | 明确指定的普通本地 XLSX → Markdown 与 JSON；文件/表编号、位置、指纹。 |
| 依赖/权限 | Python 3.10+（标准库）；指定文件只读、新目录写出；不开连接器、外链、视频或 Office，不修改或外发。 |
| 图标/素材 | [原创方形 512×512 可选 PNG](assets/xlsx-handoff-preflight.png)、[合成报告](../qa/xlsx-handoff-preflight/expected/report.md)。市场是否需其它封面与后台规格未核。 |
| 验收 | 36 项最终 ZIP 合成测试通过；未接触业务数据、桌面未实测。 |

**中文短描述**：只读检查 XLSX 的隐藏表、行列、批注位置和外部引用，不输出原文或修改工作簿。

**长描述**：在共享 XLSX 前，按文件和表原始位置标记隐藏与深度隐藏的工作表、隐藏行列、传统备注和线程批注、外部引用、连接及嵌入结构；区分需复核、部分和未完成。只写本地报告，不更改工作簿，不打开外链，不提取值、公式或批注正文，不能代替文档检查器或脱敏审核。

## 示例

1. 跑内置合成 XLSX，告诉我发送前要检查哪些位置，不修改文件。
2. 只检查我点名的工作簿，列出隐藏行列与备注位置，不显示表名、单元格值或批注内容。
3. 检查这些 XLSX 是否声明外部链接或数据连接，不打开、不更新、不发送。

- [技能 ZIP](../../skills/xlsx-handoff-preflight/xlsx-handoff-preflight-1.0.0.zip)
- [相邻使用说明](../../skills/xlsx-handoff-preflight/README.md)
- [验收步骤及合成样例](../qa/xlsx-handoff-preflight/README.md)
- [类目规范总表](README.md)
