# 批量图片缩放 · 1.0.0

**Skill · [下载同级 ZIP：image-size-batch-1.0.0.zip](image-size-batch-1.0.0.zip)**

**解决什么：** 给产品图、演示文档配图、网页素材批量制作尺寸受限的实际图片副本。手机竖拍图按 EXIF 方向转正；保比例缩小，PNG 保透明，不裁切、不放大、不覆写源文件。 

**适用／不适用：** 明确选择的本地 JPEG/PNG；不做图片内容美化、裁切、目标 KB 压缩、任意格式转换、完全隐私清除或证据/印刷颜色保真。

## 导入与启用

1. 下载本页 ZIP，WorkBuddy 打开「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选该包；在已安装确认后开新任务。官方公开的包规范见 [技能开发文档](https://open.workbuddy.cn/docs/skill)，市场说明见 [导入与使用](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)。
2. 准备本地 Python 3.10+ 与 Pillow 13.0.0（固定依赖）。请自行使用授权环境安装，技能执行过程不会安装软件或联网。本地另一兼容 Pillow 小版本的验收情况见下方测试说明。
3. 用户指定实际文件和两个最大像素上限；新结果目录必须尚不存在、父级已存在。保留长宽比、禁止放大。实际 WorkBuddy 桌面待验收。

## 直接复制的合成示例

```text
用「批量图片缩放」技能跑 ZIP 内置两张合成样图，宽、高都限制在120像素。
只生成新副本和本地报告，告诉我竖图的方向、两张尺寸及 PNG 透明状态，不改原图。
```

预期：第一张原始 JPEG 160×80，EXIF 方向 6，按显示方向 80×160 缩为 60×120；第二张 PNG 90×180 缩为 60×120，保留 Alpha。生成 image-001.jpg、image-002.png 和 report.json。报告以输入序号对应输入顺序，不回显业务原名或路径。

实际任务可发：
```text
我明确选择的这三张 PNG/JPG 用于网页展示，请按最大宽800、高600像素制作副本，
维持原比例，保留透明，不放大不裁切；把副本与报告放进我指定的新目录。
```

## 本地验收

[详细验收脚本与合成结果](../../tools/qa/image-size-batch/README.md)。仓库根目录运行：
```sh
python3 -I -B tools/qa/image-size-batch/verify_resize.py
```
也可单独解开发布 ZIP，在 skill 根目录运行：
```sh
python3 -I -B scripts/resize.py --demo --max-width 120 --max-height 120 --output-dir "/已有父目录/新结果目录"
```
Windows 使用实际装有 Pillow 的 Python 解释器；如输入/输出绝对路径和参数存在空格需正确引用。

## 验证范围

本地实际从最终 ZIP 解包调用真实入口验证合成图片；具体测试环境、数量、证据和覆盖见验收说明。**WorkBuddy 桌面、平台解析、Windows、macOS 未测，未提审、未发布。** PNG 保透明但可能增大文件，JPEG 即使未缩放也要重新有损编码。默认保留 ICC，移除常见 EXIF/XMP、PNG 文字和 DPI，不意味着隐私全清除或色彩完全不变；ICC 可能携带描述信息，只有用户接受潜在色偏可显式丢弃。像素中的隐私不会移除。

## 上架资料

[名称、功能、权限、分类、原创视觉素材与待核字段](../../tools/listing/image-size-batch.md)。没有云上传、账号或外部服务依赖，不填未确认的后台高级能力。
