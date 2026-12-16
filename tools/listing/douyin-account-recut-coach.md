# 抖音账号复盘与剪辑教练 · WorkBuddy 上架资料

**本地自测通过；WorkBuddy 桌面未测；未提审/未发布。** 此处是版本资料，未操作后台。

| 字段 | 内容 |
|---|---|
| 版本与类型 | Expert · douyin-account-recut-coach · 1.0.0 |
| 展示名 | 抖音账号复盘与剪辑教练 / Douyin Account Review & Editing Coach |
| 职业 | 短视频数据复盘与剪辑指导 / Short-Form Video Review and Editing |
| 专家行业分类 | `06-ContentCreative`（内容创作），包内已配置。 |
| 开放平台服务类目 | 建议「工具 → 办公」，以实际主体后台为准；未验证。 |
| 适用角色与行业 | 抖音内容创作者、短视频剪辑、账号运营；内容制作、企业新媒体、教育等。 |
| 触发 | 抖音账号复盘 / 看留存和流量差别 / 给我下一条的剪辑实验。 |
| 输入与输出 | 本地脱敏、已确认的作品与后台证据 JSON → 账号报告、证据清单、断点记录、复测。 |
| 依赖与权限 | Python 3.10+（标准库），只读明确本地文件、只写新目录；无账号/OAuth 连接器，不跟链接、不自动上传或发布。 |
| 图标与素材 | [原创 PNG 512×512](assets/douyin-account-recut-coach.png)、[合成演示报告](../qa/douyin-account-recut-coach/expected/account-report.md)。不使用平台 Logo 或后台个人截图；其它封面要求未核实。 |
| 验收 | 最终 ZIP 通过 38 项合成测试，公开文档的接口数据使用模拟形状；真实后台、桌面未测。 |

**中文短描述**：用已确认的后台快照复盘抖音账号，逐条标出证据与缺项，给下一条视频可执行的改剪和复测建议。

**英文短描述**：Review a Douyin account from confirmed snapshots. Trace missing and visible data to evidence, then plan and retest edits.

**长描述**：把单个抖音账号明确提供的脱敏作品清单和逐条快照，整理成覆盖清单、可比组证据和改剪实验。区分播放次数与人数、统计窗口、封面入口和播放后留存；资料不足就降级。支持本地导入指定官方响应结构和复测；不自动绑定账号、抓数据、读取私信或发片。

## 快速提示

1. 跑内置合成账号演示，只看本地数据，给我覆盖清单、逐条复盘和一张可复测的剪辑卡。
2. 用我确认的脱敏后台批次复盘这一个账号；遇到缺数据、口径不一致或分页失败，逐项标记。
3. 对照这两条同类视频的同发布后窗口，复测我只改开头的实验。

标签：抖音复盘、短视频剪辑、留存分析。初始提示与第一条一致。

- [下载专家 ZIP](../../experts/douyin-account-recut-coach/douyin-account-recut-coach-1.0.0.zip)
- [使用说明](../../experts/douyin-account-recut-coach/README.md)
- [验收说明与合成样例](../qa/douyin-account-recut-coach/README.md)
- [官方类目与上架规范总表](README.md)
