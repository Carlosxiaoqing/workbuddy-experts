# 批量改名预检 · 1.0.0

**Skill · [下载同目录 ZIP：rename-plan-preflight-1.0.0.zip](rename-plan-preflight-1.0.0.zip)**

**解决什么：** 批量改名前核对目标占用、同名、循环、大小写或 Unicode 冲突与扩展名变化，生成对照报告但不执行改名。

**适用／不适用：** 适合在一个目录内审查已有改名计划；不适合递归整理、读文件正文，或实际移动和改名。

## 导入与启用

1. 下载上面这个 **Skill ZIP**，不用解压。打开 WorkBuddy 的「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择 ZIP。
2. 在「已安装」确认「批量改名预检」已启用，再新建空白任务、显式选中该技能，粘贴下面的示例。[官方技能上传与启用说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)。

## 直接复制的合成示例

**需要准备：** 待检查的一个本地目录，以及二列 UTF-8 CSV（`原名,新名` 或 `from,to`）；演示用内置测试目录。

```text
使用「批量改名预检」的内置模拟清单和文件，实际生成本地 HTML。指出交换、重名和可行候选，只预检，不执行改名。
```

**预期结果：** 7 行：1 个候选、5 个需复核、1 个无变化；A.txt 与 B.txt 的交换和 D/E 目标名仅大小写不同均被标出。原文件名不变。

## 本地验收

进入**本仓库根目录**（应看见 `index.json` 与 `tools/`），使用本机 Python **3.9+**，无需安装第三方库。Windows 可把 `python3` 换成 `py -3`。只有单个下载的 ZIP 时，先[下载完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)或克隆，再运行：

```bash
python3 -I -B tools/qa/rename-plan-preflight/verify_preflight.py
```

应看到 `Ran 32 tests` 与 `OK`。脚本解压仓库中对应的实际 ZIP 到临时目录，用合成数据调用。见[自测脚本](../../tools/qa/rename-plan-preflight/verify_preflight.py) / [完整验收指南](../../tools/qa/rename-plan-preflight/README.md) / [模拟改名清单](../../tools/qa/rename-plan-preflight/demo.csv)。

## 验证范围

原交付记录：macOS Python 3.9.6 和 3.11.9 分别通过 32 项合成自测。**未实测 WorkBuddy 桌面导入与召唤**；本次核对相邻说明、测试入口、链接与原 ZIP 指纹，不代表市场审核或发布。

## 上架资料

[该版本上架资料与原始分类](../../tools/listing/rename-plan-preflight.md)。目录已收录，不等同市场审核或发布。
