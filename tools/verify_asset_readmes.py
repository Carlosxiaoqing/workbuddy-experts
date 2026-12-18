#!/usr/bin/env python3
"""Read-only coverage and integrity check for each current WorkBuddy package README."""
import hashlib
import json
import re
import posixpath
import sys
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT=Path(__file__).resolve().parent.parent
SECTIONS=("导入与启用","直接复制的合成示例","本地验收","验证范围","上架资料")


def verify_skill_links(z):
    """Resolve inline Markdown links from each SKILL.md, including nested engines."""
    names = set(z.namelist())
    missing = []
    for name in sorted(names):
        if posixpath.basename(name) != "SKILL.md":
            continue
        for link in re.findall(r"\[[^\]\n]*\]\(([^()\n]+)\)", z.read(name).decode("utf-8")):
            uri = urlsplit(link)
            if uri.scheme or uri.netloc or not uri.path:
                continue
            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(uri.path)))
            if target not in names:
                missing.append(f"{name} → {link}")
    if missing:
        raise ValueError(f"{z.filename} 缺少 {len(missing)} 项技能引用：" + "、".join(missing))


def verify():
    index=json.loads((ROOT/"index.json").read_text(encoding="utf-8"))
    assets=index["experts"]+index["skills"]
    rows=[row for asset in assets for row in [asset, *asset.get("variants", [])]]
    if len({Path(a["file"]).parent for a in assets})!=len(assets):
        raise ValueError("不同资产不能共用一个目录")
    for asset in assets:
        if not asset.get("variants"):
            continue
        group=[asset,*asset["variants"]]
        labels={"personal":"个人账号","enterprise":"企业账号"}
        if len(group)!=len(labels) or {r.get("account") for r in group}!=set(labels):
            raise ValueError(f"{asset['slug']} 的账号标识缺失或重复")
        for r in group:
            expected=f"{r['slug']}-{r['version']}-{labels[r['account']]}.zip"
            if Path(r["file"]).name!=expected or Path(r["file"]).parent!=Path(asset["file"]).parent:
                raise ValueError(f"账号路径不符 {r['file']}")
            with zipfile.ZipFile(ROOT/r["file"]) as z:
                meta=json.loads(z.read(r["slug"]+"/.codebuddy-plugin/plugin.json"))
                if (meta["name"],meta["version"],meta["profession"]["zh"])!=(r["slug"],r["version"],r["profession_zh"]):
                    raise ValueError(f"账号包信息不符 {r['file']}")
    found={p.relative_to(ROOT).as_posix() for model in ("experts","skills") for p in (ROOT/model).rglob("*.zip")}
    indexed={e["file"] for e in rows}
    if found!=indexed or len(rows)!=len(indexed):
        raise ValueError(f"ZIP/index 不一致：仅在资产目录 {sorted(found-indexed)}；仅在索引 {sorted(indexed-found)}")
    readmes=set()
    for row in rows:
        package=ROOT/row["file"]
        directory=package.parent
        readme=directory/"README.md"
        if not readme.is_file():
            raise ValueError(f"{directory.relative_to(ROOT)} 缺少同级 README.md")
        if hashlib.sha256(package.read_bytes()).hexdigest()!=row["sha256"]:
            raise ValueError(f"{package.relative_to(ROOT)} 指纹不符")
        with zipfile.ZipFile(package) as z:
            if row["slug"] in ("ppt-design-krvxta", "ppt-studio-nqvexa"):
                verify_skill_links(z)
            if z.testzip() is not None:
                raise ValueError(f"{package.relative_to(ROOT)} ZIP 完整性校验不通过")
        text=readme.read_text(encoding="utf-8")
        if row["version"] not in text.splitlines()[0] or "解决什么" not in text or "适用／不适用" not in text:
            raise ValueError(f"{readme.relative_to(ROOT)} 缺当前版本、用途或适用范围")
        if f"]({package.name})" not in text and f"](./{package.name})" not in text:
            raise ValueError(f"{readme.relative_to(ROOT)} 没有直接链接到同级当前 ZIP")
        for section in SECTIONS:
            if f"## {section}" not in text:
                raise ValueError(f"{readme.relative_to(ROOT)} 缺少「{section}」段")
        for candidate in re.findall(r"\[[^\]\n]+\]\(([^()\n]+)\)",text):
            uri=urlsplit(candidate)
            if uri.scheme or uri.netloc or not uri.path:
                continue
            target=(directory/unquote(uri.path)).resolve()
            if ROOT not in target.parents or not target.exists():
                raise ValueError(f"{readme.relative_to(ROOT)} 本地链接不存在或超出仓库：{candidate}")
        readmes.add(readme.relative_to(ROOT).as_posix())
    home=(ROOT/"README.md").read_text(encoding="utf-8")
    for r in readmes:
        if f"]({r})" not in home:
            raise ValueError(f"仓库首页没有链接 {r}")
    return len(readmes),len(index["experts"]),len(index["skills"])


if __name__=="__main__":
    try:
        total,experts,skills=verify()
    except (ValueError,OSError,KeyError,zipfile.BadZipFile) as error:
        sys.exit(f"[x] {error}")
    print(f"已核对 {total} 份同级说明（{experts} 个 Expert，{skills} 个 Skill）、相对链接和 ZIP 指纹。")
