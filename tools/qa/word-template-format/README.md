# Word自动排版与模板套用

版本 1.0.0。适用于已有 Word 报告、论文或公文，需要照单位样稿调整字体、段落和页边距的场景。输入一份原稿和可选的 DOCX 样稿，输出新的可编辑 DOCX 及 Markdown 核对清单。脚本不访问网络，不执行文档内的指令。

## 从源码构建并验证

在本目录使用 Python 3.10+ 和 [requirements.txt](requirements.txt) 中的依赖。构建器仅依赖标准库，目标文件名必须尚不存在。压缩包只包含 [SKILL.md](src/SKILL.md)、[release.json](src/release.json) 和 [排版脚本](src/scripts/format_docx.py)，统一置于 word-template-format 目录。仓库发行包位于 [skills/word-template-format](../../../skills/word-template-format/)。

```sh
python3 -m pip install -r requirements.txt
python3 -IB build.py word-template-format-1.0.0.zip
python3 -IB verify.py word-template-format-1.0.0.zip
python3 -IB verify.py
```

最后一条命令直接测试仓库发行包。校验器先在临时目录独立重建 ZIP，确认与待测包字节一致并检查文件白名单，再解包、用独立 Python 进程执行包内入口。可传入 `--keep 新目录名` 留存合成样本。测试只使用模拟数据，未调用 WorkBuddy 线上服务。

## 试用与排查

在本目录执行下列命令。输出目录的父目录必须存在。使用中文和带空格路径时把路径作为单独参数传递。

```sh
python3 -IB src/scripts/format_docx.py --demo --out "排版演示"
python3 -IB src/scripts/format_docx.py --source "排版演示/模拟原稿.docx" --template "排版演示/模拟样稿.docx" --inspect
python3 -IB src/scripts/format_docx.py --source "排版演示/模拟原稿.docx" --template "排版演示/模拟样稿.docx" --out "复跑"
python3 -IB src/scripts/format_docx.py --source "排版演示/模拟原稿.docx" --out "通用格式"
```

- 演示预期排版 6 段，保留 1 个表格。“工作日晚间日均到访”仍为试行前 18 人、试行中 29 人。标题居中，正文从 14 磅变为 12 磅，四边页边距由 31.8 毫米改为 25.4 毫米。
- 默认按中英文 Word 样式识别文档标题、一级至三级标题和正文。无法判断层级时先查看 `--inspect` 的段落预览，再按 [技能说明](src/SKILL.md) 使用 `--map` 指定角色。段号仅统计顶层段落，空段也占号。不要把含原文的检查结果提交到仓库。
- 样稿多个段落使用同一角色时取出现最多的格式组合，频数相同用第一段。如果只有手工格式或某一段最能代表所需格式，可用映射明确指定样稿段落。脚本会把模板中的常见格式值施加到当前原稿段落上，不改变全局样式表，也不复制样稿页眉、页脚、正文、单位标志和附件。以后的新增段落仍受原稿样式控制。
- 样稿与原稿都是单节且原稿纸张允许时才采用四边页边距。保留原纸张、方向和分节。表格内部、文本框、自动编号、图片段落、公式、域以及特殊字符样式保留。没有模板时使用通用基准。请在 Word 或 WPS 检查字体替代、目录页码、孤行和表格跨页。脚本不负责生成单位规范证明、重排复杂封面、替换占位符或更新目录。
- 仅接受常规可编辑 DOCX。单份不超过 32 MB，展开后不超过 96 MB，最多 2048 个包内部件、8000 个顶层段落。遇到未处理修订、保护、外部依赖、嵌入附件、宏和签名时需要用户先准备合适的副本。允许保留常规网页和邮件超链接。包结构检查不能代替恶意文件扫描。核对清单不抄录正文，文档副本仍可能保留原作者和批注。

## 测试覆盖

[verify.py](verify.py) 包含 41 项断言，覆盖可重建打包、演示、通用排版、带样稿排版、自定义段号、段落继承、精确及倍数行距、中英文字体、多节、包含域的段落、原生脚注、图片、链接、表格、前导零、页眉页脚、不同字符样式、防覆盖与不支持的输入。验证器逐字节比较所有非正文部件，检查保留段落的 XML，并独立回读样式值和原文。

本次另用 LibreOffice 在本地渲染三份演示文档和三份混合要素的排版结果，共检查七页，包含两页分节结果。通过单独的原生脚注核验。未在桌面 Word 或 WPS 逐版本测试。若需复核，保留上述测试目录，查看 demo、matched、default、multi 下的文档。

## 组件与选择理由

- 使用 [python-docx](https://github.com/python-openxml/python-docx) 1.2.0（MIT）读取 Word 段落、[样式继承](https://python-docx.readthedocs.io/en/latest/user/styles-using.html)与[分节属性](https://python-docx.readthedocs.io/en/latest/user/sections.html)。使用 [lxml](https://github.com/lxml/lxml) 6.1.1 操作有限的 OOXML 属性和比较标准化结构。两项均作为环境依赖，发行包不含第三方库代码。
- [docxcompose](https://github.com/4teamwork/docxcompose) 适用于拼接文档，[python-docx-template](https://github.com/elapouya/python-docx-template) 适用于 Jinja 模板变量填充。此处要在不搬移原有正文和引用的情况下套用样稿外观，因此采用原件包内直接修改允许的段落格式并保留其他部件的方式。

## WorkBuddy 客户端解包演示 · 2026-12-26

WorkBuddy 客户端运行解包脚本，合成演示通过。原生导入与召唤未验证。6 段文字按样稿应用 19、15、12 磅，保留原表格并生成核对清单。

[产物验收](../../candidates/workbuddy/试用验收.md) · [企业版提审记录](../../maintenance/review-20261226.md)
