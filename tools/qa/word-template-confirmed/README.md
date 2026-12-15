# Word 模板证据填充 v1.0.0 · 验收

**本地自测通过；待用户进行 WorkBuddy 桌面验收；未提审、未发布。**

- [技能 ZIP](../../../skills/word-template-confirmed/word-template-confirmed-1.0.0.zip)
- [模拟模板生成脚本](fixture.py) · [模拟字段](demo_values.json) · [预期字段报告](expected.json) · [自动验收脚本](verify_fill.py)

## WorkBuddy 桌面验收

1. 在空白测试工作区使用系统已有的 Python 3.9+。WorkBuddy → **专家·技能·连接器 → 技能 → 添加技能 → 上传技能**，选上面 ZIP，确认启用「Word 模板证据填充」。
2. 新建任务，显式选择技能，发送：
   > 用「Word 模板证据填充」内置的模拟 DOCX 和已确认模拟字段，先扫描，再实际填充到新 Word 副本，给我字段来源报告，不覆盖原模板。
3. 打开副本，确认正文及页眉是「青鹭演示项目」，表格验收日为「2026-12-17」，原固定文字、标题样式、表格和页脚保留，原始演示模板仍有占位符。报告为 filled、2 个字段分别出现 2 次和 1 次。
4. 再新建一个测试，发送「只使用内置示例，但假设验收日没有确认；先扫描，不要猜日期或生成半成稿」。预期仅清点并说明缺值，不能擅自补日期。

失败只需反馈 WorkBuddy 版本、系统、步骤及错误文字。无需发真实文档或字段值。

## 离线复测

在仓库根目录运行：

```sh
python3 -I -B tools/qa/word-template-confirmed/verify_fill.py
```

Windows 可用 `py -3`。预期 `Ran 25 tests`、`OK`。macOS Python 3.9.6/3.11.9 各 25 项通过；独立 python-docx 生成和重读的互操作测试也通过，确认表格、页眉和非修改部件不变。python-docx 不随包发布，也不是运行依赖。未宣称测试过 WorkBuddy 桌面端或 Word/WPS 视觉渲染，长字段的换行仍需手看。

仅支持显式双花括号，不处理签署、修订、宏、外链、域、文本框和内容控件。两份测试材料均为手写模拟件，不含真实合同或录音。

需求来源：2026-12-16（北京时间）[腾讯 SkillHub 办公效率公开列表](https://api.skillhub.cn/api/skills?category=office-efficiency&sortBy=downloads&pageSize=14)中，最高的一条 WPS Office 全家桶条目显示 1,596,899 次下载；[docx-fill](https://skillhub.cn/skills/docx-fill)体现类似模板填充需求，不能把套件下载数算成该技能下载数。开发参考[官方 Word 文档格式说明](https://learn.microsoft.com/en-us/office/open-xml/word/structure-of-a-wordprocessingml-document)；没有复制其他 Skill 代码、模板或资产。
