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

WorkBuddy 5.13.2 技能市场按安装量排序时，Excel 表格处理、PPT 演示文稿、Word 文档处理位居前三。专家最热页也有 PPT 制作、数据分析和电商运营。榜单是大类信号。验证具体场景时，先用两份合成门店数据展示交付物，检查用户能否从上传文件走到可编辑结果。外部参考包括 [X 办公技能选用讨论](https://x.com/Morry4AI/status/2124005408377586034) 和 [GitHub 多表合并与来源追踪案例](https://github.com/lucas-cr-dev/excel-batch-tool)。本库合并脚本独立实现。

## 已合并的独立入口

| 原 Skill | 保留功能的专家 | 验收依据 |
|---|---|---|
| quote-basis-check | supplier-quote-reviewer | 内置 basis.py，同轮口径与总价 |
| quote-revision-diff | supplier-quote-reviewer | 内置 revisions.py，跨版本差异 |
| zip-delivery-inventory | office-handoff-auditor | 内置 zip_check.py，交付缺件 |

原始归档可从 [5e0b53c](https://github.com/Carlosxiaoqing/workbuddy-experts/tree/5e0b53cb0dddb134acc83254af0cf93e0bcd0ac8/skills) 恢复。合并依据是功能重叠。2026-12-26 企业端三项均已下架。供应商报价复核官 1.1.0 已公开发布。

## 待替代版本公开并验证后再处理

现有入口继续在线。先确认企业市场公开的专家为 1.1.0 或更高版本，在 WorkBuddy 中逐项召唤并读回输出。核对下面五项能力，保留失败项对应的原入口。未完成前不下架、不从仓库删除，不把提审成功当作验证通过。

| 原入口 | 替代专家 | 应看到的结果 |
|---|---|---|
| PPT 发出前检查 | 文件发出前查漏件和隐藏信息 | 隐藏页、备注、批注及位置 |
| Excel 发出前检查 | 同上 | 隐藏表、行列和批注位置 |
| PDF 发出前检查 | 同上 | 附件及批注页码，缺依赖须标未完成 |
| CSV 导入保真检查 | 同上 | 前导零和长编号示例行及文本列 |
| 会议催办前核对 | 会议纪要转Excel待办清单 | 引用、分工冲突和日期分类，另存的工作簿可筛选 |


## 定时提报接口

从仓库根运行 `python3 tools/sync_package.py --queue`。只输出候选 JSON，不写后台，不创建定时器。调用方应在命令失败时停下，空数组正常结束。不要把 `--list` 或扫描 ZIP 当成候选列表。

1. 核对 [index.json](../../index.json) 每个包的 `release`。平台状态按主体、展示名与版本核对，旧版在线时记录 `published_version`。历史版本无法据后台比对 ZIP 字节。早期上架资料是制作时的快照。
2. 新归档默认待核验。验收后同步上架资料，确保 `notes.state` 中离线验收通过，资料已备好，当前版本未提审。仅为本轮选定的版本填写 `release.account`、`version`、`stage=not_submitted_not_published`，将已验收包的 SHA-256 记入 `approved_sha256`，再设 `auto_submit=true`。
3. 提报前复核同一账号的实时后台。已有旧版用更新版本，遇审核中、已发布或待发布直接跳过。遇同名异 ID、权限或主体不符暂停该项。成功后回填状态、时间与上架记录，关闭该项自动提报。队列无锁，多个发布任务须由调度端串行执行并去重。
4. 回归用 `python3 tools/maintenance/test_queue.py`。另运行 `tools/maintenance/verify.py`、`tools/verify_asset_readmes.py`、`tools/listing/verify_listing.py` 和 `tools/listing/legacy/verify.py`。后者需要 PyYAML。扫描装订依赖 pypdf 7.4.1，PDF 外发检查需 7.4.2，使用独立环境。

复盘时分别记录首次公开日、曝光、安装、首次调用、活跃人数和回访。不可见的指标填未知。未发布或只有短期零调用时，先核实分发与首次运行，避免按一个空值直接删包。
