# Excel多表合并查重 · 1.0.0

[下载 ZIP](excel-merge-review-1.0.0.zip) · [验收](../../tools/qa/excel-merge-review/README.md)

**解决什么**　门店交回来的表列顺序不同、有人漏填编号。一次生成汇总、合并明细、重复与缺号三个工作表，可按文件名、表名、行号复核。

**适用／不适用**　2–30 份纯值 XLSX 或 UTF-8 CSV，首行为列名，指定文本编号。保留所有明细，重复不等于多余。不会横向匹配金额、自动删行或保留公式样式。需要同号比金额可用[订单与名单对账助手](../../experts/csv-list-reconciliation/README.md)。

## 导入与启用

WorkBuddy → 专家·技能·连接器 → 技能 → 添加技能，导入上方 ZIP 并启用。在任务中选中本技能，提供本地文件和用于查重的列名。多工作表需指定同一个表名。仅在可信本地目录使用，生成文件含原始数据。运行环境需 Python 3.10+、openpyxl 3.1.5、defusedxml 0.7.1。

## 直接复制的合成示例

> 用两家模拟门店跑一次，给我合并后的 Excel，看看哪几行需要核实。

预计 5 行，编号 002 出现两次，另有一行缺号。核对页应有 3 行。东店缺备注，西店缺区域。

## 本地验收

从 ZIP 解压后的技能目录运行 `python3 -IB scripts/merge.py --demo --out 模拟汇总.xlsx`。仓库内另可执行 `python3 -IB tools/qa/excel-merge-review/verify.py`。

## 验证范围

macOS Python 3.11 合成用例 15 项通过，未在 WorkBuddy 桌面或真实业务文件上运行。CSV 按文本写入，数值编号、公式、隐藏行列和合并单元格需先另存规范的纯值副本。只核对明细行数，不加总金额。

## 上架资料

[展示文案与图标](../../tools/listing/excel-merge-review.md)
