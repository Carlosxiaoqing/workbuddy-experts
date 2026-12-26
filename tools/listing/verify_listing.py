#!/usr/bin/env python3
"""Validate listing drafts against the released, unchanged WorkBuddy assets."""
import hashlib,json,re,runpy,struct,zipfile
from pathlib import Path
from collections import Counter

BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
data=json.loads((BASE/"listing.json").read_text(encoding="utf-8"))["assets"]
index=json.loads((ROOT/"index.json").read_text(encoding="utf-8"))
index_items={c["slug"]:c for c in index["skills"]+index["experts"]}
readme=(ROOT/"README.md").read_text(encoding="utf-8")
main_guide=(BASE/"README.md").read_text(encoding="utf-8")
assert len({c["slug"] for c in data})==len(data)
assert set(c["kind"] for c in data) <= {"skill","expert"} and data
for card in data:
    slug,kind=card["slug"],card["kind"]
    row=index_items[slug]
    package=ROOT/card["package_file"]
    icon=ROOT/card["icon_path"]
    guide=ROOT/card["qa_guide"]
    doc=BASE/(slug+".md")
    assert hashlib.sha256(package.read_bytes()).hexdigest()==row["sha256"]==card["sha256"]
    assert row["file"]==card["package_file"] and row["version"]==card["version"]
    assert row["status"]==card["status"]
    assert ("WorkBuddy 桌面待验收" in row["status"] or "WorkBuddy 桌面未测" in row["status"])
    state=row["notes"]["state"]
    assert state["offline_qa"]=="passed" and state["workbuddy_desktop_qa"] in {"pending_user","not_run"}
    stage=state["marketplace"]
    stages={"not_submitted_not_published":"未提审/未发布","under_review":"审核中",
            "pending_release":"待发布","published":"已发布","hold":"暂缓提报","delisted":"已下架"}
    assert stages[stage] in row["status"]
    assert row["release"]["stage"]==stage and row["release"]["version"]==row["version"]
    assert card["marketplace_submitted"] is (stage in {"under_review","pending_release","published","delisted"})
    assert card["marketplace_published"] is (stage=="published")
    assert state["listing_metadata"]==("backend_verified" if card["backoffice_fields_verified"] else "prepared_backend_unverified")
    assert row["notes"]["guide"]==guide.relative_to(ROOT).as_posix()
    assert row["notes"]["listing"]==doc.relative_to(ROOT).as_posix()
    assert f"({doc.relative_to(ROOT).as_posix()})" in readme and f"({guide.relative_to(ROOT).as_posix()})" in readme
    assert f"({slug}.md)" in main_guide
    assert card["display_name"]["zh"]==row["display_name_zh"]
    assert all(card[field] for field in ("short","long","roles","industry","triggers","examples","inputs","outputs","scope"))
    assert len(set(card["examples"]))==3
    assert card["desktop_verified"] is False
    cat=card["suggested_service_category"]
    assert cat=={"top":"工具","subcategory":"办公","third_level":None,"ui_confirmed":card["backoffice_fields_verified"]}
    png=icon.read_bytes()
    assert png.startswith(b"\x89PNG\r\n\x1a\n") and len(png)<500000
    assert struct.unpack(">II",png[16:24])==(512,512)
    with zipfile.ZipFile(package) as archive:
        assert archive.testzip() is None
        name=card["display_name"]
        if kind=="expert":
            meta=json.loads(archive.read(slug+"/.codebuddy-plugin/plugin.json"))
            assert meta["displayName"]==name and meta["categoryId"]==card["expert_category_id"]==row["platform"]["category_id"]
            assert meta["displayDescription"]["zh"]==card["short"]==card["package_display_short_zh"]
            assert 40<=len(card["short"])<=50 and len(meta["tags"])==len(meta["quickPrompts"])==3
            assert meta["defaultInitPrompt"]==meta["quickPrompts"][0]
            assert [k["zh"] for k in meta["quickPrompts"]]==card["examples"]
            assert png==archive.read(slug+"/"+meta["avatar"])
        else:
            front=archive.read(slug+"/SKILL.md").decode().split("---\n")[1]
            fields={ln.split(": ",1)[0]:ln.split(": ",1)[1].strip().strip('"') for ln in front.splitlines() if ": " in ln and not ln.startswith(" ")}
            assert fields["display_name"]==name["zh"] and fields["display_name_en"]==name["en"]
            assert fields["description_zh"]==card["package_display_short_zh"]
            assert card["expert_category_id"] is None
    for f in (doc,guide):
        assert f.is_file()
    for path in re.findall(r"\[[^\]]+\]\(([^)\n]+)\)",doc.read_text(encoding="utf-8")):
        assert (BASE/path).is_file(),f"{slug}: unresolved local reference {path}"
render=runpy.run_path(str(ROOT/"tools/sync_package.py"))
assert readme==render["render_readme"](index),"Root README would change on the next archive run."
print(f"{len(data)} listing records verified: package ZIP SHA/name/category, 512x512 artwork, examples, publication state and local links.")
