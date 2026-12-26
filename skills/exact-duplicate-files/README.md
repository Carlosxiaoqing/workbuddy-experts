# 同内容重复文件定位 · 1.0.0

> 不单独提报。请使用 [文件查重、改名与分类整理](../../skills/rename-plan-preflight/README.md)。此处保留历史验收资料。

**Skill · [下载同级 ZIP：exact-duplicate-files-1.0.0.zip](exact-duplicate-files-1.0.0.zip)** · [演示报告预览](../../tools/qa/exact-duplicate-files/expected/report.md)

**解决什么：** 找出资料备份、收集和交接中真正内容相同的文件，不把同名、同大小误认为重复，不把同一文件的额外路径当成新的副本。

**适用／不适用：** 已知的本地普通文件（明确清单，最多 512 项、总计 2 GiB 独立文件内容）。不搜索未选择目录、网盘或整块硬盘，不自动清理、改名、移动或转为硬链接，不识别近似图片或不同编码下语义相同的文件。只读核对原件，报告仅写到新的本地目录。

## 导入与启用

1. 下载此处独立 Skill ZIP。在 WorkBuddy 「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」选择此包。确认已安装后开新任务；桌面实际入口尚未在本项目验证。[官方技能市场说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) · [官方技能格式](https://open.workbuddy.cn/docs/skill)。
2. 本地 Python 3.10+ 标准库即可，不自动安装第三方库，不要求联网、账号或凭证。处理自己有权读取的、暂停写入与同步的本地文件；明确允许读取所选文件即为本工具边界。

## 直接复制的合成示例

召唤：

```text
使用「同内容重复文件定位」跑内置演示，只写新的本地核对报告。
按编号告诉我：哪些独立文件内容完全一样，哪些只是同一个文件的另一个入口，哪些尚未核对。不删除或移动任何原件。
```

**预期结果：** 6 个入口中 2 个独立文件内容一致，同属 G0001（F0001/F0003）；F0002 同大小但内容不同，F0004 是空文件；F0005 是 F0001 的重复入口，不是独立副本；F0006 缺失待核。覆盖 partial。

实际任务示例：

```text
请只核对我确认的本地文件根和清单，不扫描其他目录。找完全相同的文件组，保留未核实项。
报告不写文件名与路径，编号按原清单顺序。不要删除任何文件或估算可释放空间。
```

正式任务须预先明确本地根目录、用户确认的相对路径 JSON 和根之外新报告目录；见 ZIP 内 references/schema.md 或[完整说明](../../tools/qa/exact-duplicate-files/README.md)。

## 本地验收

完整仓库根目录中：

```sh
python3 -I -B tools/qa/exact-duplicate-files/verify_duplicate.py
```

只下载 ZIP 时，解包后进入同名根目录，使用：

```sh
python3 -I -B scripts/find.py --demo --output-dir "/已有父目录/尚不存在的测试报告目录"
```

Windows 将解释器改为 `py -3` 或实际 Python 版本，路径改成真实绝对路径；避免 UNC/动态同步盘。请见[验收脚本和详细预期](../../tools/qa/exact-duplicate-files/README.md)。

## 验证范围

最终 ZIP 在 Linux Python 3.12/3.13 各 31 项合成验收通过（27 个实际 CLI 及 4 个抽取自终包的定点异常注入；覆盖同名异内容、同尺寸异内容、零/短文件、跨块完整比较、重复路径与硬链接、链接/特殊文件拒绝、隐私、输出安全、同哈希异字节与并发变化、随机字节组对照、无网络审计）。**WorkBuddy 桌面未测、Windows/macOS 未实机测试、未提审/未发布。** 本地文件读取可能由系统自动更新访问时间，不保证锁定快照。

## 上架资料

[中英文名称、角色、类目建议、权限、例句、原创图标与待核字段](../../tools/listing/exact-duplicate-files.md)。
