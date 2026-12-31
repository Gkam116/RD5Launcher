#!/usr/bin/env python3
"""Патч RD5 Launcher v3:
   1. Просмотр/удаление установленных модов (кнопка в карточке сборки + в настройках)
   2. Бесконечный скролл в браузере модов (pagination 20+20+...)
   3. Карточки модов крупнее (140px, иконка 80×80, шрифты 14/11)
"""
import re, sys
from pathlib import Path

f = Path("rd5_launcher.py")
if not f.exists(): sys.exit("❌ rd5_launcher.py не найден. Запусти в папке лаунчера.")

src = f.read_text(encoding="utf-8")

if "def _fetch_more" in src and "def _open_installed_mods" in src:
    print("✅ Уже пропатчено. Выход."); sys.exit(0)

Path("rd5_launcher.py.bak3").write_text(src, encoding="utf-8")
print("📦 Бэкап: rd5_launcher.py.bak3\n")

# ── 1. Icon helper (если patch_v2 не применялся) ─────────────────────
if "_fetch_icon_ctk" not in src:
    anchor = "_DOWNLOADER = Downloader(GAME_DIR)\n"
    helper = anchor + '''
_ICON_CTK_CACHE = {}

def _fetch_icon_ctk(url, size=(80, 80)):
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
    print("✅ 1/8 _fetch_icon_ctk добавлен")
else:
    print("⏭ 1/8 _fetch_icon_ctk уже есть")

# ── 2. Modrinth.search: offset ───────────────────────────────────────
OLD_MR = '''    def search(self, q="", mc_version=None, loader=None, ptype="mod",
               sort="relevance", limit=20):
        facets = []
        if mc_version: facets.append([f"versions:{mc_version}"])
        if loader:     facets.append([f"categories:{loader}"])
        if ptype:      facets.append([f"project_type:{ptype}"])
        params = {"query": q, "limit": limit, "index": sort}'''
NEW_MR = '''    def search(self, q="", mc_version=None, loader=None, ptype="mod",
               sort="relevance", limit=20, offset=0):
        facets = []
        if mc_version: facets.append([f"versions:{mc_version}"])
        if loader:     facets.append([f"categories:{loader}"])
        if ptype:      facets.append([f"project_type:{ptype}"])
        params = {"query": q, "limit": limit, "index": sort, "offset": offset}'''
if OLD_MR not in src: sys.exit("❌ Modrinth.search не найден")
src = src.replace(OLD_MR, NEW_MR, 1)
print("✅ 2/8 Modrinth.search: +offset")

# ── 3. CurseForge.search: offset ─────────────────────────────────────
OLD_CF = '''    def search(self, q="", mc_version=None, loader=None, ptype="mod", limit=20):
        self._check()
        params = {"gameId": CURSEFORGE_GAME_ID,
                  "classId": self.CLASS_IDS.get(ptype, 6),
                  "searchFilter": q or "",
                  "sortField": 6, "sortOrder": "desc", "pageSize": limit}'''
NEW_CF = '''    def search(self, q="", mc_version=None, loader=None, ptype="mod", limit=20, offset=0):
        self._check()
        params = {"gameId": CURSEFORGE_GAME_ID,
                  "classId": self.CLASS_IDS.get(ptype, 6),
                  "searchFilter": q or "",
                  "sortField": 6, "sortOrder": "desc", "pageSize": limit,
                  "index": offset}'''
if OLD_CF not in src: sys.exit("❌ CurseForge.search не найден")
src = src.replace(OLD_CF, NEW_CF, 1)
print("✅ 3/8 CurseForge.search: +offset")

# ── 4. ModBrowser.__init__: состояние пагинации ──────────────────────
OLD_INIT = '''        self.hits = []
        self._search_job = None
        self._build_ui()
        self._do_search()'''
NEW_INIT = '''        self.hits = []
        self._search_job = None
        self._loading_more = False
        self._no_more = False
        self._search_offset = 0
        self._search_query = ""
        self._search_src = ""
        self._build_ui()
        self._do_search()'''
if OLD_INIT not in src: sys.exit("❌ ModBrowser.__init__ не найден")
src = src.replace(OLD_INIT, NEW_INIT, 1)
print("✅ 4/8 ModBrowser.__init__: пагинация")

# ── 5. ModBrowser: новый _do_search_now + _fetch_more + _card ────────
NEW_SEARCH = '''    def _do_search_now(self):
        q = self.search_entry.get().strip()
        src = self.source_var.get()
        self._search_query = q
        self._search_src = src
        self._search_offset = 0
        self._no_more = False
        self.hits = []
        for w in self.result_frame.winfo_children(): w.destroy()
        ctk.CTkLabel(self.result_frame, text="Загрузка...",
                     text_color=TEXT_DIM).pack(pady=30)
        self._fetch_more(first=True)
        self._schedule_scroll_check()

    def _fetch_more(self, first=False):
        if self._loading_more: return
        self._loading_more = True
        q = self._search_query
        src = self._search_src
        offset = self._search_offset
        def worker():
            try:
                loader = None if self.ptype == "resourcepack" else self.modpack["loader"]
                if src == "Modrinth":
                    hits = self.modrinth.search(q, self.modpack["mc_version"],
                                                loader, self.ptype, "downloads", 20, offset)
                    new_hits = [{"source": "modrinth", "project_id": h["project_id"],
                                 "title": h.get("title", "?"),
                                 "author": h.get("author", "?"),
                                 "description": h.get("description", ""),
                                 "downloads": h.get("downloads", 0),
                                 "icon_url": h.get("icon_url")} for h in hits]
                else:
                    hits = self.curseforge.search(q, self.modpack["mc_version"],
                                                  loader, self.ptype, 20, offset)
                    new_hits = [{"source": "curseforge",
                                 "project_id": str(m.get("id", "")),
                                 "title": m.get("name", "?"),
                                 "author": (m.get("authors") or [{}])[0].get("name", "?"),
                                 "description": m.get("summary", ""),
                                 "downloads": m.get("downloadCount", 0),
                                 "icon_url": (m.get("logo") or {}).get("thumbnailUrl")} for m in hits]
                def apply():
                    self._loading_more = False
                    if first:
                        for w in self.result_frame.winfo_children(): w.destroy()
                    if not new_hits:
                        self._no_more = True
                        if first:
                            ctk.CTkLabel(self.result_frame, text="Ничего не найдено",
                                         text_color=TEXT_DIM).pack(pady=40)
                        return
                    self.hits.extend(new_hits)
                    self._search_offset += len(new_hits)
                    for h in new_hits: self._card(h)
                    if len(new_hits) < 20:
                        self._no_more = True
                self.after(0, apply)
            except Exception as e:
                def err():
                    self._loading_more = False
                    self._no_more = True
                    if first: self._err(str(e))
                self.after(0, err)
        threading.Thread(target=worker, daemon=True).start()

    def _schedule_scroll_check(self):
        try:
            cv = self.result_frame._parent_canvas
            y = cv.yview()
            if y[1] >= 0.9 and not self._loading_more and not self._no_more:
                self._fetch_more()
        except Exception:
            pass
        try: self.after(400, self._schedule_scroll_check)
        except Exception: pass

