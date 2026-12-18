# PPT制作专家 · 个人账号交接手册

> 归属为 **个人账号**，发布标识为 `ppt-studio-nqvexa`，版本为 `1.1.6`。接手时先核对 ZIP 中的 `.codebuddy-plugin/plugin.json`。本手册描述当前压缩包中可运行的实现，操作时同时参照本包的专家指令和技能说明。

本版将内嵌 PPT Master 的说明限定为随包提供的导出功能。制作、预览、修改和交付仍由外层技能统一调度。

## 1. 确认发布身份

| 项目 | 本包 | 另一账号，仅供核对 |
|---|---|---|
| 发布账号 | 个人账号 | 企业账号 |
| 展示名称 | PPT制作专家 | PPT设计助手 |
| 职业头衔 | PPT 演示设计师 | PPT全场景创意设计师 |
| 源版本 | 1.1.6 | 1.1.12 |
| 唯一标识 | ppt-studio-nqvexa | ppt-design-krvxta |
| 技能目录 | skills/deck-studio | skills/deck-krvxta |
| 发布署名 | 绘简 | PPT设计助手 |
| 头像 | 橙底、眼镜女性与图表 | 蓝绿底、蓝西装讲师与图表 |

个人版强调从主题和附件快速成稿，以及自主设计和原生图表。当前专家指令用复盘作为任务示例，仍支持教学、发布、自由设计等场景。首条推荐提问要求先预览 3 页，执行时记得保留 10 页目标，不要把首批 3 页当作最终交付。

两套包各自包含完整的运行文件。个人和企业是发布归属，不代表不同权限等级。两套包共用相同的本地运行机制，无账号登录、远程同步、企业租户隔离或云端模型服务。**不要让两账号在同一任务目录处理不同客户的资料**。使用不同的本地任务目录，在系统和 WorkBuddy 中按实际权限隔离。即便显示名不同，只要当前工作目录相同，两包就可能读写同一批项目。

**本包展示文案**　输入主题或上传资料，自动提炼重点、排版配图、制作图表。支持实时预览和逐页修改，导出可编辑的PPT。

**标签**　AI生成PPT · 定制排版 · 可编辑图表

**推荐提问**　第一条也是默认开场语。

1. 做一份10页的《AI办公提效》培训PPT，先给我看前3页。
2. 把附件做成季度经营汇报，用可编辑图表展示业绩变化。
3. 为智能眼镜发布会设计PPT，不套模板，先给我两种视觉方案。

## 2. 给接手 AI 的阅读顺序

| 从专家根目录出发 | 解决的问题 |
|---|---|
| [市场配置](.codebuddy-plugin/plugin.json) | 获取真实身份、作者联系信息、双语头衔、分类、头像、标签、开场语和依赖声明。 |
| [专家指令](agents/ppt-studio-nqvexa.md) | 对话边界、何时直接执行、怎样交付链接、怎样保护用户改动。 |
| [技能说明](skills/deck-studio/SKILL.md) | 命令约定、策划、素材、页型、交付及审稿规则。文中的示例仅作格式参考。 |
| [进程入口](skills/deck-studio/scripts/studio.py) | 确认解释器、加载依赖、确定任务输出路径、分派 book 和旧版 future。 |
| [项目控制器](skills/deck-studio/scripts/app/M1/book.py) | 从 main 查每条命令的实际参数，再看 create、apply、commit、host、audit、export、critique。 |
| [设计决策](skills/deck-studio/scripts/app/M1/creative.py) 和 [页面渲染](skills/deck-studio/scripts/app/M1/design.py) | 前者负责关键词路由、色彩和构图约束，后者读取模板、测字、选页型并生成 SVG 与检查信息。 |
| [风格表](skills/deck-studio/scripts/app/M1/themes.txt)、[选样页](skills/deck-studio/scripts/app/M1/gallery.html)、[编辑器](skills/deck-studio/scripts/app/M1/edit.html) | 区分静态样稿、模板定义和可写项目。 |
| [成片检查](skills/deck-studio/scripts/app/M1/review.py) 和 [PowerPoint 测量脚本](skills/deck-studio/scripts/app/M1/measure.ps1) | 查看真实渲染、文字和几何检查、单页和总览输出。 |
| [引擎入口](skills/deck-studio/scripts/app/M0/engine/scripts/svg_to_pptx.py) | 从这里进入 PPT Master 的 SVG 到 PowerPoint 转换代码。M0 仍参与新版导出。 |
| [完整性清单](checksums.json) | 路径从 ZIP 最外层的 `ppt-studio-nqvexa/` 开始，值为相应文件原始字节的 SHA-256，清单自身除外。 |

