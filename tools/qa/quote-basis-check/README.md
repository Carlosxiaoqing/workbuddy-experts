# 采购报价口径核对 v1.0.0 · 验收

**当前状态：本地自测已通过，WorkBuddy 桌面端由用户验收，尚未在市场提审或发布。**

- [技能 ZIP](../../../skills/quote-basis-check/quote-basis-check-1.0.0.zip)（使用原始 ZIP 导入）
- [模拟输入](demo.csv) / [预期结果](expected.json) / [自动验收脚本](verify_quote.py)
- ZIP 的 SHA-256：`02e10569d43b98f8e6f22f02aae2644affaf6c319125268a4fd8d0709f8b8a39`

## A. 在 WorkBuddy 桌面端验收

1. 下载上方 ZIP。在 WorkBuddy 左侧进入 **专家·技能·连接器 → 技能 → 添加技能 → 上传技能**，选这个 ZIP。检查“已安装”中显示 **采购报价口径核对** 且启用。不要点市场提审。
2. 在一个空白测试文件夹新建任务，显式选择“采购报价口径核对”。使用本机已有的 Python 3.9+，不需要安装第三方库或提供密钥。发这句话：
   > 使用「采购报价口径核对」内置的模拟报价，实际执行脚本并输出本地 HTML。不要联网、发信或修改源表。
3. 打开任务生成的 HTML，而不只是看聊天摘要。通过标准：
   - 5 行报价、2 项物料、1 项待核。
   - A-01：乙最低 **CNY 1,090.00**；甲 **1,137.40**，高 **47.40**；丙 **1,105.00**。
   - B-02：**不排名**。原表第 5 行显示缺税率、起订量高于需求；不能把缺税率当成 0。
   - 页面可展开原始报价字段，脚注有文件名与源文件 SHA-256。内置样例无真实报价。
4. 再用一个**未附文件**的新任务选中该技能，发“核对我的采购报价”。应提示提供报价表或给出字段示例，不该编出报价或在其他目录搜索。两个任务都通过才算客户端验收通过。

如果导入失败、技能没被调用或文件不符，只需回报 **WorkBuddy 版本 / 系统 / 失败步骤 / 错误文字**；不要上传真实采购表、密钥或含敏感信息的截图。没通过前，保持状态“待 WorkBuddy 桌面验收”。

## B. 可选：从仓库运行离线验收

在仓库根目录：

```sh
python3 -I -B tools/qa/quote-basis-check/verify_quote.py
```

Windows 可用 `py -3` 替代 `python3`。脚本校验发布包 SHA-256，解压到临时目录，逐项调用 ZIP 内的真实入口。预期 `Ran 45 tests`、`OK`，不改仓库文件。Mac Python 3.9.6 与 3.11.9 各通过 45 项，覆盖含税换算、运费、重复报价、跨币种拒绝、公式和坏表拒绝、安全转义及源件不改动；这不等于 WorkBuddy 已导入或已运行。

参考：[WorkBuddy 技能规范](https://open.workbuddy.cn/docs/skill) / [桌面端上传技能](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market#%E4%B8%8A%E4%BC%A0%E6%8A%80%E8%83%BD) / [WorkBuddy 采购案例](https://www.workbuddy.cn/enterprise/solutions/role-supplychain)。
