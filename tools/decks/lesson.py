def read_plan(path):
    def unique(pairs):
        check(len(dict(pairs)) == len(pairs), "教案有重复字段。")
        return dict(pairs)

    raw = safe_file(path, {".json"})
    check(len(raw) <= 100000, "请精简教案。")
    plan = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)

    def fields(obj, rules, extra=()):
        check(
            isinstance(obj, dict) and set(rules) <= set(obj) <= set(rules) | set(extra),
            "字段缺失或无法识别，请参照示例教案。",
        )
        for k, n in rules.items():
            obj[k] = short(obj[k], n, k)

    fields(
        plan,
        {"title": 20, "grade": 16, "goal": 36, "opening": 38, "exit": 38},
        ("minutes", "steps", "exercises"),
    )
    m = plan.get("minutes")
    check(type(m) == int and 5 <= m <= 180, "需要 5 至 180 分钟的课时。")
    for k in ("steps", "exercises"):
        check(
            isinstance(plan.get(k), list) and 1 <= len(plan[k]) <= 6,
            "需要 1–6 个讲解环节和 1–6 道练习。",
        )
    for step in plan["steps"]:
        fields(step, {"title": 22, "idea": 35, "example": 35, "note": 350}, ("bars",))
        bars = step.get("bars", [])
        check(isinstance(bars, list) and len(bars) <= 2, "最多两条分数带。")
        for pair in bars:
            check(
                isinstance(pair, list)
                and len(pair) == 2
                and all(type(x) == int for x in pair)
                and 0 <= pair[0] <= pair[1] <= 12
                and pair[1] > 0,
                "分数带须由涂色份数与总份数组成，最多 12 份。",
            )
    for ex in plan["exercises"]:
        fields(ex, {"question": 38, "answer": 45, "note": 350})
    check(
        m >= len(plan["steps"]) + len(plan["exercises"]) + 2,
        "课时不足，请减少环节或延长课时。",
    )
    return plan


def lesson(plan, out, demo):
    deck = new_deck()
    label = (
        plan["grade"]
        + "    /    "
        + str(plan["minutes"])
        + " 分钟"
        + ("    /    示范课" if demo else "")
    )
    groups = len(plan["steps"]) + len(plan["exercises"]) + 2
    base, extra = divmod(plan["minutes"], groups)

    def time(i):
        return f"建议 {base+int(i<extra)} 分钟"

    s = page(deck, label, time(0) + "，含导入。\n" + plan["opening"], True)
    text(s, plan["title"], 0.7, 1.8, 11.8, 1.34, 56, PAPER, True)
    text(s, "这节课要做到", 0.73, 4.34, 10, 0.44, 18, MINT, True)
    text(s, plan["goal"], 0.7, 5.02, 11.8, 0.86, 26, PAPER)
    s = page(
        deck, "开场提问   /   " + label, "沿用导入时间，先听两种解释。\n" + plan["goal"]
    )
    text(s, "想一想", 0.7, 1.64, 11.7, 1, 45, TEAL, True)
    text(s, plan["opening"], 0.72, 3.3, 11.9, 1.05, 32, INK, True)
    text(s, "先自己想，再向同桌解释理由。", 0.72, 5.95, 11.6, 0.55, 21, CORAL)
    for j, step in enumerate(plan["steps"], 1):
        s = page(deck, "讲解    /    " + label, time(j) + "\n" + step["note"])
        text(s, step["title"], 0.7, 1.25, 12, 0.9, 35, INK, True)
        text(s, step["idea"], 0.7, 2.43, 11.9, 0.72, 26, TEAL, True)
        if step.get("bars"):
            for r, (part, total) in enumerate(step["bars"]):
                y = 3.55 + r * 0.89
                text(s, f"{part} / {total}", 0.72, y, 1.69, 0.62, 23, INK, True)
                for col in range(total):
                    box(
                        s,
                        2.53 + col * 10 / total,
                        y,
                        10 / total - 0.035,
                        0.62,
                        TEAL if col < part else "CBDAD3",
                    )
            text(s, step["example"], 0.7, 5.95, 11.9, 0.7, 24)
        else:
            box(s, 0.7, 3.96, 0.08, 1.72, CORAL)
            text(s, "课堂示例", 1.03, 3.98, 10, 0.45, 17, CORAL, True)
            text(s, step["example"], 1.03, 4.64, 11.37, 0.84, 26, INK, True)
    for j, ex in enumerate(plan["exercises"], 1):
        tag = f"练习 {j:02}    /    " + label
        s = page(
            deck,
            tag,
            time(len(plan["steps"]) + j)
            + "，含讲评。\n"
            + ex["note"]
            + "\n参考答案："
            + ex["answer"],
            True,
        )
        text(s, "独立作答", 0.7, 1.62, 11.9, 0.9, 42, MINT, True)
        text(s, ex["question"], 0.7, 3.23, 11.9, 1.0, 33, PAPER, True)
        text(s, "写下答案，也写下你的理由。", 0.7, 5.93, 10, 0.58, 21, MINT)
        s = page(deck, f"讲评 {j:02}    /    " + label, ex["note"])
        text(s, ex["question"], 0.7, 1.35, 11.9, 0.81, 24)
        box(s, 0.7, 2.62, 11.9, 0.035, TEAL)
        text(s, "参考答案", 0.7, 3.2, 11, 0.55, 19, CORAL, True)
        text(s, ex["answer"], 0.7, 4.08, 11.9, 1.06, 30, TEAL, True)
    s = page(
        deck,
        "离堂任务    /    " + label,
        time(groups - 1) + "\n请按学习目标检查学生的独立回答。",
    )
    text(s, "离开教室前", 0.7, 1.47, 11.9, 1.1, 44, INK, True)
    text(s, plan["exit"], 0.7, 3.1, 11.9, 0.97, 30, TEAL, True)
    text(s, "回看学习目标", 0.73, 5.22, 10, 0.44, 17, CORAL, True)
    text(s, plan["goal"], 0.7, 5.84, 11.9, 0.7, 23)
    save(deck, out)
    return {
        "slides": len(deck.slides),
        "exercises": len(plan["exercises"]),
        "minutes": plan["minutes"],
    }


def main():
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--demo", action="store_true")
    g.add_argument("--plan", type=Path)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    return lesson(read_plan(REF / "lesson.json" if a.demo else a.plan), a.out, a.demo)


if __name__ == "__main__":
    run_cli(main)
