# A股盘后复盘解读师 · 1.2.0

**Expert · [下载同目录 ZIP：ashare-daily-recap-1.2.0.zip](ashare-daily-recap-1.2.0.zip)**

**解决什么：** 读取已有的盘后日报、周报与历史快照，解释涨停梯队、市场情绪、板块和小盘风格等记录。无数据时按包的约定提示时效，不现编行情。

**适用／不适用：** 适合回看市场摘要，**不适合**当作实时行情、投资建议、自动买卖或绩效预测。本页不会让你先配置定时推送。

## 导入与启用

1. 下载上面这个 **专家 ZIP**。打开 WorkBuddy 的「专家·技能·连接器 → 专家 → 我的专家」。如果你的版本提供本地专家导入/安装入口，用它选择 ZIP；不要传到「添加技能」，也不要用提审代替导入。若没有本地导入入口，保留 ZIP，先按下方本地验收走。
2. 在空白测试工作区新建任务，从专家入口选择并召唤「A股盘后复盘解读师」，再粘贴示例。若不确定官方入口或权限，请先看[专家中心说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Expert-Center)和[专家包规范](https://open.workbuddy.cn/docs/expert)。

## 直接复制的合成示例

**需要准备：** 离线试用用 ZIP 自带 `skills/ashare-recap-feed/data/seed/latest.json`，不用登录或接行情 API。联网取数及通知是另一步，不是这次测试的必要输入。

```text
只读取本专家包内的 skills/ashare-recap-feed/data/seed/latest.json。标明它是内置历史快照，只按文件整理指标类别与日期。如果读不到就直接说明。不要联网、创建定时任务或给出买卖建议。
```

**预期结果：** 指出数据日期和历史快照身份，按实际字段列出摘要；不能称今天行情或建议买卖。若读取权限不足，应说明无法读取。

## 本地验收

从下载文件所在目录执行下列 **仅检查压缩档、不会运行包内代码** 的命令（Python 3 标准库，Windows 可用 `py -3`）：

```bash
python3 -m zipfile -t ashare-daily-recap-1.2.0.zip
```

解压后在专家同名根目录用 `python3 -m json.tool skills/ashare-recap-feed/data/seed/latest.json` 校验样例 JSON。只需要 Python 3，不导入或运行专家脚本。包内另外有 `skills/ashare-recap-feed/scripts/fetch_recap.py`；其在线校验会访问服务，这次未运行。

包内已核对的文件路径（从解压后的同名目录算起）：

- `skills/ashare-recap-feed/data/seed/latest.json`
- `skills/ashare-recap-feed/scripts/fetch_recap.py`

## 验证范围

核对到 manifest、内置快照和脚本路径；未运行历史脚本、未核实时情、缓存降级或 WorkBuddy 召唤。 本次仅为资料回填和 ZIP 静态校验；没有把历史记录标成这次的 WorkBuddy 桌面实测。

## 上架资料

[当前归档版本的上架资料：包内字段、文案草稿、权限边界及待核项](../../tools/listing/legacy/ashare-daily-recap.md) · [通用上架规范](../../tools/listing/README.md)。本次只做资料静态核对；不据此判断 WorkBuddy 后台提审、审核或发布，不把历史记录算作新桌面验收。
