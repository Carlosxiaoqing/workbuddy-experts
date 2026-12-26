# Word自动排版与模板套用 · 1.0.0

[下载 word-template-format-1.0.0.zip](word-template-format-1.0.0.zip)

## 解决什么

把 Word 报告、论文或公文按样稿自动排版，统一标题、字体、行距和页边距，另存可编辑文档和核对清单。

## 适用／不适用

给一份已有的 Word 原稿和单位 DOCX 样稿，没有样稿也可以使用通用格式。按样稿统一文档标题、一至三级标题和正文的字体、字号、段距、缩进和行距。保留原件，交付可编辑的排版结果和逐项核对清单。

单节文档可调整页边距。保留原稿的表格、图片、页眉页脚和自动编号，不复制样稿内容。复杂段落会跳过，目录与分页请在 Word 或 WPS 中核对。名单逐行填表请使用 Excel批量填Word表单。

## 导入与启用

在 WorkBuddy 中核对名称和版本。如需本地验收，将 ZIP 解压到新目录，进入 `word-template-format/`，按包内说明运行。需要 Python 3.10+、python-docx 1.2.0 与 lxml 6.1.1。可运行 `python3 -IB scripts/format_docx.py --demo --out 样例` 或将演示参数替换为 `--source 原稿.docx --template 样稿.docx`。

## 直接复制的合成示例

> 用内置样稿演示 Word 一键排版，给我原稿、套版结果和核对清单。

用内置样稿统一模拟报告的 6 段文字，保留表格，核对清单中能看到各层级取自样稿的哪一段。

## 本地验收

共通过 41 项本地检查，含套版、原稿保护及跳过复杂内容。已渲染合成原稿、样稿和排版结果。详见[测试步骤与预期结果](../../tools/qa/word-template-format/README.md)。

## 验证范围

2026-12-26 企业账号免费提交审核，当前版本审核中，尚未公开。平台 ID 为 `os_f16acb8d868e2ee2`。

WorkBuddy 客户端运行解包脚本，合成演示通过。原生导入与召唤未验证。6 段文字按样稿应用 19、15、12 磅，保留原表格并生成核对清单。 [提交记录](../../tools/maintenance/review-20261226.md) · [实测验收](../../tools/candidates/workbuddy/试用验收.md)

合成样例不代表真实材料的识别准确率。

## 上架资料

[简介、示例和图标](../../tools/listing/word-template-format.md) · [版本状态](../../index.json)
