# PDF 发出前检查 · 1.0.0

> 独立入口已下架。请使用 [文件发出前查漏件和隐藏信息](../../experts/office-handoff-auditor/README.md)。此处保留历史验收资料。

**Skill · [下载同目录 ZIP：pdf-handoff-preflight-1.0.0.zip](pdf-handoff-preflight-1.0.0.zip)** · [合成检查报告](../../tools/qa/pdf-handoff-preflight/expected/report.md)

**解决什么：** 合同、报价或项目附件发给别人之前，标记 PDF 的内嵌/关联附件、批注位置、疑似图像页，说明哪些文件或页面没有查全。不抄正文、附件名、链接或批注原文。

**适用／不适用：** 最多 6 份已获授权的普通本地 PDF，每件 ≤24 MiB、≤250 页。作为外发前第一遍检查，不替代人工复核、OCR、清除隐藏数据或脱敏审核。只报告结构线索，原件不改；加密或损坏的文件不判通过。

## 导入与启用

1. 下载上方的 ZIP。WorkBuddy「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」选择本地 ZIP；在「已安装」确认可用后开新任务。参见 [官方 Skill 导入路径](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) 与 [包规范](https://open.workbuddy.cn/docs/skill)。
2. 执行机器需能访问技能解压目录、运行 Python 3.10+，并在所用 Python 环境准备 `pypdf==7.4.2`。技能不会自动安装依赖；未就绪用下文命令在隔离环境准备或记录「未检查」。WorkBuddy 宿主是否会把输入交给远程模型须另核，敏感件建议走批准的本机环境。

## 直接复制的合成示例

**需要准备：** 演示直接用包内 [4 页合成 PDF](../../tools/qa/pdf-handoff-preflight/samples/demo.pdf)，无需上传业务资料；正式检查只点名本地绝对路径并指定新输出目录。

```text
用「PDF 发出前检查」跑内置合成 PDF，只在新目录生成报告，不显示附件名或批注原文。 只写 report.md 和 report.json，不改 PDF，也不做 OCR。
```

**预期结果：** 文件 P001「需人工复核」，共读到 4 页；文档级附件名树 1 项，第 1 页 1 条评论型批注，第 2 页为疑似图像页；第 3 页含字体与图片资源，不列为疑似图像页。疑似图像页不是「扫描件」或「无文字层」判定。

## 本地验收

在[完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)根目录运行；macOS/Linux 示例：

```sh
python3 -m venv .pdf-qa-env
.pdf-qa-env/bin/python -m pip install -r tools/qa/pdf-handoff-preflight/requirements.txt
.pdf-qa-env/bin/python -I -B tools/qa/pdf-handoff-preflight/verify_preflight.py
```

Windows 可用 `py -3 -m venv .pdf-qa-env`，后两行把解释器换成 `.\.pdf-qa-env\Scripts\python.exe`。只有 ZIP 时也可直接用解压后的 CLI，见 [验收与独立运行](../../tools/qa/pdf-handoff-preflight/README.md)、[预期 JSON](../../tools/qa/pdf-handoff-preflight/expected/report.json) 和 [能力边界](../../tools/qa/pdf-handoff-preflight/scope.md)。

## 验证范围

Linux Python 3.12.16、`pypdf==7.4.2` 下最终 ZIP 解包后 **42 项**合成测试通过；覆盖附件和批注、第 2 页图像、第 3 页混合、加密/损坏/部分可读、上下限、多个文件和输出隐私。不读取真实文档。**WorkBuddy 桌面和 Windows/macOS 未实测；已下架。** [Adobe 文档清理说明](https://helpx.adobe.com/acrobat/desktop/protect-documents/redact-pdfs/redactable-data.html)另行解释隐藏内容与脱敏操作，本技能不执行这些操作。

## 上架资料

[中英文名称、说明、建议类目、角色、权限、示例和原创图标](../../tools/listing/pdf-handoff-preflight.md)。此资料暂未与实际后台表单核对。
