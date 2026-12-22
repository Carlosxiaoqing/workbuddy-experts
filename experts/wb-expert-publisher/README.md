# WorkBuddy 专家 & Skill 自动发布工程师 · 1.0.2

**Expert · [下载同目录 ZIP：wb-expert-publisher-1.0.2.zip](wb-expert-publisher-1.0.2.zip)**

**解决什么：** 对 WorkBuddy 提交包做本地格式、字段、资源引用预检。历史包也定义了有权限时的后台提交流程；这里给的是**只读预检**试法。

**适用／不适用：** 适合维护者在发布前发现错误；不适合把预检结果当作市场审核通过。此次不要打开开发者后台、不上传、更不要提审或发布。

## 导入与启用

1. 下载上面这个 **专家 ZIP**。打开 WorkBuddy 的「专家·技能·连接器 → 专家 → 我的专家」。如果你的版本提供本地专家导入/安装入口，用它选择 ZIP；不要传到「添加技能」，也不要用提审代替导入。若没有本地导入入口，保留 ZIP，先按下方本地验收走。
2. 在空白测试工作区新建任务，从专家入口选择并召唤「WorkBuddy 专家 & Skill 自动发布工程师」，再粘贴示例。若不确定官方入口或权限，请先看[专家中心说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Expert-Center)和[专家包规范](https://open.workbuddy.cn/docs/expert)。

## 直接复制的合成示例

**需要准备：** 离线用一个虚构的本地草稿目录；可建空目录模拟缺配置，不需要账号、验证码、Cookie 或开发平台权限。

```text
只做离线预检：我给的是一个名为「模拟上架草稿」的空目录。告诉我缺哪种 Skill/Expert 入口文件和元数据；不要补造配置，不打开浏览器，不上传、不提审、不发布。
```

**预期结果：** 指出缺少 `SKILL.md` 或专家配置这一类入口，未给审核结论、未写回目录。

## 本地验收

从下载文件所在目录执行下列 **仅检查压缩档、不会运行包内代码** 的命令（Python 3 标准库，Windows 可用 `py -3`）：

```bash
python3 -m zipfile -t wb-expert-publisher-1.0.2.zip
```

在信任并审阅历史源码后，可从解压的专家根目录以 Python 3 运行包内 `skills/wb-expert-publisher/scripts/preflight.py`，参数用你新建的**本地模拟目录**（不要选择第三方压缩包）。静态核对实际参数可先用文本编辑器打开脚本；本次没有运行它。官方上传结构以[专家规范](https://open.workbuddy.cn/docs/expert)为准，不因历史脚本提示自动重打或改这份 ZIP。

包内已核对的文件路径（从解压后的同名目录算起）：

- `README.md`
- `skills/wb-expert-publisher/scripts/preflight.py`

## 验证范围

核对到 manifest、包内 README 和预检脚本；未启动历史脚本、未打开已登录后台或复测上传/提审/发布。 本次仅为资料回填和 ZIP 静态校验；没有把历史记录标成这次的 WorkBuddy 桌面实测。

## 上架资料

[当前归档版本的上架资料：包内字段、文案草稿、权限边界及待核项](../../tools/listing/legacy/wb-expert-publisher.md) · [通用上架规范](../../tools/listing/README.md)。本次只做资料静态核对；不据此判断 WorkBuddy 后台提审、审核或发布，不把历史记录算作新桌面验收。
