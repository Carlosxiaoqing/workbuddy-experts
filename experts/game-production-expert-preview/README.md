# 小游戏制作专家 · 3.1.0

**Expert · [下载同目录 ZIP：game-production-expert-preview-3.1.0.zip](game-production-expert-preview-3.1.0.zip)**

**解决什么**　从一句创意到可玩的原创小游戏，先验证一局的乐趣与规则，再完善画面、交互、内容和测试。支持新建、继续修改、纯策划和试玩评估。

**适用／不适用**　适合本地 H5 小游戏、玩法原型、基于现有项目的迭代。微信小游戏、复杂物理、3D 与联机需另行核对目标运行时和服务。包内提供选型指引，没有验证这些平台的完整发布链路。

## 导入与启用

在 WorkBuddy 的「专家·技能·连接器 → 专家 → 我的专家」里，如果版本提供本地专家导入功能，选择上面的完整 ZIP。保留专家与技能相对路径，不要在独立技能上传入口导入整个专家。选择「小游戏制作专家」，用新目录测试。若客户端没有本地专家入口，保留 ZIP，使用下方本地验收方法。可参考 [专家中心说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Expert-Center) 和 [专家包规范](https://open.workbuddy.cn/docs/expert)。

## 直接复制的合成示例

在空白可写工作区使用以下任务，无需真实账号资料。

> 做一个原创竖屏三消游戏「雨后茶园」。手指滑动交换相邻茶叶，12 步收集 48 枚，连续消除两次获得一次调整列重力的机会。先做一局。远景是雨后的山谷与雾，中景是半掩的小茶亭，茶枝从画面两侧伸进来，棋盘留白。不要用现成壁纸或换色套模板。按可用工具选择原创插画或矢量分层，不付费、不发布、不改旧项目。给我可玩的入口，核验无效交换、连锁、重排、最后一步、技能和重开，展示背景与实际游玩截图，未测项单列。

预期结果为与主题一致的可玩工程、核心规则和测试证据。列重力属于本次创意扩展，须由专家新增。工具不足时应说明缺少的能力与未测项。

## 3.1.0 变化

本次升级的重点是场景美术与实际游玩画面。美术工作覆盖诊断、构图取舍、素材制作、运行时分层、镜头与反馈、实际画面回归、独立 100 分评测。入口见包内 references/design/art-direction.md。新作应按用户题材重新设计。

| 试玩目录 | 画面设计 | 实际操作 |
|---|---|---|
| demo | 果冻跳跳，云岛花园、月夜缆车、海底遗迹和无尽模式雪境 | 左右拖动，辨别移动栈桥、碎砖与假平台 |
| match3 | 花园密语，玻璃花房与绿绒托盘 | 交换相邻花朵，观察下落连锁 |
| push | 月港货栈，灯塔、木甲板与罗盘 | 滑动或按方向键将双箱归位 |
| tower | 暮光哨塔，秋林关隘与朱楼 | 在塔基建造、升级，点击出击 |
| survive | 流萤守夜，月下树林与守夜鸮 | 拖动走位，击破敌人后选择强化 |
| merge | 果实星球，海岸果园与藤编篮筐 | 点按投放，同级果实合成橙子 |

包内使用图像生成工具制作了九幅场景、四种地表与七份透明图集，均为本地资源。清单含来源、尺寸、帧表与指纹。交付前核对授权与发布要求。保留以下基础能力。


- 分层资料库包含 19 张玩法卡，检索结果指向规则、机制和可用样例。核心玩法先做一个完整短局，采用适合玩法的验收条件。
- 画面设计要求构图、主题地标、远中近层次、光色和交互留白。交付前检查实际局、灰度、纯背景和信息遮挡。
- GameKit 采用固定物理步长、按项目隔离的存档、交互取消与暂停恢复机制。旧版迁移前请备份，具体条件见包内 references/engineering.md。
- 果冻跳跳的 18 关带有难度和训练目标、保底落点与奖励路线。另有三消、双箱谜题、塔防、生存射击及圆盘合成五个独立短局，以及测例、敏感性分析和评分表。

## 本地验收

从仓库根目录执行。建议 Python 3.10+ 和 Node.js 22.12+。素材检查需要 Pillow。浏览器测试需要 Playwright 或 playwright-core 和 Chromium（可设置 CHROMIUM_PATH）。解压目录与 QA 输出目录请选择未使用的路径。执行代码前请核对来源和 ZIP 指纹。

```sh
python3 -I -B tools/verify_asset_readmes.py
python3 -m zipfile -e experts/game-production-expert-preview/game-production-expert-preview-3.1.0.zip ../game-qa-310
cd ../game-qa-310/game-production-expert-preview/skills/game-production-expert
python3 -I -B scripts/audit.py package
python3 -I -B scripts/audit.py assets assets/art/manifest.json
python3 -I -B tests/art-audit.py
python3 -I -B scripts/find_references.py "三消 死局 重排"
node tests/run.mjs ../../../game-results-310
```

打开结果目录内 demo、match3、push、tower、survive、merge 各自的 index.html 试玩。art-review 目录中每款有首页、开局、局中、灰度、窄屏与结算六张运行截图。states.json 记录截取状态。summary.json 是脚本退出状态，shots、scenes 与 flow 记录浏览器测试和截图。逻辑检查不替代真人体验。横屏 Phaser 的依赖、生产构建和测试独立执行，详见包内 assets/phaser-landscape/README.md。

## 验证范围

在 Linux 上对本版 ZIP 解压后的工程运行本地检查。素材清单检查和 3 项美术评测工具测试通过。13 项规则测试、46 次固定步频模拟、9 组浏览器工程与视口组合、7 项首页至游玩流程断言、Phaser 生产构建和 2 条端到端测试通过。美术回归使用受控时钟与脚本操作游戏规则，分辨率模拟不能替代真机。测试 Bot 掌握关卡信息，模拟结果不能作为真人难度或乐趣结论。未在 WorkBuddy 客户端实际导入或对话生成，未做微信渠道、手机真机、真人盲测或平台审核。100 分为评测满分，缺证据不出总分。

## 上架资料

行业编号 `03-GameSpatial`。专家名称、描述、快捷提示与头像路径在 ZIP 内 .codebuddy-plugin/plugin.json。仓库尚未单独归档 3.1.0 上架卡。索引见 [index.json](../../index.json)，另有 [通用上架资料规范](../../tools/listing/README.md)。未提审、未发布。
