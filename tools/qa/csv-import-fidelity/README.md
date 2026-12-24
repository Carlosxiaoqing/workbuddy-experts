# CSV 导入保真检查 v1.0.1 · 验收

**本地自测通过；待用户做 WorkBuddy 桌面验收；未提审、未发布。**

- [技能 ZIP](../../../skills/csv-import-fidelity/csv-import-fidelity-1.0.1.zip)
- [模拟 CSV](demo.csv) · [预期结果](expected.json) · [自动验收脚本](verify_fidelity.py)

## WorkBuddy 桌面验收

1. 在空白工作区打开 **专家·技能·连接器 → 技能 → 添加技能 → 上传技能**。选择上面的 ZIP，启用「CSV 导入保真检查」。使用环境已有的 Python 3.9+；不需要 Excel 或 API Key 做本次脚本验收。
2. 新建任务选择技能，发：
   > 用「CSV 导入保真检查」内置模拟 CSV 实际跑一次，输出 HTML，不打开 Excel，不修改测试表，也不把原始单元格值写进报告。
3. 应看到 **5 条数据记录、1 条列宽异常、4 个文本候选列**。物理第 6 行列宽为 4，应为 6。「编号」提示前导零、「流水号」提示长数字、「批次码」提示日期/时间或科学计数样式、「备注」提示可能自动转换；「金额」不应该被判成文本候选。
4. 不提供文件时再问「检查我的 CSV」，预期要求提供原始 CSV，不自行扫描目录，不宣称恢复已丢的编号。

失败只回报系统、WorkBuddy 版本、步骤和错误文字。不要发送含客户标识的真实表。

## 离线复测

在仓库根目录运行：

```sh
python3 -I -B tools/qa/csv-import-fidelity/verify_fidelity.py
```

Windows 可用 `py -3`。预期 `Ran 34 tests`、`OK`。本版 Linux Python 3.12 / 3.13 各通过 34 项，重点覆盖前导零、长编号、小数及百分数的 15 位有效数字边界、普通正负小数与表达式区分、区域相关样式、跨行字段、列宽错位和报告不暴露单元格值。不等同于实际 Excel 或 WorkBuddy 桌面实测。

选题依据：2026-12-16（北京时间）[腾讯 SkillHub 办公效率列表](https://api.skillhub.cn/api/skills?category=office-efficiency&sortBy=downloads&pageSize=14)中 Excel / XLSX 条目显示 568,226 次下载（不是 WorkBuddy 原生榜单）。转换行为参考[微软官方 Excel 数据导入说明](https://support.microsoft.com/en-us/excel/data-import-and-analysis-options-in-excel)与[保留前导零和长数字](https://support.microsoft.com/en-us/excel/keeping-leading-zeros-and-large-numbers)。
