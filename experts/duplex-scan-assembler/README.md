# 双面扫描装订专家 · 1.0.0

**[下载专家 ZIP](duplex-scan-assembler-1.0.0.zip)** · [离线验收和需求依据](../../tools/qa/duplex-scan-assembler/README.md) · [上架资料](../../tools/listing/duplex-scan-assembler.md)

**解决什么：**

单面扫描仪先扫所有正面、翻转纸叠再扫所有背面时，通常得到两份页序分离的 PDF。明确扫描方向后，本专家把页面相间装订成新的 PDF，另给逐页来源映射及原件/成品 SHA-256，不改名、不覆盖、不删除空白页。不是普通任意 PDF 合并器，也不是 OCR 或完整 PDF 保真工具。

**适用／不适用：** 适用于可可信确认正反扫描方向的本地普通扫描 PDF；不处理签名、加密、表单或不明页序。

## 导入与启用

1. 下载上面整个专家 ZIP。WorkBuddy「专家·技能·连接器 → 专家」若有本地专家导入入口，用该 ZIP；若没有入口，先本地解包测试，不要当普通 Skill 上传。不需要为测试提审。
2. 使用 Python 3.10+，在用户许可的独立环境安装固定 pypdf：`python3 -m pip install pypdf==7.4.1`。若环境已有该版本则无需安装。后续执行不联网，不需要账号、API 或管理员；不擅自安装。

## 直接复制的合成示例

试用提示词：「用内置的正面和倒序背面样例装订，给我 PDF 和逐页来源，不改原件。」结果应为 6 页，页面上依次可读 PAGE 1–6。

真实材料：「正面从首张开始，背面从末张倒着扫描。我已经选好了两个 PDF，请按倒序背面方案装订，保留原件，生成新的 PDF 和页序表。」专家确认空白输出目录后执行。如果不知道背面方向，它应询问。只有你确认最后一张没扫背面，才允许正面多一页。

## 本地验收

解压后进入 `duplex-scan-assembler/skills/duplex-scan-core`。将以下命令中的输出目录替换成自己电脑上已有父目录下尚未存在的绝对路径。

```sh
python3 -I -B scripts/assemble.py --demo --output-dir "/已有父目录/新演示结果"
python3 -I -B scripts/assemble.py --front "/本地/正面.pdf" --back "/本地/背面.pdf" --back-order descending --output-dir "/已有父目录/新装订结果"
```

Windows 用相同参数与本地绝对路径（例如 `C:\\Documents\\新装订结果`），用实际安装依赖的 Python 解释器运行。背面若从首张扫到末张，把 descending 改 ascending。明确末张缺背面才附上 `--allow-unpaired-front`。

输出 `assembled.pdf` 为新装订件，`mapping.json` 为 1 起算输出页码、纸张号、正/背来源和源页码，以及输入输出指纹。页数、页面边框、旋转、比例经过脚本核验；**实际页序是否与你原稿一致须人工确认**。空白页保留，未配对的末张只记不补造；源文件不需要交给其他网站。

仅可信普通扫描件，两份各 1–500 页、各不超过 48 MiB，输出 ≤128 MiB；视情况有 90 秒工作进程超时。拒绝加密、签名、注释、表单、书签、已识别的交互或嵌入附件等结构，不能视作安全检测或签章保全。无全文件原样重写、OCR、扫描页自动纠正、签章完整性或任意 PDF 保真保证，也不外发、上传和打印。原件中 PDF 文档级元数据不被复制；页面本身仍可能包含私人内容。

## 验证范围

 最终 ZIP 在 Linux Python 3.12/3.13 各 40 项合成验收，合成文字页及图像扫描页能用 Poppler 逐页比对；桌面 WorkBuddy、实际扫描设备、Windows/macOS 未测，未提审/未发布。[可执行测试](../../tools/qa/duplex-scan-assembler/verify.py)。

## 上架资料

[角色、分类、显示描述、头像与待核字段](../../tools/listing/duplex-scan-assembler.md)。
