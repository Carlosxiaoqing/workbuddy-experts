# Excel 发出前检查 · 验收

选题依据：[WorkBuddy 官方表格处理实践](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Practice-Cases/Practice-Three) 展示使用 Excel；[Microsoft 官方文档检查器说明](https://support.microsoft.com/en-us/office/collab-files/remove-hidden-data-and-personal-information-by-inspecting-documents-presentations-or-workbooks) 说明外发前检查隐藏内容和外部链接；[Open XML 隐藏表](https://learn.microsoft.com/en-us/office/open-xml/spreadsheet/how-to-retrieve-a-list-of-the-hidden-worksheets-in-a-spreadsheet-document)和[线程评论字段](https://learn.microsoft.com/en-us/openspecs/office_standards/ms-xlsx/66e1875d-c60a-48eb-bf88-41066d45fea8)提供结构依据。没有可验证的市场下载/安装量，不据此称热门。

## 复跑

在**完整仓库根目录**用 Python 3.10+、无额外依赖：

```sh
python3 -I -B tools/qa/xlsx-handoff-preflight/verify_preflight.py
```

测试会解压实际 [发行 ZIP](../../skills/xlsx-handoff-preflight/xlsx-handoff-preflight-1.0.0.zip)，调用其中的入口，应看到 36 tests 和 OK；不允许创建文件符号链接的系统可能跳过一项。Linux 3.12.16 全通过，覆盖实际生成 XLSX、隐藏与深度隐藏、行列区间边界、两类批注、对外关系、外部工作簿标记、连接与嵌入、元数据缺失、混批、隐私字段及不覆盖。

## 合成样例直接跑

将 ZIP 解压到独立位置，替换以下绝对路径，结果父目录须已存在，新目标未存在：

```sh
python3 -I -B "/你的解压父目录/xlsx-handoff-preflight/scripts/preflight.py" --demo --output-dir "/本地测试父目录/xlsx-preflight"
```

输出参见 [Markdown](expected/report.md) 和 [JSON](expected/report.json)。内置 [工作簿](samples/demo.xlsx) 来自对 openpyxl 3.1.5 的独立互操作验证，输入里全部是合成值与保留测试域名，不用真实账号或联网。真正检查时，以 `--workbook "/指定绝对目录/工作簿.xlsx"` 替代 `--demo`；传多个文件时重复这个参数。详见 [输入范围](scope.md)。

## WorkBuddy 桌面验收（未实测）

从 [中文相邻页](../../skills/xlsx-handoff-preflight/README.md) 的官方入口导入 Skill。先跑合成提示，看 WorkBuddy 是否真的调用包内脚本，然后对照三表和坐标，确认没读其它文件、没请求授权并且无敏感字段入报告。可另用自己制作且不含敏感资料的本地副本演示。Windows/macOS、真实 Excel 编辑器、市场表单和实际帐户都不是本次测试内容。
