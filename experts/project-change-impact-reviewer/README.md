# 会议录音转纪要和待办 · 1.2.1

[下载 project-change-impact-reviewer-1.2.1.zip](project-change-impact-reviewer-1.2.1.zip) · [合成样例](../../tools/qa/project-change-impact-reviewer/会议待办.xlsx)

## 解决什么

会议录音转文字，生成带时间戳的会议纪要和Excel待办清单。可导入字幕，回听原话核对分工和期限。

## 适用／不适用

可从本地录音、视频音轨、SRT 或 VTT 字幕整理会议，已有文字纪要和聊天记录可直接使用。按议题整理决定、讨论、待办草稿和需澄清事项。带时码的材料可在纪要页选回原音频听原话，另存 Excel 跟进表。原有项目延期影响分析保留。

不启动录音、不辨认说话人、不代发催办。转写可能听错人名或否定词，需回听后再确认责任人和截止日期。纪要页包含完整转写，分享前应核对权限。

## 导入与启用

在 WorkBuddy 中核对名称和版本。如需本地验收，将 ZIP 解压到新目录，进入 `project-change-impact-reviewer/`，按包内说明运行。字幕配合 HTML 输出只需 Python 3.10+。Excel 需要 openpyxl 3.1.5。音频转写另需本地 ffmpeg、whisper-cli 和事先准备的 whisper.cpp 多语种模型。包内不带模型。进入 `skills/meeting-action-proof/` 后可用 `python3 -IB scripts/recording.py deliver --demo --output-dir 例会演示` 试用，缺少 openpyxl 时加 `--html-only`。

## 直接复制的合成示例

> 用内置会议字幕生成纪要和待办表，区分已决定、需确认和没有明确负责人的事项。

字幕示例有 5 段原话，分成 1 个决定、2 项行动草稿、1 个待确认问题、1 段讨论。另有文字纪要和依赖关系示例。

## 本地验收

共通过 66 项检查，包括原项目依赖 36 项、文字待办 7 项、新增转写与交付 23 项。另用普通话合成录音验证了本地转写和人名待核。详见[测试步骤与预期结果](../../tools/qa/project-change-impact-reviewer/README.md)。

## 验证范围

2026-12-26 企业账号免费提交审核，当前版本审核中，尚未公开。此前记录的公开版为 1.1.0。平台 ID 为 `oe_d6988acc493da585`。

WorkBuddy 客户端运行解包脚本，合成演示通过。原生导入与召唤未验证。合成字幕生成 5 组回听时码和 2 条行动草稿，条件性安排未列入确定待办。 [提交记录](../../tools/maintenance/review-20261226.md) · [实测验收](../../tools/candidates/workbuddy/试用验收.md)

合成样例不代表真实材料的识别准确率。

## 上架资料

[简介、示例和图标](../../tools/listing/project-change-impact-reviewer.md) · [版本状态](../../index.json)
