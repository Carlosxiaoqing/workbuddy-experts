# 文件查重、改名与分类整理 1.1.0 验收

[文件对照.html](文件对照.html)

使用合成输入，从最终 ZIP 运行演示。4 个样例，1 组同内容副本。对照 HTML、plan.json 和 files 中的 4 个副本，恢复后原名及字节一致。

在仓库根目录使用 Python 3.11 虚拟环境执行以下命令。第一组脚本覆盖三项技能，本包共计 47 项（含原功能回归）。

```bash
python -m pip install -r tools/batch/requirements.txt
python -IB tools/batch/test_packages.py
python -IB tools/qa/rename-plan-preflight/verify_preflight.py
```

桌面端待验。用[导入说明](../../../skills/rename-plan-preflight/README.md)中的提示运行，逐项核对结果及以下限制。

读取选定内容做精确查重，不递归，不跟随链接，不删除重复文件或修改原件。仅复制文件内容，不保留原有时间、扩展属性及硬链接关系。
