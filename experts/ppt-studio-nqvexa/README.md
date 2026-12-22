# PPT 制作与设计 · 个人账号 1.1.6 / 企业账号 1.1.12

**解决什么**　从主题或附件制作可编辑的 PowerPoint 演示文稿，也可检查和修改现有幻灯片。

**适用／不适用**　适合在 Windows x64 的 WorkBuddy 中制作汇报、培训和发布演示。包内含平台专用依赖，不适合直接在 Linux 或 macOS 上运行制作流程。

| 账号 | 专家 | 导入包 | 原始说明 |
|---|---|---|---|
| 个人账号 | PPT制作专家 | [下载 1.1.6](ppt-studio-nqvexa-1.1.6-个人账号.zip) | [个人账号交接手册](个人账号-PPT制作专家-ppt-studio-nqvexa-v1.1.6-README.md) |
| 企业账号 | PPT设计助手 | [下载 1.1.12](ppt-design-krvxta-1.1.12-企业账号.zip) | [企业账号交接手册](企业账号-PPT设计助手-ppt-design-krvxta-v1.1.12-README.md) |

## 导入与启用

登录对应账号，在 WorkBuddy 的专家管理页面导入该行 ZIP，核对名称和版本后启用。两个账号的版本独立更新，请勿交叉覆盖。制作环境需要 WorkBuddy 自带的 CPython 3.13。

如需查看手册中的源码链接，请另行解压对应 ZIP，将手册副本放入包含 `.codebuddy-plugin` 的目录，再在本地打开。导入时仍使用原始 ZIP。

## 直接复制的合成示例

无需附件。选中已启用的专家，在空白任务中发送以下内容。

> 给门店经理做一份 3 页的季度复盘 PPT。模拟数据为一月 120 单、二月 150 单、三月 180 单。第一页写结论，第二页用可编辑柱状图对比订单量，第三页列出两项下季度建议。标注数据为模拟值，不推测增长原因。请交付可编辑的 PPTX。

预期得到 3 页 PPTX。打开后核对合计 450 单，检查标题和图表数据能否编辑，并确认建议与事实分开呈现。

## 本地验收

在仓库根目录用 Python 3 标准库检查归档、账号信息和每个包的内部清单。

```sh
python3 tools/verify_asset_readmes.py
python3 - <<'PY'
from pathlib import Path
import hashlib, json, zipfile

packages = sorted(Path("experts/ppt-studio-nqvexa").glob("*.zip"))
assert len(packages) == 2
for package in packages:
    with zipfile.ZipFile(package) as z:
        manifest, = [n for n in z.namelist() if n.endswith("/checksums.json")]
        hashes = json.loads(z.read(manifest))
        assert set(hashes) == set(z.namelist()) - {manifest}
        assert len(hashes) + 1 == len(z.namelist())
        for name, expected in hashes.items():
            assert hashlib.sha256(z.read(name)).hexdigest() == expected, name
        print(package.name, len(hashes), "OK")
PY
```

## 验证范围

两个包均通过 ZIP 完整性校验，每包清单覆盖 416 个文件。个人版 1.1.6 和企业版 1.1.12 各修复了内嵌引擎说明中的 7 处失效链接，保留原有导出流程、署名和许可。仓库验收会检查两个包中各层 SKILL.md 的 Markdown 内联本地链接。此次未在 Windows WorkBuddy 中导入或生成演示文稿，企业版待平台复审。

## 上架资料

[当前归档版本的上架资料：包内字段、文案草稿、权限边界及待核项](../../tools/listing/legacy/ppt-studio-nqvexa.md) · [通用上架规范](../../tools/listing/README.md)。本次只做资料静态核对；不据此判断 WorkBuddy 后台提审、审核或发布，不把历史记录算作新桌面验收。
