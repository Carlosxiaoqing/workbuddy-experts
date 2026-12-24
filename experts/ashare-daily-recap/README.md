# A股盘后复盘解读师 · 1.2.1

**Expert · [下载同目录 ZIP：ashare-daily-recap-1.2.1.zip](ashare-daily-recap-1.2.1.zip)**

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

从仓库根目录运行（Python 3.10+，验收依赖 PyYAML，包内取数脚本仅依赖标准库）：

```sh
python3 -I -B tools/qa/ashare-daily-recap/verify.py
```

想手工看输出，可从新 ZIP 解压，在 `ashare-daily-recap/skills/ashare-recap-feed` 下运行 `python3 -I -B scripts/fetch_recap.py --offline --brief-json`。stdout 是 JSON；stderr 是数据来源，必须一起看。内置种子日期 2026-12-11，不是当日行情。仅选内置种子时用空的 `ASHARE_RECAP_CACHE` 目录，避免读取自己的缓存。HTML 仅写新文件，不会覆盖现有文件。[完整验收指南和边界](../../tools/qa/ashare-daily-recap/README.md)。

## 验证范围

1.2.1 修复主 Agent YAML 解析错误，并区分离线索引、历史周次和机器可读 JSON。已用最终 ZIP 在 Linux Python 3.12 和 3.13 测试。未访问真实数据服务、创建定时推送、测试通知送达、WorkBuddy 桌面导入或市场审核。

## 上架资料

[当前版本的字段、资料和待核项](../../tools/listing/legacy/ashare-daily-recap.md)；[取回旧版 1.2.0](https://github.com/Carlosxiaoqing/workbuddy-experts/blob/ccede67f5a81bd743aad7d644bd8fe1ea382ccb1/experts/ashare-daily-recap/ashare-daily-recap-1.2.0.zip)。本次只合并仓库，不提交 WorkBuddy。
