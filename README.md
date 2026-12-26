# WorkBuddy 资产版本库

一个人维护多个专家和 Skill 之后，最容易出的事是：桌面上一堆 `xxx-1.3.0.zip`、`xxx-1.5.2.zip`，分不清哪个是能提报的、哪个已经被平台打过回。

这个仓库只解决一件事：**每个资产按账号保留一份当前版本**，旧版本交给 git 历史。

## 发布前先看

[分账号提交包](candidates/README.md) · [全库名称与搜索文案](tools/listing/search.md) · [选题与合并记录](tools/maintenance/market.md) · [维护清单](tools/maintenance/README.md)

当前自动发布已暂停。恢复前先核对[选题与发布原则](tools/maintenance/market.md)及用户授权。定时提报只读取 `python3 tools/sync_package.py --queue` 返回的 JSON 数组。空数组应结束本轮。不要遍历全部 ZIP 或根据旧验收文档判断状态。账号、版本与后台仍须在提交前核对，已审核待发布的版本不重复创建。

## 目录规范

```
.
├── README.md                          # 人看的索引（本文件，脚本自动生成）
├── index.json                         # 机器可读清单（版本、SHA-256、平台类目建议）
├── experts/                           # 资产大类一：专家包
│   └── <slug>/                        # 一个专家一个目录
│       ├── <slug>-<version>.zip       # 只放当前版本
│       └── README.md                  # 对应 ZIP 的用途、启用、示例与测试
├── skills/                            # 资产大类二：Skill 包
│   └── <slug>/                        # 一个 Skill 一个目录
│       ├── <slug>-<version>.zip       # 只放当前版本
│       └── README.md                  # 对应 ZIP 的用途、启用、示例与测试
└── tools/
    └── sync_package.py                # 归档 → 算指纹 → 更新索引 → 清理旧文件
```

四条硬规则：

1. **顶层只允许 `experts/` 和 `skills/` 两个资产大类**，专家与 Skill 不混放。
2. **每个资产独占一个子目录**，目录名使用主条目的 slug，同一专家的账号包可分别使用平台登记的 `name`，**不随版本变化**。
3. **每个资产子目录内有当前版本 ZIP 和同级 README.md**，旧 ZIP 交给 git 历史，不在工作区堆叠。
4. **根目录禁止直接放 zip**。所有包都必须落在 `experts/<slug>/` 或 `skills/<slug>/` 下。

同一专家分账号交付时，文件名以 `-个人账号.zip` 或 `-企业账号.zip` 结尾。更新已登记的双账号包时，在同步命令中加 `--account personal` 或 `--account enterprise`，只替换对应账号的 ZIP。

这样任何人都能靠路径直接判断一个文件是什么、属于谁、哪一版：`experts/xhs-tool-promoter/xhs-tool-promoter-1.5.5.zip` 一眼看完。

## 怎么使用

[现有专家与技能迭代清单](tools/maintenance/README.md)：逐项查看优先级、已确认问题、验收重点和无法在本地验证的环节。

打开资产目录里的 **README.md**；每份都直接链接同目录的 ZIP，并写明 WorkBuddy 导入或启用、可复制的合成示例、预期结果和本地验收。桌面实测、GitHub 合并和市场发布是不同状态。历史包的本地验证记录按实际版本注明，不演示真实账号动作。

## 提交规范

主分支 `main` 始终是可用的当前状态。**每次只动一个资产**，走短分支：

```sh
# 1. 从 main 开分支，名字带资产类型、slug 和版本
git switch -c expert/xhs-tool-promoter-1.5.6

# 2. 用脚本归档（自动删旧版、算 SHA-256、改写 index.json 与 README）
python3 tools/sync_package.py --kind expert --slug xhs-tool-promoter --zip <新包路径>

# 3. 新增或升级同级 README.md，再验证目录说明和当前包指纹
python3 tools/verify_asset_readmes.py
git add -A
git commit -m "feat(xhs-tool-promoter): 1.5.6"

# 4. 合并回 main（--no-ff 保留分支痕迹，便于回溯）
git switch main
git merge --no-ff expert/xhs-tool-promoter-1.5.6 -m "merge: xhs-tool-promoter 1.5.6"
git push
```

