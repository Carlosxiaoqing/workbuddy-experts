# 经营与决策汇报PPT · 验收

这里仅放合成样例。[WorkBuddy 官方 PPT 实践](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Practice-Cases/Practice-Two) 已覆盖 PPT 生成和编辑、项目复盘。此包做有明确决策、事实出处和缺值控制的评审稿，不做通用 PPT 设计。

## 复跑最终 ZIP

在**仓库根目录**运行。准备本机 Python 3.10+，在独立环境手动安装 [依赖清单](requirements.txt)。需要中文外观与预览一致时，建议安装 `Noto Sans CJK SC`。

```sh
python3 -I -B tools/qa/decision-brief-deck/verify_deck.py
QA_SOFFICE="/已安装目录/soffice" python3 -I -B tools/qa/decision-brief-deck/verify_deck.py
```

首行跳过可选 PDF 项；只有已安装可信本地 LibreOffice 时才跑第二行。测试读取 [正式 ZIP](../../../experts/decision-brief-deck/decision-brief-deck-1.1.0.zip) 并解包到临时目录，调用实际入口，不运行开发目录下的副本。

## 欲直接执行一次

手动解压专家 ZIP 到测试目录；在含 `decision-brief-deck/` 的位置运行。输出必须为**新绝对路径**，父目录存在，目标目录不能已存在。

```sh
python3 -I -B decision-brief-deck/skills/decision-brief-core/scripts/build_deck.py --demo --output-dir "/你的测试父目录/decision-demo"
```

换自己的确认简报时用 `--brief "/本机路径/confirmed-brief.json"` 代替 `--demo`，字段按 [合成 JSON](samples/demo-brief.json)；仅 1 个决策，最多 6 条事实、6 个出处、1 个同口径指标和 6 个指标点，最多 4 个待确认事项，1–5 个拟议行动。数值是十进制字符串，缺值用 `null` 和缺值原因。独立指标 CSV 通过 `--metric-csv "/本机路径/metrics.csv"` 明确提供，须匹配 [空 points 简报](samples/csv-brief.json) 与 [四列指标表](samples/metrics.csv)；不会混合两套数值。可显式加 `--pdf-with "/安装目录/soffice"`。出错不冒充有成品。

## WorkBuddy 桌面核对（未实测）

1. 按 [版本页](../../../experts/decision-brief-deck/README.md) 在空白工作区跑合成提示。没有专家本地导入入口就记未测，不走发布表单。
2. 对照这份 [可编辑样例](preview/brief.pptx)、[7 页 PDF](preview/brief.pdf) 与 [检查报告](preview/qa.json)。第 4 页「编辑数据」应仅有 22 和 36；可在本地复制件把 22 改成 25，图柱应更新（不要改原样例）。第 5 页西区待确认，第 7 页来源；状态 `needs_confirmation`。
3. 检查字体回退、标题/图表/来源有无裁断重叠；另试无决策或两套口径冲突，确认专家先补信息，不伪造来源。备注与图表内嵌工作簿是有意输出，已有 [PPT 发出前检查](../../../skills/pptx-handoff-check/README.md) 可能提示这些对象，外发前请人工判断。

## 通过记录

旧版 Linux Python 3.12.16 + python-pptx 1.0.2 通过 34 项，覆盖最终 ZIP 结构/头像、原生可编辑对象和工作簿、零/负数/小数、缺值、来源、CSV 与 JSON、六点边界、长文拒绝、两口径不合并、公式样标签拒绝、输入符号链接拒绝、不覆盖、权限、链接仅为文本及可选 PDF。LibreOffice 和 Poppler 渲染了最终合成输出，逐页看过 7 页。该结论不外推到别的文案或软件。当前版本状态见仓库索引。

## 1.1.0 本地验收

从仓库根目录运行 `python -IB tools/decks/test_workflows.py`。使用 [测试依赖](../../decks/requirements.txt) 和 Python 3.10+。脚本解压最终 ZIP，在临时目录执行实际入口，三个流程合计 30 项。此包计入 45 项（含上文单独列出的原评审测试，如适用）。对比内嵌图表、来源行与两期合计。拒绝公式、重复和缺期。另跑 34 项项目评审回归。

模拟 4 家门店，上期合计 400,000 元，本期 448,000 元，增长 12%。第 2 页图表可编辑，第 3 页首行南站店减少 12,500 元。另跑原评审样例，西区仍待确认。

[包与合成样稿](../../../experts/decision-brief-deck/README.md) 可用于桌面复测。先在空工作区运行样例，再以副本检查编辑、投屏与备注。平台状态见版本索引。
