# 供应商报价复核官 · 1.0.0

**Expert · [下载同目录 ZIP：supplier-quote-reviewer-1.0.0.zip](supplier-quote-reviewer-1.0.0.zip)**

**解决什么：** 先复核当前报价轮和可选旧版，只有口径明确、未漏关键供应商的物料才比含税到货总额。

**适用／不适用：** 适合采购报价复核与修订留档；不选中标商、不下单、不联系供应商。

## 导入与启用

1. 下载上面这个 **专家 ZIP**。打开 WorkBuddy 的「专家·技能·连接器 → 专家 → 我的专家」。如果你的版本提供本地专家导入/安装入口，用它选择 ZIP；不要传到「添加技能」，也不要用提审代替导入。若没有本地导入入口，保留 ZIP，先按下方本地验收走。
2. 在空白测试工作区新建任务，从专家入口选择并召唤「供应商报价复核官」，再粘贴示例。若不确定官方入口或权限，请先看[专家中心说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Expert-Center)和[专家包规范](https://open.workbuddy.cn/docs/expert)。

## 直接复制的合成示例

**需要准备：** 你确认的当前轮报价（纯值 XLSX 或 UTF-8 CSV/TSV）；要核上一轮时，两版均提供同字段 CSV/TSV 并给明确标签。

```text
召唤「供应商报价复核官」，跑内置模拟新旧报价，给我本地 HTML。缺运费或上一轮供应商不见的物料暂停比价，不代表报价撤回、不做采购决定。
```

**预期结果：** A、D 两项可比；A 的模拟乙最低 ¥212.00。B 缺当前运费、C 上一版供应商在当前版缺席，都暂停，不输出排名。

## 本地验收

进入**本仓库根目录**（应看见 `index.json` 与 `tools/`），使用本机 Python **3.9+**，无需安装第三方库。Windows 可把 `python3` 换成 `py -3`。只有单个下载的 ZIP 时，先[下载完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)或克隆，再运行：

```bash
python3 -I -B tools/qa/supplier-quote-reviewer/verify_reviewer.py
```

应看到 `Ran 22 tests` 与 `OK`。脚本解压仓库中对应的实际 ZIP 到临时目录，用合成数据调用。见[自测脚本](../../tools/qa/supplier-quote-reviewer/verify_reviewer.py) / [完整验收指南](../../tools/qa/supplier-quote-reviewer/README.md) / [模拟旧表](../../tools/qa/supplier-quote-reviewer/demo-previous.csv) / [模拟当前轮](../../tools/qa/supplier-quote-reviewer/demo-current.csv) / [预期报告](../../tools/qa/supplier-quote-reviewer/expected.json)。

## 验证范围

原交付记录：macOS Python 3.9.6 和 3.11.9 分别通过 22 项合成自测。**未实测 WorkBuddy 桌面导入与召唤**；本次核对相邻说明、测试入口、链接与原 ZIP 指纹，不代表市场审核或发布。

## 上架资料

[该版本上架资料与原始分类](../../tools/listing/supplier-quote-reviewer.md)。目录已收录，不等同市场审核或发布。
