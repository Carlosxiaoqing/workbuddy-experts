# Markdown链接核对 · 1.0.1

**Expert · [下载同级 ZIP：markdown-link-handoff-1.0.1.zip](markdown-link-handoff-1.0.1.zip)** · [合成报告](../../tools/qa/markdown-link-handoff/expected/report.md)

**解决什么：** README、手册或交付包搬目录后，找出本地链接和图片的路径缺失、大小写或 Unicode 写法不一致、越界和未核项。以文件编号与行块定位，不贴正文、链接地址或私有路径。

**适用／不适用：** 适合维护 Markdown 手册、交付资料和仓库 README。只处理点名的本地 UTF-8 文档和路径，不验证网页状态、标题锚点、图片内容、WorkBuddy 云端链接或 Obsidian Wiki 链接；不自动修改、重命名或发布。

## 导入与启用

1. 下载上面的 **Expert ZIP**，不是单独的 Skill。WorkBuddy 可从「专家·技能·连接器 → 专家 → 我的专家」进入；若当前版本的个人端提供本地专家导入入口，选择完整 ZIP，开空白任务召唤「Markdown链接核对」。[官方专家规范和召唤入口](https://open.workbuddy.cn/docs/expert)公开说明专家包和召唤方式，未证实个人桌面所有版本有本地 Expert ZIP 导入；没有入口时不要用「上传技能」代替，走下面的本地 CLI。
2. 本地需已安装 Python 3.10+，并在实际解释器的隔离环境准备 `markdown-it-py==4.4.0` 和 `mdurl==0.1.2`。宿主需有访问已选文件和调用本地脚本的权限；本包不自动安装/连接账号，不从工作区猜文件。业务资料可在组织允许的离线环境直接运行。

## 直接复制的合成示例

**需要准备：** 合成演示使用包内样例，不需要上传业务文件。真实任务只指定一个真实本地根目录、1–12 个相对根目录的 `.md` 或 `.markdown` 文件，以及根目录外尚不存在的新报告目录（父目录须存在）。

```text
跑自带的合成交付目录，只告诉我哪些行块的路径缺失、写法不一致或没有检查。 只生成 report.md 和 report.json，不打开外部网页，不显示文件名、正文或完整链接。
```

**预期结果：** D001 共 13 个条目；6 个目标文件存在。第 7 行块有图片大小写错配，第 9 行块图片缺失，第 17 行块越界，第 27 行块把目录当图片。外链、锚点和 HTML 均不作成功判断。源文件不改。

## 本地验收

在[完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)根目录运行：

```sh
python3 -m venv .markdown-qa-env
.markdown-qa-env/bin/python -m pip install -r tools/qa/markdown-link-handoff/requirements.txt
.markdown-qa-env/bin/python -I -B tools/qa/markdown-link-handoff/verify_links.py
```

Windows 用 `py -3 -m venv .markdown-qa-env`，其余命令将解释器换成 `.\.markdown-qa-env\Scripts\python.exe`。仅有 ZIP 时可解压后跑 [独立 CLI](../../tools/qa/markdown-link-handoff/README.md)，或查看 [合成目录说明](../../tools/qa/markdown-link-handoff/README.md)、[预期 JSON](../../tools/qa/markdown-link-handoff/expected/report.json)、[范围与权限](../../tools/qa/markdown-link-handoff/scope.md)。

## 验证范围

最终 ZIP 在 Linux Python 3.12/3.13 各通过 **47 项合成验收**，包含内联/引用式/表格语法、大小写和编码、越界或跳过、边界、隐私与不覆盖。未用真实业务文档；**WorkBuddy 桌面与 Windows/macOS 未测，未提审、未发布。**

## 上架资料

[中英名称、短长说明、建议类目、角色、权限、快捷提示和头像](../../tools/listing/markdown-link-handoff.md)。未核实实际后台必填项。

本版修复上传名称上限：中文显示名用 `Markdown链接核对`（12 字，含英文）。包内代理、市场资料与召唤名称一致；平台旧版拒绝的字段已在最终 ZIP 复核，新版实际上传解析/审核仍须另验。
