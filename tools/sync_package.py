#!/usr/bin/env python3
"""把一个专家包或 Skill 包同步进版本库：归档 → 算指纹 → 更新 index.json 和 README。

用法：
    python3 tools/sync_package.py --kind expert --slug xhs-tool-promoter --zip <路径>
    python3 tools/sync_package.py --kind skill  --slug minitool-zip-builder --zip <路径>
    python3 tools/sync_package.py --list

规则：
    - 顶层只有两个资产大类：experts/ 与 skills/，专家和 Skill 不混放。
    - 每个资产独占一个子目录，目录名取包内 plugin.json 的 name，不随版本变。
    - 裸 Skill 包（无 plugin.json，只有 release.json）以 release.json 的 version 为版本真源，
      目录名必须用 --slug 指定。
    - 该子目录保留当前版本 ZIP 与同级 README.md，旧 ZIP 自动删除（git 历史仍在）。
    - 已登记多账号的资产用 --account personal 或 --account enterprise 分别更新。
    - 版本号以包内 plugin.json 的 version 为准，不信文件名。
    - 根目录禁止直接放 zip。
"""

import argparse
import hashlib
import json
import os
import shutil
import sys
import zipfile
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "index.json")
README = os.path.join(ROOT, "README.md")

KINDS = {"expert": "experts", "skill": "skills"}
ACCOUNT_LABELS = {"personal": "个人账号", "enterprise": "企业账号"}


CONSOLIDATED = {
    "csv-import-fidelity": "office-handoff-auditor",
    "pptx-handoff-check": "office-handoff-auditor",
    "xlsx-handoff-preflight": "office-handoff-auditor",
    "pdf-handoff-preflight": "office-handoff-auditor",
    "meeting-action-proof": "project-change-impact-reviewer",
    "exact-duplicate-files": "rename-plan-preflight",
    "quote-basis-check": "supplier-quote-reviewer",
    "quote-revision-diff": "supplier-quote-reviewer",
    "zip-delivery-inventory": "office-handoff-auditor",
}


def account_packages(items):
    for item in sorted(items, key=lambda x: x["slug"]):
        yield item
        yield from item.get("variants", [])


def account_label(item):
    return ACCOUNT_LABELS.get(item.get("account"), "")


def read_plugin_json(zip_path):
    """从包里读版本真源，找不到就报错退出——宁可停下也不猜版本。

    两种包：
    - 插件/专家包：`.codebuddy-plugin/plugin.json`，自带 name + version。
    - 裸 Skill 包（用户级 Skill 目录直接打包，如 learning-buddy）：
      没有 plugin.json，以根下的 `release.json` 的 version 为准，slug 必须用 --slug 指定。
    """
    with zipfile.ZipFile(zip_path) as z:
        names = [n for n in z.namelist() if n.endswith(".codebuddy-plugin/plugin.json")]
        if names:
            raw = z.read(names[0]).decode("utf-8")
            return json.loads(raw), len([n for n in z.namelist() if not n.endswith("/")])
        releases = [n for n in z.namelist() if n.endswith("/release.json")]
        if len(releases) != 1:
            sys.exit(
                f"[x] 包内找不到 .codebuddy-plugin/plugin.json，也没有唯一的 release.json: {zip_path}"
            )
        plugin = json.loads(z.read(releases[0]).decode("utf-8"))
        plugin["__source"] = "release.json"
        return plugin, len([n for n in z.namelist() if not n.endswith("/")])


def validate_skill_layout(zip_path):
    """Check the standalone Skill importer layout before touching the repository."""
    with zipfile.ZipFile(zip_path) as z:
        names, roots = set(), set()
        for entry in z.infolist():
            raw = entry.filename
            parts = (raw[:-1] if entry.is_dir() else raw).split("/")
            if (raw in names or any(part in ("", ".", "..") for part in parts)
                    or any("\\" in part or ":" in part for part in parts)):
                raise ValueError("Skill ZIP 路径异常或重复")
            roots.add(parts[0]); names.add(raw)
            levels = len(parts) if entry.is_dir() else len(parts)-1
            if levels > 2:
                raise ValueError("Skill ZIP 目录层级超限（根目录/二级目录/文件）: "+raw)
        if len(roots) != 1 or next(iter(roots))+"/SKILL.md" not in names:
            raise ValueError("Skill ZIP 须有唯一根目录及其直接下属的 SKILL.md")


