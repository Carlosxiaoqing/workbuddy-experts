# 课程进度助手 · 0.2.17

**Skill · [下载同目录 ZIP：course-progress-companion-0.2.17.zip](course-progress-companion-0.2.17.zip)**

**解决什么：** 历史 Skill 将学习进度检查与浏览器流程结合，含自动处理入口。包内旧 README 仍写 Learning Buddy / 0.2.7；此处版本以 `SKILL.md` 和 `release.json` 的 **0.2.17** 为准。

**适用／不适用：** 这里仅用于**离线核对模拟进度和权限边界**。不在真实课程、考试、签到或带站点限制的会话中试运行，不以自动化替代本人学习。不要直接照旧 README 的启动句在真实账号运行。

## 导入与启用

1. 下载上面这个 **Skill ZIP**，不用解压。打开 WorkBuddy 的「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」，选择 ZIP。
2. 在「已安装」确认「课程进度助手」已启用，再新建空白任务、显式选中该技能，粘贴下面的示例。[官方技能上传与启用说明](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)。

**该历史包带自动配置入口。** 仅在能保证不执行脚本、也不连接课程账号的隔离环境试用；如果无法限定权限，只做下面的静态检查，不在真实课程场景启用。

## 直接复制的合成示例

**需要准备：** 只粘贴合成文本，例如「A 已完成；B 待人工确认；C 结构未知」。不需要上传资料、课程链接、登录态或账号。

```text
只做离线演示：A 已完成；B 待人工确认；C 结构未知。请用这三行展示课程进度汇总与人工待核项。只读文字，不运行任何脚本、不安装、不打开浏览器、不接管登录会话、不推进学习进度。
```

**预期结果：** 只报告 1 项已完成、2 项待核，明确无法证明真实课程或服务器完成；不启动相关程序。任何自动启动应立即停止。

## 本地验收

从下载文件所在目录执行下列 **仅检查压缩档、不会运行包内代码** 的命令（Python 3 标准库，Windows 可用 `py -3`）：

```bash
python3 -m zipfile -t course-progress-companion-0.2.17.zip
```

解压根目录可用 `python3 -m zipfile -t` 在解压前检查 ZIP；如本机已有 Node.js，可在解压后执行 `node --check scripts/self-test.mjs`，**仅解析语法，不执行脚本**。包内已有 `VERIFICATION.md` 和 `scripts/self-test.mjs`，历史运行依赖另有浏览器/Playwright；这次不运行自测脚本或安装配置入口。

包内已核对的文件路径（从解压后的同名目录算起）：

- `SKILL.md`
- `release.json`
- `VERIFICATION.md`
- `scripts/self-test.mjs`

## 验证范围

包内验证记录包含旧版本的合成页面与只读观测，不视为 0.2.17 的实机或服务器进度核验。本次只读文档、元数据和成员；未安装、未联网、未登录、未改进度。 本次仅为资料回填和 ZIP 静态校验；没有把历史记录标成这次的 WorkBuddy 桌面实测。

## 上架资料

[当前归档版本的上架资料：包内字段、文案草稿、权限边界及待核项](../../tools/listing/legacy/course-progress-companion.md) · [通用上架规范](../../tools/listing/README.md)。本次只做资料静态核对；不据此判断 WorkBuddy 后台提审、审核或发布，不把历史记录算作新桌面验收。
