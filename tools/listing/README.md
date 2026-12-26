# WorkBuddy 上架资料 · D 系列

本页汇总已经归档的 Skill 与专家的展示、分类和验收信息。发布状态按账号与版本记录在 [index.json](../../index.json) 的 release 字段。下表记录离线测试。旧版验收记录只反映测试当时的状态。

[五项企业版提审记录](../maintenance/review-20261226.md) · [WorkBuddy 解包演示验收](../candidates/workbuddy/试用验收.md)

| 资产 | 类型 | 本地自测 | 上架资料 |
|---|---|---|---|
| 文章改写去AI味 | Skill | 66 项 | [rewrite-chinese.md](rewrite-chinese.md) |
| 发票查重汇总与报销单生成 | Skill | 8 项 | [invoice-expense-sheet.md](invoice-expense-sheet.md) |
| 文件查重、改名与分类整理 | Skill | 47 项 | [rename-plan-preflight.md](rename-plan-preflight.md) |
| PPT 发出前检查 | Skill | 24 项 × 2 版本 | [pptx-handoff-check.md](pptx-handoff-check.md) |
| 会议催办前核对 | Skill | 28 项 × 2 版本 | [meeting-action-proof.md](meeting-action-proof.md) |
| Excel批量填Word表单 | Skill | 34 项 | [word-template-confirmed.md](word-template-confirmed.md) |
| CSV 导入保真检查 | Skill | 34 项 × 2 版本 | [csv-import-fidelity.md](csv-import-fidelity.md) |
| 文件发出前查漏件和隐藏信息 | 专家 | 36 项 | [office-handoff-auditor.md](office-handoff-auditor.md) |
| 供应商报价复核官 | 专家 | 66 项＋11 指标固定基准 × 2 版本 | [supplier-quote-reviewer.md](supplier-quote-reviewer.md) |
| 经营与决策汇报PPT | 专家 | 34 项评审＋11 项经营 | [decision-brief-deck.md](decision-brief-deck.md) |
| 拍照、试卷和课件转互动答题 | 专家 | 63 项 | [lesson-plan-deck.md](lesson-plan-deck.md) |
| PPT美化与改稿 | Skill | 11 项 | [pptx-text-restyle.md](pptx-text-restyle.md) |
| 抖音账号复盘与剪辑教练 | 专家 | 38 项（含复测） | [douyin-account-recut-coach.md](douyin-account-recut-coach.md) |
| 本地 EML 邮件清点 | Skill | 36 项 | [eml-evidence-index.md](eml-evidence-index.md) |
| 字幕交付预检 | Skill | 48 项＋24 例基准 | [subtitle-handoff-preflight.md](subtitle-handoff-preflight.md) |
| Excel 发出前检查 | Skill | 36 项 | [xlsx-handoff-preflight.md](xlsx-handoff-preflight.md) |
| 会议录音转纪要和待办 | 专家 | 66 项 | [project-change-impact-reviewer.md](project-change-impact-reviewer.md) |
| PDF 发出前检查 | Skill | 42 项 | [pdf-handoff-preflight.md](pdf-handoff-preflight.md) |
| Markdown链接核对 | Expert | 63 项＋5 链接固定基准 | [markdown-link-handoff.md](markdown-link-handoff.md) |
| 跨时区会议时间核对 | Skill | 52 项 | [meeting-timezone-preflight.md](meeting-timezone-preflight.md) |
| 订单与名单对账助手 | Expert | 36 项（详见验收） | [csv-list-reconciliation.md](csv-list-reconciliation.md) |
| 双面扫描装订专家 | Expert | 40 项（详见验收） | [duplex-scan-assembler.md](duplex-scan-assembler.md) |
| 同内容重复文件定位 | Skill | 31 项（详见验收） | [exact-duplicate-files.md](exact-duplicate-files.md) |
| 批量图片缩放 | Skill | 46 项（详见验收） | [image-size-batch.md](image-size-batch.md) |
| Excel多表合并查重 | Skill | 15 项 | [excel-merge-review.md](excel-merge-review.md) |
| 图片和PDF表格转Excel | Skill | 29 项 | [image-pdf-to-excel.md](image-pdf-to-excel.md) |
| 按我的口吻改写去AI味 | Skill | 66 项 | [rewrite-in-my-voice.md](rewrite-in-my-voice.md) |
| Word自动排版与模板套用 | Skill | 41 项 | [word-template-format.md](word-template-format.md) |
| 多文档汇总与调研报告生成 | 专家 | 38 项 | [evidence-report.md](evidence-report.md) |