def validate_expert_display_name(plugin):
    name = plugin.get("displayName", {})
    zh = name.get("zh") if isinstance(name, dict) else None
    if not isinstance(zh, str) or not zh.strip():
        raise ValueError("专家中文展示名称不能为空")
    if len(zh.encode("utf-16-le")) // 2 > 15:
        raise ValueError("专家中文展示名称超过 15 字")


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
            idx = json.load(f)
    else:
        idx = {}
    idx.setdefault("updated_at", "")
    idx.setdefault("repo_purpose", "")
    idx.setdefault("conventions", {})
    idx.setdefault("experts", [])
    idx.setdefault("skills", [])
    return idx


def render_table(items):
    if not items:
        return "| （暂无） | | | | | |"
    rows = []
    for e in account_packages(items):
        link = f"[{account_label(e)}下载]({e['file']})"
        local_guide = os.path.dirname(e["file"]) + "/README.md"
        if os.path.isfile(os.path.join(ROOT, local_guide)):
            link += f" · [使用与测试]({local_guide})"
        notes = e.get("notes")
        if isinstance(notes, dict):
            for key, label in (("guide", "验收"), ("listing", "上架资料")):
                target = notes.get(key)
                if isinstance(target, str) and target.startswith("tools/") and ".." not in target.split("/") and os.path.isfile(os.path.join(ROOT, target)):
                    link += f" · [{label}]({target})"
        rows.append(
            f"| {e.get('display_name_zh') or e.get('profession_zh') or e['slug']} | `{e['slug']}` | {e['version']} | "
            f"{e.get('packaged_at_human', '')} | {e.get('size_human', '')} | "
            f"{e.get('status', '')} | {link} |"
        )
    return "\n".join(rows)


