# PDF 发出前检查 · WorkBuddy 上架资料

> 独立入口已下架。请使用 [文件发出前查漏件和隐藏信息](../../experts/office-handoff-auditor/README.md)。此处保留历史验收资料。

**本地自测通过；WorkBuddy 桌面未测；已下架。**

| 字段 | 内容 |
|---|---|
| 类型/版本 | Skill · pdf-handoff-preflight · 1.0.0 |
| 显示名（中/英） | PDF 发出前检查 / PDF Handoff Preflight |
| 服务类目 | 建议工具 → 办公；官方类目公开，实际后台未核。Skill 不填专家行业 ID。 |
| 角色/行业 | 项目资料经办、采购、行政、运营、客户交付；适用于合同、报价、交接场景。 |
| 触发 | PDF 发出前检查 / 看 PDF 批注 / 查附件标记 / 标出疑似图像页。 |
| 输入/输出 | 最多六份明确指定的普通本地 PDF → Markdown 与 JSON；文件号、页号、结构标记、覆盖说明和 SHA-256。 |
| 依赖/权限 | Python 3.10+ 与已准备的 `pypdf==7.4.2`；只读点名文件，只写新目录。无连接器、上传、联网、相机、OCR、文件改写或附件执行。 |
| 图标/素材 | [原创 512×512 可选 PNG](assets/pdf-handoff-preflight.png)、[合成检查报告](../qa/pdf-handoff-preflight/expected/report.md)。正式封面、截图和后台必填要求待核。 |
| 验收 | 42 项最终 ZIP 合成用例通过；桌面未实测。 |

**中文短描述**：在合同、报价或项目交接前，只读找出 PDF 附件标记、批注和疑似图像页，标明未检查范围。

**英文短描述**：Check local PDFs before handoff for attachment declarations, annotations, image-resource page candidates and coverage gaps.

**长描述**：在合同、报价或项目 PDF 交接前，对明确点名的本地原件做第一遍结构预检：查看附件/关联文件声明、批注位置和疑似图像页，明确部分或未完成检查。只写本地 Markdown 与 JSON，不读取正文、打开附件或链接，不做 OCR、修改原件或外发，不能用作脱敏或安全证明。

## 可直接复制的三组示例

1. 用「PDF 发出前检查」跑内置合成 PDF，只在新目录生成报告，不显示附件名或批注原文。
2. 检查我点名的本地 PDF，按页列出评论或批注及附件标记，不打开附件、链接或原文。
3. 标记这几份 PDF 的疑似图像页；把损坏、加密或未核的文件分开列，不做 OCR。

- [技能 ZIP](../../skills/pdf-handoff-preflight/pdf-handoff-preflight-1.0.0.zip)
- [同级使用说明](../../skills/pdf-handoff-preflight/README.md)
- [运行命令、合成样例与预期](../qa/pdf-handoff-preflight/README.md)
- [类目与字段总表](README.md)
