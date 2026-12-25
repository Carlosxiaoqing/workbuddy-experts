# 批量图片缩放 · WorkBuddy 上架资料

**本地自测通过；WorkBuddy 桌面未测；未提审/未发布。**

| 字段 | 内容 |
|---|---|
| 类型/版本 | Skill · image-size-batch · 1.0.0 |
| 显示名（中 / 英） | 批量图片缩放 / Batch Image Resize |
| 服务类目 | 建议 工具 → 办公；实际主体、三级与后台表单待核。Skill 不填专家行业编号。 |
| 角色/行业 | 内容运营、电商商品编辑、行政/项目文档、知识库和网页维护者；通用图片附件管理。 |
| 触发 | 批量缩小图片；图片最大宽高限制；手机竖拍方向；PNG 保留透明。 |
| 输入/输出 | 明确选择的 JPEG/PNG（1–30 张）、最大宽高（1–8192）、新建目录 → 同格式图片副本与匿名序号尺寸报告。 |
| 权限/依赖 | Python 3.10+、Pillow；只读指定文件，写新本地目录，失败尝试清理本轮新建内容。无连接器、账号、API、联网、自动发送。 |
| 头像/素材 | [原创可选 512×512 PNG](assets/image-size-batch.png)；[竖图合成结果](../qa/image-size-batch/image-001.jpg) 和 [透明 PNG 合成结果](../qa/image-size-batch/image-002.png)。后台额外封面或截图及具体主体项未核。 |
| 验收 | 46 个本地合成测试，Python 3.12/Pillow 13.0.0 和 Python 3.13/Pillow 11.1.0 两环境分别执行。WorkBuddy 未运行。 |

**中文短描述**：按用户确认的宽高上限批量缩放本地 JPEG 和 PNG，纠正 EXIF 方向、保留透明通道，不裁切、不放大、不覆盖原图。

**英文短描述**：Resize explicit local JPEG and PNG files within a confirmed bounding box, honor EXIF orientation, preserve alpha, and never crop, enlarge or overwrite originals.

**中文长描述**：指定一批 JPEG 或 PNG，确认最大宽高并生成实际图片副本。先按 EXIF 转正，再缩小至上限，保留比例和 PNG 透明通道，按输入顺序编号生成本地结果和尺寸报告。保留原件，不覆盖或联网。JPEG 会有损重编码，元数据按说明处理，非匿名化、精确字节压缩或印刷颜色保证。

**英文长描述**：Produce new local copies within a maximum width and height after applying EXIF orientation. Preserve aspect ratio and PNG transparency, use numbered output files and an auditable dimension report. No cloud uploads and no overwrites. JPEG is re-encoded; color and metadata limitations are disclosed.

## 合成示例与触发语

1. 跑内置图片示例，宽高都限制在 120 像素，检查竖图方向和透明背景。
2. 把我指定的三张 JPG 做成最长边不超过 1600 像素的副本，按原比例缩小，保留原件。
3. 把我选择的 PNG 和 JPG 都缩入 800×600 像素，保持透明背景，另建目录，不覆盖。

- [Skill ZIP](../../skills/image-size-batch/image-size-batch-1.0.0.zip)
- [同级使用说明](../../skills/image-size-batch/README.md)
- [验收脚本与选题证据](../qa/image-size-batch/README.md)
- [类目规范总表](README.md)
