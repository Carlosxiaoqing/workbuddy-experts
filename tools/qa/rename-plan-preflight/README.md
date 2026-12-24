# 批量改名预检 v1.0.1 · 验收

**本地自测通过；WorkBuddy 桌面端待用户验收；未提审、未发布。**

- [下载 ZIP](../../../skills/rename-plan-preflight/rename-plan-preflight-1.0.1.zip)
- [自动验收脚本](verify_preflight.py) / [模拟清单](demo.csv)（测试文件已放在 ZIP 内 `templates/`）

## A. WorkBuddy 桌面端验收

1. 在空白工作区内使用本机 Python 3.9+。在 WorkBuddy 打开 **专家·技能·连接器 → 技能 → 添加技能 → 上传技能**。选上面的 ZIP，在“已安装”确认“批量改名预检”已启用。
2. 新建任务，显式选中技能，再发：
   > 用「批量改名预检」的内置模拟清单和测试文件跑一次，生成本地 HTML。只预检，不改名，不联网。
3. 打开报告：**1 条可行候选、5 条需复核、1 条无变化**。A.txt 和 B.txt 互换均应标为循环占用；D.txt、E.txt 的新名仅大小写不同，应同时标记冲突；G.txt → 归档 G.txt 应标为候选。**任何原文件名都不得改变**。
4. 新建第二个任务，不提供目录或清单，发“帮我把这些文件批量改名”。预期先询问缺失资料，不扫描别处、不产生虚假的预检结果，也不执行改名。

若失败，只回报系统、WorkBuddy 版本、失败步骤与错误文字，不发真实文件名清单。

## B. 本地复测（可选）

在仓库根目录运行：

```sh
python3 -I -B tools/qa/rename-plan-preflight/verify_preflight.py
```

Windows 可把 `python3` 换成 `py -3`。脚本验证归档指纹，在隔离临时目录检验 ZIP 内入口。预期 `Ran 36 tests` 与 `OK`。本版 Linux Python 3.12/3.13 各通过。新增层级对照、8 个样例齐全、直接执行 SKILL.md 中的 HTML 示例、版本/路径一致性测试。旧版的目录层级错误已在 ZIP 清单复现；这些本地测试不替代真实上传解析。报告外置、源目录不变、路径穿越、链接、保留名、大小写/Unicode 冲突和循环等都已覆盖。

需求参考：[WorkBuddy 官方文件整理实践](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Practice-Cases/Practice-One)。格式依照[官方技能结构](https://open.workbuddy.cn/docs/skill)。
