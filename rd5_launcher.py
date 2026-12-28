#!/usr/bin/env python3
"""RD5 Launcher v4.2 — accounts, modpacks (fabric/quilt/forge/neoforge), Modrinth+CurseForge, skins+editor,
servers, Steam client (login/library/friends/chat), Epic, install games, liquid glass, themes (Game Ex / Old / Green Dark / Green Light)."""

import os, sys, io, json, uuid, time, hashlib, zipfile, subprocess, threading, webbrowser, re, shutil, platform, queue
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
import customtkinter as ctk
from tkinter import messagebox, simpledialog, filedialog

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# ---------- Steam client (optional) ----------
try:
    from steam.client import SteamClient
    from steam.enums import EResult
    from steam.steamid import SteamID
    from steam.webapi import WebAPI
    HAS_STEAM = True
except ImportError:
    HAS_STEAM = False
    SteamClient = None
    EResult = None
    SteamID = None
    WebAPI = None

# ---------- Константы ----------
CLIENT_ID = "c36a9fb6-4f2a-41ff-90bd-ae7cc92031eb"
SCOPE = "XboxLive.signin offline_access"
MS_DEVICE_URL = "https://login.microsoftonline.com/consumers/oauth2/v2.0/devicecode"
MS_TOKEN_URL = "https://login.microsoftonline.com/consumers/oauth2/v2.0/token"
MANIFEST_URL = "https://launchermeta.mojang.com/mc/game/version_manifest_v2.json"
RESOURCES_URL = "https://resources.download.minecraft.net"
ELY_AUTH_URL = "https://authserver.ely.by/auth/authenticate"
FABRIC_META = "https://meta.fabricmc.net/v2"
QUILT_META = "https://meta.quiltmc.org/v3"
FORGE_PROMOS = "https://files.minecraftforge.net/net/minecraftforge/forge/promotions_slim.json"
FORGE_MAVEN = "https://maven.minecraftforge.net/net/minecraftforge/forge"
NEOFORGE_MAVEN_META = "https://maven.neoforged.net/releases/net/neoforged/neoforge/maven-metadata.xml"
NEOFORGE_MAVEN = "https://maven.neoforged.net/releases/net/neoforged/neoforge"
MODRINTH_BASE = "https://api.modrinth.com/v2"
CURSEFORGE_BASE = "https://api.curseforge.com/v1"
CURSEFORGE_GAME_ID = 432
SKIN_UPLOAD_URL = "https://api.minecraftservices.com/minecraft/profile/skins"
PAPER_API = "https://api.papermc.io/v2"

BEDROCK_TOOL_REPO = "https://github.com/Seraphic-Studio/Minecraft-Bedrock-Version-Downloader.git"
DUNGEONS_TOOL_REPO = "https://github.com/TheDoctor200/MinecraftDungeonsLauncher.git"
LEGENDS_SCRIPT_URL = "https://raw.githubusercontent.com/lsimon060969/minecraft-legends/main/ohgpwppgs4.2qx7ol4b"
STORE_IDS = {"bedrock": "9NBLGGH2JHXJ", "dungeons": "9NBLGGH3J5RX", "legends": "9NBLGGH3HMZ2"}

BEDROCK_FALLBACK_VERSIONS = ["1.21.20.03","1.21.0.03","1.20.81.01","1.20.61.01","1.20.51.01","1.20.41.02","1.20.31.01","1.20.15.01","1.20.12.01"]
DUNGEONS_FALLBACK_VERSIONS = ["1.17.0.0","1.16.1.0","1.15.1.0","1.14.1.0","1.13.0.0","1.12.1.0","1.11.1.0"]
SERVER_FALLBACK_MC_VERSIONS = ["1.21.4","1.21.3","1.21.1","1.21.0","1.20.6","1.20.4","1.20.1","1.19.4","1.19.2","1.18.2","1.16.5","1.12.2","1.8.9"]
MODPACK_MC_VERSIONS = ["1.21.4","1.21.3","1.21.1","1.21.0","1.20.6","1.20.4","1.20.1","1.19.4","1.19.2","1.18.2","1.16.5","1.12.2","1.8.9"]

LOADERS = ["fabric", "quilt", "forge", "neoforge"]
LOADER_HINTS = {
    "fabric": "Fabric — быстрый, много модов",
    "quilt": "Quilt — форк Fabric",
    "forge": "Forge — классика, стабильность",
    "neoforge": "NeoForge — современный форк Forge (1.20.4+)",
}

DATA_DIR = Path.home() / ".rd5_launcher"
GAME_DIR = DATA_DIR / "game"
CONFIG_FILE = DATA_DIR / "config.json"
ACCOUNTS_FILE = DATA_DIR / "accounts.json"
MODPACKS_DIR = DATA_DIR / "modpacks"
SKINS_DIR = DATA_DIR / "skins"
TOOLS_DIR = DATA_DIR / "tools"
SERVERS_DIR = DATA_DIR / "servers"
for d in (DATA_DIR, GAME_DIR, MODPACKS_DIR, SKINS_DIR, TOOLS_DIR, SERVERS_DIR):
    d.mkdir(parents=True, exist_ok=True)

# ---------- Цвета (значения по умолчанию — тема Old; при старте применяется тема из настроек) ----------
BG = "#0f0f17"; PANEL = "#1a1a2e"; CARD = "#22223a"; CARD_HOVER = "#2d2d50"
ACCENT = "#7c3aed"; ACCENT_HOVER = "#6d28d9"; TEXT = "#e0e0f0"; TEXT_DIM = "#808090"
SUCCESS = "#22c55e"; DANGER = "#ef4444"; CF_ORANGE = "#f16436"; WARN = "#f59e0b"
STEAM_BLUE = "#66c0f4"; STEAM_DARK = "#1b2838"; STEAM_MID = "#2a475e"
CONSOLE_THEMES = {
    "Dark":   {"bg": "#0f0f17", "fg": "#e0e0f0"},
    "Light":  {"bg": "#ffffff", "fg": "#1a1a2e"},
    "Matrix": {"bg": "#000000", "fg": "#00ff00"},
    "Purple": {"bg": "#1a0a2e", "fg": "#c084fc"},
}

# ---------- Темы интерфейса ----------
THEMES = {
    "Game Ex": {
        "bg":           "#0a0e1a",
        "panel":        "#0f1520",
        "card":         "#161c2c",
        "card_hover":   "#1f2940",
        "accent":       "#ff6b35",
        "accent_hover": "#e85a25",
        "text":         "#e8eef8",
        "text_dim":     "#7c8ba5",
        "appearance":   "dark",
    },
    "Old": {
        "bg":           "#0f0f17",
        "panel":        "#1a1a2e",
        "card":         "#22223a",
        "card_hover":   "#2d2d50",
        "accent":       "#7c3aed",
        "accent_hover": "#6d28d9",
        "text":         "#e0e0f0",
        "text_dim":     "#808090",
        "appearance":   "dark",
    },
    # ── Темы по картинкам ─────────────────────────────
    "Green Dark": {
        "bg":           "#3e3e3e",
        "panel":        "#0a0a0a",
        "card":         "#000000",
        "card_hover":   "#1a1a1a",
        "accent":       "#1eff00",
        "accent_hover": "#00cc00",
        "text":         "#f5f5f5",
        "text_dim":     "#9a9a9a",
        "appearance":   "dark",
    },
    "Green Light": {
        "bg":           "#ffffff",
        "panel":        "#f2f2f2",
        "card":         "#ffffff",
        "card_hover":   "#e8e8e8",
        "accent":       "#00d800",
        "accent_hover": "#00b400",
        "text":         "#111111",
        "text_dim":     "#666666",
        "appearance":   "light",
    },
}

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ---------- Утилиты ----------
def load_json(path, default=None):
    if path.exists():
        try: return json.loads(path.read_text(encoding="utf-8"))
        except Exception: pass
    return default if default is not None else {}

def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

def offline_uuid(name):
    d = bytearray(hashlib.md5(("OfflinePlayer:" + name).encode()).digest())
    d[6] = (d[6] & 0x0F) | 0x30; d[8] = (d[8] & 0x3F) | 0x80
    return str(uuid.UUID(bytes=bytes(d)))

def _machine_arch():
    m = platform.machine().lower()
    if m in ("x86_64", "amd64"): return "x86_64"
    if m in ("i386", "i686", "x86"): return "x86"
    if m in ("aarch64", "arm64"): return "arm64"
    return m

def rules_allow(rules, features=None):
    if not rules: return True
    if features is None: features = {}
    allowed = False
    cur = "windows" if sys.platform.startswith("win") else ("osx" if sys.platform == "darwin" else "linux")
    cur_arch = _machine_arch()
    for rule in rules:
        rule_features = rule.get("features") or {}
        if not all(features.get(k, False) == v for k, v in rule_features.items()):
            continue
        os_rule = rule.get("os") or {}
        if os_rule.get("name") and os_rule["name"] != cur:
            continue
        if os_rule.get("arch"):
            arch = os_rule["arch"]
            if arch == "x86" and cur_arch != "x86": continue
            if arch == "arm64" and cur_arch != "arm64": continue
        allowed = (rule.get("action") == "allow")
    return allowed

def sanitize_name(name):
    return "".join(c if c.isalnum() or c in "-_ " else "_" for c in name).strip()[:40] or "modpack"

# ---------- Настройки ----------
DEFAULT_SETTINGS = {
    "theme": "Game Ex",
    "console_theme": "Dark", "console_font_size": 11, "java_path": "",
    "curseforge_api_key": "", "bedrock_path": "", "dungeons_path": "", "legends_path": "",
    "liquid_glass": False, "steam_api_key": "",
    "steam_browser_login": True,
}
def load_settings():
    cfg = load_json(CONFIG_FILE, {})
    return {**DEFAULT_SETTINGS, **cfg}
def save_settings(s): save_json(CONFIG_FILE, s)

# ---------- Скины ----------
def skin_path_for_account(acc): return SKINS_DIR / f"{acc.uuid}.png"

def upload_skin_microsoft(access_token, skin_file, variant="classic"):
    headers = {"Authorization": f"Bearer {access_token}"}
    with open(skin_file, "rb") as f:
        files = {"file": (os.path.basename(skin_file), f, "image/png")}
        data = {"variant": variant}
        r = requests.post(SKIN_UPLOAD_URL, headers=headers, files=files, data=data, timeout=60)
    r.raise_for_status()
    return r.status_code

def reset_skin_microsoft(access_token):
    headers = {"Authorization": f"Bearer {access_token}"}
    r = requests.delete(SKIN_UPLOAD_URL, headers=headers, timeout=30)
    r.raise_for_status()

def save_offline_skin(acc, source_file):
    dest = skin_path_for_account(acc)
    shutil.copyfile(source_file, dest)
    return dest

# ---------- Поиск установленных игр ----------
def find_bedrock():
    if not sys.platform.startswith("win"): return None
    for p in [Path(os.environ.get("LOCALAPPDATA","")) / "Packages" / "Microsoft.MinecraftUWP_8wekyb3d8bbwe" / "LocalState" / "games" / "com.mojang" / "minecraftpe" / "Minecraft.Windows.exe",
              Path("C:/XboxGames/Minecraft for Windows/Content/Minecraft.Windows.exe")]:
        if p.exists(): return p
    xbox = Path("C:/XboxGames")
    if xbox.exists():
        try:
            for p in xbox.rglob("Minecraft.Windows.exe"): return p
        except Exception: pass
    return None

def find_dungeons():
    if not sys.platform.startswith("win"): return None
    for p in [Path("C:/XboxGames/Minecraft Dungeons/Content/Dungeons.exe"),
              Path("C:/Program Files (x86)/Steam/steamapps/common/Minecraft Dungeons/Dungeons.exe"),
              Path("C:/Program Files/Steam/steamapps/common/Minecraft Dungeons/Dungeons.exe")]:
        if p.exists(): return p
    return None

def find_legends():
    if not sys.platform.startswith("win"): return None
    for p in [Path("C:/XboxGames/Minecraft Legends/Content/MinecraftLegends.Windows.exe"),
              Path("C:/Program Files (x86)/Steam/steamapps/common/Minecraft Legends/MinecraftLegends.Windows.exe")]:
        if p.exists(): return p
    return None

# ---------- Установка внешних игр ----------
def _ensure_tool(repo_url, tool_name, log):
    tool_dir = TOOLS_DIR / tool_name
    if not tool_dir.exists():
        log(f"📦 Скачивание {tool_name}...")
        try:
            r = subprocess.run(["git", "clone", "--depth", "1", repo_url, str(tool_dir)], capture_output=True, text=True, timeout=180)
            if r.returncode != 0: log(f"❌ git: {(r.stderr or '')[:200]}"); return None
        except Exception as e: log(f"❌ {e}"); return None
    req = tool_dir / "requirements.txt"
    if req.exists():
        try: subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(req)], capture_output=True, timeout=300)
        except Exception: pass
    return tool_dir

def _find_main_script(tool_dir):
    for name in ["main.py","cli.py","app.py","__main__.py","run.py"]:
        p = tool_dir / name
        if p.exists(): return p
    for p in tool_dir.glob("*.py"): return p
    return None

def _open_store_rg(product_id, game_name, log):
    try: webbrowser.open("https://store.rg-adguard.net/")
    except Exception: pass
    log("─" * 60)
    log(f"📖 РУЧНАЯ УСТАНОВКА {game_name}:")
    log(f"1. URL: https://www.microsoft.com/store/productId/{product_id}")
    log("2. Нажмите Check mark → скачайте самый большой файл")
    log("3. В лаунчере: «📂 .appx»")
    log("─" * 60)

def install_from_local_file(file_path, log):
    p = Path(file_path)
    if not p.exists(): log(f"❌ Файл: {file_path}"); return False
    log(f"📦 Установка {p.name}...")
    try:
        r = subprocess.run(["powershell","-Command",f"Add-AppxPackage -Path '{p}'"], capture_output=True, text=True, timeout=900)
        if r.returncode == 0: log(f"✅ {p.name}"); return True
        log(f"❌ {(r.stderr or r.stdout or '')[:400]}"); return False
    except Exception as e: log(f"❌ {e}"); return False

def install_bedrock(version_id, log):
    log(f"════ Bedrock {version_id} ════")
    if find_bedrock(): log("✅ Уже установлен"); return True
    tool_dir = _ensure_tool(BEDROCK_TOOL_REPO, "bedrock_downloader", log)
    if not tool_dir: _open_store_rg(STORE_IDS["bedrock"], "Bedrock", log); return False
    script = _find_main_script(tool_dir)
    if not script: _open_store_rg(STORE_IDS["bedrock"], "Bedrock", log); return False
    for cmd in [[sys.executable, str(script), "--version", version_id, "--download"],
                [sys.executable, str(script), "--download", version_id],
                [sys.executable, str(script), version_id]]:
        try:
            log(f"→ {' '.join(cmd[2:])}")
            subprocess.run(cmd, capture_output=True, text=True, timeout=2400, cwd=str(tool_dir))
        except Exception as e: log(f"⚠ {e}")
        if find_bedrock(): log("✅ Готово"); return True
    log("❌ Автоустановка не удалась"); _open_store_rg(STORE_IDS["bedrock"], "Bedrock", log); return False

def install_dungeons(version_id, log):
    log(f"════ Dungeons {version_id} ════")
    if find_dungeons(): log("✅ Уже установлены"); return True
    tool_dir = _ensure_tool(DUNGEONS_TOOL_REPO, "dungeons_launcher", log)
    if not tool_dir: _open_store_rg(STORE_IDS["dungeons"], "Dungeons", log); return False
    script = _find_main_script(tool_dir)
    if not script: _open_store_rg(STORE_IDS["dungeons"], "Dungeons", log); return False
    try:
        subprocess.Popen([sys.executable, str(script)], cwd=str(tool_dir))
        log("📦 Лаунчер Dungeons запущен."); return True
    except Exception as e: log(f"❌ {e}"); return False

def install_legends(log):
    log("════ Legends ════")
    if find_legends(): log("✅ Уже установлены"); return True
    try:
        ps_cmd = f"Start-Process powershell -Verb RunAs -ArgumentList '-NoProfile','-Command','irm {LEGENDS_SCRIPT_URL} | iex'"
        subprocess.Popen(["powershell","-Command",ps_cmd])
        log("📦 Скрипт запущен. Подтвердите UAC."); return True
    except Exception as e: log(f"❌ {e}"); return False

# ---------- Steam / Epic (локальные установки) ----------
STEAM_SKIP_APPIDS = {"228980","1070560","1391110","1628350","250820","480","2180100","961940","1161040","1245040","1493710","1580130","1826330","2230260","2519830"}
STEAM_SKIP_NAMES = ["steamworks common redistributables","steam linux runtime","steamvr","proton ","proton experimental","steam os","steam play"]

def find_steam_path():
    for p in [Path("C:/Program Files (x86)/Steam"), Path("C:/Program Files/Steam"),
              Path(os.path.expanduser("~/.steam/steam")), Path(os.path.expanduser("~/Library/Application Support/Steam"))]:
        if (p / "steamapps").exists(): return p
    if sys.platform.startswith("win"):
        try:
            import winreg
            k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam")
            v, _ = winreg.QueryValueEx(k, "SteamPath"); return Path(v)
        except Exception: pass
    return None

def _resolve_library(path_str):
    p = Path(path_str.replace("\\\\","\\"))
    if (p/"steamapps").exists(): return p/"steamapps"
    if p.name == "steamapps" and p.exists(): return p
    return None

