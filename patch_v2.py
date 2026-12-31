#!/usr/bin/env python3
"""Патч RD5 Launcher v2:
   1. Автоустановка Python-зависимостей при старте
   2. Автозагрузка зависимостей модов (Modrinth + CurseForge)
   3. Редактор скинов: кнопка «📂 Загрузить PNG»
   4. Диалог сервера: высота 720 — кнопка «Создать» видна
   5. Обложка: автоудаление белого фона + увеличенные размеры
   6. Шапка: только логотип (без «RD5 LAUNCHER v5.4»), иконка окна 256×256
"""
import re, sys
from pathlib import Path

f = Path("rd5_launcher.py")
if not f.exists():
    sys.exit("❌ rd5_launcher.py не найден. Запусти в папке лаунчера.")

src = f.read_text(encoding="utf-8")

if "_ensure_deps" in src and "_install_recursive" in src and "_load_png" in src:
    print("✅ Уже пропатчено. Выход."); sys.exit(0)

Path("rd5_launcher.py.bak").write_text(src, encoding="utf-8")
print("📦 Бэкап: rd5_launcher.py.bak\n")

# ── 1. Автоустановка Python-зависимостей ─────────────────────────────
OLD_TOP = """import os, sys, json, uuid, time, hashlib, zipfile, subprocess, threading, webbrowser
import re, shutil, platform, queue, base64, io
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
import customtkinter as ctk"""

NEW_TOP = """import os, sys, json, uuid, time, hashlib, zipfile, subprocess, threading, webbrowser
import re, shutil, platform, queue, base64, io
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

def _ensure_deps():
    \"\"\"Автоустановка Python-зависимостей при первом запуске.\"\"\"
    import importlib.util
    need = []
    for mod, pkg in [("requests", "requests"), ("customtkinter", "customtkinter"), ("PIL", "pillow")]:
        try:
            if importlib.util.find_spec(mod) is None:
                need.append(pkg)
        except Exception:
            need.append(pkg)
    if need:
        print(f"[RD5] Устанавливаю зависимости: {', '.join(need)}")
        import subprocess as _sp
        for pkg in need:
            try:
                _sp.check_call([sys.executable, "-m", "pip", "install", "--quiet", pkg])
            except Exception as e:
                print(f"[RD5] ⚠ Не удалось: {pkg}: {e}")

_ensure_deps()

import requests
import customtkinter as ctk"""

if OLD_TOP not in src: sys.exit("❌ Блок импортов не найден")
src = src.replace(OLD_TOP, NEW_TOP, 1)
print("✅ 1/6 Автоустановка Python-зависимостей")

# ── 2. ModBrowser._install → рекурсивная загрузка зависимостей ───────
NEW_INSTALL = '''    def _install(self, hit):
        def worker():
            try:
                visited, installed = set(), []
                self._install_recursive(hit, hit["source"], visited, installed)
                mps = load_modpacks()
                for i, mp in enumerate(mps):
                    if mp["name"] == self.modpack["name"]:
                        mps[i] = self.modpack; break
                save_modpacks(mps)
                msg = f"✅ Установлено файлов: {len(installed)}"
                self.after(0, lambda: messagebox.showinfo("Файл", msg))
                self.after(0, self._show)
                if self.on_change: self.on_change()
            except Exception as e:
                self.after(0, lambda m=str(e): messagebox.showerror("Файл", m))
        threading.Thread(target=worker, daemon=True).start()

    def _install_recursive(self, hit, src, visited, installed):
        pid = str(hit.get("project_id", ""))
        key = f"{src}:{pid}"
        if key in visited: return
        visited.add(key)
        loader = None if self.ptype == "resourcepack" else self.modpack["loader"]
        mc = self.modpack["mc_version"]
        if src == "modrinth":
            versions = self.modrinth.get_versions(pid, mc, loader)
            if not versions: raise Exception(f"Modrinth: нет версии для {hit.get('title', pid)}")
            v = versions[0]; f = v["files"][0]
            url, fname = f["url"], f["filename"]
            deps = [{"source": "modrinth", "project_id": d["project_id"],
                     "title": d.get("project_id", "?")}
                    for d in v.get("dependencies", [])
                    if d.get("dependency_type") == "required" and d.get("project_id")]
        else:
            files = self.curseforge.get_files(pid, mc, loader)
            if not files: raise Exception(f"CurseForge: нет версии для {hit.get('title', pid)}")
            f = files[0]
            url, fname = f.get("downloadUrl"), f.get("fileName")
            if not url: raise Exception("Требуется ручная загрузка с CurseForge")
            deps = [{"source": "curseforge", "project_id": str(d["modId"]),
                     "title": f"mod#{d['modId']}"}
                    for d in f.get("dependencies", [])
                    if d.get("relationType") == 3 and d.get("modId")]
        target = get_modpack_game_dir(self.modpack) / self.target
        target.mkdir(parents=True, exist_ok=True)
        dest = target / fname
        if not dest.exists():
            r = _DOWNLOADER.session.get(url, timeout=120, stream=True)
            r.raise_for_status()
            with open(dest, "wb") as fh:
                for chunk in r.iter_content(65536): fh.write(chunk)
        existing_ids = {str(x.get("project_id", "")) for x in self.modpack.get(self.target, [])}
        if pid not in existing_ids or not pid:
            self.modpack.setdefault(self.target, []).append({
                "name": hit.get("title", fname), "source": src,
                "filename": fname, "project_id": pid})
        installed.append(hit.get("title", fname))
        print(f"[RD5] Установлено: {fname} (зависимостей: {len(deps)})")
        for dep in deps:
            try:
                self._install_recursive(dep, dep["source"], visited, installed)
            except Exception as e:
                print(f"[RD5] Зависимость {dep.get('title')} пропущена: {e}")

'''

