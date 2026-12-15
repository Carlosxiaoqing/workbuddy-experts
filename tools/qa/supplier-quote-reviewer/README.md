# 供应商报价复核官 · v1.0.0

**本地自测通过；WorkBuddy 桌面未测；未提审/未发布。** GitHub 合并不需要等待桌面复核。

- [专家 ZIP](../../../experts/supplier-quote-reviewer/supplier-quote-reviewer-1.0.0.zip)
- [模拟旧表](demo-previous.csv) · [模拟当前轮](demo-current.csv) · [预期报告](expected.json) · [模块来源和指纹](components.json)
- [自测脚本](verify_reviewer.py) · [上架文案、行业及头像](../../listing/supplier-quote-reviewer.md)

## 可选桌面复核

1. 在 WorkBuddy 的 **专家 → 我的专家** 中，如果当前版本有本地专家导入/安装入口，导入专家 ZIP；找不到入口时不要把专家 ZIP 当普通 Skill 上传或为了验收而提审。
2. 在隔离测试工作区召唤本专家。发送：「用内置模拟新旧报价复核版本差异和同口径到货总额，给我本地 HTML，不做采购决定。」
3. 预期 A、D 可比较；A 的模拟乙是 212.00 元且为本组最低。B 缺当前运费、C 上一版有供应商当前未见，均不应有任何排序金额。新版未见不能写成撤回。
4. 在新任务附一个文件但不确认当前版次。不应按文件日期或内容推断版次并给出排名。

无需真实报价、账户或外部连接器。记录失败步骤即可，不上传真实供应商信息。

## 离线自测

在仓库根目录运行 `python3 -I -B tools/qa/supplier-quote-reviewer/verify_reviewer.py`（Windows 可用 `py -3`）。预期 22 项通过，Mac Python 3.9.6 与 3.11.9 均通过。这不代表 WorkBuddy 桌面已实测。

规范：[WorkBuddy 官方 Expert ZIP 和类目](https://open.workbuddy.cn/docs/expert)。需求：[WorkBuddy 官方采购比价与历史留档案例](https://www.workbuddy.cn/enterprise/solutions/role-supplychain)。两份合成报价不是客户数据。内置核对模块来自同仓已验版本，无其它第三方脚本。