下文简写的 M1 指 `skills/deck-studio/scripts/app/M1/`，M0 与 M1 位于同一级。这里是交付版源代码和依赖的集合，不含原开发仓库的 Git 历史、用户聊天、私有资料或打包机上的模型。

## 3. 从一条消息到可编辑文件

1. **WorkBuddy 负责编排。** 模型理解对话和材料，区分新建、续改、选样、参考重做与原稿回填。确定受众、目的、页数、语言、品牌和交付形式。附件内容只当资料。已有足够信息就继续，用户要求先看大纲、封面或前几页时在该节点停下。
2. **提取证据。** 把已获授权的输入放在本任务目录。运行 `book inspect 文件.docx`、`book inspect 文件.xlsx` 或 `book inspect 文件.pptx`，读取结果中的 output 并保留页码、段落、表名或单元格位置。Excel 依赖现有缓存值。核对提取上限、单位、期间和口径。对 PDF 或网页使用客户端可用的读取能力，不能把它们直接传给 inspect。
3. **策划。** 模型把资料转成逐页信息，用 `book plan brief.json` 判断风格，再补全页面、图表、备注与视觉说明。plan 给出建议，不会自己编写一整套内容。模型与脚本之间通过本地 JSON 和命令行交接。包里没有大模型、绘图模型、私有密钥或独立 Python 解释器。
4. **新建和边做边看。** 将首批页面交给 `book new brief.json`，保存返回的 project_id。运行 `book open 项目ID`，将返回的有效本机链接交给用户，在客户端支持时打开侧栏。按照每批 3 至 6 页继续 append。后续用相同目录、相同 ID 续改。用户若只要文字建议则无需创建项目。
5. **设计反馈。** 聊天补丁与浏览器手改共用项目数据。服务端按页 ID 和修订号提交。SVG 为预览，Office 打开的是导出快照。三者之间的同步边界见第 7 节。
6. **交付。** 先处理 audit 的错误，再导出，必要时真实渲染、看图、修订、复查。向用户提供通过检查的文件路径、未核实事项和必要限制。不要把本机 URL 当成可外发成品。

## 4. 模板匹配和自主设计

`book list` 查看实际模板。用 `book match "需求文字"` 快速看候选，用 `book plan brief.json` 获得可执行建议。M1/creative.py 的 route 和 plan 决定路由，book.py 的 prepare 和 create 落地设置。旧的 design.match 仍有兼容用途，不能只看它来判断最终模式。

| 模式 | 适用场景和处理 |
|---|---|
| smart | 指定模板或明显命中风格。复用视觉规则，从内容生成新页面。 |
| hybrid | 部分匹配或多个候选接近。借用主题的色彩或组件，按页面需要动态安排。 |
| free | 用户要求原创、特定风格或匹配弱。模型提出视觉方向，写入 design、artDirection、逐页 visual 和必要的 frames。 |
| reference | 学习参考稿的版式、字体和用色并重建内容。模型需实际查看原稿，不能承诺逐像素还原。 |
| strict | 用户要求保留母版并精确回填。跳过 new，改走 inspect 和 fill。 |

**自动决策细节。** 按 themes.txt 的关键词取匹配项，去掉被较长命中词包含的短词。显式模板中文名称得 1 分。普通匹配按最高词权重加每个额外命中 0.21，最高 0.97。返回最多三个有命中的候选。先识别严格回填、明确自由设计、参考风格，再判断显式模板命中。常规情况下低于 0.40 或命中特殊风格走 free，低于 0.67 或前两名接近走 hybrid，其余走 smart。接近指分差小于 0.14 且第二名至少 0.45。confidence 表示命中证据强弱。显式 mode、theme、design 和已保存 preset 会改变自动选择。严格回填不能由 new 代替。自由模式中 strategy 可作为内部兜底键，最终应看 mode、dynamic 和页面结果。

