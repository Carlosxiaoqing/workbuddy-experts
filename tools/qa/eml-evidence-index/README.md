# 本地 EML 邮件清点 · 验收

这是一份本地文件清点 Skill，不是「材料收集与整理专家」的邮箱接入/正文提取功能。可证实的需求：[Microsoft Outlook 官方 EML 导出](https://support.microsoft.com/en-us/outlook/mail/save-an-outlook-message-as-a-eml-file-a-pdf-file-or-as-a-draft)用于把已有邮件存成文件；[WorkBuddy 官方 QQ 邮箱连接器](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Connector)是授权收发/搜索，与这批不接账号的已导出文件不同。官方技能页说明客户端展示安装、使用量，但未读到本场景可核的安装数字，不称热门。

## 复跑最终归档件

从**本仓库根目录**运行，Python 3.10+，只用标准库。

```sh
python3 -I -B tools/qa/eml-evidence-index/verify_inventory.py
```

测试会解压 [真实发行 ZIP](../../skills/eml-evidence-index/eml-evidence-index-1.0.1.zip) 到隔离临时目录，调用实际入口，不读真实邮件，不通过邮件连接器。应见 36 项与 `OK`（无符号链接创建权限的机器可能跳过那一项）。用例包括默认隐私以及选启日期 UTC、相同 Message-ID 不同原件、多个回复候选、缺件和循环、非 EML、2 类路径误用、限量、异常附件与边界。

## 单独试用

先把本 **Skill** ZIP 解压到独立测试目录。将路径换成本地位置；父目录存在且新结果目录未存在，Windows 可用已有 Python。

```sh
python3 -I -B "/解压目录/eml-evidence-index/scripts/inventory.py" --demo --output-dir "/测试父目录/eml-demo"
```

真实导出件用重复的 `--file "/本地路径/指定.eml"` 代替 `--demo`。默认不输出日期，有明确用途才加 `--include-day`。参考 [权限与格式](privacy.md)。合成输入：[询价](samples/demo-inquiry.eml) · [回复](samples/demo-reply.eml) · [转发](samples/demo-forward.eml) · [缺 MIME 结束](samples/demo-partial.eml)。E005 是再次提交的同一输入。输出应与 [Markdown](expected/inventory.md) / [JSON](expected/inventory.json) 一致。

## 桌面验收（尚未实测）

按 [相邻说明](../../skills/eml-evidence-index/README.md) 导入后先只跑内置样例。检查生成的报告中 E002 → E001、E003 的 `1.2.1.2`、E004 边界提示和 E005 去重；确认没有附件文件输出，没有账号授权提示、真实邮件上传或无关文件访问。最后可另测一个使用者自己生成的无敏感 EML；真实性和法律判断不在验收项内。桌面没测、未提审、未发布。

本次修复另有[两版日期 benchmark、原始用例及两种 Python 结果](date-benchmark/README.md)。
