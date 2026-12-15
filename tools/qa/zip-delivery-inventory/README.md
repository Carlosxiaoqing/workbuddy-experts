# ZIP 材料齐套核对 v1.0.0 · 验收

**本地自测通过；待用户做 WorkBuddy 桌面验收；未提审、未发布。**

- [技能 ZIP](../../../skills/zip-delivery-inventory/zip-delivery-inventory-1.0.0.zip)
- [模拟必交清单](required.txt) · [模拟 ZIP 生成脚本](fixture.py) · [预期结果](expected.json) · [自动验收脚本](verify_inventory.py)

## WorkBuddy 桌面验收

1. 在空白工作区，打开 **专家·技能·连接器 → 技能 → 添加技能 → 上传技能**，选上面的技能 ZIP。启用「ZIP 材料齐套核对」。使用系统已有的 Python 3.9+，不安装第三方库。
2. 新建任务，显式选中技能，发送：
   > 用「ZIP 材料齐套核对」的内置模拟 ZIP 和必交清单实际跑一次，给我本地 HTML；不解压到磁盘、不拆子包、不外发。
3. 核对报告：**5 个文件、3 个需核条目、1 组字节重复**。必交清单里「说明」找到、「报价表」与复件重复、「合同草稿」为空、「审批」实际文件名为大写扩展名「.TXT」、「资质/证照.txt」缺件。报告只能生成在任务目录，不应产生拆出来的文件。
4. 再用同一模拟 ZIP，但告诉技能不提供必交清单。它应只盘点，清楚说明不能判断齐套。保留源 ZIP 不变。

若失败，只需反馈系统、WorkBuddy 版本、步骤与错误。不要发送真实投标资料。

## 离线复测

在仓库根目录运行：

```sh
python3 -I -B tools/qa/zip-delivery-inventory/verify_inventory.py
```

Windows 可用 `py -3`。预期 `Ran 25 tests`、`OK`。Mac Python 3.9.6 / 3.11.9 各 25 项通过，含大小写和 Unicode 名称、必交匹配、空件、重复、嵌套包、限额及报告不覆盖。校验不是病毒扫描、OCR 或业务内容审核。

需求依据：[WorkBuddy 官方资料库文档](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Library/Content-Management)明确 ZIP 以普通文件保留，不能直接预览内部。2026-12-16（北京时间）[SkillHub 公共检索](https://api.skillhub.cn/api/skills?keyword=%E5%8E%8B%E7%BC%A9%E5%8C%85&category=office-efficiency&sortBy=score&pageSize=5)中相邻的文件整理技能 `file-organizer` 有 45,179 下载，但更直接的 `archive-manager` 仅 219 下载。这不是热门爆款判断，优先处理真实交付核对需求。
