# 订单与名单对账助手 · 1.1.0

[下载 Expert ZIP](./csv-list-reconciliation-1.1.0.zip) · [验收记录](../../tools/qa/csv-list-reconciliation/README.md)

**解决什么：** 将日常系统导出名单或台账按确切业务键逐行比对，不被顺序不同、重复主键、匹配总额等误导；生成 HTML 看板与匿名 JSON，回到原表物理行定位异常。

**适用／不适用：** 项目/运营名单、库存台账以及已明确相同单位口径的数据；仅处理用户指定 CSV/TSV，需明确字段和业务键，非发票审核、订单确权、付款或自动数据清理。XLSX 需先导出纯值 CSV；不承诺 Excel 自动转换无损。

## 导入与启用
下载上面 ZIP。在 WorkBuddy 的专家入口选择本地专家导入（若该版本支持）；不要按裸 Skill 上传。不支持本地导入时直接解包执行下述脚本。使用 Python 3.10+，无其他运行依赖。

## 直接复制的合成示例
> 跑订单与名单对账助手的内置模拟数据，按左右物理行核对、生成本地 HTML 与 JSON；不要改任何源文件。

预期：左表 8 条、右表 6 条，共 8 组，其中 2 组一致，1 组字段差异、左表独有、右表独有、重复键、缺键、字段待确认分别 1 组。不是 8 条全通过。

## 本地验收
下载 ZIP、解包，在包内 `skills/reconciliation-core` 目录执行：

```sh
python3 -I -B scripts/reconcile.py --demo --out "/已有父目录/新的对账报告"
```


两份 UTF-8 逗号 CSV 的键名、金额列名相同且用户确认同币种同口径、容差为零时，直接用快捷方式。无需另写 JSON。按实际列名传独立参数，禁止把列名拼入 shell 指令。字段 1 即指定金额列。不同口径、编码或多字段用完整规则。
```sh
python3 -I -B scripts/reconcile.py --left "/绝对路径/平台.csv" --right "/绝对路径/仓库.csv" --key 订单号 --amount 金额 --out "/已有父目录/新目录"
```

完整规则模式：复制 references/rules.json 为单独规则文件，确认实际列名、编码、分隔符、同口径字段和明确容差，再运行：

```sh
python3 -I -B scripts/reconcile.py --left "/绝对路径/左.csv" --right "/绝对路径/右.csv" --rules "/绝对路径/规则.json" --out "/已有父目录/新报告"
```

Windows 可将 python3 换为 py -3。打开 report.html 查看异常组，report.json 用作结构化证据；字段编号从规则 fields 第1项开始。

## 验证范围
通过最终 ZIP 的合成数据测试（具体数目与环境见[验收](../../tools/qa/csv-list-reconciliation/README.md)）。用户桌面、实际业务数据和市场审核结果待确认。报告默认不泄露原始数据，但行号也需按敏感信息处理；不向第三方发送任何文件。

## 上架资料
[名称、描述、角色、分类、图标、快捷提示](../../tools/listing/csv-list-reconciliation.md)。
