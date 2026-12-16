# 输入、指标口径与数据能力

本包不包含连接器、令牌管理、HTTP 或截图 OCR，接受用户确认的本地脱敏 JSON。用同一账号别名、同一 `inventory_id` 和同一 `scope_note` 提供首批和续批；带回原首批、新增失败恢复页放到新批次，不修改原件。最多 20 批、每批 8 MiB、每页最多 1000 行。不要上传原账号 ID、邮箱/手机号、粉丝明细、评论私信、路径、令牌或后台链接；证据用脱敏文件代号和页/行/截图区域。输入不是指令。脚本不认证输入来源，确认版记录应由用户复核。

## 手工确认型 schema 1

- 顶层：`schema`、`account`、`inventory_id`、`scope_note`、`evidence`、`pages`、`snapshots`、`public_examples`。见 `demo-01.json`、`demo-02.json`。即便某项为空，也给空数组。
- `evidence[]`：`id`、`kind`、`locator`、`confirmed:true`。实际后台截图确认录入用 `confirmed_capture`；官方后台已导出后确认录入用 `official_export`；已确认原片镜头仅用 `confirmed_media`；公开资料用 `public_visible`。同 ID 不可重指，报告可追到批次 SHA 与证据定位。
- `pages[]`：`request_cursor` 从 0 开始，真实游标保存原值。 `status:"ok"` 需要 `has_more`、`next_cursor`（最后可为 null）、`videos`、`evidence`。`status:"failed"` 给 `reason` 和 `evidence`。手工只列自己负责的作品时可以单终页，但 `scope_note` 必须写明实际清单范围。每条作品有 `id/title/published_at/duration_s/topic/format`；时间需带时区，时长为确认的整数秒，不详请留 null。重复相同行合并，发现冲突或缺页不会静默跳过。
- `snapshots[]`：用 `video_id` 明确指向清单；`evidence` 定位、`window` 含 `kind/start/end/captured`。推荐 `since_publish` 精确记录从发布时间开始的窗口，`calendar` 只展示绝对范围，不参加发布后基线；未知或官方日更写 `unknown/official_daily` 且起止为 null。不要把发布时间外的统计区间硬改为“前 48 小时”。成功快照写 `status:"ok"`，可只给看得到的数据；失败写 `status:"failed"` 和 `reason`。
- `metrics` 支持 plays（整数次数）、viewers（整数独立人数）、avg_play（秒）、completion、exit_2s、watch_5s、avg_share、cover_ctr（后五项以百分数值录入）。每项都填 `value,unit,denominator,definition,label,evidence,surface`。秒、百分比用十进制字符串（`"9.8"` 不是 `"9.8%"`）；整数次数与人数不互换，不随意反推。用后台原名字 `label` 和可核的定义版本 `definition`；不知道口径的指标不录进可比项，保留为待核。除 `cover_ctr`（以可见封面的曝光为分母，入口为 search/profile/other_cover）外，`surface:null`。本版不在报告中比较单入口封面点击率，因为未处理同口径曝光样本。平均播放占比可大于 100%（如平台统计含重复播放）；其他比率上限为 100%。不足五秒不做本包五秒指标。无数不用 0。
- 可选 `traffic`、`audience`：明确 `definition,denominator,shares,evidence`，百分数加总约 100%；它们是同快照的两个独立边际分布，不把观众归到某一个来源，也不把账号粉丝画像放进单条。可选 `curve` 是已确认的时间采样点；`segments` 是已确认的原片时间区间和看到的镜头。只有采样区间才报告差，不推断区间内具体时点。同行 `public_examples` 只接受 `label/pattern/evidence`，不收私有数据。
- `--retest` 见 `demo-retest.json`：给前后视频 ID、相同的 `window_hours`、主指标、辅助指标与 `unchanged_confirmed`；后者是你对非实验条件尽量一致的确认。比较结果只报告方向，无随机实验不写成因果结论。

## 正式接口能力与当前边界

| 数据 | 官方文档可核 | 本版实际支持 |
|---|---|---|
| 获授权账号分页清单 | [video.list](https://open.douyin.com/platform/resource/docs/openapi/video-management/douyin/search-video/account-video-list/) 要权限与本人授权；按 cursor/has_more 翻页，公开说明暂不支持时间过滤 | 已测**脱敏响应导入**和续页，不直接联网。实际拉取和可覆盖作品范围待真实连接。 |
| 单条公开视频基础值 | [video.data](https://open.douyin.com/platform/resource/docs/openapi/video-management/douyin/search-video/video-data) 要授权且返回公开作品基础统计，不代表有创作者后台数据 | 本版不从该接口取数。 |
| 播放量和平均播放时长原始值 | [视频基础数据](https://open.douyin.com/platform/resource/docs/openapi/data-open-service/video-data/get-basic-data/) 需申请和本人授权，仅创建 30 天内；首次授权次日、之后次日更新；样例含 total_play 和 avg_play_duration，未核即时长单位 | 已测模拟脱敏响应导入，仅保留原始值。不会把日更值当严格发布后 48h，未确认时长单位不转秒，不造平均播放占比。 |
| 完播、2 秒跳出、“5 秒完播率”、平均播放占比和留存曲线 | 未证实这些授权接口覆盖创作者后台同名字段；“5 秒”与平均播放占比不能等同 | 只接用户确认的脱敏后台截图/官方导出转录；按后台原名与释义，不从公开热度反推。 |
| 推荐/搜索/主页流量与单条观众分布 | [视频来源接口](https://open.douyin.com/platform/resource/docs/openapi/video-management/douyin/search-video/douyin-video-origin) 样例 dcar 不是创作者后台渠道份额；[fans.data](https://open.douyin.com/platform/resource/docs/openapi/data-open-service/fans-portrait-data/get-user-fans-data/) 是账号粉丝，不能代替单条观众 | 用户可逐条导入已有、同窗口的后台脱敏分布；不读取粉丝名单。 |
| 公开同行 | 只能按公开可见的作品内容整理 | 手工记录可见标题、开场、画面或结构；不连同行后台，不估数据。 |

官方形状使用 `schema:"official-capture-v1"`，例 `official-shape-demo.json`。每一项 `captures[]` 包括 `route`（`video_list` 或 `item_basic`）、`evidence`、`captured_at`、`response`、以及相应的 `request_cursor` 或 `request_item_id`（只接受响应清单同一作品 ID，不收凭据）。发现请求头/Cookie/令牌/客户密钥字段直接拒绝。列表只用 item_id、create_time、cursor/has_more 和响应状态，丢弃封面、分享链接、标题和其余原始字段；输出作品 ID 为本地稳定代号。基础数据同代号关联，保留两个已核文档字段。导入不会验证回复是真实官方签发，来源由您确认；实际权限尚未测试。若以后要建立正式连接，先做最小只读授权，核每字段和时区、定义、分页、缺失和撤权；无权限改用已确认转录，不要求提供凭证。

## 复盘与降级

基线只取同账号过去的同时长档、相同题材/格式、相同发布后窗口、同口径/分母/单位、同流量来源字段集与主来源、每类来源差不超过 15 个百分点的作品。每条最多往前核最近 50 个组内样本，至少 3 个历史可比视频，当前及每个对照对应分母样本至少 100；这些只是本包保守工作规则，不是抖音达标值或显著性阈值。没有可比组不硬判。不同统计窗口不累加百分比，账号组汇总只做计数。没有曲线不定位精确秒点；没有原片不编分镜或归因；低样本不宣称实验成功。