def render_readme(index):
    experts_table = render_table(index["experts"])
    skills_table = render_table(index["skills"])
    listing_path = "tools/listing/README.md"
    listing_section = ""
    if os.path.isfile(os.path.join(ROOT, listing_path)):
        listing_section = (
            "\n## 上架资料与验收\n\n"
            f"[D 系列上架资料总表]({listing_path})：可填写的中英文案、适用行业、建议服务类目、权限、素材与验收。"
            "“未提审/未发布”与“桌面待验收”是两个独立状态。\n"
        )
    return f"""# WorkBuddy 资产版本库

一个人维护多个专家和 Skill 之后，最容易出的事是：桌面上一堆 `xxx-1.3.0.zip`、`xxx-1.5.2.zip`，分不清哪个是能提报的、哪个已经被平台打过回。

这个仓库只解决一件事：**每个资产按账号保留一份当前版本**，旧版本交给 git 历史。

## 发布前先看

[分账号提交包](candidates/README.md) · [全库名称与搜索文案](tools/listing/search.md) · [选题与合并记录](tools/maintenance/market.md) · [维护清单](tools/maintenance/README.md)

当前自动发布已暂停。恢复前先核对[选题与发布原则](tools/maintenance/market.md)及用户授权。定时提报只读取 `python3 tools/sync_package.py --queue` 返回的 JSON 数组。空数组应结束本轮。不要遍历全部 ZIP 或根据旧验收文档判断状态。账号、版本与后台仍须在提交前核对，已审核待发布的版本不重复创建。

## 目录规范

```
.
├── README.md                          # 人看的索引（本文件，脚本自动生成）
├── index.json                         # 机器可读清单（版本、SHA-256、平台类目建议）
├── experts/                           # 资产大类一：专家包
│   └── <slug>/                        # 一个专家一个目录
│       ├── <slug>-<version>.zip       # 只放当前版本
│       └── README.md                  # 对应 ZIP 的用途、启用、示例与测试
├── skills/                            # 资产大类二：Skill 包
│   └── <slug>/                        # 一个 Skill 一个目录
│       ├── <slug>-<version>.zip       # 只放当前版本
│       └── README.md                  # 对应 ZIP 的用途、启用、示例与测试
└── tools/
    └── sync_package.py                # 归档 → 算指纹 → 更新索引 → 清理旧文件
```

四条硬规则：

1. **顶层只允许 `experts/` 和 `skills/` 两个资产大类**，专家与 Skill 不混放。
2. **每个资产独占一个子目录**，目录名使用主条目的 slug，同一专家的账号包可分别使用平台登记的 `name`，**不随版本变化**。
3. **每个资产子目录内有当前版本 ZIP 和同级 README.md**，旧 ZIP 交给 git 历史，不在工作区堆叠。
4. **根目录禁止直接放 zip**。所有包都必须落在 `experts/<slug>/` 或 `skills/<slug>/` 下。

同一专家分账号交付时，文件名以 `-个人账号.zip` 或 `-企业账号.zip` 结尾。更新已登记的双账号包时，在同步命令中加 `--account personal` 或 `--account enterprise`，只替换对应账号的 ZIP。

这样任何人都能靠路径直接判断一个文件是什么、属于谁、哪一版：`experts/xhs-tool-promoter/xhs-tool-promoter-1.5.5.zip` 一眼看完。

## 怎么使用

[现有专家与技能迭代清单](tools/maintenance/README.md)：逐项查看优先级、已确认问题、验收重点和无法在本地验证的环节。

打开资产目录里的 **README.md**；每份都直接链接同目录的 ZIP，并写明 WorkBuddy 导入或启用、可复制的合成示例、预期结果和本地验收。桌面实测、GitHub 合并和市场发布是不同状态。历史包的本地验证记录按实际版本注明，不演示真实账号动作。

## 提交规范

主分支 `main` 始终是可用的当前状态。**每次只动一个资产**，走短分支：

```sh
# 1. 从 main 开分支，名字带资产类型、slug 和版本
git switch -c expert/xhs-tool-promoter-1.5.6

# 2. 用脚本归档（自动删旧版、算 SHA-256、改写 index.json 与 README）
python3 tools/sync_package.py --kind expert --slug xhs-tool-promoter --zip <新包路径>

# 3. 新增或升级同级 README.md，再验证目录说明和当前包指纹
python3 tools/verify_asset_readmes.py
git add -A
git commit -m "feat(xhs-tool-promoter): 1.5.6"

# 4. 合并回 main（--no-ff 保留分支痕迹，便于回溯）
git switch main
git merge --no-ff expert/xhs-tool-promoter-1.5.6 -m "merge: xhs-tool-promoter 1.5.6"
git push
```

分支命名：`expert/<slug>-<version>` 或 `skill/<slug>-<version>`。改仓库本身（本文件、脚本、目录结构）时不属于任何资产，用 `chore/<简短描述>`，例如 `chore/dir-convention`。

**新增或升级资产时，必须同步更新同级 README.md**：首屏说明解决什么、适用/不适用；链接确切 ZIP；写导入/启用方式、输入、一个可直接复制的合成任务、预期结果、本地测试命令与依赖、桌面是否实测和可用上架资料。路径、版本或指纹变更后应重核示例并更新说明，不能继承旧版验证结论。

为什么一次只提一个资产：回滚时 `git revert` 只影响那一个包，不会把你同时改的另一个专家一起带走；`git log -- experts/<slug>/` 也能干净地拉出单个资产的完整版本史。

## 当前版本

### 专家包

| 专家 | slug | 版本 | 打包时间 | 大小 | 状态 | 文件 |
|---|---|---|---|---|---|---|
{experts_table}

### Skill 包

| Skill | slug | 版本 | 打包时间 | 大小 | 状态 | 文件 |
|---|---|---|---|---|---|---|
{skills_table}

机器可读清单见 [`index.json`](index.json)，包含每个包的 SHA-256，可用 `shasum -a 256 <文件>` 校验包是否被改过。

{listing_section}
## 取回历史版本

旧版本没有删除，只是不在工作区：

```sh
git log --oneline -- experts/xhs-tool-promoter/
git show <commit>:experts/xhs-tool-promoter/xhs-tool-promoter-1.5.4.zip > 1.5.4.zip
```

## 校验

```sh
shasum -a 256 experts/xhs-tool-promoter/xhs-tool-promoter-1.5.5.zip
# 应等于 index.json 里对应条目的 sha256
```
"""


def cmd_list(index):
    for kind, bucket in KINDS.items():
        items = list(account_packages(index.get(bucket, [])))
        print(f"[{kind}] {len(items)} 个包")
        for e in items:
            print(f"  {e['slug']:<26} {account_label(e)}{e['version']:<8} {e.get('size_human', ''):<10} {e.get('status', '')}")
        if not items:
            print("  （空）")


