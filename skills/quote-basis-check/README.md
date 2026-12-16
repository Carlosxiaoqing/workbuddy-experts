# 采购报价口径核对 · 1.0.0

**Skill · [下载同目录 ZIP：quote-basis-check-1.0.0.zip](quote-basis-check-1.0.0.zip)**

**解决什么：** 把同轮供应商报价统一到含税到货总额，并按物料给出可追溯的差额。税率、运费、规格或起订量不清时保留待核。

**适用／不适用：** 适合采购、行政、成本复核；不用于跨币种换算、采购决策或自动发给供应商。

## 导入与启用

1. 下载上面这个 **Skill ZIP**，不用解压。打开 WorkBuddy 的「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择 ZIP。
2. 在「已安装」确认「采购报价口径核对」已启用，再新建空白任务、显式选中该技能，粘贴下面的示例。[官方技能上传与启用说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)。

## 直接复制的合成示例

**需要准备：** 单张纯值 XLSX、UTF-8 CSV 或 TSV；多工作表要指定表名。真实表应含供应商、物料、需求量、单价、税费、运费和起订量。

```text
使用「采购报价口径核对」运行内置模拟报价，实际输出本地 HTML。先说哪些项目不能比较，再列可比项目的含税到货总价和原表行号，不改报价、不发消息。
```

**预期结果：** 5 行、2 项物料、1 项待核。A-01 的模拟乙最低 ¥1,090.00，模拟甲为 ¥1,137.40，差 ¥47.40；B-02 缺税率且起订量超需求，不排名。

## 本地验收

进入**本仓库根目录**（应看见 `index.json` 与 `tools/`），使用本机 Python **3.9+**，无需安装第三方库。Windows 可把 `python3` 换成 `py -3`。只有单个下载的 ZIP 时，先[下载完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)或克隆，再运行：

```bash
python3 -I -B tools/qa/quote-basis-check/verify_quote.py
```

应看到 `Ran 45 tests` 与 `OK`。脚本解压仓库中对应的实际 ZIP 到临时目录，用合成数据调用。见[自测脚本](../../tools/qa/quote-basis-check/verify_quote.py) / [完整验收指南](../../tools/qa/quote-basis-check/README.md) / [模拟报价](../../tools/qa/quote-basis-check/demo.csv) / [预期报告](../../tools/qa/quote-basis-check/expected.json)。

## 验证范围

原交付记录：macOS Python 3.9.6 和 3.11.9 分别通过 45 项合成自测。**未实测 WorkBuddy 桌面导入与召唤**；本次核对相邻说明、测试入口、链接与原 ZIP 指纹，不代表市场审核或发布。

## 上架资料

[该版本上架资料与原始分类](../../tools/listing/quote-basis-check.md)。目录已收录，不等同市场审核或发布。
