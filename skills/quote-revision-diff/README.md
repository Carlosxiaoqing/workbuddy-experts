# 报价版本差异核对 · 1.0.0

**Skill · [下载同目录 ZIP：quote-revision-diff-1.0.0.zip](quote-revision-diff-1.0.0.zip)**

**解决什么：** 逐项比较明确指定的旧版和新版供应商报价，标调价、运费、交期和缺项。空值不补零，口径不同不算差额。

**适用／不适用：** 适合询价修订与版本留档；不按文件日期选择有效版，不把新版未见当撤回，也不排名。

## 导入与启用

1. 下载上面这个 **Skill ZIP**，不用解压。打开 WorkBuddy 的「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择 ZIP。
2. 在「已安装」确认「报价版本差异核对」已启用，再新建空白任务、显式选中该技能，粘贴下面的示例。[官方技能上传与启用说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)。

## 直接复制的合成示例

**需要准备：** 同表头的两份 UTF-8 CSV/TSV，并明确旧版、新版与版本标签。不直接接受 XLSX 作双版对照。

```text
使用「报价版本差异核对」运行内置的新旧报价，实际生成本地 HTML。把正常的价格和交期变化与空白、重复、币种变化分开，不修改原表。
```

**预期结果：** A 物料单价 +1.50、交期 +1 天；B 运费空白、C 旧表重复、F 币种变化待核。D 在新版未见，E 新增。

## 本地验收

进入**本仓库根目录**（应看见 `index.json` 与 `tools/`），使用本机 Python **3.9+**，无需安装第三方库。Windows 可把 `python3` 换成 `py -3`。只有单个下载的 ZIP 时，先[下载完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)或克隆，再运行：

```bash
python3 -I -B tools/qa/quote-revision-diff/verify_revision.py
```

应看到 `Ran 24 tests` 与 `OK`。脚本解压仓库中对应的实际 ZIP 到临时目录，用合成数据调用。见[自测脚本](../../tools/qa/quote-revision-diff/verify_revision.py) / [完整验收指南](../../tools/qa/quote-revision-diff/README.md) / [模拟旧版](../../tools/qa/quote-revision-diff/demo_old.csv) / [模拟新版](../../tools/qa/quote-revision-diff/demo_new.csv) / [预期报告](../../tools/qa/quote-revision-diff/expected.json)。

## 验证范围

原交付记录：macOS Python 3.9.6 和 3.11.9 分别通过 24 项合成自测。**未实测 WorkBuddy 桌面导入与召唤**；本次核对相邻说明、测试入口、链接与原 ZIP 指纹，不代表市场审核或发布。

## 上架资料

[该版本上架资料与原始分类](../../tools/listing/quote-revision-diff.md)。目录已收录，不等同市场审核或发布。
