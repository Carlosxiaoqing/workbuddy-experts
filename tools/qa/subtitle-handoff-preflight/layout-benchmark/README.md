# WebVTT 基本布局：固定同样本、前后 ZIP 实测

问题：字幕时间正确，但方向、对齐或宽度被播放器忽略。1.0.0 明确不检查定位；1.1.0 新增一个范围有限的提示，**不是旧版时轴解析错误或播放兼容验收**。判定参照 [W3C WebVTT：cue settings list](https://www.w3.org/TR/webvtt1/#webvtt-cue-settings-list) 与 [WebVTT percentage](https://www.w3.org/TR/webvtt1/#webvtt-percentage)。没有下载视频，也没有拿用户字幕做测试。

## 固定输入与门槛

[24 条合成样本](cases.json) 是预先冻结的 12 个合法与 12 个无效组合，每条相同时间轴与正文，仅替换设置。输入清单 SHA-256 `0c3501f215f51cc988a32d0a6afdf6602b1f4c5f89eeab7931d19a6b5388d205`。跑相同的[命令行评测器](compare.py)，从每个 ZIP 的实际 `scripts/preflight.py` 解出入口，无外部依赖。

- 合规 12/12 应为无提醒。
- 无效 12/12 须在第 3 行、第 1 条字幕给出预先指定的单一问题码，级别为“需复核”，不能报时间错误。
- 每例必须保留 1 条完整时轴，不修改原件，Markdown/JSON 不记录字幕正文或本机路径。12 个问题见样本，覆盖值是否合法、百分比拼写和界限、重复声明三组，不代表所有字幕或播放环境。

| ZIP | 合规误报（越少越好） | 无效样本正确提示 | 时间条目均保留、原件未变、报告未泄露测试正文/路径 |
|---|---:|---:|---|
| 1.0.0 | 0/12 | 0/12 | 24/24 |
| 1.1.0 | 0/12 | 12/12 | 24/24 |

Linux 两个解释器结果一致。逐样本结果：[旧 3.12](baseline-1.0.0-py312.json) / [新 3.12](candidate-1.1.0-py312.json)；[旧 3.13](baseline-1.0.0-py313.json) / [新 3.13](candidate-1.1.0-py313.json)。另有[入口回归](../verify_preflight.py)，每个解释器各 48 项（包含既有 40 项、独立边界 8 项）。

## 怎样复跑

1. 准备 Python 3.10+，已测试 Linux 3.12.16、3.13.5。克隆或下载仓库以获取脚本，并先手动下载[准确历史版本 1.0.0](https://github.com/Carlosxiaoqing/workbuddy-experts/raw/e059b2d9ddac40aa80e552346b57caa7b0f29558/skills/subtitle-handoff-preflight/subtitle-handoff-preflight-1.0.0.zip)。评测脚本不自行联网。
2. 在仓库根目录执行以下命令（替换旧 ZIP 路径）。当前版本用 `--require-gate`，不通过时退出码为 1。旧版故意不加，它应该打印 `gate: false`、无效 0/12，用来校准而非要求旧版达到新门槛。

```sh
python3 -I -B tools/qa/subtitle-handoff-preflight/layout-benchmark/compare.py /path/to/subtitle-handoff-preflight-1.0.0.zip --expected-sha256 20a01365795487c79d14e8922ef9bdf86bfb5db7d665ff37756c1ed39a86c049
python3 -I -B tools/qa/subtitle-handoff-preflight/layout-benchmark/compare.py skills/subtitle-handoff-preflight/subtitle-handoff-preflight-1.1.0.zip --expected-sha256 157830ebee669d325af7c7f56aaf7f14a1543ba0a0132e1a60250f8cf7d5a1ce --require-gate
python3 -I -B tools/qa/subtitle-handoff-preflight/verify_preflight.py
```

未测试 WorkBuddy 桌面、macOS/Windows、视频平台或播放器的布局。自定义扩展、line/position/region、滚动、排版不在新门槛内；不上传、不提审。
