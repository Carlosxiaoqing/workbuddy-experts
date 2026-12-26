# 会议录音转纪要和待办 · 1.2.1 验收

[正式 ZIP](../../../experts/project-change-impact-reviewer/project-change-impact-reviewer-1.2.1.zip) · [运行说明](../../../experts/project-change-impact-reviewer/README.md) · [字幕示例纪要](expected/会议纪要.html) · [字幕示例待办](expected/待办核对.xlsx) · [原文字例会待办](会议待办.xlsx)

## 从仓库根目录复测

用 Python 3.10+ 和 openpyxl 3.1.5 执行。脚本解压当前专家 ZIP，在临时目录内运行，不联网。内置字幕和文字样例无需语音模型。

```sh
python3 -IB tools/qa/project-change-impact-reviewer/verify_impact.py
```

本地 66 项通过。36 项原项目依赖回归，7 项文字行动表回归，23 项录音和字幕工作流测试。新增检查覆盖字幕时间与缺段、跨段依据、缺模型、转写文件保护、引用不匹配、意图待核、原始相对日期、重复项、HTML 转义、Excel 公式式文本和纯 HTML 降级。该套测试不代表语音识别准确率。

## 从解压后的专家根目录复测

在新工作目录内运行，使用尚未存在的输出路径。第一条演示字幕工作流。第二条复测原会后文字流程。第三条复测依赖分析。

```sh
python3 -IB skills/meeting-action-proof/scripts/recording.py deliver --demo --output-dir 会议样例
python3 -IB skills/meeting-action-proof/scripts/board.py --demo --out 文字例会.xlsx
python3 -IB skills/change-impact-core/scripts/check_impact.py --demo --output-dir 依赖样例
```

- 字幕样例共有 5 段。1 项决定、2 项行动草稿、1 项需澄清、1 项讨论。HTML 里检查原话和时码。Excel 里按时间排序，第一行保留候选人“方宁”和原话“下周三”，第二行没有可靠人选或期限。正式分工与日期均待确认，条件性的直播安排不列为确定待办。演示使用合成字幕，未随包附录音。
- 文字样例判断日为 2026-12-15。7 项中 4 项待核，截止日已过、今日到期、未到期各 1 项。进度全部未确认，检查原文定位、冲突项和进度下拉。
- 原延期影响分析用 [已确认任务台账](samples/demo-plan.json) 与 [字段说明](schema.md) 对照 [预期输出](expected/impact-review.md)。

## 另测真实音频链路

本次用本机合成的 15.9 秒普通话语音测试 M4A 解码、离线转写、分段、拟提要和导出。在 macOS 上可用下列方式生成同类合成输入。音频识别另需 PATH 上的 ffmpeg、whisper-cli 和已准备好的 whisper.cpp 多语种模型。仅使用已获处理授权的材料，不发送录音或转写稿。

```sh
say -v Tingting -o 例会.aiff '大家好，今天开一个短会。[[slnc 1200]]我们决定保留现在的方案。[[slnc 1200]]请李明在周五之前提交测试报告。[[slnc 1400]]会议室还没有确定，明天再讨论。'
ffmpeg -n -v error -i 例会.aiff -ac 1 -c:a aac 例会.m4a
python3 -IB skills/meeting-action-proof/scripts/recording.py prepare --source 例会.m4a --model /本机模型/ggml-base.bin --out 转写.json
```

打开转写 JSON。按包内 `skills/meeting-action-proof/references/recording.md` 给各段拟提要。实际任务由专家完成这一步。不同模型的繁简体、标点、错字与分段可能不同，提要要逐字引用这一次的结果。将草稿保存为提要.json 后运行下列命令。

```sh
python3 -IB skills/meeting-action-proof/scripts/recording.py deliver --transcript 转写.json --draft 提要.json --output-dir 录音核对
```

本次 base 模型给出 4 段，第三段时码 00:00:07.680 至 00:00:11.000。“李明”被误听成“以名”，“会议室”被误听成“會議是”。拟提要时未采用存疑人名。Excel 只保留日期原话“週五之前”，未换算为日历日。人工在 HTML 选择源录音并点击第三段可核实原话。若文件不受浏览器支持，按显示时码打开本地播放器。回听脚本已用模拟播放器事件核对选错文件、跳转、到点暂停与时长越界，另在无界面 Chrome 离线加载该 HTML，先试了错误文件，再选择同一份合成录音。第三段从 7.68 秒播放，约 11.08 秒自动暂停。未实测 WorkBuddy 导入。未测试客户录音、说话人识别或长会识别质量。

## 桌面复测

在空工作区启用对应版本，先用内置字幕演示。再提供自己获准处理的录音或 SRT/VTT，检查是否只处理指定来源、保留暂定与撤销、回听选中正确时段、姓名错听时提示复查。状态见 [仓库索引](../../../index.json)。

## WorkBuddy 客户端解包演示 · 2026-12-26

WorkBuddy 客户端运行解包脚本，合成演示通过。原生导入与召唤未验证。合成字幕生成 5 组回听时码和 2 条行动草稿，条件性安排未列入确定待办。

[产物验收](../../candidates/workbuddy/试用验收.md) · [企业版提审记录](../../maintenance/review-20261226.md)
