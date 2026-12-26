# 会议纪要转Excel待办清单 · 1.1.0

[下载专家包](project-change-impact-reviewer-1.1.0.zip) · [查看合成样例](../../tools/qa/project-change-impact-reviewer/会议待办.xlsx)

## 解决什么

从会议纪要或聊天记录整理负责人和截止日，生成可筛选的待办表，分开标出缺项和冲突，还能查延期影响。可筛选的 Excel 清单，含实际进度下拉框、备注和原文核对页。若另给已确认的任务依赖表，还可生成项目变更影响报告。

## 适用／不适用

粘贴或指定 UTF-8 文本纪要或聊天记录，说明判断日期。专家依据原文拟草稿，无需用户手写表格。冲突或证据不足的分工不进入已核实字段。进度由人手动更新，日期为生成时快照。原文页含内部信息。不接日历、不发送催办、不猜依赖。

## 导入与启用

在 WorkBuddy 专家页按版本核对并启用。如需离线验证，在可信目录解压后进入 `project-change-impact-reviewer`。使用 Python 3.10+。生成 Excel 另需 openpyxl 3.1.5，无此依赖可先生成 HTML 核对页。输出需指定新文件路径。

## 直接复制的合成示例

> 用内置例会纪要生成 Excel 待办表，分开列出今天到期和分工不清的事项。

模拟日期 2026-12-15。共 7 项，4 项待核，截止日已过、今日到期、未到期各 1 项。实际进度全部未确认。核对原文行和引用，测试进度下拉，另跑原项目依赖样例。

## 本地验收

```sh
python -IB skills/meeting-action-proof/scripts/board.py --demo --out "/已有目录/会议待办.xlsx"
```

[完整验收方法](../../tools/qa/project-change-impact-reviewer/README.md) · 共 43 项。36 项原项目依赖回归加 7 项会议测试，含公式式文本保真、冲突隔离、原文定位、不覆盖、日期和跟进表。

## 验证范围

本地自测通过；WorkBuddy 桌面未测；未提审/未发布。只用合成数据验证脚本，没有验证实际客户文件。

## 上架资料

[展示信息及示例](../../tools/listing/project-change-impact-reviewer.md) · [按版本核对状态](../../index.json)
