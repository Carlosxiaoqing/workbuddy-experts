"""Reproduce simulated post-edit distance and clustered differences with stdlib."""

import json
import itertools
from pathlib import Path
from collections import Counter
import random
from statistics import mean, median

BASE = Path(__file__).parent
ARMS = ["plain", "paste", "profile"]


def read(file):
    return json.loads((BASE / file).read_text())


def norm(s):
    return s.replace("\r\n", "\n").replace("\r", "\n").strip()


def edits(a, b):
    a, b = norm(a), norm(b)
    if a == b:
        return 0
    while a and b and a[-1] == b[-1]:
        a = a[:-1]
        b = b[:-1]
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    a, b = a[i:], b[i:]
    if len(a) < len(b):
        a, b = b, a
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(prev[j] + 1, row[-1] + 1, prev[j - 1] + int(x != y)))
        prev = row
    return prev[-1]


def patch(s, changes):
    if isinstance(changes, str):
        assert changes.strip()
        return changes
    assert isinstance(changes, list)
    for a, b in changes:
        assert (
            isinstance(a, str) and isinstance(b, str) and len(a) > 0 and s.count(a) == 1
        ), (a, s.count(a))
        s = s.replace(a, b, 1)
    assert s.strip()
    return s


def compare(rows):
    assert (
        len(rows) == 30
        and sorted(Counter(r["author"] for r in rows).values()) == [3] * 10
    )
    assert set(Counter(tuple(r["order"]) for r in rows).values()) == {5}
    assert len(set(r["draft"] for r in rows)) == 30
    assert sorted(Counter(r["genre"] for r in rows).values()) == [6] * 5
    allscores = []
    for j, r in enumerate(rows):
        assert r["id"] == f"{j+1:02}" and sorted(r["order"]) == sorted(
            r["audit"]
        ) == sorted(ARMS)
        s = {a: [] for a in ARMS}
        for ballot, order in zip(
            r["ballots"], (r["order"], r["order"][::-1]), strict=True
        ):
            for label, arm in zip("ABC", order):
                t = r["texts"][arm]
                final = patch(t, ballot[label])
                s[arm].append(edits(t, final))
        allscores.append(
            dict(
                id=r["id"],
                author=r["author"],
                genre=r["genre"],
                length=len(norm(r["draft"])),
                scores=s,
            )
        )
    return allscores


def totals(group, j=None):
    p = {
        a: [mean(x["scores"][a]) if j is None else x["scores"][a][j] for x in group]
        for a in ARMS
    }
    s = {a: sum(v) for a, v in p.items()}
    out = dict(
        total=s,
        each={a: round(mean(v), 2) for a, v in p.items()},
        per100={
            a: round(100 * v / sum(x["length"] for x in group), 2) for a, v in s.items()
        },
        zero={a: sum(n == 0 for n in v) for a, v in p.items()},
        med={a: median(v) for a, v in p.items()},
    )
    for a in ARMS[:2]:
        d = [x - y for x, y in zip(p[a], p["profile"])]
        out[a] = dict(
            saved=round((s[a] - s["profile"]) / s[a] * 100, 2) if s[a] else None,
            wtl=[sum(n > 0 for n in d), d.count(0), sum(n < 0 for n in d)],
        )
    return out


def bootstrap(authors, against):
    rng = random.Random(8417)
    vals = []
    for i in range(10000):
        draw = rng.choices(list(authors.values()), k=len(authors))
        x = sum(s["total"][against] for s in draw)
        y = sum(s["total"]["profile"] for s in draw)
        if x:
            vals.append(100 * (x - y) / x)
    if not vals:
        return None
    vals.sort()
    return [round(vals[int(q * len(vals))], 2) for q in (0.025, 0.975)]


def report(scores):
    def groups(key):
        return {
            g: totals([x for x in scores if x[key] == g])
            for g in sorted({x[key] for x in scores})
        }

    authors = groups("author")
    return dict(
        all=totals(scores),
        reviewers=[totals(scores, j) for j in range(2)],
        authors=authors,
        genres=groups("genre"),
        intervals={a: bootstrap(authors, a) for a in ARMS[:2]},
        better={
            a: sum(v["total"]["profile"] < v["total"][a] for v in authors.values())
            for a in ARMS[:2]
        },
    )


if __name__ == "__main__":
    assert (
        edits("你好", "你好") == 0
        and edits("好", "好啊") == 1
        and edits("ab", "ba") == 2
        and edits("kitten", "sitting") == 3
    )
    assert edits("发\r\n送", " 发\n送  ") == 0 and edits("来！？", "来。") == 2
    obj = report(compare(read("trial.json")))
    if (BASE / "result.json").exists():
        assert read("result.json") == obj
    print(json.dumps(obj, ensure_ascii=False, indent=2))

if __name__ == "__main__" and (BASE / "combined.json").exists():
    trial = read("trial.json")
    rerun = read("combined.json")
    for a, b in zip(trial, rerun, strict=True):
        assert all(a[k] == b[k] for k in ["id", "author", "request", "draft", "genre"])
        assert all(a["texts"][x] == b["texts"][x] for x in ("plain", "paste"))
    assert report(compare(rerun)) == read("combined-result.json")
    print(json.dumps(read("combined-result.json"), ensure_ascii=False, indent=2))
