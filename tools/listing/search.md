# 用户能搜到什么

先写用户手里的资料、要做的事和拿走的结果。标题区分任务，简介说明输入、产物和关键限制。例如，名单逐行填表和现有 Word 统一排版分开，拍照识题和试卷答题合并。

按 [WorkBuddy 专家文档](https://open.workbuddy.cn/docs/expert) 使用三枚标签和附加关键词。专家中文简介 40–50 字。Skill 核对[技能说明](https://open.workbuddy.cn/docs/skill)中的名称和描述。本表统一采用最多 15 个 UTF-16 单元的短标题。

每次更新从仓库根运行 `python3 tools/listing/verify_search.py --write`，去掉 `--write` 可检查差异。校验只证明选定的词出现在候选包中。排名、曝光和安装需在上线后按同一时间窗单独观察。

## 已写入候选包（5）

下表直接取自 ZIP。测试词在名称、简介、专家标签和关键词或 Skill 的触发描述中逐个匹配。

| 当前包 | 展示名 | 简介 | 测试词 |
|---|---|---|---|
| [专家 1.2.0](../../experts/lesson-plan-deck/README.md) | 拍照、试卷和课件转互动答题 | 拍照或导入PDF、Word、PPT和在线文档，生成互动答题和练习卷，支持错题重练、教案制课件。 | 拍照识题、试卷转在线练习、PDF试卷、Word试卷、PPT课件出题、在线文档、互动答题、错题重练、教案转课件 |
| [Skill 1.0.0](../../skills/word-template-format/README.md) | Word自动排版与模板套用 | 把 Word 报告、论文或公文按样稿自动排版，统一标题、字体、行距和页边距，另存可编辑文档和核对清单。 | Word自动排版、模板套用、标题、行距、页边距 |
| [专家 1.0.0](../../experts/evidence-report/README.md) | 多文档汇总与调研报告生成 | 汇总多份PDF、Word、网页摘录和笔记，生成可编辑的Word调研报告，标明出处、页码和数字分歧。 | 多文档总结、多份PDF汇总、网页摘录、Word调研报告、引文溯源、数据冲突 |
| [Skill 1.0.1](../../skills/image-pdf-to-excel/README.md) | 图片和PDF表格转Excel | 把截图、照片和扫描PDF里的规则表格转成Excel。用OCR识别，跨页合并，保留货号前导零，标黄存疑格并核对合计。 | 图片转Excel、PDF转Excel、表格OCR、跨页合并、前导零 |
| [专家 1.2.1](../../experts/project-change-impact-reviewer/README.md) | 会议录音转纪要和待办 | 会议录音转文字，生成带时间戳的会议纪要和Excel待办清单。可导入字幕，回听原话核对分工和期限。 | 会议录音转纪要、录音转文字、会议纪要、Excel待办清单、回听原话 |

## 下版文案（23）

左列保留仓库原名，右列为准备更新时使用的标题、简介和建议词。审核中、已发布和历史归档均未重打包。

| 当前包 | 展示名 | 简介 | 建议词 |
|---|---|---|---|
| [专家 Skill 推广](../../experts/xhs-tool-promoter/README.md) | 小红书工具推广笔记与封面 | 上传工具说明或技能包，提炼有依据的卖点，生成小红书推广笔记、标题和封面，发布前由你确认。 | 小红书笔记、产品推广、封面制作 |
| [专家 盘后复盘官](../../experts/ashare-daily-recap/README.md) | A股盘后复盘与板块分析 | 读取已有的A股日报、周报和历史快照，梳理涨停梯队、板块表现和市场情绪，标出数据日期。 | 盘后复盘、板块分析、涨停梯队 |
| [专家 需求梳理与代办助手](../../experts/requirement-companion/README.md) | 需求梳理与项目任务拆解 | 把需求文档、零散想法和进度记录整理成待办清单，拆解任务、跟踪进度，列出需确认的问题。 | 需求分析、任务拆解、项目进度 |
| [专家 小红薯账号运营官](../../experts/xhs-review-planner/README.md) | 小红书账号复盘与笔记选题 | 用已有笔记和账号数据复盘内容表现，找出值得继续写的主题，给出下一篇选题和原创笔记草稿。 | 账号分析、小红书运营、笔记选题 |
| [专家 供应商报价复核官](../../experts/supplier-quote-reviewer/README.md) | 供应商比价与报价单核对 | 对比多家供应商或两轮报价单，核对含税到货价和总价，标出涨价、漏报和无法直接比价的项目。 | 供应商比价、报价单对比、采购成本 |
| [专家 抖音账号复盘与剪辑教练](../../experts/douyin-account-recut-coach/README.md) | 抖音数据复盘与剪辑建议 | 根据抖音账号后台截图和视频表现，逐条核实数据，给出下一条短视频的改剪建议和复测方法。 | 抖音运营、短视频复盘、视频剪辑建议 |
| [专家 Markdown链接核对](../../experts/markdown-link-handoff/README.md) | Markdown链接与图片检查 | 检查Markdown文档里的本地链接、图片和标题跳转，按章节列出失效位置及未检查的范围。 | 链接检查、图片缺失、锚点检查 |
| [专家 双面扫描装订专家](../../experts/duplex-scan-assembler/README.md) | 双面扫描PDF合并与排序 | 把分开扫描的正反面PDF按原页顺序合并，保留空白页和原件，生成新旧页码对照表方便核查。 | 扫描件合并、正反面排序、PDF装订 |
| [专家 订单与名单对账助手](../../experts/csv-list-reconciliation/README.md) | 订单对账与名单比对 | 上传两份CSV订单或名单，按编号查出缺项、重复项和金额差异，并生成能查回原表行号的对账报告。 | 订单对账、名单比对、漏单查重 |
| [专家 经营与决策汇报PPT](../../experts/decision-brief-deck/README.md) | 经营分析与项目汇报PPT | 用两期门店销售表做经营分析PPT，找出销售下滑门店，生成可编辑图表。也可用项目简报做评审稿。 | 经营分析、门店销售、汇报PPT |
| [专家 文件发出前查漏件和隐藏信息](../../experts/office-handoff-auditor/README.md) | 文件发出前查漏件和隐藏信息 | 检查压缩包缺件、Excel隐藏行、Word修订、PPT备注和PDF附件，逐项给出位置和处理建议。 | 文件外发检查、隐藏信息、压缩包查漏 |
| [Skill 课程进度助手](../../skills/course-progress-companion/README.md) | 课程进度检查与学习清单 | 按课程列表核对学习进度，列出已完成和待学习的内容。仅做进度整理，课程、签到和考试由本人完成。 | 课程进度、学习清单、未学章节 |
| [Skill 本地 EML 邮件清点](../../skills/eml-evidence-index/README.md) | EML邮件查重与附件清点 | 导入本地EML邮件，查找重复邮件、回复线索和附件结构，生成方便对照原件的清单。无需连接邮箱。 | 邮件查重、附件清点、EML整理 |
| [Skill 字幕交付预检](../../skills/subtitle-handoff-preflight/README.md) | 字幕时间轴与双语字幕核对 | 检查SRT和VTT字幕的时间重叠及阅读速度。两份字幕逐条对应时，可定位时间码偏移。 | 字幕校对、时间轴检查、双语字幕 |
| [Skill 跨时区会议时间核对](../../skills/meeting-timezone-preflight/README.md) | 跨时区会议时间换算与核对 | 输入会议日期、时区和各地工作时间，核对当地几点、是否跨天或超出工时，提醒夏令时歧义。 | 时差换算、跨国会议、夏令时 |
| [Skill 批量图片缩放](../../skills/image-size-batch/README.md) | 批量修改图片尺寸 | 一次调整多张JPEG和PNG的宽高上限，按比例缩小、校正照片方向，保留透明背景，另存副本。 | 图片缩放、批量改尺寸、等比缩小 |
| [Skill Excel多表合并查重](../../skills/excel-merge-review/README.md) | Excel多表合并查重 | 把各门店或部门的Excel和CSV合成一张总表，按订单号标出重复和缺号，保留来源文件和行号。 | 多表合并、Excel查重、缺号检查 |
| [Skill PPT美化与改稿](../../skills/pptx-text-restyle/README.md) | PPT美化与文字改稿 | 给已有PPT的文字页统一配色、字号和对齐，按确认的原句改稿，保留备注和复杂页面，另存可编辑副本。 | PPT美化、幻灯片排版、文案改稿 |
| [Skill 发票查重汇总与报销单生成](../../skills/invoice-expense-sheet/README.md) | 发票查重汇总与报销单生成 | 批量读取文字版PDF发票，按票号查重，生成Excel报销单和明细表，金额冲突或缺失的发票单列待核。 | 发票查重、发票汇总、报销单 |
| [Skill 文件查重、改名与分类整理](../../skills/rename-plan-preflight/README.md) | 文件查重、批量改名与分类 | 预览重复文件和新名称，确认后按类型复制到新目录。保留原件和重复副本，可按对照表恢复原名。 | 文件查重、批量重命名、文件整理 |
| [Skill Excel批量填Word表单](../../skills/word-template-confirmed/README.md) | Excel批量填Word表单 | 上传Excel名单和带占位符的Word模板，每行生成一份可编辑文档。同名不覆盖，缺少信息的行单列。 | 邮件合并、批量填表、名单套打 |
| [Skill 文章改写去AI味](../../skills/rewrite-chinese/README.md) | 文章改写去AI味 | 上传文章草稿，可附同类旧稿。去套话、保留原意和个人文风，比较多版改写，单独核对关键事实。 | 文章改写、去AI味、个人文风 |
| [Skill 按我的口吻改写去AI味](../../skills/rewrite-in-my-voice/README.md) | 按我的口吻改写去AI味 | 参考你的旧稿和亲自修改的句子，按你的口吻改写随笔、文章和工作汇报，去掉套话，复核原意。 | 按我的口吻、随笔润色、去AI味 |

## 保留记录（9）

不另开入口，不送审。

- [PPT制作专家](../../experts/ppt-studio-nqvexa/README.md)　个人、企业版均冻结，沿用原名和原包。
- [小游戏制作专家](../../experts/game-production-expert-preview/README.md)　个人、企业版均冻结，保留历史归档。
- [WorkBuddy 专家 & Skill 自动发布官](../../experts/wb-expert-publisher/README.md)　暂停发布工具，维持只读预检。
- [同内容重复文件定位](../../skills/exact-duplicate-files/README.md)　查重已并入文件整理。
- [会议催办前核对](../../skills/meeting-action-proof/README.md)　已下架，使用会议录音转纪要和待办。
- [PPT 发出前检查](../../skills/pptx-handoff-check/README.md)　已下架，使用文件发出前检查。
- [Excel 发出前检查](../../skills/xlsx-handoff-preflight/README.md)　已下架，使用文件发出前检查。
- [CSV 导入保真检查](../../skills/csv-import-fidelity/README.md)　已下架，使用文件发出前检查。
- [PDF 发出前检查](../../skills/pdf-handoff-preflight/README.md)　已下架，使用文件发出前检查。
