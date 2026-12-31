#!/usr/bin/env python3
"""Патчер RD5 Launcher: добавляет обложки модов и сборок.

Запуск: python patch_icons.py
Требует: rd5_launcher.py в текущей папке
Делает бэкап rd5_launcher.py.bak (можно откатить вручную)
"""
import re, sys
from pathlib import Path

f = Path("rd5_launcher.py")
if not f.exists():
    sys.exit("❌ rd5_launcher.py не найден. Запусти в папке лаунчера.")

src = f.read_text(encoding="utf-8")

if "_fetch_icon_ctk" in src:
    print("✅ Уже пропатчено. Выход.")
    sys.exit(0)

Path("rd5_launcher.py.bak").write_text(src, encoding="utf-8")
print("📦 Бэкап: rd5_launcher.py.bak")

# ── 1. Хелпер + кэш ────────────────────────────────────────────────
anchor = "_DOWNLOADER = Downloader(GAME_DIR)\n"
if anchor not in src:
    sys.exit("❌ Anchor _DOWNLOADER не найден")
helper = anchor + '''
_ICON_CTK_CACHE = {}

def _fetch_icon_ctk(url, size=(54, 54)):
    """Скачивает иконку (Modrinth/CF) и возвращает CTkImage. Кэширует."""
    if not HAS_PIL or not url:
        return None
    key = (url, size)
    if key in _ICON_CTK_CACHE:
        return _ICON_CTK_CACHE[key]
    try:
        r = _DOWNLOADER.session.get(url, timeout=10)
        r.raise_for_status()
        img = Image.open(io.BytesIO(r.content)).convert("RGBA")
        ck = ctk.CTkImage(light_image=img, dark_image=img, size=size)
        _ICON_CTK_CACHE[key] = ck
        return ck
    except Exception:
        return None
'''
src = src.replace(anchor, helper, 1)
print("✅ 1/5 _fetch_icon_ctk добавлен")

# ── 2. icon_url в _do_search_now (ModBrowser + ModpackBrowser) ──────
OLD_MR = '                  "downloads": h.get("downloads", 0)} for h in hits]'
NEW_MR = ('                  "downloads": h.get("downloads", 0),\n'
          '                  "icon_url": h.get("icon_url")} for h in hits]')
OLD_CF = '                  "downloads": m.get("downloadCount", 0)} for m in hits]'
NEW_CF = ('                  "downloads": m.get("downloadCount", 0),\n'
          '                  "icon_url": (m.get("logo") or {}).get("thumbnailUrl")} for m in hits]')

if src.count(OLD_MR) != 2:
    sys.exit(f"❌ Modrinth-списков: {src.count(OLD_MR)} (нужно 2)")
if src.count(OLD_CF) != 2:
    sys.exit(f"❌ CurseForge-списков: {src.count(OLD_CF)} (нужно 2)")
src = src.replace(OLD_MR, NEW_MR).replace(OLD_CF, NEW_CF)
print("✅ 2/5 icon_url добавлен в оба _do_search_now")

