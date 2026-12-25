# 同内容重复文件定位 · 终包验收

测试对象：[用户下载的完整 ZIP](../../../skills/exact-duplicate-files/exact-duplicate-files-1.0.0.zip)。测试脚本 [verify_duplicate.py](verify_duplicate.py) 从此终包检查 CRC、固定文件成员、目录深度，再在临时工作区解包运行真实 CLI。不需要网络、账号、第三方库或真实业务文件。

```sh
python3 -I -B tools/qa/exact-duplicate-files/verify_duplicate.py
python3.13 -I -B tools/qa/exact-duplicate-files/verify_duplicate.py
```

预期两个解释器各显示 Ran 31 tests / OK。只下载 ZIP 时，解压并进入其根目录，用已安装的 Python 3.10+ 执行：

```sh
python3 -I -B scripts/find.py --demo --output-dir "/已有父目录/新报告目录"
```

正常演示 stdout 只有汇总，完整合成结果：[本地 Markdown](expected/report.md)、[JSON](expected/report.json)。

正式模式先准备用户确认的 UTF-8 清单，例如：

```json
{"files":["A/资料.txt","B/拷贝.txt","C/资料.txt"]}
```

```sh
python3 -I -B scripts/find.py --root "/真实本地根路径" --manifest "/已确认清单.json" --output-dir "/已有父目录/新报告目录"
```

在 Windows 修改解释器为 `py -3` 和盘符绝对路径。报告中的 F0001、F0002 等是清单从 1 开始的项序。检查出的 G 组来自完整文件 SHA-256 加逐字节核对，不读取未指定的其他文件，同一文件身份另列，不推断可释放空间。输出失败后使用另一个全新目录；若新目录中残留半成报告不可使用。

## 验收覆盖

- 不同名称同内容、相同名称不同内容、同大小不同内容、空/极短内容、跨缓冲区比较、多个组和 Unicode 文件名。
- 相同路径重复列入、真实硬链接及硬链接+独立拷贝，分别核对。
- 拒绝目录、符号链接和其中间目录、路径穿越、设备名、FIFO、缺件、错误清单、不明确模式、过大清单/文件。
- 真正读取原件前后检查内容/身份/修改时间/状态时间；不覆盖结果、不在源目录写文件、不回显原名/完整路径/摘要/值。
- 定点注入哈希碰撞及读前、中、后的变化，并以独立的合成内容等价组做随机对照；网络 socket 审计。
- 非锁定快照、文件系统访问时间可能变化；桌面和 Windows/macOS 尚未实机测。当前不宣称后台已接收。

## 选题依据（采集日期 2026-12-25，北京时间）

1. [WorkBuddy 官方文件整理实践](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Practice-Cases/Practice-One)、[技能市场指标说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)。市场文档明确区分使用量与安装量，并提供排序方式；公开网页没有本次工具的真实排名和数量，未用私人界面获取，所以排名指标为未知。
2. [Czkawka GitHub 项目](https://github.com/qarmin/czkawka) 同日公开页面约 36.5k stars（项目关注度，非 WorkBuddy 数据）。README 说明其重复/相似文件工具的范围，代码项目展示 MIT 许可；具体 [duplicate 模块](https://github.com/qarmin/czkawka/blob/master/czkawka_core/src/tools/duplicate/mod.rs) 按大小及哈希分组、区分硬链接并分别处理预哈希和完整读取。需求/风险信号：[小文件遗漏 #819](https://github.com/qarmin/czkawka/issues/819)、[macOS 硬链接误判 #999](https://github.com/qarmin/czkawka/issues/999)、[自身路径重复 #1405](https://github.com/qarmin/czkawka/issues/1405)、[重复路径引发不可逆删除 #1187](https://github.com/qarmin/czkawka/issues/1187)。这些是相邻项目的历史用户报告，不是本工具有同样缺陷，也非该项目当前版本缺陷断言。
3. 社区：[DataHoarder 的去重/fpts6i](https://www.reddit.com/r/DataHoarder/comments/fpts6i) 和 [commandline 的多份备份重复需求/17v6mp9](https://www.reddit.com/r/commandline/comments/17v6mp9) 显示备份资料重复判断需求。公开 X/小红书检索未取得可核验的具体样本或排行榜，不假造。选择严格只读、显式选文件、编号报告的局部场景，而非重新实现 Czkawka 的全盘扫描与删除。
4. 本仓已有批量改名预检与 ZIP 材料齐套核对，前者核对改名计划、后者检查压缩包材料完整性，均不判定本地普通文件完全字节相同。因此是新增技能；没有复刻、复制他人代码、图标或样例。
