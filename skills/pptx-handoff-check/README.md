# PPT 发出前检查 · 1.0.0

> 独立入口已下架。请使用 [文件发出前查漏件和隐藏信息](../../experts/office-handoff-auditor/README.md)。此处保留历史验收资料。

**Skill · [下载同目录 ZIP：pptx-handoff-check-1.0.0.zip](pptx-handoff-check-1.0.0.zip)**

**解决什么：** 读 PPTX 文件结构，定位隐藏页、备注、批注、外部链接、未替换占位符和嵌入对象；报告不复制这些原始私密内容。

**适用／不适用：** 适合演示文稿发出前自查；不做 OCR、视觉排版审核或全面脱敏，不替你发送。

## 导入与启用

1. 下载上面这个 **Skill ZIP**，不用解压。打开 WorkBuddy 的「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择 ZIP。
2. 在「已安装」确认「PPT 发出前检查」已启用，再新建空白任务、显式选中该技能，粘贴下面的示例。[官方技能上传与启用说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)。

## 直接复制的合成示例

**需要准备：** 一份普通 `.pptx`（不限于样例）；不用提供账户、真实备注或登录凭据。

```text
使用「PPT 发出前检查」实际检查内置模拟 PPTX，生成本地 HTML，把提醒按页列出来。不读取外链，不修改或发送文件，不抄出备注。
```

**预期结果：** 2 页、6 项提醒，第 2 页标出隐藏、批注与非空备注；还会提示第 1 页外部关系和占位词，以及文件属性。不得输出备注原值。

## 本地验收

进入**本仓库根目录**（应看见 `index.json` 与 `tools/`），使用本机 Python **3.9+**，无需安装第三方库。Windows 可把 `python3` 换成 `py -3`。只有单个下载的 ZIP 时，先[下载完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)或克隆，再运行：

```bash
python3 -I -B tools/qa/pptx-handoff-check/verify_handoff.py
```

应看到 `Ran 24 tests` 与 `OK`。脚本解压仓库中对应的实际 ZIP 到临时目录，用合成数据调用。见[自测脚本](../../tools/qa/pptx-handoff-check/verify_handoff.py) / [完整验收指南](../../tools/qa/pptx-handoff-check/README.md) / [合成 PPTX 生成器](../../tools/qa/pptx-handoff-check/fixture.py) / [预期报告](../../tools/qa/pptx-handoff-check/expected.json)。 另过 python-pptx 互操作核对；运行本资产自测不需要安装它。

## 验证范围

原交付记录：macOS Python 3.9.6 和 3.11.9 分别通过 24 项合成自测。**未实测 WorkBuddy 桌面导入与召唤**；本次核对相邻说明、测试入口、链接与原 ZIP 指纹，不代表市场审核或发布。

## 上架资料

[该版本上架资料与原始分类](../../tools/listing/pptx-handoff-check.md)。目录已收录，不等同市场审核或发布。