分支命名：`expert/<slug>-<version>` 或 `skill/<slug>-<version>`。改仓库本身（本文件、脚本、目录结构）时不属于任何资产，用 `chore/<简短描述>`，例如 `chore/dir-convention`。

**新增或升级资产时，必须同步更新同级 README.md**：首屏说明解决什么、适用/不适用；链接确切 ZIP；写导入/启用方式、输入、一个可直接复制的合成任务、预期结果、本地测试命令与依赖、桌面是否实测和可用上架资料。路径、版本或指纹变更后应重核示例并更新说明，不能继承旧版验证结论。

为什么一次只提一个资产：回滚时 `git revert` 只影响那一个包，不会把你同时改的另一个专家一起带走；`git log -- experts/<slug>/` 也能干净地拉出单个资产的完整版本史。

## 当前版本

### 专家包

| 专家 | slug | 版本 | 打包时间 | 大小 | 状态 | 文件 |
|---|---|---|---|---|---|---|
| 盘后复盘官 | `ashare-daily-recap` | 1.2.1 | 2026-12-24 20:12 | 498.2 KB | 未提审/未发布（线上 1.2.0）；桌面验收另核 | [下载](experts/ashare-daily-recap/ashare-daily-recap-1.2.1.zip) · [使用与测试](experts/ashare-daily-recap/README.md) · [验收](tools/qa/ashare-daily-recap/README.md) · [上架资料](tools/listing/legacy/ashare-daily-recap.md) |
| 订单与名单对账助手 | `csv-list-reconciliation` | 1.1.0 | 2026-12-26 07:15 | 14.4 KB | 本地自测通过；WorkBuddy 桌面未测；已发布 | [下载](experts/csv-list-reconciliation/csv-list-reconciliation-1.1.0.zip) · [使用与测试](experts/csv-list-reconciliation/README.md) · [验收](tools/qa/csv-list-reconciliation/README.md) · [上架资料](tools/listing/csv-list-reconciliation.md) |
| 经营与决策汇报PPT | `decision-brief-deck` | 1.1.0 | 2026-12-26 07:45 | 24.1 KB | 本地自测通过；WorkBuddy 桌面未测；已发布 | [下载](experts/decision-brief-deck/decision-brief-deck-1.1.0.zip) · [使用与测试](experts/decision-brief-deck/README.md) · [验收](tools/qa/decision-brief-deck/README.md) · [上架资料](tools/listing/decision-brief-deck.md) |
| 抖音账号复盘与剪辑教练 | `douyin-account-recut-coach` | 1.0.0 | 2026-12-17 07:37 | 28.7 KB | 本地自测通过；WorkBuddy 桌面未测；已发布 | [下载](experts/douyin-account-recut-coach/douyin-account-recut-coach-1.0.0.zip) · [使用与测试](experts/douyin-account-recut-coach/README.md) · [验收](tools/qa/douyin-account-recut-coach/README.md) · [上架资料](tools/listing/douyin-account-recut-coach.md) |
| 双面扫描装订专家 | `duplex-scan-assembler` | 1.0.0 | 2026-12-25 10:48 | 23.0 KB | 本地自测通过；WorkBuddy 桌面待验收；未提审/未发布 | [下载](experts/duplex-scan-assembler/duplex-scan-assembler-1.0.0.zip) · [使用与测试](experts/duplex-scan-assembler/README.md) · [验收](tools/qa/duplex-scan-assembler/README.md) · [上架资料](tools/listing/duplex-scan-assembler.md) |
| 多文档汇总与调研报告生成 | `evidence-report` | 1.0.0 | 2026-12-26 17:24 | 57.8 KB | 本地自测及客户端 ZIP 演示通过，WorkBuddy 桌面待验收（原生召唤），企业版已发布 | [下载](experts/evidence-report/evidence-report-1.0.0.zip) · [使用与测试](experts/evidence-report/README.md) · [验收](tools/qa/evidence-report/README.md) · [上架资料](tools/listing/evidence-report.md) |
| 小游戏制作专家 | `game-production-expert-preview` | 3.2.0 | 2026-12-17 09:43 | 4412.1 KB | 暂缓提报；桌面验收另核 | [个人账号下载](experts/game-production-expert-preview/game-production-expert-preview-3.2.0-个人账号.zip) · [使用与测试](experts/game-production-expert-preview/README.md) · [验收](tools/qa/game-production-expert-preview/README.md) · [上架资料](tools/listing/legacy/game-production-expert-preview.md) |
| 小游戏制作专家 | `game-production-expert` | 3.2.0 | 2026-12-17 21:41 | 4409.1 KB | 已发布；桌面验收另核 | [企业账号下载](experts/game-production-expert-preview/game-production-expert-3.2.0-企业账号.zip) · [使用与测试](experts/game-production-expert-preview/README.md) · [上架资料](tools/listing/legacy/game-production-expert-preview.md) |
| 拍照、试卷和课件转互动答题 | `lesson-plan-deck` | 1.2.0 | 2026-12-26 17:26 | 37.8 KB | 本地自测及客户端 ZIP 演示通过，WorkBuddy 桌面待验收（原生召唤），企业版已发布 | [下载](experts/lesson-plan-deck/lesson-plan-deck-1.2.0.zip) · [使用与测试](experts/lesson-plan-deck/README.md) · [验收](tools/qa/lesson-plan-deck/README.md) · [上架资料](tools/listing/lesson-plan-deck.md) |
| Markdown链接核对 | `markdown-link-handoff` | 1.1.0 | 2026-12-25 05:51 | 132.0 KB | 本地自测通过；WorkBuddy 桌面未测；待发布 | [下载](experts/markdown-link-handoff/markdown-link-handoff-1.1.0.zip) · [使用与测试](experts/markdown-link-handoff/README.md) · [验收](tools/qa/markdown-link-handoff/README.md) · [上架资料](tools/listing/markdown-link-handoff.md) |
| 文件发出前查漏件和隐藏信息 | `office-handoff-auditor` | 1.1.0 | 2026-12-26 08:02 | 60.9 KB | 本地自测通过；WorkBuddy 桌面未测；已发布 | [下载](experts/office-handoff-auditor/office-handoff-auditor-1.1.0.zip) · [使用与测试](experts/office-handoff-auditor/README.md) · [验收](tools/qa/office-handoff-auditor/README.md) · [上架资料](tools/listing/office-handoff-auditor.md) |
| PPT制作专家 | `ppt-studio-nqvexa` | 1.1.6 | 2026-12-18 15:17 | 14500.4 KB | 已发布；桌面验收另核 | [个人账号下载](experts/ppt-studio-nqvexa/ppt-studio-nqvexa-1.1.6-个人账号.zip) · [使用与测试](experts/ppt-studio-nqvexa/README.md) · [上架资料](tools/listing/legacy/ppt-studio-nqvexa.md) |
| PPT设计助手 | `ppt-design-krvxta` | 1.1.12 | 2026-12-18 15:15 | 14538.3 KB | 已发布；桌面验收另核 | [企业账号下载](experts/ppt-studio-nqvexa/ppt-design-krvxta-1.1.12-企业账号.zip) · [使用与测试](experts/ppt-studio-nqvexa/README.md) · [上架资料](tools/listing/legacy/ppt-studio-nqvexa.md) |
| 会议录音转纪要和待办 | `project-change-impact-reviewer` | 1.2.1 | 2026-12-26 17:16 | 39.8 KB | 本地自测及客户端 ZIP 演示通过，WorkBuddy 桌面待验收（原生召唤），企业版审核中 | [下载](experts/project-change-impact-reviewer/project-change-impact-reviewer-1.2.1.zip) · [使用与测试](experts/project-change-impact-reviewer/README.md) · [验收](tools/qa/project-change-impact-reviewer/README.md) · [上架资料](tools/listing/project-change-impact-reviewer.md) |
| 需求梳理与代办助手 | `requirement-companion` | 1.4.0 | 2026-12-13 14:37 | 164.9 KB | 未提审/未发布（线上 1.0.0）；桌面验收另核 | [下载](experts/requirement-companion/requirement-companion-1.4.0.zip) · [使用与测试](experts/requirement-companion/README.md) · [上架资料](tools/listing/legacy/requirement-companion.md) |
| 供应商报价复核官 | `supplier-quote-reviewer` | 1.1.0 | 2026-12-25 05:54 | 40.0 KB | 本地自测通过；WorkBuddy 桌面未测；已发布 | [下载](experts/supplier-quote-reviewer/supplier-quote-reviewer-1.1.0.zip) · [使用与测试](experts/supplier-quote-reviewer/README.md) · [验收](tools/qa/supplier-quote-reviewer/README.md) · [上架资料](tools/listing/supplier-quote-reviewer.md) |
| WorkBuddy 专家 & Skill 自动发布官 | `wb-expert-publisher` | 1.0.2 | 2026-12-13 14:54 | 399.0 KB | 暂缓提报；桌面验收另核 | [下载](experts/wb-expert-publisher/wb-expert-publisher-1.0.2.zip) · [使用与测试](experts/wb-expert-publisher/README.md) · [上架资料](tools/listing/legacy/wb-expert-publisher.md) |
| 小红薯账号运营官 | `xhs-review-planner` | 0.3.3 | 2026-12-13 14:57 | 85.6 KB | 已发布；桌面验收另核 | [下载](experts/xhs-review-planner/xhs-review-planner-0.3.3.zip) · [使用与测试](experts/xhs-review-planner/README.md) · [上架资料](tools/listing/legacy/xhs-review-planner.md) |
| Skill 推广 | `xhs-tool-promoter` | 1.5.9 | 2026-12-12 23:11 | 104.6 KB | 已发布；桌面验收另核 | [下载](experts/xhs-tool-promoter/xhs-tool-promoter-1.5.9.zip) · [使用与测试](experts/xhs-tool-promoter/README.md) · [上架资料](tools/listing/legacy/xhs-tool-promoter.md) |

