# 方案汇报 PPT 制作专家 · 1.0.0

**Expert · [下载同目录 ZIP：decision-brief-deck-1.0.0.zip](decision-brief-deck-1.0.0.zip)** · [看 7 页合成 PDF](../../tools/qa/decision-brief-deck/preview/brief.pdf) · [下载可编辑样例 PPTX](../../tools/qa/decision-brief-deck/preview/brief.pptx)

**解决什么：** 把决策请求、已确认事实、可比指标与后续行动整理成可编辑的评审 PPT；图表可修改，事实和图表数值可追到来源，缺数注明待确认。

**适用／不适用：** 适合方案评审、试点扩围、阶段复盘；不做万能 PPT 美化、动画、自动 OCR 或真实性审查，不修改已有 PPT。若已有 PPT、只想排查隐藏页、备注和外链，用 [PPT 发出前检查](../../skills/pptx-handoff-check/README.md)。

## 导入与启用

1. 下载上方**专家 ZIP**，打开 WorkBuddy「专家·技能·连接器 → 专家 → 我的专家」。仅当你的版本提供本地专家导入/安装入口时选择 ZIP；不要放进「添加技能」，也不要用提审代替导入。入口不可见时，走下方本地验收。参见 [WorkBuddy 专家中心](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Expert-Center) 与 [专家包规范](https://open.workbuddy.cn/docs/expert)。
2. 在空白工作区新建任务，从专家入口召唤「方案汇报 PPT 制作专家」。运行环境需要已有 Python 3.10+ 与 `python-pptx==1.0.2`，专家不会自动安装。中文推荐 `Noto Sans CJK SC`，仍要在目标 PowerPoint/WPS 逐页复看。
3. 真正制作时提供听众、评审范围、要决定的一件事、确认事实和出处、同口径指标（单位和时间窗口）、未确认事项及拟议行动。可用对话粘贴，不用先手写 JSON。专家从明确指定的材料拟出结构与数据，确认后生成；脚本读取已确认 JSON，也可另接一张指标 CSV。读不了的文件请提供必要片段，不主动扫描工作区或跟链接。

## 直接复制的合成示例

**需要准备：** 无。包内用 [合成简报 JSON](../../tools/qa/decision-brief-deck/samples/demo-brief.json)。

```text
召唤「方案汇报 PPT 制作专家」。用内置合成样例生成评审 PPT，保留可编辑图表，把缺数据的西区队列标为待确认。
只用合成材料，输出 brief.pptx 和 qa.json 到新的本地任务目录，不上传或发送。
```

**预期结果：** 7 页 `brief.pptx`。第 4 页的原生条形图只有试点 **22 分钟**、对照 **36 分钟**，可以「编辑数据」；西区没有图柱，不会补零，在第 5 页列为待确认。第 7 页是来源索引，`qa.json` 为 `needs_confirmation`、原生图表数 1。默认不生成 PDF。来源写入 PPT 备注、图表有嵌入工作簿；外发前请人工复核。

## 本地验收

在**仓库根目录**（有 `index.json` 和 `tools/`）运行。只有包时，先 [下载完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)。准备 Python 3.10+，在独立虚拟环境内手动安装 [固定依赖](../../tools/qa/decision-brief-deck/requirements.txt)，如 `python3 -m pip install -r tools/qa/decision-brief-deck/requirements.txt`；该安装可能需网络，生成脚本不安装或联网。Windows 可用已有依赖的 `py -3` 或虚拟环境的 `python`。

```sh
python3 -I -B tools/qa/decision-brief-deck/verify_deck.py
```

默认 34 个试项、`OK (skipped=1)`，PDF 项只在设定本机 LibreOffice 时跑。见 [完整验收步骤](../../tools/qa/decision-brief-deck/README.md)、[测试脚本](../../tools/qa/decision-brief-deck/verify_deck.py)、[合成检查报告](../../tools/qa/decision-brief-deck/preview/qa.json)。

## 验证范围

最终 ZIP 在 Linux Python 3.12.16 通过 34 项（含 LibreOffice 转 PDF）；合成输出渲染 7 页并逐页目视检查。核对真实入口、可编辑原生文本和图表、嵌入数据、来源、双输入、缺值/零/负值、异常和边界、权限与不覆盖。自动版式检查包含保守的文字宽度、边界与对比度规则，不能替代目标设备目视确认。**WorkBuddy 桌面未实测，PowerPoint/WPS 未实测；未提审、未发布。** 脚本本地运行，不替宿主模型保证离线与数据留存。

## 上架资料

[名称、描述、角色、行业、类目、权限、头像与演示](../../tools/listing/decision-brief-deck.md)。包内专家行业分类已配置，后台服务类目未经核验。