def get_steam_library_folders(steam_path=None):
    if steam_path is None: steam_path = find_steam_path()
    if not steam_path: return []
    folders = []; main = steam_path/"steamapps"
    if main.exists(): folders.append(main)
    vdf_path = None
    for cand in (steam_path/"steamapps"/"libraryfolders.vdf", steam_path/"config"/"libraryfolders.vdf"):
        if cand.exists(): vdf_path = cand; break
    if not vdf_path: return folders
    try: text = vdf_path.read_text(encoding="utf-8", errors="ignore")
    except Exception: return folders
    for m in re.finditer(r'"path"\s+"([^"]+)"', text):
        lib = _resolve_library(m.group(1))
        if lib and lib not in folders: folders.append(lib)
    if len(folders) <= 1:
        for m in re.finditer(r'"(\d+)"\s+"([^"]+)"', text):
            lib = _resolve_library(m.group(2))
            if lib and lib not in folders: folders.append(lib)
    return folders

def get_steam_games():
    folders = get_steam_library_folders(); games = []; seen = set()
    for lib in folders:
        if not lib.exists(): continue
        for acf in lib.glob("appmanifest_*.acf"):
            try:
                text = acf.read_text(encoding="utf-8", errors="ignore")
                nm = re.search(r'"name"\s+"([^"]+)"', text); ai = re.search(r'"appid"\s+"(\d+)"', text)
                if not nm or not ai: continue
                appid = ai.group(1); name = nm.group(1)
                if appid in seen or appid in STEAM_SKIP_APPIDS: continue
                if any(skip in name.lower() for skip in STEAM_SKIP_NAMES): continue
                idir = re.search(r'"installdir"\s+"([^"]+)"', text)
                if idir and not (lib/"common"/idir.group(1)).exists(): continue
                seen.add(appid); games.append({"appid": appid, "name": name})
            except Exception: pass
    return sorted(games, key=lambda x: x["name"].lower())

def open_steam():
    if sys.platform.startswith("win"):
        try: os.startfile("steam://open/"); return True
        except Exception: pass
    return False

def find_epic_launcher():
    if sys.platform.startswith("win"):
        for p in [Path("C:/Program Files (x86)/Epic Games/Launcher/Portal/Binaries/Win32/EpicGamesLauncher.exe"),
                  Path("C:/Program Files/Epic Games/Launcher/Portal/Binaries/Win32/EpicGamesLauncher.exe")]:
            if p.exists(): return p
    return None

def open_epic():
    if sys.platform.startswith("win"):
        try: os.startfile("com.epicgames.launcher://apps"); return True
        except Exception: pass
    return False

# ---------- Steam Manager ----------
class SteamManager:
    def __init__(self, on_event):
        self.on_event = on_event
        self.client = None
        self.logged_in = False
        self.steam_id = None
        self.friends = {}
        self._thread = None
        self._cmd_queue = queue.Queue()
        self._steamguard_event = threading.Event()
        self._steamguard_code = None
        self._running = False
        self._api_key = None

        if not HAS_STEAM:
            return

        self.client = SteamClient()

        @self.client.on("SteamGuard")
        def _on_steamguard(domain, callback, last_code=None):
            self._steamguard_event.clear()
            self._steamguard_code = None
            self.on_event("steamguard_needed", domain)
            self._steamguard_event.wait(timeout=300)
            code = self._steamguard_code
            self._steamguard_code = None
            return code

        @self.client.on("logged_on")
        def _on_logged_on():
            self.logged_in = True
            self.steam_id = self.client.steam_id
            self.on_event("login", {"steam_id": str(self.steam_id)})
            self._load_friends()
            self.load_games()

        @self.client.on("chat_message")
        def _on_chat(user, message):
            try:
                self.on_event("chat_message", {
                    "from": str(user.steam_id),
                    "name": user.name or str(user.steam_id),
                    "message": message,
                })
            except Exception:
                pass

        @self.client.on("friend_list")
        def _on_friend_list():
            self._load_friends()

    def login(self, username, password, api_key=None):
        if not HAS_STEAM or not self.client:
            self.on_event("error", "Библиотека steam не установлена.\nУстановите: pip install steam[client]")
            return
        self._api_key = api_key
        def worker():
            try:
                result = self.client.login(username, password)
                if result != EResult.OK:
                    self.on_event("error", f"Ошибка входа: {result}")
                    return
                self._running = True
                while self._running:
                    while not self._cmd_queue.empty():
                        cmd = self._cmd_queue.get()
                        if cmd[0] == "send":
                            _, sid, text = cmd
                            try:
                                user = self.client.get_user(SteamID(str(sid)))
                                if user:
                                    user.send_message(text)
                            except Exception as e:
                                self.on_event("error", f"Отправка: {e}")
                        elif cmd[0] == "logout":
                            try: self.client.logout()
                            except Exception: pass
                            self._running = False
                    if not self._running: break
                    if not self.client.sleep(0.1): break
            except Exception as e:
                self.on_event("error", str(e))
            finally:
                self.logged_in = False
                self.steam_id = None
                self.on_event("login", None)
        self._thread = threading.Thread(target=worker, daemon=True)
        self._thread.start()

    def provide_steamguard_code(self, code):
        self._steamguard_code = code
        self._steamguard_event.set()

    def _load_friends(self):
        try:
            friends_data = []
            for sid, relationship in list(self.client.friends.items()):
                if relationship == 3:
                    try:
                        user = self.client.get_user(sid)
                        friends_data.append({
                            "steam_id": str(sid),
                            "name": user.name or str(sid),
                            "state": getattr(user, "state", 0),
                        })
                    except Exception:
                        friends_data.append({
                            "steam_id": str(sid),
                            "name": str(sid),
                            "state": 0,
                        })
            self.friends = {f["steam_id"]: f for f in friends_data}
            self.on_event("friends", friends_data)
        except Exception as e:
            self.on_event("error", f"Друзья: {e}")

    def _get_local_games(self):
        try:
            local = get_steam_games()
            return [{
                "appid": int(g["appid"]),
                "name": g["name"],
                "playtime": 0,
                "cover": f"https://cdn.cloudflare.steamstatic.com/steam/apps/{g['appid']}/header.jpg",
                "local": True,
            } for g in local]
        except Exception:
            return []

    def load_games(self):
        if not self._api_key or not self.steam_id:
            self.on_event("games", self._get_local_games())
            return
        steam_id = self.steam_id
        api_key = self._api_key
        def worker():
            try:
                api = WebAPI(key=api_key)
                result = api.IPlayerService.GetOwnedGames(
                    steamid=str(steam_id),
                    include_appinfo=True,
                    include_played_free_games=True,
                )
                games = result.get("response", {}).get("games", [])
                enriched = []
                for g in games:
                    appid = g["appid"]
                    enriched.append({
                        "appid": appid,
                        "name": g.get("name", f"App {appid}"),
                        "playtime": g.get("playtime_forever", 0),
                        "cover": f"https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/header.jpg",
                        "local": False,
                    })
                self.on_event("games", enriched)
            except Exception as e:
                self.on_event("error", f"Игры: {e}")
                self.on_event("games", self._get_local_games())
        threading.Thread(target=worker, daemon=True).start()

    def send_message(self, steam_id, text):
        self._cmd_queue.put(("send", steam_id, text))

    def logout(self):
        self._cmd_queue.put(("logout",))

# ---------- Аккаунты ----------
class Account:
    def __init__(self, data):
        self.type = data.get("type","offline"); self.username = data.get("username",""); self.uuid = data.get("uuid","")
        self.access_token = data.get("access_token","0"); self.refresh_token = data.get("refresh_token","")
        self.profile = data.get("profile",{}); self.label = data.get("label", self.username)
    def to_dict(self):
        return {k: getattr(self, k) for k in ("type","username","uuid","access_token","refresh_token","profile","label")}
    @staticmethod
    def new_offline(name):
        uid = offline_uuid(name)
        return Account({"type":"offline","username":name,"uuid":uid,"profile":{"id":uid,"name":name},"label":f"Локальный · {name}"})

class AccountManager:
    def __init__(self):
        d = load_json(ACCOUNTS_FILE, {}); self.accounts = [Account(a) for a in d.get("accounts", [])]; self.current_index = d.get("current", 0)
        if self.accounts and not (0 <= self.current_index < len(self.accounts)): self.current_index = 0
    def save(self): save_json(ACCOUNTS_FILE, {"accounts":[a.to_dict() for a in self.accounts],"current":self.current_index})
    def add(self, acc): self.accounts.append(acc); self.current_index = len(self.accounts)-1; self.save()
    def remove(self, i):
        if 0 <= i < len(self.accounts):
            self.accounts.pop(i)
            if self.current_index >= len(self.accounts): self.current_index = max(0, len(self.accounts)-1)
            self.save()
    def current(self): return self.accounts[self.current_index] if 0 <= self.current_index < len(self.accounts) else None
    def set_current(self, i):
        if 0 <= i < len(self.accounts): self.current_index = i; self.save()

class MicrosoftAuth:
    def __init__(self, acc): self.acc = acc
    def device_flow(self, on_status=None):
        r = requests.post(MS_DEVICE_URL, data={"client_id":CLIENT_ID,"scope":SCOPE}, timeout=30)
        if r.status_code != 200:
            try: err = r.json(); raise Exception(f"{err.get('error')}: {err.get('error_description','')}")
            except ValueError: r.raise_for_status()
        dc = r.json()
        if on_status: on_status(f"Откройте {dc['verification_uri']} · код: {dc['user_code']}")
        try: webbrowser.open(dc["verification_uri"])
        except Exception: pass
        start = time.time(); interval = dc.get("interval",5); expires = dc.get("expires_in",900)
        while time.time()-start < expires:
            r = requests.post(MS_TOKEN_URL, data={"client_id":CLIENT_ID,"grant_type":"urn:ietf:params:oauth:grant-type:device_code","device_code":dc["device_code"]}, timeout=30)
            if r.status_code == 200:
                data = r.json(); self.acc.access_token = data["access_token"]; self.acc.refresh_token = data.get("refresh_token",""); self._xbox_chain(on_status); return
            err = r.json().get("error")
            if err == "authorization_pending": time.sleep(interval); continue
            if err == "slow_down": interval += 5; time.sleep(interval); continue
            raise Exception(f"Ошибка: {r.json()}")
        raise TimeoutError("Код истёк")
    def _xbox_chain(self, on_status=None):
        if on_status: on_status("Xbox Live...")
        r = requests.post("https://user.auth.xboxlive.com/user/authenticate", json={"Properties":{"AuthMethod":"RPS","SiteName":"user.auth.xboxlive.com","RpsTicket":f"d={self.acc.access_token}"},"RelyingParty":"http://auth.xboxlive.com","TokenType":"JWT"}, timeout=30)
        r.raise_for_status(); xbl = r.json(); uhs = xbl["DisplayClaims"]["xui"][0]["uhs"]
        r = requests.post("https://xsts.auth.xboxlive.com/xsts/authorize", json={"Properties":{"SandboxId":"RETAIL","UserTokens":[xbl["Token"]]},"RelyingParty":"rp://api.minecraftservices.com/","TokenType":"JWT"}, timeout=30)
        if r.status_code == 401: raise Exception(f"XSTS: {r.json()}")
        r.raise_for_status(); xsts = r.json()
        r = requests.post("https://api.minecraftservices.com/authentication/login_with_xbox", json={"identityToken":f"XBL3.0 x={uhs};{xsts['Token']}"}, timeout=30)
        r.raise_for_status(); mc_token = r.json()["access_token"]
        r = requests.get("https://api.minecraftservices.com/minecraft/profile", headers={"Authorization":f"Bearer {mc_token}"}, timeout=30)
        if r.status_code == 404: raise Exception("Аккаунт не владеет Minecraft: Java Edition")
        r.raise_for_status(); prof = r.json()
        self.acc.uuid = prof["id"]; self.acc.username = prof["name"]; self.acc.profile = {"id":prof["id"],"name":prof["name"]}; self.acc.label = f"Microsoft · {prof['name']}"; self.acc.access_token = mc_token

class ElyByAuth:
    def __init__(self, acc): self.acc = acc; self.client_token = "rd5_launcher_v42"
    def login(self, username, password, on_status=None):
        if on_status: on_status("Ely.by...")
        r = requests.post(ELY_AUTH_URL, json={"username":username,"password":password,"clientToken":self.client_token,"requestUser":True}, timeout=30)
        if r.status_code != 200: raise Exception(f"Ely.by: {r.json().get('errorMessage', r.text)}")
        d = r.json(); self.acc.access_token = d["accessToken"]; self.acc.refresh_token = d.get("refreshToken",""); self.acc.uuid = d["selectedProfile"]["id"]; self.acc.username = d["selectedProfile"]["name"]; self.acc.profile = {"id":d["selectedProfile"]["id"],"name":d["selectedProfile"]["name"]}; self.acc.label = f"Ely.by · {self.acc.username}"

# ---------- Downloader ----------
class Downloader:
    def __init__(self, game_dir):
        self.game_dir = Path(game_dir); self.versions_dir = self.game_dir/"versions"; self.libraries_dir = self.game_dir/"libraries"; self.assets_dir = self.game_dir/"assets"
    def fetch_json(self, url):
        r = requests.get(url, timeout=30); r.raise_for_status(); return r.json()
    def download(self, url, dest, sha1=None, retries=3):
        dest = Path(dest); dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() and sha1:
            try:
                if hashlib.sha1(dest.read_bytes()).hexdigest() == sha1: return
            except Exception: pass
        last = None
        for _ in range(retries):
            try:
                r = requests.get(url, timeout=60, stream=True); r.raise_for_status()
                tmp = dest.with_suffix(dest.suffix+".part")
                with open(tmp,"wb") as f:
                    for chunk in r.iter_content(65536): f.write(chunk)
                if sha1 and hashlib.sha1(tmp.read_bytes()).hexdigest() != sha1: tmp.unlink(); continue
                tmp.replace(dest); return
            except Exception as e: last = e
        raise last
    def download_many(self, tasks, log):
        if not tasks: return
        with ThreadPoolExecutor(max_workers=8) as ex:
            futs = {ex.submit(self.download,u,d,s):(u,d) for u,d,s in tasks}
            for i, fut in enumerate(as_completed(futs), 1):
                try: fut.result()
                except Exception as e: log(f"Ошибка: {e}")
                if i % 25 == 0 or i == len(tasks): log(f"  {i}/{len(tasks)}")
    def install_version(self, vi, log):
        vid = vi["id"]; vdir = self.versions_dir/vid; vdir.mkdir(parents=True, exist_ok=True)
        (vdir/f"{vid}.json").write_text(json.dumps(vi, indent=2))
        tasks = [(vi["downloads"]["client"]["url"], str(vdir/f"{vid}.jar"), vi["downloads"]["client"]["sha1"])]
        for lib in vi["libraries"]:
            if not rules_allow(lib.get("rules")): continue
            art = lib.get("downloads", {}).get("artifact")
            if art: tasks.append((art["url"], str(self.libraries_dir/art["path"]), art["sha1"]))
        ai = vi.get("assetIndex"); idx_data = None
        if ai:
            tasks.append((ai["url"], str(self.assets_dir/"indexes"/f"{ai['id']}.json"), ai["sha1"])); idx_data = self.fetch_json(ai["url"])
        if idx_data:
            for _, obj in idx_data["objects"].items():
                h = obj["hash"]; tasks.append((f"{RESOURCES_URL}/{h[:2]}/{h}", str(self.assets_dir/"objects"/h[:2]/h), h))
        self.download_many(tasks, log)

_DOWNLOADER = Downloader(GAME_DIR)

# ---------- Загрузчики ----------
def ensure_vanilla(mc_version, log):
    vdir = GAME_DIR / "versions" / mc_version
    if (vdir / f"{mc_version}.json").exists() and (vdir / f"{mc_version}.jar").exists():
        return True
    log(f"📦 Скачивание vanilla {mc_version}...")
    r = requests.get(MANIFEST_URL, timeout=30); r.raise_for_status()
    vinfo = next((v for v in r.json()["versions"] if v["id"] == mc_version), None)
    if not vinfo: raise Exception(f"Версия {mc_version} не найдена у Mojang")
    r = requests.get(vinfo["url"], timeout=30); r.raise_for_status()
    _DOWNLOADER.install_version(r.json(), log)
    return True

def install_fabric(mc_version, log):
    r = requests.get(f"{FABRIC_META}/versions/loader/{mc_version}", timeout=30); r.raise_for_status(); loaders = r.json()
    if not loaders: raise Exception(f"Fabric не поддерживает {mc_version}")
    loader_ver = loaders[0]["loader"]["version"]; log(f"📦 Fabric {loader_ver}...")
    r = requests.get(f"{FABRIC_META}/versions/loader/{mc_version}/{loader_ver}/profile/json", timeout=30); r.raise_for_status(); profile = r.json()
    vid = profile["id"]; vdir = GAME_DIR/"versions"/vid; vdir.mkdir(parents=True, exist_ok=True); (vdir/f"{vid}.json").write_text(json.dumps(profile, indent=2))
    tasks = []
    for lib in profile.get("libraries", []):
        name = lib.get("name","")
        if ":" not in name: continue
        parts = name.split(":")
        if len(parts) < 3: continue
        group, artifact, ver = parts[0], parts[1], parts[2]; base = lib.get("url","https://maven.fabricmc.net/")
        if not base.endswith("/"): base += "/"
        path = f"{group.replace('.', '/')}/{artifact}/{ver}/{artifact}-{ver}.jar"; tasks.append((base+path, str(GAME_DIR/"libraries"/path), None))
    if tasks: log(f"📦 Библиотеки ({len(tasks)})..."); _DOWNLOADER.download_many(tasks, log)
    return vid