def cmd_sync(args, index):
    zip_path = os.path.abspath(os.path.expanduser(args.zip))
    if not os.path.isfile(zip_path):
        sys.exit(f"[x] 文件不存在: {zip_path}")

    if args.kind == "skill":
        try:
            validate_skill_layout(zip_path)
        except (OSError, ValueError, zipfile.BadZipFile) as exc:
            sys.exit(f"[x] {exc}；未归档或替换文件")
    bucket = KINDS[args.kind]
    plugin, file_count = read_plugin_json(zip_path)
    if args.kind == "expert":
        try:
            validate_expert_display_name(plugin)
        except ValueError as exc:
            sys.exit(f"[x] {exc}；未归档或替换文件")
    slug = args.slug or plugin.get("name")
    version = plugin.get("version")
    if plugin.get("__source") == "release.json" and not args.slug:
        sys.exit("[x] 这是裸 Skill 包（包内无 plugin.json），必须用 --slug 指定目录名")
    if not slug or not version:
        sys.exit("[x] 包里 name / version 缺失，无法归档")

    for identifier in (slug, plugin.get("name")):
        if args.kind == "skill" and identifier in CONSOLIDATED:
            sys.exit(f"[x] {identifier} 已并入 {CONSOLIDATED[identifier]}，不再单独归档")

    bucket_items = index.get(bucket, [])
    # The archive directory follows the parent entry. Each account keeps its platform name.
    root_entry = next((e for e in bucket_items
                       if any(row["slug"] == slug for row in account_packages([e]))), None)
    directory_slug = root_entry["slug"] if root_entry else slug
    old = root_entry
    suffix = ""
    if root_entry and (root_entry.get("variants") or root_entry.get("account")):
        old = next((e for e in account_packages([root_entry]) if e["account"] == args.account), None)
        if old is None:
            sys.exit("[x] 请用 --account personal 或 --account enterprise 指定要更新的账号")
        if (slug not in (directory_slug, old["slug"]) or plugin.get("name") != old["slug"]
                or plugin.get("profession", {}).get("zh") != old["profession_zh"]):
            sys.exit("[x] 专家标识或职业头衔与目标账号不符，未替换任何文件")
        slug = old["slug"]
        suffix = "-" + account_label(old)
    elif args.account:
        sys.exit("[x] 该资产没有登记账号版本")

    if old and old["version"] == version and old.get("release"):
        if old["sha256"] != sha256_of(zip_path):
            sys.exit("[x] 同版本内容已改变，请先升级版本，避免覆盖已有发布记录")
        if os.path.isfile(os.path.join(ROOT, old["file"])) and sha256_of(os.path.join(ROOT, old["file"])) == old["sha256"]:
            print("相同版本、相同内容，保留原有发布记录。")
            return

    dst_dir = os.path.join(ROOT, bucket, directory_slug)
    os.makedirs(dst_dir, exist_ok=True)

    dst_name = f"{slug}-{version}{suffix}.zip"
    dst = os.path.join(dst_dir, dst_name)
    if os.path.realpath(zip_path) != os.path.realpath(dst):
        shutil.copy2(zip_path, dst)
    removed = []
    for fn in os.listdir(dst_dir):
        if not fn.endswith(".zip") or fn.startswith("."):
            continue
        old_path = os.path.join(dst_dir, fn)
        if suffix and fn != os.path.basename(old["file"]):
            continue
        if os.path.realpath(old_path) in (os.path.realpath(dst), os.path.realpath(zip_path)):
            continue
        os.remove(old_path)
        removed.append(fn)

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
        "kind": args.kind,
        "display_name_zh": (plugin.get("displayName") or {}).get("zh", ""),
        "profession_zh": (plugin.get("profession") or {}).get("zh", ""),
        "version": version,
        "packaged_at": packaged_at,
        "packaged_at_human": packaged_human,
        "file": f"{bucket}/{directory_slug}/{dst_name}",
        "size_bytes": size,
        "size_human": fmt_size(size),
        "sha256": sha256_of(dst),
        "files_count": file_count,
        "status": args.status or "待核验",
        "platform": {
            "target": "WorkBuddy 开放平台 · 专家" if args.kind == "expert" else "WorkBuddy 开放平台 · Skill",
            "category_id": plugin.get("categoryId", ""),
        },
    }

    if old and isinstance(old.get("platform"), dict):
        merged = dict(old["platform"])
        merged.update(entry["platform"])
        entry["platform"] = merged
    if old and old.get("notes"):
        entry["notes"] = old["notes"]

    previous = (old or {}).get("release", {})
    if previous and old["version"] == version:
        entry["release"] = previous
        entry["status"] = old["status"]
    else:
        entry["release"] = {"account": (old or {}).get("account") or previous.get("account"),
                            "version": version, "stage": "unverified", "auto_submit": False}
        online = previous.get("version") if previous.get("stage")=="published" else previous.get("published_version")
        if online:
            entry["release"]["published_version"] = online
        if "state" in entry.get("notes", {}):
            entry["notes"]["state"] = {"offline_qa":"not_run", "workbuddy_desktop_qa":"not_run",
                                       "marketplace":"unverified", "listing_metadata":"unverified"}

    if suffix:
        # 保留账号标记、其他账号的版本和历史包链接。
        old.update(entry)
    else:
        index[bucket] = [e for e in bucket_items if e["slug"] != slug] + [entry]
    index["updated_at"] = datetime.now().astimezone().isoformat(timespec="seconds")

    with open(INDEX, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(README, "w", encoding="utf-8") as f:
        f.write(render_readme(index))

    print(f"类型   : {args.kind}  →  {bucket}/")
    print(f"资产   : {entry['display_name_zh'] or slug} ({slug})")
    print(f"版本   : {version}")
    print(f"文件   : {entry['file']}")
    print(f"大小   : {entry['size_human']}  文件数 {file_count}")
    print(f"SHA256 : {entry['sha256']}")
    if removed:
        print(f"清理旧版: {', '.join(removed)}")
    print("索引与 README 已更新。")


def submission_queue(index):
    """Only yield explicitly selected, tested, current packages. Never submit here."""
    if index.get("automation", {}).get("paused") is not False:
        return []
    queue = []
    for row in account_packages(index["experts"] + index["skills"]):
        release = row.get("release", {})
        if release.get("auto_submit") is not True:
            continue
        state = row.get("notes", {}).get("state", {})
        account = release.get("account")
        if (row["slug"] in CONSOLIDATED or account not in ACCOUNT_LABELS
                or row.get("account", account) != account
                or release.get("stage") != "not_submitted_not_published"
                or release.get("version") != row["version"]
                or release.get("published_version") == row["version"]
                or state.get("marketplace") != release["stage"]
                or state.get("offline_qa") != "passed"
                or state.get("listing_metadata") not in {"prepared_backend_unverified", "backend_verified"}
                or release.get("approved_sha256") != row["sha256"]
                or sha256_of(os.path.join(ROOT, row["file"])) != row["sha256"]):
            sys.exit(f"[x] 请核对 {row['slug']} 的状态、账号、版本或指纹")
        queue.append({**{k: row[k] for k in ("kind","slug","version","file","sha256")},
                      "account": account, "action": "update" if release.get("published_version") else "create"})
    return queue


def main():
    ap = argparse.ArgumentParser(description="同步专家包 / Skill 包到版本库")
    ap.add_argument("--kind", choices=list(KINDS), default="expert", help="资产类型，默认 expert")
    ap.add_argument("--slug", help="目录名，省略则取包内 plugin.json 的 name")
    ap.add_argument("--account", choices=ACCOUNT_LABELS, help="双账号资产的目标账号")
    ap.add_argument("--zip", help="待归档的 ZIP 路径")
    ap.add_argument("--status", help="状态，默认 待核验")
    ap.add_argument("--packaged-at", help="打包时间 ISO 8601，默认取 zip 修改时间")
    ap.add_argument("--list", action="store_true", help="列出当前索引")
    ap.add_argument("--queue", action="store_true", help="输出明确选定且通过核验的提报队列，不访问后台")
    args = ap.parse_args()

    index = load_index()
    if args.queue:
        if args.zip or args.list:
            ap.error("--queue 不能与 --zip 或 --list 混用")
        print(json.dumps(submission_queue(index), ensure_ascii=False, indent=2))
        return
    if args.list:
        cmd_list(index)
        return
    if not args.zip:
        ap.error("需要 --zip，或使用 --list")
    cmd_sync(args, index)


if __name__ == "__main__":
    main()
