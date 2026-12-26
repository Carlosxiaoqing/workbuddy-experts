# Excel批量填Word表单 · 1.1.0

## 解决什么

把Excel名单逐行填入Word模板，每行生成一份可编辑文档。同名不覆盖，缺少信息的行单独列出。

## 适用／不适用

纯值 XLSX 名单和普通 DOCX 模板，表头对应模板中的 {{姓名}} 等显式占位符，最多 500 行、100 列。缺项、公式、错误值和不可靠的数字格式列入核对。编号须存为文本。不能猜填普通空格，不代签或发送。

## 导入与启用

在 WorkBuddy 技能管理中导入 [Skill 包](word-template-confirmed-1.1.0.zip)，启用后先运行合成示例。Python 3.11，需安装 `openpyxl==3.1.5 defusedxml==0.7.1`。

## 直接复制的合成示例

> 用内置名单和培训通知模板批量生成 Word，看看哪些行缺资料。

名单含两位同名者，两份通知文件按行号区分，20 位编号保留开头的零。第 4 行缺部门，只在清单中标记。

## 本地验收

解压后进入 word-template-confirmed 目录，使用新的输出路径。替换示例中的目录为本机路径。

```bash
python -IB scripts/batch.py --demo --out 培训通知
```

## 验证范围

本地自测通过；WorkBuddy 桌面未测；未提审/未发布。见 [样例文件和 34 项测试说明](../../tools/qa/word-template-confirmed/README.md)。

## 上架资料

[介绍、输入和输出](../../tools/listing/word-template-confirmed.md)
