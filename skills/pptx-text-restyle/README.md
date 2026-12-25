# PPT美化与改稿 · 1.0.0

[下载 pptx-text-restyle-1.0.0.zip](pptx-text-restyle-1.0.0.zip) · [美化前.pptx](../../tools/qa/pptx-text-restyle/美化前.pptx) · [美化后.pptx](../../tools/qa/pptx-text-restyle/美化后.pptx)

## 解决什么

新的可编辑 PPTX 和改动页、跳过页、改句数摘要。

## 适用／不适用

本地 PPTX，选填页码、配色与逐段确认的改稿清单。仅处理标题加短段落的简单文字页，统一字号、颜色和版式。含图片、图表或动画的页面整页保留。不会清除隐藏信息。

## 导入与启用

从 WorkBuddy 对应入口添加并启用。若没有本地导入入口，在可信的本地目录解压，进入 `pptx-text-restyle/`，准备 Python 3.10+、python-pptx 1.0.2。运行 `python -IB scripts/restyle.py --demo --out 示例.pptx`，输出路径必须未被占用。操作说明见包内 `SKILL.md`。

## 直接复制的合成示例

> 用内置样稿演示旧PPT美化，保留数字和讲者备注。

两页活动复盘改为深绿色，新增会员 320 人，首周复购仍为 64 人、20%。用 --pages 2 检查仅第 2 页 XML 改动，备注及原文件不变。

## 本地验收

[回归及手动核对](../../tools/qa/pptx-text-restyle/README.md)共 11 项。逐项比对未选页和备注字节。验证占位符、指定段落、稠密文字、隐藏页、链接和表格。

## 验证范围

本地自测通过；WorkBuddy 桌面未测；未提审/未发布。本地脚本只处理指定材料，另存副本。已用 LibreOffice 渲染合成样稿，字体回退可能影响版式。未验证真实客户文件或 Windows Office。

## 上架资料

[说明、图标和示例](../../tools/listing/pptx-text-restyle.md) · [版本状态](../../index.json)