[历史包上架资料（8 个资产、10 个 ZIP）](legacy/README.md)：与上表的本地已验收卡分开；按原包填静态字段与待核项，不列已审、已发布或已实测。

## 两套类目不能混填

- **专家包行业分类**：在 `plugin.json` 的 `categoryId` 声明。「文件发出前查漏件和隐藏信息」和「经营与决策汇报PPT」均打包为 `10-ProjectQuality`（项目质量），依据[专家公开规范](https://open.workbuddy.cn/docs/expert)。该规范未为此行业 ID 另列子类目。教案转课件PPT 使用 `15-Education`。其他 Skill 不把这套专家行业 ID 写入包内。
- **开放平台服务类目**：官方[个人主体类目](https://open.workbuddy.cn/docs/service-categories-individual)和[非个人主体类目](https://open.workbuddy.cn/docs/service-categories-enterprise)均列出「工具 → 办公」，三级列为“/”。此处是面向本批工具的推荐，不是 WorkBuddy 后台已选、审核认定或资质承诺。供应商报价复核官另列「工具 → 报价/比价」作为候选。等登录正确主体的后台时，按实际类目和要求确认，不猜子类目。
- **适用角色/行业**：是帮助用户判断适不适合的使用场景，不等于平台类目，不在公开资料里假设有独立的行业审批字段。

## 名称、描述和素材

- **Skill 已确认要求（公开文档）**：ZIP 中 `SKILL.md` 的中英文展示名、用途/触发说明、中英文短描述、版本、作者；示例和白名单为可选字段。[技能结构与字段](https://open.workbuddy.cn/docs/skill)。
- **专家已确认要求（公开文档）**：`plugin.json` 的中英文展示名、职业、展示描述（中文 40–50 字）、行业分类、头像；推荐提示固定三条，首次提示与第一条一致，标签固定三项。Agent 定义应与元数据一致。头像 PNG/JPG，512×512，单张不超过 500 KB。[专家字段与头像规范](https://open.workbuddy.cn/docs/expert)。本批的专家头像实际已打包，可在对应卡片下载同一图。
- **待后台验证项**：2026-12-26 企业端 Skill 表单允许上传 512×512、500 KB 以内的 JPG 或 PNG 图标。其他主体和类目请重新核实。这里准备了可选的原创方形图标、可直接填写的长描述和合成素材链接；不要把建议当必填。后台需要封面或演示图时，用真实桌面验收的合成样例截图，遮去本机路径、账号和任何私有数据，按实际尺寸导出。
- 权限须准确描述可读的用户指定文件和写入的新本地结果。所列包不声明外部连接器，不调用外部上传或发送；不承诺宿主模型零遥测，不把“只读源文件”误写成“完全不写文件”。

## 名称、简介与搜索

[全库名称和简介](search.md) · [下版文案](search-drafts.json) · [选词和验收原则](../maintenance/market.md)

`python3 tools/listing/verify_search.py` 按最终 ZIP 核对本轮标题、中文简介和测试词，并检查每个产品只归入一个分组。文案与分组变更经复核后使用 `--write` 更新清单。

## 后续上架资料门槛

1. 先确认名称可明确看出对象与结果，避免“全能”“自动审核通过”“合同审查”等超出能力的描述。
2. 对照当前官方要求；分开标注专家行业 ID、建议服务类目、实际后台状态和适用行业；真实主体资质与必填字段未知就留作待核。
3. 逐项填短长描述、角色、触发语、输入与输出、运行条件、读取/写入/联网边界、3 条可直接跑的示例、素材及来源。保持展示内容和随包入口一致。
4. 先通过实际 ZIP 的合成回归，再同步独立目录及资料链接。桌面测试单独记录，不阻塞自测通过后的 GitHub 合并。版本或 ZIP 指纹变更后按新包重跑，不继承旧包桌面验收或市场状态。未经用户明确授权不提审、不发布、不宣称已上架。

机器可读：[listing.json](listing.json)。可选 Skill 图标均为原创程序绘制；专家头像从已交付专家 ZIP 同字节提取。图标未使用第三方素材。
