"""Produce deterministic WorkBuddy upload archives from the staged base repository."""

from pathlib import Path as P
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from tempfile import TemporaryDirectory
import re, os, sys, yaml, hashlib, json, io, subprocess, argparse

HERE = P(__file__).resolve().parent
ROOT = HERE.parents[2]
VALIDATOR = os.environ.get("WORKBUDDY_EXPERT_VALIDATOR")


def js(x):
    return (json.dumps(x, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def load(p):
    return json.loads(p.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fm(doc):
    m = re.match(r"^---\n(.*?)\n---\n(.*)\Z", doc, re.S)
    assert m is not None
    return yaml.safe_load(m[1]), m[2]


def write_fm(data, body):
    return (
        "---\n"
        + yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=5000).strip()
        + "\n---\n"
        + body
    )


def pairs(zh, en):
    return {"zh": zh, "en": en}


def make_meta(old, slug, version, title, desc, en, en_desc, tags, entags, keywords, examples):
    assert 0 < len(title.encode("utf-16le")) // 2 <= 15 and 40 <= len(desc) <= 50, (
        title,
        desc,
        len(desc),
    )
    assert len(set(tags)) == len(examples) == len(set(entags)) == 3
    assert all(x["zh"] and x["en"] for x in examples)
    assert len({x["zh"] for x in examples}) == 3
    return {
        **old,
        "name": slug,
        "version": version,
        "agentName": slug,
        "plugin": slug,
        "agents": ["./agents/" + slug + ".md"],
        "displayName": pairs(title, en),
        "profession": pairs(title, en),
        "displayDescription": pairs(desc, en_desc),
        "description": en_desc,
        "defaultInitPrompt": examples[0],
        "quickPrompts": examples,
        "keywords": keywords,
        "tags": [pairs(a, b) for a, b in zip(tags, entags)],
    }


def enterprise(row, files, edits, copy):
    s = row["slug"]
    version = row["version"].split(".")
    version[-1] = str(int(version[-1]) + 1)
    version = ".".join(version)
    # WorkBuddy reserves the rejected release's version on this same market ID.
    if s == "requirement-companion" and version == "1.4.1":
        version = "1.4.2"
    old = json.loads(files[".codebuddy-plugin/plugin.json"])
    title, desc, tags = copy[4] if len(copy) == 5 else edits[s]
    en, en_desc, entags, keys = copy[:4]
    examples = old["quickPrompts"][:3]
    if s == "xhs-tool-promoter":
        examples = [
            pairs(
                "用这份工具说明和截图写一篇推广笔记，再给一张封面草稿，先不要发布。",
                "Use my tool guide and screenshots to draft a promotional note and cover for review.",
            ),
            pairs(
                "从产品手册找三个能核实的卖点，写两版不同的笔记开头。",
                "Find three documented selling points and draft two introductions.",
            ),
            pairs(
                "我有一项技能要推广，帮我按不同使用人群规划三篇笔记。",
                "Plan three notes for different users of my skill.",
            ),
        ]
    if s == "xhs-review-planner":
        examples = [
            pairs(
                "根据我提供的笔记和表现数据，找出有潜力的主题，写一篇原创草稿。",
                "Use my note data to find promising topics and draft a new original post.",
            ),
            pairs(
                "对比这两组笔记的选题和数据，说明哪些结论还缺证据。",
                "Compare topics and metrics across these two groups of notes. Flag evidence gaps.",
            ),
            pairs(
                "沿用上轮复盘记录，核对刚发的三篇内容，调整下一步选题。",
                "Compare three recent posts against my previous review and revise the topic plan.",
            ),
        ]
    if s == "ashare-daily-recap":
        examples = [
            pairs(
                "解读最近一期已发布的A股复盘，先告诉我数据日期，再看板块强弱。",
                "Read the latest available A-share recap and report its date and sector trends.",
            ),
            pairs(
                "对照最近几期已有报告，说明涨停梯队和情绪变化。",
                "Compare recent published summaries for changes in sentiment and limit-up streaks.",
            ),
            pairs(
                "有哪些交易日的日报和周报可以查？", "Which daily and weekly reports are available?"
            ),
        ]
    meta = make_meta(old, s, version, title, desc, en, en_desc, tags, entags, keys, examples)
    files[".codebuddy-plugin/plugin.json"] = js(meta)
    rename = {
        old["displayName"]["zh"]: title,
        old["profession"]["zh"]: title,
        old["displayName"]["en"]: en,
        old["profession"]["en"]: en,
    }
    if s == "xhs-tool-promoter":
        rename["小红书工具种草专家"] = title
    for name, raw in list(files.items()):
        if not name.endswith((".md", ".py", ".txt")):
            continue
        source = raw.decode()
        if name.endswith("更新记录.md") or name.endswith("TESTING.md"):
            continue
        if name == "README.md" and s in ("xhs-tool-promoter", "xhs-review-planner"):
            source = (
                f"# {title} · {version}\n\n{desc}\n\n作者 CC。使用用户指定的材料或有权查阅的数据。产品功能和经营数据需要核实，草稿须经用户确认后方可对外发送。\n\n[内置能力与步骤](skills/{s}/SKILL.md)\n\n## 试用\n\n"
                + "\n".join("- " + x["zh"] for x in examples)
                + "\n"
            )
        elif name.endswith(".py"):
            if name.endswith("review_notes.py"):
                source = source.replace(old["displayName"]["zh"], title)
        else:
            for k, v in sorted(rename.items(), key=lambda x: -len(x[0])):
                if k != v:
                    source = source.replace(k, v)
            source = source.replace(row["version"], version)
            if name.startswith("agents/"):
                data, body = fm(source)
                assert data["name"] == s
                data.update(
                    displayName=meta["displayName"],
                    profession=meta["profession"],
                    description=en_desc,
                )
                source = write_fm(data, body)
            if name.endswith("SKILL.md"):
                data, body = fm(source)
                if data.get("display_name") == title:
                    if "description_zh" in data:
                        data["description_zh"] = desc
                    if "description_en" in data:
                        data["description_en"] = en_desc
                    source = write_fm(data, body)
        files[name] = source.encode()
    if s == "requirement-companion":
        from requirement_access import limit_web_access

        limit_web_access(files, title, version)
    return files, meta


def pack(files, slug):
    b = io.BytesIO()
    with ZipFile(b, "w") as z:
        for n, raw in sorted(files.items()):
            assert not n.startswith("/") and ".." not in P(n).parts and "\\" not in n
            info = ZipInfo(slug + "/" + n, (2026, 12, 26, 16, 0, 0))
            info.external_attr = (0o100755 if n.endswith(".py") else 0o100644) << 16
            z.writestr(info, raw, compress_type=ZIP_DEFLATED, compresslevel=9)
    return b.getvalue()


def verify(raw, manifest, validator):
    slug = manifest["name"]
    with ZipFile(io.BytesIO(raw)) as z:
        assert z.testzip() is None and len(set(z.namelist())) == len(z.namelist())
        assert json.loads(z.read(slug + "/.codebuddy-plugin/plugin.json")) == manifest
        agent = slug + "/agents/" + slug + ".md"
        data, body = fm(z.read(agent).decode())
        for key in ["name", "displayName", "profession", "description"]:
            assert data[key] == manifest[key], (slug, key)
        assert body.strip()
        for path in manifest["skills"]:
            name = path[2:].rsplit("/", 1)[1]
            src = slug + "/" + path[2:] + "/SKILL.md"
            frontmatter, _ = fm(z.read(src).decode())
            assert frontmatter["name"] == name
            if slug == "requirement-companion":
                assert frontmatter["version"] == manifest["version"], src
        for n in z.namelist():
            if n.endswith(".py"):
                compile(z.read(n), n, "exec")
            if n.endswith(".json"):
                json.loads(z.read(n))
        if validator:
            with TemporaryDirectory(dir=HERE) as t:
                home = P(t)
                plugins = home / "plugins/marketplaces/my-experts/plugins"
                z.extractall(plugins)
                p = subprocess.run(
                    [sys.executable, "-IB", str(validator), str(plugins / slug)],
                    env={**os.environ, "WORKBUDDY_CONFIG_DIR": str(home)},
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
                assert p.returncode == 0, (slug, p.stderr, p.stdout)
                return p.stdout.strip().splitlines()[-1]
        return None


def main():
    ap = argparse.ArgumentParser(
        description="Rebuild the 20 candidate experts and compare to the staged ZIPs."
    )
    ap.add_argument(
        "--repo",
        type=P,
        default=ROOT,
        help="repository containing the baseline index, archives and drafts",
    )
    ap.add_argument(
        "--validator", type=P, default=VALIDATOR, help="optional WorkBuddy validate_expert.py path"
    )
    ap.add_argument("--out", type=P, help="write a verified second copy into a new directory")
    a = ap.parse_args()
    if a.out and a.out.exists():
        ap.error("--out must be a new directory")
    repo = a.repo.resolve()
    rows = {x["slug"]: x for x in load(repo / "index.json")["experts"]}
    edits = load(repo / "tools/listing/search-drafts.json")["drafts"]
    configs = load(HERE / "copy.json")
    configs["personal"] = load(HERE / "personal.json")
    expected = load(HERE / "metadata.json")
    assert len(expected) == 20
    sys.path.insert(0, str(HERE))
    from personal import personal

    built = {}
    for info in expected:
        source_slug = info["source_slug"]
        acct = info["account"]
        row = rows[source_slug]
        original = (repo / row["file"]).read_bytes()
        assert (
            sha(original) == row["sha256"] == info["source_sha256"]
        ), f"Baseline changed: {source_slug}. Use --repo with the original snapshot."
        with ZipFile(io.BytesIO(original)) as z:
            names = [n for n in z.namelist() if not n.endswith("/")]
            assert all(n.startswith(source_slug + "/") for n in names)
            files = {n.split("/", 1)[1]: z.read(n) for n in names}
        copy = configs[acct][source_slug]
        if acct == "enterprise":
            files, meta = enterprise(row, files, edits, copy)
        else:
            files, meta = personal(row, files, copy)
        slug = meta["name"]
        assert slug == info["slug"] and meta["version"] == info["version"]
        assert (
            meta["displayName"]["zh"] == info["title"]
            and meta["displayDescription"]["zh"] == info["description"]
        )
        raw = pack(files, slug)
        assert (
            sha(raw) == info["sha256"]
        ), f"{slug}: output hash changed. Check Python, PyYAML, Pillow and zlib versions."
        status = verify(raw, meta, a.validator)
        folder = {"personal": "个人版", "enterprise": "企业版"}[acct]
        f = P(folder) / f"{meta['displayName']['zh']}-{meta['version']}-{folder}.zip"
        assert len(f.parts) == 2 and f == P(info["file"]), slug
        assert not f.is_absolute() and ".." not in f.parts and f not in built
        if not a.out:
            assert (ROOT / "candidates" / f).read_bytes() == raw, f
        built[f] = raw
        print(f'{slug} {status or "identity checked"}')
    if a.out:
        a.out.mkdir()
        for f, raw in built.items():
            dest = a.out / f
            dest.parent.mkdir(exist_ok=True)
            with dest.open("xb") as stream:
                stream.write(raw)
    print(f"{len(built)} candidate ZIPs rebuilt byte-for-byte.")


if __name__ == "__main__":
    main()
