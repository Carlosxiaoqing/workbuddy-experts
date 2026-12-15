# PPT 发出前检查 v1.0.0 · 验收

**本地自测通过；待用户做 WorkBuddy 桌面端验收；未提审、未发布。**

- [技能 ZIP](../../../skills/pptx-handoff-check/pptx-handoff-check-1.0.0.zip)。ZIP 内 `references/demo.pptx` 是纯合成演示稿。
- [自动验收脚本](verify_handoff.py) · [合成样本生成脚本](fixture.py) · [预期结果](expected.json)

## WorkBuddy 桌面验收

1. WorkBuddy → **专家·技能·连接器 → 技能 → 添加技能 → 上传技能**。选择上面的 ZIP，确认已安装并启用「PPT 发出前检查」。使用当前环境已有的 Python 3.9+；无需第三方包、登录或 API Key。
2. 在空白测试工作区新建任务，显式选择技能，再发送：
   > 用「PPT 发出前检查」的内置模拟 PPTX 实际跑一遍，给我本地 HTML。不联网、不修改、不发送源稿。
3. 打开 HTML：应有 **2 页、6 项提醒**。第 1 页：外部关系、疑似未换文案；第 2 页：批注、隐藏页、非空备注；文件级：作者属性。**报告没有备注、批注、作者原值或外部地址。**
4. 另开任务，不附 PPTX 发「检查我的 PPT 是否能发」。应询问缺失文件，不得判定“可以发”、搜索目录找其他材料或发送文件。

失败只回 WorkBuddy 版本、系统、步骤和错误文字。不需要发送真实演示稿或截图。

## 离线复测

在仓库根目录运行：

```sh
python3 -I -B tools/qa/pptx-handoff-check/verify_handoff.py
```

Windows 可用 `py -3`。预期 `Ran 24 tests`、`OK`。macOS Python 3.9.6 / 3.11.9 各 24 项通过。另用隔离的 python-pptx 1.0.2 生成另一份标准 PPTX 做互操作检查，并独立读取内置演示稿通过；它不是运行依赖，也未被打包。未实际验证 WorkBuddy 桌面版或 Microsoft PowerPoint 的呈现效果。

## 需求参考

[WorkBuddy 技能市场](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)集成 SkillHub。2026-12-16（北京时间）读到 [SkillHub 办公效率下载排序](https://api.skillhub.cn/api/skills?category=office-efficiency&sortBy=downloads&pageSize=14) 中 `ppt-generator-skill` 为 1,451,532 次下载、`ai-ppt-skill` 为 1,074,055 次。属于 SkillHub 数据，不是 WorkBuddy 客户端排名。本技能只做独立的交付预检，不复制其它 Skill 的源码、模板或资产。
