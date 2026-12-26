# 会议催办前核对 · 1.0.0

> 独立入口已下架。请使用 [会议纪要转Excel待办清单](../../experts/project-change-impact-reviewer/README.md)。此处保留历史验收资料。

**Skill · [下载同目录 ZIP：meeting-action-proof-1.0.0.zip](meeting-action-proof-1.0.0.zip)**

**解决什么：** 催办前逐行核对行动事项是否有纪要原句、明确责任人及截止日，再按指定日期区分到期和待核。日期到了并不代表任务没完成。

**适用／不适用：** 适合项目负责人对照纪要；不连会议、日历或邮箱，不替任何人发催办或推断完成状态。

## 导入与启用

1. 下载上面这个 **Skill ZIP**，不用解压。打开 WorkBuddy 的「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择 ZIP。
2. 在「已安装」确认「会议催办前核对」已启用，再新建空白任务、显式选中该技能，粘贴下面的示例。[官方技能上传与启用说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)。

## 直接复制的合成示例

**需要准备：** UTF-8 `.txt`/`.md` 纪要、行动草稿 CSV、一个判断日期。内置模拟已备齐。

```text
使用「会议催办前核对」跑内置模拟纪要和草稿，以 2026-12-15 为判断日期。生成本地 HTML，把缺原句、责任人冲突或缺截止日的项列待核。不要催办或建日程。
```

**预期结果：** 7 条中 4 条待人工核对，其余分别 1 条已过截止、1 条今日到期、1 条未到期。同名演示窗口的两条冲突都应停下。

## 本地验收

进入**本仓库根目录**（应看见 `index.json` 与 `tools/`），使用本机 Python **3.9+**，无需安装第三方库。Windows 可把 `python3` 换成 `py -3`。只有单个下载的 ZIP 时，先[下载完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)或克隆，再运行：

```bash
python3 -I -B tools/qa/meeting-action-proof/verify_proof.py
```

应看到 `Ran 28 tests` 与 `OK`。脚本解压仓库中对应的实际 ZIP 到临时目录，用合成数据调用。见[自测脚本](../../tools/qa/meeting-action-proof/verify_proof.py) / [完整验收指南](../../tools/qa/meeting-action-proof/README.md) / [模拟纪要](../../tools/qa/meeting-action-proof/demo.md) / [模拟草稿](../../tools/qa/meeting-action-proof/demo.csv) / [预期报告](../../tools/qa/meeting-action-proof/expected.json)。

## 验证范围

原交付记录：macOS Python 3.9.6 和 3.11.9 分别通过 28 项合成自测。**未实测 WorkBuddy 桌面导入与召唤**；本次核对相邻说明、测试入口、链接与原 ZIP 指纹，不代表市场审核或发布。

## 上架资料

[该版本上架资料与原始分类](../../tools/listing/meeting-action-proof.md)。目录已收录，不等同市场审核或发布。
