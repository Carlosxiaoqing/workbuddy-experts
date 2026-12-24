# 简化报价，前后真包同输入 benchmark

**不是 WorkBuddy 的私有评测材料。** 没有取得平台原始附件、表头或第四节三条规则原文。以下是明确标注的合成场景；不可引用为真实供应商、真实订单或平台已通过。

先冻结 [六行简表](quote-1003.csv)、[原规则](review_rules.md)、[人工编写的合成确认原件](confirmed.synthetic.txt)。同一份采样里同时有百分比小数、含税/未税、运费待核、有效期 5 天和 15 天、待补录、部分可比较与不足两家。源表、规则、确认及包指纹、每项判定都在逐例结果里。

| 入参都是同一批文件/同样本 | 1.0.0 | 1.1.0 |
|---|---:|---:|
| 11 个用户可观察结果：逐行金额、明确/不明确的最低、声明/边界、无当轮证据不排名等 | 0/11 | 11/11 |
| 可交付的明细 / 物料结论 | 0 / 0 | 6 / 2 |

旧 CLI 不接受原规则；另外给它最有利的旧原生入口：同一 CSV、--current-label 及旧布尔值，仍为 blocked、零物料。不是拿参数不匹配冒充回归。新版合成甲：10.005×3×1.13+2.50 → CNY 36.42；合成乙 CNY 36.63；较便宜但有效期不足的合成丙保留行、不作赢家。合成 B 的运费未证实，不把它当零，不报整组最低。取消确认原件仍能列可证实金额，但不得报当前轮最低。

运行：在仓库根目录下载 [1.0.0 精确历史 ZIP](https://github.com/Carlosxiaoqing/workbuddy-experts/raw/e1e8940e04dced743f06659520215b7b833bac32/experts/supplier-quote-reviewer/supplier-quote-reviewer-1.0.0.zip)，然后：
```sh
python3 -I -B tools/qa/supplier-quote-reviewer/bench/compare.py /absolute/old.zip experts/supplier-quote-reviewer/supplier-quote-reviewer-1.1.0.zip
python3 -I -B tools/qa/supplier-quote-reviewer/verify_reviewer.py
```

[3.12 基准](results-py312.json) / [3.13 基准](results-py313.json)。另做每个解释器各 66 项最终包回归，其中包含：舍入到分、同价并列、每件差额 0.80 与总差额 2.40 区分、仅一家有效、哈希改动/摘录不符、保留用户声明与三条边界、未支持规则不推断、输出不覆盖、审计索引不含报价、标准 XLSX 和双版回归。**未测真实客户文件、任意自然语言规则、真实身份或桌面/市场。** ZIP SHA-256：`11dafcb85de2d8296bed02b173010a6464ad30e593b887fe2449a6d3e979b3c2`。
