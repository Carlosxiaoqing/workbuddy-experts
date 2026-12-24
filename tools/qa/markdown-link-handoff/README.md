# Markdown链接核对 · 1.1.0 验收

[固定同一输入前后基准](review-benchmark/README.md)、[实际入口回归脚本](verify_links.py)、[范围](scope.md)、[合成报告 Markdown](expected/report.md) / [JSON](expected/report.json)。

## 直接从最终 ZIP 运行
将 Expert ZIP 解压，进入 markdown-link-handoff/skills/markdown-link-core，Python 3.10+ 即可。内置 wheel 完整 MIT 原件、许可证和官方 SHA256 对照在包内 references/VENDORED.md；无需 pip。若发行包损坏，脚本尝试本机相同版本；仍缺依赖只报告未核，可做有证据的人工部分核查，不能伪称解析完成。

```sh
python3 -I -B scripts/check_links.py --demo --output-dir "/本地已有父目录/新报告"
python3 -I -B scripts/check_links.py --root "/明确交付根" --md "docs/entry.md" --show-section-titles --output-dir "/根外父目录/新报告"
```

只有明确授权写回该源时加 --write-back docs/entry.md。报告结果字段 writeback 应为 written，未达到则保持原文件或指出失败；不是改链接或自动修正文档。小节标题仅明确请求时输出；默认报告只给编号、行块和类型/状态。

## 双环境验收
完整仓库根目录：python3 -I -B tools/qa/markdown-link-handoff/verify_links.py 。实际最终 ZIP 含解析器，回归预期 63 tests / OK，在 Linux 3.12.16 / 3.13.5 通过。内置演示仍保留路径回归，另有 Unicode、多标题、重复、跨文件、小节覆盖与实际写回、原字节完整性和隔离缺依赖测试。未测试 WorkBuddy 桌面和平台真实审核。新 ZIP 尚未提审或上架。