m = re.search(r'    def _install\(self, hit\):.*?(?=^    def |^class |\Z)', src, re.M | re.S)
if not m: sys.exit("❌ ModBrowser._install не найден")
src = src[:m.start()] + NEW_INSTALL + src[m.end():]
print("✅ 2/6 Автоустановка зависимостей модов")

# ── 3. SkinEditor: кнопка «Загрузить PNG» ────────────────────────────
OLD_BTN = '''        ctk.CTkButton(top, text="🗑 Очистить", command=self._clear,
                      fg_color=CARD, hover_color=CARD_HOVER,
                      width=120).pack(side="left", padx=4)'''
NEW_BTN = '''        ctk.CTkButton(top, text="🗑 Очистить", command=self._clear,
                      fg_color=CARD, hover_color=CARD_HOVER,
                      width=120).pack(side="left", padx=4)
        ctk.CTkButton(top, text="📂 Загрузить PNG", command=self._load_png,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      width=180).pack(side="left", padx=4)'''
if OLD_BTN not in src: sys.exit("❌ Кнопка 'Очистить' не найдена")
src = src.replace(OLD_BTN, NEW_BTN, 1)

OLD_CLEAR = '''    def _clear(self):
        self.pixels = [[(0, 0, 0, 0) for _ in range(64)] for _ in range(64)]
        self._draw_grid()'''
NEW_CLEAR = '''    def _clear(self):
        self.pixels = [[(0, 0, 0, 0) for _ in range(64)] for _ in range(64)]
        self._draw_grid()

    def _load_png(self):
        if not HAS_PIL:
            messagebox.showerror("Скин", "Pillow не установлен"); return
        path = filedialog.askopenfilename(title="Выберите PNG 64×64",
                                          filetypes=[("PNG", "*.png")])
        if not path: return
        try:
            img = Image.open(path).convert("RGBA")
            if img.size != (64, 64):
                img = img.resize((64, 64))
            px = img.load()
            for y in range(64):
                for x in range(64):
                    self.pixels[y][x] = px[x, y]
            self._draw_grid()
        except Exception as e:
            messagebox.showerror("Скин", str(e))'''
if OLD_CLEAR not in src: sys.exit("❌ SkinEditor._clear не найден")
src = src.replace(OLD_CLEAR, NEW_CLEAR, 1)
print("✅ 3/6 SkinEditor: кнопка «📂 Загрузить PNG»")

# ── 4. Диалог сервера: высота 720 ────────────────────────────────────
OLD_DLG = 'dlg.geometry("520x500"); dlg.configure(fg_color=BG); dlg.grab_set()'
NEW_DLG = 'dlg.geometry("520x720"); dlg.configure(fg_color=BG); dlg.grab_set()'
if OLD_DLG not in src: sys.exit("❌ Диалог сервера не найден")
src = src.replace(OLD_DLG, NEW_DLG, 1)
print("✅ 4/6 Диалог сервера: 720px (кнопка «Создать» видна)")

# ── 5. Обложка: автообрезка белого фона + размеры ────────────────────
OLD_COVER_MAKE = '''def make_ctk_cover(size=(36, 36)):
    if not HAS_PIL or not COVER_PATH or not COVER_PATH.exists():
        return None
    try:
        img = Image.open(COVER_PATH).convert("RGBA")
        return ctk.CTkImage(light_image=img, dark_image=img, size=size)
    except Exception:
        return None'''

