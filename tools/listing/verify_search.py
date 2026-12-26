#!/usr/bin/env python3
"""Build a searchable copy sheet from candidate ZIPs and separate next-version drafts."""
import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path
from zipfile import ZipFile

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# Sample tasks, not marketplace popularity estimates. Require a literal phrase within a
# single field or a single tag. Listing-only copy never satisfies this check.
TASKS = {
    "lesson-plan-deck": ["拍照识题", "试卷转在线练习", "PDF试卷", "Word试卷", "PPT课件出题",
                         "在线文档", "互动答题", "错题重练", "教案转课件"],
    "word-template-format": ["Word自动排版", "模板套用", "标题", "行距", "页边距"],
    "evidence-report": ["多文档总结", "多份PDF汇总", "网页摘录", "Word调研报告", "引文溯源", "数据冲突"],
    "image-pdf-to-excel": ["图片转Excel", "PDF转Excel", "表格OCR", "跨页合并", "前导零"],
    "project-change-impact-reviewer": ["会议录音转纪要", "录音转文字", "会议纪要", "Excel待办清单", "回听原话"],
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def normalized(s):
    return re.sub(r'[\W_]+', '', unicodedata.normalize("NFKC", s).casefold())


def from_package(row, card):
    slug = row["slug"]
    package = ROOT / row["file"]
    assert hashlib.sha256(package.read_bytes()).hexdigest() == card["sha256"] == row["sha256"]
    with ZipFile(package) as archive:
        if row["kind"] == "expert":
            data = json.loads(archive.read(f"{slug}/.codebuddy-plugin/plugin.json"))
            title, desc = data["displayName"]["zh"], data["displayDescription"]["zh"]
            tags = [x["zh"] for x in data["tags"]]
            assert tags == card["marketplace_tags"] and len(set(tags)) == 3
            assert data["keywords"] == card["keywords"]
            extra = list(dict.fromkeys(tags + data["keywords"]))
        else:
            data = yaml.safe_load(archive.read(f"{slug}/SKILL.md").decode().split("---\n")[1])
            title, desc = data["display_name"], data["description_zh"]
            extra = [data["description"]]
        assert data["name"] == slug and data["version"] == row["version"]
        assert title == row["display_name_zh"] == card["display_name"]["zh"]
        assert desc == card["short"]
        for term in TASKS[slug]:
            assert any(normalized(term) in normalized(x) for x in [title, desc, *extra]), (slug, term)
    return title, desc, TASKS[slug]


def make_rows():
    index = read(ROOT / "index.json")
    items = {i["slug"]: i for i in index["experts"] + index["skills"]}
    cards = {c["slug"]: c for c in read(HERE / "listing.json")["assets"]}
    proposed = read(HERE / "search-drafts.json")
    drafts, excluded = proposed["drafts"], proposed["excluded"]
    all_slugs = [*TASKS, *drafts, *excluded]
    assert len(set(all_slugs)) == len(all_slugs) and set(all_slugs) == set(items), "新增或重复条目，请补齐文案分组"
    seen = set()
    for slug in all_slugs:
        row = items[slug]
        original = row["display_name_zh"] or Path(ROOT / row["file"]).with_name("README.md").read_text().split(" · ")[0].lstrip("# ")
        if slug in excluded:
            section, title, desc, terms = "保留记录", original, excluded[slug], []
        else:
            assert row["release"]["stage"] not in ("delisted", "hold"), slug
            if slug in TASKS:
                section = "已写入候选包"
                title, desc, terms = from_package(row, cards[slug])
            else:
                section = "下版文案"
                title, desc, terms = drafts[slug]
                assert len(set(terms)) == 3 and all(terms)
            assert 0 < len(title.encode("utf-16-le")) <= 30 and normalized(title) not in seen, title
            assert desc and (row["kind"] != "expert" or 40 <= len(desc) <= 50), desc
            seen.add(normalized(title))
        yield dict(slug=slug, section=section, kind="专家" if row["kind"] == "expert" else "Skill",
                   original=original, title=title, desc=desc, terms=terms, version=row["version"],
                   path=Path(row["file"]).with_name("README.md").as_posix())


def render(rows):
    lines = ["# 用户能搜到什么", "",
             "先写用户手里的资料、要做的事和拿走的结果。标题区分任务，简介说明输入、产物和关键限制。"
             "例如，名单逐行填表和现有 Word 统一排版分开，拍照识题和试卷答题合并。", "",
             "按 [WorkBuddy 专家文档](https://open.workbuddy.cn/docs/expert) 使用三枚标签和附加关键词。"
             "专家中文简介 40–50 字。Skill 核对[技能说明](https://open.workbuddy.cn/docs/skill)中的名称和描述。"
             "本表统一采用最多 15 个 UTF-16 单元的短标题。", "",
             "每次更新从仓库根运行 `python3 tools/listing/verify_search.py --write`，去掉 `--write` 可检查差异。"
             "校验只证明选定的词出现在候选包中。排名、曝光和安装需在上线后按同一时间窗单独观察。", ""]
    for group, note in (("已写入候选包", "下表直接取自 ZIP。测试词在名称、简介、专家标签和关键词或 Skill 的触发描述中逐个匹配。"),
                        ("下版文案", "左列保留仓库原名，右列为准备更新时使用的标题、简介和建议词。审核中、已发布和历史归档均未重打包。"),
                        ("保留记录", "不另开入口，不送审。")):
        selected = [r for r in rows if r["section"] == group]
        lines += [f"## {group}（{len(selected)}）", "", note, ""]
        if group == "保留记录":
            lines.extend(f"- [{r['original']}](../../{r['path']})　{r['desc']}" for r in selected)
        else:
            lines += ["| 当前包 | 展示名 | 简介 | "+("测试词" if group == "已写入候选包" else "建议词")+" |", "|---|---|---|---|"]
            for r in selected:
                label = r["kind"]+" "+(r["version"] if group == "已写入候选包" else r["original"])
                lines.append(f"| [{label}](../../{r['path']}) | {r['title']} | {r['desc']} | {'、'.join(r['terms'])} |")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    rows = list(make_rows())
    path = HERE / "search.md"
    expected = render(rows)
    if args.write:
        path.write_text(expected, encoding="utf-8")
    assert path.read_text(encoding="utf-8") == expected, "请复核变更后重新生成 search.md"
    assert all((ROOT / r["path"]).is_file() for r in rows)
    print(len(rows), "products,", len(TASKS), "candidate ZIPs,", sum(map(len, TASKS.values())), "sample phrases found")
