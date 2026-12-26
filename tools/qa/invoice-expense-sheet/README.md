# 发票查重汇总与报销单生成 1.0.0 验收

[发票查重与报销单.xlsx](发票查重与报销单.xlsx)

使用合成输入，从最终 ZIP 运行演示。7 份示例中计入 3 张共 545.50 元，重复候选 1 张，2 张同号冲突与 1 张缺金额进待核。

在仓库根目录使用 Python 3.11 虚拟环境执行以下命令。第一组脚本覆盖三项技能，本包共计 8 项（含原功能回归）。

```bash
python -m pip install -r tools/batch/requirements.txt
python -IB tools/batch/test_packages.py
```

桌面端待验。用[导入说明](../../../skills/invoice-expense-sheet/README.md)中的提示运行，逐项核对结果及以下限制。

扫描、加密、多页或字段不明的文件需人工核实。只按本批票据整理，不验真、不认定可报销、不提交。
