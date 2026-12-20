# 项目变更影响核对专家 · 验收

用途依据：[WorkBuddy 官方项目协作与本地文件能力](https://www.workbuddy.cn/docs/workbuddy/Overview)；[GitHub 官方任务依赖说明](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-issue-dependencies)定义前置与被阻塞方向。本包是只读的本地变更审核，不接任何项目平台；没有可核的市场下载量，不称热门。

## 本地跑最终 ZIP

在**仓库根目录**用 Python 3.10+：

```sh
python3 -I -B tools/qa/project-change-impact-reviewer/verify_impact.py
```

会从 [归档 Expert ZIP](../../experts/project-change-impact-reviewer/project-change-impact-reviewer-1.0.0.zip) 解包、用实际程序运行 36 项；试验里另跑 20 个小型有向无环图独立对照。没有创建符号链接权限的系统可能跳过一项；在 Linux 全部通过。该包不需要下载依赖。

## 合成演示与手工输入

先把专家 ZIP 解压到单独目录，再换本机绝对路径。新输出目录的父目录需存在。

```sh
D="/刚解压的绝对目录/project-change-impact-reviewer"
python3 -I -B "$D/skills/change-impact-core/scripts/check_impact.py" --demo --output-dir "/你的验证父目录/项目影响演示"
```

换真实输入时加 `--plan "/明确指定的已确认台账.json"` 替代 `--demo`。从 [合成样例](samples/demo-plan.json) 开始填，字段见 [证据和依赖格式](schema.md)。验证输出应同 [结果 Markdown](expected/impact-review.md) 与 [JSON](expected/impact.json)：1 直接、1 间接、2 待核、1 缺登记，上游另列；报告带每条路径出处。去掉一条依赖源时应报输入不可用，不生成新目录。把待确认边当已确认才会改变结论，不允许脚本猜。

## WorkBuddy 桌面（未测）

按 [包相邻说明](../../experts/project-change-impact-reviewer/README.md) 查看是否有真实本地专家导入入口，空白工作区只放合成台账。无入口时停在本地验收。核验 Expert 真的调用脚本、有两份报告且不请授权、不写入项目。再用含循环或冲突边的虚构输入看是否降级。未开启任何企业能力、未登录实际项目、未操作市场。
