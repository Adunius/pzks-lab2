"""Консольний інтерфейс ЛР 2 (ПЗКС): дерево паралельної форми виразу.

    python main.py                       - інтерактивний режим (порожній рядок - вихід)
    python main.py "a+b+c+d"             - один вираз
    python main.py -f tests.txt          - вирази з файлу (по одному в рядку)
    python main.py "a+b+c+d" --svg t.svg - додатково зберегти дерево як картинку (SVG)
"""
import sys
from analyzer import mark_line
from pipeline import process
from ptree import op_text, to_svg
from simplify import fmt_num


def show(expr, svg_path=None):
    rep = process(expr)
    print(f"Вираз: {expr}")

    if rep.lab1_issues:
        print("Вираз некоректний (перевірка з ЛР 1) - дерево не будується.")
        for line in mark_line(rep._lab1):
            print(line)
        for n, i in enumerate(rep.lab1_issues, 1):
            print(f"{n:>2}. {i}")
        print()
        return rep

    if rep.zero_div:
        print("Знайдено недопустимі операції (ділення на нуль) - дерево не будується:")
        for n, (idx, term, den, what) in enumerate(rep.zero_div, 1):
            print(f"{n:>2}. доданок №{idx} «{term}»: {what}, проблемний фрагмент «{den}»")
        print()
        return rep

    print(f"Спрощений вираз: {rep.simplified}")
    if rep.value is not None:
        print(f"Вираз є константою, значення: {fmt_num(rep.value)}\n")
        return rep
    if not rep.tier_list:
        print("Операцій немає: вираз складається з одного операнда.\n")
        return rep

    print("Ярусно-паралельна форма:")
    for k, tier in enumerate(rep.tier_list, 1):
        ops = ";   ".join(f"{n.name} = {op_text(n)}" for n in tier)
        print(f"  Ярус {k}: {ops}")
    st = rep.stats
    print(f"Висота (кількість ярусів): {st['height']}   Ширина (макс. операцій у ярусі): {st['width']}")
    print(f"Усього операцій: {st['ops']}   Прискорення (операцій/ярусів): {st['speedup']:.2f}")
    print(f"Дерево: {rep.tree_text}")
    if svg_path:
        with open(svg_path, "w", encoding="utf-8") as f:
            f.write(to_svg(rep.root, rep.tier_list, title=expr))
        print(f"Зображення дерева збережено: {svg_path}")
    print()
    return rep


def main(argv):
    svg = None
    if "--svg" in argv:
        i = argv.index("--svg")
        svg = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if argv[:1] == ["-f"] and len(argv) > 1:
        with open(argv[1], encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\n")
                if line.strip():
                    show(line, svg)
    elif argv:
        show(" ".join(argv), svg)
    else:
        print("Введіть арифметичний вираз (порожній рядок - вихід)")
        while True:
            try:
                s = input("> ")
            except EOFError:
                break
            if not s.strip():
                break
            show(s, svg)


if __name__ == "__main__":
    main(sys.argv[1:])
