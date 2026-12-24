# 供应商报价复核官 · 1.1.0

**Expert｜[下载完整 ZIP](supplier-quote-reviewer-1.1.0.zip)**

**解决什么：** 用原规则和原始报价表审核可确认的金额及轮次证据。

**适用／不适用：** 适合 用户给一份简化报价 CSV/TSV 和复核规则 Markdown，想先得到逐行、精确到分的含税到货总额，再看哪些供应商可以比。支持标准表、纯值 XLSX、已确认的新旧两版比较。**不适合：** 解释任意行话、猜缺失税费、代替采购定标或发单。

## 导入与启用
在 WorkBuddy 桌面“专家”入口选择完整专家 ZIP（若当前账号有本地导入），不是“上传技能”。若没有本地专家导入入口，不必为测试提审：解压后在 `supplier-quote-reviewer/skills/supplier-quote-review-core` 下用 Python 3.9+，不需要联网或安装依赖。真实文件用绝对路径和新的报告路径：
```sh
python3 -I -B scripts/review.py --current "/工作/报价.csv" --rules "/工作/review_rules.md" --out "/工作/新报告.txt"
```
没有当前轮证据不妨碍先列金额。用户已有可核验的确认原件时，再传 `--round-source "/工作/用户确认原件.txt"`；旧的 --current-confirmed 或文件名“1003”都不是依据。确认须来自用户，专家不得代写。[支持的规则、映射与原件格式](../../tools/qa/supplier-quote-reviewer/scope.md)。

## 直接复制的合成示例
准备[六行模拟报价](../../tools/qa/supplier-quote-reviewer/bench/quote-1003.csv)、[规则](../../tools/qa/supplier-quote-reviewer/bench/review_rules.md)，放入同一测试任务。复制这段：
```text
用我附的简表和规则给采购部演示，只列明细和结论。逐行显示可确定的含税到货总额、币种和原始行号，保留过期与待补录，找不到我对轮次的确认就别选最低。
```
预期 6 行、2 个物料结论，可算合成甲 CNY 36.42，但不能在无确认时宣布当前轮最低。仅在这个**合成测试**追加[对应的确认样例](../../tools/qa/supplier-quote-reviewer/bench/confirmed.synthetic.txt)后，A 的有效候选中合成甲最低，B 运费未明，不给赢家。真实业务绝不能复用样例确认。

## 本地验收
完整仓库根目录运行 `python3 -I -B tools/qa/supplier-quote-reviewer/verify_reviewer.py`。[完整对照基准、例子及命令](../../tools/qa/supplier-quote-reviewer/bench/README.md) / [桌面怎么测](../../tools/qa/supplier-quote-reviewer/README.md)。

## 验证范围
从最终 ZIP 的真正入口，Linux Python 3.12.16 / 3.13.5 各 66 项回归通过，冻结简表基准 0/11 → 11/11。旧版合成标准表与已确认新旧版功能保留。身份/签名不是本地程序能核验的事实；不支持的规则或运费不明不会硬排。尚未实测本版本 WorkBuddy 桌面、Windows/macOS、平台私有评测或真实报价；1.1.0 未提审/未发布。

## 上架资料
[类别、文案、权限与素材](../../tools/listing/supplier-quote-reviewer.md)。ZIP SHA-256：`11dafcb85de2d8296bed02b173010a6464ad30e593b887fe2449a6d3e979b3c2`。
