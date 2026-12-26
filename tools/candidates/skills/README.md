# WorkBuddy 候选 Skill 的复建与验收

[版本清单](metadata.json)覆盖企业与个人各 11 个包。清单中的 `file` 相对仓库 [candidates](../../../candidates/) 目录。按清单定位，不遍历历史版本。ZIP 后缀标识账号，展示名、内部标识和文案直接取自包内配置。候选状态不代表已经上架。

## 快速检查

在仓库根目录使用 Python 3.11 和 PyYAML、Pillow。

```sh
python3 -IB tools/candidates/skills/validate.py
```

默认检查所有 22 个包和图标。在临时目录从源版本重新打包，与候选文件逐字节比对，并校验元数据、中文简介、英文说明、示例、引用路径与 SHA-256。安装有 WorkBuddy 时一并调用随附的 `quick_validate.py`，也可用 `WB_QUICK_VALIDATE` 指定已安装的校验脚本路径。找不到校验器会明确显示未运行，使用 `--require-workbuddy` 可将缺少校验器设为失败。

## 复建

```sh
python3 -IB tools/candidates/skills/build.py --out 新的空目录
python3 -IB tools/candidates/skills/build_icons.py
```

第一条只在指定目录生成两组 ZIP 和清单。依赖仓库 [index.json](../../../index.json) 中对应的源 ZIP 与 [下版文案](../../listing/search-drafts.json)，可用 `--repo` 指向保留该批源件的仓库快照。源件摘要和版本分别见 `source_sha256` 与 `source_version`。个人包由 [场景配置](personal/catalog.py)、[共用网页生成器](personal/common.py)、各场景脚本和 [执行入口](personal/finish.py) 组成，按需复用源包的本地处理脚本。修改这些片段会改变最终 ZIP 字节。

第二条用 Pillow 重画 [12 张独立图标](icons/)，包括十个新个人场景、个人改写和企业课程。其余十项复用 [既有上架图标](../../listing/assets/)。图标按内部标识命名，均为 512 × 512 的 PNG。校验器会检查 22 张图标的格式、大小、分辨率和重复情况。

## 完整离线回归

```sh
python3 -IB tools/candidates/skills/validate.py --full --require-workbuddy
```

在具备所有依赖的受信任环境中执行。测试使用模拟资料，不登录账号、不提审、不替用户发布。需要 [批处理依赖](../../batch/requirements.txt)、[幻灯片依赖](../../decks/requirements.txt)、[跨时区依赖](../../qa/meeting-timezone-preflight/requirements.txt)、[Word 依赖](../../qa/word-template-format/requirements.txt)、[图表识别依赖](../../qa/image-pdf-to-excel/requirements.txt)及本地 Tesseract 5 中文简体和英文语言包。若模型所在目录无法被 Tesseract 自动发现，可设置 `TESSDATA_PREFIX`。Word 与 PDF 两项可以通过 `WORD_PYTHON` 指向另一个具备相应依赖的 Python。需要另存十份可打印的模拟网页时，将 `PERSONAL_EXAMPLES` 指向尚不存在的目录。

- [原有入口回归](regress.py)把仓库验收脚本复制到临时目录，仅替换目标版号、指纹和显示名等预期值，实际运行新 ZIP。11 个原有产品共 429 项测试，另有企业与个人风格档案隔离测试和两版各 30 例历史选择回放。
- [个人场景回归](test_personal.py)覆盖十个新产品的演示、实际文件形式的合成资料、拒绝覆盖、输入缺失、禁止将演示混入真实资料五类场景，另测扫描 PDF 进入 OCR 验算，共 51 项。
- 课程进度助手包含安装依赖、启动专用浏览器和自动推进课时的逻辑。只核对其文案、结构及两层完整性清单，不执行课程运行时。该项需单独评估。静态校验和离线回归都不能替代 WorkBuddy 桌面实际召唤。

## 个人新增入口

| 使用场景 | 交付内容 | 脚本 |
|---|---|---|
| 邮件回复追踪 | 按编号展示邮件关系、重复副本和附件数量 | [mail.py](personal/mail.py) |
| 跨时区会议候选比较 | 按各地超出工时的分钟数排序 | [time.py](personal/time.py) |
| 活动照片筛选 | 带图片编号、缩略图与勾选栏的选片表 | [photos.py](personal/photos.py) |
| 活动报名 | 打印签到表及主办人单独核查页 | [list.py](personal/list.py) |
| PPT 演练 | 逐页计时卡和过渡提示 | [talk.py](personal/talk.py) |
| 差旅贴票 | 按开票日期和费用类别汇总的原票索引 | [travel.py](personal/travel.py) |
| 备份交接 | 比对文件内容，定位漏备、改名和未配对文件 | [verifyfiles.py](personal/verifyfiles.py) |
| 会议胸牌 | 按名单排版的可裁切姓名卡 | [badges.py](personal/badges.py) |
| Word 交稿 | 按段号核对原稿与样稿的格式差异 | [style.py](personal/style.py) |
| 报价核查 | 按行复算数量乘单价，列出差额和存疑格 | [cost.py](personal/cost.py) |
