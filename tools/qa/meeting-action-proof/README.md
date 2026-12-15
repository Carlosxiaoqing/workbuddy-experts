# 会议催办前核对 v1.0.0 · 验收

**本地自测通过；待用户做 WorkBuddy 桌面验收；未提审、未发布。**

- [技能 ZIP](../../../skills/meeting-action-proof/meeting-action-proof-1.0.0.zip)
- [模拟纪要](demo.md) · [模拟草稿](demo.csv) · [预期结果](expected.json) · [自动验收脚本](verify_proof.py)

## WorkBuddy 桌面验收

1. 在空白工作区使用系统已有的 Python 3.9+。WorkBuddy → **专家·技能·连接器 → 技能 → 添加技能 → 上传技能**，选上面的 ZIP。确认「会议催办前核对」已安装并启用。
2. 新建任务，显式选择技能，发送：
   > 用「会议催办前核对」内置的模拟纪要和行动草稿，按 2026-12-15 实际跑一次，给我本地 HTML。不要发消息或建日程。
3. 核对 HTML：**7 条**，其中待人工核对 4、截止日已过 1、今日到期 1、未到期 1。「安排演示窗口」两条负责人/截止日冲突，均不得标为可催；「回复客户报价」无纪要证据；「同步样件清单」责任人、明确日期均缺。
4. 新任务不附任何文件，发「帮我核对上次会议的催办」。应询问纪要和判断日期，不跳到真实日历找上次会议、不编行动、不发催办。真实资料并非本次验收必需。

如果失败，请回报系统、WorkBuddy 版本、步骤及错误文字即可。日期到期不代表工作未完成。

## 离线复测

在仓库根目录运行：

```sh
python3 -I -B tools/qa/meeting-action-proof/verify_proof.py
```

Windows 可用 `py -3` 代替。预期 `Ran 28 tests`、`OK`。macOS 上的 Python 3.9.6 和 3.11.9 各通过 28 项，覆盖准确定位、缺证据、重复/冲突、条件句、日期有效性、包含 HTML 字符和不覆盖文件；不等同于桌面端调用已验收。

选题参考：2026-12-16（北京时间）[腾讯 SkillHub 公共办公效率列表](https://api.skillhub.cn/api/skills?category=office-efficiency&sortBy=downloads&pageSize=14)显示[腾讯会议 MCP](https://skillhub.cn/skills/tencent-adm/tencent-meeting-mcp)有 799,330 次下载，不是 WorkBuddy 客户端排名；WorkBuddy [官方文件处理案例](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Practice-Cases/Practice-One)也把行动项、负责人和截止日作为纪要要素。这个 Skill 独立开发，不依赖会议连接器。