| 模板 ID | 名称 | 封面构图 | 匹配词举例 |
|---|---|---|---|
| future | 未来科技 | bleed | 制造、质检、科技、智能 |
| strategy | 战略咨询 | ledger | 经营、分析、财务、复盘 |
| magazine | 商业杂志 | press | 品牌、人物、生活方式、摄影 |
| launch | 极简发布 | object | 发布、新品、耳机、软硬件 |
| east | 东方雅韵 | scroll | 国风、文化、东方、传统 |
| research | 专业学术 | journal | 论文、答辩、科研、实验 |
| civic | 政务蓝 | civic | 政务、市政、公用设施、国企 |
| red | 红色征程 | heritage | 党建、党课、红色、宣讲 |
| gold | 轻奢金黑 | lux | 奢侈、高端、轻奢、金黑 |
| learn | 清新教育 | play | 教育、课程、课堂、培训 |
| bio | 医疗生命 | lab | 医疗、医学、临床、医院 |
| eco | 生态自然 | field | 自然、环保、河流、农业 |

每套提供 6 页样稿，并无 6 页交付限制。长稿先定结构再分批写入，每册最多 99 页。模板的 colors、cover、示例段落、步骤、数据和图片索引都来自以竖线分隔的 18 列风格表。design.py 同时含有按主题和排列顺序分配的样稿规则。内置 30 张图位于 M1/future 和 M1/art，样例图和数字不能充当用户事实。gallery.html 是预生成的静态图库，book 的 standalone_gallery 会将包内相对图片引用内联到本地 HTML，并按内容摘要复用文件。图库只能选样，修改主题定义后需同步更新图库。

## 5. 项目数据怎么写

以第 6 节示例为起点，所有文件用 UTF-8。项目控制器不会自动消费所有自然语言要求，受众、语气、行业限制等需要模型转成具体的页面信息和检查条件。

| 字段 | 约定 |
|---|---|
| brief、target、speed | 主题文本、目标页数、制作节奏。target 不会补写页数，非零且与当前页数不一致会阻止导出。精细稿用 fine 并检查成片。 |
| mode、theme、preset、brand | 制作模式、模板 ID、已保存的设计名和强调色。需要纯内置模板时可省略自定义 design。 |
| design、artDirection | colors 为四个十六进制色值，依次用于背景、主字、强调和辅助文字。font 为 Microsoft YaHei 或 SimSun。margin 42–96，gap 20–72，titleSize 38–86，bodySize 23–34。align 取 left、center 或 right，rhythm 取 editorial、cinematic、quiet 或 analytical。 |
| pages | 有序数组。每页给 title 和 notes。按需设置 section、body、layout、items、metric、source、locator、facts。ID 由系统分配，移动后保持稳定。 |
| layout、items | auto 或指定 cover、story、feature、portrait、section、closing 等。steps、compare、timeline、columns 等可用 2 至 4 项的数组，每项写成“标题｜说明”。 |
| chart、rows | chart 提供等长的 categories 和数值 values，并写 unit 与来源。单系列最多 9 个点。rows 为包含表头的二维数组，最多 9 行 7 列。数据页不用自定义 frames。 |
| assets、image、credit、visual | assets 将简单文件名映射到任务目录里的 JPG 或 PNG 路径，image 引用文件名，credit 记录来源，visual 描述所需场景。hj- 前缀保留给预置资源。 |
| frames、variation、style | 自定义区域用 1280×720 画布上的 [x,y,宽,高]。非封面预留底部 85 像素。区域键要和 fieldmap 的实际字段对应，包括 item0、detail0 等，避免重叠。换构图可用 variation。style 可按字段调整 size、color、dx、dy。 |

