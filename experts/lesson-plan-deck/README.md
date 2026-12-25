# 教案转课件PPT · 1.0.0

[下载 lesson-plan-deck-1.0.0.zip](lesson-plan-deck-1.0.0.zip) · [教案转课件.pptx](../../tools/qa/lesson-plan-deck/教案转课件.pptx)

## 解决什么

可编辑 PPTX，含目标、提问、讲解、练习、逐题讲评、离堂任务及建议时间。

## 适用／不适用

指定教案文本、年级、总课时、例题及答案。专家整理为经教师确认的 JSON。适用于一节课的 1–6 个讲解环节和 1–6 道练习。备注含答案，发给学生前请先检查。复杂公式与动画需另行制作。

## 导入与启用

从 WorkBuddy 对应入口添加并启用。若没有本地导入入口，在可信的本地目录解压，进入 `lesson-plan-deck/`，准备 Python 3.10+、python-pptx 1.0.2。运行 `python -IB skills/lesson-core/scripts/lesson.py --demo --out 示例.pptx`，输出路径必须未被占用。操作说明见包内 `skills/lesson-core/SKILL.md`。

## 直接复制的合成示例

> 用内置的四年级数学教案做一份40分钟课件，练习和答案分开。

四年级分数示例共 9 页，备注时间合计 40 分钟。第 4 页两条分数带涂色等长。第 5、7 页出题，第 6、8 页讲评。讲者备注含答案。

## 本地验收

[回归及手动核对](../../tools/qa/lesson-plan-deck/README.md)共 8 项。核对练习与讲评页码、建议时间和讲者备注。拒绝缺答案、课时不足和无效分数。

## 验证范围

本地自测通过；WorkBuddy 桌面未测；未提审/未发布。本地脚本只处理指定材料，另存副本。已用 LibreOffice 渲染合成样稿，字体回退可能影响版式。未验证真实客户文件或 Windows Office。

## 上架资料

[说明、图标和示例](../../tools/listing/lesson-plan-deck.md) · [版本状态](../../index.json)
