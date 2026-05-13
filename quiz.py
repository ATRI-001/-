import random, sys
import core.config as cfg
import core.data as data

GROUP_SIZE = data.GROUP_SIZE


def quiz(words):
    if not words:
        print("单词库为空！")
        return
    total = correct = 0
    pool = words.copy()
    random.shuffle(pool)
    wrongs = []

    print(f"\n{'='*50}")
    print("  日语词汇测验 — 混合题型")
    print(f"  共 {len(pool)} 题")
    print(f"{'='*50}\n")

    for i, w in enumerate(pool, 1):
        total += 1
        is_type2 = data.has_kanji(w["jp"]) and random.random() < 0.5

        if is_type2:
            print(f"【第 {i}/{len(pool)} 题 · 选假名】")
            print(f"  {w['jp']}")
            correct_kana = w["kana"]
            distractors = [x["kana"] for x in words if x["kana"] != correct_kana]
            random.shuffle(distractors)
            options = [correct_kana] + distractors[:3]
            random.shuffle(options)
            labels = ["A", "B", "C", "D"]
            for lbl, opt in zip(labels, options):
                print(f"    {lbl}. {opt}")
            ans = input("  → 请选择：").strip().upper()
            selected = options[labels.index(ans)] if ans in labels else None
            if selected == correct_kana:
                print("  ✓ 正确！")
                correct += 1
            else:
                correct_idx = labels[options.index(correct_kana)]
                print(f"  ✗ 正确答案：{correct_kana}（{correct_idx}）")
                wrongs.append(w)
        else:
            print(f"【第 {i}/{len(pool)} 题 · 中译日】")
            print(f"  中文：{w['cn']}")
            if w["kana"]:
                print(f"  提示：{w['kana'][0]}{'〇' * (len(w['kana'])-1)}")
            ans = input("  → 请输入日语：").strip()
            if ans == w["jp"] or ans == w["kana"]:
                print("  ✓ 正确！")
                correct += 1
            else:
                print(f"  ✗ 正确答案：{w['jp']}（{w['kana']}）")
                wrongs.append(w)

    print(f"\n{'='*50}")
    print(f"  完成！总分：{correct}/{total}（{correct/total*100:.1f}%）")
    if wrongs:
        print(f"\n  错题回顾：")
        for w in wrongs:
            print(f"    {w['cn']} → {w['jp']}（{w['kana']}）")
    print(f"{'='*50}\n")

    if wrongs:
        again = input("是否重做错题？(y/n): ").strip().lower()
        if again == "y":
            quiz(wrongs)


def main():
    words, groups = data.try_load_all()
    if not words:
        print(f"错误：找不到数据文件或文件为空")
        print(f"请先使用 gui.py 导入词汇文件，或手动配置 config.json")
        sys.exit(1)

    print(f"已加载 {len(words)} 个单词，共 {len(groups)} 组（每组 {GROUP_SIZE} 个）")

    while True:
        print("\n选择练习组：")
        for i, g in enumerate(groups, 1):
            print(f"  {i:>2}. 第{i}组（{g[0]['jp']} ~ {g[-1]['jp']}）")
        print(f"  a. 全部词汇（{len(words)} 题）")

        choice = input("\n  请选择：").strip()
        if choice.lower() == "a":
            selected = words
        else:
            try:
                idx = int(choice) - 1
                if 0 <= idx < len(groups):
                    selected = groups[idx]
                else:
                    print(f"请输入 1-{len(groups)} 或 a")
                    continue
            except ValueError:
                print(f"请输入 1-{len(groups)} 或 a")
                continue

        quiz(selected)
        again = input("再来一轮？(y/n): ").strip().lower()
        if again != "y":
            break
    print("再见！")


if __name__ == "__main__":
    main()
