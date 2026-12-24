# 字幕交付预检 · 验收

选择这个场景是因为 [WorkBuddy 官方文件处理案例](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Practice-Cases/Practice-One) 已提到视频处理可提供字幕；[YouTube 官方字幕格式](https://support.google.com/youtube/answer/2734698?hl=en) 列出 SRT/WebVTT；[W3C WebVTT](https://www.w3.org/TR/webvtt1/) 说明时间码和条目排序，允许字幕条目重叠。此包只做创作者或译者交付前预检，不声称某市场下载排行。

## 执行

在**仓库根目录**运行，Python 3.10+ / 无 pip 依赖：

```sh
python3 -I -B tools/qa/subtitle-handoff-preflight/verify_preflight.py
```

校验器从最终 [Skill ZIP](../../../skills/subtitle-handoff-preflight/subtitle-handoff-preflight-1.1.0.zip) 解包到临时目录调用实际程序。应看到 48 tests / OK（原 40 + 布局边界 8）。无法创建文件级符号链接的系统可跳过相应用例；Linux 已全过。

也可先解压 ZIP，然后执行以下命令，按本机路径替换。父目录必须已存在，结果目录不能已存在。

```sh
D="/本地解压父目录/subtitle-handoff-preflight"
python3 -I -B "$D/scripts/preflight.py" --demo --output-dir "/结果父目录/字幕合成双轨"
python3 -I -B "$D/scripts/preflight.py" --track "$D/references/demo-with-issues.srt" --duration-ms 8000 --output-dir "/结果父目录/字幕异常"
```

有同一切分的两轨时，用 `--track "/具体/待交付.srt" --reference "/具体/参考.vtt" --confirm-one-to-one` 代替 `--demo`；不确定一一对应就别加确认参数，工具将分别查，不算偏移。另参见 [参数边界](scope.md) 和 [双轨 JSON](expected/pair/report.json) / [异常 JSON](expected/issues/report.json)。

## 桌面验证（未实测）

1. 选空白工作区，按 [相邻使用页](../../../skills/subtitle-handoff-preflight/README.md) 导入并安装 Skill。不要提报市场或授权邮箱、云盘、视频账号。
2. 复制合成提示，检查 WorkBuddy 实际执行脚本并输出两份报告。双轨 380 ms，只是候选；无真实视频读入。再放一份短一条的合成轨，明确未确认相同切分，只输出单轨情况；确认相同切分但条目仍不同，拒绝猜配对。
3. 用异常样例传 8 秒片长，核对行号和问题，不应出现字幕正文、原件机密路径或新增字幕文件。若想验播放，必须另在目标播放器或剪辑器实际预览；本包不自动打开。

## 布局基准

[固定样本、旧/新 ZIP、命令与逐例结果](layout-benchmark/README.md)。核对行为而非耗时；不联网、不渲染、不提交。
