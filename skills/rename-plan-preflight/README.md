# 文件查重、改名与分类整理 · 1.1.0

## 解决什么

先预览文件查重和改名结果，再按类型整理到新目录。保留全部原件和重复副本，可按对照表恢复原名。

## 适用／不适用

同一目录中用户点名的 1–512 个普通文件，合计最多 2 GiB，可指定编号前缀。读取选定内容做精确查重，不递归，不跟随链接，不删除重复文件或修改原件。仅复制文件内容，不保留原有时间、扩展属性及硬链接关系。

## 导入与启用

在 WorkBuddy 技能管理中导入 [Skill 包](rename-plan-preflight-1.1.0.zip)，启用后先运行合成示例。Python 3.11，仅使用标准库。

## 直接复制的合成示例

> 演示四个文件怎么查重、改名和分类，给我看对照表。

4 个样例，1 组同内容副本。对照 HTML、plan.json 和 files 中的 4 个副本，恢复后原名及字节一致。

## 本地验收

解压后进入 rename-plan-preflight 目录，使用新的输出路径。替换示例中的目录为本机路径。

```bash
python -IB scripts/organize.py --demo --out "/已有目录/整理示例"
```

## 验证范围

本地自测通过；WorkBuddy 桌面未测；审核中。见 [样例文件和 47 项测试说明](../../tools/qa/rename-plan-preflight/README.md)。

## 上架资料

[介绍、输入和输出](../../tools/listing/rename-plan-preflight.md)
