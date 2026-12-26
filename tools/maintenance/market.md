# 选题与发布记录 · 2026-12-26

## 按任务选入口

| 用户手里的材料 | 希望拿到的结果 | 对应入口 |
|---|---|---|
| 多家门店或多个部门的表 | 纵向追加为一份 Excel，列出重复和缺号 | [Excel 多表合并查重](../../skills/excel-merge-review/README.md) |
| 两份系统导出的 CSV | 对同一个订单号找漏单、重单、金额差异 | [订单与名单对账](../../experts/csv-list-reconciliation/README.md) |
| 多家供应商或两轮报价 | 统一报价口径，查本轮变动 | [供应商报价复核官](../../experts/supplier-quote-reviewer/README.md) |
| 发给客户前的文件包 | 查漏件、隐藏内容、修订和批注 | [文件发出前查漏件和隐藏信息](../../experts/office-handoff-auditor/README.md) |
| 会议纪要或聊天文本 | 获取可筛选待办表，核对分工与日期，按需追查延期影响 | [会议纪要转Excel待办清单](../../experts/project-change-impact-reviewer/README.md) |
| 门店销售表或项目简报 | 两期经营对比与下滑门店，或带来源的项目评审稿 | [经营与决策汇报](../../experts/decision-brief-deck/README.md) |
| 教案、年级、课时 | 生成练习与答案分离的可编辑课件 | [教案转课件](../../experts/lesson-plan-deck/README.md) |
| 旧 PPTX 文字页 | 重排指定页，按确认过的原句改稿 | [PPT美化与改稿](../../skills/pptx-text-restyle/README.md) |
| 中文草稿，可附自己过去的文章 | 润色去套话、按本人习惯改稿、核对重要变化 | [文章改写去AI味](../../skills/rewrite-chinese/README.md) |
| 一批文字版电子发票 | 查重、隔离冲突并生成四页 Excel | [发票查重汇总与报销单生成](../../skills/invoice-expense-sheet/README.md) |
| 待整理的一批文件 | 查重、预览新名称，确认后按类型复制 | [文件查重、改名与分类整理](../../skills/rename-plan-preflight/README.md) |
| Excel 名单与 Word 模板 | 逐行生成可编辑文档和缺项清单 | [Excel批量填Word表单](../../skills/word-template-confirmed/README.md) |

WorkBuddy 5.13.2 技能市场按安装量排序时，Excel 表格处理、PPT 演示文稿、Word 文档处理位居前三。专家最热页也有 PPT 制作、数据分析和电商运营。榜单是大类信号。验证具体场景时，先用两份合成门店数据展示交付物，检查用户能否从上传文件走到可编辑结果。外部参考包括 [X 办公技能选用讨论](https://x.com/Morry4AI/status/2124005408377586034) 和 [GitHub 多表合并与来源追踪案例](https://github.com/lucas-cr-dev/excel-batch-tool)。本库合并脚本独立实现。

## 已合并的独立入口

| 原 Skill | 保留功能的专家 | 验收依据 |
|---|---|---|
| quote-basis-check | supplier-quote-reviewer | 内置 basis.py，同轮口径与总价 |
| quote-revision-diff | supplier-quote-reviewer | 内置 revisions.py，跨版本差异 |
| zip-delivery-inventory | office-handoff-auditor | 内置 zip_check.py，交付缺件 |

原始归档可从 [5e0b53c](https://github.com/Carlosxiaoqing/workbuddy-experts/tree/5e0b53cb0dddb134acc83254af0cf93e0bcd0ac8/skills) 恢复。合并依据是功能重叠。2026-12-26 企业端三项均已下架。供应商报价复核官 1.1.0 已公开发布。

## 本轮下架与替代

两位替代专家 1.1.0 已公开，下面五个独立入口已下架。保留旧包用于回归。已核对后台发布状态及离线结果，WorkBuddy 桌面召唤仍待实测。同内容重复文件定位功能已并入文件整理，不单独提交。

| 原入口 | 替代专家 | 应看到的结果 |
|---|---|---|
| PPT 发出前检查 | 文件发出前查漏件和隐藏信息 | 隐藏页、备注、批注及位置 |
| Excel 发出前检查 | 同上 | 隐藏表、行列和批注位置 |
| PDF 发出前检查 | 同上 | 附件及批注页码，缺依赖须标未完成 |
| CSV 导入保真检查 | 同上 | 前导零和长编号示例行及文本列 |
| 会议催办前核对 | 会议纪要转Excel待办清单 | 引用、分工冲突和日期分类，另存的工作簿可筛选 |


## 选题与发布原则

1. 从不同岗位反复遇到的完整任务出发。写明用户带来什么、最终拿走什么。榜单、搜索和同类仓库可供选题，需求仍需用实际使用和回访检验。
2. 先检索现有产品。相同输入、相邻步骤或相同交付物优先合并升级。只有独立且广泛的任务才建新入口，小检查放进主流程。
3. 名称说清对象、动作和结果。用日常用语，避免内部术语、抽象角色名和功能堆砌。简介第一句就说明能得到什么。
4. 用最终包跑成功、异常、重复输入和保护原件的测试，附可打开的合成样例。明确依赖、范围和不能处理的输入。旧功能回归通过后推送，随后人工提交。
5. 分开记录提审、获批、公开和实际运行。替换旧入口时核对接替版本和样例，保留回退路径。曝光、安装和使用分开评估。

## 定时提报接口

定时开发、提审复查与优化均已暂停。仓库默认关闭自动提报，`automation.paused` 缺失或不为布尔值 false 时返回空队列。恢复须另行授权。下列步骤仅说明接口。

从仓库根运行 `python3 tools/sync_package.py --queue`。只输出候选 JSON，不写后台，不创建定时器。调用方应在命令失败时停下，空数组正常结束。不要把 `--list` 或扫描 ZIP 当成候选列表。

1. 核对 [index.json](../../index.json) 每个包的 `release`。平台状态按主体、展示名与版本核对，旧版在线时记录 `published_version`。历史版本无法据后台比对 ZIP 字节。早期上架资料是制作时的快照。
2. 新归档默认待核验。验收后同步上架资料，确保 `notes.state` 中离线验收通过，资料已备好，当前版本未提审。仅为本轮选定的版本填写 `release.account`、`version`、`stage=not_submitted_not_published`，将已验收包的 SHA-256 记入 `approved_sha256`，再设 `auto_submit=true`。
3. 提报前复核同一账号的实时后台。已有旧版用更新版本，遇审核中、已发布或待发布直接跳过。遇同名异 ID、权限或主体不符暂停该项。成功后回填状态、时间与上架记录，关闭该项自动提报。队列无锁，多个发布任务须由调度端串行执行并去重。
4. 回归用 `python3 tools/maintenance/test_queue.py`。另运行 `tools/maintenance/verify.py`、`tools/verify_asset_readmes.py`、`tools/listing/verify_listing.py` 和 `tools/listing/legacy/verify.py`。后者需要 PyYAML。扫描装订依赖 pypdf 7.4.1，PDF 外发检查需 7.4.2，使用独立环境。

复盘时分别记录首次公开日、曝光、安装、首次调用、活跃人数和回访。不可见的指标填未知。未发布或只有短期零调用时，先核实分发与首次运行，避免按一个空值直接删包。
