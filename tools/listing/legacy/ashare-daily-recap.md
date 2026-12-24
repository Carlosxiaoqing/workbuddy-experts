# 盘后复盘官（A股盘后复盘解读师） · 历史上架资料

**留档，不表示可直接提交。** 未复跑历史代码；本次未核验 WorkBuddy 桌面、实际后台类目、提审、审核或发布状态。

[同级使用与验收说明](../../../experts/ashare-daily-recap/README.md) · [历史资料总表](README.md)

## 原包静态核对

当前包另有独立的[离线验收记录](../../qa/ashare-daily-recap/README.md)。本卡只核对上架字段，旧版的未验证状态不代表新版的离线测试结果。

### 仓库当前版本 · Expert 1.2.1

- [原始 ZIP：ashare-daily-recap-1.2.1.zip](../../../experts/ashare-daily-recap/ashare-daily-recap-1.2.1.zip)；SHA-256 `4786c4ead2aa380758f285ff830f19a82dd8c91d4393f42e3f82418baaf43b50`。
- 包内名称（中 / 英）：盘后复盘官 / After-Close Recap Officer；来源 `ashare-daily-recap/.codebuddy-plugin/plugin.json`。
- 职业（中 / 英）：A股盘后复盘解读师 / A-Share Post-Market Recap Interpreter。
- 包内行业：`08-FinanceInvestment` · 金融投资；主 Agent `ashare-daily-recap/agents/ashare-daily-recap.md`。
- 中文展示描述 47 字符（含标点），落在当前公开规范的 40–50 范围。
- 快捷提示 3 条。
- 标签 3 条；首次提示与首条相同；Plugin 标识与 name 一致。
- 主 Agent 头部可静态解析，名称、职业与包配置一致。
- 包内既有头像：`ashare-daily-recap/avatars/expert.png`，PNG 512×512，453,301 字节。仅检查文件头；源素材授权与封面未核。

## 可填写文案（草稿，不替换 ZIP）

- **短描述（中文）：**整理已有的A股盘后快照，按资料日期解释市场指标和现象，明确缺失与来源，不提供交易建议或实时行情。
- **Short description (EN):** Explain existing A-share post-market snapshots with source dates and coverage gaps; not real-time quotes or trade advice.
- **长描述（中文）：**按输入中的资料日期、市场指标和来源整理盘后现象。缺失字段留空，对时间不一致和资料不可读的情况注明边界。无需查询个股交易指令，更不把旧快照写成当日实时数据。
- **Long description (EN):** Summarize the dated evidence already supplied, identify market signals and gaps, and distinguish present records from historical examples. Do not infer missing values or recommend trades.
- **适用角色与行业：**需要理解既有盘后资料的投资者、研究学习者；历史快照解读。
- **服务类目：**待确认；包内“金融投资”是专家行业编号，不代表服务类目、主体适用或金融资质。
- **触发：**盘后复盘、历史快照解读、指标口径。
- **权限和使用边界：**仅用内置历史种子和合成缓存做本地验收；不验证线上行情、通知送达、桌面或真实账户。
- **素材：**沿用上方包内可核实的素材路径；未准备市场封面或真实运行截图，形式与权限以后台实际核对为准。

### 合成示例（不是包内快捷提示）

1. 按内置历史快照列资料日期、指标类别和缺失字段，不查行情。 / List date, metric groups, and gaps in the bundled historical example without refreshing quotes.
2. 把示例标上已知、未提供和不能判定，不编数。 / Label sample fields as known, missing, or indeterminate; do not invent values.
3. 核对两个合成快照是否同日同口径，不给投资建议。 / Check whether two synthetic snapshots have comparable dates and definitions; give no trading advice.

## 复核依据

对照 [专家规范](https://open.workbuddy.cn/docs/expert)、[技能规范](https://open.workbuddy.cn/docs/skill)和[通用上架资料](../README.md)。包内声明不代表账号权限；未运行归档包或示例。
