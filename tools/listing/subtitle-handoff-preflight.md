# 字幕交付预检 · WorkBuddy 上架资料

**1.1.0 本地自测通过；WorkBuddy 桌面未测；未提审/未发布。** 本页供填写，未操作后台。

| 字段 | 内容 |
|---|---|
| 资产与版本 | Skill · subtitle-handoff-preflight · 1.1.0 |
| 展示名（中/英） | 字幕交付预检 / Subtitle Handoff Preflight |
| 服务类目建议 | 工具 → 办公（文件交付核对），以主体后台准，未验证；不使用专家行业 ID。 |
| 人群/行业 | 视频剪辑、字幕译者、内容运营；课程制作、企业培训、自媒体与本地化。 |
| 触发 | 字幕交付预检 / 看两轨有没有整体偏移 / 列出字幕重叠和读速。 |
| 输入→输出 | 1–2 个用户点名的本地 UTF-8 SRT/WebVTT；本地 Markdown 和 JSON。 |
| 权限与限制 | Python 3.10+ 标准库，只读指定文件、只写新目录；不联账号、不读视频，不外发或改时码。 |
| 图标与素材 | [原创可选图标 512×512 PNG](assets/subtitle-handoff-preflight.png) · [合成报告](../qa/subtitle-handoff-preflight/expected/pair/report.md)。正式封面规格/必填项未核。 |
| 验收 | 最终 ZIP 双环境各 48 项回归全过；固定布局基准无效 12/12 提醒，合规 0/12 误报，桌面与剪辑器未测。 |

**中文短描述**：只读检查 SRT、WebVTT 时间轴、重叠和可读性；明确两轨逐条对应后，定位时间码偏移。

**长描述**：在交付 SRT 或 WebVTT 字幕前，按原件指纹和行号发现时间倒序、重叠、抄错时间格式、空条目、文字过挤或已知视频时长外的 cue。两个语言版本明确同切分时分别比较起止偏移，不自动猜配对或修改。WebVTT 另外检查 align、vertical、size 的字段值和单条内重复声明，只给出复核提示，不将其误判为无法播放。只输出本地检查报告，不读视频、不上传或认定平台验收。

## 快速提示

1. 跑内置合成字幕，核对待交付轨和参考轨的时间差，不修改文件。
2. 只检查指定 SRT，成片长 8000 毫秒，列出倒序、重叠和超长行。
3. 这两份字幕由同一切分翻译，按条比较开始和结束偏移，不自动修正。

- [技能 ZIP](../../skills/subtitle-handoff-preflight/subtitle-handoff-preflight-1.1.0.zip)
- [使用说明](../../skills/subtitle-handoff-preflight/README.md)
- [合成验收](../qa/subtitle-handoff-preflight/README.md)
- [上架规范总表](README.md)
