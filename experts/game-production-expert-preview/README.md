# 小游戏制作专家 · 2.1.0

**Expert · [下载同目录 ZIP：game-production-expert-preview-2.1.0.zip](game-production-expert-preview-2.1.0.zip)**

**解决什么：** 把一句小游戏构想拆成玩法、画风、关卡和可试玩的 HTML5 原型；ZIP 有 GameKit 和《果冻跳跳》示例。

**适用／不适用：** 适合在空白目录做游戏原型与迭代；不适合把 demo 当作已经上线的成品，也不在本次验收自动消费生成额度、发布或修改现有项目。

## 导入与启用

1. 下载上面这个 **专家 ZIP**。打开 WorkBuddy 的「专家·技能·连接器 → 专家 → 我的专家」。如果你的版本提供本地专家导入/安装入口，用它选择 ZIP；不要传到「添加技能」，也不要用提审代替导入。若没有本地导入入口，保留 ZIP，先按下方本地验收走。
2. 在空白测试工作区新建任务，从专家入口选择并召唤「小游戏制作专家」，再粘贴示例。若不确定官方入口或权限，请先看[专家中心说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Expert-Center)和[专家包规范](https://open.workbuddy.cn/docs/expert)。

## 直接复制的合成示例

**需要准备：** 无须真实产品或第三方账号。试用时只用 ZIP 内示例，或给一句明确的合成游戏需求及可写的新目录。

```text
参考包内《果冻跳跳》，为虚构的糖果风竖屏跳跃游戏给一个三关设计和试玩验收清单。先不生成图片、不装依赖、不写到原项目、不发布；请说清楚跳跃、落点和失败重试怎样检查。
```

**预期结果：** 有三关玩法、操作和清楚判定的试玩检查；没有把方案说成已发布或已自动试玩。要试实际游戏时用包内现有 demo，而非假设生成成功。

## 本地验收

从下载文件所在目录执行下列 **仅检查压缩档、不会运行包内代码** 的命令（Python 3 标准库，Windows 可用 `py -3`）：

```bash
python3 -m zipfile -t game-production-expert-preview-2.1.0.zip
```

从解压后的专家根目录定位 `skills/game-production-expert/assets/h5-kit/demo-jelly-hop/index.html`，先用文本编辑器确认本地入口及脚本引用。信任包来源后，可在离线测试环境打开该 HTML 人工试玩。包内另有 `skills/game-production-expert/scripts/playtest.mjs`；自动试玩需要 Node.js、Playwright 或 playwright-core、可用浏览器，**本次未运行**。

包内已核对的文件路径（从解压后的同名目录算起）：

- `skills/game-production-expert/assets/h5-kit/demo-jelly-hop/index.html`
- `skills/game-production-expert/scripts/playtest.mjs`

## 验证范围

核对到专家配置、示例入口及自动试玩脚本依赖说明；未打开运行历史游戏、未实测客户端或平台提交。 本次仅为资料回填和 ZIP 静态校验；没有把历史记录标成这次的 WorkBuddy 桌面实测。

## 上架资料

仓库未见对此版本单独归档的上架资料卡。包内专家行业编号为 `03-GameSpatial`；可参考[仓库索引](../../index.json)和[通用上架资料规范](../../tools/listing/README.md)，不能据此推断已提审、审核通过或已发布。
