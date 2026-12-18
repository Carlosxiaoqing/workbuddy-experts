# 字幕交付预检 · 1.0.0

**Skill · [下载同目录 ZIP：subtitle-handoff-preflight-1.0.0.zip](subtitle-handoff-preflight-1.0.0.zip)** · [双轨合成预览](../../tools/qa/subtitle-handoff-preflight/expected/pair/report.md) · [异常示例报告](../../tools/qa/subtitle-handoff-preflight/expected/issues/report.md)

**解决什么：** 交字幕文件前先检查 SRT/WebVTT 时间码和读速。定位重叠、已知片长外的字幕、字幕太挤等；两个语言版本确实逐条对应时，还能看整体晚了多少，或仅部分条目偏移。

**适用／不适用：** 适合短视频、课程、讲座及本地化交接。只比较字幕文件，不自动生成/翻译字幕，不开视频、不验声画同步、不修原件、不代上传，不是播放/无障碍验收。

## 导入与启用

1. WorkBuddy「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」选择上方 **Skill ZIP**，在「已安装」中启用再开空白任务。见 [官方 Skill 导入入口](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) / [开放平台包结构](https://open.workbuddy.cn/docs/skill)。
2. 需要 Python 3.10+ 标准库。合成测试不涉及真实视频或账号。实际只点名本地 UTF-8 字幕文件，不上传涉密字幕，不授权连接器。

## 直接复制的合成示例

**需要准备：** 无。内置 [待交付 SRT](../../tools/qa/subtitle-handoff-preflight/samples/demo-localized.srt)、[参考 WebVTT](../../tools/qa/subtitle-handoff-preflight/samples/demo-source.vtt)，已确认两轨同切分。

```text
用「字幕交付预检」跑内置合成演示，生成 report.md 和 report.json 到全新的本地目录。找出待交付轨偏移多少，不改任何文件、不上传。
```

**预期结果：** 每轨 3 条，单轨未发现时间问题，但总览需复核：待交付轨 3 条的起止都比参考晚 **380 ms**，超 ±100 ms 容差。只提示先核验是否整体偏移，不自动平移。另一份 [异常例](../../tools/qa/subtitle-handoff-preflight/samples/demo-with-issues.srt) 按 8000 ms 片长测，会定位第 1 条读速/行宽、第 2 条重叠、第 3 条反向时码、第 4 条越界。

## 本地验收

在**完整仓库根目录**（有 `index.json`）用 Python 3.10+（Windows 可以 `py -3`），没有第三方依赖。如果只下了 ZIP，可先 [下载整仓](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)。

```sh
python3 -I -B tools/qa/subtitle-handoff-preflight/verify_preflight.py
```

见 [命令示例、桌面验收](../../tools/qa/subtitle-handoff-preflight/README.md)、[测试脚本](../../tools/qa/subtitle-handoff-preflight/verify_preflight.py) 和 [规则边界](../../tools/qa/subtitle-handoff-preflight/scope.md)。正常运行只向新目录写两份报告，不修改字幕。

## 验证范围

Linux Python 3.12.16 上，最终 ZIP 解包实际入口 40 个合成测试通过（格式、编码、边界、时长、分段不匹配、双轨偏移、敏感内容不输出）。**未实测 WorkBuddy 桌面、剪辑器或视频平台；未登录、未提审、未上架。** 只有本地脚本不联网，不能替宿主或模型保证数据留存方式。

## 上架资料

[中英文名、描述、适用人群、类目、权限和原创图标](../../tools/listing/subtitle-handoff-preflight.md)。未验证正式后台。
