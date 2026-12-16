# 方案汇报 PPT 制作专家 · WorkBuddy 上架资料

**本地自测通过；WorkBuddy 桌面未测；未提审/未发布**。供后续填写，未操作市场后台。

| 字段 | 内容 |
|---|---|
| 资产与版本 | Expert · decision-brief-deck · 1.0.0 |
| 展示名（中/英） | 方案汇报 PPT 制作专家 / Decision Brief Deck Creator |
| 职业（中/英） | 项目决策汇报制作 / Project Decision Presentations |
| 专家行业分类（包内） | `10-ProjectQuality`（项目质量）；官方公开规范未列此 ID 子类目。 |
| 服务类目（建议） | 工具 → 办公；公开表未给三级类目，未核实后台。 |
| 适用角色与行业 | 项目经理、运营负责人、产品负责人及评审经办人；项目管理、运营、产品等跨行业内部评审。 |
| 触发语 | 方案评审 PPT / 管理层决策汇报 / 图表和事实保留来源。 |
| 运行条件 | 本地 Python 3.10+ 与 python-pptx 1.0.2；建议 Noto Sans CJK SC；可选 PDF 需本机 LibreOffice，不用额外 API Key。 |
| 输入／输出 | 确认简报 JSON、可选同口径指标 CSV；输出可编辑 PPTX、检查报告和可选 PDF。 |
| 权限 | 只读明确材料，只写新本地目录。无连接器，不跟外链、不上传、不发送；宿主模型处理与留存另外评估。 |
| 头像及素材 | [原创 512×512 PNG](assets/decision-brief-deck.png)，与包内头像同文件。[合成 PDF](../qa/decision-brief-deck/preview/brief.pdf) / [可编辑样例](../qa/decision-brief-deck/preview/brief.pptx) 不是桌面后台截图。其它封面尺寸和必填项待核。 |
| 验收 | 最终 ZIP 34 项通过，合成稿 7 页实际本地渲染逐页检查。未实测桌面导入或召唤。 |

**中文短描述**：把零散资料整理成有来源的评审简报，生成可编辑的演示文稿与检查报告，缺失数据标为待确认。

**英文短描述**：Turns confirmed material into editable presentation slides with source references and a QA report. Marks missing numbers for confirmation.

**长描述**：为项目、试点或方案评审制作可编辑决策 PPT：围绕一项明确决策组织已确认的事实、同口径指标和拟议行动。事实与图表数值保留来源，缺值列待确认，不估填或混用口径。生成本地 PPTX 和检查报告，可选本地 PDF。不验证源材料真实性，不修改已有 PPT，不做复杂设计或外发。

## 快速提示词

1. 用内置合成样例生成评审 PPT，保留可编辑图表，把缺数据的西区队列标为待确认。
2. 按我明确指定的已确认简报和指标表制作决策 PPT；有口径冲突先问我。
3. 先列出做这次评审 PPT 还缺哪些决策、指标和来源，不要生成或上传文件。

标签：可编辑PPT、项目评审、数据溯源。初始提示与第 1 条一致。

- [专家 ZIP](../../experts/decision-brief-deck/decision-brief-deck-1.0.0.zip)
- [使用指南](../../experts/decision-brief-deck/README.md)
- [本地验收脚本与预览](../qa/decision-brief-deck/README.md)
- [官方类目与上架规范总表](README.md)
