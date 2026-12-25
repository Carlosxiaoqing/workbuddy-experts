# 三个可编辑演示稿流程

当前 ZIP 是发布依据。每个入口使用 `common.py` 的全部字节、一个换行和对应模块的全部字节拼接，方便在隔离模式下直接执行。单个模块不单独运行。专家包同时保留同名样例。修改后在仓库外解包，更新下表文件和版本元数据，再按原目录结构重新压缩。项目评审入口 `build_deck.py` 保持单独维护。

| 包 | 脚本相对目录 | 入口 | 同级 references 样例 |
|---|---|---|---|
| lesson-plan-deck | skills/lesson-core/scripts | lesson.py | lesson.json |
| decision-brief-deck | skills/decision-brief-core/scripts | operations.py | stores.csv |
| pptx-text-restyle | scripts | restyle.py | 由 demo() 构造 |

使用 Python 3.10+ 独立环境和 [测试依赖](requirements.txt)。在仓库根目录执行下列命令。第一行运行 30 项回归，第二行单独复测项目评审。可为第一行设置环境变量 `DECK_CANDIDATES`，指向包含三份 `<slug>.zip` 的本地候选目录，归档后再清空变量复跑。

```sh
python -IB tools/decks/test_workflows.py
python -IB tools/qa/decision-brief-deck/verify_deck.py
```

测试只运行受信任的本仓库包。覆盖源文件与打包脚本一致性、原生图表和内嵌表格、答案分离、备注、改稿作用范围及输入拒绝条件。手动复核见各包验收指南。示例为合成数据。
