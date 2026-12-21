# PDF 发出前检查 · 合成验收

只使用本目录和 ZIP 自带的合成 PDF。检查范围见 [scope.md](scope.md)；不是“安全检查通过”的凭证。

## 最终 ZIP 验收

在包含 `index.json` 的仓库根目录，从隔离环境执行。Windows 命令见[同级使用说明](../../../skills/pdf-handoff-preflight/README.md)。

```sh
python3 -m venv .pdf-qa-env
.pdf-qa-env/bin/python -m pip install -r tools/qa/pdf-handoff-preflight/requirements.txt
.pdf-qa-env/bin/python -I -B tools/qa/pdf-handoff-preflight/verify_preflight.py
```

[脚本](verify_preflight.py) 验证 ZIP CRC、结构、运行入口和合成样例一致性，逐项从实际解包中的入口运行，预期 `Ran 42 tests`、`OK`。执行不需要账号、连接器或联网；首次安装依赖另计。组件为 [pypdf 7.4.2](https://pypi.org/project/pypdf/7.4.2/)（BSD-3-Clause），ZIP 不分发库或外部源代码。

## 只拿 ZIP 独立跑一遍

解压后进入包含 `SKILL.md` 的 `pdf-handoff-preflight` 目录，用已安装固定依赖的 Python；父目录已存在，结果目录尚不存在。例如在 macOS/Linux：

```sh
python3 -m venv .pdf-local-env
.pdf-local-env/bin/python -m pip install -r references/requirements.txt
.pdf-local-env/bin/python -I -B scripts/preflight.py --demo --output-dir "$PWD/pdf-demo-result"
```

预期 stdout 为 `{"states": {"review": 1}}`。结果可比对 [report.md](expected/report.md) / [report.json](expected/report.json)。真实本地文档将 `--demo` 换成一个或数个 `--pdf "/绝对路径/文件.pdf"`；加密、不支持、损坏或部分可读文件也写报告，但不能看作检查通过。无需指定业务文件就能验收。

| 合成观察 | 预期 |
|---|---|
| [内置 4 页样例](samples/demo.pdf) | 附件名树 1 项，内嵌标记 1；第 1 页评论或标记 1；第 2 页疑似图像；第 3 页有图片和字体不标；第 4 页无标记。 |
| 匿名和权限 | 日志与报告无文件名、正文、路径、批注原文或链接；不输出附件不改输入，拒绝覆盖已有报告。 |
| 多份输入 | 坏文件记未完成后仍继续；局部损坏只记为部分检查，其他已读标记可保留。 |
| 输入边界 | 6 份可运行；第 7 份不运行；250 页可读；超过页数或 24 MiB 明确记未检查。 |

## 需求依据

[Adobe 可清理数据分类](https://helpx.adobe.com/acrobat/desktop/protect-documents/redact-pdfs/redactable-data.html)把批注和附件与正文的显示区分开，是发出前应核的具体对象。[WorkBuddy 官方办公四件套](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/WorkBuddy-Zero-Cost-Skill-Top-10/Office-Document-Suite)讲常规 PDF 正文/表格抽取、OCR 和渲染；本包专注外发前结构标记和显式覆盖，不做这些通用处理。官方 [技能市场说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)区分安装量、使用量与默认综合排序；本轮未读实时市场数据，不推断热度。
