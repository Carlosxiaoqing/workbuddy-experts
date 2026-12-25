# Excel多表合并查重验收

[最终包](../../../skills/excel-merge-review/excel-merge-review-1.0.0.zip) · [可读源码](src/scripts/merge.py) · [运行说明](../../../skills/excel-merge-review/README.md)

在独立 Python 3.10+ 环境安装 [requirements.txt](requirements.txt)，于仓库根运行 `python3 -IB tools/qa/excel-merge-review/verify.py`。测试先核包指纹与源码，解压运行实际入口。macOS Python 3.11.9 共 15 项通过，含 XLSX 与 CSV 混合、错序、缺列、前导零、公式文本、行数、拒绝覆盖、多工作表、异常输入。复建用 `python3 tools/qa/excel-merge-review/build.py /新的路径/skill.zip`。

桌面待验收。先运行两店示例，核对 5 / 2 / 1，再给两张无相同键的表，预期停止并提示补列。重复涉及行数含第一条，不能解释成应删除的行数。
