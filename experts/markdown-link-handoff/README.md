# Markdown链接核对 · 1.1.0

**Expert · [同级 ZIP](markdown-link-handoff-1.1.0.zip)** · [合成报告](../../tools/qa/markdown-link-handoff/expected/report.md) · [相同样本前后基准](../../tools/qa/markdown-link-handoff/review-benchmark/README.md)

## 解决什么
**适用／不适用：** 研发交付、培训文档及仓库手册。检查交付或搬迁后的 Markdown 本地路径、图片元数据、同页和目标 Markdown 标题锚点。按小节给“已核 / 部分检查 / 未核”；已核也可能发现断链或标题缺失，不能当成通过。未验证网站、图片渲染、自定义复杂 HTML 锚点或平台实际页面。

## 导入与启用
WorkBuddy「专家·技能·连接器 → 专家 → 我的专家」中，若提供本地 Expert 导入，选择完整 ZIP 而非单独 Skill。没有该入口，可解压按 [CLI](../../tools/qa/markdown-link-handoff/README.md) 测。Python 3.10+，包内携带经 SHA256 核验的 MIT 解析器，无需安装第三方依赖或联网。

## 直接复制的合成示例

在合成或脱敏测试目录中使用以下请求（只读）：
> 检查本地 docs/entry.md 的所有链接和标题锚点，按小节列已核、部分检查和未核；保留原链接，不打开外站。生成报告。显示小节标题，其他正文和地址不要输出。

如需写回，在同一任务补充：**把核对状态注释写回 docs/entry.md 对应块后，其他文件不动。** 专家只对此具体文件使用 --write-back docs/entry.md；状态以源码中的审计 HTML 注释为准，不影响通常的渲染展示，保留所有原字节及顺序。已有审计标记不重复改，不改链接或标题、不在读到一半时写、不修改可能影响语义的块结构；不同时运行其它编辑器。默认没有写入权限。

## 本地验收
在完整仓库根目录运行：

```sh
python3 -I -B tools/qa/markdown-link-handoff/verify_links.py
```

Windows 可用 py -3。预期 63 项通过。Linux 3.12.16、3.13.5 从最终 ZIP 各 63/63；同一冻结三小节五链接基准，旧版空环境 0/5 可提取，新版 5/5；锚点事实或明确待核 5/5，小节 3/3，实际写回 5 处且原字节可还原。旧版已装依赖时也有 5 条路径记录，但无锚点及分节结论。[验收脚本、命令、边界](../../tools/qa/markdown-link-handoff/README.md)。

## 验证范围

WorkBuddy 桌面、Windows/macOS 实机、平台真实审核、各网页实际渲染均未测；新版未提审、未发布。

## 上架资料

[上架资料](../../tools/listing/markdown-link-handoff.md)
