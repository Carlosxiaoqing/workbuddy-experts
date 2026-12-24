# 跨时区会议时间核对 · 合成验收

[WorkBuddy 官方会议案例](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Practice-Cases/Practice-Ten)说明创建和改会议是常见工作；[Google 日历时区说明](https://support.google.com/calendar/answer/37064?hl=en)和[Microsoft Outlook 时区说明](https://support.microsoft.com/en-us/outlook/getstarted/manage-time-zone-settings-in-outlook)区分保存时刻和各地显示。本包只做**发通知前的时间草稿复核**，不同于仓库里的「会议催办前核对」（会后行动事项与纪要证据），不查询忙闲，也不代操作日历。没有可核实的下载榜数据。

## 回归测试

在有 `index.json` 的完整仓库根目录，Linux/macOS 参考：

```sh
python3 -m venv .timezone-qa
.timezone-qa/bin/python -m pip install -r tools/qa/meeting-timezone-preflight/requirements.txt
.timezone-qa/bin/python -I -B tools/qa/meeting-timezone-preflight/verify_preflight.py
```

[验收脚本](verify_preflight.py)先核对确切 ZIP 内容及 CRC，再解包执行其入口。预期 `Ran 52 tests` 和 `OK`，不需要真实会议。时区规则从安装的 [tzdata 2026.6](https://pypi.org/project/tzdata/2026.6/) 明确读取，数据库不随 ZIP 分发、不退回 OS；首次准备依赖可能联网，此后可离线。实现依据 [Python zoneinfo](https://docs.python.org/3.12/library/zoneinfo.html) 和 [IANA 时区数据库](https://www.iana.org/time-zones)。

## 只有 ZIP 时单独跑

解压后进入 `meeting-timezone-preflight/`（含 `SKILL.md`），用实际解释器执行：

```sh
python3 -m venv .timezone-local
.timezone-local/bin/python -m pip install -r references/requirements.txt
.timezone-local/bin/python -I -B scripts/preflight.py --demo --output-dir "$PWD/new-timezone-report"
```

将 `--demo` 换成 `--plan "/明确的绝对路径/脱敏草稿.json"` 可核对自带草稿。新输出目录不能已存在，父目录需存在；既不修改旧报告，也不生成可导入日历的文件。

| 合成输入 | 预期 |
|---|---|
| [四个合成草稿](samples/demo.json) | 1 份需人工核对、1 个 DST 重复、1 个明确选择后解析、1 个不存在。 |
| 洛杉矶分组 | 起始日期比上海早一天；根据虚构窗口 30 分钟在外；草稿里写错的日期被标记。 |
| 美国东部秋季回拨 | 纽约 01:30 两个 UTC 候选分别 05:30Z、06:30Z；不从时区缩写或系统设置猜。 |
| 春季跳时和非法 JSON | 不存在的当地时间不继续换算；缺 tzdata 或坏输入清楚写未核，不把错误标为通过。 |

对照 [预期 Markdown](expected/report.md)、[预期 JSON](expected/report.json) 和 [字段/权限](schema.md)。Windows 解释器路径见[同级说明](../../../skills/meeting-timezone-preflight/README.md)。正式会议应核对当地最新规则；本项目未操作实际日历、平台账号或节假日数据。