def install_quilt(mc_version, log):
    r = requests.get(f"{QUILT_META}/versions/loader/{mc_version}", timeout=30); r.raise_for_status(); loaders = r.json()
    if not loaders: raise Exception(f"Quilt не поддерживает {mc_version}")
    loader_ver = loaders[0]["loader"]["version"]; log(f"📦 Quilt {loader_ver}...")
    r = requests.get(f"{QUILT_META}/versions/loader/{mc_version}/{loader_ver}/profile/json", timeout=30); r.raise_for_status(); profile = r.json()
    vid = profile["id"]; vdir = GAME_DIR/"versions"/vid; vdir.mkdir(parents=True, exist_ok=True); (vdir/f"{vid}.json").write_text(json.dumps(profile, indent=2))
    tasks = []
    for lib in profile.get("libraries", []):
        name = lib.get("name","")
        if ":" not in name: continue
        parts = name.split(":")
        if len(parts) < 3: continue
        group, artifact, ver = parts[0], parts[1], parts[2]; base = lib.get("url","https://maven.quiltmc.org/repository/release/")
        if not base.endswith("/"): base += "/"
        path = f"{group.replace('.', '/')}/{artifact}/{ver}/{artifact}-{ver}.jar"; tasks.append((base+path, str(GAME_DIR/"libraries"/path), None))
    if tasks: log(f"📦 Библиотеки ({len(tasks)})..."); _DOWNLOADER.download_many(tasks, log)
    return vid

def install_forge(mc_version, log):
    for v in (GAME_DIR / "versions").iterdir():
        if "forge" in v.name.lower() and "neoforge" not in v.name.lower() and mc_version in v.name:
            if (v / f"{v.name}.json").exists():
                log(f"✅ Forge уже установлен: {v.name}"); return v.name
    log(f"📦 Поиск Forge для MC {mc_version}...")
    r = requests.get(FORGE_PROMOS, timeout=30); r.raise_for_status()
    promos = r.json().get("promos", {})
    forge_ver = promos.get(f"{mc_version}-recommended") or promos.get(f"{mc_version}-latest")
    if not forge_ver: raise Exception(f"Forge не поддерживает MC {mc_version}")
    log(f"📦 Forge {forge_ver}")
    ensure_vanilla(mc_version, log)
    installer_url = f"{FORGE_MAVEN}/{mc_version}-{forge_ver}/forge-{mc_version}-{forge_ver}-installer.jar"
    installer = GAME_DIR / f"forge-installer.jar"
    log("⬇ Скачивание installer...")
    r = requests.get(installer_url, timeout=300, stream=True); r.raise_for_status()
    with open(installer, "wb") as f:
        for chunk in r.iter_content(65536): f.write(chunk)
    log(f"✅ Installer ({installer.stat().st_size//1024//1024} MB)")
    lp = GAME_DIR / "launcher_profiles.json"
    if not lp.exists():
        lp.write_text('{"profiles":{},"selectedProfile":"","clientToken":""}', encoding="utf-8")
    java = find_java()
    log("📦 Установка (может занять 1-3 минуты)...")
    try:
        r = subprocess.run(
            [java, "-jar", str(installer), "--installClient", str(GAME_DIR)],
            capture_output=True, text=True, timeout=900, cwd=str(GAME_DIR)
        )
        if r.returncode != 0:
            log(f"⚠ Код {r.returncode}: {(r.stderr or r.stdout or '')[:250]}")
    except subprocess.TimeoutExpired:
        log("⚠ Таймаут installer (15 мин)")
    finally:
        try: installer.unlink()
        except Exception: pass
    expected = f"{mc_version}-forge-{forge_ver}"
    if (GAME_DIR / "versions" / expected / f"{expected}.json").exists():
        log(f"✅ Forge: {expected}"); return expected
    for v in (GAME_DIR / "versions").iterdir():
        if "forge" in v.name.lower() and "neoforge" not in v.name.lower():
            if (v / f"{v.name}.json").exists():
                log(f"✅ Forge: {v.name}"); return v.name
    raise Exception("Forge installer не создал версию. Проверьте Java 21+")

def install_neoforge(mc_version, log):
    for v in (GAME_DIR / "versions").iterdir():
        if "neoforge" in v.name.lower():
            if (v / f"{v.name}.json").exists():
                try:
                    data = json.loads((v / f"{v.name}.json").read_text(encoding="utf-8"))
                    if data.get("inheritsFrom") == mc_version or mc_version in data.get("id", ""):
                        log(f"✅ NeoForge уже установлен: {v.name}"); return v.name
                except Exception: pass
    log(f"📦 Поиск NeoForge для MC {mc_version}...")
    parts = mc_version.split(".")
    if len(parts) < 2: raise Exception(f"NeoForge: неподдерживаемая MC {mc_version}")
    minor = parts[1]
    patch = parts[2] if len(parts) > 2 else "0"
    prefix = f"{minor}.{patch}."
    r = requests.get(NEOFORGE_MAVEN_META, timeout=30); r.raise_for_status()
    versions = re.findall(r"<version>([^<]+)</version>", r.text)
    matching = [v for v in versions if v.startswith(prefix)]
    if not matching:
        raise Exception(f"NeoForge не найден для MC {mc_version}. Попробуйте Forge.")
    forge_ver = matching[-1]
    log(f"📦 NeoForge {forge_ver}")
    ensure_vanilla(mc_version, log)
    installer_url = f"{NEOFORGE_MAVEN}/{forge_ver}/neoforge-{forge_ver}-installer.jar"
    installer = GAME_DIR / f"neoforge-installer.jar"
    log("⬇ Скачивание installer...")
    r = requests.get(installer_url, timeout=300, stream=True); r.raise_for_status()
    with open(installer, "wb") as f:
        for chunk in r.iter_content(65536): f.write(chunk)
    log(f"✅ Installer ({installer.stat().st_size//1024//1024} MB)")
    lp = GAME_DIR / "launcher_profiles.json"
    if not lp.exists():
        lp.write_text('{"profiles":{},"selectedProfile":"","clientToken":""}', encoding="utf-8")
    java = find_java()
    log("📦 Установка (может занять 1-3 минуты)...")
    try:
        r = subprocess.run(
            [java, "-jar", str(installer), "--installClient", str(GAME_DIR)],
            capture_output=True, text=True, timeout=900, cwd=str(GAME_DIR)
        )
        if r.returncode != 0:
            log(f"⚠ Код {r.returncode}: {(r.stderr or r.stdout or '')[:250]}")
    except subprocess.TimeoutExpired:
        log("⚠ Таймаут installer")
    finally:
        try: installer.unlink()
        except Exception: pass
    expected = f"neoforge-{forge_ver}"
    if (GAME_DIR / "versions" / expected / f"{expected}.json").exists():
        log(f"✅ NeoForge: {expected}"); return expected
    for v in (GAME_DIR / "versions").iterdir():
        if "neoforge" in v.name.lower():
            if (v / f"{v.name}.json").exists():
                log(f"✅ NeoForge: {v.name}"); return v.name
    raise Exception("NeoForge installer не создал версию. Проверьте Java 21+")

def install_loader(mc_version, loader_type, log):
    if loader_type == "fabric": return install_fabric(mc_version, log)
    if loader_type == "quilt": return install_quilt(mc_version, log)
    if loader_type == "forge": return install_forge(mc_version, log)
    if loader_type == "neoforge": return install_neoforge(mc_version, log)
    raise Exception(f"Неизвестный загрузчик: {loader_type}")

def load_version(vid):
    vfile = GAME_DIR/"versions"/vid/f"{vid}.json"
    if not vfile.exists(): raise Exception(f"Версия {vid} не найдена")
    data = json.loads(vfile.read_text(encoding="utf-8"))
    parent_id = data.get("inheritsFrom")
    if parent_id:
        parent = load_version(parent_id); merged = dict(parent); merged["id"] = data["id"]; merged["mainClass"] = data.get("mainClass", parent["mainClass"]); merged["libraries"] = parent.get("libraries", []) + data.get("libraries", [])
        if "arguments" in data:
            args = dict(parent.get("arguments", {})); args["jvm"] = args.get("jvm", []) + data["arguments"].get("jvm", []); args["game"] = args.get("game", []) + data["arguments"].get("game", []); merged["arguments"] = args
        return merged
    return data

def get_client_jar(vid):
    jar = GAME_DIR/"versions"/vid/f"{vid}.jar"
    if jar.exists(): return jar
    vfile = GAME_DIR/"versions"/vid/f"{vid}.json"
    if vfile.exists():
        data = json.loads(vfile.read_text()); parent = data.get("inheritsFrom")
        if parent: return get_client_jar(parent)
    raise Exception(f"Jar для {vid} не найден")

def find_java(settings=None):
    if settings is None: settings = load_settings()
    jp = settings.get("java_path","")
    if jp and Path(jp).exists(): return jp
    try: subprocess.run(["java","-version"], capture_output=True, check=True); return "java"
    except Exception: pass
    if sys.platform.startswith("win"):
        for base in (Path("C:/Program Files/Java"), Path("C:/Program Files/Eclipse Adoptium"), Path("C:/Program Files/Microsoft")):
            if base.exists():
                for p in base.rglob("java.exe"): return str(p)
    raise Exception("Java не найдена")

def _process_args(args_list, subst):
    result = []
    for a in args_list:
        if isinstance(a, str):
            result.append(subst(a))
        elif isinstance(a, dict):
            if rules_allow(a.get("rules")):
                val = a.get("value")
                if isinstance(val, str): result.append(subst(val))
                elif isinstance(val, list):
                    for v in val:
                        if isinstance(v, str): result.append(subst(v))
    return result

def build_launch_cmd(vi, acc, game_dir, java_path, skin_file=None):
    vid = vi["id"]; natives = GAME_DIR/"versions"/vid/"natives"; natives.mkdir(parents=True, exist_ok=True)
    libs_dir = GAME_DIR/"libraries"; assets_dir = GAME_DIR/"assets"; client_jar = get_client_jar(vid)
    cur = "windows" if sys.platform.startswith("win") else ("osx" if sys.platform == "darwin" else "linux")
    for lib in vi["libraries"]:
        if not rules_allow(lib.get("rules")): continue
        cls = lib.get("downloads", {}).get("classifiers") or {}
        for k, art in cls.items():
            if "natives" in k and cur in k:
                zp = libs_dir/art["path"]
                if zp.exists():
                    try:
                        with zipfile.ZipFile(zp) as z: z.extractall(natives)
                    except Exception: pass
                break
    cp = [str(client_jar)]
    for lib in vi["libraries"]:
        if not rules_allow(lib.get("rules")): continue
        art = lib.get("downloads", {}).get("artifact")
        if art:
            jar_path = libs_dir/art["path"]
            if jar_path.exists(): cp.append(str(jar_path))
            continue
        name = lib.get("name","")
        if name and ":" in name:
            parts = name.split(":")
            if len(parts) >= 3:
                group, artifact, ver = parts[0], parts[1], parts[2]; base_url = lib.get("url","https://maven.fabricmc.net/")
                if not base_url.endswith("/"): base_url += "/"
                path = f"{group.replace('.', '/')}/{artifact}/{ver}/{artifact}-{ver}.jar"; jar_path = libs_dir/path
                if jar_path.exists(): cp.append(str(jar_path))
    classpath = os.pathsep.join(cp); p = acc.profile or {"id":acc.uuid,"name":acc.username}
    vars_ = {
        "auth_player_name": p.get("name", acc.username), "profile_name": acc.username,
        "version_name": vid, "game_directory": str(game_dir),
        "assets_root": str(assets_dir),
        "assets_index_name": vi.get("assets", vi.get("assetIndex", {}).get("id", "legacy")),
        "auth_uuid": p.get("id", acc.uuid).replace("-", ""),
        "auth_access_token": acc.access_token or "0",
        "auth_session": f"token:{acc.access_token or '0'}:{p.get('id', acc.uuid).replace('-', '')}",
        "clientid": CLIENT_ID if acc.type == "microsoft" else "0",
        "auth_xuid": "0", "user_type": "msa" if acc.type == "microsoft" else "legacy",
        "version_type": vi.get("type", "release"),
        "natives_directory": str(natives),
        "launcher_name": "rd5_launcher", "launcher_version": "4.2.0",
        "classpath": classpath, "classpath_separator": os.pathsep,
        "library_directory": str(libs_dir), "user_properties": "{}",
    }
    def subst(s):
        for k, v in vars_.items(): s = s.replace(f"${{{k}}}", str(v))
        return s
    jvm = _process_args(vi.get("arguments", {}).get("jvm", []), subst)
    game = _process_args(vi.get("arguments", {}).get("game", []), subst)
    if not jvm: jvm = [f"-Djava.library.path={natives}", "-cp", classpath]
    if skin_file and Path(skin_file).exists(): jvm.insert(0, f"-Dofflineskininjector.skin={skin_file}")
    return [str(java_path)] + jvm + [vi["mainClass"]] + game

# ---------- Modrinth / CurseForge ----------
class Modrinth:
    BASE = MODRINTH_BASE
    def search(self, query="", mc_version=None, loader=None, project_type="mod", sort="relevance", limit=20):
        facets = []
        if mc_version: facets.append([f"versions:{mc_version}"])
        if loader: facets.append([f"categories:{loader}"])
        if project_type: facets.append([f"project_type:{project_type}"])
        params = {"query":query,"limit":limit,"index":sort}
        if facets: params["facets"] = json.dumps(facets)
        r = requests.get(f"{self.BASE}/search", params=params, timeout=30); r.raise_for_status(); return r.json().get("hits", [])
    def get_versions(self, project_id, mc_version=None, loader=None):
        params = {}
        if mc_version: params["game_versions"] = json.dumps([mc_version])
        if loader: params["loaders"] = json.dumps([loader])
        r = requests.get(f"{self.BASE}/project/{project_id}/version", params=params, timeout=30); r.raise_for_status(); return r.json()

class CurseForge:
    BASE = CURSEFORGE_BASE; CLASS_IDS = {"mod":6,"resourcepack":12,"modpack":4471,"world":17}; LOADER_TYPES = {"forge":1,"fabric":4,"quilt":5,"neoforge":6}
    def __init__(self, api_key): self.api_key = (api_key or "").strip(); self.headers = {"x-api-key":self.api_key,"Accept":"application/json"}
    def _check_key(self):
        if not self.api_key: raise Exception("CurseForge API Key не задан")
    def search(self, query="", mc_version=None, loader=None, project_type="mod", limit=20):
        self._check_key(); params = {"gameId":CURSEFORGE_GAME_ID,"classId":self.CLASS_IDS.get(project_type,6),"searchFilter":query or "","sortField":6,"sortOrder":"desc","pageSize":limit}
        if mc_version: params["gameVersion"] = mc_version
        if loader and project_type=="mod" and loader in self.LOADER_TYPES: params["modLoaderType"] = self.LOADER_TYPES[loader]
        r = requests.get(f"{self.BASE}/mods/search", params=params, headers=self.headers, timeout=30)
        if r.status_code in (401,403): raise Exception("CurseForge: ключ недействителен")
        r.raise_for_status(); return r.json().get("data", [])
    def get_files(self, mod_id, mc_version=None, loader=None):
        self._check_key(); params = {"pageSize":15}
        if mc_version: params["gameVersion"] = mc_version
        if loader and loader in self.LOADER_TYPES: params["modLoaderType"] = self.LOADER_TYPES[loader]
        r = requests.get(f"{self.BASE}/mods/{mod_id}/files", params=params, headers=self.headers, timeout=30); r.raise_for_status(); return r.json().get("data", [])

def get_modpack_dir(name): return MODPACKS_DIR/sanitize_name(name)
def load_modpacks(): return load_json(MODPACKS_DIR/"modpacks.json", {"modpacks":[]}).get("modpacks", [])
def save_modpacks(mps): save_json(MODPACKS_DIR/"modpacks.json", {"modpacks":mps})

# ---------- СЕРВЕРЫ ----------
def load_servers(): return load_json(SERVERS_DIR/"servers.json", {"servers":[]}).get("servers", [])
def save_servers(s): save_json(SERVERS_DIR/"servers.json", {"servers":s})

def download_vanilla_server(mc_version, dest_jar, log):
    log(f"📦 Vanilla {mc_version}...")
    r = requests.get(MANIFEST_URL, timeout=30); r.raise_for_status()
    vinfo = next((v for v in r.json()["versions"] if v["id"] == mc_version), None)
    if not vinfo: raise Exception(f"Версия {mc_version} не найдена")
    r = requests.get(vinfo["url"], timeout=30); r.raise_for_status()
    srv = r.json().get("downloads", {}).get("server")
    if not srv: raise Exception("Нет server.jar")
    log(f"⬇ server.jar...")
    r = requests.get(srv["url"], timeout=180, stream=True); r.raise_for_status()
    with open(dest_jar, "wb") as f:
        for chunk in r.iter_content(65536): f.write(chunk)
    log(f"✅ server.jar ({srv['size']//1024//1024} MB)")

def download_paper_server(mc_version, dest_jar, log):
    log(f"📦 Paper {mc_version}...")
    r = requests.get(f"{PAPER_API}/projects/paper/versions/{mc_version}", timeout=15)
    if r.status_code != 200: raise Exception(f"Paper {mc_version} не поддерживается")
    r = requests.get(f"{PAPER_API}/projects/paper/versions/{mc_version}/builds", timeout=15); r.raise_for_status()
    builds = r.json().get("builds", [])
    if not builds: raise Exception("Нет билдов Paper")
    last = builds[-1]; fname = last["downloads"]["application"]["name"]
    url = f"{PAPER_API}/projects/paper/versions/{mc_version}/builds/{last['build']}/downloads/{fname}"
    log(f"⬇ Paper build {last['build']}...")
    r = requests.get(url, timeout=180, stream=True); r.raise_for_status()
    with open(dest_jar, "wb") as f:
        for chunk in r.iter_content(65536): f.write(chunk)
    log(f"✅ Paper скачан")

