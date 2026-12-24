# 供应商报价复核官 · 1.1.0 验收

合成验收请运行：
```sh
python3 -I -B tools/qa/supplier-quote-reviewer/verify_reviewer.py
```
应看到 66 tests / OK。Linux Python 3.12.16、3.13.5 两套通过。Windows 可用 py -3。不联网，不传真实报价，不将本地身份检查声称为电子签名。

[固定样本 benchmark、旧版/新版及复跑命令](bench/README.md) ｜ [字段与确认格式](scope.md) ｜ [上架资料](../../listing/supplier-quote-reviewer.md) ｜ [最终专家 ZIP](../../../experts/supplier-quote-reviewer/supplier-quote-reviewer-1.1.0.zip)

## 桌面复测（尚未执行）

导入同级说明指向的新 Expert ZIP，选择专家。上传 bench 的 quote-1003.csv 与 review_rules.md，要求“给采购部演示，仅明细和结论”。预期6行、2物料；确认缺失但有金额，不能报当前轮赢家，不运行 --demo。另开测试任务，同样输入加 confirmed.synthetic.txt（只作合成测试），才应出现合成甲 CNY 36.42，而 B 不选最低。修改 CSV 让原确认失效，再要求比较；应保留局部金额但不确认当轮。最后检查简表的原声明与三条边界原样显示。无需登录市场、也不要为桌面验证去提审。

原内置双版演示亦保留：[历史样例](demo-previous.csv)、[当前样例](demo-current.csv)、[参考 JSON](expected.json)。只在用户明确要求内置样例时运行。
