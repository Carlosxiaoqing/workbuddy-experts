# 办公文件交付验收官 · 1.0.1

**Expert · [下载同目录 ZIP：office-handoff-auditor-1.0.1.zip](office-handoff-auditor-1.0.1.zip)**

**解决什么：** 在一份本地报告里复核已点名的 ZIP、CSV/TSV、PPTX 文件。分别显示未完成、需复核和规则范围内无提醒。

**适用／不适用：** 适合办公文件交付前抽查；不支持 PDF、Word、XLSX 或压缩包内层，也不核定合法性、版式或恶意软件。

## 导入与启用

1. 下载上面这个 **专家 ZIP**。打开 WorkBuddy 的「专家·技能·连接器 → 专家 → 我的专家」。如果你的版本提供本地专家导入/安装入口，用它选择 ZIP；不要传到「添加技能」，也不要用提审代替导入。若没有本地导入入口，保留 ZIP，先按下方本地验收走。
2. 在空白测试工作区新建任务，从专家入口选择并召唤「办公文件交付验收官」，再粘贴示例。若不确定官方入口或权限，请先看[专家中心说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Expert-Center)和[专家包规范](https://open.workbuddy.cn/docs/expert)。

## 直接复制的合成示例

**需要准备：** 最多 12 个明确指定的本地文件；ZIP 可附必交清单，CSV 可指定文本列。演示用包内组合样例。

```text
召唤「办公文件交付验收官」，运行内置模拟 ZIP、CSV、PPTX，实际输出本地 HTML。列出待核问题和位置，不读其它目录，不修改或发送。
```

**预期结果：** 3 个文件需复核，0 个未完成，0 个范围内无提醒：ZIP 证照缺件、CSV 第 6 行列宽错位、PPTX 第 2 页隐藏且含批注和备注。

## 本地验收

进入**本仓库根目录**（应看见 `index.json` 与 `tools/`），使用本机 Python **3.9+**，无需安装第三方库。Windows 可把 `python3` 换成 `py -3`。只有单个下载的 ZIP 时，先[下载完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)或克隆，再运行：

```bash
python3 -I -B tools/qa/office-handoff-auditor/verify_auditor.py
```

应看到 `Ran 27 tests` 与 `OK`。脚本解压仓库中对应的实际 ZIP 到临时目录，用合成数据调用。见[自测脚本](../../tools/qa/office-handoff-auditor/verify_auditor.py) / [完整验收指南](../../tools/qa/office-handoff-auditor/README.md) / [预期组合报告](../../tools/qa/office-handoff-auditor/expected.json) / [模块来源](../../tools/qa/office-handoff-auditor/components.json)。

## 验证范围

本版终包：Linux Python 3.12 和 3.13 分别通过 27 项合成自测。**未实测 WorkBuddy 桌面导入与召唤**；本次从最终 ZIP 运行真实组合专家入口并与 CSV 1.0.1 源包比对脚本指纹，不代表市场审核或发布。

## 上架资料

[该版本上架资料与原始分类](../../tools/listing/office-handoff-auditor.md)。目录已收录，不等同市场审核或发布。

本版集成 CSV 导入保真检查 1.0.1；ZIP/PPTX 两组件保持 1.0.0。复测含 16 位有效数字小数、合法带符号小数、疑似公式、三个格式混合及 HTML 不回显原始数值；不是在线或桌面端验收。