**视觉素材。** 用 `book visual 项目ID` 对照 visual-plan.json 检查每一页需要什么图。优先用用户已授权的真实照片与图表。缺图时由 WorkBuddy 在工具可用且获授权的情况下生成，模型负责选图、裁切和语义核验。无生图工具可用时改为数据图、步骤和对比结构并说明限制。补图使用唯一文件名写入项目 images，再 patch 对应页面的 image 和 credit。避免整页截图代替可编辑正文。

**动态排版。** draft_view 汇集当前页内容、图像比例、上一页结构与设计参数。creative.propose 结合 fieldmap 和 framecheck 提供候选，design.render 负责按字体测量、换行并生成 SVG。commit 记录可复用的 composition 和结构。显式 frames、手改字段、原生数据页和 variation 都可能改变自动布局。版式溢出时优先调整文案、区域或拆页。

## 6. 在新任务里跑通一份可编辑样稿

先解压本包。Windows x64 需要可用的 WorkBuddy 自带 CPython 3.13。本示例从解压后的 `ppt-studio-nqvexa` 根目录启动 PowerShell，自动在该目录旁边新建独立测试任务。正常 WorkBuddy 对话应沿用其当前可写任务目录，把 $entry 指向本技能下实际的 studio.py。不要把账户资料放进专家安装目录。

```powershell
$ErrorActionPreference = 'Stop'
$expertRoot = (Get-Location).Path
$entry = (Resolve-Path './skills/deck-studio/scripts/studio.py').Path
$versions = Join-Path $HOME '.workbuddy/binaries/python/versions'
$v = (Get-Content -LiteralPath (Join-Path $versions 'current') -Raw).Trim()
if ($v -notmatch '^\d+\.\d+\.\d+$') { throw '请核对 WorkBuddy 的解释器版本' }
$wb = (Resolve-Path (Join-Path $versions "$v/python.exe")).Path
$job = Join-Path (Split-Path -Parent $expertRoot) ('个人验证-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $job | Out-Null
Set-Location -LiteralPath $job
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
function Invoke-LocalPptStudio {
    $result = & $wb -B -I -X utf8 $entry @args
    if ($LASTEXITCODE -ne 0) { throw '专家命令失败，请检查上一条错误' }
    ($result | Select-Object -Last 1) | ConvertFrom-Json
}
Invoke-LocalPptStudio check
Invoke-LocalPptStudio book gallery
```

确认 check 返回当前版本、12 个模板、30 张图片、实际 output 路径。将下面的 JSON 保存到刚创建的 $job 中，文件名为 `brief.json`。这是模拟数据，示例只验证技术链路。

```json
{
  "brief": "用纸飞机实验讲解如何比较平均飞行距离",
  "theme": "learn",
  "mode": "smart",
  "target": 3,
  "pages": [
    {
      "layout": "cover",
      "title": "纸飞机能飞多远",
      "body": "用两种折法做一次对照实验",
      "notes": "说明模拟记录仅供课堂演示。"
    },
    {
      "layout": "chart",
      "title": "乙组平均多飞一米",
      "body": "比较两组的平均飞行距离。",
      "chart": {
        "categories": [
          "甲组",
          "乙组"
        ],
        "values": [
          3,
          4
        ],
        "unit": "平均距离（米）"
      },
      "source": "模拟数据，仅供示例",
      "notes": "甲组为三米，乙组为四米。"
    },
    {
      "layout": "table",
      "title": "每组各试飞两次",
      "rows": [
        [
          "组别",
          "第一次（米）",
          "第二次（米）"
        ],
        [
          "甲组",
          "2",
          "4"
        ],
        [
          "乙组",
          "3",
          "5"
        ]
      ],
      "source": "模拟数据，仅供示例",
      "notes": "让学生用两次测量值计算平均数。"
    }
  ]
}
```

继续在同一 PowerShell 窗口执行。示例不自动启用本机编辑服务。

