# 双面扫描装订专家 · 1.0.0 验收入口

下载 [同级专家包](../../../experts/duplex-scan-assembler/duplex-scan-assembler-1.0.0.zip)，另见 [安装与调用](../../../experts/duplex-scan-assembler/README.md)。

## 真实需求证据（2026-12-25）

- 官方 [WorkBuddy 技能市场说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) 有使用量、安装量与不同排序；[办公文档套件](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/WorkBuddy-Zero-Cost-Skill-Top-10/Office-Document-Suite)证明 PDF 办公处理是现有场景。本次没有取得可验证的市场实时排行、下载或使用量。
- 开源 [pypdf](https://github.com/py-pdf/pypdf) 查询时约 10.3k Stars，BSD-3-Clause；阅读其 Writer/API [实现](https://github.com/py-pdf/pypdf/blob/main/pypdf/_writer.py) 和 [官方文档](https://pypdf.readthedocs.io/en/stable/modules/PdfWriter.html)，据此调用 add_page 而不是自行改 PDF 底层结构。pypdf 是外部运行依赖，没有把其源码、资源或其他工具的实现复制到包内。[7.4.1](https://github.com/py-pdf/pypdf/releases/tag/7.4.1) 于 12 月 17 日发布；采用该版本，是因为较旧 6.21.4 后仍有新的解码资源占用问题，参见[安全公告](https://github.com/py-pdf/pypdf/security/advisories/GHSA-rvrg-hgq3-7xhv)。这不是安全保证；不要处理不可信 PDF。
- [qpdf 的签名合并问题 #1469](https://github.com/qpdf/qpdf/issues/1469)来自另一项目，说明有电子签名的合并风险，而非 pypdf 的同一缺陷。第一版明确拒绝遇到签名、表单、书签和注释等功能的文件。
- 两个独立公开用户场景：[2022-10-05 单面馈纸扫描后如何把正反两份 PDF 相间拼接](https://www.reddit.com/r/printers/comments/xwcwkh)，[2026-09-18 所有正面扫完后翻转整叠纸，所得 1、3、5、6、4、2 如何重排](https://www.reddit.com/r/Paperlessngx/comments/1wjl2c1)。检索 X/小红书未得到可复核的相同具体问题帖，不宣称已验证这两平台热度。这说明实际问题存在，不代表市场规模。
- 已有仓库 PDF 发出前检查是结构风险核验，不生成双面页序装订件；本项目是新的确定性资料编排能力，不修改既有专家或 Skill。

## 最终 ZIP 入口验收

Python 3.10+，在独立虚拟环境安装 `pypdf==7.4.1`（必要时需联网取得官方包；不自动装依赖）后，从仓库根目录运行：

```sh
python3 -I -B tools/qa/duplex-scan-assembler/verify.py
```

[测试脚本](verify.py) 解包最终 ZIP 后通过用户 CLI 验收 40 项，含图像型扫描页、超限文件、超限页数、正序/倒序、严格页数、最后单面许可、保留空白、混合页面边框及旋转、SHA-256、拒绝源输出冲突、安全路径与签名/交互/加密/损坏文件、报告不回显路径或文字。若安装了 Poppler，还验证合成样例每页与原页 72 dpi 像素完全相等；这个测试不等于每份实际 PDF 自动视觉保证。运行环境 Linux Python 3.12、3.13。WorkBuddy 桌面和 Windows/macOS 客户端未测、不提审、不上传。不读取用户的真实扫描资料。

## 桌面试用

召唤「双面扫描装订专家」并输入：「用内置的正面和倒序背面样例装订，给我 PDF 和逐页来源，不改原件。」需 6 页，来源依次为正1、背3、正2、背2、正3、背1，页面可读编号 1–6。然后指定两个自己的可信扫描件，明确背面扫描方向及新输出目录；需人工检查顺序和显示。没有方向时须追问；仅确认末张无背面才许可缺一页。失败报告版本及错误，不发实际材料。