'''

m = re.search(r'    def _do_search_now\(self\):.*?(?=    def _err\(self\))', src, re.M | re.S)
if not m: sys.exit("❌ ModBrowser._do_search_now не найден")
src = src[:m.start()] + NEW_SEARCH + src[m.end():]

NEW_MB_CARD = '''    def _card(self, hit):
        installed = self._is_installed(hit)
        c = ctk.CTkFrame(self.result_frame, fg_color=CARD, corner_radius=14, height=140)
        c.pack(fill="x", pady=6, padx=6); c.pack_propagate(False)
        fb = "🎨" if self.ptype == "resourcepack" else "📦"
        lbl = ctk.CTkLabel(c, text=fb, font=("Segoe UI", 44), width=96, text_color=TEXT)
        lbl.pack(side="left", padx=12)
        u = hit.get("icon_url")
        if u and HAS_PIL:
            k = (u, (80, 80))
            if k in _ICON_CTK_CACHE:
                lbl.configure(text="", image=_ICON_CTK_CACHE[k])
                lbl._img_ref = _ICON_CTK_CACHE[k]
            else:
                def _l(url=u, lb=lbl):
                    ck = _fetch_icon_ctk(url, (80, 80))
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
        info.pack(side="left", fill="both", expand=True, padx=10, pady=12)
        ctk.CTkLabel(info, text=hit["title"], font=("Segoe UI", 14, "bold"),
                     text_color=TEXT).pack(anchor="w")
        ctk.CTkLabel(info, text=f"{hit['source']} · ⬇ {hit['downloads']}",
                     font=("Segoe UI", 11), text_color=TEXT_DIM).pack(anchor="w")
        ctk.CTkLabel(info, text=(hit.get("description") or "")[:150],
                     font=("Segoe UI", 11), text_color=TEXT_DIM,
                     wraplength=680, justify="left").pack(anchor="w", pady=(4, 0))
        if installed:
            ctk.CTkButton(c, text="✓ Установлено", width=140, height=44,
                          fg_color=ACCENT, hover_color=ACCENT_HOVER,
                          text_color=BG if ctk.get_appearance_mode() == "Light" else TEXT,
                          state="disabled").pack(side="right", padx=14)
        else:
            ctk.CTkButton(c, text="⬇", width=64, height=44,
                          fg_color=ACCENT, hover_color=ACCENT_HOVER,
                          font=("Segoe UI", 18),
                          command=lambda h=hit: self._install(h)).pack(side="right", padx=14)

