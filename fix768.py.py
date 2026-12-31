from pathlib import Path
import sys

p = Path(r"C:\Users\Kamil\Downloads\rd5_launcher\rd5_launcher\rd5_laun\rd5_launcher.py")
src = p.read_text(encoding="utf-8")

bad  = 'installer_url = f"NEOFORGE_MAVEN}/{forge_ver}/neoforge-{forge_ver}-installer.jar"'
good = 'installer_url = f"{NEOFORGE_MAVEN}/{forge_ver}/neoforge-{forge_ver}-installer.jar"'

if good in src:
    print("✅ Уже исправлено")
elif bad in src:
    p.write_text(src.replace(bad, good), encoding="utf-8")
    print("✅ Строка 768 исправлена")
else:
    print("⚠ Строка 768 не найдена — покажите её вручную")
    sys.exit(1)