NEW_COVER_MAKE = '''def _smart_prepare_cover(img, size):
    """Авто-обрезка белого фона + вписать в квадрат."""
    try:
        img = img.convert("RGBA")
        rgb = img.convert("RGB")
        corner = rgb.getpixel((0, 0))
        if corner[0] > 230 and corner[1] > 230 and corner[2] > 230:
            gray = rgb.convert("L")
            mask = gray.point(lambda x: 0 if x > 240 else 255, '1')
            bbox = mask.getbbox()
            if bbox:
                img = img.crop(bbox)
        w, h = img.size
        scale = size / max(w, h)
        nw, nh = max(1, int(w * scale)), max(1, int(h * scale))
        img = img.resize((nw, nh), Image.LANCZOS)
        canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        canvas.paste(img, ((size - nw) // 2, (size - nh) // 2))
        return canvas
    except Exception:
        return img.resize((size, size), Image.LANCZOS)

def make_ctk_cover(size=(36, 36)):
    if not HAS_PIL or not COVER_PATH or not COVER_PATH.exists():
        return None
    try:
        img = Image.open(COVER_PATH).convert("RGBA")
        img = _smart_prepare_cover(img, size[0])
        return ctk.CTkImage(light_image=img, dark_image=img, size=size)
    except Exception:
        return None'''

if OLD_COVER_MAKE not in src: sys.exit("❌ make_ctk_cover не найдена")
src = src.replace(OLD_COVER_MAKE, NEW_COVER_MAKE, 1)

src = src.replace('make_ctk_cover((36, 36))', 'make_ctk_cover((64, 64))')
src = src.replace('make_ctk_cover((96, 96))', 'make_ctk_cover((144, 144))')
src = src.replace('make_ctk_cover((54, 54))', 'make_ctk_cover((64, 64))')
print("✅ 5/6 Обложка: авто-обрезка + размеры 64/144/64")

# ── 6. Шапка: только логотип + иконка 256×256 ────────────────────────
OLD_HEADER = '''        if self._cover_small:
            ctk.CTkLabel(left_top, text="", image=self._cover_small).pack(side="left", padx=(0, 10))
        ctk.CTkLabel(left_top, text="RD5 LAUNCHER v5.4",
                     font=("Segoe UI", 20, "bold"),
                     text_color=ACCENT).pack(side="left")'''

NEW_HEADER = '''        if self._cover_small:
            ctk.CTkLabel(left_top, text="", image=self._cover_small).pack(side="left", padx=(0, 12))
        else:
            ctk.CTkLabel(left_top, text="RD5",
                         font=("Segoe UI", 22, "bold"),
                         text_color=ACCENT).pack(side="left")
        ctk.CTkLabel(left_top, text="v5.4",
                     font=("Segoe UI", 11),
                     text_color=TEXT_DIM).pack(side="left", padx=(6, 0))'''

if OLD_HEADER not in src: sys.exit("❌ Header не найден")
src = src.replace(OLD_HEADER, NEW_HEADER, 1)

# Заголовок окна без версии (убирает «синюю штуку» на таскбаре)
src = src.replace('self.title("RD5 Launcher v5.4")', 'self.title("RD5")', 1)

OLD_ICON = '''        try:
            if HAS_PIL and COVER_PATH and COVER_PATH.exists():
                self._win_icon_img = ImageTk.PhotoImage(Image.open(COVER_PATH).resize((64, 64)))
                self.iconphoto(True, self._win_icon_img)
        except Exception:
            pass'''

NEW_ICON = '''        try:
            if HAS_PIL:
                if COVER_PATH and COVER_PATH.exists():
                    _im = Image.open(COVER_PATH).convert("RGBA")
                    _im = _smart_prepare_cover(_im, 256)
                else:
                    _im = Image.new("RGBA", (256, 256), (34, 255, 34, 255))
                self._win_icon_img = ImageTk.PhotoImage(_im)
                self.iconphoto(True, self._win_icon_img)
        except Exception:
            pass'''

if OLD_ICON not in src: sys.exit("❌ Блок иконки окна не найден")
src = src.replace(OLD_ICON, NEW_ICON, 1)
print("✅ 6/6 Header без текста, иконка окна 256×256")

# ── Save ─────────────────────────────────────────────────────────────
f.write_text(src, encoding="utf-8")
print("\n✅ Готово!\n")
print("Запусти: python rd5_launcher.py")
print("Откат:   copy rd5_launcher.py.bak rd5_launcher.py")