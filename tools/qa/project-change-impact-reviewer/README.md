# 会议纪要转Excel待办清单 · 1.1.0 验收

[正式 ZIP](../../../experts/project-change-impact-reviewer/project-change-impact-reviewer-1.1.0.zip) · [运行说明](../../../experts/project-change-impact-reviewer/README.md) · [合成输出](会议待办.xlsx)

从仓库根目录执行下列回归。使用 Python 3.10+。生成 Excel 另需 openpyxl 3.1.5，无此依赖可先生成 HTML 核对页。全量回归需安装上述版本。43 项通过。36 项原项目依赖回归加 7 项会议测试，含公式式文本保真、冲突隔离、原文定位、不覆盖、日期和跟进表。

```sh
python -IB tools/qa/project-change-impact-reviewer/verify_impact.py
```

原延期影响分析继续保留。使用 [已确认任务台账](samples/demo-plan.json) 与 [字段说明](schema.md) 核对 [示例输出](expected/impact-review.md)。包内 change-impact-core/scripts/check_impact.py 支持 --demo 和 --output-dir。

## 桌面复测

在空工作区召唤对应版本，使用内置示例。模拟日期 2026-12-15。共 7 项，4 项待核，截止日已过、今日到期、未到期各 1 项。实际进度全部未确认。核对原文行和引用，测试进度下拉，另跑原项目依赖样例。实际操作结果另记，审核与发布状态见仓库索引。
