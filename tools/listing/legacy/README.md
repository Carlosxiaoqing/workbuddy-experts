# 历史包上架资料

这些是已归档包的**静态字段和可填写文案**，不是上架就绪清单，也不代表已经提审、通过或发布。上架资料本身不运行包；后续迭代的版本和离线测试见各卡。双账号项分别核实各包，不能跨用版本。

8 个资产目录，10 份 ZIP。正式后台字段、主体资质、账号权限、素材使用权和 WorkBuddy 运行均未核实。

| 资产 | 归档版本 | 资料 |
|---|---|---|
| 小游戏制作专家 | 3.2.0（个人） / 3.2.0（企业） | [填写草稿和静态差距](game-production-expert-preview.md) |
| Skill 推广（小红薯小工具运营专家） | 1.5.9 | [填写草稿和静态差距](xhs-tool-promoter.md) |
| 盘后复盘官（A股盘后复盘解读师） | 1.2.1 | [填写草稿和静态差距](ashare-daily-recap.md) |
| 需求梳理与代办助手 | 1.4.0 | [填写草稿和静态差距](requirement-companion.md) |
| WorkBuddy 专家 & Skill 自动发布官 | 1.0.2 | [填写草稿和静态差距](wb-expert-publisher.md) |
| 小红薯账号运营官 | 0.3.3 | [填写草稿和静态差距](xhs-review-planner.md) |
| PPT 制作专家 / PPT 设计助手 | 1.1.6（个人） / 1.1.12（企业） | [填写草稿和静态差距](ppt-studio-nqvexa.md) |
| 课程进度助手 | 0.2.17 | [填写草稿和静态差距](course-progress-companion.md) |

静态复核：小游戏两份、Skill 推广和小红薯账号运营的包内中文描述及提示条数不符当前公开规范；A 股原 1.2.0 的 Agent YAML 静态解析失败，1.2.1 已修复并另附离线回归；课程进度助手仅作离线留档，不建议照旧包上传或操作真实课程。详见各卡，不能据此判断平台是否曾审核。

## 如何只读复核

在仓库根目录准备 Python 3.10+（独立虚拟环境），然后运行：

```sh
python3 -m venv .listing-qa
.listing-qa/bin/python -m pip install -r tools/listing/legacy/requirements.txt
.listing-qa/bin/python -I -B tools/listing/legacy/verify.py
```

脚本只读取 Markdown、JSON 和 ZIP 对应成员，使用 PyYAML 安全解析及 PNG/JPEG 文件头，不执行包内脚本。预期校验 CRC、SHA-256、对照字段以及索引、卡片、同级 README 的相对链接。首次安装依赖可能联网，复核可离线。

- [静态证据与文案源](history.json)
- [通用上架资料](../README.md)
- 官方：[专家](https://open.workbuddy.cn/docs/expert) · [技能](https://open.workbuddy.cn/docs/skill) · [个人类目](https://open.workbuddy.cn/docs/service-categories-individual) · [非个人类目](https://open.workbuddy.cn/docs/service-categories-enterprise)
