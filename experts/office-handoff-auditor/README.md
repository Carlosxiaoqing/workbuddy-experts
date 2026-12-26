# 文件发出前查漏件和隐藏信息 · 1.1.0

[下载专家包](office-handoff-auditor-1.1.0.zip) · [查看合成样例](../../tools/qa/office-handoff-auditor/文件外发检查.html)

## 解决什么

发给客户前，批量查压缩包缺件、表格隐藏行、文档修订、演示备注和附件，按文件列出位置和处理建议。一份本地 HTML 或 JSON，列出未查完、需复核和范围内无提醒的文件及建议。

## 适用／不适用

选定的 1–12 个本地文件，支持 DOCX、XLSX、PPTX、PDF、ZIP 和 CSV/TSV。可附必交清单。只读，不改文件，不代发。ZIP 不递归，Word 仅查常规正文结构和批注部件，不核实正文敏感信息或版式，不保证脱敏。

## 导入与启用

在 WorkBuddy 专家页按版本核对并启用。如需离线验证，在可信目录解压后进入 `office-handoff-auditor`。使用 Python 3.10+。仅 PDF 检查需要 pypdf 7.4.2，未安装时其他文件仍可处理。输出需指定新文件路径。

## 直接复制的合成示例

> 用内置样例演示发给客户前要检查什么，给我一份带位置的清单。

合成演示共 6 份需复核。检查 ZIP 缺证照、CSV 第 6 行、PPT 第 2 页、Excel 第 3 张表深度隐藏、PDF 第 1 页批注、Word 第 2 段修订和第 3 段隐藏。未安装 PDF 依赖时应有 1 项未完成和 5 项需复核。

## 本地验收

```sh
python -IB skills/office-handoff-core/scripts/audit.py --full-demo --out "/已有目录/文件外发检查.html"
```

[完整验收方法](../../tools/qa/office-handoff-auditor/README.md) · 共 36 项。27 项原有回归加 9 项多格式测试，包含隔离环境缺少 PDF 依赖、损坏文件、原件保护、模块来源和位置核对。

## 验证范围

本地自测通过；WorkBuddy 桌面未测；未提审/未发布。只用合成数据验证脚本，没有验证实际客户文件。

## 上架资料

[展示信息及示例](../../tools/listing/office-handoff-auditor.md) · [按版本核对状态](../../index.json)