'''

m = re.search(r'    def _card\(self, hit\):.*?(?=    def _install\(self, hit\):)',
              src, re.M | re.S)
if not m: sys.exit("❌ ModBrowser._card не найден")
src = src[:m.start()] + NEW_MB_CARD + src[m.end():]
print("✅ 5/8 ModBrowser: пагинация + карточки 140px")

# ── 6. ModpackBrowser._card: крупнее ────────────────────────────────
NEW_PB_CARD = '''    def _card(self, hit):
        c = ctk.CTkFrame(self.result_frame, fg_color=CARD, corner_radius=14, height=140)
        c.pack(fill="x", pady=6, padx=6); c.pack_propagate(False)
        lbl = ctk.CTkLabel(c, text="📦", font=("Segoe UI", 44), width=96, text_color=TEXT)
        lbl.pack(side="left", padx=12)
        u = hit.get("icon_url")
        if u and HAS_PIL:
            k = (u, (80, 80))
            if k in _ICON_CTK_CACHE:
                lbl.configure(text="", image=_ICON_CTK_CACHE[k])
                lbl._img_ref = _ICON_CTK_CACHE[k]
            else:
                def _l(url=u, lb=lbl):
                    ck = _fetch_icon_ctk(url, (80, 80))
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
        info.pack(side="left", fill="both", expand=True, padx=10, pady=12)
        ctk.CTkLabel(info, text=hit["title"], font=("Segoe UI", 14, "bold"),
                     text_color=TEXT).pack(anchor="w")
        ctk.CTkLabel(info, text=f"{hit['source']} · ⬇ {hit['downloads']}",
                     font=("Segoe UI", 11), text_color=TEXT_DIM).pack(anchor="w")
        ctk.CTkLabel(info, text=(hit.get("description") or "")[:150],
                     font=("Segoe UI", 11), text_color=TEXT_DIM,
                     wraplength=680, justify="left").pack(anchor="w", pady=(4, 0))
        ctk.CTkButton(c, text="⬇", width=64, height=44,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      font=("Segoe UI", 18),
                      command=lambda h=hit: self._install(h)).pack(side="right", padx=14)

