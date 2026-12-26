"""Re-score frozen, anonymous 3-way Chinese editing ballots using stdlib."""

from pathlib import Path
from statistics import mean
from collections import Counter
import json

base = Path(__file__).parent
names = ["原稿", "普通", "技能"]


def ballots(rows):
    assert [r["id"] for r in rows] == [f"{i:02d}" for i in range(1, 31)]
    assert sorted(Counter(r["genre"] for r in rows).values()) == [6] * 5
    assert sum(bool(r["samples"]) for r in rows) == 20
    assert sum(r["natural"] for r in rows) == 10
    assert set(Counter(tuple(r["order"]) for r in rows).values()) == {5}
    result = []
    for r in rows:
        d = 3 if r["samples"] else 2
        assert sorted(r["order"]) == sorted(names)
        points = {n: [] for n in names}
        assert len(r["votes"]) == 2
        for v, order in zip(r["votes"], [r["order"], r["order"][::-1]]):
            for label, n in zip("ABC", order):
                x = v[label]
                assert len(x) == 3 and all(
                    type(i) == int and 1 <= i <= 5 for i in x[:d]
                )
                assert d == 3 or x[2] is None
                points[n].append(x[:d])
            for a in names:
                for b in names:
                    if r["texts"][a] == r["texts"][b]:
                        assert points[a] == points[b]
        result.append(
            (r, {n: [mean(z) for z in zip(*pts)] for n, pts in points.items()})
        )
    return result


def summarize(group):
    wins = {}
    for other in names[:2]:
        margins = [sum(s["技能"]) - sum(s[other]) for r, s in group]
        wins[other] = [
            sum(x > 0 for x in margins),
            margins.count(0),
            sum(x < 0 for x in margins),
        ]
    avg = {
        n: [
            (
                round(mean(l), 3)
                if (l := [s[n][d] for r, s in group if len(s[n]) > d])
                else None
            )
            for d in range(3)
        ]
        for n in names
    }
    return {"篇数": len(group), "技能胜平负": wins, "自然度、实用性、口吻": avg}


def report(rows):
    points = ballots(rows)
    groups = {
        "整体": points,
        "有样稿": [v for v in points if v[0]["samples"]],
        "无样稿": [v for v in points if not v[0]["samples"]],
        "原本自然": [v for v in points if v[0]["natural"]],
    }
    for g in dict.fromkeys(r["genre"] for r in rows):
        groups[g] = [v for v in points if v[0]["genre"] == g]
    return {g: summarize(p) for g, p in groups.items()}


if __name__ == "__main__":
    review = {}
    reference = None
    for name in ("blind", "repeat", "paired", "release", "locked"):
        rows = json.loads((base / f"{name}.json").read_text())
        if reference is None:
            reference = rows
        for a, b in zip(reference, rows):
            assert all(
                a[k] == b[k]
                for k in [
                    "id",
                    "genre",
                    "samples",
                    "request",
                    "checks",
                    "natural",
                    "anchors",
                ]
            )
            assert all(a["texts"][k] == b["texts"][k] for k in ["普通", "原稿"])
            assert all(t in a["texts"]["原稿"] for t in a["anchors"])
        review[name] = report(rows)
    early = json.loads((base / "release.json").read_text())
    assert {
        a["id"] for a, b in zip(early, rows) if a["texts"]["技能"] != b["texts"]["技能"]
    } == set("01 02 03 04 06 09 12 13 16 17 18 19 21 22 23 24 26 27 29 30".split())
    for version, items in json.loads((base / "pairs.json").read_text()).items():
        assert len(items) == 4
        for r in items:
            assert set(r["answer"].values()) == {"甲", "乙"}
            assert r["matched"] == all(r["answer"][k] == r["vote"][k] for k in "XY")
            assert all(
                v not in r["samples"][label] for label, v in r["held_out"].items()
            )
        review[version] = sum(x["matched"] for x in items)
    print(json.dumps(review, ensure_ascii=False, indent=2))
