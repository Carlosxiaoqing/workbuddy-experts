# 同一冻结合成输入：审核反馈修复基准

不含平台私有附件、真实业务文档或真实审核对话，不能等同复跑平台审核。固定 [fixture.json](fixture.json) 含 5 条链接、3 个小节、明确本地标题、错误标题、非 Markdown 锚点及外部链接，入口源 UTF-8 BOM + CRLF。对照 [GitHub 标题规则](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#section-links)。

相同输入、从最终 ZIP 解包执行。Linux Python 3.12.16 / 3.13.5；每次建立不含第三方库的隔离虚拟环境；对旧版另设安装了精确依赖的对照环境（仅复制新版附带且与官方 SHA256 一致的 MIT wheel 到临时环境，不联网）。

| 指标 | 旧版 1.0.1 空环境 | 旧版有精确依赖 | 新版 1.1.0 空环境 |
|---|---:|---:|---:|
| 五个链接均输出条目 | 0/5 | 5/5 | 5/5 |
| 5 项锚点状态与预期一致（2 存在、1 缺失、2 未核） | 0/5 | 0/5 | 5/5 |
| 小节覆盖状态 | 0/3 | 0/3 | 3/3 |
| 实际授权写回 | 不支持 | 不支持 | 5 条注释 |
| 默认无源文件写入 | 保持 | 保持 | 保持 |

小节状态：快速开始＝已核、进阶＝部分检查、收尾＝未核。写回后移除插入的 5 条审计注释及分隔行，原文件字节与原样完全相等；未改其余两个输入。已核可能包含确认的错误，不等于通过。本例老版空环境会生成未核报告（0 条目）；真实平台评测曾未产出报告，但未提供其运行材料，本例不伪称完全复现评测。

脚本：[run_benchmark.py](run_benchmark.py)；原始结果：[Python 3.12](result-py312.json) / [Python 3.13](result-py313.json)。两个环境的 [入口回归](../verify_links.py) 各 63/63（既有 47 + 新增 16）。其中包括标题复杂场景、缺依赖、UTF-8/BOM/CRLF、写回范围与链接/目标不变。不证明 WorkBuddy 桌面或实际渲染通过。

从当前仓库根执行（先从 [历史版本](https://github.com/Carlosxiaoqing/workbuddy-experts/blob/e1e8940e04dced743f06659520215b7b833bac32/experts/markdown-link-handoff/markdown-link-handoff-1.0.1.zip) 下载旧 ZIP）：

```sh
python3 -I -B tools/qa/markdown-link-handoff/review-benchmark/run_benchmark.py --old /path/to/markdown-link-handoff-1.0.1.zip --new experts/markdown-link-handoff/markdown-link-handoff-1.1.0.zip
python3 -I -B tools/qa/markdown-link-handoff/verify_links.py
```

新 ZIP SHA256: `4d58d958a05af4caef161201fdeabd17a9976a7cf17cdfd1ae0bccfc3157cac1`。脚本 gate 必须为 true 才符合前述固定验收。无网页访问、无自动安装、无提交行为。
