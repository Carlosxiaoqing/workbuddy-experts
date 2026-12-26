# 订单与名单对账助手 · 1.1.0

| 项目 | 内容 |
|---|---|
| 中文 / 英文名称 | 订单与名单对账助手 / Two-List Reconciliation Expert |
| 职业 | 订单与名单对账 / Business Ledger and List Reconciliation |
| 行业 | 项目质量（10-ProjectQuality）；适合业务运营、采购台账、项目交付与行政，非财务审计 |
| 建议服务类目 | 工具 → 办公；市场展示分类为数据智能 |
| 中文短描述 | 上传两份 CSV，按订单号找漏单、重复单和金额差异，生成带原表行号的本地对账报告。 |
| 英文短描述 | Match explicitly mapped records across two CSV ledgers; locate missing rows, duplicate keys and field differences without editing the source. |
| 权限 | 点名两份表与独立规则只读，写新本地报告；不安装连接器、联网、账号授权、修改和发送文件 |
| 头像 | [原创 512×512 PNG](assets/csv-list-reconciliation.png) |
| 场景 | 名单缺行、重复号、两份同口径字段比对 |
| 测试 | [最终 ZIP 验收](../qa/csv-list-reconciliation/README.md)；桌面未测，已发布 |
| 下载 | [专家 ZIP](../../experts/csv-list-reconciliation/csv-list-reconciliation-1.1.0.zip) |

**长描述：** 以用户确认的一对一业务键比对两份 CSV/TSV，输出双方独有行、重复组、缺键、字段差异与未核信息。明确列映射和十进制容差，报告按物理行及字段序号定位，不带原始数据、不改原件，不因金额相同宣布交易一致。

**标签：** 名单对账、唯一键核对、字段差异定位。

**快捷提示：**
1. 跑自带的两表样例，列出双方独有、重复主键、字段差异和未核实行。 / Run the sample and locate rows exclusive to either table, duplicate keys, differences and unverified values.
2. 两份 UTF-8 CSV 都用订单号作唯一键，按同币种金额精确对账，标出漏单、重单和差额所在行。 / Reconcile my two CSVs after confirming exact business keys and comparison columns. Keep the inputs unchanged.
3. 按我确认的编码、字段映射和金额容差复核两个版本，生成本地报告。 / Compare both exports using confirmed encoding, field mappings and decimal tolerances, then create a local report.

2026-12-26 企业账号已公开发布。市场展示分类为数据智能。
