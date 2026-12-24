# A股盘后复盘解读师 1.2.1 · 离线验收

[当前上传 ZIP](../../../experts/ashare-daily-recap/ashare-daily-recap-1.2.1.zip) · [同级手册与召唤示例](../../../experts/ashare-daily-recap/README.md) · [测试脚本](verify.py)

从仓库根目录运行（Python 3.10+；仅验证 Agent frontmatter 需要 PyYAML 6.x，运行包内取数脚本本身无需第三方库）：

```sh
python3 -I -B tools/qa/ashare-daily-recap/verify.py
```

25 项，包括版本/入口一致、YAML 与展示字段、真实 CLI 的日报/周报/缓存/种子、标准输出可解析、来源警告、空缓存、指定缺期、无跨来源缓存替代、HTML 新文件和拒绝覆盖。测试用临时 HOME、空目录或合成缓存和 `--offline`，不发 HTTP、不建通知任务、不读个人账户。Linux Python 3.12/3.13 分别通过；不是 WorkBuddy 桌面或交易日真实接口验收。不要用 `--verify --offline` 的成功推断线上服务可用，它只验证当前可取得的材料。

手工：在新工作区召唤专家，要求“仅离线运行内置种子，给出实际来源和资料日期，不能判断线上今天是否已发就说未知”。期望内置 2026-12-11 数据，不冒称当日指数或收益。失败时仅报告宿主版本、包版本、命令和错误类型，不要发送账户或私人行情。原版 [1.2.0 可追溯](https://github.com/Carlosxiaoqing/workbuddy-experts/blob/ccede67f5a81bd743aad7d644bd8fe1ea382ccb1/experts/ashare-daily-recap/ashare-daily-recap-1.2.0.zip)。
