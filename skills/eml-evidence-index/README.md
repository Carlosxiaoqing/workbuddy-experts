# 本地 EML 邮件清点 · 1.0.1

**Skill · [下载同目录 ZIP：eml-evidence-index-1.0.1.zip](eml-evidence-index-1.0.1.zip)** · [查看合成报告](../../tools/qa/eml-evidence-index/expected/inventory.md)

**解决什么：** 把明确指定的导出邮件按 E001 等编号清点，保留原件 SHA-256、字节重复、回复线索和附件结构问题，方便回查。默认不输出姓名/邮箱原文、主题、邮件正文、附件名或路径。

**适用／不适用：** 适合归档、交接、审查邮件材料齐不齐的第一步；不是邮箱连接器，不收发邮件、不提取附件正文、不判断真伪或法律效力，不替代病毒扫描。

## 导入与启用

1. 下载上方 ZIP。WorkBuddy「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」选择 ZIP；在「已安装」确认已启用，打开空白任务。[官方桌面路径](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) / [官方 Skill 规范](https://open.workbuddy.cn/docs/skill)。
2. 运行需要 Python 3.10+，无需 pip。为保护敏感邮件，不要把真实 EML 上传为云端聊天附件；可独立在本机运行脚本。工作区和宿主模型的数据处理策略另核。

## 直接复制的合成示例

**需要准备：** 演示不需邮件。实际输入只给明确选择的 1–40 个已导出的普通 `.eml`，编号按所列顺序。不要给邮箱密码、账户授权或公开链接。

```text
使用「本地 EML 邮件清点」跑一次内置合成演示。输出到一个全新的本地测试目录，给我 inventory.md 和 inventory.json。不要联网，不要连接邮箱，不要显示邮件正文、主题或原始地址。
```

**预期结果：** 5 个输入，已清点 2、需复核 2、字节重复 1。E002 有指向 E001 的回复线索；E003 有多层转发和一个编码、名称或类型需核的附件，E004 的 MIME 结束标记缺失；E005 与 E001 字节相同。报告不输出正文、消息 ID、原始附件名、链接、路径、原件主题或地址。声称日期默认也不输出。

## 本地验收

进入**完整仓库根目录**（应看到 `index.json` 和 `tools/`）；只下载了 ZIP 可先[下载整仓](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)。用 Python 3.10+（Windows 可用 `py -3`），无需 pip：

```sh
python3 -I -B tools/qa/eml-evidence-index/verify_inventory.py
```

看 [验收步骤与样例](../../tools/qa/eml-evidence-index/README.md)、[验收脚本](../../tools/qa/eml-evidence-index/verify_inventory.py)、[预期 JSON](../../tools/qa/eml-evidence-index/expected/inventory.json)、[权限说明](../../tools/qa/eml-evidence-index/privacy.md)。不应发现任何邮件附件被写出。

## 验证范围

最终 ZIP 实际解包入口通过 36 项 Linux Python 合成测试，包括 GBK/UTF-8 邮件头、多层 MIME、转发、残缺附件结构、回复冲突、大小限制及隐私输出。**未实测 WorkBuddy 桌面、未读取真实邮箱或邮件，未提审、未发布。** 解析检查不能视为邮件已脱敏、附件安全或可外发。

## 上架资料

[名称、描述、触发、权限、适用场景和原创展示图](../../tools/listing/eml-evidence-index.md)；市场表单、正式审核或上架不在本次范围。

## 1.0.1 修复：不要把错误的邮件头算成确定日期

例如星期一与 2026-12-01（星期二）不符，或时区写成 `+0060`：即使明确要求显示 UTC 日期，也只报「需复核」，日期留空。跨午夜时依照邮件头的当地日期核对星期，不依照换算后的 UTC 日期。忽略注释中的数字；未知时区沿用旧版保守处理。本工具不推测送达时间。

从仓库根目录复跑：[固定对照与旧版结果](../../tools/qa/eml-evidence-index/date-benchmark/README.md)。

```sh
python3 -I -B tools/qa/eml-evidence-index/date-benchmark/run.py skills/eml-evidence-index/eml-evidence-index-1.0.1.zip
```
