# CSV 导入保真检查 · 1.0.0

**Skill · [下载同目录 ZIP：csv-import-fidelity-1.0.0.zip](csv-import-fidelity-1.0.0.zip)**

**解决什么：** 在把 CSV/TSV 导入 Excel **之前**找出可能被自动改掉的值：编号前导零、超过 15 位的流水号、像日期或科学计数法的批次码，以及列数错位。报告只给列名和源行号，不写原值。

**适用／不适用：** 适合核对订单、商品码、邮编及交付明细；不适合修复已经被 Excel 改写的号码，不代替 Excel 导入预览，也不把所有金额列都设为文本。

## 导入与启用

1. 下载上面这个 **Skill ZIP**，不用解压。打开 WorkBuddy 的「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择 ZIP。
2. 在「已安装」确认「CSV 导入保真检查」已启用，再新建空白任务、显式选中该技能，粘贴下面的示例。[官方技能上传与启用说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)。

## 直接复制的合成示例

**需要准备：** 原始 UTF-8 `.csv` 或 `.tsv`（不是 `.xlsx`）；可说明分隔符或哪些列必须保留文本，例如「编号」。先用包内合成样例，无须上传真实明细。

```text
使用「CSV 导入保真检查」跑内置模拟 CSV，实际生成本地 HTML。告诉我哪些列应考虑按文本导入，以及哪一行列数对不上。不要打开 Excel、改原表或在报告里写出单元格原值。
```

**预期结果：** 5 条记录，**第 6 物理行**列数异常，4 个文本候选列：编号、流水号、批次码、备注。金额列不是候选；报告没有模拟编号原值。

## 本地验收

进入**本仓库根目录**（应看见 `index.json` 与 `tools/`），使用本机 Python **3.9+**，无需安装第三方库。Windows 可把 `python3` 换成 `py -3`。只有单个下载的 ZIP 时，先[下载完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)或克隆，再运行：

```bash
python3 -I -B tools/qa/csv-import-fidelity/verify_fidelity.py
```

应看到 `Ran 25 tests` 与 `OK`。脚本解压仓库中对应的实际 ZIP 到临时目录，用合成数据调用。见[自测脚本](../../tools/qa/csv-import-fidelity/verify_fidelity.py) / [完整验收指南](../../tools/qa/csv-import-fidelity/README.md) / [模拟 CSV](../../tools/qa/csv-import-fidelity/demo.csv) / [预期报告](../../tools/qa/csv-import-fidelity/expected.json)。

## 验证范围

原交付记录：macOS Python 3.9.6 和 3.11.9 分别通过 25 项合成自测。**未实测 WorkBuddy 桌面导入与召唤**；本次核对相邻说明、测试入口、链接与原 ZIP 指纹，不代表市场审核或发布。

## 上架资料

[该版本上架资料与原始分类](../../tools/listing/csv-import-fidelity.md)。目录已收录，不等同市场审核或发布。
