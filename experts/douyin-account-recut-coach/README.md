# 抖音账号复盘与剪辑教练 · 1.0.0

**Expert · [下载同目录 ZIP：douyin-account-recut-coach-1.0.0.zip](douyin-account-recut-coach-1.0.0.zip)** · [打开本地合成账号报告](../../tools/qa/douyin-account-recut-coach/expected/account-report.md)

**解决什么：** 把一个抖音账号已经拿到的作品清单、逐条数据、流量来源和可核镜头整理成复盘。按同口径分组，区别“没取到”“待验证”和观察，给下一条可以改什么、怎么复测。

**适用／不适用：** 适合运营与创作者复盘同类内容、验证改剪动作。不是自动绑号、爬取、发片、同业后台取数或爆款预测。没有后台字段、原片、留存曲线或可比样本就降低结论，不归因。

## 导入与启用

1. 下载**专家 ZIP**。WorkBuddy「专家·技能·连接器 → 专家 → 我的专家」。只有当前版本出现本地专家导入/安装入口才选择 ZIP；不要用「添加技能」或走市场提审绕过。官方确认有召唤入口，是否有本地 ZIP 入口仍依版本；无入口用下文脚本。见 [WorkBuddy 专家中心](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Expert-Center) 和 [专家 ZIP 公开规范](https://open.workbuddy.cn/docs/expert)。
2. 从空白测试工作区选择并召唤专家。脚本运行要 Python 3.10+，无第三方依赖。先用合成演示，不访问任何真实账号。
3. 真实任务只点名需要读的材料：账号/作品代号、发布时间及统计区间、已确认的脱敏后台截图/导出、本地文件或带时间码的稿。先核指标原名、分母和可见字段，再转录到 [允许的 JSON 结构](../../tools/qa/douyin-account-recut-coach/formats.md)。本版不自动绑抖音、不读浏览器登录态、不要求凭证。可接合规获权后已有的两种脱敏官方响应文件，格式已用模拟验证，未跑真实授权。

## 直接复制的合成示例

**需要准备：** 无。内置 [首批](../../tools/qa/douyin-account-recut-coach/samples/demo-01.json)、[续批](../../tools/qa/douyin-account-recut-coach/samples/demo-02.json)、[复测卡](../../tools/qa/douyin-account-recut-coach/samples/demo-retest.json)，连的是合成数据，不是平台账号。

```text
召唤「抖音账号复盘与剪辑教练」。用内置合成批次复盘，先报清单覆盖，再检查 9.8% 是否能定位问题。给一张能执行的剪辑卡并用内置 D4、D5 复测，同一发布后 48 小时、同流量来源。不要登录、上传或发送。
```

**预期结果：** 8 条作品；5 条指定核心指标完整、1 条部分、1 条失败、1 条未有快照。第 2 游标的模拟失败经过续批恢复，失败痕迹不丢。D4 的整条完播率 9.8% 不足以断定封面/开头；还有同组基线、曲线 0–2 秒采样段与片段证据时才优先改开头。D4→D5 复测 2 秒跳出 47%→30%（少 17 个百分点），只说明示例变化，不证明因果。

## 本地验收

在**完整仓库根目录**（有 `index.json`）运行。Python 3.10+，无需 pip。只有 ZIP 时可先 [下载整仓](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)；Windows 可用 `py -3`。

```sh
python3 -I -B tools/qa/douyin-account-recut-coach/verify_coach.py
```

见 [运行步骤及复测](../../tools/qa/douyin-account-recut-coach/README.md)、[验收脚本](../../tools/qa/douyin-account-recut-coach/verify_coach.py)、[示例结构化证据](../../tools/qa/douyin-account-recut-coach/expected/evidence.json)、[断点清单](../../tools/qa/douyin-account-recut-coach/expected/resume.json)。输出本地账号报告、逐条证据和续跑信息，不自动外发。

## 验证范围

实际 ZIP 解包后通过 38 项合成回归，覆盖遍历/缺页/冲突/恢复、身份与窗口、分母、流量分布、无原片/曲线、小样本、官方响应字段形状与不存凭证、复测和不覆盖。**没有登录或访问真实抖音后台，没有验证 WorkBuddy 桌面导入/召唤、用户授权或实际接口权限，未提审、未发布。** 生成脚本本地运行，不能代替宿主模型的数据处理规定。

## 上架资料

[中文/英文名称描述、适用人群、分类、示例、头像与权限](../../tools/listing/douyin-account-recut-coach.md)。包内「内容创作」，后台服务类目建议与实测分开。
