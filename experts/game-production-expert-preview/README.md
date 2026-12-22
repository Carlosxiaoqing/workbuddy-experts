# 小游戏制作专家 · 3.2.0

同一套 3.2.0 制作工具和 12 款案例。请按登录账号选择下载，文件名末尾已标明账号。两份包的专家显示名均为「小游戏制作专家」。

| 账号 | 专家职业头衔 | 更新包 |
|---|---|---|
| 企业账号 | 原创小游戏体验设计与制作 | [下载企业账号 3.2.0](game-production-expert-3.2.0-企业账号.zip) |
| 个人账号 | 小游戏策划与开发 | [下载个人账号 3.2.0](game-production-expert-preview-3.2.0-个人账号.zip) |

企业账号请进入已有的「原创小游戏体验设计与制作」专家，选择更新版本，并在确认页核对原专家 ID。企业版的 `plugin.json` 必须使用原资产标识 `game-production-expert`。个人版使用 `game-production-expert-preview`。请按账号选择对应包，仅重命名 ZIP 无法切换资产标识。

[查看实际画面、运行视频与验收记录](../../tools/qa/game-production-expert-preview/README.md)

**暂留版 [下载 2.1.0 原包](https://raw.githubusercontent.com/Carlosxiaoqing/workbuddy-experts/df7f34b23fa31280b943c5075efeaa20fcaa21ff/experts/game-production-expert-preview/game-production-expert-preview-2.1.0.zip)**　·　[查看 2.1.0 原版说明](https://github.com/Carlosxiaoqing/workbuddy-experts/blob/df7f34b23fa31280b943c5075efeaa20fcaa21ff/experts/game-production-expert-preview/README.md)

2.1.0 已通过 Git 标签 `expert/game-production-expert-preview-2.1.0` 保留。旧版 ZIP 的 SHA-256 为 `e5a9932429b20688e9f287a6daeefa421d1d0a297a75f4736053a902d91e1bb1`。切换版本前请备份工程和存档，建议分别在新目录中验证。

**解决什么**　从一句创意到可玩的原创小游戏，先验证一局的乐趣与规则，再完善画面、交互、内容和测试。支持新建、继续修改、纯策划和试玩评估。

**适用／不适用**　适合本地 H5 小游戏、玩法原型、基于现有项目的迭代。微信小游戏、复杂物理、3D 与联机需另行核对目标运行时和服务。包内提供选型指引，没有验证这些平台的完整发布链路。

## 导入与启用

在 WorkBuddy 的「专家·技能·连接器 → 专家 → 我的专家」里，如果版本提供本地专家导入功能，选择上面的完整 ZIP。保留专家与技能相对路径，不要在独立技能上传入口导入整个专家。选择「小游戏制作专家」，用新目录测试。若客户端没有本地专家入口，保留 ZIP，使用下方本地验收方法。可参考 [专家中心说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Expert-Center) 和 [专家包规范](https://open.workbuddy.cn/docs/expert)。

## 直接复制的合成示例

在空白可写工作区使用以下任务，无需真实账号资料。

> 做一个原创竖屏三消游戏「雨后茶园」。手指滑动交换相邻茶叶，12 步收集 48 枚，连续消除两次获得一次调整列重力的机会。先做一局。远景是雨后的山谷与雾，中景是半掩的小茶亭，茶枝从画面两侧伸进来，棋盘留白。不要用现成壁纸或换色套模板。按可用工具选择原创插画或矢量分层，不付费、不发布、不改旧项目。给我可玩的入口，核验无效交换、连锁、重排、最后一步、技能和重开，展示背景与实际游玩截图，未测项单列。

预期结果为与主题一致的可玩工程、核心规则和测试证据。列重力属于本次创意扩展，须由专家新增。工具不足时应说明缺少的能力与未测项。

## 3.2.0 变化

新增按需查找的玩法卡与制作工具。25 张玩法卡覆盖输入、策略、规则边界、难度实验和测试建议。15 种美术方向提供选材、读图与声音约束。专家结合用户意图比较构图，再编写规则和实装画面。用 `scripts/studio.mjs init` 从空目录立项，用 `scripts/new-game.mjs` 导出已有案例。两种任务分别验证。制作路径、环境依赖和案例在包内 `references/studio/guide.md`。

| 入口 | 作品与场景 | 操作与目标 |
|---|---|---|
| demo | 果冻跳跳，云岛、朝霞山城、海底与无尽雪境 | 左右移动，辨别移动栈桥、碎砖与假平台，三章十八关 |
| match3 | 花园密语，温室和标本册 | 滑动换花，利用十字花和连锁达成三关目标 |
| push | 月港货栈，水面、灯塔与码头 | 双箱归位，可撤回与提示，三关最短路 6、12、26 步 |
| tower | 暮光哨塔，弯道与山城关隘 | 七个塔位，连弩、重炮和寒晶对抗三波敌人 |
| survive | 流萤守夜，月桥与莲池 | 走位、升级、躲避首领攻击，生存 40 秒 |
| merge | 果实星球，柑橘农庄与藤篮 | 投放同级果实合成橙子，避免越线 |
| cafe | 雨天咖啡馆，灯雨与木柜台 | 配两份原料，应对两位顾客的等待期限 |
| ink | 水墨江湖，山水与竹影 | 格挡、反击、蓄气，击退三位对手 |
| fish | 海岛钓鱼，海面与珊瑚礁 | 选鱼抛钩，控制张力与收线 |
| rail | 微缩铁路，山谷与高架桥 | 旋转轨道连通车站，三种布局用 seed=1、2、3 选择 |
| plane | 纸飞机旅行，纸艺日落与远山 | 按住爬升，松开滑翔，穿过十道风环 |
| bake | 猫咪面包店，石砖烘焙房 | 错开三炉时间，掌握出炉窗口 |

前六款改造自 3.1，后六款各自编写 game.js，共用 GameKit、场景工具和输入运行层。40 份本地 WebP 包含场景、角色图集与材料，清单记录来源、许可、尺寸和指纹。素材包含生成插画，商业发行前核实授权。部分旧资产和关卡沿用。存档隔离和备份见包内 references/engineering.md。

## 本地验收

从仓库根目录执行。以下以个人账号为例，验收企业包时使用 `game-production-expert-3.2.0-企业账号.zip`，解压后的技能目录为 `../game-qa-320/game-production-expert/skills/game-production-expert`。建议 Python 3.10+ 和 Node.js 22.12+。素材检查需要 Pillow。浏览器测试需要 Playwright 或 playwright-core 和 Chromium（可设置 CHROMIUM_PATH）。解压目录与 QA 输出目录请选择未使用的路径。执行代码前请核对来源和 ZIP 指纹。

```sh
python3 -I -B tools/verify_asset_readmes.py
python3 -m zipfile -e experts/game-production-expert-preview/game-production-expert-preview-3.2.0-个人账号.zip ../game-qa-320
cd ../game-qa-320/game-production-expert-preview/skills/game-production-expert
python3 -I -B scripts/audit.py package
python3 -I -B scripts/audit.py assets assets/art/manifest.json
python3 -I -B tests/art-audit.py
python3 -I -B scripts/find_references.py "三消 死局 重排"
node tests/run.mjs ../../../game-results-320
node scripts/performance-audit.mjs ../../../game-results-320 ../../../perf-320.json demo match3 push tower survive merge cafe ink fish rail plane bake
node scripts/reel.mjs ../../../game-results-320 ../../../clips-320
```

游戏在结果目录中，按上表的入口打开对应的 index.html。浏览器若限制本地文件可使用只绑定回环地址的静态服务。art-review/index.html 汇总 12 款各 6 张运行截图。scenes 另存背景。summary.json 记录脚本退出状态。性能检查请单独运行。录制需要 FFmpeg、libx264 和 AAC，使用受控时钟与游戏音频。定制图集加工另需 ImageMagick。横屏 Phaser 的构建与测试详见 assets/phaser-landscape/README.md。

## 验证范围

Linux 和 Chromium 本地验收覆盖元数据、40 份素材、40 项规则测试、90 次 30/60 Hz 逻辑回放、12 款游戏与一个起步工程的浏览器操作、画面和状态检查。独立 Phaser 工程检查生产构建和两条端到端路径。逻辑回放使用有内部信息的自动玩家。录像使用脚本输入，性能另测。多种子重放不能据此推断专家独立生成成功率。

美术、单款游戏综合质量与专家生产能力各按 100 分独立评估。缺证据不出总分。当前未验证 WorkBuddy 导入和独立对话生成、微信渠道、真机长测、真人盲评或平台审核。

## 上架资料

[当前归档版本的上架资料：包内字段、文案草稿、权限边界及待核项](../../tools/listing/legacy/game-production-expert-preview.md) · [通用上架规范](../../tools/listing/README.md)。本次只做资料静态核对；不据此判断 WorkBuddy 后台提审、审核或发布，不把历史记录算作新桌面验收。
