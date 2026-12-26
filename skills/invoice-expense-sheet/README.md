# 发票查重汇总与报销单生成 · 1.0.0

## 解决什么

批量读取带文字的PDF发票，按票号查重，生成Excel报销单和明细表，金额冲突或缺失的票单列待核。

## 适用／不适用

每批 1–100 份人民币电子发票 PDF，单页单票、含可提取文字和清晰的发票号码、开票日期、价税合计小写标签。扫描、加密、多页或字段不明的文件需人工核实。只按本批票据整理，不验真、不认定可报销、不提交。

## 导入与启用

在 WorkBuddy 技能管理中导入 [Skill 包](invoice-expense-sheet-1.0.0.zip)，启用后先运行合成示例。Python 3.11，需安装 `openpyxl==3.1.5 pypdf==7.4.2`。

## 直接复制的合成示例

> 用内置的七份模拟发票生成一份报销单，解释哪些没计入。

7 份示例中计入 3 张共 545.50 元，重复候选 1 张，2 张同号冲突与 1 张缺金额进待核。

## 本地验收

解压后进入 invoice-expense-sheet 目录，使用新的输出路径。替换示例中的目录为本机路径。

```bash
python -IB scripts/expense.py --demo --out 报销示例.xlsx
```

## 验证范围

本地自测通过；WorkBuddy 桌面未测；未提审/未发布。见 [样例文件和 8 项测试说明](../../tools/qa/invoice-expense-sheet/README.md)。

## 上架资料

[介绍、输入和输出](../../tools/listing/invoice-expense-sheet.md)
