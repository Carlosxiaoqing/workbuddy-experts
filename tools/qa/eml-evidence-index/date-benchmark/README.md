# 归档邮件头日期：新旧成品 ZIP 对照（2026-12-25）

真实使用场景是导出几封邮件做归档交接。若用户选择按邮件头声明的 UTC 日期整理，异常星期或时区不能被静默修正，有时相差整天。本次只用自行构造的输入，不访问邮箱、真实导出件或私有用户反馈。

**依据。** [RFC 5322 §3.3](https://datatracker.ietf.org/doc/html/rfc5322#section-3.3) 要求：出现星期时，应匹配邮件日期；数字时区的分钟应在 00–59。[Python email.utils](https://docs.python.org/3/library/email.utils.html#email.utils.parsedate_to_datetime) 有兼容性解析，不能取代这两项领域校验。[Outlook 官方指南](https://support.microsoft.com/en-us/outlook/mail/save-an-outlook-message-as-a-eml-file-a-pdf-file-or-as-a-draft)说明实际导出 EML 的操作；这是场景依据，不是缺陷率或安装量。[WorkBuddy 技能结构](https://open.workbuddy.cn/docs/skill)用于核对导入布局。以上均于 2026-12-25 查阅。

## 固定门槛（先固定样本与判据，再生成候选）

[20 个合成 Date 头与预期](cases.json)：5 个日期与声明星期冲突，5 个时区分钟超出 59，8 个合法对照（含月末闰日、跨午夜、注释、折行、无星期及分钟 59）和 2 个时区不明对照。每版使用同一份输入和顺序，从实际 ZIP 解包后，用公开 CLI `--file` 逐项指定、分别执行默认与 `--include-day`。仅星期/时区非法为本轮新增判定，不能当作完整 RFC 认证。对 `-0000` 沿用产品的保守策略：虽然标准以 UTC 表达，发送者本地时区未知，本技能不提供日期。邮件头声明不证明送达时间。

过线要求：10 个异常全部标记 `ambiguous_or_invalid_date`、人工复核且日期空白；8 个合法头保留正确 UTC 日期，2 个时区不明保持复核且不给日期；默认报告不展示日期，不泄露合成正文/地址/路径，原件字节不变，仅写原定两份结果。另在拦截套接字、外部进程、输出目录外写入的 Python 审计钩子下实跑全部输入，须生成相同的两份结果。原有 36 项最终包回归必须继续全部通过。没有精度/速度或真实用户数量外推。

| 相同 Linux 环境 | 旧版正确标记异常 | 新版正确标记异常 | 非目标对照准确 | 原有终包回归 |
|---|---:|---:|---:|---:|
| Python 3.12.16 | 0/10 | 10/10 | 两版均 10/10 | 两版均 36/36 |
| Python 3.13.5 | 0/10 | 10/10 | 两版均 10/10 | 两版均 36/36 |

原始逐条输出（含 ZIP、样本 SHA-256、实际 UTC 日期、标志与状态）：[旧 3.12](baseline-3.12.json) / [新 3.12](candidate-3.12.json) / [旧 3.13](baseline-3.13.json) / [新 3.13](candidate-3.13.json)。例如 `Tue, 1 Dec 2026 23:45:00 -0075` 老版给出 12 月 2 日，新版不再提供这一日期。未在 WorkBuddy 桌面、Windows/macOS 或平台审核后台验证，无真实邮箱访问/线上发布。

## 复跑

请从完整仓库根目录操作；下列为 Bash 示例，输出旧版到临时文件，不修改工作树。Windows 可直接从 [旧版固定提交](https://github.com/Carlosxiaoqing/workbuddy-experts/blob/e9b551291da81b9d7aaab18d42054a476b0aa738/skills/eml-evidence-index/eml-evidence-index-1.0.0.zip) 下载旧 ZIP。旧版有意作为失败对照，不通过新门槛；只有记录旧版时才用 `--record-only`。

```sh
OLD=$(mktemp)
git show e9b551291da81b9d7aaab18d42054a476b0aa738:skills/eml-evidence-index/eml-evidence-index-1.0.0.zip > "$OLD"
Q=tools/qa/eml-evidence-index/date-benchmark
NEW=skills/eml-evidence-index/eml-evidence-index-1.0.1.zip
python3 -I -B "$Q/run.py" "$OLD" --record-only
python3 -I -B "$Q/run.py" "$NEW"
python3 -I -B tools/qa/eml-evidence-index/verify_inventory.py
python3 -I -B tools/maintenance/verify.py
```
