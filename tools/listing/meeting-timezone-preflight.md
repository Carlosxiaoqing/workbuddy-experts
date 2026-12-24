# 跨时区会议时间核对 · WorkBuddy 上架资料

**本地自测通过；WorkBuddy 桌面未测；未提审/未发布。**

| 字段 | 内容 |
|---|---|
| 类型/版本 | Skill · meeting-timezone-preflight · 1.0.0 |
| 显示名（中 / 英） | 跨时区会议时间核对 / Cross-Time-Zone Meeting Check |
| 服务类目 | 建议 工具 → 办公；实际主体、三级与后台表单待核。Skill 不填专家行业编号。 |
| 角色/行业 | 跨境运营、研发协作、行政和远程团队协调；跨行业会议草稿复核。 |
| 触发 | 发跨区会议通知前核时间 / 比较当地时间和工时 / 核对夏令时。 |
| 输入/输出 | 本地脱敏的确认时区和会议草稿 JSON → Markdown 与 JSON：匿名场次、当地日期/偏移、需核时间及工时边界。 |
| 权限/依赖 | Python 3.10+、tzdata 2026.6；只读用户指定 JSON，写新本地目录；不访问日历、邮箱、联系人、网络，不自动生成邀请或改时间。 |
| 头像/素材 | [原创可选 512×512 PNG](assets/meeting-timezone-preflight.png)；[合成报告](../qa/meeting-timezone-preflight/expected/report.md)。额外封面或截图和正式主体项未核。 |
| 验收 | 最终 ZIP 52 项本地合成测试；WorkBuddy 未运行。 |

**中文短描述**：在发会议通知前核对各地日期、当地时间和已声明工时，标明夏令时歧义与错写时间，不查日历或发邀请。

**英文短描述**：Check meeting times, local dates, and declared working hours across time zones before sharing an invite, without accessing calendars.

**中文长描述**：发通知前核对用户已确认的时间草稿。用固定 IANA 规则换算各地日期与 UTC 偏移，对照用户提供的当地时间和工时，标出跨日、上班时段外以及夏令时歧义。重复时间不替用户选，不存在的时间不猜；不查询忙闲日历或发出邀约。

**英文长描述**：Review an explicit meeting draft across IANA time zones, compare its proposed local times to the calculated time and flag declared working-hour gaps. Keep ambiguous times unresolved until a choice is confirmed. Calendar access and invitations are outside scope.

## 合成示例与触发语

1. 跑内置会议样例，指出哪一地是前一天、哪条公告时间错写，以及夏令时重复或不存在的时刻。
2. 用我确认的脱敏 JSON 核对各地会议信息，只写本地报告，不查日历或代发邀请。
3. 这个本地开始时间遇到夏令时回拨。若有两个 UTC 候选就同时列出来，不替我选择。

- [Skill ZIP](../../skills/meeting-timezone-preflight/meeting-timezone-preflight-1.0.0.zip)
- [同级使用说明](../../skills/meeting-timezone-preflight/README.md)
- [验收脚本和样例说明](../qa/meeting-timezone-preflight/README.md)
- [类目规范总表](README.md)