'''

m = re.search(r'    def _card\(self, hit\):.*?(?=    def _install\(self, hit\):)',
              src, re.M | re.S)
if not m: sys.exit("❌ ModpackBrowser._card не найден")
src = src[:m.start()] + NEW_PB_CARD + src[m.end():]
print("✅ 6/8 ModpackBrowser: карточки 140px")

# ── 7. _open_installed_mods + кнопка в карточке сборки ───────────────
ANCHOR_METHOD = "    def _open_modpack_settings(self, mp):"
NEW_METHODS = '''    def _open_installed_mods(self, mp):
        dlg = ctk.CTkToplevel(self)
        dlg.title(f"📋 Моды — {mp['name']}")
        dlg.geometry("920x720"); dlg.configure(fg_color=BG); dlg.grab_set()
        ctk.CTkLabel(dlg, text=f"📋 {mp['name']}",
                     font=("Segoe UI", 16, "bold"),
                     text_color=TEXT).pack(pady=(16, 4))
        ctk.CTkLabel(dlg, text=f"MC {mp['mc_version']} · {mp['loader']}",
                     font=("Segoe UI", 11), text_color=TEXT_DIM).pack(pady=(0, 10))
        frame = ctk.CTkScrollableFrame(dlg, fg_color=BG, corner_radius=12)
        frame.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        def refresh():
            for w in frame.winfo_children(): w.destroy()
            mods = mp.get("mods", [])
            if not mods:
                ctk.CTkLabel(frame, text="Модов нет", text_color=TEXT_DIM,
                             font=("Segoe UI", 13)).pack(pady=60)
                return
            for i, mod in enumerate(mods):
                card = ctk.CTkFrame(frame, fg_color=CARD, corner_radius=10)
                card.pack(fill="x", pady=4, padx=4)
                info = ctk.CTkFrame(card, fg_color="transparent")
                info.pack(side="left", fill="both", expand=True, padx=12, pady=8)
                ctk.CTkLabel(info, text=f"📦 {mod.get('name', '?')}",
                             font=("Segoe UI", 12, "bold"),
                             text_color=TEXT).pack(anchor="w")
                ctk.CTkLabel(info, text=f"{mod.get('source', '?')} · {mod.get('filename', '?')}",
                             font=("Segoe UI", 10),
                             text_color=TEXT_DIM).pack(anchor="w")
                def delete(idx=i):
                    if not messagebox.askyesno("Удалить", "Удалить мод?"): return
                    removed = mp["mods"].pop(idx)
                    fn = removed.get("filename", "")
                    if fn:
                        p = get_modpack_game_dir(mp) / "mods" / fn
                        if p.exists():
                            try: p.unlink()
                            except Exception: pass
                    mps = load_modpacks()
                    for k, m in enumerate(mps):
                        if m["name"] == mp["name"]:
                            mps[k] = mp; break
                    save_modpacks(mps)
                    refresh()
                    try: self._refresh_modpacks_ui()
                    except Exception: pass
                ctk.CTkButton(card, text="🗑 Удалить", width=110,
                              fg_color=DANGER,
                              command=delete).pack(side="right", padx=10, pady=8)
        refresh()

    def _open_modpack_settings(self, mp):'''
if ANCHOR_METHOD not in src: sys.exit("❌ _open_modpack_settings не найден")
src = src.replace(ANCHOR_METHOD, NEW_METHODS, 1)

OLD_BTN = '''            ctk.CTkButton(btns, text="📂 Моды", width=120,
                          command=lambda m=mp: self._open_mod_browser(m)).pack(side="left", padx=4)'''
NEW_BTN = '''            ctk.CTkButton(btns, text=f"📋 Моды ({len(mp.get('mods', []))})", width=140,
                          command=lambda m=mp: self._open_installed_mods(m)).pack(side="left", padx=4)
            ctk.CTkButton(btns, text="⬇ Скачать моды", width=140,
                          command=lambda m=mp: self._open_mod_browser(m)).pack(side="left", padx=4)'''
if OLD_BTN not in src: sys.exit("❌ Кнопка «📂 Моды» в карточке не найдена")
src = src.replace(OLD_BTN, NEW_BTN, 1)
print("✅ 7/8 _open_installed_mods + кнопка «📋 Моды (N)» в карточке")

# ── 8. Кнопка в диалоге настроек ─────────────────────────────────────
OLD_FILES_BTN = '''        ctk.CTkButton(btn_row, text="📂 Открыть файлы сборки",
                      command=open_files, fg_color=ACCENT,
                      hover_color=ACCENT_HOVER, width=280, height=42).pack()'''
NEW_FILES_BTN = '''        ctk.CTkButton(btn_row, text="📂 Открыть файлы сборки",
                      command=open_files, fg_color=ACCENT,
                      hover_color=ACCENT_HOVER, width=280, height=42).pack(pady=(0, 6))
        ctk.CTkButton(btn_row,
                      text=f"📋 Установленные моды ({len(mp.get('mods', []))})",
                      command=lambda m=mp: self._open_installed_mods(m),
                      fg_color=CARD_HOVER, hover_color=CARD_HOVER,
                      width=280, height=42).pack()'''
if OLD_FILES_BTN not in src: sys.exit("❌ Кнопка «Открыть файлы» не найдена")
src = src.replace(OLD_FILES_BTN, NEW_FILES_BTN, 1)

# Диалог настроек чуть выше (кнопка добавляется)
src = src.replace('dlg.geometry("520x460"); dlg.configure(fg_color=BG); dlg.grab_set()',
                  'dlg.geometry("520x580"); dlg.configure(fg_color=BG); dlg.grab_set()', 1)
print("✅ 8/8 Кнопка в диалоге настроек + высота диалога 580")

# ── Save ─────────────────────────────────────────────────────────────
f.write_text(src, encoding="utf-8")
print("\n✅ Готово!\n")
print("Запусти: python rd5_launcher.py")
print("Откат:   copy rd5_launcher.py.bak3 rd5_launcher.py")