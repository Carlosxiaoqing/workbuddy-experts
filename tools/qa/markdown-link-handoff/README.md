# Markdown 交付链接核对 · 合成验收

本目录演示把手册放入 `manual/` 后，核查从源目录和交付根目录发出的路径。对照 [官方 GitHub README 路径规则](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes) 和 [WorkBuddy 内容管理](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Library/Content-Management)。它是可在任意明确本地交付根使用的专家，不是仓库内专用的索引校验，也不重命名。没有已核实的市场安装或使用量。

## 最终 ZIP 回归测试

在含 `index.json` 的仓库根目录准备 Python 3.10+：

```sh
python3 -m venv .markdown-qa-env
.markdown-qa-env/bin/python -m pip install -r tools/qa/markdown-link-handoff/requirements.txt
.markdown-qa-env/bin/python -I -B tools/qa/markdown-link-handoff/verify_links.py
```

[验收脚本](verify_links.py)先核实 ZIP 精确成员名称、CRC、演示样本，再从实际解包调用。预期 `Ran 47 tests` 和 `OK`。依赖固定为 [markdown-it-py 4.4.0](https://pypi.org/project/markdown-it-py/4.4.0/) 和 [mdurl 0.1.2](https://pypi.org/project/mdurl/0.1.2/)，库不随 ZIP 分发，初次安装之外运行不需网络。

## 只有 ZIP 时：直接执行

把 Expert ZIP 解开，进入包含 `SKILL.md` 的 `markdown-link-handoff/skills/markdown-link-core`，使用已安装固定依赖的隔离解释器。

```sh
python3 -m venv .markdown-local-env
.markdown-local-env/bin/python -m pip install -r references/requirements.txt
.markdown-local-env/bin/python -I -B scripts/check_links.py --demo --output-dir "$PWD/new-handoff-report"
```

合成输出对应 [Markdown 报告](expected/report.md) 和 [JSON 报告](expected/report.json)。源示例 [guide.md](samples/demo/manual/guide.md) 故意包含断链和越界项，请不要点击其外链；做正式工作用自己的本地目录，不要把整份 Markdown 贴给模型。

| 核对场景 | 预期 |
|---|---|
| 目标移动或改了大小写 | 显式缺失、同行写法错配或目标类型不符；不说有权限能打开内容。 |
| 仓库根链接、空格和中文、引用式图片 | 能按明确本地路径查文件元数据。 |
| 外链、锚点、HTML、输出在源内、坏输入 | 不浏览/渲染；超出或异常明确记录，不在源目录写。 |
| 真实包隐私 | 只在新目录写两份报告；没有原文、标题、URL、路径或参数值。 |

实际输入样例（输出父目录必须已存在，目标输出目录尚不存在且在资料根之外）：

```sh
.markdown-local-env/bin/python -I -B scripts/check_links.py --root "/明确的交付绝对目录" --md "manual/guide.md" --md "README.md" --output-dir "/已有父目录/新结果目录"
```

检查的定义详见 [scope.md](scope.md)。WorkBuddy Expert 导入与实际宿主权限待实机；Windows 命令见[同级说明](../../../experts/markdown-link-handoff/README.md)。

本版修复上传名称上限：中文显示名用 `Markdown链接核对`（12 字，含英文）。包内代理、市场资料与召唤名称一致；平台旧版拒绝的字段已在最终 ZIP 复核，新版实际上传解析/审核仍须另验。
