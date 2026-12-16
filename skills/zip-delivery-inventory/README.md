# ZIP 材料齐套核对 · 1.0.0

**Skill · [下载同目录 ZIP：zip-delivery-inventory-1.0.0.zip](zip-delivery-inventory-1.0.0.zip)**

**解决什么：** 将一份交付 ZIP 和必交清单核对，找缺件、零字节、路径名称不符及重复附件，不把内容解压到磁盘。

**适用／不适用：** 适合采购、交接包和归档盘点；不检查业务附件正文、不递归打开嵌套压缩包，不做病毒或合规扫描。

## 导入与启用

1. 下载上面这个 **Skill ZIP**，不用解压。打开 WorkBuddy 的「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择 ZIP。
2. 在「已安装」确认「ZIP 材料齐套核对」已启用，再新建空白任务、显式选中该技能，粘贴下面的示例。[官方技能上传与启用说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)。

## 直接复制的合成示例

**需要准备：** 普通 ZIP 及可选的 UTF-8 TXT 清单（一行一个包内相对路径）。只给 ZIP 时可清点，不能判定齐套。

```text
使用「ZIP 材料齐套核对」跑内置模拟 ZIP 和必交清单，实际输出本地 HTML。列出缺件、空件、重复和文件名差异，不解压到磁盘、不外发。
```

**预期结果：** 5 个文件、3 个需核条目、1 组重复。证照缺失、合同草稿空白、审批文件名的扩展名大小写不一致。

## 本地验收

进入**本仓库根目录**（应看见 `index.json` 与 `tools/`），使用本机 Python **3.9+**，无需安装第三方库。Windows 可把 `python3` 换成 `py -3`。只有单个下载的 ZIP 时，先[下载完整仓库](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)或克隆，再运行：

```bash
python3 -I -B tools/qa/zip-delivery-inventory/verify_inventory.py
```

应看到 `Ran 25 tests` 与 `OK`。脚本解压仓库中对应的实际 ZIP 到临时目录，用合成数据调用。见[自测脚本](../../tools/qa/zip-delivery-inventory/verify_inventory.py) / [完整验收指南](../../tools/qa/zip-delivery-inventory/README.md) / [模拟 ZIP 生成器](../../tools/qa/zip-delivery-inventory/fixture.py) / [必交清单](../../tools/qa/zip-delivery-inventory/required.txt) / [预期报告](../../tools/qa/zip-delivery-inventory/expected.json)。

## 验证范围

原交付记录：macOS Python 3.9.6 和 3.11.9 分别通过 25 项合成自测。**未实测 WorkBuddy 桌面导入与召唤**；本次核对相邻说明、测试入口、链接与原 ZIP 指纹，不代表市场审核或发布。

## 上架资料

[该版本上架资料与原始分类](../../tools/listing/zip-delivery-inventory.md)。目录已收录，不等同市场审核或发布。
