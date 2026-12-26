# Excel 发出前检查 · 1.0.0

> 独立入口已下架。请使用 [文件发出前查漏件和隐藏信息](../../experts/office-handoff-auditor/README.md)。此处保留历史验收资料。

**Skill · [下载同目录 ZIP：xlsx-handoff-preflight-1.0.0.zip](xlsx-handoff-preflight-1.0.0.zip)** · [合成检查报告](../../tools/qa/xlsx-handoff-preflight/expected/report.md)

**解决什么：** XLSX 交给同事或客户前，先定位肉眼可能看不到的隐藏表/行列、传统备注或线程批注、外链、隐藏名称、连接或嵌入对象标记。报告只写位置、结构和原件指纹，不抄单元格值、公式、批注文本或链接目标。

**适用／不适用：** 适合报价表、项目数据、通用办公件交接之前做第一遍检查。仅普通 XLSX，不支持老 XLS、二进制 XLSB、宏启用 XLSM、加密文件，不删除或断开外链，不能认证已脱敏或可外发。与 CSV 导入检查（读表保真）和 PPT 外发检查（演示文稿）是不同任务。

## 导入与启用

1. 下载上面的 Skill ZIP。WorkBuddy「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」选择本地 ZIP，在「已安装」启用后开空白任务。[官方 Skill 导入路径](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) / [包规范](https://open.workbuddy.cn/docs/skill)。
2. 运行环境需 Python 3.10+ 标准库，不需要 pip 或 Office。真实任务只点名自己的本地 XLSX，不连接邮箱/云盘、不公开上传敏感工作簿。宿主与模型如何处理文件须另核，敏感文件可独立使用本机命令。

## 直接复制的合成示例

**需要准备：** 演示无需上传，使用包内 [合成工作簿](../../tools/qa/xlsx-handoff-preflight/samples/demo.xlsx)。实际只选 1–8 个本地普通 XLSX 和一个指定的新结果目录。

```text
用「Excel 发出前检查」跑内置合成工作簿。只在新的本地目录生成 report.md 和 report.json，不改原件，不打开外部链接，不显示表名、作者、批注或单元格内容。
```

**预期结果：** 三个表对象，状态「需人工复核」。S001 第 8–9 行和 D–F 列隐藏，B2 有对外超链接、C4 有传统备注；S002 隐藏、S003 深度隐藏。验证报告无原工作簿名字、录入内容或链接。表号按原结构顺序，含隐藏表。

## 本地验收

在**完整仓库根目录**运行（能看到 `index.json`）。只有 ZIP 时可 [下载完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)。Python 3.10+、无额外依赖；Windows 可用已安装的 `py -3`。

```sh
python3 -I -B tools/qa/xlsx-handoff-preflight/verify_preflight.py
```

参考 [验收说明](../../tools/qa/xlsx-handoff-preflight/README.md)、[精确脚本](../../tools/qa/xlsx-handoff-preflight/verify_preflight.py)、[预期 JSON](../../tools/qa/xlsx-handoff-preflight/expected/report.json) 和 [范围及隐私说明](../../tools/qa/xlsx-handoff-preflight/scope.md)。

## 验证范围

Linux Python 3.12.16 下最终 ZIP 解包入口 36 项合成用例通过，样例是用 openpyxl 3.1.5 生成的，不是实际业务资料。**WorkBuddy 桌面、Microsoft Excel 界面及真实用户文档未测；已下架。** XLSX 规则仅作预检，建议另外核对 [Microsoft Excel 文档检查器说明](https://support.microsoft.com/en-us/office/collab-files/remove-hidden-data-and-personal-information-by-inspecting-documents-presentations-or-workbooks)。

## 上架资料

[中文/英文名称、分类、角色、权限、触发示例及原创图标](../../tools/listing/xlsx-handoff-preflight.md)。未核实正式后台表单。