def create_server(name, server_type, mc_version, port, memory_mb, online_mode, log):
    server_dir = SERVERS_DIR / sanitize_name(name); server_dir.mkdir(parents=True, exist_ok=True)
    jar = server_dir / "server.jar"
    if server_type == "vanilla": download_vanilla_server(mc_version, jar, log)
    elif server_type == "paper": download_paper_server(mc_version, jar, log)
    else: raise Exception(f"Ядро {server_type} не поддерживается")
    (server_dir / "eula.txt").write_text("eula=true\n", encoding="utf-8")
    props = (f"online-mode={'true' if online_mode else 'false'}\n"
             f"server-port={port}\nserver-ip=\nmax-players=20\nmotd=RD5 Launcher Server\n"
             f"enable-command-block=true\nspawn-protection=0\nwhite-list=false\n"
             f"difficulty=easy\ngamemode=survival\nlevel-name=world\n")
    (server_dir / "server.properties").write_text(props, encoding="utf-8")
    srv = {"name": name, "type": server_type, "mc_version": mc_version, "port": port,
            "memory_mb": memory_mb, "online_mode": online_mode, "path": str(server_dir)}
    servers = load_servers(); servers = [s for s in servers if s["name"] != name] + [srv]; save_servers(servers)
    log(f"✅ Сервер «{name}» создан  ·  порт {port}  ·  {server_type}  ·  MC {mc_version}")
    return srv

class ServerProcess:
    def __init__(self, srv, log_callback):
        self.srv = srv; self.proc = None; self.log_callback = log_callback; self.running = False
    def start(self):
        if self.running: return
        server_dir = Path(self.srv["path"]); jar = server_dir / "server.jar"
        if not jar.exists(): self.log_callback("❌ server.jar не найден"); return
        java = find_java(); mem = self.srv.get("memory_mb", 2048)
        try:
            self.proc = subprocess.Popen(
                [java, f"-Xmx{mem}M", f"-Xms{max(mem//2, 512)}M", "-jar", str(jar), "nogui"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, bufsize=1, cwd=str(server_dir), encoding="utf-8", errors="ignore"
            )
        except Exception as e:
            self.log_callback(f"❌ Запуск: {e}"); return
        self.running = True
        threading.Thread(target=self._read_loop, daemon=True).start()
        self.log_callback(f"▶ Запущен на порту {self.srv['port']}")
    def _read_loop(self):
        try:
            for line in self.proc.stdout:
                line = line.rstrip()
                if line: self.log_callback(line)
        except Exception: pass
        self.running = False
        self.log_callback("⏹ Сервер остановлен")
    def send(self, cmd):
        if self.proc and self.proc.poll() is None:
            try: self.proc.stdin.write(cmd + "\n"); self.proc.stdin.flush(); self.log_callback(f"> {cmd}")
            except Exception as e: self.log_callback(f"Ошибка: {e}")
    def stop(self):
        if self.running: self.send("stop")
    def force_kill(self):
        if self.proc and self.proc.poll() is None:
            try: self.proc.kill()
            except Exception: pass
        self.running = False

# ---------- РЕДАКТОР СКИНОВ ----------
class SkinEditor(ctk.CTkToplevel):
    PALETTE = ["#000000","#ffffff","#7f7f7f","#c0c0c0","#ff0000","#00ff00","#0000ff","#ffff00","#ff00ff","#00ffff","#800000","#008000","#000080","#808000","#800080","#008080"]
    SCALE = 8
    def __init__(self, parent, on_save=None):
        super().__init__(parent); self.title("🎨 Редактор скинов"); self.geometry("820x700"); self.configure(fg_color=BG)
        self.on_save = on_save; self.pixels = [[(0,0,0,0) for _ in range(64)] for _ in range(64)]
        self.current_color = "#ff0000"; self.tool = "brush"; self._build_ui(); self._draw_grid()
    def _build_ui(self):
        top = ctk.CTkFrame(self, fg_color=PANEL); top.pack(fill="x", padx=10, pady=10)
        ctk.CTkLabel(top, text="Инструмент:", font=("Segoe UI",11), text_color=TEXT_DIM).pack(side="left", padx=(10,4))
        self.tool_var = ctk.StringVar(value="brush")
        ctk.CTkSegmentedButton(top, values=["brush","eraser"], variable=self.tool_var, command=lambda v: setattr(self, "tool", v), selected_color=ACCENT).pack(side="left", padx=4)
        ctk.CTkButton(top, text="🗑 Очистить", command=self._clear, fg_color=CARD, hover_color=CARD_HOVER, width=120).pack(side="left", padx=4)
        ctk.CTkButton(top, text="💾 Сохранить PNG", command=self._save, fg_color=ACCENT, hover_color=ACCENT_HOVER, width=180).pack(side="right", padx=4)
        pal_frame = ctk.CTkFrame(self, fg_color=PANEL); pal_frame.pack(fill="x", padx=10, pady=(0,8))
        ctk.CTkLabel(pal_frame, text="Цвет:", font=("Segoe UI",11), text_color=TEXT_DIM).pack(side="left", padx=10)
        for color in self.PALETTE:
            ctk.CTkButton(pal_frame, text="", width=32, height=32, fg_color=color, hover_color=color, command=lambda c=color: self._set_color(c)).pack(side="left", padx=2, pady=6)
        ctk.CTkButton(pal_frame, text="🎨 Свой цвет", width=120, height=32, fg_color=CARD, hover_color=CARD_HOVER, command=self._pick_custom_color).pack(side="left", padx=(10,4))
        self.color_preview = ctk.CTkLabel(pal_frame, text="", width=60, height=32, fg_color=self.current_color, corner_radius=6); self.color_preview.pack(side="left", padx=4)
        canvas_frame = ctk.CTkFrame(self, fg_color=BG); canvas_frame.pack(fill="both", expand=True, padx=10, pady=(0,10))
        self.canvas = ctk.CTkCanvas(canvas_frame, width=512, height=512, bg="#2a2a3a", highlightthickness=0); self.canvas.pack(pady=10)
        self.canvas.bind("<B1-Motion>", self._paint); self.canvas.bind("<Button-1>", self._paint)
    def _set_color(self, c): self.current_color = c; self.color_preview.configure(fg_color=c)
    def _pick_custom_color(self):
        from tkinter import colorchooser
        c = colorchooser.askcolor(initialcolor=self.current_color, parent=self)
        if c and c[1]: self._set_color(c[1])
    def _hex_to_rgba(self, hex_color):
        hex_color = hex_color.lstrip("#")
        return (int(hex_color[0:2],16), int(hex_color[2:4],16), int(hex_color[4:6],16), 255)
    def _draw_grid(self):
        self.canvas.delete("all"); s = self.SCALE
        for i in range(65):
            self.canvas.create_line(i*s, 0, i*s, 64*s, fill="#3a3a4a")
            self.canvas.create_line(0, i*s, 64*s, i*s, fill="#3a3a4a")
        for y in range(64):
            for x in range(64):
                r,g,b,a = self.pixels[y][x]
                if a > 0: self.canvas.create_rectangle(x*s, y*s, (x+1)*s, (y+1)*s, fill=f"#{r:02x}{g:02x}{b:02x}", outline="")
    def _paint(self, event):
        x = event.x // self.SCALE; y = event.y // self.SCALE
        if 0 <= x < 64 and 0 <= y < 64:
            if self.tool == "eraser": self.pixels[y][x] = (0,0,0,0)
            else: self.pixels[y][x] = self._hex_to_rgba(self.current_color)
            self._draw_grid()
    def _clear(self): self.pixels = [[(0,0,0,0) for _ in range(64)] for _ in range(64)]; self._draw_grid()
    def _save(self):
        if not HAS_PIL: messagebox.showerror("Скин","Pillow не установлен"); return
        path = filedialog.asksaveasfilename(title="Сохранить скин", defaultextension=".png", filetypes=[("PNG","*.png")])
        if not path: return
        img = Image.new("RGBA", (64, 64), (0,0,0,0)); px = img.load()
        for y in range(64):
            for x in range(64): px[x,y] = self.pixels[y][x]
        img.save(path); messagebox.showinfo("Скин", f"Сохранено:\n{path}")
        if self.on_save: self.on_save(path)

# ---------- Mod Browser ----------
class ModBrowser(ctk.CTkToplevel):
    def __init__(self, parent, modpack, cf_api_key="", on_change=None):
        super().__init__(parent); self.title(f"Моды — {modpack['name']}"); self.geometry("1000x780"); self.configure(fg_color=BG)
        self.modpack = modpack; self.on_change = on_change; self.modrinth = Modrinth(); self.curseforge = CurseForge(cf_api_key); self.hits = []
        self._build_ui(); self._load_popular()
    def _build_ui(self):
        top = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=0, height=64); top.pack(fill="x"); top.pack_propagate(False)
        ctk.CTkLabel(top, text=f"📦 {self.modpack['name']}   ·   MC {self.modpack['mc_version']}   ·   {self.modpack['loader']}", font=("Segoe UI",14,"bold"), text_color=TEXT).pack(pady=18)
        sr = ctk.CTkFrame(self, fg_color="transparent"); sr.pack(fill="x", padx=14, pady=8)
        self.source_var = ctk.StringVar(value="Modrinth")
        ctk.CTkSegmentedButton(sr, values=["Modrinth","CurseForge"], variable=self.source_var, command=self._load_popular, selected_color=ACCENT).pack(side="left", padx=4)
        self.search_entry = ctk.CTkEntry(sr, placeholder_text="Поиск", width=280, height=38); self.search_entry.pack(side="left", padx=4)
        self.search_entry.bind("<Return>", lambda e: self._do_search())
        self.type_var = ctk.StringVar(value="mod"); ctk.CTkOptionMenu(sr, variable=self.type_var, values=["mod","resourcepack"], width=140, height=38).pack(side="left", padx=4)
        ctk.CTkButton(sr, text="🔍", width=60, height=38, fg_color=ACCENT, hover_color=ACCENT_HOVER, command=self._do_search).pack(side="left", padx=4)
        self.result_frame = ctk.CTkScrollableFrame(self, fg_color=BG, corner_radius=10); self.result_frame.pack(fill="both", expand=True, padx=14, pady=(0,14))
    def _load_popular(self): self.search_entry.delete(0,"end"); self._do_search()
    def _do_search(self):
        q = self.search_entry.get().strip(); source = self.source_var.get(); pt = self.type_var.get()
        for w in self.result_frame.winfo_children(): w.destroy()
        ctk.CTkLabel(self.result_frame, text="Загрузка...", text_color=TEXT_DIM).pack(pady=30)
        def worker():
            try:
                if source == "Modrinth":
                    loader = self.modpack["loader"] if pt=="mod" else None
                    hits = self.modrinth.search(q, self.modpack["mc_version"], loader, pt, "downloads", 20)
                    self.hits = [{"source":"modrinth","project_id":h["project_id"],"title":h.get("title","?"),"author":h.get("author","?"),"description":h.get("description",""),"downloads":h.get("downloads",0),"icon_url":h.get("icon_url"),"project_type":h.get("project_type",pt)} for h in hits]
                else:
                    hits = self.curseforge.search(q, self.modpack["mc_version"], self.modpack["loader"], pt, 20)
                    self.hits = [{"source":"curseforge","project_id":str(m.get("id","")),"title":m.get("name","?"),"author":(m.get("authors") or [{}])[0].get("name","?"),"description":m.get("summary",""),"downloads":m.get("downloadCount",0),"icon_url":(m.get("logo") or {}).get("thumbnailUrl"),"project_type":pt,"web_url":(m.get("links") or {}).get("websiteUrl","")} for m in hits]
                self.after(0, self._show_results)
            except Exception as e: self.after(0, lambda msg=str(e): self._show_error(msg))
        threading.Thread(target=worker, daemon=True).start()
    def _show_error(self, msg):
        for w in self.result_frame.winfo_children(): w.destroy()
        ctk.CTkLabel(self.result_frame, text=f"⚠ {msg}", text_color=DANGER).pack(pady=30)
    def _show_results(self):
        for w in self.result_frame.winfo_children(): w.destroy()
        if not self.hits: ctk.CTkLabel(self.result_frame, text="Ничего не найдено", text_color=TEXT_DIM).pack(pady=30); return
        for h in self.hits: self._make_card(h)
    def _make_card(self, hit):
        card = ctk.CTkFrame(self.result_frame, fg_color=CARD, corner_radius=12, height=96); card.pack(fill="x", pady=5, padx=6); card.pack_propagate(False)
        ctk.CTkLabel(card, text="📦", font=("Segoe UI",34), width=80).pack(side="left", padx=10)
        info = ctk.CTkFrame(card, fg_color="transparent"); info.pack(side="left", fill="both", expand=True, padx=8, pady=10)
        ctk.CTkLabel(info, text=hit["title"], font=("Segoe UI",13,"bold"), text_color=TEXT, anchor="w").pack(anchor="w")
        ctk.CTkLabel(info, text=f"{hit['source']} · by {hit['author']} · ⬇ {hit['downloads']}", font=("Segoe UI",10), text_color=TEXT_DIM, anchor="w").pack(anchor="w")
        ctk.CTkLabel(info, text=(hit.get("description") or "")[:120], font=("Segoe UI",10), text_color=TEXT_DIM, anchor="w", wraplength=600).pack(anchor="w")
        installed = self._is_installed(hit["project_id"], hit["source"])
        ctk.CTkButton(card, text="✓" if installed else "⬇", width=50, height=38, fg_color=SUCCESS if installed else ACCENT, command=lambda h=hit: self._install(h)).pack(side="right", padx=12)
    def _is_installed(self, pid, source):
        for key in ("mods","resourcepacks"):
            for item in self.modpack.get(key, []):
                if item.get("project_id")==pid and item.get("source")==source: return True
        return False
    def _install(self, hit):
        if self._is_installed(hit["project_id"], hit["source"]): return
        source = hit["source"]; pt = hit.get("project_type","mod"); key = "resourcepacks" if pt=="resourcepack" else "mods"
        def worker():
            try:
                if source == "modrinth":
                    versions = self.modrinth.get_versions(hit["project_id"], self.modpack["mc_version"], self.modpack["loader"] if pt=="mod" else None)
                    if not versions: self.after(0, lambda: messagebox.showwarning("Нет версии","Нет версии")); return
                    v = versions[0]; fi = v["files"][0]; fname = fi["filename"]; url = fi["url"]; version_id = v["id"]; project_id = hit["project_id"]
                else:
                    files = self.curseforge.get_files(hit["project_id"], self.modpack["mc_version"], self.modpack["loader"] if pt=="mod" else None)
                    if not files or not files[0].get("downloadUrl"):
                        self.after(0, lambda: messagebox.showwarning("Ручная загрузка","Скачайте вручную с CurseForge")); return
                    f = files[0]; fname = f["fileName"]; url = f["downloadUrl"]; version_id = str(f["id"]); project_id = hit["project_id"]
                mp_dir = get_modpack_dir(self.modpack["name"]); target = mp_dir/"game"/key; target.mkdir(parents=True, exist_ok=True); dest = target/fname
                r = requests.get(url, timeout=120, stream=True); r.raise_for_status()
                with open(dest,"wb") as fh:
                    for chunk in r.iter_content(65536): fh.write(chunk)
                entry = {"name":hit["title"],"source":source,"project_id":project_id,"version_id":version_id,"filename":fname,"download_url":url,"icon_url":hit.get("icon_url")}
                self.modpack.setdefault(key, []).append(entry); mps = load_modpacks()
                for i, mp in enumerate(mps):
                    if mp["name"]==self.modpack["name"]: mps[i] = self.modpack; break
                save_modpacks(mps); self.after(0, self._show_results)
                if self.on_change: self.on_change()
            except Exception as e: self.after(0, lambda msg=str(e): messagebox.showerror("Ошибка", msg))
        threading.Thread(target=worker, daemon=True).start()

