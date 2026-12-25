# 双表差异对账 · 原创 Expert 验收

**选题证据，2026-12-25（北京时间）：**
- [WorkBuddy 技能市场说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)的使用量、安装量与综合排序是不同维度；[官方表格处理实践](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Practice-Cases/Practice-Three)覆盖表格任务。实查在线版转登录，未读公开实时榜单；安装量、名次均未知。不能把官方案例或其他平台热度当 WorkBuddy 下载数。
- [pandas 核心 merge 实现](https://github.com/pandas-dev/pandas/blob/main/pandas/core/reshape/merge.py)、[README 与当日公开仓库星标约 50.9k](https://github.com/pandas-dev/pandas)、[BSD 3-Clause 许可证](https://github.com/pandas-dev/pandas/blob/main/LICENSE)与 [Issue #16270](https://github.com/pandas-dev/pandas/issues/16270)（重复键可能造成错误的多对多扩张）、[Issue #62742](https://github.com/pandas-dev/pandas/issues/62742)（需要具体违规行）提供真实技术缺口。我们的脚本独立实现、仅标准库，不复制其实现、不引入 pandas 依赖。
- 社区实际求助：[千行 ID 名单两边独有](https://www.reddit.com/r/excel/comments/10eilli)、[匹配行后比较数值](https://www.reddit.com/r/excel/comments/pbizqv)、[只看相同金额还要区分不同交易](https://www.reddit.com/r/excel/comments/1k7g7rj)。当日 X/小红书公开检索未取得能直接核实的相关帖子，不杜撰来源、点赞或下载。
- 与现库区别：CSV 导入保真检查不对两表匹配；报价复核限定采购口径，本专家不代替供应商定价，负责通用一对一业务键与字段定位。没有把现有专家换皮。

[最终 ZIP](../../../experts/csv-list-reconciliation/csv-list-reconciliation-1.0.0.zip) SHA-256：`79d657427040de46166b08e674038a995b0d35634d6ad29851adfbb0e137eebc`。

从仓库根目录：
```sh
python3 -I -B tools/qa/csv-list-reconciliation/verify.py
```
验收只使用人工合成名单，校验 ZIP CRC/指纹、真实 CLI、双向独有、重复键全组、零不能替代未知、长编号不数值化、容差、缺字段、输入与输出防覆盖、非网络。对应 [同级用户手册](../../../experts/csv-list-reconciliation/README.md)。Linux Python 3.12 与 3.13 从最终 ZIP 各运行 31 项通过（合成数据），包括 900 条随机记录的独立覆盖校验；Windows/macOS 和 WorkBuddy 桌面未测。无平台上架操作。
