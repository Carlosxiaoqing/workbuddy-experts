# 跨时区会议时间核对 · 1.0.0

**Skill · [下载同级 ZIP：meeting-timezone-preflight-1.0.0.zip](meeting-timezone-preflight-1.0.0.zip)** · [合成报告](../../tools/qa/meeting-timezone-preflight/expected/report.md)

**解决什么：** 发跨地区会议通知前，核对同一时刻在各地的日期、当地时间和 UTC 偏移，指出文案错写、掉到前一天、申报工时外和夏令时重复/不存在的时刻。

**适用／不适用：** 适合会议协调、跨区项目交付、活动排期草稿。只检查明确确认的本地脱敏 JSON；不连接日历、不判断真实忙闲或节假日、不代发邀请，不处理循环会议和夜班表。

## 导入与启用

1. 下载同级 ZIP。WorkBuddy「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」选择此文件，在「已安装」确认可用后开新任务。[官方技能导入](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) · [公开包结构](https://open.workbuddy.cn/docs/skill)。
2. 本地需 Python 3.10+ 和已安装的固定 `tzdata==2026.6`（IANA 2026f）。本包不自动安装，不请求联系人、会议账号或凭证。WorkBuddy 宿主实际文件和执行权限未实测；内部草稿可在允许的离线环境直接执行。

## 直接复制的合成示例

**需要准备：** 内置 [脱敏合成计划](../../tools/qa/meeting-timezone-preflight/samples/demo.json)，不用真实日历。实际输入按[字段说明](../../tools/qa/meeting-timezone-preflight/schema.md)确认一个 IANA 主时区、日期、时长、各地区以及已知的工时／拟稿时间。

```text
跑内置会议样例，指出哪一地是前一天、哪条公告时间错写，以及夏令时重复或不存在的时刻。 只生成本地 report.md 和 report.json，不查忙闲、不创建会议。
```

**预期结果：** 上海 12 月 24 日 09:30，洛杉矶实际为 12 月 23 日 17:30（前一天，按给定工时有 30 分钟在外），新加坡 12 月 24 日 09:30。纽约秋季 01:30 重复，列 05:30Z / 06:30Z 等用户选择；春季 02:15 不存在，不猜替代时间。样例工时是虚构规则，并未判断假期。

## 本地验收

在[完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)根目录运行：

```sh
python3 -m venv .timezone-qa
.timezone-qa/bin/python -m pip install -r tools/qa/meeting-timezone-preflight/requirements.txt
.timezone-qa/bin/python -I -B tools/qa/meeting-timezone-preflight/verify_preflight.py
```

Windows 使用 `py -3 -m venv .timezone-qa`，其余命令的解释器换为 `.\.timezone-qa\Scripts\python.exe`。只下载 ZIP 时见[独立运行与预期](../../tools/qa/meeting-timezone-preflight/README.md)，或查看[验收脚本](../../tools/qa/meeting-timezone-preflight/verify_preflight.py)和[合成 JSON 报告](../../tools/qa/meeting-timezone-preflight/expected/report.json)。

## 验证范围

Linux Python 3.12.16、tzdata 2026.6 的最终 ZIP 解包入口运行 **52 项合成测试**，覆盖跨日、DST 缺口和回拨、半小时及 45 分钟偏移、工时边界、坏输入、隐私和不覆盖。**WorkBuddy 桌面与 Windows/macOS 未测；未查真实日历、未提审、未发布。**

## 上架资料

[中英文名称、类目、角色、权限、示例、头像与待核字段](../../tools/listing/meeting-timezone-preflight.md)。平台后台表单未验。
