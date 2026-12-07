"""Автотести ЛР 2. Запуск: python test_lab2.py"""
from fractions import Fraction
from pipeline import process
from simplify import fmt_num
from memo_tests2 import TESTS

# код -> (спрощений вираз, висота, ширина, операцій)
TREE = {
    "М1": ("a + b + c + d + e + f + g + h", 3, 4, 7),
    "М2": ("a - b - c - d - e - f - g - h", 3, 4, 7),
    "М3": ("a/(b*c*d*e*f*g*h)", 3, 4, 7),
    "М4": ("a*(b - 4) - 2*b*c - c*d - a*c*d/(e*f*g) - g - h - i - j", 5, 8, 17),
    "P1": ("a + b + c + d + e + f + g + h", 3, 4, 7),
    "P2": ("a - b + c + d + e - f + g - h", 3, 4, 7),
    "S1": ("i + 0.5*e - 0.4", 2, 2, 3),
}
VALUES = {"E1": Fraction(1, 8), "E2": Fraction(-35), "E3": Fraction(39)}
EXPR = dict((c, e) for c, e, _ in TESTS)

EXTRA = [
    # (вираз, спрощений, висота, операцій)
    ("(A+B)+C/D+G+(K/L+M+N)", "A + B + C/D + G + K/L + M + N", 4, 8),
    ("a+a+b*c-c*b", "2*a", 1, 1),
    ("x/(y/z)", "x*z/y", 2, 2),
    ("-a-b", "-a - b", 2, 2),
    ("a^2+sin(x)*b", "a^2 + sin(x)*b", 3, 4),
]


def run():
    failed = total = 0

    def check(name, ok, detail=""):
        nonlocal failed, total
        total += 1
        print(("OK   " if ok else "FAIL ") + name)
        if not ok:
            failed += 1
            print("     " + detail)

    for code, (simp, h, w, ops) in TREE.items():
        r = process(EXPR[code])
        got = (r.simplified, r.stats.get("height"), r.stats.get("width"), r.stats.get("ops"))
        check(f"{code}: {EXPR[code]}", got == (simp, h, w, ops), f"отримано {got}")
    for code, val in VALUES.items():
        r = process(EXPR[code])
        check(f"{code}: {EXPR[code]} = {fmt_num(val)}", r.value == val, f"отримано {r.value}")
    r = process(EXPR["S2"])
    check("S2: три доданки з діленням на 0",
          [z[0] for z in r.zero_div] == [1, 2, 3] and r.root is None, f"отримано {r.zero_div}")
    for e, simp, h, ops in EXTRA:
        r = process(e)
        got = (r.simplified, r.stats["height"], r.stats["ops"])
        check(f"власний: {e}", got == (simp, h, ops), f"отримано {got}")
    r = process("a++b")
    check("некоректний вираз (ЛР 1) не доходить до дерева", bool(r.lab1_issues) and r.root is None)
    print(f"\nУсього: {total}, успішно: {total - failed}, помилок: {failed}")
    return failed


if __name__ == "__main__":
    raise SystemExit(1 if run() else 0)
