# 现有专家与技能：迭代与验收

当前登记 **14 个专家、14 个独立技能、30 份 ZIP**。同一专家的个人版、企业版分别留档。此页记录维护进度，不是平台上架、授权或全量功能测试证明。

分工：代理 K 持续维护现有项目；代理 D 只探索新需求、从零开发新专家或技能。两个既有目录 `experts/ppt-studio-nqvexa`、`experts/game-production-expert-preview` 包括其全部版本与文件一律禁止修改；此处只记录状态。

规则：先复现原版，再从最终 ZIP 运行示例、正常及边界场景，确认不会泄露或改动输入；通过才逐项入库。未发现缺陷不随意升版本，另行标注桌面、线上接口及平台审核。

独立 Skill 的真实导入器已拒绝「根目录/二级目录/三级目录/文件」。归档在写入前同时检查文件和空目录，暂不把此限制套用到 Expert 的内置技能。公开结构示例：[WorkBuddy 官方 Skill 文档](https://open.workbuddy.cn/docs/skill)。

以下版本通过的**只是此处列明**的检查。验收点为建议或尚待补测，不是凭猜测认定的产品缺陷。项目链接进入当前版本说明。

## 专家

优先级 | 项目 | 维护状态 | 已发现的问题或验证范围 | 验收重点
---|---|---|---|---
P0 | [A股盘后复盘解读师](../../experts/ashare-daily-recap/README.md) | 1.2.1 离线复测通过 | 修复 1.2.0 代理说明 YAML 解析、指定周参数和旧离线资料误称当期；JSON 输出与来源警告分离。 | 最终包在两种 Python 下各 25 项通过，覆盖合成缓存和历史种子；实时接口、桌面、实际推送未验。
P0 | [Markdown 本地引用与交付核对](../../experts/markdown-link-handoff/README.md) | 1.1.0 离线修复验收完成；新版未提审 | 先前审核反馈缺标题锚点核验、依赖缺失与授权写回。本版离线内置解析器、逐项锚点/小节覆盖及安全注释写回。 | [固定五链接三小节 benchmark](../qa/markdown-link-handoff/review-benchmark/README.md)；旧有依赖路径 5 条但锚点及小节 0；新版空环境 5/5 锚点、3/3 小节、5 条实际写回；双环境各 63 项通过。桌面与平台审核未测。
P0 | [办公文件交付验收官](../../experts/office-handoff-auditor/README.md) | 1.0.1 平台审核中 | 原版仍内置 CSV 1.0.0。新组件脚本逐字节与已测 CSV 1.0.1 匹配，不改 ZIP/PPTX 两组件。 | 两种 Python 终包组合入口各 27 项；12 月 24 日提交方确认新版已提交审核。非审核通过或上架。
P0 | [WorkBuddy 专家 & Skill 自动发布工程师](../../experts/wb-expert-publisher/README.md) | 名称长度超限（静态） | 1.0.2 包内中文展示名含空格及英文，共 26 个字符；另一个 Expert 的真实上传表单当前上限为 15，当前包未实际上传。 | 缩短 displayName 并同步 Agent 与资料，隔离场景核对，不启用、不提交到平台。
P1 | [短视频数据复盘与剪辑指导](../../experts/douyin-account-recut-coach/README.md) | 待专项复核 | 历史交付是脱敏导入，不是实时账号绑定。 | 覆盖账号总量、缺页、重复作品和不同时点快照；无法取得的数据不能出现在结论里。
P1 | [需求梳理 · 拆解 · 推进 · 代办](../../experts/requirement-companion/README.md) | 待专项复核 | 需要明确需求转任务时的缺字段、重复和确认边界。 | 用含相同标题不同负责人的合成需求验收，模糊负责人不被自动确定。
P1 | [供应商报价复核官](../../experts/supplier-quote-reviewer/README.md) | 1.1.0 离线修复验收完成；新版未提审 | 实际审核反馈简表入口、税率小数及确认来源问题；新版本支持原简表/规则、独立用户确认原件与指纹绑定、明确结果降级，保留未知金额。 | [冻结简表 6 行 2 组 benchmark](../qa/supplier-quote-reviewer/bench/README.md)：指标 0/11 → 11/11；双环境各 66 项回归。未获真实平台测试附件，不宣称平台复跑；身份及桌面未验证。
P1 | [小红薯账号分析、选题与写笔记](../../experts/xhs-review-planner/README.md) | 规范偏差已测 | 中文展示描述 54 字符、4 条快捷提示；现版仅留档校验。 | 按实际能力修名称/描述与快捷提示；以合成内容验证运营计划，不登作者账户。
P1 | [小红薯小工具运营专家](../../experts/xhs-tool-promoter/README.md) | 规范偏差已测 | 中文展示描述 92 字符、4 条快捷提示；现版只做了归档元数据静态校验。 | 缩短且不扩大能力承诺；离线跑工具推广素材案例，区分准备文案与实际发布。
P2 | [业务台账与名单对账](../../experts/csv-list-reconciliation/README.md) | 1.0.0 新品本地实测通过 | 只读授权输入，写入新目录；不联网、不执行公式、不聚合猜测、不改原件或代付款。 | 最终 ZIP 31 项（具体环境和覆盖参见本项目验收）；WorkBuddy 桌面导入由用户实测，平台审核另行确认。K 后续负责维护迭代。
P2 | [项目决策汇报制作](../../experts/decision-brief-deck/README.md) | 待专项复核 | 可编辑决策汇报及来源说明，不等同 Office 真机试放。 | 用长中文、缺数据、超宽表和来源缺失复核 PPTX；分开记录文件验证与视觉验证。
P2 | [项目变更评审与依赖复核](../../experts/project-change-impact-reviewer/README.md) | 待专项复核 | 依赖台账中的循环、不完整及方向错误，可能影响结论。 | 为同一变更构造上下游与循环、未知节点，以人工预期图核对影响集。
冻结 | [小游戏策划与开发](../../experts/game-production-expert-preview/README.md) | 所有版本只读，禁止修改 | 个人、企业两包的中文展示描述各 57 字符、各 5 条快捷提示；公开规范为 40–50 字、3 条。 | 个人、企业包及同目录一切文件保留原样。不修复、不换包、不更新目录文档。
冻结 | [PPT 演示设计师](../../experts/ppt-studio-nqvexa/README.md) | 所有版本只读，禁止修改 | 个人/企业版本独立，不能用一个版本的验证代替另一版。 | 个人、企业包及同目录一切文件保留原样。不修复、不换包、不更新目录文档。

## 独立技能

优先级 | 项目 | 维护状态 | 已发现的问题或验证范围 | 验收重点
---|---|---|---|---
P0 | [批量改名预检](../../skills/rename-plan-preflight/README.md) | 1.0.1 平台审核中 | 1.0.0 的 8 个演示文件多嵌套一层，被实际上传解析器拒绝；现移到二级 templates，保留 8 个文件的原内容。 | 同一终包两个 Python 版本各 36 项；12 月 24 日提交方回报平台已接收新版并显示审核中，非审核通过或上架。
P1 | [CSV 导入保真检查](../../skills/csv-import-fidelity/README.md) | 1.0.1 平台审核中 | 1.0.0 把 -.25 误报公式，16 位有效数字小数却无风险提示。 | 1.0.1 最终 ZIP 在 Linux Python 3.12/3.13 各通过 34 项，桌面和 Excel 导入仍待验收。 12 月 24 日提交方回报新版已进入审核中，非审核通过或上架。
P1 | [采购报价口径核对](../../skills/quote-basis-check/README.md) | 待专项复核 | 报价基准币种、税口径或包装单位存在错配风险。 | 以同币异税、不同单位、未知税率及部分缺项测试，保持不能比较就不排名。
P1 | [报价版本差异核对](../../skills/quote-revision-diff/README.md) | 待专项复核 | 报价修订若行顺序变化，不应按位置强行对齐。 | 测试调序、同 SKU 两条、缺少对照、单位变更，对齐不确定时不产伪差值。
P1 | [Word 模板证据填充](../../skills/word-template-confirmed/README.md) | 待专项复核 | 向 Word 写入字段，需要原证据与模板定位同时成立。 | 同名占位符、表格中缺来源和未确认值均测试；不得误回填，原件保持不变。
P2 | [本地 EML 邮件清点](../../skills/eml-evidence-index/README.md) | 待专项复核 | 本地邮件清点不等于访问邮箱、拆附件或自动回复。 | 合成多层 MIME、同名附件、缺标题；验证有限摘要和禁止泄露原始邮件正文。
P2 | [会议催办前核对](../../skills/meeting-action-proof/README.md) | 待专项复核 | 姓名、截止时间和承诺归属易被系统猜补。 | 用两名同名参与者、未定日期和条件式承诺验证，不实际发催办。
P2 | [跨时区会议时间核对](../../skills/meeting-timezone-preflight/README.md) | 待专项复核 | 多地跨日、夏令时重复或缺失时刻，必须按所用 tzdata 验收。 | 保留已有 52 项特征，复核跨午夜、夏令时与版本误差；桌面导入独立验收。
P2 | [PDF 发出前检查](../../skills/pdf-handoff-preflight/README.md) | 待专项复核 | 包含图像资源不等于扫描件，附件声明不等于安全。 | 混合文本与图像、附件和空页面回归；不提取私有正文、不修改文件。
P2 | [PPT 发出前检查](../../skills/pptx-handoff-check/README.md) | 待专项复核 | PPT 发出前的结构风险不等于真实放映效果。 | 合成项目检查隐藏页、讲者备注和外链；输出实际覆盖与需人工检查的部分。
P2 | [字幕交付预检](../../skills/subtitle-handoff-preflight/README.md) | 1.1.0 离线验收完成；新版未提审 | WebVTT 对齐、竖排和框宽度的 12 个无效或重复设置：1.0.0 检出 0/12 → 1.1.0 检出 12/12；12 个合法例两版均零误报。 | [固定 benchmark、两版逐例结果及命令](../qa/subtitle-handoff-preflight/layout-benchmark/README.md)；Linux Python 3.12/3.13 每版 48 项回归；不丢时间条及错分轨不强制配对。桌面与实际播放未测。
P2 | [Excel 发出前检查](../../skills/xlsx-handoff-preflight/README.md) | 待专项复核 | 隐藏区域和外链检测不代表文件已脱敏。 | 构造相邻可见/隐藏区域、无外链文件、多个关系类型，检查报告不含值和地址。
P2 | [ZIP 材料齐套核对](../../skills/zip-delivery-inventory/README.md) | 待专项复核 | 材料齐套与仅有同名文件是两个不同结论。 | 用空文件/重名/子目录与缺失条目组合验证，报告来源和待人工核对项。
留档 | [course-progress-companion](../../skills/course-progress-companion/README.md) | 仅保留档案 | 不建议操作真实课程或将旧包直接上架。 | 仅核对文档、用途和旧版本来源；如后续重做，限用户自行录入学习记录的离线工具。

## Expert 上架字段预检

本地逐一核对 16 份包中的中文展示名、描述及快捷提示。名称依据实际上传表单的 15 字上限，采用 UTF-16 计数；其他字段对照[官方专家文档](https://open.workbuddy.cn/docs/expert)。以下尚有偏差；没有偏差不代表平台已接收。

- `game-production-expert-preview-3.2.0-个人账号.zip`：中文描述 57 字（建议 40–50）；快捷提示 5 条（规范 3）。
- `game-production-expert-3.2.0-企业账号.zip`：中文描述 57 字（建议 40–50）；快捷提示 5 条（规范 3）。
- `wb-expert-publisher-1.0.2.zip`：中文名称 26/15。
- `xhs-review-planner-0.3.3.zip`：中文描述 54 字（建议 40–50）；快捷提示 4 条（规范 3）。
- `xhs-tool-promoter-1.5.9.zip`：中文描述 92 字（建议 40–50）；快捷提示 4 条（规范 3）。

## 复核

从仓库根目录运行 `python3 -I -B tools/maintenance/verify.py`。无网络、无账号；核对清单、全部 14 份独立 Skill ZIP 的导入目录边界，并运行合成正反例。仅当已更改迭代清单或库存时，加 `--write` 更新此页。
