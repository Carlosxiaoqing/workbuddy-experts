# 报价版本差异核对 · v1.0.0

**本地双版本自测通过，WorkBuddy 桌面未测；已按流程送 GitHub，不在 WorkBuddy 提审或发布。**

- [技能 ZIP](../../../skills/quote-revision-diff/quote-revision-diff-1.0.0.zip) · [模拟旧表](demo_old.csv) · [模拟新表](demo_new.csv) · [预期结果](expected.json) · [自测脚本](verify_revision.py)
- [分类、文案及原创图标](../../listing/quote-revision-diff.md)

## 可选桌面复核

在 WorkBuddy 的 **技能 → 添加技能 → 上传技能** 选择 ZIP，启用「报价版本差异核对」。新任务使用空白测试文件夹，选中技能并发送：

> 使用内置模拟新旧报价跑一遍，给我 HTML。不要修改原表，不要把空白当零。

确切预期：A 物料单价差 +1.50，交期 +1 天；B 新版运费空白、C 旧表重复、F 币种变化都待核。D 新版未见（不代表撤回），E 新增，不提采购排名。不附任何输入时应询问旧版和新版，而不是按文件日期自行判断。

## 离线

在仓库根目录运行 `python3 -I -B tools/qa/quote-revision-diff/verify_revision.py`（Windows 可用 `py -3`）。应为 24 项通过，实测 Mac Python 3.9.6 与 3.11.9。所有资料为合成数据。

需求参考：[WorkBuddy 企业版采购比价留档](https://www.workbuddy.cn/enterprise/solutions/role-supplychain)；这是官方场景案例，不是实时下载排行。
