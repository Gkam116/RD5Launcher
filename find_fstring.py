import ast, sys

path = sys.argv[1] if len(sys.argv) > 1 else "rd5_launcher.py"
src = open(path, encoding="utf-8").read()

try:
    ast.parse(src)
    print("✅ Синтаксис OK")
except SyntaxError as e:
    print(f"❌ Line {e.lineno}, col {e.offset}: {e.msg}")
    lines = src.splitlines()
    for i in range(max(0, e.lineno - 3), min(len(lines), e.lineno + 2)):
        mark = ">>>" if i + 1 == e.lineno else "   "
        print(f"{mark} {i+1}: {lines[i]}")