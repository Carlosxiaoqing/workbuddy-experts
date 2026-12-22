# 小红薯小工具运营专家 · 1.5.9

**Expert · [下载同目录 ZIP：xhs-tool-promoter-1.5.9.zip](xhs-tool-promoter-1.5.9.zip)**

**解决什么：** 为小工具或 Skill 整理可验证卖点、笔记钩子、正文与封面。历史包也含作品关联和发布方法；此页以离线草稿为例。

**适用／不适用：** 适合已有产品包或手册的运营同学；不凭空写「免费」「无广告」，不假冒真实试用，不在本次发布或关联作品。

## 导入与启用

1. 下载上面这个 **专家 ZIP**。打开 WorkBuddy 的「专家·技能·连接器 → 专家 → 我的专家」。如果你的版本提供本地专家导入/安装入口，用它选择 ZIP；不要传到「添加技能」，也不要用提审代替导入。若没有本地导入入口，保留 ZIP，先按下方本地验收走。
2. 在空白测试工作区新建任务，从专家入口选择并召唤「小红薯小工具运营专家」，再粘贴示例。若不确定官方入口或权限，请先看[专家中心说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Expert-Center)和[专家包规范](https://open.workbuddy.cn/docs/expert)。

## 直接复制的合成示例

**需要准备：** 包内 `skills/xhs-tool-promoter/examples/cards.json` 是虚构产品排版样例。也可输入明确标为虚构的「待办整理小工具」特性：只列待办，不同步、不联网。

```text
为虚构的待办整理小工具写一篇 300–500 字的推广草稿和封面文案。已知它只列待办，不同步、不联网；未知功能不写，不查真实产品、不联网、不存草稿、不做作品关联、不发布。
```

**预期结果：** 交付一个开头、正文和封面文案；不编造体验数据，不去平台落稿或关联产品。

## 本地验收

从下载文件所在目录执行下列 **仅检查压缩档、不会运行包内代码** 的命令（Python 3 标准库，Windows 可用 `py -3`）：

```bash
python3 -m zipfile -t xhs-tool-promoter-1.5.9.zip
```

包内 README 记录：从 `skills/xhs-tool-promoter/` 执行 `python3 scripts/make_cards.py examples/cards.json --output /path/to/new-output` 可仅生成 HTML；`--shot` 另需 Python Playwright 和可用 Chromium。先静态审阅脚本再用隔离目录，首轮不需要截图、账号或其他输入。本次**没有运行**历史脚本。

包内已核对的文件路径（从解压后的同名目录算起）：

- `skills/xhs-tool-promoter/examples/cards.json`
- `skills/xhs-tool-promoter/scripts/make_cards.py`

## 验证范围

核对到 manifest、示例与制图脚本；包内旧说明记载过格式、脚本、制图检验，没有在这次复测。名称以 manifest 职业字段和仓库索引为准，不沿用包内 README 个别旧称。 本次仅为资料回填和 ZIP 静态校验；没有把历史记录标成这次的 WorkBuddy 桌面实测。

## 上架资料

[当前归档版本的上架资料：包内字段、文案草稿、权限边界及待核项](../../tools/listing/legacy/xhs-tool-promoter.md) · [通用上架规范](../../tools/listing/README.md)。本次只做资料静态核对；不据此判断 WorkBuddy 后台提审、审核或发布，不把历史记录算作新桌面验收。