# ── 3. _card для ModBrowser (первый) ────────────────────────────────
MOD_CARD = '''    def _card(self, hit):
        installed = self._is_installed(hit)
        c = ctk.CTkFrame(self.result_frame, fg_color=CARD, corner_radius=12, height=88)
        c.pack(fill="x", pady=4, padx=4); c.pack_propagate(False)
        fb = "🎨" if self.ptype == "resourcepack" else "📦"
        lbl = ctk.CTkLabel(c, text=fb, font=("Segoe UI", 30), width=70, text_color=TEXT)
        lbl.pack(side="left", padx=8)
        u = hit.get("icon_url")
        if u and HAS_PIL:
            k = (u, (54, 54))
            if k in _ICON_CTK_CACHE:
                lbl.configure(text="", image=_ICON_CTK_CACHE[k])
                lbl._img_ref = _ICON_CTK_CACHE[k]
            else:
                def _l(url=u, lb=lbl):
                    ck = _fetch_icon_ctk(url, (54, 54))
                    if ck:
                        def _u():
                            try:
                                lb.configure(text="", image=ck)
                                lb._img_ref = ck
                            except Exception:
                                pass
                        try: self.after(0, _u)
                        except Exception: pass
                threading.Thread(target=_l, daemon=True).start()
        info = ctk.CTkFrame(c, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True, padx=6, pady=8)
        ctk.CTkLabel(info, text=hit["title"], font=("Segoe UI", 12, "bold"),
                     text_color=TEXT).pack(anchor="w")
        ctk.CTkLabel(info, text=f"{hit['source']} · ⬇ {hit['downloads']}",
                     font=("Segoe UI", 10), text_color=TEXT_DIM).pack(anchor="w")
        ctk.CTkLabel(info, text=(hit.get("description") or "")[:110],
                     font=("Segoe UI", 10), text_color=TEXT_DIM).pack(anchor="w")
        if installed:
            ctk.CTkButton(c, text="✓ Установлено", width=130, height=36,
                          fg_color=ACCENT, hover_color=ACCENT_HOVER,
                          text_color=BG if ctk.get_appearance_mode() == "Light" else TEXT,
                          state="disabled").pack(side="right", padx=10)
        else:
            ctk.CTkButton(c, text="⬇", width=50, height=36,
                          fg_color=ACCENT, hover_color=ACCENT_HOVER,
                          command=lambda h=hit: self._install(h)).pack(side="right", padx=10)

'''

# ── 4. _card для ModpackBrowser (второй) ────────────────────────────
PACK_CARD = '''    def _card(self, hit):
        c = ctk.CTkFrame(self.result_frame, fg_color=CARD, corner_radius=12, height=88)
        c.pack(fill="x", pady=4, padx=4); c.pack_propagate(False)
        lbl = ctk.CTkLabel(c, text="📦", font=("Segoe UI", 30), width=70, text_color=TEXT)
        lbl.pack(side="left", padx=8)
        u = hit.get("icon_url")
        if u and HAS_PIL:
            k = (u, (54, 54))
            if k in _ICON_CTK_CACHE:
                lbl.configure(text="", image=_ICON_CTK_CACHE[k])
                lbl._img_ref = _ICON_CTK_CACHE[k]
            else:
                def _l(url=u, lb=lbl):
                    ck = _fetch_icon_ctk(url, (54, 54))
                    if ck:
                        def _u():
                            try:
                                lb.configure(text="", image=ck)
                                lb._img_ref = ck
                            except Exception:
                                pass
                        try: self.after(0, _u)
                        except Exception: pass
                threading.Thread(target=_l, daemon=True).start()
        info = ctk.CTkFrame(c, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True, padx=6, pady=8)
        ctk.CTkLabel(info, text=hit["title"], font=("Segoe UI", 12, "bold"),
                     text_color=TEXT).pack(anchor="w")
        ctk.CTkLabel(info, text=f"{hit['source']} · ⬇ {hit['downloads']}",
                     font=("Segoe UI", 10), text_color=TEXT_DIM).pack(anchor="w")
        ctk.CTkLabel(info, text=(hit.get("description") or "")[:110],
                     font=("Segoe UI", 10), text_color=TEXT_DIM).pack(anchor="w")
        ctk.CTkButton(c, text="⬇", width=50, height=36,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      command=lambda h=hit: self._install(h)).pack(side="right", padx=10)

'''

# Найти оба _card (в ModBrowser и ModpackBrowser) и заменить
matches = list(re.finditer(
    r'^    def _card\(self, hit\):.*?(?=^    def |^class |\Z)',
    src, re.M | re.S
))
if len(matches) != 2:
    sys.exit(f"❌ _card: найдено {len(matches)} (нужно 2). "
             f"Проверь классы ModBrowser и ModpackBrowser.")

src = src[:matches[1].start()] + PACK_CARD + src[matches[1].end():]
src = src[:matches[0].start()] + MOD_CARD + src[matches[0].end():]
print("✅ 3-4/5 оба _card заменены")

# ── 5. Сохранить ────────────────────────────────────────────────────
f.write_text(src, encoding="utf-8")
print("✅ 5/5 файл записан")
print()
print("🚀 Запусти: python rd5_launcher.py")
print("📦 Сборки → 📂 Моды — обложки должны появиться.")
print("💡 Откат: copy rd5_launcher.py.bak rd5_launcher.py")