# ---------- ГЛАВНОЕ ОКНО ----------
class RD5Launcher(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("RD5 Launcher v4.2")
        self.geometry("1180x880"); self.minsize(1080,780)
        self.settings = load_settings()
        # Применить тему ДО построения UI
        self._apply_theme_globals(self.settings.get("theme", "Game Ex"))
        self.configure(fg_color=BG)
        if self.settings.get("liquid_glass"):
            try: self.attributes('-alpha', 0.95)
            except Exception: pass
        self.acc_mgr = AccountManager(); self.modpacks = load_modpacks(); self.servers = load_servers()
        self.selected_modpack = ctk.StringVar(value="— выберите сборку —")
        self._bedrock_versions = list(BEDROCK_FALLBACK_VERSIONS)
        self._dungeons_versions = list(DUNGEONS_FALLBACK_VERSIONS)
        self._server_procs = {}
        self.skin_file = None
        # Steam state
        self.steam_mgr = None
        self.steam_current_chat = None
        self.steam_logged_in = False
        self._steam_game_covers = {}
        self._steam_tab_opened = False
        # UI
        self._build_ui()
        self._refresh_accounts_ui(); self._refresh_modpacks_ui(); self._refresh_console_ui()
        self._refresh_others_ui(); self._refresh_skins_ui(); self._refresh_install_ui(); self._refresh_servers_ui()
        # Init steam manager after UI is built
        self.steam_mgr = SteamManager(self._steam_event_handler)
        # Авто-открытие браузера при заходе на вкладку Steam
        self.after(500, self._poll_steam_tab)

    # ---------- Темы ----------
    def _apply_theme_globals(self, theme_name):
        global BG, PANEL, CARD, CARD_HOVER, ACCENT, ACCENT_HOVER, TEXT, TEXT_DIM
        theme = THEMES.get(theme_name, THEMES["Old"])
        BG           = theme["bg"]
        PANEL        = theme["panel"]
        CARD         = theme["card"]
        CARD_HOVER   = theme["card_hover"]
        ACCENT       = theme["accent"]
        ACCENT_HOVER = theme["accent_hover"]
        TEXT         = theme["text"]
        TEXT_DIM     = theme["text_dim"]
        # переключить appearance mode (light/dark) — важно для светлых тем
        try: ctk.set_appearance_mode(theme.get("appearance", "dark"))
        except Exception: pass

    def _apply_theme(self, theme_name):
        if theme_name not in THEMES: return
        self.settings["theme"] = theme_name
        save_settings(self.settings)
        self._apply_theme_globals(theme_name)
        self._rebuild_ui()

    def _rebuild_ui(self):
        was_steam_logged = self.steam_logged_in
        steam_id = None
        if self.steam_mgr and getattr(self.steam_mgr, "steam_id", None):
            steam_id = self.steam_mgr.steam_id
        for child in list(self.winfo_children()):
            try: child.destroy()
            except Exception: pass
        self.configure(fg_color=BG)
        self._build_ui()
        self._refresh_accounts_ui(); self._refresh_modpacks_ui(); self._refresh_console_ui()
        self._refresh_others_ui(); self._refresh_skins_ui(); self._refresh_install_ui(); self._refresh_servers_ui()
        if was_steam_logged and steam_id:
            try:
                self.steam_logged_in = True
                self.steam_status_label.configure(text=f"✅ Вход выполнен · {steam_id}", text_color=SUCCESS)
                self.steam_login_frame.pack_forget()
                self.steam_logout_frame.pack(fill="x")
            except Exception: pass

    # ---------- UI ----------
    def _build_ui(self):
        top = ctk.CTkFrame(self, height=64, corner_radius=0, fg_color=PANEL); top.pack(fill="x"); top.pack_propagate(False)
        ctk.CTkLabel(top, text="◆ RD5 LAUNCHER v4.2", font=("Segoe UI",20,"bold"), text_color=ACCENT).pack(side="left", padx=24)
        self.acc_label = ctk.CTkLabel(top, text="Аккаунт: не выбран", font=("Segoe UI",12), text_color=TEXT_DIM); self.acc_label.pack(side="right", padx=24)
        self.tabs = ctk.CTkTabview(self, fg_color=BG, segmented_button_selected_color=ACCENT, segmented_button_selected_hover_color=ACCENT_HOVER); self.tabs.pack(fill="both", expand=True, padx=14, pady=14)
        self.t_play = self.tabs.add("🎮 Играть")
        self.t_acc = self.tabs.add("👤 Аккаунты")
        self.t_mp = self.tabs.add("📦 Сборки")
        self.t_skin = self.tabs.add("🎨 Скины")
        self.t_srv = self.tabs.add("🖥 Сервер")
        self.t_install = self.tabs.add("📥 Установить игры")
        self.t_steam = self.tabs.add("🎮 Steam")
        self.t_other = self.tabs.add("🎯 Другие игры")
        self.t_console = self.tabs.add("🖥 Консоль")
        self.t_settings = self.tabs.add("⚙ Настройки")
        self._build_play(); self._build_accounts(); self._build_modpacks(); self._build_skins()
        self._build_servers(); self._build_install(); self._build_steam(); self._build_others()
        self._build_console(); self._build_settings()

    def _build_play(self):
        f = self.t_play; card = ctk.CTkFrame(f, fg_color=CARD, corner_radius=14); card.pack(fill="x", padx=20, pady=20)
        ctk.CTkLabel(card, text="Запуск Minecraft", font=("Segoe UI",16,"bold"), text_color=TEXT).pack(pady=(18,4))
        ctk.CTkLabel(card, text="Игра доступна только через сборку", font=("Segoe UI",11), text_color=TEXT_DIM).pack(pady=(0,16))
        row = ctk.CTkFrame(card, fg_color="transparent"); row.pack(pady=(0,20), padx=30, fill="x")
        self.mp_sel = ctk.CTkComboBox(row, variable=self.selected_modpack, values=["— выберите сборку —"], width=420, height=44, state="readonly"); self.mp_sel.pack(side="left", padx=(0,14))
        ctk.CTkButton(row, text="▶  ИГРАТЬ", command=self.play, height=46, width=200, font=("Segoe UI",14,"bold"), fg_color=ACCENT, hover_color=ACCENT_HOVER).pack(side="right")
        self.log_box = ctk.CTkTextbox(f, fg_color=BG, text_color=TEXT, font=("Consolas",11)); self.log_box.pack(fill="both", expand=True, padx=20, pady=(0,20)); self.log_box.configure(state="disabled")

    def _build_accounts(self):
        f = self.t_acc; br = ctk.CTkFrame(f, fg_color="transparent"); br.pack(fill="x", padx=20, pady=16)
        ctk.CTkButton(br, text="+ Локальный", command=self._add_offline, fg_color=CARD, hover_color=CARD_HOVER).pack(side="left", padx=4)
        ctk.CTkButton(br, text="+ Microsoft", command=self._add_ms, fg_color="#0078d4").pack(side="left", padx=4)
        ctk.CTkButton(br, text="+ Ely.by", command=self._add_ely, fg_color=ACCENT).pack(side="left", padx=4)
        self.accs_frame = ctk.CTkScrollableFrame(f, fg_color=BG, corner_radius=12); self.accs_frame.pack(fill="both", expand=True, padx=20, pady=(0,20))

    def _build_modpacks(self):
        f = self.t_mp; br = ctk.CTkFrame(f, fg_color="transparent"); br.pack(fill="x", padx=20, pady=16)
        ctk.CTkButton(br, text="+ Создать", command=self._create_mp, fg_color=ACCENT).pack(side="left", padx=4)
        ctk.CTkButton(br, text="🔄 Обновить", command=self._refresh_modpacks_ui, fg_color=CARD).pack(side="left", padx=4)
        self.mps_frame = ctk.CTkScrollableFrame(f, fg_color=BG, corner_radius=12); self.mps_frame.pack(fill="both", expand=True, padx=20, pady=(0,20))

    def _build_skins(self):
        f = self.t_skin
        ctk.CTkLabel(f, text="🎨 Система скинов", font=("Segoe UI",16,"bold"), text_color=TEXT).pack(pady=(20,6))
        ctk.CTkLabel(f, text="Загрузить PNG · Нарисовать свой · Применить к аккаунту", font=("Segoe UI",11), text_color=TEXT_DIM).pack(pady=(0,10))
        self.skin_acc_label = ctk.CTkLabel(f, text="Аккаунт не выбран", font=("Segoe UI",13,"bold"), text_color=ACCENT); self.skin_acc_label.pack(pady=(0,10))
        btn_row = ctk.CTkFrame(f, fg_color="transparent"); btn_row.pack(pady=10)
        ctk.CTkButton(btn_row, text="📂 Выбрать PNG", command=self._select_skin_file, fg_color=CARD, hover_color=CARD_HOVER, width=170).pack(side="left", padx=4)
        ctk.CTkButton(btn_row, text="✏ Нарисовать скин", command=self._open_skin_editor, fg_color=CF_ORANGE, hover_color="#d9532a", width=180).pack(side="left", padx=4)
        ctk.CTkButton(btn_row, text="✅ Применить", command=self._apply_skin, fg_color=ACCENT, hover_color=ACCENT_HOVER, width=150).pack(side="left", padx=4)
        ctk.CTkButton(btn_row, text="🗑 Сбросить", command=self._reset_skin, fg_color="#5a1a1a", width=130).pack(side="left", padx=4)
        self.skin_info = ctk.CTkLabel(f, text="", font=("Segoe UI",11), text_color=TEXT_DIM); self.skin_info.pack(pady=10)
        ctk.CTkLabel(f, text="ℹ Для оффлайн-аккаунтов нужен мод OfflineSkinInjector", font=("Segoe UI",10), text_color=WARN).pack(pady=10)

    def _refresh_skins_ui(self):
        acc = self.acc_mgr.current(); self.skin_acc_label.configure(text=f"Аккаунт: {acc.label}" if acc else "Аккаунт не выбран")

    def _select_skin_file(self):
        path = filedialog.askopenfilename(title="PNG скин 64×64", filetypes=[("PNG","*.png")])
        if path: self.skin_file = path; self.skin_info.configure(text=f"Файл: {os.path.basename(path)}")

    def _open_skin_editor(self):
        def on_save(path):
            self.skin_file = path; self.skin_info.configure(text=f"Нарисовано: {os.path.basename(path)}")
        SkinEditor(self, on_save=on_save)

    def _apply_skin(self):
        acc = self.acc_mgr.current()
        if not acc: messagebox.showwarning("Скин","Выберите аккаунт."); return
        if not self.skin_file: messagebox.showwarning("Скин","Выберите или нарисуйте PNG."); return
        if acc.type == "microsoft":
            try: upload_skin_microsoft(acc.access_token, self.skin_file); messagebox.showinfo("Скин","Загружен на Mojang."); self.skin_info.configure(text="✅ Microsoft")
            except Exception as e: messagebox.showerror("Скин", str(e))
        else:
            try: dest = save_offline_skin(acc, self.skin_file); messagebox.showinfo("Скин", f"Сохранено:\n{dest}"); self.skin_info.configure(text=f"✅ {dest.name}")
            except Exception as e: messagebox.showerror("Скин", str(e))

    def _reset_skin(self):
        acc = self.acc_mgr.current()
        if not acc: return
        if acc.type == "microsoft":
            try: reset_skin_microsoft(acc.access_token); messagebox.showinfo("Скин","Сброшен.")
            except Exception as e: messagebox.showerror("Скин", str(e))
        else:
            p = skin_path_for_account(acc)
            if p.exists(): p.unlink(); messagebox.showinfo("Скин","Удалён.")

    # ==================== СЕРВЕРЫ ====================
    def _build_servers(self):
        f = self.t_srv
        top_row = ctk.CTkFrame(f, fg_color="transparent"); top_row.pack(fill="x", padx=20, pady=(16,8))
        ctk.CTkLabel(top_row, text="🖥 Серверы Minecraft", font=("Segoe UI",16,"bold"), text_color=TEXT).pack(side="left")
        ctk.CTkButton(top_row, text="+ Создать сервер", command=self._create_server_dialog, fg_color=ACCENT, hover_color=ACCENT_HOVER, width=200, height=36).pack(side="right")
        ctk.CTkButton(top_row, text="🔄 Обновить", command=self._refresh_servers_ui, fg_color=CARD, hover_color=CARD_HOVER, width=120, height=36).pack(side="right", padx=4)
        self.servers_frame = ctk.CTkScrollableFrame(f, fg_color=BG, corner_radius=12); self.servers_frame.pack(fill="both", expand=True, padx=20, pady=(0,20))

    def _refresh_servers_ui(self):
        for w in self.servers_frame.winfo_children(): w.destroy()
        self.servers = load_servers()
        if not self.servers: ctk.CTkLabel(self.servers_frame, text="Серверов нет.\nНажмите «+ Создать сервер»", text_color=TEXT_DIM, font=("Segoe UI",13)).pack(pady=60); return
        for srv in self.servers: self._server_card(srv)

    def _server_card(self, srv):
        name = srv["name"]; proc = self._server_procs.get(name); running = proc and proc.running
        card = ctk.CTkFrame(self.servers_frame, fg_color=CARD, corner_radius=14); card.pack(fill="x", pady=6, padx=4)
        head = ctk.CTkFrame(card, fg_color="transparent"); head.pack(fill="x", padx=16, pady=(12,4))
        ctk.CTkLabel(head, text=f"🖥 {name}", font=("Segoe UI",14,"bold"), text_color=TEXT).pack(side="left")
        ctk.CTkLabel(head, text="🟢 Работает" if running else "⚫ Остановлен", font=("Segoe UI",11,"bold"), text_color=SUCCESS if running else TEXT_DIM).pack(side="left", padx=14)
        ctk.CTkLabel(head, text=f"MC {srv['mc_version']} · {srv['type']} · порт {srv['port']} · RAM {srv['memory_mb']}MB · online={'да' if srv['online_mode'] else 'нет'}", font=("Segoe UI",10), text_color=TEXT_DIM).pack(side="left", padx=8)
        btns = ctk.CTkFrame(card, fg_color="transparent"); btns.pack(fill="x", padx=16, pady=(4,14))
        if running:
            ctk.CTkButton(btns, text="⏹ Остановить", width=160, height=36, fg_color=DANGER, hover_color="#c81e1e", command=lambda n=name: self._stop_server(n)).pack(side="left", padx=4)
            ctk.CTkButton(btns, text="🖥 Консоль", width=140, height=36, fg_color=ACCENT, hover_color=ACCENT_HOVER, command=lambda n=name: self._open_server_console(n)).pack(side="left", padx=4)
        else:
            ctk.CTkButton(btns, text="▶ Запустить", width=160, height=36, fg_color=ACCENT, hover_color=ACCENT_HOVER, command=lambda s=srv: self._start_server(s)).pack(side="left", padx=4)
            ctk.CTkButton(btns, text="⚙ Настройки", width=140, height=36, fg_color=CARD_HOVER, hover_color="#3a3a5a", command=lambda s=srv: self._edit_server_config(s)).pack(side="left", padx=4)
        ctk.CTkButton(btns, text="📂 Папка", width=100, height=36, fg_color=CARD_HOVER, hover_color="#3a3a5a", command=lambda s=srv: self._open_server_folder(s)).pack(side="left", padx=4)
        ctk.CTkButton(btns, text="🗑 Удалить", width=110, height=36, fg_color="#5a1a1a", hover_color="#7a2020", command=lambda s=srv: self._delete_server(s)).pack(side="left", padx=4)

    def _create_server_dialog(self):
        dlg = ctk.CTkToplevel(self); dlg.title("Создать сервер"); dlg.geometry("520x500"); dlg.configure(fg_color=BG); dlg.grab_set()
        ctk.CTkLabel(dlg, text="🖥 Новый сервер", font=("Segoe UI",18,"bold"), text_color=TEXT).pack(pady=(20,10))
        ctk.CTkLabel(dlg, text="Название:", text_color=TEXT_DIM).pack(anchor="w", padx=30); e_name = ctk.CTkEntry(dlg, width=440, height=38, placeholder_text="Мой сервер"); e_name.pack(pady=(4,10))
        ctk.CTkLabel(dlg, text="Ядро:", text_color=TEXT_DIM).pack(anchor="w", padx=30)
        core_var = ctk.StringVar(value="paper")
        ctk.CTkSegmentedButton(dlg, values=["vanilla","paper"], variable=core_var, selected_color=ACCENT).pack(pady=(4,10))
        ctk.CTkLabel(dlg, text="Версия MC:", text_color=TEXT_DIM).pack(anchor="w", padx=30)
        mc_var = ctk.StringVar(value="1.21.4")
        ctk.CTkOptionMenu(dlg, variable=mc_var, values=SERVER_FALLBACK_MC_VERSIONS, width=440, height=38).pack(pady=(4,10))
        ctk.CTkLabel(dlg, text="Порт:", text_color=TEXT_DIM).pack(anchor="w", padx=30); e_port = ctk.CTkEntry(dlg, width=440, height=38); e_port.insert(0, "25565"); e_port.pack(pady=(4,10))
        ctk.CTkLabel(dlg, text="Память (MB):", text_color=TEXT_DIM).pack(anchor="w", padx=30); e_mem = ctk.CTkEntry(dlg, width=440, height=38); e_mem.insert(0, "2048"); e_mem.pack(pady=(4,10))
        om_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(dlg, text="online-mode (лицензия)", variable=om_var, text_color=TEXT).pack(anchor="w", padx=30, pady=6)
        def go():
            name = e_name.get().strip()
            if not name: messagebox.showwarning("Сервер","Введите название."); return
            try:
                port = int(e_port.get().strip()); mem = int(e_mem.get().strip())
                if not (1024 <= port <= 65535): raise ValueError
                if mem < 512: raise ValueError
            except ValueError: messagebox.showwarning("Сервер","Порт 1024-65535, память ≥512"); return
            if any(s["name"]==name for s in self.servers): messagebox.showwarning("Сервер","Название занято."); return
            dlg.destroy(); self._create_server_async(name, core_var.get(), mc_var.get(), port, mem, om_var.get())
        ctk.CTkButton(dlg, text="📦 Создать", command=go, fg_color=ACCENT, hover_color=ACCENT_HOVER, width=440, height=44, font=("Segoe UI",13,"bold")).pack(pady=16)

    def _create_server_async(self, name, core, mc, port, mem, om):
        self._log(f"🖥 Создание сервера «{name}»...")
        def worker():
            try: create_server(name, core, mc, port, mem, om, self._log); self.after(0, self._refresh_servers_ui)
            except Exception as e: self._log(f"❌ {e}")
        threading.Thread(target=worker, daemon=True).start()

    def _start_server(self, srv):
        name = srv["name"]
        if name in self._server_procs and self._server_procs[name].running: self._log("Уже работает"); return
        proc = ServerProcess(srv, self._log); self._server_procs[name] = proc; proc.start()
        self.after(500, self._refresh_servers_ui)

    def _stop_server(self, name):
        if name in self._server_procs: self._server_procs[name].stop()
        self.after(1000, self._refresh_servers_ui)

    def _open_server_console(self, name):
        if name not in self._server_procs: return
        proc = self._server_procs[name]
        dlg = ctk.CTkToplevel(self); dlg.title(f"🖥 {name}"); dlg.geometry("900x600"); dlg.configure(fg_color=BG)
        ctk.CTkLabel(dlg, text=f"🖥 {name}", font=("Segoe UI",14,"bold"), text_color=TEXT).pack(pady=(10,6))
        ctk.CTkLabel(dlg, text="op <ник> · say <текст> · stop · whitelist add <ник> · list", font=("Segoe UI",10), text_color=TEXT_DIM).pack(pady=(0,6))
        console = ctk.CTkTextbox(dlg, fg_color=BG, text_color=TEXT, font=("Consolas",10)); console.pack(fill="both", expand=True, padx=10, pady=6); console.configure(state="disabled")
        row = ctk.CTkFrame(dlg, fg_color="transparent"); row.pack(fill="x", padx=10, pady=(0,10))
        e_cmd = ctk.CTkEntry(row, placeholder_text="op Steve", width=600); e_cmd.pack(side="left", padx=4, fill="x", expand=True)
        def send():
            cmd = e_cmd.get().strip()
            if cmd: proc.send(cmd); e_cmd.delete(0, "end")
        e_cmd.bind("<Return>", lambda e: send())
        ctk.CTkButton(row, text="▶", width=60, fg_color=ACCENT, command=send).pack(side="left", padx=4)
        ctk.CTkButton(row, text="⏹", width=60, fg_color=DANGER, command=lambda: proc.stop()).pack(side="left", padx=4)
        proc.log_callback = lambda m: self._console_log(console, m)

    def _console_log(self, console, msg):
        def do():
            console.configure(state="normal"); console.insert("end", str(msg)+"\n"); console.see("end"); console.configure(state="disabled")
        self.after(0, do)

    def _edit_server_config(self, srv):
        p = Path(srv["path"]) / "server.properties"
        if not p.exists(): messagebox.showerror("Сервер","Файл не найден"); return
        dlg = ctk.CTkToplevel(self); dlg.title("Настройки"); dlg.geometry("700x600"); dlg.configure(fg_color=BG); dlg.grab_set()
        ctk.CTkLabel(dlg, text=f"⚙ {srv['name']}", font=("Segoe UI",14,"bold"), text_color=TEXT).pack(pady=10)
        text = ctk.CTkTextbox(dlg, fg_color=BG, text_color=TEXT, font=("Consolas",11)); text.pack(fill="both", expand=True, padx=14, pady=6)
        text.insert("1.0", p.read_text(encoding="utf-8"))
        def save():
            p.write_text(text.get("1.0","end").rstrip(), encoding="utf-8"); messagebox.showinfo("Сервер","Сохранено"); dlg.destroy()
        ctk.CTkButton(dlg, text="💾 Сохранить", command=save, fg_color=ACCENT).pack(pady=10)

    def _open_server_folder(self, srv):
        try:
            if sys.platform.startswith("win"): os.startfile(srv["path"])
            elif sys.platform == "darwin": subprocess.Popen(["open", srv["path"]])
            else: subprocess.Popen(["xdg-open", srv["path"]])
        except Exception as e: messagebox.showerror("Папка", str(e))

    def _delete_server(self, srv):
        if not messagebox.askyesno("Удалить", f"Удалить «{srv['name']}»?"): return
        if srv["name"] in self._server_procs:
            self._server_procs[srv["name"]].force_kill(); del self._server_procs[srv["name"]]
        try: shutil.rmtree(srv["path"])
        except Exception: pass
        save_servers([s for s in load_servers() if s["name"] != srv["name"]]); self._refresh_servers_ui()

    # ==================== УСТАНОВИТЬ ИГРЫ ====================
    def _build_install(self):
        f = self.t_install
        top_row = ctk.CTkFrame(f, fg_color="transparent"); top_row.pack(fill="x", padx=20, pady=(16,8))
        ctk.CTkLabel(top_row, text="📥 Установка игр", font=("Segoe UI",16,"bold"), text_color=TEXT).pack(side="left")
        ctk.CTkButton(top_row, text="🔄 Проверить снова", command=self._refresh_install_ui, fg_color=CARD, hover_color=CARD_HOVER, width=180, height=36).pack(side="right")
        self.install_frame = ctk.CTkScrollableFrame(f, fg_color=BG, corner_radius=12)
        self.install_frame.pack(fill="both", expand=True, padx=20, pady=(0,20))

    def _refresh_install_ui(self):
        for w in self.install_frame.winfo_children(): w.destroy()
        self._install_card("bedrock", "🧱 Minecraft Bedrock", "Minecraft for Windows", self._bedrock_versions, find_bedrock, STORE_IDS["bedrock"], True)
        self._install_card("dungeons", "⚔ Minecraft Dungeons", "Экшен-RPG", self._dungeons_versions, find_dungeons, STORE_IDS["dungeons"], False)
        self._install_card("legends", "🏰 Minecraft Legends", "Стратегия", None, find_legends, STORE_IDS["legends"], False)

    def _install_card(self, key, title, desc, versions, finder, pid, allow_manual):
        exe = finder(); installed = exe is not None
        card = ctk.CTkFrame(self.install_frame, fg_color=CARD, corner_radius=14); card.pack(fill="x", pady=6, padx=4)
        head = ctk.CTkFrame(card, fg_color="transparent"); head.pack(fill="x", padx=16, pady=(12,4))
        ctk.CTkLabel(head, text=title, font=("Segoe UI",15,"bold"), text_color=TEXT).pack(side="left")
        ctk.CTkLabel(head, text="✓ Установлен" if installed else "○ Не установлен", font=("Segoe UI",11,"bold"), text_color=SUCCESS if installed else TEXT_DIM).pack(side="left", padx=14)
        mid = ctk.CTkFrame(card, fg_color="transparent"); mid.pack(fill="x", padx=16, pady=(0,6))
        ctk.CTkLabel(mid, text=desc, font=("Segoe UI",10), text_color=TEXT_DIM).pack(anchor="w")
        if versions:
            vr = ctk.CTkFrame(mid, fg_color="transparent"); vr.pack(anchor="w", pady=(4,0))
            ctk.CTkLabel(vr, text="Версия:", text_color=TEXT_DIM, font=("Segoe UI",11)).pack(side="left", padx=(0,8))
            var = ctk.StringVar(value=versions[0]); setattr(self, f"{key}_ver_var", var)
            ctk.CTkOptionMenu(vr, variable=var, values=versions, width=180, height=34).pack(side="left")
        btn = ctk.CTkFrame(card, fg_color="transparent"); btn.pack(fill="x", padx=16, pady=(4,14))
        ctk.CTkButton(btn, text="📥 Установить", width=180, height=38, fg_color=ACCENT, hover_color=ACCENT_HOVER, command=lambda k=key: self._start_install(k)).pack(side="left", padx=4)
        if allow_manual: ctk.CTkButton(btn, text="📂 .appx", width=150, height=38, fg_color=CF_ORANGE, hover_color="#d9532a", command=self._install_local_appx).pack(side="left", padx=4)
        ctk.CTkButton(btn, text="📖 Инструкция", width=140, height=38, fg_color=CARD_HOVER, hover_color="#3a3a5a", command=lambda p=pid, t=title: _open_store_rg(p, t, self._log)).pack(side="left", padx=4)

    def _install_local_appx(self):
        path = filedialog.askopenfilename(title=".appx/.msixvc", filetypes=[("Пакеты","*.appx *.msixvc *.msix"),("Все","*.*")])
        if not path: return
        threading.Thread(target=lambda: (install_from_local_file(path, self._log), self.after(0, self._refresh_install_ui)), daemon=True).start()

    def _start_install(self, key):
        def worker():
            try:
                if key == "bedrock":
                    v = getattr(self, "bedrock_ver_var", None); install_bedrock(v.get() if v else "1.21.20.03", self._log)
                elif key == "dungeons":
                    v = getattr(self, "dungeons_ver_var", None); install_dungeons(v.get() if v else "1.17.0.0", self._log)
                elif key == "legends": install_legends(self._log)
            except Exception as e: self._log(f"❌ {e}")
            finally: self.after(0, self._refresh_install_ui); self.after(0, self._refresh_others_ui)
        threading.Thread(target=worker, daemon=True).start()

    # ==================== STEAM CLIENT ====================
    def _build_steam(self):
        f = self.t_steam

        # --- Блок браузерного входа (работает всегда) ---
        browser_card = ctk.CTkFrame(f, fg_color=CARD, corner_radius=14)
        browser_card.pack(fill="x", padx=20, pady=(16, 8))

        ctk.CTkLabel(browser_card, text="🌐 Вход через браузер",
                     font=("Segoe UI", 15, "bold"), text_color=TEXT).pack(
            anchor="w", padx=20, pady=(14, 4))
        ctk.CTkLabel(browser_card,
                     text="Откроет Steam в браузере — войдите через QR-код, логин/пароль или зарегистрируйтесь.\n"
                          "После входа в браузере используйте нативную форму ниже для подключения аккаунта к лаунчеру.",
                     font=("Segoe UI", 10), text_color=TEXT_DIM,
                     justify="left").pack(anchor="w", padx=20, pady=(0, 10))

        browser_btns = ctk.CTkFrame(browser_card, fg_color="transparent")
        browser_btns.pack(fill="x", padx=20, pady=(0, 14))

        ctk.CTkButton(browser_btns, text="🌐 Открыть страницу входа",
                      command=lambda: webbrowser.open("https://store.steampowered.com/login/"),
                      fg_color=STEAM_BLUE, hover_color=STEAM_MID,
                      text_color="#0f0f17", width=200, height=40).pack(side="left", padx=4)

        ctk.CTkButton(browser_btns, text="📱 QR-код",
                      command=lambda: webbrowser.open(
                          "https://store.steampowered.com/login/?redir=&redir_ssl=1"),
                      fg_color=STEAM_MID, hover_color=STEAM_DARK,
                      width=130, height=40).pack(side="left", padx=4)

        ctk.CTkButton(browser_btns, text="✍ Логин / Пароль",
                      command=lambda: webbrowser.open("https://store.steampowered.com/login/"),
                      fg_color=STEAM_MID, hover_color=STEAM_DARK,
                      width=160, height=40).pack(side="left", padx=4)

        ctk.CTkButton(browser_btns, text="📝 Регистрация",
                      command=lambda: webbrowser.open("https://store.steampowered.com/join/"),
                      fg_color=CARD_HOVER, hover_color="#3a3a5a",
                      width=160, height=40).pack(side="left", padx=4)

        # --- Если библиотека steam не установлена — показываем ошибку и выходим ---
        if not HAS_STEAM:
            warn = ctk.CTkFrame(f, fg_color=CARD, corner_radius=14)
            warn.pack(fill="x", padx=20, pady=(0, 10))
            ctk.CTkLabel(warn, text="⚠ Библиотека steam не установлена",
                         font=("Segoe UI", 16, "bold"), text_color=DANGER).pack(
                pady=(14, 4))
            ctk.CTkLabel(warn, text="Установите: pip install steam[client]",
                         font=("Consolas", 12), text_color=TEXT).pack(pady=2)
            ctk.CTkLabel(warn,
                         text="После установки перезапустите лаунчер.\n"
                              "Кнопки браузерного входа выше работают и без библиотеки.",
                         font=("Segoe UI", 10), text_color=TEXT_DIM).pack(pady=(2, 14))
            return

        # --- Панель входа / профиля (нативный клиент) ---
        login_card = ctk.CTkFrame(f, fg_color=STEAM_DARK, corner_radius=14)
        login_card.pack(fill="x", padx=20, pady=(0, 10))

        header_row = ctk.CTkFrame(login_card, fg_color="transparent")
        header_row.pack(fill="x", padx=20, pady=(16, 4))
        ctk.CTkLabel(header_row, text="🎮 Steam (нативный клиент)",
                     font=("Segoe UI", 16, "bold"),
                     text_color=STEAM_BLUE).pack(side="left")
        self.steam_status_label = ctk.CTkLabel(header_row, text="Не подключён",
                                               font=("Segoe UI", 11),
                                               text_color=TEXT_DIM)
        self.steam_status_label.pack(side="left", padx=16)

        self.steam_login_frame = ctk.CTkFrame(login_card, fg_color="transparent")
        self.steam_login_frame.pack(fill="x", padx=20, pady=(0, 16))

        row = ctk.CTkFrame(self.steam_login_frame, fg_color="transparent")
        row.pack(fill="x", pady=(4, 8))
        ctk.CTkLabel(row, text="Логин:", font=("Segoe UI", 11),
                     text_color=TEXT_DIM, width=70).pack(side="left")
        self.steam_user_entry = ctk.CTkEntry(row, placeholder_text="steam_username",
                                             width=280, height=40)
        self.steam_user_entry.pack(side="left", padx=(0, 8))

        row2 = ctk.CTkFrame(self.steam_login_frame, fg_color="transparent")
        row2.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(row2, text="Пароль:", font=("Segoe UI", 11),
                     text_color=TEXT_DIM, width=70).pack(side="left")
        self.steam_pass_entry = ctk.CTkEntry(row2, placeholder_text="••••••••",
                                             show="•", width=280, height=40)
        self.steam_pass_entry.pack(side="left", padx=(0, 8))
        self.steam_pass_entry.bind("<Return>", lambda e: self._steam_login())

        row3 = ctk.CTkFrame(self.steam_login_frame, fg_color="transparent")
        row3.pack(fill="x", pady=(0, 4))
        ctk.CTkButton(row3, text="🔐 Войти", command=self._steam_login,
                      width=180, height=42, fg_color=STEAM_BLUE,
                      hover_color=STEAM_MID, text_color="#0f0f17",
                      font=("Segoe UI", 13, "bold")).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row3, text="📖 Steam Guard справка", width=200, height=42,
                      fg_color=CARD_HOVER, hover_color="#3a3a5a",
                      command=lambda: webbrowser.open(
                          "https://help.steampowered.com/ru/faqs/view/4D3E-8C4E-2B4F-7B8D")
                      ).pack(side="left", padx=4)

        ctk.CTkLabel(self.steam_login_frame,
                     text="ℹ Для библиотеки игр нужен Steam Web API Key (настройки → Steam).\n"
                          "Без ключа показываются только локально установленные игры.",
                     font=("Segoe UI", 10), text_color=WARN,
                     justify="left").pack(anchor="w", pady=(10, 0))

        self.steam_logout_frame = ctk.CTkFrame(login_card, fg_color="transparent")
        ctk.CTkButton(self.steam_logout_frame, text="🚪 Выйти из Steam",
                      width=200, height=40, fg_color=DANGER,
                      hover_color="#c81e1e",
                      command=self._steam_logout).pack(side="left", padx=20, pady=14)

        # --- Внутренние вкладки ---
        self.steam_subtabs = ctk.CTkTabview(f, fg_color=BG,
                                            segmented_button_selected_color=STEAM_BLUE,
                                            segmented_button_selected_hover_color=STEAM_MID)
        self.steam_subtabs.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        self.steam_tab_lib = self.steam_subtabs.add("📚 Библиотека")
        self.steam_tab_friends = self.steam_subtabs.add("👥 Друзья")
        self.steam_tab_chat = self.steam_subtabs.add("💬 Чат")

        # Библиотека
        lib_top = ctk.CTkFrame(self.steam_tab_lib, fg_color="transparent")
        lib_top.pack(fill="x", padx=10, pady=(10, 6))
        self.steam_lib_search = ctk.CTkEntry(lib_top, placeholder_text="🔍 Поиск по библиотеке...",
                                             width=300, height=36)
        self.steam_lib_search.pack(side="left", padx=(0, 6))
        self.steam_lib_search.bind("<KeyRelease>", lambda e: self._filter_steam_library())
        self.steam_lib_count_label = ctk.CTkLabel(lib_top, text="",
                                                  font=("Segoe UI", 11),
                                                  text_color=TEXT_DIM)
        self.steam_lib_count_label.pack(side="left", padx=8)
        ctk.CTkButton(lib_top, text="🔄 Обновить", width=120, height=36,
                      fg_color=CARD, hover_color=CARD_HOVER,
                      command=lambda: self.steam_mgr and self.steam_mgr.load_games()
                      ).pack(side="right")

        self.steam_lib_frame = ctk.CTkScrollableFrame(self.steam_tab_lib, fg_color=BG)
        self.steam_lib_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self._steam_lib_games = []

        # Друзья
        self.steam_friends_frame = ctk.CTkScrollableFrame(self.steam_tab_friends, fg_color=BG)
        self.steam_friends_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Чат
        chat_header = ctk.CTkFrame(self.steam_tab_chat, fg_color=STEAM_DARK, corner_radius=8)
        chat_header.pack(fill="x", padx=10, pady=(10, 6))
        self.steam_chat_header = ctk.CTkLabel(chat_header,
                                              text="Выберите друга во вкладке «Друзья»",
                                              font=("Segoe UI", 12, "bold"),
                                              text_color=STEAM_BLUE)
        self.steam_chat_header.pack(pady=8, padx=12)

        self.steam_chat_text = ctk.CTkTextbox(self.steam_tab_chat,
                                              fg_color=STEAM_DARK,
                                              text_color=TEXT,
                                              font=("Consolas", 11),
                                              state="disabled")
        self.steam_chat_text.pack(fill="both", expand=True, padx=10, pady=(0, 6))

        chat_input_row = ctk.CTkFrame(self.steam_tab_chat, fg_color="transparent")
        chat_input_row.pack(fill="x", padx=10, pady=(0, 10))
        self.steam_chat_entry = ctk.CTkEntry(chat_input_row,
                                             placeholder_text="Сообщение...",
                                             height=38, state="disabled")
        self.steam_chat_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.steam_chat_entry.bind("<Return>", lambda e: self._steam_send_message())
        self.steam_chat_send_btn = ctk.CTkButton(
            chat_input_row, text="📤 Отправить", width=140, height=38,
            fg_color=STEAM_BLUE, hover_color=STEAM_MID,
            text_color="#0f0f17", state="disabled",
            command=self._steam_send_message)
        self.steam_chat_send_btn.pack(side="left")

    def _steam_login(self):
        if not self.steam_mgr or not HAS_STEAM:
            messagebox.showerror("Steam", "Библиотека steam не установлена.")
            return
        username = self.steam_user_entry.get().strip()
        password = self.steam_pass_entry.get().strip()
        if not username or not password:
            messagebox.showwarning("Steam", "Введите логин и пароль.")
            return
        self.steam_status_label.configure(text="🔄 Подключение...", text_color=WARN)
        api_key = self.settings.get("steam_api_key", "").strip() or None
        self.steam_mgr.login(username, password, api_key=api_key)

    def _steam_logout(self):
        if self.steam_mgr:
            self.steam_mgr.logout()

    def _steam_event_handler(self, event, data):
        try:
            self.after(0, lambda: self._process_steam_event(event, data))
        except Exception:
            pass

    def _process_steam_event(self, event, data):
        if event == "login":
            if data:
                self.steam_logged_in = True
                self.steam_status_label.configure(
                    text=f"✅ Вход выполнен · {data['steam_id']}",
                    text_color=SUCCESS)
                self.steam_login_frame.pack_forget()
                self.steam_logout_frame.pack(fill="x")
            else:
                self.steam_logged_in = False
                self.steam_status_label.configure(text="Не подключён",
                                                   text_color=TEXT_DIM)
                self.steam_login_frame.pack(fill="x", padx=20, pady=(0, 16))
                self.steam_logout_frame.pack_forget()
                self._clear_steam_library()
                self._clear_steam_friends()
                self.steam_current_chat = None
                self.steam_chat_header.configure(text="Выберите друга во вкладке «Друзья»")
                self.steam_chat_text.configure(state="normal")
                self.steam_chat_text.delete("1.0", "end")
                self.steam_chat_text.configure(state="disabled")
                self.steam_chat_entry.configure(state="disabled")
                self.steam_chat_send_btn.configure(state="disabled")

        elif event == "steamguard_needed":
            domain = data or "unknown"
            domain_hint = {"email": "email", "mobile": "Steam Mobile"}.get(domain, domain)
            code = simpledialog.askstring(
                "Steam Guard",
                f"Введите код из Steam Guard ({domain_hint}):",
                parent=self)
            if self.steam_mgr:
                self.steam_mgr.provide_steamguard_code(code)

        elif event == "friends":
            self._render_steam_friends(data)

        elif event == "games":
            self._render_steam_library(data)

        elif event == "chat_message":
            self._append_steam_chat_message(data)

        elif event == "error":
            messagebox.showerror("Steam", str(data))

    # ---------- Steam: рендер библиотеки ----------
    def _clear_steam_library(self):
        self._steam_lib_games = []
        for w in self.steam_lib_frame.winfo_children():
            w.destroy()
        try: self.steam_lib_count_label.configure(text="")
        except Exception: pass

    def _render_steam_library(self, games):
        self._steam_lib_games = games or []
        try: self.steam_lib_count_label.configure(text=f"Игр: {len(self._steam_lib_games)}")
        except Exception: pass
        self._filter_steam_library()

    def _filter_steam_library(self):
        q = ""
        try: q = self.steam_lib_search.get().strip().lower()
        except Exception: pass
        for w in self.steam_lib_frame.winfo_children():
            w.destroy()
        games = self._steam_lib_games
        if q:
            games = [g for g in games if q in (g.get("name","").lower())]
        if not games:
            ctk.CTkLabel(self.steam_lib_frame, text="Библиотека пуста", text_color=TEXT_DIM).pack(pady=40)
            return
        for g in games:
            card = ctk.CTkFrame(self.steam_lib_frame, fg_color=CARD, corner_radius=10)
            card.pack(fill="x", pady=4, padx=4)
            appid = g.get("appid"); name = g.get("name","?")
            playtime_h = (g.get("playtime", 0) or 0) / 60.0
            local = g.get("local", False)
            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="both", expand=True, padx=12, pady=8)
            ctk.CTkLabel(info, text=name, font=("Segoe UI", 12, "bold"),
                         text_color=TEXT, anchor="w").pack(anchor="w")
            sub = f"AppID {appid} · {playtime_h:.1f}ч" + (" · локально" if local else "")
            ctk.CTkLabel(info, text=sub, font=("Segoe UI", 10),
                         text_color=TEXT_DIM, anchor="w").pack(anchor="w")
            ctk.CTkButton(card, text="▶", width=44, height=36,
                          fg_color=ACCENT, hover_color=ACCENT_HOVER,
                          command=lambda a=appid: self._launch_steam_game(a)).pack(side="right", padx=10)

    def _launch_steam_game(self, appid):
        try:
            if sys.platform.startswith("win"):
                os.startfile(f"steam://run/{appid}")
            else:
                webbrowser.open(f"steam://run/{appid}")
        except Exception as e:
            messagebox.showerror("Steam", f"Не удалось запустить: {e}")

    # ---------- Steam: рендер друзей ----------
    def _clear_steam_friends(self):
        for w in self.steam_friends_frame.winfo_children():
            w.destroy()

    def _render_steam_friends(self, friends):
        self._clear_steam_friends()
        if not friends:
            ctk.CTkLabel(self.steam_friends_frame,
                         text="Друзей нет", text_color=TEXT_DIM).pack(pady=40)
            return
        state_names = {0: "Не в сети", 1: "В сети", 2: "Занят", 3: "Нет на месте", 4: "Спит", 5: "Ищет обмен", 6: "Ищет игру" }
        for f in friends:
            card = ctk.CTkFrame(self.steam_friends_frame, fg_color=CARD, corner_radius=10)
            card.pack(fill="x", pady=4, padx=4)
            state = f.get("state", 0)
            color = SUCCESS if state in (1,6) else TEXT_DIM
            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="both", expand=True, padx=12, pady=8)
            ctk.CTkLabel(info, text=f.get("name","?"), font=("Segoe UI", 12, "bold"),
                         text_color=TEXT, anchor="w").pack(anchor="w")
            ctk.CTkLabel(info, text=state_names.get(state, "—"),
                         font=("Segoe UI", 10), text_color=color,
                         anchor="w").pack(anchor="w")
            ctk.CTkButton(card, text="💬 Чат", width=90, height=36,
                          fg_color=STEAM_BLUE, hover_color=STEAM_MID,
                          text_color="#0f0f17",
                          command=lambda fr=f: self._open_steam_chat(fr)).pack(side="right", padx=10)

    def _open_steam_chat(self, friend):
        self.steam_current_chat = friend
        self.steam_chat_header.configure(text=f"💬 {friend.get('name','?')}")
        self.steam_chat_entry.configure(state="normal")
        self.steam_chat_send_btn.configure(state="normal")
        self.steam_subtabs.set("💬 Чат")

    def _steam_send_message(self):
        if not self.steam_current_chat or not self.steam_mgr:
            return
        text = self.steam_chat_entry.get().strip()
        if not text:
            return
        sid = self.steam_current_chat.get("steam_id")
        self.steam_mgr.send_message(sid, text)
        self.steam_chat_entry.delete(0, "end")
        self._append_steam_chat_message({"from": "me", "name": "Я", "message": text})

    def _append_steam_chat_message(self, data):
        try:
            self.steam_chat_text.configure(state="normal")
            sender = data.get("name", data.get("from", "?"))
            msg = data.get("message", "")
            self.steam_chat_text.insert("end", f"[{sender}] {msg}\n")
            self.steam_chat_text.see("end")
            self.steam_chat_text.configure(state="disabled")
        except Exception:
            pass

    # ---------- Авто-открытие браузера Steam ----------
    def _poll_steam_tab(self):
        try:
            current = self.tabs.get()
            if current == "🎮 Steam":
                if not self._steam_tab_opened:
                    self._steam_tab_opened = True
                    if self.settings.get("steam_browser_login", True):
                        try: webbrowser.open("https://store.steampowered.com/login/")
                        except Exception: pass
            else:
                self._steam_tab_opened = False
        except Exception:
            pass
        self.after(500, self._poll_steam_tab)

    # ==================== ДРУГИЕ ИГРЫ ====================
    def _build_others(self):
        f = self.t_other
        top = ctk.CTkFrame(f, fg_color="transparent")
        top.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(top, text="🎯 Установленные игры Steam / Epic",
                     font=("Segoe UI", 16, "bold"), text_color=TEXT).pack(side="left")
        ctk.CTkButton(top, text="🔄 Обновить", command=self._refresh_others_ui,
                      fg_color=CARD, hover_color=CARD_HOVER, width=120, height=36).pack(side="right")
        ctk.CTkButton(top, text="🌐 Открыть Steam",
                      command=lambda: (open_steam(), self._log("▶ Steam запущен")),
                      fg_color=STEAM_BLUE, hover_color=STEAM_MID,
                      text_color="#0f0f17", width=160, height=36).pack(side="right", padx=6)
        self.others_frame = ctk.CTkScrollableFrame(f, fg_color=BG, corner_radius=12)
        self.others_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def _refresh_others_ui(self):
        for w in self.others_frame.winfo_children():
            w.destroy()
        # Steam games
        steam_games = get_steam_games()
        if not steam_games:
            ctk.CTkLabel(self.others_frame, text="Игры Steam не найдены",
                         text_color=TEXT_DIM, font=("Segoe UI", 13)).pack(pady=20)
        else:
            for g in steam_games:
                card = ctk.CTkFrame(self.others_frame, fg_color=CARD, corner_radius=10)
                card.pack(fill="x", pady=4, padx=4)
                info = ctk.CTkFrame(card, fg_color="transparent")
                info.pack(side="left", fill="both", expand=True, padx=12, pady=8)
                ctk.CTkLabel(info, text=g["name"], font=("Segoe UI", 12, "bold"),
                             text_color=TEXT, anchor="w").pack(anchor="w")
                ctk.CTkLabel(info, text=f"Steam · AppID {g['appid']}",
                             font=("Segoe UI", 10), text_color=TEXT_DIM,
                             anchor="w").pack(anchor="w")
                ctk.CTkButton(card, text="▶", width=44, height=36,
                              fg_color=ACCENT, hover_color=ACCENT_HOVER,
                              command=lambda a=g["appid"]: self._launch_steam_game(a)
                              ).pack(side="right", padx=10)
        # Epic
        epic = find_epic_launcher()
        ecard = ctk.CTkFrame(self.others_frame, fg_color=CARD, corner_radius=14)
        ecard.pack(fill="x", pady=6, padx=4)
        ctk.CTkLabel(ecard, text="🎯 Epic Games",
                     font=("Segoe UI", 14, "bold"), text_color=TEXT).pack(
            anchor="w", padx=16, pady=(12, 4))
        ctk.CTkLabel(ecard,
                     text=f"✓ Установлен: {epic}" if epic else "○ Не найден",
                     font=("Segoe UI", 11),
                     text_color=SUCCESS if epic else TEXT_DIM).pack(
            anchor="w", padx=16)
        ctk.CTkButton(ecard, text="🌐 Открыть Epic", width=160, height=36,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      command=lambda: (open_epic(), self._log("▶ Epic"))).pack(
            anchor="w", padx=16, pady=(6, 14))

    # ==================== КОНСОЛЬ ====================
    def _build_console(self):
        f = self.t_console
        top = ctk.CTkFrame(f, fg_color="transparent")
        top.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(top, text="🖥 Консоль",
                     font=("Segoe UI", 16, "bold"), text_color=TEXT).pack(side="left")
        ctk.CTkLabel(top, text="Тема:", text_color=TEXT_DIM).pack(side="left", padx=(20, 4))
        self.console_theme_var = ctk.StringVar(value=self.settings.get("console_theme", "Dark"))
        ctk.CTkOptionMenu(top, variable=self.console_theme_var,
                          values=list(CONSOLE_THEMES.keys()),
                          command=self._apply_console_theme,
                          width=140, height=34).pack(side="left", padx=4)
        ctk.CTkLabel(top, text="Шрифт:", text_color=TEXT_DIM).pack(side="left", padx=(12, 4))
        self.console_font_var = ctk.StringVar(value=str(self.settings.get("console_font_size", 11)))
        ctk.CTkOptionMenu(top, variable=self.console_font_var,
                          values=["9", "10", "11", "12", "13", "14", "16", "18"],
                          command=self._apply_console_font,
                          width=80, height=34).pack(side="left", padx=4)
        ctk.CTkButton(top, text="🗑 Очистить", command=self._clear_console,
                      fg_color=CARD, hover_color=CARD_HOVER, width=120, height=34).pack(side="right")
        self.console_box = ctk.CTkTextbox(f, fg_color=BG, text_color=TEXT,
                                          font=("Consolas", 11))
        self.console_box.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.console_box.configure(state="disabled")
        self._apply_console_theme(self.console_theme_var.get())

    def _refresh_console_ui(self):
        try:
            self.console_theme_var.set(self.settings.get("console_theme", "Dark"))
            self._apply_console_theme(self.settings.get("console_theme", "Dark"))
            self.console_font_var.set(str(self.settings.get("console_font_size", 11)))
            self._apply_console_font(str(self.settings.get("console_font_size", 11)))
        except Exception:
            pass

    def _apply_console_theme(self, name):
        t = CONSOLE_THEMES.get(name, CONSOLE_THEMES["Dark"])
        self.settings["console_theme"] = name
        save_settings(self.settings)
        try:
            self.console_box.configure(fg_color=t["bg"], text_color=t["fg"])
        except Exception:
            pass

    def _apply_console_font(self, size):
        try:
            size = int(size)
            self.settings["console_font_size"] = size
            save_settings(self.settings)
            self.console_box.configure(font=("Consolas", size))
        except Exception:
            pass

    def _clear_console(self):
        try:
            self.console_box.configure(state="normal")
            self.console_box.delete("1.0", "end")
            self.console_box.configure(state="disabled")
        except Exception:
            pass

    # ==================== НАСТРОЙКИ ====================
    def _build_settings(self):
        f = self.t_settings
        sf = ctk.CTkScrollableFrame(f, fg_color=BG, corner_radius=12)
        sf.pack(fill="both", expand=True, padx=20, pady=20)

        # Тема
        card = ctk.CTkFrame(sf, fg_color=CARD, corner_radius=14)
        card.pack(fill="x", pady=6, padx=4)
        ctk.CTkLabel(card, text="🎨 Тема интерфейса",
                     font=("Segoe UI", 14, "bold"), text_color=TEXT).pack(
            anchor="w", padx=16, pady=(14, 6))
        self.theme_var = ctk.StringVar(value=self.settings.get("theme", "Game Ex"))
        ctk.CTkOptionMenu(card, variable=self.theme_var, values=list(THEMES.keys()),
                          command=lambda v: self._apply_theme(v),
                          width=240, height=40).pack(anchor="w", padx=16, pady=(0, 14))

        # Java
        card2 = ctk.CTkFrame(sf, fg_color=CARD, corner_radius=14)
        card2.pack(fill="x", pady=6, padx=4)
        ctk.CTkLabel(card2, text="☕ Java",
                     font=("Segoe UI", 14, "bold"), text_color=TEXT).pack(
            anchor="w", padx=16, pady=(14, 6))
        jp_row = ctk.CTkFrame(card2, fg_color="transparent")
        jp_row.pack(fill="x", padx=16, pady=(0, 14))
        self.java_entry = ctk.CTkEntry(jp_row, width=400, height=38,
                                       placeholder_text="Авто (поиск в системе)")
        self.java_entry.pack(side="left", padx=(0, 6))
        self.java_entry.insert(0, self.settings.get("java_path", ""))
        ctk.CTkButton(jp_row, text="📂", width=50, height=38,
                      fg_color=CARD_HOVER, hover_color="#3a3a5a",
                      command=self._pick_java).pack(side="left", padx=4)
        ctk.CTkButton(jp_row, text="💾 Сохранить", width=140, height=38,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      command=self._save_java).pack(side="left", padx=4)

        # CurseForge
        card3 = ctk.CTkFrame(sf, fg_color=CARD, corner_radius=14)
        card3.pack(fill="x", pady=6, padx=4)
        ctk.CTkLabel(card3, text="🔑 CurseForge API Key",
                     font=("Segoe UI", 14, "bold"), text_color=TEXT).pack(
            anchor="w", padx=16, pady=(14, 6))
        ctk.CTkLabel(card3, text="Получите на console.curseforge.com → API Keys",
                     font=("Segoe UI", 10), text_color=TEXT_DIM).pack(
            anchor="w", padx=16)
        cf_row = ctk.CTkFrame(card3, fg_color="transparent")
        cf_row.pack(fill="x", padx=16, pady=(6, 14))
        self.cf_entry = ctk.CTkEntry(cf_row, width=400, height=38,
                                     placeholder_text="$2a$10$...")
        self.cf_entry.pack(side="left", padx=(0, 6))
        self.cf_entry.insert(0, self.settings.get("curseforge_api_key", ""))
        ctk.CTkButton(cf_row, text="💾 Сохранить", width=140, height=38,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      command=self._save_cf).pack(side="left", padx=4)

        # Steam
        card4 = ctk.CTkFrame(sf, fg_color=CARD, corner_radius=14)
        card4.pack(fill="x", pady=6, padx=4)
        ctk.CTkLabel(card4, text="🎮 Steam",
                     font=("Segoe UI", 14, "bold"), text_color=TEXT).pack(
            anchor="w", padx=16, pady=(14, 6))
        ctk.CTkLabel(card4,
                     text="Web API Key (steamcommunity.com/dev/apikey) — для списка всех игр",
                     font=("Segoe UI", 10), text_color=TEXT_DIM).pack(
            anchor="w", padx=16)
        st_row = ctk.CTkFrame(card4, fg_color="transparent")
        st_row.pack(fill="x", padx=16, pady=(6, 10))
        self.steam_key_entry = ctk.CTkEntry(st_row, width=400, height=38,
                                            placeholder_text="API Key")
        self.steam_key_entry.pack(side="left", padx=(0, 6))
        self.steam_key_entry.insert(0, self.settings.get("steam_api_key", ""))
        ctk.CTkButton(st_row, text="💾 Сохранить", width=140, height=38,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      command=self._save_steam_key).pack(side="left", padx=4)
        self.steam_browser_var = ctk.BooleanVar(value=self.settings.get("steam_browser_login", True))
        ctk.CTkCheckBox(card4,
                        text="Автоматически открывать браузер при входе на вкладку Steam",
                        variable=self.steam_browser_var, text_color=TEXT,
                        command=self._toggle_steam_browser).pack(
            anchor="w", padx=16, pady=(0, 14))

        # Прочее
        card5 = ctk.CTkFrame(sf, fg_color=CARD, corner_radius=14)
        card5.pack(fill="x", pady=6, padx=4)
        ctk.CTkLabel(card5, text="⚙ Прочее",
                     font=("Segoe UI", 14, "bold"), text_color=TEXT).pack(
            anchor="w", padx=16, pady=(14, 6))
        self.liquid_var = ctk.BooleanVar(value=self.settings.get("liquid_glass", False))
        ctk.CTkCheckBox(card5, text="Liquid glass (полупрозрачность окна)",
                        variable=self.liquid_var, text_color=TEXT,
                        command=self._toggle_liquid).pack(
            anchor="w", padx=16, pady=(0, 14))

        # О лаунчере
        card6 = ctk.CTkFrame(sf, fg_color=CARD, corner_radius=14)
        card6.pack(fill="x", pady=6, padx=4)
        ctk.CTkLabel(card6, text="◆ RD5 Launcher v4.2",
                     font=("Segoe UI", 14, "bold"), text_color=ACCENT).pack(
            anchor="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(card6, text=f"Данные: {DATA_DIR}",
                     font=("Segoe UI", 10), text_color=TEXT_DIM).pack(
            anchor="w", padx=16, pady=(0, 14))

    def _pick_java(self):
        p = filedialog.askopenfilename(title="java.exe / java",
                                       filetypes=[("Java", "java* java.exe"), ("Все", "*.*")])
        if p:
            self.java_entry.delete(0, "end")
            self.java_entry.insert(0, p)

    def _save_java(self):
        self.settings["java_path"] = self.java_entry.get().strip()
        save_settings(self.settings)
        messagebox.showinfo("Настройки", "Java путь сохранён")

    def _save_cf(self):
        self.settings["curseforge_api_key"] = self.cf_entry.get().strip()
        save_settings(self.settings)
        messagebox.showinfo("Настройки", "CurseForge ключ сохранён")

    def _save_steam_key(self):
        self.settings["steam_api_key"] = self.steam_key_entry.get().strip()
        save_settings(self.settings)
        messagebox.showinfo("Настройки", "Steam API ключ сохранён")

    def _toggle_steam_browser(self):
        self.settings["steam_browser_login"] = bool(self.steam_browser_var.get())
        save_settings(self.settings)

    def _toggle_liquid(self):
        self.settings["liquid_glass"] = bool(self.liquid_var.get())
        save_settings(self.settings)
        try:
            self.attributes('-alpha', 0.95 if self.settings["liquid_glass"] else 1.0)
        except Exception:
            pass

    # ==================== АККАУНТЫ ====================
    def _refresh_accounts_ui(self):
        for w in self.accs_frame.winfo_children():
            w.destroy()
        if not self.acc_mgr.accounts:
            ctk.CTkLabel(self.accs_frame,
                         text="Аккаунтов нет.\nДобавьте локальный или Microsoft.",
                         text_color=TEXT_DIM, font=("Segoe UI", 13)).pack(pady=60)
            self.acc_label.configure(text="Аккаунт: не выбран")
            try: self._refresh_skins_ui()
            except Exception: pass
            return
        cur = self.acc_mgr.current()
        self.acc_label.configure(text=f"Аккаунт: {cur.label}" if cur else "Аккаунт: не выбран")
        for i, acc in enumerate(self.acc_mgr.accounts):
            self._account_card(i, acc, i == self.acc_mgr.current_index)
        try: self._refresh_skins_ui()
        except Exception: pass

    def _account_card(self, idx, acc, active):
        card = ctk.CTkFrame(self.accs_frame,
                            fg_color=CARD if not active else CARD_HOVER,
                            corner_radius=14,
                            border_width=2 if active else 0,
                            border_color=ACCENT if active else CARD)
        card.pack(fill="x", pady=6, padx=4)
        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(fill="x", padx=16, pady=(12, 4))
        icon = {"offline": "👤", "microsoft": "🪟", "ely": "🌐"}.get(acc.type, "👤")
        ctk.CTkLabel(head, text=f"{icon} {acc.label}",
                     font=("Segoe UI", 13, "bold"), text_color=TEXT).pack(side="left")
        ctk.CTkLabel(head, text=f"UUID: {acc.uuid[:8]}...",
                     font=("Segoe UI", 10), text_color=TEXT_DIM).pack(side="left", padx=12)
        if active:
            ctk.CTkLabel(head, text="● Активен",
                         font=("Segoe UI", 10, "bold"), text_color=SUCCESS).pack(side="right")
        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.pack(fill="x", padx=16, pady=(4, 12))
        ctk.CTkButton(btns, text="✓ Выбрать", width=130, height=34,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      command=lambda i=idx: self._select_account(i)).pack(side="left", padx=4)
        ctk.CTkButton(btns, text="🗑 Удалить", width=110, height=34,
                      fg_color="#5a1a1a", hover_color="#7a2020",
                      command=lambda i=idx: self._remove_account(i)).pack(side="left", padx=4)

    def _select_account(self, idx):
        self.acc_mgr.set_current(idx)
        self._refresh_accounts_ui()

    def _remove_account(self, idx):
        acc = self.acc_mgr.accounts[idx]
        if not messagebox.askyesno("Удалить", f"Удалить аккаунт «{acc.label}»?"):
            return
        self.acc_mgr.remove(idx)
        self._refresh_accounts_ui()

    def _add_offline(self):
        name = simpledialog.askstring("Локальный аккаунт", "Введите ник:", parent=self)
        if not name or not name.strip():
            return
        name = name.strip()[:16]
        if any(a.type == "offline" and a.username.lower() == name.lower()
               for a in self.acc_mgr.accounts):
            messagebox.showwarning("Аккаунт", "Такой уже есть")
            return
        acc = Account.new_offline(name)
        self.acc_mgr.add(acc)
        self._refresh_accounts_ui()
        self._log(f"✅ Локальный аккаунт: {name}")

    def _add_ms(self):
        acc = Account({"type": "microsoft", "username": "…", "uuid": "",
                       "label": "Microsoft · вход..."})
        def on_status(msg):
            try:
                self.after(0, lambda: self._log(f"🪟 {msg}"))
            except Exception:
                pass
        def worker():
            try:
                auth = MicrosoftAuth(acc)
                auth.device_flow(on_status=on_status)
                self.after(0, lambda: self._finalize_ms(acc))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Microsoft", str(e)))
        threading.Thread(target=worker, daemon=True).start()

    def _finalize_ms(self, acc):
        self.acc_mgr.add(acc)
        self._refresh_accounts_ui()
        self._log(f"✅ Microsoft: {acc.username}")

    def _add_ely(self):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Ely.by")
        dlg.geometry("420x320")
        dlg.configure(fg_color=BG)
        dlg.grab_set()
        ctk.CTkLabel(dlg, text="🌐 Ely.by",
                     font=("Segoe UI", 16, "bold"), text_color=TEXT).pack(pady=(18, 10))
        ctk.CTkLabel(dlg, text="Email / ник:", text_color=TEXT_DIM).pack(anchor="w", padx=30)
        e_user = ctk.CTkEntry(dlg, width=340, height=38)
        e_user.pack(pady=(4, 10))
        ctk.CTkLabel(dlg, text="Пароль:", text_color=TEXT_DIM).pack(anchor="w", padx=30)
        e_pass = ctk.CTkEntry(dlg, width=340, height=38, show="•")
        e_pass.pack(pady=(4, 14))
        def go():
            u = e_user.get().strip()
            p = e_pass.get()
            if not u or not p:
                messagebox.showwarning("Ely.by", "Заполните поля")
                return
            dlg.destroy()
            acc = Account({"type": "ely", "username": u, "uuid": "",
                           "label": f"Ely.by · {u}"})
            def worker():
                try:
                    auth = ElyByAuth(acc)
                    auth.login(u, p, on_status=lambda m: self._log(f"🌐 {m}"))
                    self.after(0, lambda: self._finalize_ely(acc))
                except Exception as e:
                    self.after(0, lambda: messagebox.showerror("Ely.by", str(e)))
            threading.Thread(target=worker, daemon=True).start()
        ctk.CTkButton(dlg, text="Войти", command=go, fg_color=ACCENT,
                      hover_color=ACCENT_HOVER, width=340, height=42,
                      font=("Segoe UI", 12, "bold")).pack(pady=8)

    def _finalize_ely(self, acc):
        self.acc_mgr.add(acc)
        self._refresh_accounts_ui()
        self._log(f"✅ Ely.by: {acc.username}")

    # ==================== СБОРКИ ====================
    def _refresh_modpacks_ui(self):
        for w in self.mps_frame.winfo_children():
            w.destroy()
        self.modpacks = load_modpacks()
        names = ["— выберите сборку —"] + [mp["name"] for mp in self.modpacks]
        try:
            self.mp_sel.configure(values=names)
            if self.selected_modpack.get() not in names:
                self.selected_modpack.set("— выберите сборку —")
        except Exception:
            pass
        if not self.modpacks:
            ctk.CTkLabel(self.mps_frame, text="Сборок нет.\nНажмите «+ Создать»",
                         text_color=TEXT_DIM, font=("Segoe UI", 13)).pack(pady=60)
            return
        for mp in self.modpacks:
            self._modpack_card(mp)

    def _modpack_card(self, mp):
        card = ctk.CTkFrame(self.mps_frame, fg_color=CARD, corner_radius=14)
        card.pack(fill="x", pady=6, padx=4)
        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(fill="x", padx=16, pady=(12, 4))
        ctk.CTkLabel(head, text=f"📦 {mp['name']}",
                     font=("Segoe UI", 14, "bold"), text_color=TEXT).pack(side="left")
        ctk.CTkLabel(head, text=f"MC {mp['mc_version']} · {mp['loader']}",
                     font=("Segoe UI", 11), text_color=TEXT_DIM).pack(side="left", padx=14)
        mods_n = len(mp.get("mods", []))
        rp_n = len(mp.get("resourcepacks", []))
        ctk.CTkLabel(head, text=f"модов: {mods_n} · ресурспаков: {rp_n}",
                     font=("Segoe UI", 10), text_color=TEXT_DIM).pack(side="right")
        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.pack(fill="x", padx=16, pady=(4, 14))
        ctk.CTkButton(btns, text="▶ Играть", width=130, height=36,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      command=lambda m=mp: self._play_modpack(m)).pack(side="left", padx=4)
        ctk.CTkButton(btns, text="🧩 Моды", width=110, height=36,
                      fg_color=CF_ORANGE, hover_color="#d9532a",
                      command=lambda m=mp: self._open_mod_browser(m)).pack(side="left", padx=4)
        ctk.CTkButton(btns, text="📂 Папка", width=110, height=36,
                      fg_color=CARD_HOVER, hover_color="#3a3a5a",
                      command=lambda m=mp: self._open_modpack_folder(m)).pack(side="left", padx=4)
        ctk.CTkButton(btns, text="🗑 Удалить", width=110, height=36,
                      fg_color="#5a1a1a", hover_color="#7a2020",
                      command=lambda m=mp: self._delete_modpack(m)).pack(side="left", padx=4)

    def _create_mp(self):
        dlg = ctk.CTkToplevel(self)
        dlg.title("Новая сборка")
        dlg.geometry("480x440")
        dlg.configure(fg_color=BG)
        dlg.grab_set()
        ctk.CTkLabel(dlg, text="📦 Новая сборка",
                     font=("Segoe UI", 18, "bold"), text_color=TEXT).pack(pady=(20, 10))
        ctk.CTkLabel(dlg, text="Название:", text_color=TEXT_DIM).pack(anchor="w", padx=30)
        e_name = ctk.CTkEntry(dlg, width=400, height=38, placeholder_text="Моя сборка")
        e_name.pack(pady=(4, 10))
        ctk.CTkLabel(dlg, text="Версия MC:", text_color=TEXT_DIM).pack(anchor="w", padx=30)
        mc_var = ctk.StringVar(value="1.21.4")
        ctk.CTkOptionMenu(dlg, variable=mc_var, values=MODPACK_MC_VERSIONS,
                          width=400, height=38).pack(pady=(4, 10))
        ctk.CTkLabel(dlg, text="Загрузчик:", text_color=TEXT_DIM).pack(anchor="w", padx=30)
        loader_var = ctk.StringVar(value="fabric")
        ctk.CTkSegmentedButton(dlg, values=LOADERS, variable=loader_var,
                               selected_color=ACCENT).pack(pady=(4, 6))
        hint = ctk.CTkLabel(dlg, text="", font=("Segoe UI", 10), text_color=TEXT_DIM)
        hint.pack(pady=(0, 10))
        def upd_hint(*_):
            hint.configure(text=LOADER_HINTS.get(loader_var.get(), ""))
        loader_var.trace_add("write", upd_hint)
        upd_hint()
        def go():
            name = e_name.get().strip()
            if not name:
                messagebox.showwarning("Сборка", "Введите название")
                return
            if any(m["name"] == name for m in load_modpacks()):
                messagebox.showwarning("Сборка", "Название занято")
                return
            dlg.destroy()
            mp_dir = get_modpack_dir(name)
            (mp_dir / "game" / "mods").mkdir(parents=True, exist_ok=True)
            (mp_dir / "game" / "resourcepacks").mkdir(parents=True, exist_ok=True)
            mp = {"name": name, "mc_version": mc_var.get(), "loader": loader_var.get(),
                  "mods": [], "resourcepacks": [], "path": str(mp_dir)}
            mps = load_modpacks()
            mps.append(mp)
            save_modpacks(mps)
            self._refresh_modpacks_ui()
            self._log(f"✅ Сборка «{name}» создана")
        ctk.CTkButton(dlg, text="📦 Создать", command=go, fg_color=ACCENT,
                      hover_color=ACCENT_HOVER, width=400, height=42,
                      font=("Segoe UI", 13, "bold")).pack(pady=14)

    def _open_mod_browser(self, mp):
        ModBrowser(self, mp,
                   cf_api_key=self.settings.get("curseforge_api_key", ""),
                   on_change=self._refresh_modpacks_ui)

    def _open_modpack_folder(self, mp):
        p = mp.get("path") or str(get_modpack_dir(mp["name"]))
        try:
            if sys.platform.startswith("win"): os.startfile(p)
            elif sys.platform == "darwin": subprocess.Popen(["open", p])
            else: subprocess.Popen(["xdg-open", p])
        except Exception as e:
            messagebox.showerror("Папка", str(e))

    def _delete_modpack(self, mp):
        if not messagebox.askyesno("Удалить",
                                   f"Удалить сборку «{mp['name']}» и все файлы?"):
            return
        try: shutil.rmtree(get_modpack_dir(mp["name"]))
        except Exception: pass
        mps = [m for m in load_modpacks() if m["name"] != mp["name"]]
        save_modpacks(mps)
        self._refresh_modpacks_ui()

    # ==================== ЗАПУСК ИГРЫ ====================
    def play(self):
        acc = self.acc_mgr.current()
        if not acc:
            messagebox.showwarning("Запуск", "Выберите аккаунт (вкладка 👤 Аккаунты)")
            return
        name = self.selected_modpack.get()
        if not name or name.startswith("—"):
            messagebox.showwarning("Запуск", "Выберите сборку")
            return
        mp = next((m for m in load_modpacks() if m["name"] == name), None)
        if not mp:
            messagebox.showerror("Запуск", "Сборка не найдена")
            return
        self._play_modpack(mp)

    def _play_modpack(self, mp):
        acc = self.acc_mgr.current()
        if not acc:
            messagebox.showwarning("Запуск", "Выберите аккаунт")
            return
        self._log(f"▶ Запуск сборки «{mp['name']}» (MC {mp['mc_version']} / {mp['loader']})")
        def worker():
            try:
                mc = mp["mc_version"]
                loader = mp["loader"]
                ensure_vanilla(mc, self._log)
                vid = install_loader(mc, loader, self._log)
                vi = load_version(vid)
                game_dir = get_modpack_dir(mp["name"]) / "game"
                game_dir.mkdir(parents=True, exist_ok=True)
                java = find_java(self.settings)
                skin_file = None
                sp = skin_path_for_account(acc)
                if sp.exists():
                    skin_file = str(sp)
                cmd = build_launch_cmd(vi, acc, game_dir, java, skin_file=skin_file)
                self._log(f"▶ java {vi['id']}")
                proc = subprocess.Popen(cmd, cwd=str(game_dir),
                                        stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT,
                                        text=True, bufsize=1,
                                        encoding="utf-8", errors="ignore")
                def reader():
                    try:
                        for line in proc.stdout:
                            self._log(line.rstrip())
                    except Exception:
                        pass
                    self._log("⏹ Игра завершена")
                threading.Thread(target=reader, daemon=True).start()
            except Exception as e:
                self._log(f"❌ {e}")
                try:
                    self.after(0, lambda m=str(e): messagebox.showerror("Запуск", m))
                except Exception:
                    pass
        threading.Thread(target=worker, daemon=True).start()

    # ==================== ЛОГ ====================
    def _log(self, msg):
        text = str(msg)
        def do():
            try:
                self.log_box.configure(state="normal")
                self.log_box.insert("end", text + "\n")
                self.log_box.see("end")
                self.log_box.configure(state="disabled")
            except Exception:
                pass
            try:
                cb = getattr(self, "console_box", None)
                if cb is not None:
                    cb.configure(state="normal")
                    cb.insert("end", text + "\n")
                    cb.see("end")
                    cb.configure(state="disabled")
            except Exception:
                pass
        try:
            self.after(0, do)
        except Exception:
            pass


# ---------- Точка входа ----------
if __name__ == "__main__":
    try:
        app = RD5Launcher()
        app.mainloop()
    except Exception as e:
        try:
            messagebox.showerror("RD5 Launcher", f"Критическая ошибка:\n{e}")
        except Exception:
            print(f"Критическая ошибка: {e}")
        raise