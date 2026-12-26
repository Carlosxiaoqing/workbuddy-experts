# 20 个候选专家的构建和复测

[候选包清单](metadata.json)记录了 11 个企业更新、9 个个人办公工具的来源版本、展示名、描述、标签、试用提示和 SHA-256。`file` 相对仓库的 [candidates 目录](../../../candidates/)，保留企业版、个人版子目录。ZIP 文件名使用「中文展示名-版本-企业版.zip」或「中文展示名-版本-个人版.zip」，包内目录和英文标识保持不变。清单仅记录本地构建和校验，不能据此判断平台审核或发布状态。

## 快速核验

在仓库根目录使用 Python 3.10 以上版本。此命令只用标准库，读取归档、检查指纹、路径、账号分组、展示字段与内部入口，不执行包内脚本。

```sh
python3 -IB tools/candidates/experts/verify.py
```

## 重建和完整回归

企业版保留原有标识。构建器以 [版本索引](../../../index.json) 中登记的原 ZIP、[文案草稿](../../listing/search-drafts.json) 和 [企业补充字段](copy.json) 为输入。个人版以 [独立产品说明](personal.json)、[脚本公共部分](common.py)、[各场景处理逻辑](scenarios/)、[入口模板](personal.py) 和 [图标绘制代码](icons.py) 生成新产品。构建时按原档指纹检查基线，避免从更新后的版本重复加号。

```sh
python3 -IB tools/candidates/experts/build.py
python3 -IB tools/candidates/experts/verify.py --full
```

- 第一条在内存重建并逐字节对比仓库中的成品。需要另外保留构建产物时，附加 `--out` 和尚不存在的目录。基线更新后，可用 `--repo` 指定满足清单中 `source_sha256` 的历史仓库快照。
- 第二条包括第一条，还从最终包运行 [企业示例](smoke.py)、[个人测试](test_personal.py) 和 [复习卡交互检查](check-cards.cjs)。请仅对信任的归档执行。运行时在自动清理的独立目录中生成示例，不操作登录账号或真实日历。
- 构建环境使用 Python 3.11.9、PyYAML 6.0.3、Pillow 13.0.0、zlib 1.2.12。渲染与压缩依赖版本不同可能改变字节。所需 Python 包见 [requirements.txt](requirements.txt)。交互检查使用 Node.js 及其内置模块。
- 完整测试中，旧版扫描合并脚本要求 pypdf 7.4.1。请把环境变量 `DUPLEX_PYTHON` 指向单独安装该版本的 Python。其余文档测试使用 pypdf 7.4.2，可选变量 `DOCUMENT_PYTHON` 指向有相应文档依赖的 Python。未指定时两个变量均默认使用当前解释器。
- 若本机有 WorkBuddy 随附的专家校验器，可将 `WORKBUDDY_EXPERT_VALIDATOR` 指向 `validate_expert.py`，构建器会使用临时配置目录调用它。未设置时只运行仓库检查，不将其视为客户端校验结果。

## 2026-12-26 本地复测结果

| 检查 | 结果 |
|---|---|
| 归档重建、逐字节比较及 WorkBuddy 随附校验器 | 20 份通过 |
| 企业离线案例 | 11 个入口通过，其中项目任务拆解的包内测试共 38 项 |
| 个人办公工具 | 9 个入口共 47 项通过，覆盖独立输入、演示、异常输入和避免覆盖 |
| 复习卡交互 | Node.js 模拟页面元素，翻面、只练未掌握、重新开始通过 |

个人工具分别输出今日任务计划、阶梯采购试算、笔记关系图、双面小册子、分笔核销明细、销售目标看板、文件收件核验、日历提醒和文献复习卡。打印机走纸、实际日历导入、WorkBuddy 会话内召唤和平台审核需另行核实。
