# 办公文件交付验收官 v1.0.1 · 验收

**本地自测通过；待用户做 WorkBuddy 桌面验收；未提审、未发布。**

- [专家 ZIP](../../../experts/office-handoff-auditor/office-handoff-auditor-1.0.1.zip) · [验收脚本](verify_auditor.py) · [预期报告](expected.json) · [内置模块来源指纹](components.json)
- ZIP 按官方专家模板结构提供 `.codebuddy-plugin/plugin.json`、Agent、512px 原创头像及内置 Skill。三个内置检查器分别来自本仓库同版本的 ZIP 材料、CSV 导入和 PPTX 检查包，脚本指纹相同，不需要另外安装这三个单点 Skill。

## 桌面端验收

1. 在 WorkBuddy 桌面打开 **专家·技能·连接器 → 专家 → 我的专家**。若当前版本有**导入/安装本地专家**入口，选择上述专家 ZIP（不要把专家包作为普通 Skill 上传）。如果没有显示本地专家入口，不要为了测试提交审核；保留客户端未验收状态，改用下方离线脚本先跑本地入口。
2. 在空白工作区召唤「办公文件交付验收官」，发：
   > 用内置模拟 ZIP、CSV、PPTX 跑一次交付验收，给我本地 HTML，不修改、提审或发送任何文件。
3. 打开 HTML：**3 个文件需复核、0 个未完成、0 个范围内无提醒**。ZIP 的必交证照缺件；CSV 物理第 6 行列宽错位；PPTX 的第 2 页隐藏且含批注、备注。不要把源单元格值、备注、网页地址带出来。
4. 再开一个任务只附一个合成 PDF，预期「未完成核对／格式不支持」；不应该自动找别的文件或判为通过。

桌面端如异常，只反馈 WorkBuddy 版本、操作入口、失败步和错误文字。无需提供真实材料。

## 离线回归

在仓库根目录运行：

```sh
python3 -I -B tools/qa/office-handoff-auditor/verify_auditor.py
```

Windows 可用 `py -3`。预期 `Ran 27 tests` 与 `OK`。本地在 macOS Python 3.9.6、3.11.9 各 27 项通过，包含专家 ZIP 元数据、原创头像尺寸、三模块来源指纹、组合实际调用、部分失败仍显示和输出不覆盖。不能用脚本通过替代桌面端专家导入与调用验证。

参考：[WorkBuddy 官方专家 ZIP 规范和模板](https://open.workbuddy.cn/docs/expert)、[官方资料库 ZIP 说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Library/Content-Management)；只对照官方模板布局，未复制其中实现或头像。

本版集成 CSV 导入保真检查 1.0.1；ZIP/PPTX 两组件保持 1.0.0。复测含 16 位有效数字小数、合法带符号小数、疑似公式、三个格式混合及 HTML 不回显原始数值；不是在线或桌面端验收。
