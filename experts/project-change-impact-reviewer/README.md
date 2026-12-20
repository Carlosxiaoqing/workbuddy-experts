# 项目变更影响核对专家 · 1.0.0

**Expert · [下载同目录 ZIP：project-change-impact-reviewer-1.0.0.zip](project-change-impact-reviewer-1.0.0.zip)** · [合成结果](../../tools/qa/project-change-impact-reviewer/expected/impact-review.md)

**解决什么：** 改一个任务前，用已有依赖台账分出已确认的直接和间接下游、待核影响、断点与循环。每项能回到哪一条依赖的出处，并单列上游需核实的条件。

**适用／不适用：** 适合交付范围变更、报表替换和跨组评审；不同于把未知需求拆成新任务的「需求梳理」。只核已登记的依赖，不猜关系、不做关键路径或延期预算、不改看板、不给审批或发送消息。

## 导入与启用

1. 下载**专家 ZIP**。在 WorkBuddy「专家·技能·连接器 → 专家 → 我的专家」，仅当本机版本实际显示专家本地导入入口才可用它选择 ZIP。没有入口时直接跑下面的本地验收。不要用「添加技能」、市场提审或企业能力启用代替个人 Expert 导入。参见 [官方专家中心](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Expert-Center) / [官方专家包格式](https://open.workbuddy.cn/docs/expert)。
2. 在空白测试任务召唤专家，运行需要 Python 3.10+（无额外库）。真实任务先明确缩小范围、变更任务、前置与后续方向、每条证据位置。脚本接受一份经过确认的脱敏本地 JSON，其他材料只在用户明确指定时用于人工确认，不主动读取项目或第三方平台。

## 直接复制的合成示例

**需要准备：** 无。包内有 [合成台账](../../tools/qa/project-change-impact-reviewer/samples/demo-plan.json)，不登录账号、不上传文件，主体或平台状态不参与。

```text
召唤「项目变更影响核对专家」，跑内置合成项目。分开直接和间接影响、待核关系、上游核实与缺记录项；输出 impact-review.md 和 impact.json 到新的本地目录。不要改项目、登录、发送或排期。
```

**预期结果：** 模板变更直接涉及 T-EXPORT，间接涉及冻结的 T-QA；T-GUIDE 和 T-READY 只能列待核；T-LEGACY 不在清单，不猜补；T-SCOPE 是上游核实项，不算下游。结果按路径附证据，未发现路径不等于无影响。

## 本地验收

从**完整仓库根目录**执行，Python 3.10+、仅标准库。仅下载 ZIP 时先 [下载整仓](https://github.com/Carlosxiaoqing/workbuddy-experts/archive/refs/heads/main.zip)；Windows 可用已配置的 `py -3`。

```sh
python3 -I -B tools/qa/project-change-impact-reviewer/verify_impact.py
```

应看到 36 项和 OK。见 [验收步骤和桌面范围](../../tools/qa/project-change-impact-reviewer/README.md)、[字段规范](../../tools/qa/project-change-impact-reviewer/schema.md)、[预期 JSON](../../tools/qa/project-change-impact-reviewer/expected/impact.json)。报告不覆盖原档。

## 验证范围

最终 ZIP 在 Linux Python 3.12.16 实跑 36 项合成测试含两类循环、冲突、缺项、分支方向、独立同类图对照、400 节点长链、不覆盖和隐私。**未实测 WorkBuddy 桌面或真实账号，包括企业功能启用；未提审、未发布。** 不触网、不调连接器。流程能核对资料，不能保证实际进度或是批准。

## 上架资料

[中英文名、描述、项目质量类目、角色、权限、头像和提示语](../../tools/listing/project-change-impact-reviewer.md)，分类和实际后台状态分开。
