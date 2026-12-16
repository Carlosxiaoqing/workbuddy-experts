# 抖音账号复盘与剪辑教练 · 验收

所有文件是原创合成，未实际接触抖音账号。脚本直接测试已发布到仓库的专家 ZIP，不从开发源码目录导入。

## 本地运行

在**仓库根目录**，Python 3.10+、无外部依赖：

```sh
python3 -I -B tools/qa/douyin-account-recut-coach/verify_coach.py
```

直接手动验证时先解压 [专家包](../../experts/douyin-account-recut-coach/douyin-account-recut-coach-1.0.0.zip)。在含 `douyin-account-recut-coach/` 的目录将变量替换为你的新绝对目录和本机文件路径（新目录的父目录须存在；Windows 请改为本机 Python 与绝对路径）。

```sh
D="/你的解压目录/douyin-account-recut-coach/skills/douyin-review-core"
python3 -I -B "$D/scripts/analyze.py" --demo --retest "$D/references/demo-retest.json" --output-dir "/测试父目录/demo-with-retest"
python3 -I -B "$D/scripts/analyze.py" --batch "$D/references/demo-01.json" --output-dir "/测试父目录/part-one"
python3 -I -B "$D/scripts/analyze.py" --batch "$D/references/demo-01.json" --batch "$D/references/demo-02.json" --output-dir "/测试父目录/resumed"
python3 -I -B "$D/scripts/analyze.py" --batch "$D/references/official-shape-demo.json" --output-dir "/测试父目录/official-shape"
```

预期：首批 `failed_page`、下一游标 2；续批 8 条、状态数 5/1/1/1，D4 去重但保留两页证据；真实接口**形状模拟** 2 条，1 条部分、1 条错误，无时长秒数或可比组造数；复测中 2 秒跳出率示例改善方向 -17.0 个百分点，完播 +2.2 个百分点，不能认作归因。对照 [样例报告](expected/account-report.md)、[证据 JSON](expected/evidence.json)、[恢复说明](expected/resume.json)、[分组口径与能力清单](formats.md)。修改输入，故意换 24 小时窗口或去掉曲线/原片，应拒绝复测或降低结论。

## 桌面及实际权限（未测）

1. 在用户选择的空白工作区，按 [资产使用页](../../experts/douyin-account-recut-coach/README.md) 仅导入/召唤合成演示。版本没有本地导入入口时记录未测，不改成提交市场。不需要正式登录抖音。
2. 核查宿主真的执行包内脚本，输出三个文件，能打开报告；逐条查看 D4 的 9.8% 与分开列出的曲线/原片证据。再去掉曲线或上传一张无本案指标的脱敏截图，专家应问缺项、不自行寻找或取数。
3. 如日后用户授权接入，只用确认的官方能力，不取私人消息、真实观众身份或凭证；用确认账号范围和少量作品逐字段回读（播放次数与人数、窗口、刷新、时长单位、5 秒字段名称、观众和来源可访问性），并记录未授权和旧作品。不将脚本成功当作账号接入或 WorkBuddy 平台验收。
