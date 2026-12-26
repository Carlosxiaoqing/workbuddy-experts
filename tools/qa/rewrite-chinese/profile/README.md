# 复核步骤

同目录 trial.json 每篇有原稿、三份改稿、匿名映射、两轮校对和事实复查。order 依次对应第一位校者的 A、B、C，第二位反序。audit 是独立事实核对顺序。校对数据为整篇定稿，或按序替换唯一命中片段的列表，空列表即原样可用。facts 是核对者标记的疑点，需回到原稿核实。分组名 plain 指普通润色，paste 指每次附历史，profile 指使用学习档案。

运行方式如下。第一条命令只复算距离和汇总。第二条命令在临时主目录重新执行 30 次学习，核对每次状态，参数替换为下载的对应技能 ZIP。两项均使用 Python 3.10 以上的标准库。

```bash
python -IB score.py
python -IB replay.py /path/to/rewrite-chinese.zip
```

history.json 是模拟作者的历史改稿，hidden.json 是出题时留给盲校者的偏好。events.json 保存模拟材料对照产生的输入，curves.json 为逐篇回放状态。这里只为测试留存模拟证据，默认档案不保存原文，用户另外同意后才可保留最近三组全文。points.json 是每篇的距离，result.json 为统计结果，不能靠复算生成新模型回答。全部内容均为测试材料，不含用户实际文稿。

combined.json 为同题复测，combined-result.json 为其统计。首次测试包见本地材料 first-trial.zip。当前发布包对应复测，replay.py 可以用该包同时复核原学习规则及范例。两包的规则状态均可用 replay.py 核对，第二包还会逐次验证范例存取。spot.json 记录定向末读步骤对 10 篇初轮档案成稿提出的补丁，不计入得分。编辑量按程序独立计算，HTML 的着色只用于辅助阅读。
