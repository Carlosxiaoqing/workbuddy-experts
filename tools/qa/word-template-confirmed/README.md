# Excel批量填Word表单 1.1.0 验收

[第0002行-陈晓.docx](第0002行-陈晓.docx) · [第0003行-陈晓.docx](第0003行-陈晓.docx) · [生成清单.xlsx](生成清单.xlsx)

使用合成输入，从最终 ZIP 运行演示。名单含两位同名者，两份通知文件按行号区分，20 位编号保留开头的零。第 4 行缺部门，只在清单中标记。

在仓库根目录使用 Python 3.11 虚拟环境执行以下命令。第一组脚本覆盖三项技能，本包共计 34 项（含原功能回归）。

```bash
python -m pip install -r tools/batch/requirements.txt
python -IB tools/batch/test_packages.py
python -IB tools/qa/word-template-confirmed/verify_fill.py
```

桌面端待验。用[导入说明](../../../skills/word-template-confirmed/README.md)中的提示运行，逐项核对结果及以下限制。

缺项、公式、错误值和不可靠的数字格式列入核对。编号须存为文本。不能猜填普通空格，不代签或发送。
