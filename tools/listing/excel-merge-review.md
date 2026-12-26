# Excel多表合并查重 · Excel Merge and Duplicate Review · 1.0.0

[图标](assets/excel-merge-review.png) · [验收](../qa/excel-merge-review/README.md) · [下载](../../skills/excel-merge-review/excel-merge-review-1.0.0.zip)

把各门店的 Excel 和 CSV 合成一张总表，按订单号标出重复与缺号，保留来源和行号。

Combine value-only Excel and CSV exports into one editable workbook. Flag repeated and blank IDs with source rows.

把各门店日报按列名追加，缺列补空并在汇总页列明。按文本编号标记全部重复行和缺号，保留来源、表名与行号，方便逐笔核实。

工具 → 办公。适合门店运营、销售助理和行政。依赖 Python 3.10+、openpyxl 3.1.5 和 defusedxml 0.7.1。

2 至 30 份纯值 XLSX 或 UTF-8 CSV、文本编号列、多表时共同表名。

带汇总、合并明细、重复与缺号的可编辑 Excel 工作簿。

只读指定文件，写入新工作簿，不上传、不删行。

## 试试这样用

- 用两家模拟门店跑一次，给我合并后的 Excel，看看哪几行需要核实。 / Run the two-store demo and show rows that need review.
- 把这几份门店日报按列名合并，按订单号查重，保留重复行和原行号。 / Combine these daily exports by header and flag repeated order IDs without dropping rows.
- 合并我上传的报名表，用报名编号找重复和空编号，另列各表缺少的列。 / Merge the registration lists and report duplicate and missing registration IDs.

2026-12-26 企业账号已公开发布。市场展示分类为数据分析、办公协同。
