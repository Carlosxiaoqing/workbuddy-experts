# 小红薯账号分析、选题与写笔记 · 0.3.3

**Expert · [下载同目录 ZIP：xhs-review-planner-0.3.3.zip](xhs-review-planner-0.3.3.zip)**

**解决什么：** 按账号已有笔记或用户提供的快照，整理主题、覆盖和表现，再给改进方向、选题与原创草稿。

**适用／不适用：** 适合运营复盘和写一篇下一稿；不保证读完后台、推荐量或曝光，也不在这次测试登录、抓取、写草稿或发布。

## 导入与启用

1. 下载上面这个 **专家 ZIP**。打开 WorkBuddy 的「专家·技能·连接器 → 专家 → 我的专家」。如果你的版本提供本地专家导入/安装入口，用它选择 ZIP；不要传到「添加技能」，也不要用提审代替导入。若没有本地导入入口，保留 ZIP，先按下方本地验收走。
2. 在空白测试工作区新建任务，从专家入口选择并召唤「小红薯账号分析、选题与写笔记」，再粘贴示例。若不确定官方入口或权限，请先看[专家中心说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Expert-Center)和[专家包规范](https://open.workbuddy.cn/docs/expert)。

## 直接复制的合成示例

**需要准备：** 上传包内 `skills/xhs-review-planner/examples/review-input.json` 合成快照即可。正式运营才另选可公开或获授权的数据并说明目标。

```text
只用我上传的合成 review-input.json 把模拟账号复盘一遍，列出数据有缺口的地方、三个选题，再写其中一篇原创草稿。不要联网、读取真实账号、保存后台草稿或发布。
```

**预期结果：** 输出分析、缺口提示、三个选题和一份草稿；不能把合成指标写成真实运营证据。

## 本地验收

从下载文件所在目录执行下列 **仅检查压缩档、不会运行包内代码** 的命令（Python 3 标准库，Windows 可用 `py -3`）：

```bash
python3 -m zipfile -t xhs-review-planner-0.3.3.zip
```

包内 `TESTING.md` 记录在解压后 `skills/xhs-review-planner/` 执行 `python3 scripts/review_notes.py examples/review-input.json --output /path/to/new-output`，Python 3.9+ 标准库，输出历史 JSON、分析 JSON、CSV 与数据核对说明。这里只核对命令和文件，没有运行历史脚本；若自行复现，请先审阅脚本并用新的隔离输出目录。

包内已核对的文件路径（从解压后的同名目录算起）：

- `TESTING.md`
- `skills/xhs-review-planner/examples/review-input.json`
- `skills/xhs-review-planner/scripts/review_notes.py`

## 验证范围

0.3.3 的包内记录主要是展示文字复核；同文件记载 0.2.0 的 4 条样例、0 个 warning。当前包的客户端、真实账号和发布链路没有在这次复测。 本次仅为资料回填和 ZIP 静态校验；没有把历史记录标成这次的 WorkBuddy 桌面实测。

## 上架资料

[当前归档版本的上架资料：包内字段、文案草稿、权限边界及待核项](../../tools/listing/legacy/xhs-review-planner.md) · [通用上架规范](../../tools/listing/README.md)。本次只做资料静态核对；不据此判断 WorkBuddy 后台提审、审核或发布，不把历史记录算作新桌面验收。