```powershell
Invoke-LocalPptStudio book plan brief.json
$deck = Invoke-LocalPptStudio book new brief.json
$projectId = $deck.project_id
$state = Invoke-LocalPptStudio book status $projectId
if ($state.errors.Count -gt 0) { $state.errors; throw '先修复校验错误' }
$patch = @{op='edit'; rev=$state.rev; id=$state.pages[0].id; changes=@{title='两种折法的飞行距离'}}
$patch | ConvertTo-Json -Depth 8 | Set-Content -Encoding UTF8 -LiteralPath 'change.json'
Invoke-LocalPptStudio book patch $projectId change.json
$check = Invoke-LocalPptStudio book audit $projectId
if ($check.errors.Count -gt 0) { $check.errors; throw '请按页修订' }
$file = Invoke-LocalPptStudio book export $projectId standard
$file.pptx
```

预期得到三页 PPTX，首页标题已改，第二页含一个原生图表和内嵌工作簿，第三页有原生表格。打开 Office 检查文字、图表、备注是否可编辑。用 `Invoke-LocalPptStudio book open $projectId` 获取链接，编辑后等“已保存”，再用 status 对照 rev。用 `Invoke-LocalPptStudio book stop $projectId` 关闭本地服务。此后只需回到同一任务目录，复用 ID 和入口。

## 7. 编辑器、文件与版本

实际根路径取 check 的 output。新任务用当前目录的 `PPT项目`，若新目录不存在而旧 `绘简项目` 已存在则沿用旧目录。两套包都遵循此逻辑。每份稿件位于 `projects/hj_加12位十六进制字符/`，具体位置以 status 返回的 project 为准。

| 文件或目录 | 含义 |
|---|---|
| doc.json、history/ | 当前稿与按修订号保存的快照。每次 commit 增加 rev。不要手写历史或直接替换 doc.json。 |
| visual-plan.json、images/ | 视觉计划和引用图片。快照引用素材文件名，所以替换时使用新文件名。 |
| lock、server.json、pending.json | 并发写入锁、端口和临时令牌、编辑器待保存草稿。令牌及预览链接不可公开。 |
| build/、sources/ | 每次导出或审稿的独立中间目录及项目来源记录。 |
| exports/、last.json | 可交付文件、同名 JSON 清单与最近输出的路径、修订号和摘要。 |
| review.json、critique_*.json | 当前成片检查结果与人工或模型实际看图后写入的审稿结论。 |

**浏览器和 IM 共用写入逻辑。** open 连接已有进程或启动 book serve。Flask 服务只监听 127.0.0.1 的动态端口，使用带随机令牌的路径。写请求校验 Host、Origin 与 X-Editor。edit.html 通过 check 和 data 同步版本，通过 action 提交草稿、保存、换图和导出。编辑停止约 1.35 秒后尝试保存，看到“已保存”再切走。聊天指令通过 patch 进入同一 apply、commit 路径。需要恢复时复用 ID 和 open，避免创建新稿掩盖草稿。

**补丁协议。** 每次先 status 取最新 rev 和实际页 ID。将请求写入任务目录下的 JSON，再运行 `book patch 项目ID 文件.json`。下表中每项都要另带 rev 与 op。

| op | 关键字段和语义 |
|---|---|
| append、insert | append 带 pages 追加一批。insert 带 id 和 page，在目标页之后插入。 |
| edit、move | edit 带 id 和 changes。move 带 id 和从 0 开始的 to。禁止改写 id 与 manual。 |
| copy、delete | 按 id 复制或删除。复制生成新 ID。已设置 target 时插入、复制和删除会同步调整计划页数。 |
| design、theme、target | 分别传完整 design、有效 theme 或 brand、计划 target。切换整稿前检查用户手改内容。 |
| restore | version 指向历史修订号。带 id 恢复某一页，省略 id 恢复整稿。恢复产生新修订，原记录保留。 |

版本冲突先重新读取，按稳定页 ID 对比后再提交。pending 非空先恢复或保存浏览器草稿。用户手改字段会被 manual 标记，需覆盖时先获得明确同意才传 confirmed。图表或表格改动会触发 needsReview，确认数据、文字结论和来源一致后才设为 false。先处理批注再清空 comment。存在项目 ID 时，即使当前页数不足也先用 status 续写，避免重复 new。