### Skill 包

| Skill | slug | 版本 | 打包时间 | 大小 | 状态 | 文件 |
|---|---|---|---|---|---|---|
| 课程进度助手 | `course-progress-companion` | 0.2.17 | 2026-12-13 13:55 | 118.4 KB | 已发布；桌面验收另核 | [下载](skills/course-progress-companion/course-progress-companion-0.2.17.zip) · [使用与测试](skills/course-progress-companion/README.md) · [上架资料](tools/listing/legacy/course-progress-companion.md) |
| CSV 导入保真检查 | `csv-import-fidelity` | 1.0.1 | 2026-12-24 20:07 | 8.3 KB | 本地自测通过；WorkBuddy 桌面待验收；已下架 | [下载](skills/csv-import-fidelity/csv-import-fidelity-1.0.1.zip) · [使用与测试](skills/csv-import-fidelity/README.md) · [验收](tools/qa/csv-import-fidelity/README.md) · [上架资料](tools/listing/csv-import-fidelity.md) |
| 本地 EML 邮件清点 | `eml-evidence-index` | 1.0.1 | 2026-12-25 15:17 | 13.3 KB | 本地自测通过；WorkBuddy 桌面未测；未提审/未发布（线上 1.0.0） | [下载](skills/eml-evidence-index/eml-evidence-index-1.0.1.zip) · [使用与测试](skills/eml-evidence-index/README.md) · [验收](tools/qa/eml-evidence-index/README.md) · [上架资料](tools/listing/eml-evidence-index.md) |
| 同内容重复文件定位 | `exact-duplicate-files` | 1.0.0 | 2026-12-25 10:52 | 8.9 KB | 本地自测通过；WorkBuddy 桌面未测；暂缓提报 | [下载](skills/exact-duplicate-files/exact-duplicate-files-1.0.0.zip) · [使用与测试](skills/exact-duplicate-files/README.md) · [验收](tools/qa/exact-duplicate-files/README.md) · [上架资料](tools/listing/exact-duplicate-files.md) |
| Excel多表合并查重 | `excel-merge-review` | 1.0.0 | 2026-12-26 07:17 | 6.1 KB | 本地自测通过；WorkBuddy 桌面未测；已发布 | [下载](skills/excel-merge-review/excel-merge-review-1.0.0.zip) · [使用与测试](skills/excel-merge-review/README.md) · [验收](tools/qa/excel-merge-review/README.md) · [上架资料](tools/listing/excel-merge-review.md) |
| 图片和PDF表格转Excel | `image-pdf-to-excel` | 1.0.1 | 2026-12-26 17:16 | 14.8 KB | 本地自测及客户端 ZIP 演示通过，WorkBuddy 桌面待验收（原生召唤），企业版已发布 | [下载](skills/image-pdf-to-excel/image-pdf-to-excel-1.0.1.zip) · [使用与测试](skills/image-pdf-to-excel/README.md) · [验收](tools/qa/image-pdf-to-excel/README.md) · [上架资料](tools/listing/image-pdf-to-excel.md) |
| 批量图片缩放 | `image-size-batch` | 1.0.0 | 2026-12-25 10:56 | 10.4 KB | 本地自测通过；WorkBuddy 桌面未测；未提审/未发布 | [下载](skills/image-size-batch/image-size-batch-1.0.0.zip) · [使用与测试](skills/image-size-batch/README.md) · [验收](tools/qa/image-size-batch/README.md) · [上架资料](tools/listing/image-size-batch.md) |
| 发票查重汇总与报销单生成 | `invoice-expense-sheet` | 1.0.0 | 2026-12-26 09:57 | 18.0 KB | 本地自测通过；WorkBuddy 桌面未测；审核中 | [下载](skills/invoice-expense-sheet/invoice-expense-sheet-1.0.0.zip) · [使用与测试](skills/invoice-expense-sheet/README.md) · [验收](tools/qa/invoice-expense-sheet/README.md) · [上架资料](tools/listing/invoice-expense-sheet.md) |
| 会议催办前核对 | `meeting-action-proof` | 1.0.0 | 2026-12-16 07:18 | 7.9 KB | 本地自测通过；WorkBuddy 桌面待验收；已下架 | [下载](skills/meeting-action-proof/meeting-action-proof-1.0.0.zip) · [使用与测试](skills/meeting-action-proof/README.md) · [验收](tools/qa/meeting-action-proof/README.md) · [上架资料](tools/listing/meeting-action-proof.md) |
| 跨时区会议时间核对 | `meeting-timezone-preflight` | 1.0.0 | 2026-12-24 11:48 | 10.1 KB | 本地自测通过；WorkBuddy 桌面未测；已发布 | [下载](skills/meeting-timezone-preflight/meeting-timezone-preflight-1.0.0.zip) · [使用与测试](skills/meeting-timezone-preflight/README.md) · [验收](tools/qa/meeting-timezone-preflight/README.md) · [上架资料](tools/listing/meeting-timezone-preflight.md) |
| PDF 发出前检查 | `pdf-handoff-preflight` | 1.0.0 | 2026-12-21 11:53 | 11.0 KB | 本地自测通过；WorkBuddy 桌面未测；已下架 | [下载](skills/pdf-handoff-preflight/pdf-handoff-preflight-1.0.0.zip) · [使用与测试](skills/pdf-handoff-preflight/README.md) · [验收](tools/qa/pdf-handoff-preflight/README.md) · [上架资料](tools/listing/pdf-handoff-preflight.md) |
| PPT 发出前检查 | `pptx-handoff-check` | 1.0.0 | 2026-12-16 07:16 | 11.3 KB | 本地自测通过；WorkBuddy 桌面待验收；已下架 | [下载](skills/pptx-handoff-check/pptx-handoff-check-1.0.0.zip) · [使用与测试](skills/pptx-handoff-check/README.md) · [验收](tools/qa/pptx-handoff-check/README.md) · [上架资料](tools/listing/pptx-handoff-check.md) |
| PPT美化与改稿 | `pptx-text-restyle` | 1.0.0 | 2026-12-26 07:45 | 7.7 KB | 本地自测通过；WorkBuddy 桌面未测；已发布 | [下载](skills/pptx-text-restyle/pptx-text-restyle-1.0.0.zip) · [使用与测试](skills/pptx-text-restyle/README.md) · [验收](tools/qa/pptx-text-restyle/README.md) · [上架资料](tools/listing/pptx-text-restyle.md) |
| 文件查重、改名与分类整理 | `rename-plan-preflight` | 1.1.0 | 2026-12-26 09:57 | 18.5 KB | 本地自测通过；WorkBuddy 桌面未测；审核中 | [下载](skills/rename-plan-preflight/rename-plan-preflight-1.1.0.zip) · [使用与测试](skills/rename-plan-preflight/README.md) · [验收](tools/qa/rename-plan-preflight/README.md) · [上架资料](tools/listing/rename-plan-preflight.md) |
| 文章改写去AI味 | `rewrite-chinese` | 3.0.0 | 2026-12-26 15:27 | 34.8 KB | 本地自测通过，WorkBuddy 桌面未测，审核中 | [下载](skills/rewrite-chinese/rewrite-chinese-3.0.0.zip) · [使用与测试](skills/rewrite-chinese/README.md) · [验收](tools/qa/rewrite-chinese/README.md) · [上架资料](tools/listing/rewrite-chinese.md) |
| 按我的口吻改写去AI味 | `rewrite-in-my-voice` | 3.0.0 | 2026-12-26 16:01 | 35.0 KB | 个人版，本地自测通过，WorkBuddy 桌面未测，审核中 | [下载](skills/rewrite-in-my-voice/rewrite-in-my-voice-3.0.0.zip) · [使用与测试](skills/rewrite-in-my-voice/README.md) · [验收](tools/qa/rewrite-chinese/README.md) · [上架资料](tools/listing/rewrite-in-my-voice.md) |
| 字幕交付预检 | `subtitle-handoff-preflight` | 1.1.0 | 2026-12-24 20:32 | 13.1 KB | 本地自测通过；WorkBuddy 桌面未测；未提审/未发布（线上 1.0.0） | [下载](skills/subtitle-handoff-preflight/subtitle-handoff-preflight-1.1.0.zip) · [使用与测试](skills/subtitle-handoff-preflight/README.md) · [验收](tools/qa/subtitle-handoff-preflight/README.md) · [上架资料](tools/listing/subtitle-handoff-preflight.md) |
| Excel批量填Word表单 | `word-template-confirmed` | 1.1.0 | 2026-12-26 09:57 | 21.5 KB | 本地自测通过；WorkBuddy 桌面未测；审核中 | [下载](skills/word-template-confirmed/word-template-confirmed-1.1.0.zip) · [使用与测试](skills/word-template-confirmed/README.md) · [验收](tools/qa/word-template-confirmed/README.md) · [上架资料](tools/listing/word-template-confirmed.md) |
| Word自动排版与模板套用 | `word-template-format` | 1.0.0 | 2026-12-26 17:20 | 14.1 KB | 本地自测及客户端 ZIP 演示通过，WorkBuddy 桌面待验收（原生召唤），企业版审核中 | [下载](skills/word-template-format/word-template-format-1.0.0.zip) · [使用与测试](skills/word-template-format/README.md) · [验收](tools/qa/word-template-format/README.md) · [上架资料](tools/listing/word-template-format.md) |
| Excel 发出前检查 | `xlsx-handoff-preflight` | 1.0.0 | 2026-12-19 11:29 | 17.6 KB | 本地自测通过；WorkBuddy 桌面未测；已下架 | [下载](skills/xlsx-handoff-preflight/xlsx-handoff-preflight-1.0.0.zip) · [使用与测试](skills/xlsx-handoff-preflight/README.md) · [验收](tools/qa/xlsx-handoff-preflight/README.md) · [上架资料](tools/listing/xlsx-handoff-preflight.md) |

机器可读清单见 [`index.json`](index.json)，包含每个包的 SHA-256，可用 `shasum -a 256 <文件>` 校验包是否被改过。


## 上架资料与验收

[D 系列上架资料总表](tools/listing/README.md)：可填写的中英文案、适用行业、建议服务类目、权限、素材与验收。“未提审/未发布”与“桌面待验收”是两个独立状态。

## 取回历史版本

旧版本没有删除，只是不在工作区：

```sh
git log --oneline -- experts/xhs-tool-promoter/
git show <commit>:experts/xhs-tool-promoter/xhs-tool-promoter-1.5.4.zip > 1.5.4.zip
```

## 校验

```sh
shasum -a 256 experts/xhs-tool-promoter/xhs-tool-promoter-1.5.5.zip
# 应等于 index.json 里对应条目的 sha256
```
