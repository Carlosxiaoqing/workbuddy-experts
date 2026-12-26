# 文件发出前查漏件和隐藏信息 · 1.1.0 验收

[正式 ZIP](../../../experts/office-handoff-auditor/office-handoff-auditor-1.1.0.zip) · [运行说明](../../../experts/office-handoff-auditor/README.md) · [合成输出](文件外发检查.html)

从仓库根目录执行下列回归。使用 Python 3.10+。仅 PDF 检查需要 pypdf 7.4.2，未安装时其他文件仍可处理。全量回归需安装上述版本。36 项通过。27 项原有回归加 9 项多格式测试，包含隔离环境缺少 PDF 依赖、损坏文件、原件保护、模块来源和位置核对。

```sh
python -IB tools/qa/office-handoff-auditor/verify_auditor.py
```

[组件指纹](components.json) · [原三件样例预期输出](expected.json)。原三件演示使用 --demo。支持直接用 --files 传入绝对路径，ZIP 清单和 CSV 文本列配置见包内 references/task.md。

## 桌面复测

在空工作区召唤对应版本，使用内置示例。合成演示共 6 份需复核。检查 ZIP 缺证照、CSV 第 6 行、PPT 第 2 页、Excel 第 3 张表深度隐藏、PDF 第 1 页批注、Word 第 2 段修订和第 3 段隐藏。未安装 PDF 依赖时应有 1 项未完成和 5 项需复核。实际操作结果另记，审核与发布状态见仓库索引。
