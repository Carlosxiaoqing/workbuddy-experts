# 经营与决策汇报PPT · 1.1.0

[下载 decision-brief-deck-1.1.0.zip](decision-brief-deck-1.1.0.zip) · [门店经营复盘.pptx](../../tools/qa/decision-brief-deck/门店经营复盘.pptx)

## 解决什么

四页经营 PPTX，包含原生图表、变化排序、待查问题和备注来源。项目评审模式保留七页 PPTX 与检查报告。

## 适用／不适用

两期门店 XLSX 或 UTF-8 CSV 汇总表，或已确认的项目简报 JSON 与可选指标 CSV。经营模式适用于 1–8 家门店，每店两期各一条纯值记录。无数据时不填零，不推断下滑原因。

## 导入与启用

从 WorkBuddy 对应入口添加并启用。若没有本地导入入口，在可信的本地目录解压，进入 `decision-brief-deck/`，准备 Python 3.10+、python-pptx 1.0.2。读取 Excel 另需 openpyxl 3.1.5 与 defusedxml 0.7.1。运行 `python -IB skills/decision-brief-core/scripts/operations.py --demo --out 示例.pptx`，输出路径必须未被占用。操作说明见包内 `skills/decision-brief-core/SKILL.md`。

## 直接复制的合成示例

> 用内置门店样例做一份经营复盘PPT，标出销售下滑的门店。

模拟 4 家门店，上期合计 400,000 元，本期 448,000 元，增长 12%。第 2 页图表可编辑，第 3 页首行南站店减少 12,500 元。另跑原评审样例，西区仍待确认。另可输入“用内置评审样例生成决策PPT”，七页评审样稿与字段说明见下方验收指南。

## 本地验收

[回归及手动核对](../../tools/qa/decision-brief-deck/README.md)共 45 项。对比内嵌图表、来源行与两期合计。拒绝公式、重复和缺期。另跑 34 项项目评审回归。

## 验证范围

本地自测通过；WorkBuddy 桌面未测；未提审/未发布。本地脚本只处理指定材料，另存副本。已用 LibreOffice 渲染合成样稿，字体回退可能影响版式。未验证真实客户文件或 Windows Office。

## 上架资料

[说明、图标和示例](../../tools/listing/decision-brief-deck.md) · [版本状态](../../index.json)