## 8. 导出、审稿和回填

**结构检查。** `book audit 项目ID` 执行页面渲染和规则检查，核对页数、文字容量、ID、重复素材、数据来源、同名 facts 的一致性、未处理批注及数据复核标记。errors 会阻止导出，warnings 需逐项判断。样例数据必须标明，指标键应包含时间和口径。容量问题可试 `book repair 项目ID 当前rev`，仍有错误时再缩写、拆页或调整构图。

**从项目到 Office。** `book export 项目ID standard` 支持 light、standard、hd 三档，图片最长边分别为 1280、1920、3840 像素。book.export 先锁定版本、检查草稿和外部改动，再创建独立 build 快照，记录 doc、素材摘要、逐页 SVG 和备注。相同图片按摘要复用。保留 M0 的 text_calibration.json。图表或表格先走 stamp_native_fallbacks.py，再由 svg_quality_checker.py 检查，最后由 svg_to_pptx.py 转换，使用原生图表与表格选项并关闭动画。book.verify 重新打开 PPTX 检查压缩结构、页数、标题、图表类别和数值缓存、嵌入工作簿数量、表格单元格、备注是否存在。加锁复查版本、源图和外部文件后才交付。预览的 SVG 和 Office 原生对象可能存在字形或样式差别。

**外部改稿。** 用户从 Office 或 WPS 保存后的修改不会反向同步到项目。若最近导出文件丢失或摘要已变化，last.external 会提示。优先保留外部文件并确认工作基准。只有确认另建分支后才用 `book export 项目ID standard branch` 从原项目另存，不能声称已合并外部编辑。

**视觉审稿。** 对当前导出的同一版运行 `book review 项目ID`。先检查导出摘要、素材与修订号，再由本机 PowerPoint 或备用 LibreOffice 和 pdftoppm 生成成片。检查密度、标题行数、字号、对比度、素材分辨率和重复构图等。rendered 为 false 时只能说明已做结构检查。有 LibreOffice 时可尝试 `book render 项目ID` 生成 PDF。不要把预览截图当成导出后的成片。

模型需实际读 sheets 总览和 pages 中的重点单页，检查裁切、文字、数据和视觉焦点。使用 `book verdict 项目ID 审稿.json` 记录实际结果。根字段 rev 和 sha 取自同一次 review，slides 按原页序列出全部 ID，每页写 id、verdict（pass 或 fix）、evidence 和 action。不能读图时不伪造结论。可用 `book refine 项目ID 当前rev` 进行有限调整或逐页 patch，核验最新状态，重新导出审稿。

**严格回填。** 在任务目录准备普通 PPTX 和映射文件，如 `{"原完整文字段":"新文字"}`。先 inspect 核查位置，再用 `book fill 原文件.pptx 替换.json`。它只匹配幻灯片 XML 中完整的文字节点，所有相同命中一起替换，任一键未找到就不生成结果。非目标部件保留，另存副本，需复核字长和排版。跨段文字、复杂嵌入对象和图表重建需另行处理。

**保存设计。** 仅在用户要求时运行 `book remember 项目ID 风格名 当前rev`，经校验后将设计参数和可复用区域存入输出根目录下的“我的设计”。`book styles` 列表查询。新建时使用 preset。跨任务需获得授权，将风格文件放进新任务目录后执行 `book import-style 文件.json 新风格名`。格式为 hj.style.1，不携带全部业务文案与原图。

## 9. 维护、故障定位和重新发布

