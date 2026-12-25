# 批量图片缩放 · v1.0.0 验收

## 需求与证据（2026-12-25，北京时间）

- [WorkBuddy 官方技能市场说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)区分使用量、安装量与默认综合排序，并允许本地文件和脚本场景以授权执行。公开市场本次具体排行、使用量和安装量未取得，**不据此宣称热门、需求份额或下载量**。
- [Pillow GitHub 项目](https://github.com/python-pillow/Pillow)网页约 14.1k stars，观察日的社区项目热度不等于 WorkBuddy 使用数。阅读其 [ImageOps 实现](https://github.com/python-pillow/Pillow/blob/main/src/PIL/ImageOps.py)、[许可](https://github.com/python-pillow/Pillow/blob/main/LICENSE)和 [概念公开文档](https://github.com/python-pillow/Pillow/blob/main/docs/handbook/concepts.rst)。运行环境 Pillow 13.0.0 元数据为 MIT-CMU；本技能仅调用已安装的 Pillow 公共 API，未复制上游代码、图片、图标、商标或测试资料，也不分发其库。
- [Pillow Discussion #9115](https://github.com/python-pillow/Pillow/discussions/9115)记录了 EXIF 方向可能影响实际宽高的需求，批量缩放需先按方向转正再取上限。检查本机版本 `ImageOps.exif_transpose` 的实现/公共 API，确定不能以未经校正的 width/height 猜显示方向。
- [社区用户要求批量缩小照片且控制 EXIF（2021-12-13）](https://www.reddit.com/r/windows/comments/rfiplk) 与 [本地图片批处理公开项目介绍（2026-10-28）](https://www.reddit.com/r/windowsapps/comments/1xheksc/picslim_v121_privacyfirst_batch_image_resizer/)显示具体任务和用户对元数据/本地处理的关注；后者是开发者自述，不代表独立用户评价或采纳量。X/小红书未获取可核实的对应原帖或实际排名，不虚构。
- 与本仓库当日 main `1a8b0d5` 中的既有专家、技能清单比对：既有 PPT/ZIP/Markdown 交付核验及批量改名不负责产生图像缩小副本，不复刻已有专家。本项目工作流明确限定为尺寸处理，不可把竞品全部功能写进承诺。

## 一条命令复测

Linux，Python 3.12 / Pillow 13.0.0 与 Python 3.13 / Pillow 11.1.0 分别实测。发布依赖文件建议 Pillow 13.0.0。需预先装好依赖；测试和实际技能不调用联网安装命令。

仓库根目录：
```bash
python3 -I -B tools/qa/image-size-batch/verify_resize.py
```

脚本检查 ZIP 指纹、成员深度、CRC 后在独立临时目录解包，实际子进程执行 ZIP 内的 CLI，不导入未发布源码。每个输入在处理前后比对 SHA-256。46 个测例覆盖：

| 场景 | 预期 |
|---|---|
| JPEG EXIF 方向、镜像、处理过的元数据 | 转正、删除旧方向及常见 EXIF，不对错误方向值猜测 |
| 横、竖、正方、极细、上限超过原图 | 按显示方向缩放，整数取整、至少1px，不裁切、不放大 |
| PNG RGBA、LA、Palette、tRNS | 保留 Alpha，重采样时 RGB 或灰阶允许整数舍入误差 |
| 普通文字元数据、ICC 默认保留/显式删除、其他色彩标签 | 输出不继承 EXIF、文本、DPI，ICC按策略，报告告知色彩信息改变；不承诺匿名或颜色完全一致 |
| 多帧、假扩展名、损坏图片、CMYK、高位深、文件/像素上限 | 拒绝，对已创建的本轮结果尝试回滚 |
| 重名、重复输入、硬链接、软链接、新目录/已有内容 | 输出编号避免重名，不重复处理同一文件、不覆盖或随链接读写 |
| 显式文件选择、参数范围、报告结构、源文件哈希 | 不扫描目录、不泄露源文件名、不改内容 |

### WorkBuddy 桌面端由用户完成

1. 从 [同级使用说明](../../../skills/image-size-batch/README.md) 下载准确 ZIP，导入技能后开新对话，粘贴其内置合成例。
2. 对照 [合成实际报告](report-demo.json) 与 [JPEG 样例结果](image-001.jpg) / [PNG 样例结果](image-002.png)，确认方向和透明实际打开显示，只得到新目录，源文件不变。
3. 另选自己确认的非敏感实际 JPEG、PNG，做同尺寸上限测试，再指定既有结果目录确认不会覆盖。不要上传到第三方。
4. 若桌面未安装 Pillow、无法执行本地脚本/授予文件权限或包无法解析，记录实际错误与版本，不宣称桌面通过。

WorkBuddy 客户端导入/调用、平台解析后台和 Windows/macOS 均未实测。测试只证明明确列出的本地合成用例。未提审或发布。
