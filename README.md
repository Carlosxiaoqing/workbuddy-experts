# WorkBuddy 专家包版本库

一个人维护多个专家后，最容易出的事是：桌面上一堆 `xxx-1.3.0.zip`、`xxx-1.5.2.zip`，分不清哪个是能提报的、哪个已经被平台打过回。

这个仓库只解决一件事：**每个专家永远只有一份「当前版本」**，旧版本交给 git 历史。

## 当前版本

| 专家 | 版本 | 打包时间 | 大小 | 状态 | 文件 |
|---|---|---|---|---|---|
| 小红书工具种草专家 | 1.5.5 | 2026-12-12 16:40 | 105.3 KB | 待提报 | [下载](experts/xhs-tool-promoter/xhs-tool-promoter-1.5.5.zip) |

机器可读清单见 [`index.json`](index.json)，包含 SHA-256，可用 `shasum -a 256 <文件>` 校验包是否被改过。

## 目录约定

```
.
├── index.json                         # 全部专家清单（版本、SHA-256、平台类目建议）
├── README.md                          # 本文件，人看的索引
├── experts/
│   └── <slug>/                        # 一个专家一个目录，slug 与 plugin.json 的 name 一致
│       └── <slug>-<version>.zip       # 只放当前版本
└── tools/
    └── sync_package.py                # 打包 → 计算指纹 → 更新索引 → 清理旧文件
```

## 为什么只留最新版

- 一个专家同时存在两三个 zip，提报时极容易传错版本。
- 平台侧真正承认的版本号是 `plugin.json` 里的 `version`，文件名只是给人看的。
- 旧版本没有删除，只是不在工作区：`git log -- experts/<slug>/` 能看到全部历史，`git show <commit>:<path> > old.zip` 就能取回任意一版。

## 新增一个专家

1. 把专家包解压，确认 `plugin.json` 里 `version` 已更新；
2. 跑 `python3 tools/sync_package.py --slug <slug> --zip <路径>`，它会重新计算 SHA-256 并改写 `index.json`；
3. 提交。旧版本的 zip 会被自动移除，索引里只留新的。

## 校验

```sh
shasum -a 256 experts/xhs-tool-promoter/xhs-tool-promoter-1.5.5.zip
# 应等于 index.json 里对应条目的 sha256
```
