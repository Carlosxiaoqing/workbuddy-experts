# 小游戏制作专家 · 3.0.0

**Expert · [下载同目录 ZIP：game-production-expert-preview-3.0.0.zip](game-production-expert-preview-3.0.0.zip)**

**解决什么**　从一句创意到可玩的原创小游戏，先验证一局的乐趣与规则，再完善画面、交互、内容和测试。支持新建、继续修改、纯策划和试玩评估。

**适用／不适用**　适合本地 H5 小游戏、玩法原型、基于现有项目的迭代。微信小游戏、复杂物理、3D 与联机需另行核对目标运行时和服务。包内提供选型指引，没有验证这些平台的完整发布链路。

## 导入与启用

在 WorkBuddy 的「专家·技能·连接器 → 专家 → 我的专家」里，如果版本提供本地专家导入功能，选择上面的完整 ZIP。保留专家与技能相对路径，不要在独立技能上传入口导入整个专家。选择「小游戏制作专家」，用新目录测试。若客户端没有本地专家入口，保留 ZIP，使用下方本地验收方法。可参考 [专家中心说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Expert-Center) 和 [专家包规范](https://open.workbuddy.cn/docs/expert)。

## 直接复制的合成示例

在空白可写工作区使用以下任务，无需真实账号资料。

> 做一个原创竖屏三消游戏「雨后茶园」。手指滑动交换相邻茶叶，12 步收集 48 枚，连续消除两次获得一次调整列重力的机会。先做一局。远景是雨后的山谷与雾，中景是半掩的小茶亭，茶枝从画面两侧伸进来，棋盘留白。不要用现成壁纸或换色套模板。只用本地程序绘制，不付费、不发布、不改旧项目。给我可玩的入口，核验无效交换、连锁、重排、最后一步、技能和重开，展示背景与实际游玩截图，未测项单列。

预期结果为与主题一致的可玩工程、核心规则和测试证据。列重力属于本次创意扩展，须由专家新增。工具不足时应说明缺少的能力与未测项。

## 3.0.0 变化

- 分层资料库包含 19 张玩法卡，检索结果指向规则、机制和可用样例。核心玩法先做一个完整短局，采用适合玩法的验收条件。
- 画面设计要求构图、主题地标、远中近层次、光色和交互留白。交付前检查实际局、灰度、纯背景和信息遮挡。
- GameKit 采用固定物理步长、按项目隔离的存档、交互取消与暂停恢复机制。旧版迁移前请备份，具体条件见包内 references/engineering.md。
- 果冻跳跳的 18 关带有难度和训练目标、保底落点与奖励路线。增加三消、双箱谜题、塔防、生存射击及圆盘合成五个独立短局，以及测例、敏感性分析和评分表。

## 本地验收

从仓库根目录执行。建议 Python 3.10+ 和 Node.js 22.12+。浏览器测试需要 Playwright 或 playwright-core 和 Chromium（可设置 CHROMIUM_PATH）。解压目录与 QA 输出目录请选择未使用的路径。执行代码前请核对来源和 ZIP 指纹。

```sh
python3 -I -B tools/verify_asset_readmes.py
python3 -m zipfile -e experts/game-production-expert-preview/game-production-expert-preview-3.0.0.zip ../game-qa-300
cd ../game-qa-300/game-production-expert-preview/skills/game-production-expert
python3 -I -B scripts/audit.py package
python3 -I -B scripts/find_references.py "三消 死局 重排"
node tests/run.mjs ../../../game-results-300
```

打开结果目录内 demo、match3、push、tower、survive、merge 各自的 index.html 试玩。summary.json 是脚本退出状态，shots、scenes 与 flow 记录浏览器测试和截图。逻辑检查不替代真人体验。横屏 Phaser 的依赖、生产构建和测试独立执行，详见包内 assets/phaser-landscape/README.md。

## 验证范围

在 Linux 上对正式 ZIP 解压后的工程运行本地检查。13 项规则测试、46 次固定步频模拟、9 组浏览器工程与视口组合、7 项首页至游玩流程断言、Phaser 生产构建和 2 条端到端测试通过。测试 Bot 掌握关卡信息，模拟结果不能作为真人难度或乐趣结论。未在 WorkBuddy 客户端实际导入或对话生成，未做微信渠道、手机真机、真人盲测或平台审核。100 分为评测满分，缺证据不出总分。

## 上架资料

行业编号 `03-GameSpatial`。专家名称、描述、快捷提示与头像路径在 ZIP 内 .codebuddy-plugin/plugin.json。仓库尚未单独归档 3.0.0 上架卡。索引见 [index.json](../../index.json)，另有 [通用上架资料规范](../../tools/listing/README.md)。未提审、未发布。
