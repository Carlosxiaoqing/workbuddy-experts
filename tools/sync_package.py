#!/usr/bin/env python3
"""把一个专家 ZIP 同步进版本库：归档 → 算指纹 → 更新 index.json 和 README。

用法：
    python3 tools/sync_package.py --slug xhs-tool-promoter --zip ~/Downloads/xxx.zip
    python3 tools/sync_package.py --list

规则：
    - 每个专家目录只保留当前版本的 zip，旧 zip 自动删除（git 历史仍在）。
    - 版本号以包内 .codebuddy-plugin/plugin.json 的 version 为准，不信文件名。
    - 打包时间优先用 --packaged-at，否则用 zip 文件的修改时间。
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import zipfile
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "index.json")
README = os.path.join(ROOT, "README.md")
EXPERTS = os.path.join(ROOT, "experts")


def read_plugin_json(zip_path):
    """从包里读 plugin.json，找不到就报错退出——宁可停下也不猜版本。"""
    with zipfile.ZipFile(zip_path) as z:
        names = [n for n in z.namelist() if n.endswith(".codebuddy-plugin/plugin.json")]
        if not names:
            sys.exit(f"[x] 包内找不到 .codebuddy-plugin/plugin.json: {zip_path}")
        raw = z.read(names[0]).decode("utf-8")
        return json.loads(raw), len([n for n in z.namelist() if not n.endswith("/")])


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fmt_size(n):
    return f"{n / 1024:.1f} KB"


def load_index():
    if os.path.exists(INDEX):
        with open(INDEX, encoding="utf-8") as f:
            return json.load(f)
    return {"updated_at": "", "repo_purpose": "", "conventions": {}, "experts": []}


def render_readme(index):
    rows = []
    for e in sorted(index["experts"], key=lambda x: x["slug"]):
        link = f"[下载]({e['file']})"
        rows.append(
            f"| {e.get('display_name_zh') or e['slug']} | {e['version']} | "
            f"{e.get('packaged_at_human', '')} | {e.get('size_human', '')} | "
            f"{e.get('status', '')} | {link} |"
        )
    table = "\n".join(rows) if rows else "| （暂无） | | | | | |"
    return f"""# WorkBuddy 专家包版本库

一个人维护多个专家后，最容易出的事是：桌面上一堆 `xxx-1.3.0.zip`、`xxx-1.5.2.zip`，分不清哪个是能提报的、哪个已经被平台打过回。

这个仓库只解决一件事：**每个专家永远只有一份「当前版本」**，旧版本交给 git 历史。

## 当前版本

| 专家 | 版本 | 打包时间 | 大小 | 状态 | 文件 |
|---|---|---|---|---|---|
{table}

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
"""


def cmd_list(index):
    if not index["experts"]:
        print("索引为空。")
        return
    for e in index["experts"]:
        print(f"{e['slug']:<24} {e['version']:<8} {e.get('size_human', ''):<10} {e.get('status', '')}")


def cmd_sync(args, index):
    zip_path = os.path.abspath(os.path.expanduser(args.zip))
    if not os.path.isfile(zip_path):
        sys.exit(f"[x] 文件不存在: {zip_path}")

    plugin, file_count = read_plugin_json(zip_path)
    slug = args.slug or plugin.get("name")
    version = plugin.get("version")
    if not slug or not version:
        sys.exit("[x] 包里 name / version 缺失，无法归档")

    dst_dir = os.path.join(EXPERTS, slug)
    os.makedirs(dst_dir, exist_ok=True)

    # 清掉这个专家目录下的旧 zip
    removed = []
    for fn in os.listdir(dst_dir):
        if fn.endswith(".zip") and not fn.startswith("."):
            os.remove(os.path.join(dst_dir, fn))
            removed.append(fn)

    dst_name = f"{slug}-{version}.zip"
    dst = os.path.join(dst_dir, dst_name)
    shutil.copy2(zip_path, dst)

    if args.packaged_at:
        packaged_at = args.packaged_at
    else:
        packaged_at = datetime.fromtimestamp(os.path.getmtime(zip_path)).astimezone().isoformat(timespec="seconds")
    try:
        packaged_human = datetime.fromisoformat(packaged_at).strftime("%Y-%m-%d %H:%M")
    except ValueError:
        packaged_human = packaged_at

    size = os.path.getsize(dst)
    entry = {
        "slug": slug,
        "display_name_zh": (plugin.get("displayName") or {}).get("zh", ""),
        "profession_zh": (plugin.get("profession") or {}).get("zh", ""),
        "version": version,
        "packaged_at": packaged_at,
        "packaged_at_human": packaged_human,
        "file": f"experts/{slug}/{dst_name}",
        "size_bytes": size,
        "size_human": fmt_size(size),
        "sha256": sha256_of(dst),
        "files_count": file_count,
        "status": args.status or "待提报",
        "platform": {
            "target": "WorkBuddy 开放平台 · 专家",
            "category_id": plugin.get("categoryId", ""),
        },
    }

    # 保留同一 slug 的既有平台建议，避免每次同步被冲掉
    old = next((e for e in index["experts"] if e["slug"] == slug), None)
    if old and isinstance(old.get("platform"), dict):
        merged = dict(old["platform"])
        merged.update(entry["platform"])
        entry["platform"] = merged
    if old and old.get("notes"):
        entry["notes"] = old["notes"]

    index["experts"] = [e for e in index["experts"] if e["slug"] != slug] + [entry]
    index["updated_at"] = datetime.now().astimezone().isoformat(timespec="seconds")

    with open(INDEX, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(README, "w", encoding="utf-8") as f:
        f.write(render_readme(index))

    print(f"专家   : {entry['display_name_zh'] or slug} ({slug})")
    print(f"版本   : {version}")
    print(f"文件   : {entry['file']}")
    print(f"大小   : {entry['size_human']}  文件数 {file_count}")
    print(f"SHA256 : {entry['sha256']}")
    if removed:
        print(f"清理旧版: {', '.join(removed)}")
    print("索引与 README 已更新。")


def main():
    ap = argparse.ArgumentParser(description="同步专家 ZIP 到版本库")
    ap.add_argument("--slug", help="专家 slug，省略则取包内 plugin.json 的 name")
    ap.add_argument("--zip", help="待归档的 ZIP 路径")
    ap.add_argument("--status", help="状态，默认 待提报")
    ap.add_argument("--packaged-at", help="打包时间 ISO 8601，默认取 zip 修改时间")
    ap.add_argument("--list", action="store_true", help="列出当前索引")
    args = ap.parse_args()

    index = load_index()
    if args.list:
        cmd_list(index)
        return
    if not args.zip:
        ap.error("需要 --zip，或使用 --list")
    cmd_sync(args, index)


if __name__ == "__main__":
    main()
