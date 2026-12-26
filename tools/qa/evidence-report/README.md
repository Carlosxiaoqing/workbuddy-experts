# 多文档汇总与调研报告生成 1.0.0

[安装包](../../../experts/evidence-report/evidence-report-1.0.0.zip) · [Word 报告样例](example/调研报告.docx) · [原文核对页](example/原文核对.html)

## 验收案例

模拟场景是书房负责人即将公布夜读试点数据，需要知道哪些数字可以采用、哪些需要先核实。输入包括[站点月报](src/skills/evidence-core/references/站点月报.pdf)、[值班交接](src/skills/evidence-core/references/值班交接.docx)和[试点访谈](src/skills/evidence-core/references/试点访谈.md)，三份均为合成材料。下载 HTML 后可离线浏览。Word 里的编号跳到文内相应引文，不能直接打开本地原件。

| 需要判断的事 | 根据哪些原句 | 预期结果 |
| --- | --- | --- |
| 能否公布北馆 5 月晚间到馆人次 | E1 月报第 1 页记录 428 人次，E2 交接第 4 段记录 412 人次，E3 交接第 5 段提到个别人重复进出 | 两个数字并列，注明待核。不能认定重复进出就是差额原因 |
| 能否通过两馆合计减去北馆推算南馆借阅量 | E4 交接第 7 段只统计北馆自助机借出的 215 册，E5 访谈第 3 行涵盖两馆服务台和自助机的 360 册 | 统计范围不同，不能计算差额推断南馆借阅量 |
| 是否需要新增还书点 | E6 访谈第 5 行是读者建议 | 保留建议的性质，不能写成已经决定增设 |

## 运行验收

从仓库根目录用 Python 3.10 或更高版本执行。测试环境为 Python 3.12.16、python-docx 1.2.0 和 pypdf 7.4.2，可在隔离的虚拟环境中按[依赖清单](src/skills/evidence-core/references/requirements.txt)准备。脚本不会自动下载依赖。

~~~sh
python3 -IB tools/qa/evidence-report/verify.py -v
~~~

验收脚本先重建发行包，对照实际 ZIP 的所有文件名及解压字节，然后解包实际 ZIP，执行入口脚本和测试。38 项本地用例通过，包括以下行为。

- 演示会生成 Word 和 HTML，各有 6 条引文，Word 内 10 个引用落点全部对应书签。另验过只导出 HTML、原件未引用提醒和交付文件中无父目录路径。PDF 原件、Word 原件和 Word 报告均渲染为一页并已目视检查。
- 独立场景用本地合成的网页摘录、Markdown 与 TXT 走通索引、提要、交付。核对相同数值、网页外链和危险标签转义，不访问示例域名。
- 拒绝错误页段、伪造引文、重复或有歧义的引文、部分截断数字与否定词、无直接依据的常见数字和单位、原件变更、未授权格式的链接、同页多份摘录和重复材料。
- 拒绝空白或加密 PDF、含未接受修订或显式隐藏文字的测试 DOCX、嵌套表格、空文件、符号链接及覆盖已有输出。

重建命令只依赖标准库和仓库里的[图标](../../listing/assets/evidence-report.png)。目标 ZIP 和演示目录须尚不存在。

~~~sh
python3 -IB tools/qa/evidence-report/build.py evidence-report-rebuilt.zip
python3 -IB -m zipfile -e evidence-report-rebuilt.zip report-test
python3 -IB report-test/evidence-report/skills/evidence-core/scripts/report.py demo --out report-test/results
~~~

## 实现与边界

- 专家把文件、目标和读者作为输入。WorkBuddy 宿主按[专家职责](src/agents/evidence-report.md)和[执行步骤](src/skills/evidence-core/SKILL.md)综合材料并准备[提要](src/skills/evidence-core/references/guide.md)。普通用户无需编写 JSON。演示使用预置提要，测试覆盖文件处理与核验，尚未衡量线上宿主模型自主撰写报告的质量。
- 程序直接调用 [pypdf](https://github.com/py-pdf/pypdf) 的 PdfReader 与 extract_text 提取物理页文字，版本 7.4.2 的发行元数据标注 BSD-3-Clause。按[pypdf 文字提取说明](https://pypdf.readthedocs.io/en/stable/user/extract-text.html)，扫描图像需另行识别。若已带错误的文字层，仍须对照页面核实。
- 通过 [python-docx](https://github.com/python-openxml/python-docx) 1.2.0（MIT）顺序读取正文与顶层表格，再生成可编辑的段落、表格、书签和超链接。Word 以段落或表格行定位，页面重排不影响引用。两项依赖均由运行环境提供，ZIP 未内嵌第三方库。
- 网页由宿主在获得授权后按可见正文保留短摘录。网址只允许无参数的公开 HTTPS 正文地址，段号对应保存的摘录。脚本本身不抓取网页，也不检查链接是否可访问。保密内容需要脱敏后再提供。
- 程序重新读取原件并核对内容摘要、唯一连续引文及证据编号。冲突判定仅覆盖提要明确列出的指标、期间、对象、数值和单位，无法证明来源独立或归纳正确。相同数字可能对应不同业务定义，仍需人工复核。
- 搜索词、标签与快捷提问在[包元数据](src/.codebuddy-plugin/plugin.json)维护，参见 [WorkBuddy 专家文档](https://open.workbuddy.cn/docs/expert)。本地验收不涵盖市场排序、安装量或在线发布。

## WorkBuddy 客户端解包演示 · 2026-12-26

WorkBuddy 客户端运行解包脚本，合成演示通过。原生导入与召唤未验证。按预置提要生成 Word 和核对网页，各有 10 处跳转，对应 6 条引文。

[产物验收](../../candidates/workbuddy/试用验收.md) · [企业版提审记录](../../maintenance/review-20261226.md)