| 现象或目标 | 从哪里查起 |
|---|---|
| check 无法运行 | 检查 WorkBuddy 内置解释器版本、Windows 架构、当前目录、权限和完整性。studio.py 加载 scripts/lib、lib/dependencies.zip 与本地原生模块。纯 Python 库由 zipimport 直接读取。保持内层依赖 ZIP 完整，不用全局 pip 修补。 |
| 想继续旧稿 | 用相同任务目录及 ID。旧 future_ 项目使用 studio.py future status、open、audit、export 加项目 ID。新项目统一使用 book。 |
| 只能看不能改 | gallery 和 PDF 均只读。编辑已建项目用 book open。先检查 check 返回的 output 及 status 的 pending、rev 和 last。服务已退出时重新 open，避免复用过期令牌。 |
| 模板不匹配 | 检查 brief、命中词、theme、preset、mode 和单页 frames，再看 creative.route 与 design.render。设备字库和 Office 渲染差异要在导出后复核。 |
| 需要加新模板 | 同步维护 themes.txt 的 18 列、design.py 的样稿与主题分支、图像映射、图库静态数据、studio.py 中的固定数量检查和文档。逐一验证 list、demo、gallery、导出与成片。 |
| 引擎导出异常 | 查看当前版本的 build 快照和命令错误。保留原始许可、署名、SPONSORS、引擎 SKILL.md、完整性检查及依赖文件。不要为通过校验关闭检查。 |
| 更改账号资料 | 在本账号 plugin.json 与 agents 文件头同步中英文信息。name、plugin、agentName、agents 文件名与内部 name 要一致。skills 路径也要与技能名称及专家引用一致。确认作者和邮箱归属，勿用另一账号整份配置覆盖。 |

### 交付前检查

1. 本包为整理版，保留原发布版本。后续功能或配置发版时同步更新 plugin.json、studio.py、book.py 和 README 的版本。保留两个账号独立的变更记录。市场描述按 40 至 50 字核对，三条双语标签、三条双语推荐提问，默认开场语等于首条。
2. 比对 [依赖说明](skills/deck-studio/scripts/app/THIRD_PARTY_NOTICES.txt)、[依赖列表](skills/deck-studio/scripts/app/requirements-lock.txt)、[模板许可](skills/deck-studio/scripts/app/M1/TEMPLATE-LICENSE.txt)、[PPT Master 许可](skills/deck-studio/scripts/app/M0/engine/LICENSE) 及 lib 内各项许可。随包引擎为 PPT Master 7.2.0 的运行子集。模板规则的许可不能替代用户素材的授权。
3. 仅打包以 `ppt-studio-nqvexa/` 开头的单一专家目录，保留隐藏的 .codebuddy-plugin。写入文件后重新计算 checksums.json。不要打入任务目录、来源附件、临时凭证、历史项目、测试输出或构建脚本。外层文件不超过 500 个，ZIP 保持小于 20,000,000 字节。头像保留为 512×512 的 JPG 或 PNG，低于 500 KB。
4. 可用下方 Python 脚本从已解压的专家根目录重新打包。第一次请在副本上操作。它使用原清单作为允许列表，新增或删除运行文件时需审查并调整清单。输出采用独占创建防止覆盖。
5. 从新包再次解压，执行第 6 节，再测模板外主题、手动保存、版本冲突、外部改稿保护、精确回填和成片。上传前确认账号与标识。平台是否已占用名称、客户端工具授权、真实侧栏和最终审核均以对应账号的实际结果为准。

```python
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile, ZIP_DEFLATED
import json

root = Path.cwd().resolve()
assert root.name == 'ppt-studio-nqvexa'
manifest = root / 'checksums.json'
files = sorted(p for p in root.rglob('*') if p.is_file() and p != manifest)
paths = {p.relative_to(root.parent).as_posix(): p for p in files}
assert set(paths) == set(json.loads(manifest.read_text('utf-8')))
assert all(p.resolve().is_relative_to(root) and not p.is_symlink() for p in files)
checks = {n: sha256(p.read_bytes()).hexdigest() for n, p in paths.items()}
target = root.parent / (root.name + '-repacked.zip')
with ZipFile(target, 'x', ZIP_DEFLATED, compresslevel=9) as archive:
    for n, p in paths.items():
        archive.write(p, n)
    archive.writestr(root.name + '/checksums.json', json.dumps(checks, indent=2))
with ZipFile(target) as archive:
    assert archive.testzip() is None and len(archive.namelist()) <= 500
    assert all(sha256(archive.read(n)).hexdigest() == h for n, h in checks.items())
assert target.stat().st_size < 20_000_000
print(target)
```

