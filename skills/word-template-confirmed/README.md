# Word 模板证据填充 · 1.0.0

**Skill · [下载同目录 ZIP：word-template-confirmed-1.0.0.zip](word-template-confirmed-1.0.0.zip)**

**解决什么：** 先清点 Word 中显式的 `{{字段}}`，再用已确认值写新副本，保留原模板并给字段来源。

**适用／不适用：** 适合交接单、表单或明确模板字段；不用于猜录音空缺、改合同条款、签字或把普通空白都填掉。依赖 Word/WPS 画面验收的部分需另看。

## 导入与启用

1. 下载上面这个 **Skill ZIP**，不用解压。打开 WorkBuddy 的「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择 ZIP。
2. 在「已安装」确认「Word 模板证据填充」已启用，再新建空白任务、显式选中该技能，粘贴下面的示例。[官方技能上传与启用说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)。

## 直接复制的合成示例

**需要准备：** 普通 `.docx`，以及填充时由你确认的 JSON（字段值和来源）；位置在正文、表格或普通页眉页脚。

```text
使用「Word 模板证据填充」的内置模拟 DOCX 和已确认字段，先扫描字段，再实际生成 Word 副本与来源 JSON。不覆盖模板；没确认的内容一律不要猜。
```

**预期结果：** 项目名填入正文和页眉（2 处），验收日在表格填入（1 处）；固定文字与页脚保留，报告状态为 `filled`。原模板仍保留占位符。

## 本地验收

进入**本仓库根目录**（应看见 `index.json` 与 `tools/`），使用本机 Python **3.9+**，无需安装第三方库。Windows 可把 `python3` 换成 `py -3`。只有单个下载的 ZIP 时，先[下载完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)或克隆，再运行：

```bash
python3 -I -B tools/qa/word-template-confirmed/verify_fill.py
```

应看到 `Ran 25 tests` 与 `OK`。脚本解压仓库中对应的实际 ZIP 到临时目录，用合成数据调用。见[自测脚本](../../tools/qa/word-template-confirmed/verify_fill.py) / [完整验收指南](../../tools/qa/word-template-confirmed/README.md) / [模拟值](../../tools/qa/word-template-confirmed/demo_values.json) / [模板生成器](../../tools/qa/word-template-confirmed/fixture.py) / [预期字段报告](../../tools/qa/word-template-confirmed/expected.json)。 另经 python-docx 交叉读取，未验 Word/WPS 实际排版。脚本自测不依赖 python-docx。

## 验证范围

原交付记录：macOS Python 3.9.6 和 3.11.9 分别通过 25 项合成自测。**未实测 WorkBuddy 桌面导入与召唤**；本次核对相邻说明、测试入口、链接与原 ZIP 指纹，不代表市场审核或发布。

## 上架资料

[该版本上架资料与原始分类](../../tools/listing/word-template-confirmed.md)。目录已收录，不等同市场审核或发布。
