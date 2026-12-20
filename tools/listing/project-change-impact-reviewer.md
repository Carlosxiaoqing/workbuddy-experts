# 项目变更影响核对专家 · WorkBuddy 上架资料

**本地自测通过；WorkBuddy 桌面未测；未提审/未发布。** 下表是可填写资料，不是后台实测。

| 字段 | 内容 |
|---|---|
| 类型、版本 | Expert · project-change-impact-reviewer · 1.0.0 |
| 名称（中/英） | 项目变更影响核对专家 / Project Change Impact Reviewer |
| 职业（中/英） | 项目变更评审与依赖复核 / Project Change and Dependency Review |
| 行业分类 | `10-ProjectQuality`（项目质量），已写进专家包。 |
| 服务类目 | 工具 → 办公（建议，实际情况按主体后台）。 |
| 适用角色与行业 | 项目负责人、交付、质检以及运营；跨行业变更评审。 |
| 触发语 | 项目变更影响、上游和下游、改了这项谁需要复验。 |
| 输入与输出 | 已确认本地脱敏任务和依赖 JSON → 本地 Markdown、JSON；无外部接口。 |
| 权限 | Python 3.10+；只读指定文件、只写新目录，不扫工作区、不进项目、不改动任务或排期。 |
| 头像及素材 | [原创 512×512 PNG](assets/project-change-impact-reviewer.png)，与包内同字节；[合成报告](../qa/project-change-impact-reviewer/expected/impact-review.md)，不冒充后台截图；封面或额外字段待核。 |
| 验收 | 最终 ZIP 36 项全过，桌面、企业账号及真实项目均未验证。 |

**中文短描述**：用已确认的任务依赖梳理项目改动的直接与间接影响，列出证据路径和待核缺口，不改项目或自动排期。

**英文短描述**：Trace documented task dependencies for project changes, separating direct, indirect and unverified effects without editing the project.

**长描述**：用已确认的脱敏项目台账核对一项改动。基于有方向的任务依赖，分别追溯确认的直接与间接下游、待核影响和上游条件，并列缺登记、冲突、循环和逐边来源。只生成本地报告，不改变真实任务、排期、人员或审批，不把无已知路径认成无影响。

## 快速提示

1. 跑内置项目台账，分开直接、间接和待核影响，给我每条依赖出处和评审清单。
2. 用我确认的这份任务清单核对拟改项；不要把上游或没有登记的任务算成已确认受影响。
3. 检查本轮变更是否有依赖冲突、循环或缺登记；只出本地清单，不修改任务和日期。

标签：项目变更、依赖影响、评审清单。初始提示等于第 1 条。

- [专家 ZIP](../../experts/project-change-impact-reviewer/project-change-impact-reviewer-1.0.0.zip)
- [中文使用说明](../../experts/project-change-impact-reviewer/README.md)
- [验收及合成样例](../qa/project-change-impact-reviewer/README.md)
- [上架规范总表](README.md)
