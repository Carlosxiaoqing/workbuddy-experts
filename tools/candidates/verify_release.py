"""Inventory of account-specific upload files, separate from the deployed archive."""
from pathlib import Path
from zipfile import ZipFile
import argparse
import json
import hashlib

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "candidates"
FIVE = ("lesson-plan-deck", "word-template-format", "evidence-report",
        "image-pdf-to-excel", "project-change-impact-reviewer")
ACCOUNTS = {"enterprise": "企业版", "personal": "个人版"}


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def inventory():
    cards = {c["slug"]: c for c in read(HERE.parent / "listing/listing.json")["assets"]}
    all_items = []
    for key in FIVE:
        x = cards[key]
        item = dict(slug=key, source_slug=key, title=x["display_name"]["zh"], description=x["short"],
                    version=x["version"], account="enterprise", sha256=x["sha256"], kind=x["kind"],
                    file="企业版/"+x["display_name"]["zh"]+"-"+x["version"]+"-企业版.zip", examples=x["examples"])
        assert (ROOT / x["package_file"]).read_bytes() == (OUT / item["file"]).read_bytes()
        all_items.append(item)
    for k in ("experts","skills"):
        all_items.extend(read(HERE / k / "metadata.json"))
    assert len(all_items) == len({r["slug"] for r in all_items}) == len({r["title"] for r in all_items})
    assert {OUT / r["file"] for r in all_items} == set(OUT.glob("*/*.zip"))
    for r in all_items:
        name, version, brand = r["slug"], r["version"], ACCOUNTS[r["account"]]
        assert r["file"] == f"{brand}/{r['title']}-{version}-{brand}.zip"
        p = OUT / r["file"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"]
        with ZipFile(p) as z:
            assert z.testzip() is None
            assert all(n.startswith(name+"/") and ".." not in Path(n).parts for n in z.namelist())
            if r["kind"] == "expert":
                data = json.loads(z.read(name+"/.codebuddy-plugin/plugin.json"))
                assert data["name"] == name and data["version"] == version
                assert data["displayName"]["zh"] == r["title"]
                assert data["displayDescription"]["zh"] == r["description"]
            else:
                import yaml
                data = yaml.safe_load(z.read(name+"/SKILL.md").decode().split("---\n")[1])
                assert data["name"] == name and data["version"] == version
                assert data["display_name"] == r["title"] and data["description_zh"] == r["description"]
    return all_items


def render(rows):
    result = ["# WorkBuddy 分账号提交包", "",
              "每个链接只下载一个 ZIP。文件名末尾区分账号，市场展示名称按包内配置。"
              "这里保留本批构建快照。[查看发布进度、原名称和市场 ID](STATUS.md)。",
              "", "[专家复建与验收](../tools/candidates/experts/README.md) · [技能复建与验收](../tools/candidates/skills/README.md) · [核验脚本](../tools/candidates/verify_release.py)", ""]
    for account,label in ACCOUNTS.items():
        subset = [r for r in rows if r["account"] == account]
        result += [f"## {label}（{len(subset)}）", "",
                   "| 产品 | 类型 | 版本 | 市场简介 |","|---|---|---|---|"]
        for r in subset:
            kind = "专家" if r["kind"] == "expert" else "Skill"
            result.append(f'| [{r["title"]}]({r["file"]}) | {kind} | {r["version"]} | {r["description"]} |')
        result.append("")
    return "\n".join(result)


def verify_status(rows):
    """Match the upload inventory to one marketplace asset per account and product."""
    entries = read(OUT / "status.json")["entries"]
    by_slug = {item["slug"]: item for item in entries}
    assert len(entries) == len(by_slug) == len(rows)
    ids = set()
    for row in rows:
        record = by_slug[row["slug"]]
        assert record["account"] == ACCOUNTS[row["account"]]
        assert record["kind"] == ("专家" if row["kind"] == "expert" else "技能")
        for key in ("version", "title", "file", "sha256"):
            assert record[key] == row[key], (row["slug"], key)
        asset_id = record["asset_id"]
        if record["action"] in ("更新原记录", "保持原样"):
            assert asset_id and record["before"] and record["original_id"] == asset_id
        else:
            assert not record["original_id"] and not record["before"]
        if asset_id:
            assert asset_id.startswith("oe_" if row["kind"] == "expert" else "os_")
            assert asset_id not in ids, asset_id
            ids.add(asset_id)
        else:
            assert record["stage"].startswith(("待提交", "本次排除"))
    print(len(ids), "distinct WorkBuddy IDs, original IDs retained on updates")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    options = p.parse_args()
    rows = inventory()
    verify_status(rows)
    copy = render(rows)
    if options.write:
        (OUT / "README.md").write_text(copy,encoding="utf-8")
    assert copy == (OUT / "README.md").read_text(encoding="utf-8")
    print(len(rows), "ZIP(s) with verified name, version, account, checksum and description")
