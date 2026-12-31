#!/usr/bin/env python3
"""RD5 Launcher v5.4 — все функции + Old-тема со всеми вкладками + ресурспаки + сборки + обложка."""

import os, sys, json, uuid, time, hashlib, zipfile, subprocess, threading, webbrowser
import re, shutil, platform, queue, base64, io
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

def _ensure_deps():
    """Автоустановка Python-зависимостей при первом запуске."""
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
import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    Image = ImageTk = None

try:
    from steam.client import SteamClient
    from steam.enums import EResult
    from steam.steamid import SteamID
    from steam.webapi import WebAPI
    HAS_STEAM = True
except ImportError:
    HAS_STEAM = False
    SteamClient = EResult = SteamID = WebAPI = None

# ============================================================================
# КОНСТАНТЫ
# ============================================================================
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
BEDROCK_FALLBACK_VERSIONS = ["1.21.20.03", "1.21.0.03", "1.20.81.01", "1.20.61.01",
                             "1.20.51.01", "1.20.41.02", "1.20.31.01", "1.20.15.01", "1.20.12.01"]
DUNGEONS_FALLBACK_VERSIONS = ["1.17.0.0", "1.16.1.0", "1.15.1.0", "1.14.1.0",
                              "1.13.0.0", "1.12.1.0", "1.11.1.0"]
SERVER_FALLBACK_MC_VERSIONS = ["1.21.4", "1.21.3", "1.21.1", "1.21.0", "1.20.6", "1.20.4",
                               "1.20.1", "1.19.4", "1.19.2", "1.18.2", "1.16.5", "1.12.2", "1.8.9"]
MODPACK_MC_VERSIONS = SERVER_FALLBACK_MC_VERSIONS
LOADERS = ["fabric", "quilt", "forge", "neoforge"]

DATA_DIR = Path.home() / ".rd5_launcher"
GAME_DIR = DATA_DIR / "game"
CONFIG_FILE = DATA_DIR / "config.json"
ACCOUNTS_FILE = DATA_DIR / "accounts.json"
MODPACKS_DIR = DATA_DIR / "modpacks"
SKINS_DIR = DATA_DIR / "skins"
TOOLS_DIR = DATA_DIR / "tools"
SERVERS_DIR = DATA_DIR / "servers"
COVER_FILE = DATA_DIR / "cover.png"
for d in (DATA_DIR, GAME_DIR, MODPACKS_DIR, SKINS_DIR, TOOLS_DIR, SERVERS_DIR):
    d.mkdir(parents=True, exist_ok=True)

BG = "#0b1f0b"; PANEL = "#0f2a0f"; CARD = "#133313"; CARD_HOVER = "#1c4a1c"
ACCENT = "#22ff22"; ACCENT_HOVER = "#00cc00"; TEXT = "#e8ffe8"; TEXT_DIM = "#7fb87f"
SUCCESS = "#22c55e"; DANGER = "#ef4444"; CF_ORANGE = "#f16436"; WARN = "#f59e0b"
STEAM_BLUE = "#66c0f4"; STEAM_DARK = "#1b2838"; STEAM_MID = "#2a475e"

THEMES = {
    "Old":         {"bg": "#f0f0f0", "panel": "#f0f0f0", "card": "#ffffff",
                    "card_hover": "#e5e5e5", "accent": "#0078d4",
                    "accent_hover": "#005a9e", "text": "#000000",
                    "text_dim": "#555555", "appearance": "light", "legacy_tk": False,
                    "danger": "#c0392b", "success": "#27ae60", "warn": "#d68910"},
    "Green Dark":  {"bg": "#0b1f0b", "panel": "#0f2a0f", "card": "#133313",
                    "card_hover": "#1c4a1c", "accent": "#22ff22",
                    "accent_hover": "#00cc00", "text": "#e8ffe8",
                    "text_dim": "#7fb87f", "appearance": "dark", "legacy_tk": False,
                    "danger": "#ef4444", "success": "#22c55e", "warn": "#f59e0b"},
    "Green Light": {"bg": "#f0fff0", "panel": "#ffffff", "card": "#ffffff",
                    "card_hover": "#e0f5e0", "accent": "#00b800",
                    "accent_hover": "#009000", "text": "#0a2a0a",
                    "text_dim": "#5a7a5a", "appearance": "light", "legacy_tk": False,
                    "danger": "#c0392b", "success": "#27ae60", "warn": "#d68910"},
    "Feon":        {"bg": "#0f0f17", "panel": "#1a1a2e", "card": "#22223a",
                    "card_hover": "#2d2d50", "accent": "#7c3aed",
                    "accent_hover": "#6d28d9", "text": "#e0e0f0",
                    "text_dim": "#808090", "appearance": "dark", "legacy_tk": False,
                    "danger": "#ef4444", "success": "#22c55e", "warn": "#f59e0b"},
    "Game Ex":     {"bg": "#0a0e1a", "panel": "#0f1520", "card": "#161c2c",
                    "card_hover": "#1f2940", "accent": "#ff6b35",
                    "accent_hover": "#e85a25", "text": "#e8eef8",
                    "text_dim": "#7c8ba5", "appearance": "dark", "legacy_tk": False,
                    "danger": "#ef4444", "success": "#22c55e", "warn": "#f59e0b"},
}

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ============================================================================
# УТИЛИТЫ
# ============================================================================
def load_json(path, default=None):
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return default if default is not None else {}

def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

def offline_uuid(name):
    d = bytearray(hashlib.md5(("OfflinePlayer:" + name).encode()).digest())
    d[6] = (d[6] & 0x0F) | 0x30
    d[8] = (d[8] & 0x3F) | 0x80
    return str(uuid.UUID(bytes=bytes(d)))

def _machine_arch():
    m = platform.machine().lower()
    if m in ("x86_64", "amd64"): return "x86_64"
    if m in ("i386", "i686", "x86"): return "x86"
    if m in ("aarch64", "arm64"): return "arm64"
    return m

def rules_allow(rules, features=None):
    if not rules:
        return True
    features = features or {}
    allowed = False
    cur = "windows" if sys.platform.startswith("win") else (
          "osx" if sys.platform == "darwin" else "linux")
    cur_arch = _machine_arch()
    for rule in rules:
        rf = rule.get("features") or {}
        if not all(features.get(k, False) == v for k, v in rf.items()):
            continue
        osr = rule.get("os") or {}
        if osr.get("name") and osr["name"] != cur:
            continue
        if osr.get("arch"):
            if osr["arch"] == "x86" and cur_arch != "x86": continue
            if osr["arch"] == "arm64" and cur_arch != "arm64": continue
        allowed = (rule.get("action") == "allow")
    return allowed

def sanitize_name(name):
    return "".join(c if c.isalnum() or c in "-_ " else "_" for c in name).strip()[:40] or "modpack"

def dedupe_paths(paths):
    seen, result = set(), []
    for p in paths:
        try:
            key = os.path.normcase(os.path.abspath(p))
        except Exception:
            key = str(p)
        if key not in seen:
            seen.add(key)
            result.append(p)
    return result

def dedupe_libraries(libraries):
    def ver_tuple(ver_str):
        parts = re.split(r'[.\-+]', ver_str)
        out = []
        for p in parts:
            if p.isdigit(): out.append(int(p))
            else: break
        return tuple(out) if out else (0,)

    best, raw_extras = {}, []
    for lib in libraries:
        name = lib.get("name", "")
        parts = name.split(":")
        if len(parts) < 3:
            raw_extras.append(lib)
            continue
        group, artifact, version = parts[0], parts[1], parts[2]
        classifier = parts[3] if len(parts) > 3 else ""
        key = f"{group}:{artifact}:{classifier}"
        if key not in best:
            best[key] = lib
        else:
            old_ver = best[key].get("name", "").split(":")[2]
            try:
                if ver_tuple(version) > ver_tuple(old_ver):
                    best[key] = lib
            except Exception:
                pass
    return list(best.values()) + raw_extras

def find_java(settings=None):
    if settings:
        jp = settings.get("java_path", "")
        if jp and Path(jp).exists():
            return jp
    try:
        subprocess.run(["java", "-version"], capture_output=True, check=True)
        return "java"
    except Exception:
        pass
    if sys.platform.startswith("win"):
        for base in (Path("C:/Program Files/Java"),
                     Path("C:/Program Files/Eclipse Adoptium"),
                     Path("C:/Program Files/Microsoft")):
            if base.exists():
                for p in base.rglob("java.exe"):
                    return str(p)
    raise Exception("Java не найдена. Укажите путь в настройках.")

def open_folder(path):
    try:
        if sys.platform.startswith("win"):
            os.startfile(str(path))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(path)])
        else:
            subprocess.Popen(["xdg-open", str(path)])
    except Exception as e:
        messagebox.showerror("Папка", str(e))

# ============================================================================
# ОБЛОЖКА (генерация/загрузка)
# ============================================================================
def _generate_pixel_cover(path):
    """Рисует пиксельную обложку rD/LAUN по присланному изображению."""
    if not HAS_PIL:
        return None
    grid = [
        "KKKKKKKKKKKKKKKK",
        "KKKKKKKKKKKKKKKK",
        "KKKKKKKKKKKKKKKK",
        "KKKGGGKKGGGGKKKK",
        "KKKGKKKKGKKGKKKK",
        "KKKGKKKKGOOGKKKK",
        "KKKGKKKKKOGGKKKK",
        "KKKKKKKKKGGKKKKK",
        "KKKKKKKKKKKKKKKK",
        "KKMMMMKMMMKMKMKK",
        "KKMKKKMKMKMKMKMK",
        "KKMMMMKMMMKMKMKK",
        "KKKKKKKKKKKKKKKK",
        "KKKKKKKKKKKKKKKK",
        "KKKKKKKKKKKKKKKK",
        "KKKKKKKKKKKKKKKK",
    ]
    colors = {
        "K": (5, 5, 5),
        "G": (0, 224, 0),
        "O": (190, 115, 25),
        "M": (195, 0, 195),
    }
    img = Image.new("RGB", (16, 16), colors["K"])
    px = img.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            px[x, y] = colors.get(ch, colors["K"])
    img = img.resize((256, 256), Image.NEAREST)
    img.save(path)
    return img

def ensure_cover_image():
    """Ищет cover.png рядом со скриптом/в DATA_DIR, иначе генерирует встроенную."""
    candidates = [
        Path(__file__).with_name("cover.png"),
        Path.cwd() / "cover.png",
        COVER_FILE,
    ]
    for p in candidates:
        if p.exists() and p.stat().st_size > 0:
            return p
    if HAS_PIL:
        try:
            _generate_pixel_cover(COVER_FILE)
            return COVER_FILE
        except Exception:
            return None
    return None

COVER_PATH = ensure_cover_image()

def _smart_prepare_cover(img, size):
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
        return None

# ============================================================================
# НАСТРОЙКИ
# ============================================================================
DEFAULT_SETTINGS = {
    "theme": "Green Dark",
    "console_theme": "Dark",
    "console_font_size": 11,
    "java_path": "",
    "curseforge_api_key": "",
    "bedrock_path": "",
    "dungeons_path": "",
    "legends_path": "",
    "liquid_glass": False,
    "steam_api_key": "",
    "steam_browser_login": True,
}

def load_settings():
    return {**DEFAULT_SETTINGS, **load_json(CONFIG_FILE, {})}

def save_settings(s):
    save_json(CONFIG_FILE, s)

# ============================================================================
# АККАУНТЫ
# ============================================================================
class Account:
    FIELDS = ("type", "username", "uuid", "access_token", "refresh_token", "profile", "label")

    def __init__(self, data):
        self.type = data.get("type", "offline")
        self.username = data.get("username", "")
        self.uuid = data.get("uuid", "")
        self.access_token = data.get("access_token", "0")
        self.refresh_token = data.get("refresh_token", "")
        self.profile = data.get("profile", {})
        self.label = data.get("label", self.username)

    def to_dict(self):
        return {k: getattr(self, k) for k in self.FIELDS}

    @staticmethod
    def new_offline(name):
        uid = offline_uuid(name)
        return Account({"type": "offline", "username": name, "uuid": uid,
                        "profile": {"id": uid, "name": name},
                        "label": f"Локальный · {name}"})

class AccountManager:
    def __init__(self):
        d = load_json(ACCOUNTS_FILE, {})
        self.accounts = [Account(a) for a in d.get("accounts", [])]
        self.current_index = d.get("current", 0)
        if self.accounts and not (0 <= self.current_index < len(self.accounts)):
            self.current_index = 0

    def save(self):
        save_json(ACCOUNTS_FILE,
                  {"accounts": [a.to_dict() for a in self.accounts],
                   "current": self.current_index})

    def add(self, acc):
        self.accounts.append(acc)
        self.current_index = len(self.accounts) - 1
        self.save()

    def remove(self, i):
        if 0 <= i < len(self.accounts):
            self.accounts.pop(i)
            if self.current_index >= len(self.accounts):
                self.current_index = max(0, len(self.accounts) - 1)
            self.save()

    def current(self):
        if 0 <= self.current_index < len(self.accounts):
            return self.accounts[self.current_index]
        return None

    def set_current(self, i):
        if 0 <= i < len(self.accounts):
            self.current_index = i
            self.save()

class MicrosoftAuth:
    def __init__(self, acc):
        self.acc = acc

    def device_flow(self, on_status=None):
        r = requests.post(MS_DEVICE_URL, data={"client_id": CLIENT_ID, "scope": SCOPE}, timeout=30)
        r.raise_for_status()
        dc = r.json()
        if on_status:
            on_status(f"Откройте {dc['verification_uri']} · код: {dc['user_code']}")
        try:
            webbrowser.open(dc["verification_uri"])
        except Exception:
            pass
        start, interval, expires = time.time(), dc.get("interval", 5), dc.get("expires_in", 900)
        while time.time() - start < expires:
            r = requests.post(
                MS_TOKEN_URL,
                data={"client_id": CLIENT_ID,
                      "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                      "device_code": dc["device_code"]}, timeout=30)
            if r.status_code == 200:
                data = r.json()
                self.acc.access_token = data["access_token"]
                self.acc.refresh_token = data.get("refresh_token", "")
                self._xbox_chain(on_status)
                return
            err = r.json().get("error")
            if err == "authorization_pending":
                time.sleep(interval); continue
            if err == "slow_down":
                interval += 5; time.sleep(interval); continue
            raise Exception(f"Ошибка: {r.json()}")
        raise TimeoutError("Код истёк")

    def _xbox_chain(self, on_status=None):
        if on_status:
            on_status("Xbox Live...")
        r = requests.post("https://user.auth.xboxlive.com/user/authenticate",
                          json={"Properties": {"AuthMethod": "RPS",
                                               "SiteName": "user.auth.xboxlive.com",
                                               "RpsTicket": f"d={self.acc.access_token}"},
                                "RelyingParty": "http://auth.xboxlive.com",
                                "TokenType": "JWT"}, timeout=30)
        r.raise_for_status()
        xbl = r.json()
        uhs = xbl["DisplayClaims"]["xui"][0]["uhs"]
        r = requests.post("https://xsts.auth.xboxlive.com/xsts/authorize",
                          json={"Properties": {"SandboxId": "RETAIL",
                                               "UserTokens": [xbl["Token"]]},
                                "RelyingParty": "rp://api.minecraftservices.com/",
                                "TokenType": "JWT"}, timeout=30)
        if r.status_code == 401:
            raise Exception(f"XSTS: {r.json()}")
        r.raise_for_status()
        xsts = r.json()
        r = requests.post("https://api.minecraftservices.com/authentication/login_with_xbox",
                          json={"identityToken": f"XBL3.0 x={uhs};{xsts['Token']}"},
                          timeout=30)
        r.raise_for_status()
        mc_token = r.json()["access_token"]
        r = requests.get("https://api.minecraftservices.com/minecraft/profile",
                         headers={"Authorization": f"Bearer {mc_token}"}, timeout=30)
        if r.status_code == 404:
            raise Exception("Аккаунт не владеет Minecraft: Java Edition")
        r.raise_for_status()
        prof = r.json()
        self.acc.uuid = prof["id"]
        self.acc.username = prof["name"]
        self.acc.profile = {"id": prof["id"], "name": prof["name"]}
        self.acc.label = f"Microsoft · {prof['name']}"
        self.acc.access_token = mc_token
        self.acc.type = "microsoft"

class ElyByAuth:
    def __init__(self, acc):
        self.acc = acc
        self.client_token = "rd5_launcher_v5"

    def login(self, username, password, on_status=None):
        if on_status:
            on_status("Ely.by...")
        r = requests.post(ELY_AUTH_URL,
                          json={"username": username, "password": password,
                                "clientToken": self.client_token,
                                "requestUser": True}, timeout=30)
        if r.status_code != 200:
            raise Exception(f"Ely.by: {r.json().get('errorMessage', r.text)}")
        d = r.json()
        self.acc.access_token = d["accessToken"]
        self.acc.refresh_token = d.get("refreshToken", "")
        self.acc.uuid = d["selectedProfile"]["id"]
        self.acc.username = d["selectedProfile"]["name"]
        self.acc.profile = {"id": d["selectedProfile"]["id"],
                            "name": d["selectedProfile"]["name"]}
        self.acc.label = f"Ely.by · {self.acc.username}"
        self.acc.type = "ely"

# ============================================================================
# ЗАГРУЗЧИК
# ============================================================================
class Downloader:
    def __init__(self, game_dir):
        self.game_dir = Path(game_dir)
        self.versions_dir = self.game_dir / "versions"
        self.libraries_dir = self.game_dir / "libraries"
        self.assets_dir = self.game_dir / "assets"
        self.cache_file = self.game_dir / ".download_cache.json"
        self._cache = load_json(self.cache_file, {})
        self._manifest = None
        self.session = self._make_session()

    def _make_session(self):
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        s = requests.Session()
        s.headers.update({"User-Agent": "RD5Launcher/5.4",
                          "Accept-Encoding": "gzip, deflate"})
        retry = Retry(total=5, backoff_factor=0.5,
                      status_forcelist=(429, 500, 502, 503, 504),
                      allowed_methods=frozenset(["GET", "HEAD"]))
        adapter = HTTPAdapter(max_retries=retry, pool_connections=24, pool_maxsize=24)
        s.mount("https://", adapter)
        s.mount("http://", adapter)
        return s

    def get_manifest(self):
        if self._manifest is None:
            r = self.session.get(MANIFEST_URL, timeout=30)
            r.raise_for_status()
            self._manifest = r.json()
        return self._manifest

    def _save_cache(self):
        try: self.cache_file.write_text(json.dumps(self._cache), encoding="utf-8")
        except Exception: pass

    def _cached_ok(self, dest, sha1):
        p = Path(dest)
        if not p.exists(): return False
        if sha1 is None: return True
        return self._cache.get(str(dest)) == sha1

    def fetch_json(self, url):
        r = self.session.get(url, timeout=30); r.raise_for_status(); return r.json()

    def download(self, url, dest, sha1=None, retries=3):
        dest = Path(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if self._cached_ok(dest, sha1): return
        last = None
        for attempt in range(retries):
            try:
                r = self.session.get(url, timeout=90, stream=True)
                r.raise_for_status()
                tmp = dest.with_suffix(dest.suffix + ".part")
                h = hashlib.sha1()
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(65536):
                        if chunk: f.write(chunk); h.update(chunk)
                if sha1 and h.hexdigest() != sha1:
                    tmp.unlink(missing_ok=True)
                    last = Exception("sha1 mismatch")
                    time.sleep(0.5 * (attempt + 1)); continue
                tmp.replace(dest)
                if sha1: self._cache[str(dest)] = sha1
                return
            except Exception as e:
                last = e; time.sleep(0.5 * (attempt + 1))
        raise last or Exception(f"download failed: {url}")

    def download_many(self, tasks, log, workers=16):
        if not tasks: return
        pending = [t for t in tasks if not self._cached_ok(t[1], t[2])]
        if not pending:
            log(f"  ✓ {len(tasks)} файлов в кэше"); return
        total, done, errors = len(pending), 0, 0
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = {ex.submit(self.download, u, d, s): (u, d) for u, d, s in pending}
            for fut in as_completed(futs):
                done += 1
                try: fut.result()
                except Exception as e:
                    errors += 1
                    if errors <= 3: log(f"  ⚠ {str(e)[:100]}")
                if done % 50 == 0 or done == total:
                    log(f"  {done}/{total}")
        self._save_cache()
        if errors: log(f"  ⚠ Ошибок: {errors}/{total}")

_DOWNLOADER = Downloader(GAME_DIR)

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

# ============================================================================
# УСТАНОВКА ВЕРСИЙ
# ============================================================================
def ensure_vanilla(mc_version, log):
    vdir = GAME_DIR / "versions" / mc_version
    vjson = vdir / f"{mc_version}.json"
    vjar = vdir / f"{mc_version}.jar"
    if vjson.exists() and vjar.exists() and vjar.stat().st_size > 1000:
        return True
    log(f"📦 Скачивание vanilla {mc_version}...")
    manifest = _DOWNLOADER.get_manifest()
    vinfo = next((v for v in manifest["versions"] if v["id"] == mc_version), None)
    if not vinfo:
        raise Exception(f"Версия {mc_version} не найдена у Mojang")
    r = _DOWNLOADER.session.get(vinfo["url"], timeout=30)
    r.raise_for_status()
    _DOWNLOADER.install_version(r.json(), log)
    return True

def _install_modloader(mc_version, loader, log):
    meta = FABRIC_META if loader == "fabric" else QUILT_META
    ensure_vanilla(mc_version, log)
    r = _DOWNLOADER.session.get(f"{meta}/versions/loader/{mc_version}", timeout=30)
    r.raise_for_status()
    loaders = r.json()
    if not loaders:
        raise Exception(f"{loader} не поддерживает {mc_version}")
    lv = loaders[0]["loader"]["version"]
    log(f"📦 {loader.title()} {lv}...")
    r = _DOWNLOADER.session.get(
        f"{meta}/versions/loader/{mc_version}/{lv}/profile/json", timeout=30)
    r.raise_for_status()
    profile = r.json()
    vid = profile["id"]
    vdir = GAME_DIR / "versions" / vid
    vdir.mkdir(parents=True, exist_ok=True)
    (vdir / f"{vid}.json").write_text(json.dumps(profile, indent=2), encoding="utf-8")
    default_base = ("https://maven.fabricmc.net/" if loader == "fabric"
                    else "https://maven.quiltmc.org/repository/release/")
    tasks = []
    for lib in profile.get("libraries", []):
        name = lib.get("name", "")
        parts = name.split(":")
        if len(parts) < 3: continue
        group, artifact, ver = parts[0], parts[1], parts[2]
        base = lib.get("url", default_base)
        if not base.endswith("/"): base += "/"
        path = f"{group.replace('.', '/')}/{artifact}/{ver}/{artifact}-{ver}.jar"
        tasks.append((base + path, str(GAME_DIR / "libraries" / path), None))
    if tasks:
        log(f"📦 Библиотеки {loader} ({len(tasks)})...")
        _DOWNLOADER.download_many(tasks, log)
    return vid

def install_fabric(mc_version, log): return _install_modloader(mc_version, "fabric", log)
def install_quilt(mc_version, log): return _install_modloader(mc_version, "quilt", log)

def install_forge(mc_version, log):
    for v in (GAME_DIR / "versions").iterdir():
        if "forge" in v.name.lower() and "neoforge" not in v.name.lower():
            if mc_version in v.name and (v / f"{v.name}.json").exists():
                log(f"✅ Forge уже есть: {v.name}"); return v.name
    log(f"📦 Поиск Forge для MC {mc_version}...")
    r = _DOWNLOADER.session.get(FORGE_PROMOS, timeout=30); r.raise_for_status()
    promos = r.json().get("promos", {})
    forge_ver = promos.get(f"{mc_version}-recommended") or promos.get(f"{mc_version}-latest")
    if not forge_ver: raise Exception(f"Forge не поддерживает MC {mc_version}")
    log(f"📦 Forge {forge_ver}")
    ensure_vanilla(mc_version, log)
    url = f"{FORGE_MAVEN}/{mc_version}-{forge_ver}/forge-{mc_version}-{forge_ver}-installer.jar"
    inst = GAME_DIR / "forge-installer.jar"
    r = _DOWNLOADER.session.get(url, timeout=300, stream=True); r.raise_for_status()
    with open(inst, "wb") as f:
        for chunk in r.iter_content(65536): f.write(chunk)
    lp = GAME_DIR / "launcher_profiles.json"
    if not lp.exists():
        lp.write_text('{"profiles":{},"selectedProfile":"","clientToken":""}', encoding="utf-8")
    java = find_java()
    log("📦 Установка (1-3 мин)...")
    try:
        subprocess.run([java, "-jar", str(inst), "--installClient", str(GAME_DIR)],
                       capture_output=True, text=True, timeout=900, cwd=str(GAME_DIR))
    finally:
        inst.unlink(missing_ok=True)
    expected = f"{mc_version}-forge-{forge_ver}"
    if (GAME_DIR / "versions" / expected / f"{expected}.json").exists(): return expected
    for v in (GAME_DIR / "versions").iterdir():
        if "forge" in v.name.lower() and "neoforge" not in v.name.lower():
            if (v / f"{v.name}.json").exists(): return v.name
    raise Exception("Forge installer не создал версию. Проверьте Java 17+/21+.")

def install_neoforge(mc_version, log):
    for v in (GAME_DIR / "versions").iterdir():
        if "neoforge" in v.name.lower() and (v / f"{v.name}.json").exists():
            try:
                data = json.loads((v / f"{v.name}.json").read_text(encoding="utf-8"))
                if data.get("inheritsFrom") == mc_version or mc_version in data.get("id", ""):
                    log(f"✅ NeoForge уже есть: {v.name}"); return v.name
            except Exception: pass
    log(f"📦 Поиск NeoForge для MC {mc_version}...")
    parts = mc_version.split(".")
    if len(parts) < 2: raise Exception(f"NeoForge: неподдерживаемая MC {mc_version}")
    minor = parts[1]; patch = parts[2] if len(parts) > 2 else "0"
    prefix = f"{minor}.{patch}."
    r = _DOWNLOADER.session.get(NEOFORGE_MAVEN_META, timeout=30); r.raise_for_status()
    versions = re.findall(r"<version>([^<]+)</version>", r.text)
    matching = [v for v in versions if v.startswith(prefix)]
    if not matching:
        raise Exception(f"NeoForge не найден для MC {mc_version}. Попробуйте Forge.")
    nf_ver = matching[-1]
    log(f"📦 NeoForge {nf_ver}")
    ensure_vanilla(mc_version, log)
    url = f"{NEOFORGE_MAVEN}/{nf_ver}/neoforge-{nf_ver}-installer.jar"
    inst = GAME_DIR / "neoforge-installer.jar"
    r = _DOWNLOADER.session.get(url, timeout=300, stream=True); r.raise_for_status()
    with open(inst, "wb") as f:
        for chunk in r.iter_content(65536): f.write(chunk)
    lp = GAME_DIR / "launcher_profiles.json"
    if not lp.exists():
        lp.write_text('{"profiles":{},"selectedProfile":"","clientToken":""}', encoding="utf-8")
    java = find_java()
    log("📦 Установка (1-3 мин)...")
    try:
        subprocess.run([java, "-jar", str(inst), "--installClient", str(GAME_DIR)],
                       capture_output=True, text=True, timeout=900, cwd=str(GAME_DIR))
    finally:
        inst.unlink(missing_ok=True)
    expected = f"neoforge-{nf_ver}"
    if (GAME_DIR / "versions" / expected / f"{expected}.json").exists(): return expected
    for v in (GAME_DIR / "versions").iterdir():
        if "neoforge" in v.name.lower() and (v / f"{v.name}.json").exists(): return v.name
    raise Exception("NeoForge installer не создал версию. Проверьте Java 21+.")

def install_loader(mc_version, loader_type, log):
    if loader_type == "fabric": return install_fabric(mc_version, log)
    if loader_type == "quilt": return install_quilt(mc_version, log)
    if loader_type == "forge": return install_forge(mc_version, log)
    if loader_type == "neoforge": return install_neoforge(mc_version, log)
    raise Exception(f"Неизвестный загрузчик: {loader_type}")

def load_version(vid):
    vfile = GAME_DIR / "versions" / vid / f"{vid}.json"
    if not vfile.exists():
        raise Exception(f"Версия {vid} не найдена")
    data = json.loads(vfile.read_text(encoding="utf-8"))
    parent_id = data.get("inheritsFrom")
    if parent_id:
        parent = load_version(parent_id)
        merged = dict(parent)
        merged["id"] = data["id"]
        merged["mainClass"] = data.get("mainClass", parent["mainClass"])
        merged["libraries"] = dedupe_libraries(
            parent.get("libraries", []) + data.get("libraries", []))
        if "arguments" in data:
            args = dict(parent.get("arguments", {}))
            args["jvm"] = args.get("jvm", []) + data["arguments"].get("jvm", [])
            args["game"] = args.get("game", []) + data["arguments"].get("game", [])
            merged["arguments"] = args
        return merged
    data["libraries"] = dedupe_libraries(data.get("libraries", []))
    return data

def get_client_jar(vid):
    jar = GAME_DIR / "versions" / vid / f"{vid}.jar"
    if jar.exists(): return jar
    vfile = GAME_DIR / "versions" / vid / f"{vid}.json"
    if vfile.exists():
        data = json.loads(vfile.read_text(encoding="utf-8"))
        if data.get("inheritsFrom"): return get_client_jar(data["inheritsFrom"])
    raise Exception(f"Jar для {vid} не найден")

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

def build_launch_cmd(vi, acc, game_dir, java_path, skin_file=None, memory_mb=2048):
    vid = vi["id"]
    natives = GAME_DIR / "versions" / vid / "natives"
    natives.mkdir(parents=True, exist_ok=True)
    libs_dir = GAME_DIR / "libraries"
    assets_dir = GAME_DIR / "assets"
    client_jar = get_client_jar(vid)
    cur = "windows" if sys.platform.startswith("win") else (
          "osx" if sys.platform == "darwin" else "linux")
    for lib in vi["libraries"]:
        if not rules_allow(lib.get("rules")): continue
        cls = lib.get("downloads", {}).get("classifiers") or {}
        for k, art in cls.items():
            if "natives" in k and cur in k:
                zp = libs_dir / art["path"]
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
            jp = libs_dir / art["path"]
            if jp.exists(): cp.append(str(jp))
            continue
        name = lib.get("name", "")
        parts = name.split(":")
        if len(parts) >= 3:
            group, artifact, ver = parts[0], parts[1], parts[2]
            base = lib.get("url", "https://maven.fabricmc.net/")
            if not base.endswith("/"): base += "/"
            path = f"{group.replace('.', '/')}/{artifact}/{ver}/{artifact}-{ver}.jar"
            jp = libs_dir / path
            if jp.exists(): cp.append(str(jp))
    classpath = os.pathsep.join(dedupe_paths(cp))

    p = acc.profile or {"id": acc.uuid, "name": acc.username}
    vars_ = {
        "auth_player_name": p.get("name", acc.username),
        "profile_name": acc.username,
        "version_name": vid,
        "game_directory": str(game_dir),
        "assets_root": str(assets_dir),
        "assets_index_name": vi.get("assets", vi.get("assetIndex", {}).get("id", "legacy")),
        "auth_uuid": p.get("id", acc.uuid).replace("-", ""),
        "auth_access_token": acc.access_token or "0",
        "auth_session": f"token:{acc.access_token or '0'}:"
                        f"{p.get('id', acc.uuid).replace('-', '')}",
        "clientid": CLIENT_ID if acc.type == "microsoft" else "0",
        "auth_xuid": "0",
        "user_type": "msa" if acc.type == "microsoft" else "legacy",
        "version_type": vi.get("type", "release"),
        "natives_directory": str(natives),
        "launcher_name": "rd5_launcher",
        "launcher_version": "5.4.0",
        "classpath": classpath,
        "classpath_separator": os.pathsep,
        "library_directory": str(libs_dir),
        "user_properties": "{}",
    }

    def subst(s):
        for k, v in vars_.items(): s = s.replace(f"${{{k}}}", str(v))
        return s

    jvm = _process_args(vi.get("arguments", {}).get("jvm", []), subst)
    game = _process_args(vi.get("arguments", {}).get("game", []), subst)
    if not jvm:
        jvm = [f"-Djava.library.path={natives}", "-cp", classpath]
    if skin_file and Path(skin_file).exists():
        jvm.insert(0, f"-Dofflineskininjector.skin={skin_file}")

    try: memory_mb = max(512, int(memory_mb))
    except Exception: memory_mb = 2048
    mem_args = [f"-Xmx{memory_mb}M", f"-Xms{max(memory_mb // 2, 512)}M"]
    return [str(java_path)] + mem_args + jvm + [vi["mainClass"]] + game

# ============================================================================
# MODRINTH / CURSEFORGE
# ============================================================================
class Modrinth:
    BASE = MODRINTH_BASE

    def search(self, q="", mc_version=None, loader=None, ptype="mod",
               sort="relevance", limit=20):
        facets = []
        if mc_version: facets.append([f"versions:{mc_version}"])
        if loader:     facets.append([f"categories:{loader}"])
        if ptype:      facets.append([f"project_type:{ptype}"])
        params = {"query": q, "limit": limit, "index": sort}
        if facets: params["facets"] = json.dumps(facets)
        r = _DOWNLOADER.session.get(f"{self.BASE}/search", params=params, timeout=30)
        r.raise_for_status()
        return r.json().get("hits", [])

    def get_versions(self, pid, mc_version=None, loader=None):
        params = {}
        if mc_version: params["game_versions"] = json.dumps([mc_version])
        if loader:     params["loaders"] = json.dumps([loader])
        r = _DOWNLOADER.session.get(f"{self.BASE}/project/{pid}/version",
                                    params=params, timeout=30)
        r.raise_for_status()
        return r.json()

class CurseForge:
    BASE = CURSEFORGE_BASE
    CLASS_IDS = {"mod": 6, "resourcepack": 12, "modpack": 4471, "world": 17}
    LOADER_TYPES = {"forge": 1, "fabric": 4, "quilt": 5, "neoforge": 6}

    def __init__(self, api_key):
        self.api_key = (api_key or "").strip()
        self.headers = {"x-api-key": self.api_key, "Accept": "application/json"}

    def _check(self):
        if not self.api_key:
            raise Exception("CurseForge API Key не задан (Настройки → CurseForge)")

    def search(self, q="", mc_version=None, loader=None, ptype="mod", limit=20):
        self._check()
        params = {"gameId": CURSEFORGE_GAME_ID,
                  "classId": self.CLASS_IDS.get(ptype, 6),
                  "searchFilter": q or "",
                  "sortField": 6, "sortOrder": "desc", "pageSize": limit}
        if mc_version: params["gameVersion"] = mc_version
        if loader and ptype == "mod" and loader in self.LOADER_TYPES:
            params["modLoaderType"] = self.LOADER_TYPES[loader]
        r = _DOWNLOADER.session.get(f"{self.BASE}/mods/search", params=params,
                                    headers=self.headers, timeout=30)
        if r.status_code in (401, 403):
            raise Exception("CurseForge: ключ недействителен")
        r.raise_for_status()
        return r.json().get("data", [])

    def get_files(self, mod_id, mc_version=None, loader=None):
        self._check()
        params = {"pageSize": 15}
        if mc_version: params["gameVersion"] = mc_version
        if loader and loader in self.LOADER_TYPES:
            params["modLoaderType"] = self.LOADER_TYPES[loader]
        r = _DOWNLOADER.session.get(f"{self.BASE}/mods/{mod_id}/files",
                                    params=params, headers=self.headers, timeout=30)
        r.raise_for_status()
        return r.json().get("data", [])

# ============================================================================
# СБОРКИ
# ============================================================================
def get_modpack_dir(name):
    return MODPACKS_DIR / sanitize_name(name)

def get_modpack_game_dir(mp):
    d = get_modpack_dir(mp["name"]) / "game"
    d.mkdir(parents=True, exist_ok=True)
    return d

def load_modpacks():
    return load_json(MODPACKS_DIR / "modpacks.json", {"modpacks": []}).get("modpacks", [])

def save_modpacks(mps):
    save_json(MODPACKS_DIR / "modpacks.json", {"modpacks": mps})

def get_modpack_memory(mp):
    try:
        return max(512, int(mp.get("memory_mb", 2048)))
    except Exception:
        return 2048

# ============================================================================
# СЕРВЕРЫ
# ============================================================================
def load_servers():
    return load_json(SERVERS_DIR / "servers.json", {"servers": []}).get("servers", [])

def save_servers(s):
    save_json(SERVERS_DIR / "servers.json", {"servers": s})

def download_vanilla_server(mc_version, dest_jar, log):
    log(f"📦 Vanilla {mc_version}...")
    manifest = _DOWNLOADER.get_manifest()
    vinfo = next((v for v in manifest["versions"] if v["id"] == mc_version), None)
    if not vinfo: raise Exception(f"Версия {mc_version} не найдена")
    r = _DOWNLOADER.session.get(vinfo["url"], timeout=30); r.raise_for_status()
    srv = r.json().get("downloads", {}).get("server")
    if not srv: raise Exception("Нет server.jar")
    r = _DOWNLOADER.session.get(srv["url"], timeout=180, stream=True); r.raise_for_status()
    with open(dest_jar, "wb") as f:
        for chunk in r.iter_content(65536): f.write(chunk)
    log(f"✅ server.jar ({srv['size'] // 1024 // 1024} MB)")

def download_paper_server(mc_version, dest_jar, log):
    log(f"📦 Paper {mc_version}...")
    r = _DOWNLOADER.session.get(f"{PAPER_API}/projects/paper/versions/{mc_version}", timeout=15)
    if r.status_code != 200: raise Exception(f"Paper {mc_version} не поддерживается")
    r = _DOWNLOADER.session.get(
        f"{PAPER_API}/projects/paper/versions/{mc_version}/builds", timeout=15)
    r.raise_for_status()
    builds = r.json().get("builds", [])
    if not builds: raise Exception("Нет билдов Paper")
    last = builds[-1]
    fname = last["downloads"]["application"]["name"]
    url = (f"{PAPER_API}/projects/paper/versions/{mc_version}/builds/{last['build']}"
           f"/downloads/{fname}")
    r = _DOWNLOADER.session.get(url, timeout=180, stream=True); r.raise_for_status()
    with open(dest_jar, "wb") as f:
        for chunk in r.iter_content(65536): f.write(chunk)
    log("✅ Paper скачан")

def create_server(name, stype, mc_version, port, memory_mb, online_mode, log):
    sdir = SERVERS_DIR / sanitize_name(name)
    sdir.mkdir(parents=True, exist_ok=True)
    jar = sdir / "server.jar"
    if stype == "vanilla": download_vanilla_server(mc_version, jar, log)
    elif stype == "paper": download_paper_server(mc_version, jar, log)
    else: raise Exception(f"Ядро {stype} не поддерживается")
    (sdir / "eula.txt").write_text("eula=true\n", encoding="utf-8")
    (sdir / "server.properties").write_text(
        f"online-mode={'true' if online_mode else 'false'}\n"
        f"server-port={port}\nserver-ip=\nmax-players=20\n"
        f"motd=RD5 Launcher Server\nenable-command-block=true\n"
        f"spawn-protection=0\nwhite-list=false\ndifficulty=easy\n"
        f"gamemode=survival\nlevel-name=world\n", encoding="utf-8")
    srv = {"name": name, "type": stype, "mc_version": mc_version, "port": port,
           "memory_mb": memory_mb, "online_mode": online_mode, "path": str(sdir)}
    servers = [s for s in load_servers() if s["name"] != name] + [srv]
    save_servers(servers)
    log(f"✅ Сервер «{name}» · порт {port} · {stype} · MC {mc_version}")
    return srv

class ServerProcess:
    def __init__(self, srv, log_cb):
        self.srv = srv
        self.proc = None
        self.log_callback = log_cb
        self.running = False

    def start(self):
        if self.running: return
        sdir = Path(self.srv["path"])
        jar = sdir / "server.jar"
        if not jar.exists():
            self.log_callback("❌ server.jar не найден"); return
        try: java = find_java()
        except Exception as e:
            self.log_callback(f"❌ {e}"); return
        mem = self.srv.get("memory_mb", 2048)
        try:
            self.proc = subprocess.Popen(
                [java, f"-Xmx{mem}M", f"-Xms{max(mem // 2, 512)}M",
                 "-jar", str(jar), "nogui"],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True, bufsize=1,
                cwd=str(sdir), encoding="utf-8", errors="ignore")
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
            try:
                self.proc.stdin.write(cmd + "\n"); self.proc.stdin.flush()
                self.log_callback(f"> {cmd}")
            except Exception as e: self.log_callback(f"Ошибка: {e}")

    def stop(self):
        if self.running: self.send("stop")

    def force_kill(self):
        if self.proc and self.proc.poll() is None:
            try: self.proc.kill()
            except Exception: pass
        self.running = False

# ============================================================================
# СКИНЫ
# ============================================================================
def skin_path_for_account(acc):
    return SKINS_DIR / f"{acc.uuid}.png"

def upload_skin_microsoft(access_token, skin_file, variant="classic"):
    headers = {"Authorization": f"Bearer {access_token}"}
    with open(skin_file, "rb") as f:
        files = {"file": (os.path.basename(skin_file), f, "image/png")}
        r = requests.post(SKIN_UPLOAD_URL, headers=headers, files=files,
                          data={"variant": variant}, timeout=60)
    r.raise_for_status()

def reset_skin_microsoft(access_token):
    r = requests.delete(SKIN_UPLOAD_URL,
                        headers={"Authorization": f"Bearer {access_token}"}, timeout=30)
    r.raise_for_status()

def save_offline_skin(acc, source_file):
    dest = skin_path_for_account(acc)
    shutil.copyfile(source_file, dest)
    return dest

# ============================================================================
# ПОИСК УСТАНОВЛЕННЫХ ИГР
# ============================================================================
def find_bedrock():
    if not sys.platform.startswith("win"): return None
    for p in [Path(os.environ.get("LOCALAPPDATA", "")) / "Packages" /
              "Microsoft.MinecraftUWP_8wekyb3d8bbwe" / "LocalState" / "games" /
              "com.mojang" / "minecraftpe" / "Minecraft.Windows.exe",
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

def _ensure_tool(repo_url, tool_name, log):
    tool_dir = TOOLS_DIR / tool_name
    if not tool_dir.exists():
        log(f"📦 Скачивание {tool_name}...")
        try:
            r = subprocess.run(["git", "clone", "--depth", "1", repo_url, str(tool_dir)],
                               capture_output=True, text=True, timeout=180)
            if r.returncode != 0:
                log(f"❌ git: {(r.stderr or '')[:200]}"); return None
        except Exception as e:
            log(f"❌ {e}"); return None
    req = tool_dir / "requirements.txt"
    if req.exists():
        try: subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(req)],
                            capture_output=True, timeout=300)
        except Exception: pass
    return tool_dir

def _find_main_script(tool_dir):
    for name in ["main.py", "cli.py", "app.py", "__main__.py", "run.py"]:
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
    if not p.exists():
        log(f"❌ Файл: {file_path}"); return False
    log(f"📦 Установка {p.name}...")
    try:
        r = subprocess.run(
            ["powershell", "-Command", f"Add-AppxPackage -Path '{p}'"],
            capture_output=True, text=True, timeout=900)
        if r.returncode == 0:
            log(f"✅ {p.name}"); return True
        log(f"❌ {(r.stderr or r.stdout or '')[:400]}"); return False
    except Exception as e:
        log(f"❌ {e}"); return False

def install_bedrock(version_id, log):
    log(f"════ Bedrock {version_id} ════")
    if find_bedrock():
        log("✅ Уже установлен"); return True
    tool_dir = _ensure_tool(BEDROCK_TOOL_REPO, "bedrock_downloader", log)
    if not tool_dir:
        _open_store_rg(STORE_IDS["bedrock"], "Bedrock", log); return False
    script = _find_main_script(tool_dir)
    if not script:
        _open_store_rg(STORE_IDS["bedrock"], "Bedrock", log); return False
    for cmd in [[sys.executable, str(script), "--version", version_id, "--download"],
                [sys.executable, str(script), "--download", version_id],
                [sys.executable, str(script), version_id]]:
        try:
            log(f"→ {' '.join(cmd[2:])}")
            subprocess.run(cmd, capture_output=True, text=True,
                           timeout=2400, cwd=str(tool_dir))
        except Exception as e: log(f"⚠ {e}")
        if find_bedrock():
            log("✅ Готово"); return True
    log("❌ Автоустановка не удалась")
    _open_store_rg(STORE_IDS["bedrock"], "Bedrock", log)
    return False

def install_dungeons(version_id, log):
    log(f"════ Dungeons {version_id} ════")
    if find_dungeons():
        log("✅ Уже установлены"); return True
    tool_dir = _ensure_tool(DUNGEONS_TOOL_REPO, "dungeons_launcher", log)
    if not tool_dir:
        _open_store_rg(STORE_IDS["dungeons"], "Dungeons", log); return False
    script = _find_main_script(tool_dir)
    if not script:
        _open_store_rg(STORE_IDS["dungeons"], "Dungeons", log); return False
    try:
        subprocess.Popen([sys.executable, str(script)], cwd=str(tool_dir))
        log("📦 Лаунчер Dungeons запущен."); return True
    except Exception as e:
        log(f"❌ {e}"); return False

def install_legends(log):
    log("════ Legends ════")
    if find_legends():
        log("✅ Уже установлены"); return True
    try:
        ps_cmd = (f"Start-Process powershell -Verb RunAs -ArgumentList "
                  f"'-NoProfile','-Command','irm {LEGENDS_SCRIPT_URL} | iex'")
        subprocess.Popen(["powershell", "-Command", ps_cmd])
        log("📦 Скрипт запущен. Подтвердите UAC."); return True
    except Exception as e:
        log(f"❌ {e}"); return False

# ============================================================================
# STEAM
# ============================================================================
STEAM_SKIP_APPIDS = {"228980", "1070560", "1391110", "1628350", "250820", "480",
                     "2180100", "961940", "1161040", "1245040", "1493710", "1580130",
                     "1826330", "2230260", "2519830"}
STEAM_SKIP_NAMES = ["steamworks common redistributables", "steam linux runtime",
                    "steamvr", "proton ", "proton experimental", "steam os", "steam play"]

def find_steam_path():
    for p in [Path("C:/Program Files (x86)/Steam"), Path("C:/Program Files/Steam"),
              Path(os.path.expanduser("~/.steam/steam")),
              Path(os.path.expanduser("~/Library/Application Support/Steam"))]:
        if (p / "steamapps").exists(): return p
    if sys.platform.startswith("win"):
        try:
            import winreg
            k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam")
            v, _ = winreg.QueryValueEx(k, "SteamPath")
            return Path(v)
        except Exception: pass
    return None

def _resolve_library(path_str):
    p = Path(path_str.replace("\\\\", "\\"))
    if (p / "steamapps").exists(): return p / "steamapps"
    if p.name == "steamapps" and p.exists(): return p
    return None

def get_steam_library_folders(steam_path=None):
    steam_path = steam_path or find_steam_path()
    if not steam_path: return []
    folders = []
    main = steam_path / "steamapps"
    if main.exists(): folders.append(main)
    for cand in (steam_path / "steamapps" / "libraryfolders.vdf",
                 steam_path / "config" / "libraryfolders.vdf"):
        if cand.exists():
            try:
                text = cand.read_text(encoding="utf-8", errors="ignore")
                for m in re.finditer(r'"path"\s+"([^"]+)"', text):
                    lib = _resolve_library(m.group(1))
                    if lib and lib not in folders: folders.append(lib)
            except Exception: pass
            break
    return folders

def get_steam_games():
    games, seen = [], set()
    for lib in get_steam_library_folders():
        if not lib.exists(): continue
        for acf in lib.glob("appmanifest_*.acf"):
            try:
                text = acf.read_text(encoding="utf-8", errors="ignore")
                nm = re.search(r'"name"\s+"([^"]+)"', text)
                ai = re.search(r'"appid"\s+"(\d+)"', text)
                if not nm or not ai: continue
                appid, name = ai.group(1), nm.group(1)
                if appid in seen or appid in STEAM_SKIP_APPIDS: continue
                if any(skip in name.lower() for skip in STEAM_SKIP_NAMES): continue
                seen.add(appid)
                games.append({"appid": appid, "name": name})
            except Exception: pass
    return sorted(games, key=lambda x: x["name"].lower())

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
        if not HAS_STEAM: return
        self.client = SteamClient()

        @self.client.on("SteamGuard")
        def _on_sg(domain, callback, last_code=None):
            self._steamguard_event.clear(); self._steamguard_code = None
            self.on_event("steamguard_needed", domain)
            self._steamguard_event.wait(timeout=300)
            code = self._steamguard_code; self._steamguard_code = None
            return code

        @self.client.on("logged_on")
        def _on_lo():
            self.logged_in = True
            self.steam_id = self.client.steam_id
            self.on_event("login", {"steam_id": str(self.steam_id)})
            self._load_friends()
            self.load_games()

        @self.client.on("chat_message")
        def _on_cm(user, message):
            try:
                self.on_event("chat_message", {
                    "from": str(user.steam_id),
                    "name": user.name or str(user.steam_id),
                    "message": message})
            except Exception: pass

        @self.client.on("friend_list")
        def _on_fl(): self._load_friends()

    def login(self, username, password, api_key=None):
        if not HAS_STEAM or not self.client:
            self.on_event("error", "Библиотека steam не установлена.\nУстановите: pip install steam[client]")
            return
        self._api_key = api_key
        def worker():
            try:
                result = self.client.login(username, password)
                if result != EResult.OK:
                    self.on_event("error", f"Ошибка входа: {result}"); return
                self._running = True
                while self._running:
                    while not self._cmd_queue.empty():
                        cmd = self._cmd_queue.get()
                        if cmd[0] == "send":
                            _, sid, text = cmd
                            try:
                                user = self.client.get_user(SteamID(str(sid)))
                                if user: user.send_message(text)
                            except Exception as e: self.on_event("error", f"Отправка: {e}")
                        elif cmd[0] == "logout":
                            try: self.client.logout()
                            except Exception: pass
                            self._running = False
                    if not self._running: break
                    if not self.client.sleep(0.1): break
            except Exception as e: self.on_event("error", str(e))
            finally:
                self.logged_in = False; self.steam_id = None
                self.on_event("login", None)
        self._thread = threading.Thread(target=worker, daemon=True)
        self._thread.start()

    def provide_steamguard_code(self, code):
        self._steamguard_code = code; self._steamguard_event.set()

    def _load_friends(self):
        try:
            friends_data = []
            for sid, rel in list(self.client.friends.items()):
                if rel == 3:
                    try:
                        user = self.client.get_user(sid)
                        friends_data.append({"steam_id": str(sid),
                                             "name": user.name or str(sid),
                                             "state": getattr(user, "state", 0)})
                    except Exception:
                        friends_data.append({"steam_id": str(sid),
                                             "name": str(sid), "state": 0})
            self.friends = {f["steam_id"]: f for f in friends_data}
            self.on_event("friends", friends_data)
        except Exception as e: self.on_event("error", f"Друзья: {e}")

    def _get_local_games(self):
        try:
            local = get_steam_games()
            return [{"appid": int(g["appid"]), "name": g["name"], "playtime": 0,
                     "cover": f"https://cdn.cloudflare.steamstatic.com/steam/apps/{g['appid']}/header.jpg",
                     "local": True} for g in local]
        except Exception: return []

    def load_games(self):
        if not self._api_key or not self.steam_id:
            self.on_event("games", self._get_local_games()); return
        steam_id, api_key = self.steam_id, self._api_key
        def worker():
            try:
                api = WebAPI(key=api_key)
                result = api.IPlayerService.GetOwnedGames(
                    steamid=str(steam_id), include_appinfo=True,
                    include_played_free_games=True)
                games = result.get("response", {}).get("games", [])
                enriched = []
                for g in games:
                    appid = g["appid"]
                    enriched.append({
                        "appid": appid,
                        "name": g.get("name", f"App {appid}"),
                        "playtime": g.get("playtime_forever", 0),
                        "cover": f"https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/header.jpg",
                        "local": False})
                self.on_event("games", enriched)
            except Exception as e:
                self.on_event("error", f"Игры: {e}")
                self.on_event("games", self._get_local_games())
        threading.Thread(target=worker, daemon=True).start()

    def send_message(self, steam_id, text):
        self._cmd_queue.put(("send", steam_id, text))

    def logout(self):
        self._cmd_queue.put(("logout",))

# ============================================================================
# РЕДАКТОР СКИНОВ
# ============================================================================
class SkinEditor(ctk.CTkToplevel):
    PALETTE = ["#000000", "#ffffff", "#7f7f7f", "#c0c0c0", "#ff0000", "#00ff00",
               "#0000ff", "#ffff00", "#ff00ff", "#00ffff", "#800000", "#008000",
               "#000080", "#808000", "#800080", "#008080"]
    SCALE = 8

    def __init__(self, parent, on_save=None):
        super().__init__(parent)
        self.title("🎨 Редактор скинов")
        self.geometry("820x700")
        self.configure(fg_color=BG)
        self.on_save = on_save
        self.pixels = [[(0, 0, 0, 0) for _ in range(64)] for _ in range(64)]
        self.current_color = ACCENT
        self.tool = "brush"
        self._build_ui()
        self._draw_grid()

    def _build_ui(self):
        top = ctk.CTkFrame(self, fg_color=PANEL)
        top.pack(fill="x", padx=10, pady=10)
        ctk.CTkLabel(top, text="Инструмент:", font=("Segoe UI", 11),
                     text_color=TEXT_DIM).pack(side="left", padx=(10, 4))
        self.tool_var = ctk.StringVar(value="brush")
        ctk.CTkSegmentedButton(top, values=["brush", "eraser"],
                               variable=self.tool_var,
                               command=lambda v: setattr(self, "tool", v),
                               selected_color=ACCENT).pack(side="left", padx=4)
        ctk.CTkButton(top, text="🗑 Очистить", command=self._clear,
                      fg_color=CARD, hover_color=CARD_HOVER,
                      width=120).pack(side="left", padx=4)
        ctk.CTkButton(top, text="📂 Загрузить PNG", command=self._load_png,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      width=180).pack(side="left", padx=4)
        ctk.CTkButton(top, text="💾 Сохранить PNG", command=self._save,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      width=180).pack(side="right", padx=4)
        pal_frame = ctk.CTkFrame(self, fg_color=PANEL)
        pal_frame.pack(fill="x", padx=10, pady=(0, 8))
        ctk.CTkLabel(pal_frame, text="Цвет:", font=("Segoe UI", 11),
                     text_color=TEXT_DIM).pack(side="left", padx=10)
        for color in self.PALETTE:
            ctk.CTkButton(pal_frame, text="", width=32, height=32,
                          fg_color=color, hover_color=color,
                          command=lambda c=color: self._set_color(c)).pack(side="left", padx=2, pady=6)
        ctk.CTkButton(pal_frame, text="🎨 Свой цвет", width=120, height=32,
                      fg_color=CARD, hover_color=CARD_HOVER,
                      command=self._pick_custom_color).pack(side="left", padx=(10, 4))
        self.color_preview = ctk.CTkLabel(pal_frame, text="", width=60, height=32,
                                          fg_color=self.current_color, corner_radius=6)
        self.color_preview.pack(side="left", padx=4)
        canvas_frame = ctk.CTkFrame(self, fg_color=BG)
        canvas_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.canvas = tk.Canvas(canvas_frame, width=512, height=512,
                                bg="#2a2a3a", highlightthickness=0)
        self.canvas.pack(pady=10)
        self.canvas.bind("<B1-Motion>", self._paint)
        self.canvas.bind("<Button-1>", self._paint)

    def _set_color(self, c):
        self.current_color = c
        self.color_preview.configure(fg_color=c)

    def _pick_custom_color(self):
        from tkinter import colorchooser
        c = colorchooser.askcolor(initialcolor=self.current_color, parent=self)
        if c and c[1]: self._set_color(c[1])

    def _hex_to_rgba(self, hex_color):
        hex_color = hex_color.lstrip("#")
        return (int(hex_color[0:2], 16), int(hex_color[2:4], 16),
                int(hex_color[4:6], 16), 255)

    def _draw_grid(self):
        self.canvas.delete("all")
        s = self.SCALE
        for i in range(65):
            self.canvas.create_line(i * s, 0, i * s, 64 * s, fill="#3a3a4a")
            self.canvas.create_line(0, i * s, 64 * s, i * s, fill="#3a3a4a")
        for y in range(64):
            for x in range(64):
                r, g, b, a = self.pixels[y][x]
                if a > 0:
                    self.canvas.create_rectangle(
                        x * s, y * s, (x + 1) * s, (y + 1) * s,
                        fill=f"#{r:02x}{g:02x}{b:02x}", outline="")

    def _paint(self, event):
        x = event.x // self.SCALE; y = event.y // self.SCALE
        if 0 <= x < 64 and 0 <= y < 64:
            if self.tool == "eraser": self.pixels[y][x] = (0, 0, 0, 0)
            else: self.pixels[y][x] = self._hex_to_rgba(self.current_color)
            self._draw_grid()

    def _clear(self):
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
            messagebox.showerror("Скин", str(e))

    def _save(self):
        if not HAS_PIL:
            messagebox.showerror("Скин", "Pillow не установлен"); return
        path = filedialog.asksaveasfilename(title="Сохранить скин",
                                            defaultextension=".png",
                                            filetypes=[("PNG", "*.png")])
        if not path: return
        img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        px = img.load()
        for y in range(64):
            for x in range(64): px[x, y] = self.pixels[y][x]
        img.save(path)
        messagebox.showinfo("Скин", f"Сохранено:\n{path}")
        if self.on_save: self.on_save(path)

# ============================================================================
# MOD / RESOURCEPACK BROWSER
# ============================================================================
class ModBrowser(ctk.CTkToplevel):
    def __init__(self, parent, modpack, cf_api_key="", on_change=None,
                 ptype="mod", target="mods", title_suffix="Моды"):
        super().__init__(parent)
        self.title(f"{title_suffix} — {modpack['name']}")
        self.geometry("980x740")
        self.configure(fg_color=BG)
        self.modpack = modpack
        self.on_change = on_change
        self.ptype = ptype
        self.target = target
        self.modrinth = Modrinth()
        self.curseforge = CurseForge(cf_api_key)
        self.hits = []
        self._search_job = None
        self._build_ui()
        self._do_search()

    def _build_ui(self):
        top = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=0, height=54)
        top.pack(fill="x"); top.pack_propagate(False)
        ctk.CTkLabel(top,
                     text=f"📦 {self.modpack['name']} · MC {self.modpack['mc_version']} "
                          f"· {self.modpack['loader']}",
                     font=("Segoe UI", 13, "bold"),
                     text_color=TEXT).pack(pady=16)
        sr = ctk.CTkFrame(self, fg_color="transparent")
        sr.pack(fill="x", padx=14, pady=8)
        self.source_var = ctk.StringVar(value="Modrinth")
        ctk.CTkSegmentedButton(sr, values=["Modrinth", "CurseForge"],
                               variable=self.source_var, command=self._do_search,
                               selected_color=ACCENT).pack(side="left", padx=4)
        self.search_entry = ctk.CTkEntry(sr, placeholder_text="Поиск",
                                         width=280, height=38,
                                         fg_color=CARD, border_color=CARD_HOVER,
                                         text_color=TEXT)
        self.search_entry.pack(side="left", padx=4)
        self.search_entry.bind("<Return>", lambda e: self._do_search())
        ctk.CTkButton(sr, text="🔍", width=60, height=38,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      text_color=BG if self._is_light_accent() else TEXT,
                      command=self._do_search).pack(side="left", padx=4)
        self.result_frame = ctk.CTkScrollableFrame(self, fg_color=BG, corner_radius=10)
        self.result_frame.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    def _is_light_accent(self):
        return self.ptype == "resourcepack" and False

    def _is_installed(self, hit):
        lst = self.modpack.get(self.target, [])
        pid = str(hit.get("project_id", ""))
        title = hit.get("title", "")
        for item in lst:
            if str(item.get("project_id", "")) == pid and pid:
                return True
            if item.get("filename") and title and title.lower() in item.get("filename", "").lower():
                return True
            if item.get("name", "").lower() == title.lower():
                return True
        return False

    def _do_search(self, *_):
        if self._search_job:
            try: self.after_cancel(self._search_job)
            except Exception: pass
        self._search_job = self.after(250, self._do_search_now)

    def _do_search_now(self):
        q = self.search_entry.get().strip()
        src = self.source_var.get()
        for w in self.result_frame.winfo_children(): w.destroy()
        ctk.CTkLabel(self.result_frame, text="Загрузка...",
                     text_color=TEXT_DIM).pack(pady=30)
        def worker():
            try:
                loader = None if self.ptype == "resourcepack" else self.modpack["loader"]
                if src == "Modrinth":
                    hits = self.modrinth.search(q, self.modpack["mc_version"],
                                                loader, self.ptype, "downloads", 20)
                    self.hits = [{"source": "modrinth", "project_id": h["project_id"],
                                  "title": h.get("title", "?"),
                                  "author": h.get("author", "?"),
                                  "description": h.get("description", ""),
                                  "downloads": h.get("downloads", 0),
                  "icon_url": h.get("icon_url")} for h in hits]
                else:
                    hits = self.curseforge.search(q, self.modpack["mc_version"],
                                                  loader, self.ptype, 20)
                    self.hits = [{"source": "curseforge",
                                  "project_id": str(m.get("id", "")),
                                  "title": m.get("name", "?"),
                                  "author": (m.get("authors") or [{}])[0].get("name", "?"),
                                  "description": m.get("summary", ""),
                                  "downloads": m.get("downloadCount", 0),
                  "icon_url": (m.get("logo") or {}).get("thumbnailUrl")} for m in hits]
                self.after(0, self._show)
            except Exception as e:
                self.after(0, lambda m=str(e): self._err(m))
        threading.Thread(target=worker, daemon=True).start()

    def _err(self, msg):
        for w in self.result_frame.winfo_children(): w.destroy()
        ctk.CTkLabel(self.result_frame, text=f"⚠ {msg}",
                     text_color=DANGER).pack(pady=30)

    def _show(self):
        for w in self.result_frame.winfo_children(): w.destroy()
        if not self.hits:
            ctk.CTkLabel(self.result_frame, text="Ничего не найдено",
                         text_color=TEXT_DIM).pack(pady=30); return
        for h in self.hits: self._card(h)

    def _card(self, hit):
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

    def _install(self, hit):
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

class ModpackBrowser(ctk.CTkToplevel):
    def __init__(self, parent, cf_api_key="", on_change=None):
        super().__init__(parent)
        self.title("📦 Скачать сборку")
        self.geometry("980x740")
        self.configure(fg_color=BG)
        self.on_change = on_change
        self.modrinth = Modrinth()
        self.curseforge = CurseForge(cf_api_key)
        self.hits = []
        self._search_job = None
        self._build_ui()
        self._do_search()

    def _build_ui(self):
        top = ctk.CTkFrame(self, fg_color=PANEL, corner_radius=0, height=54)
        top.pack(fill="x"); top.pack_propagate(False)
        ctk.CTkLabel(top, text="📦 Сборки Modrinth / CurseForge",
                     font=("Segoe UI", 13, "bold"),
                     text_color=TEXT).pack(side="left", padx=16, pady=16)
        ctk.CTkButton(top, text="📂 Импорт файла", width=150, height=34,
                      fg_color=CARD, hover_color=CARD_HOVER,
                      command=self._import_local).pack(side="right", padx=10)
        sr = ctk.CTkFrame(self, fg_color="transparent")
        sr.pack(fill="x", padx=14, pady=8)
        self.source_var = ctk.StringVar(value="Modrinth")
        ctk.CTkSegmentedButton(sr, values=["Modrinth", "CurseForge"],
                               variable=self.source_var, command=self._do_search,
                               selected_color=ACCENT).pack(side="left", padx=4)
        self.search_entry = ctk.CTkEntry(sr, placeholder_text="Поиск сборок",
                                         width=300, height=38,
                                         fg_color=CARD, border_color=CARD_HOVER,
                                         text_color=TEXT)
        self.search_entry.pack(side="left", padx=4)
        self.search_entry.bind("<Return>", lambda e: self._do_search())
        ctk.CTkButton(sr, text="🔍", width=60, height=38,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      command=self._do_search).pack(side="left", padx=4)
        self.result_frame = ctk.CTkScrollableFrame(self, fg_color=BG, corner_radius=10)
        self.result_frame.pack(fill="both", expand=True, padx=14, pady=14)

    def _import_local(self):
        path = filedialog.askopenfilename(title="Выберите сборку",
                                          filetypes=[("Сборки", "*.mrpack *.zip")])
        if not path: return
        def worker():
            try:
                src = "modrinth" if path.lower().endswith(".mrpack") else "curseforge"
                self._import_pack(Path(path), src, Path(path).stem)
                self.after(0, lambda: messagebox.showinfo("Сборка", "✅ Импортировано"))
                if self.on_change: self.on_change()
            except Exception as e:
                self.after(0, lambda m=str(e): messagebox.showerror("Сборка", m))
        threading.Thread(target=worker, daemon=True).start()

    def _do_search(self, *_):
        if self._search_job:
            try: self.after_cancel(self._search_job)
            except Exception: pass
        self._search_job = self.after(250, self._do_search_now)

    def _do_search_now(self):
        q = self.search_entry.get().strip()
        src = self.source_var.get()
        for w in self.result_frame.winfo_children(): w.destroy()
        ctk.CTkLabel(self.result_frame, text="Загрузка...",
                     text_color=TEXT_DIM).pack(pady=30)
        def worker():
            try:
                if src == "Modrinth":
                    hits = self.modrinth.search(q, None, None, "modpack", "downloads", 20)
                    self.hits = [{"source": "modrinth", "project_id": h["project_id"],
                                  "title": h.get("title", "?"),
                                  "author": h.get("author", "?"),
                                  "description": h.get("description", ""),
                                  "downloads": h.get("downloads", 0),
                  "icon_url": h.get("icon_url")} for h in hits]
                else:
                    hits = self.curseforge.search(q, None, None, "modpack", 20)
                    self.hits = [{"source": "curseforge",
                                  "project_id": str(m.get("id", "")),
                                  "title": m.get("name", "?"),
                                  "author": (m.get("authors") or [{}])[0].get("name", "?"),
                                  "description": m.get("summary", ""),
                                  "downloads": m.get("downloadCount", 0),
                  "icon_url": (m.get("logo") or {}).get("thumbnailUrl")} for m in hits]
                self.after(0, self._show)
            except Exception as e:
                self.after(0, lambda m=str(e): self._err(m))
        threading.Thread(target=worker, daemon=True).start()

    def _err(self, msg):
        for w in self.result_frame.winfo_children(): w.destroy()
        ctk.CTkLabel(self.result_frame, text=f"⚠ {msg}",
                     text_color=DANGER).pack(pady=30)

    def _show(self):
        for w in self.result_frame.winfo_children(): w.destroy()
        if not self.hits:
            ctk.CTkLabel(self.result_frame, text="Ничего не найдено",
                         text_color=TEXT_DIM).pack(pady=30); return
        for h in self.hits: self._card(h)

    def _card(self, hit):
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

    def _install(self, hit):
        src = hit["source"]
        def worker():
            try:
                if src == "modrinth":
                    versions = self.modrinth.get_versions(hit["project_id"], None, None)
                    if not versions:
                        self.after(0, lambda: messagebox.showwarning("Сборка", "Нет версии")); return
                    f = versions[0]["files"][0]
                    url, fname = f["url"], f["filename"]
                else:
                    files = self.curseforge.get_files(hit["project_id"])
                    if not files or not files[0].get("downloadUrl"):
                        self.after(0, lambda: messagebox.showwarning(
                            "Сборка", "Нужна ручная загрузка с CurseForge")); return
                    f = files[0]
                    url, fname = f["downloadUrl"], f["fileName"]
                tmp = MODPACKS_DIR / f"_dl_{uuid.uuid4().hex[:8]}_{fname}"
                r = _DOWNLOADER.session.get(url, timeout=600, stream=True)
                r.raise_for_status()
                with open(tmp, "wb") as fh:
                    for chunk in r.iter_content(65536): fh.write(chunk)
                self._import_pack(tmp, src, hit["title"])
                tmp.unlink(missing_ok=True)
                self.after(0, lambda: messagebox.showinfo("Сборка", f"✅ {hit['title']} импортирована"))
                if self.on_change: self.on_change()
            except Exception as e:
                self.after(0, lambda m=str(e): messagebox.showerror("Сборка", m))
        threading.Thread(target=worker, daemon=True).start()

    def _import_pack(self, archive, source, name):
        tmp_dir = MODPACKS_DIR / f"_tmp_{uuid.uuid4().hex[:8]}"
        tmp_dir.mkdir(parents=True, exist_ok=True)
        try:
            with zipfile.ZipFile(archive) as z: z.extractall(tmp_dir)
            if source == "modrinth" and (tmp_dir / "modrinth.index.json").exists():
                idx = json.loads((tmp_dir / "modrinth.index.json").read_text(encoding="utf-8"))
                deps = idx.get("dependencies", {})
                mc_version = deps.get("minecraft", "1.20.1")
                if "neoforge" in deps: loader = "neoforge"
                elif "forge" in deps: loader = "forge"
                elif "quilt-loader" in deps: loader = "quilt"
                else: loader = "fabric"
                direct_mods = [f for f in idx.get("files", [])
                               if f.get("path", "").startswith("mods/")]
                cf_refs = []
            elif (tmp_dir / "manifest.json").exists():
                manifest = json.loads((tmp_dir / "manifest.json").read_text(encoding="utf-8"))
                mc_version = manifest["minecraft"]["version"]
                loader = "fabric"
                for l in manifest["minecraft"].get("modLoaders", []):
                    lid = l.get("id", "").lower()
                    if "neoforge" in lid: loader = "neoforge"; break
                    if "forge" in lid: loader = "forge"; break
                    if "quilt" in lid: loader = "quilt"; break
                    if "fabric" in lid: loader = "fabric"; break
                direct_mods, cf_refs = [], manifest.get("files", [])
            else:
                raise Exception("Неизвестный формат сборки (нет manifest.json / modrinth.index.json)")

            mp_name = sanitize_name(name)
            existing = {m["name"] for m in load_modpacks()}
            if mp_name in existing:
                mp_name = f"{mp_name}_{uuid.uuid4().hex[:4]}"
            mp = {"name": mp_name, "mc_version": mc_version, "loader": loader,
                  "mods": [], "resourcepacks": [], "memory_mb": 4096}
            game_dir = get_modpack_game_dir(mp)
            for ov in ("overrides", "client-overrides"):
                ov_dir = tmp_dir / ov
                if ov_dir.exists():
                    shutil.copytree(ov_dir, game_dir, dirs_exist_ok=True)

            mods_dir = game_dir / "mods"; mods_dir.mkdir(parents=True, exist_ok=True)
            for f in direct_mods:
                fn = Path(f["path"]).name
                r = _DOWNLOADER.session.get(f["downloads"][0], timeout=180, stream=True)
                r.raise_for_status()
                with open(mods_dir / fn, "wb") as fh:
                    for chunk in r.iter_content(65536): fh.write(chunk)
                mp["mods"].append({"name": fn, "source": "modrinth", "filename": fn})

            for ref in cf_refs:
                files = self.curseforge.get_files(ref["projectID"])
                file = next((x for x in files if x["id"] == ref["fileID"]), None)
                if file and file.get("downloadUrl"):
                    fn = file["fileName"]
                    r = _DOWNLOADER.session.get(file["downloadUrl"], timeout=180, stream=True)
                    r.raise_for_status()
                    with open(mods_dir / fn, "wb") as fh:
                        for chunk in r.iter_content(65536): fh.write(chunk)
                    mp["mods"].append({"name": fn, "source": "curseforge", "filename": fn})

            save_modpacks(load_modpacks() + [mp])
        finally:
            shutil.rmtree(tmp_dir, ignore_errors=True)

# ============================================================================
# ГЛАВНОЕ ОКНО
# ============================================================================
class RD5Launcher(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("RD5")
        self.geometry("1180x880")
        self.minsize(900, 600)

        self.settings = load_settings()
        self.acc_mgr = AccountManager()
        self.modpacks = load_modpacks()
        self.servers = load_servers()
        self.selected_modpack = ctk.StringVar(value="— выберите сборку —")
        self._server_procs = {}
        self.skin_file = None
        self._old_mode = False
        self.steam_mgr = None
        self.steam_current_chat = None
        self.steam_logged_in = False
        self._cover_small = make_ctk_cover((64, 64))
        self._cover_banner = make_ctk_cover((144, 144))
        self._cover_card = make_ctk_cover((64, 64))
        self._install_loaded = False

        self._apply_theme_colors(self.settings.get("theme", "Green Dark"))
        try:
            if HAS_PIL:
                if COVER_PATH and COVER_PATH.exists():
                    _im = Image.open(COVER_PATH).convert("RGBA")
                    _im = _smart_prepare_cover(_im, 256)
                else:
                    _im = Image.new("RGBA", (256, 256), (34, 255, 34, 255))
                self._win_icon_img = ImageTk.PhotoImage(_im)
                self.iconphoto(True, self._win_icon_img)
        except Exception:
            pass

        self._build_ui()
        self._refresh_all()
        self.after(300, lambda: setattr(self, "steam_mgr",
                                         SteamManager(self._steam_event_handler)))

    # ---------- ТЕМЫ ----------
    def _apply_theme_colors(self, name):
        global BG, PANEL, CARD, CARD_HOVER, ACCENT, ACCENT_HOVER, TEXT, TEXT_DIM
        global DANGER, SUCCESS, WARN
        t = THEMES.get(name, THEMES["Green Dark"])
        BG, PANEL, CARD, CARD_HOVER = t["bg"], t["panel"], t["card"], t["card_hover"]
        ACCENT, ACCENT_HOVER = t["accent"], t["accent_hover"]
        TEXT, TEXT_DIM = t["text"], t["text_dim"]
        DANGER = t.get("danger", "#ef4444")
        SUCCESS = t.get("success", "#22c55e")
        WARN = t.get("warn", "#f59e0b")
        self._old_mode = bool(t.get("legacy_tk", False))
        try: ctk.set_appearance_mode(t.get("appearance", "dark"))
        except Exception: pass
        self.settings["theme"] = name
        save_settings(self.settings)

    def _set_theme(self, name):
        self._apply_theme_colors(name)
        self._cover_small = make_ctk_cover((64, 64))
        self._cover_banner = make_ctk_cover((144, 144))
        self._cover_card = make_ctk_cover((64, 64))
        self._build_ui()
        self._refresh_all()

    def _build_ui(self):
        for c in list(self.winfo_children()):
            try: c.destroy()
            except Exception: pass
        if self._old_mode:
            self._build_old_ui()
        else:
            self.configure(fg_color=BG)
            self._build_modern_ui()

    def _refresh_all(self):
        if self._old_mode:
            self._refresh_old_ui()
        else:
            self._refresh_accounts_ui()
            self._refresh_modpacks_ui()
            self._refresh_servers_ui()
            self._refresh_skins_ui()
            self._refresh_steam_ui()
            if self._install_loaded:
                self._refresh_install_ui()

    # ---------- OLD (legacy fallback, отключён, но сохранён) ----------
    def _build_old_ui(self):
        self.old_root = tk.Frame(self, bg=BG)
        self.old_root.pack(fill="both", expand=True)
        top = tk.Frame(self.old_root, bg=BG)
        top.pack(fill="x", padx=6, pady=(4, 2))
        self.old_auth_label = tk.Label(top, text="Не авторизован", bg=BG,
                                       fg=TEXT, font=("Segoe UI", 9, "bold"), anchor="w")
        self.old_auth_label.pack(side="left")
        self.old_login_btn = tk.Button(top, text="Войти через Microsoft",
                                       bg=ACCENT, fg=BG, command=self._add_ms)
        self.old_login_btn.pack(side="right")
        row2 = tk.Frame(self.old_root, bg=BG)
        row2.pack(fill="x", padx=6, pady=(2, 4))
        tk.Label(row2, text="Версия:", bg=BG, fg=TEXT).pack(side="left")
        self.old_ver_var = tk.StringVar(value="1.21.4")
        self.old_ver_combo = ttk.Combobox(row2, textvariable=self.old_ver_var,
                                          width=28, state="readonly")
        self.old_ver_combo.pack(side="left", padx=(4, 6))
        self.old_play_btn = tk.Button(row2, text="▶ Играть", bg=ACCENT, fg=BG,
                                      command=self._old_play)
        self.old_play_btn.pack(side="right")
        self.log_box = tk.Text(self.old_root, bg=CARD, fg=TEXT, font=("Consolas", 10))
        self.log_box.pack(fill="both", expand=True, padx=6, pady=4)
        self.log_box.configure(state="disabled")

    def _refresh_old_ui(self):
        acc = self.acc_mgr.current()
        if hasattr(self, "old_auth_label"):
            self.old_auth_label.configure(
                text=f"Авторизован: {acc.username}" if acc else "Не авторизован")

    def _old_play(self):
        self._set_theme("Green Dark")

    # ---------- MODERN UI ----------
    def _build_modern_ui(self):
        top = ctk.CTkFrame(self, height=64, corner_radius=0, fg_color=PANEL)
        top.pack(fill="x"); top.pack_propagate(False)
        left_top = ctk.CTkFrame(top, fg_color="transparent")
        left_top.pack(side="left", padx=18)
        if self._cover_small:
            ctk.CTkLabel(left_top, text="", image=self._cover_small).pack(side="left", padx=(0, 12))
        else:
            ctk.CTkLabel(left_top, text="RD5",
                         font=("Segoe UI", 22, "bold"),
                         text_color=ACCENT).pack(side="left")
        ctk.CTkLabel(left_top, text="v5.4",
                     font=("Segoe UI", 11),
                     text_color=TEXT_DIM).pack(side="left", padx=(6, 0))
        self.acc_label = ctk.CTkLabel(top, text="Аккаунт: не выбран",
                                      font=("Segoe UI", 12), text_color=TEXT_DIM)
        self.acc_label.pack(side="right", padx=24)

        self.tabs = ctk.CTkTabview(self, fg_color=BG,
                                   segmented_button_selected_color=ACCENT,
                                   segmented_button_selected_hover_color=ACCENT_HOVER)
        self.tabs.pack(fill="both", expand=True, padx=14, pady=14)
        self.t_play = self.tabs.add("🎮 Играть")
        self.t_acc = self.tabs.add("👤 Аккаунты")
        self.t_mp = self.tabs.add("📦 Сборки")
        self.t_skin = self.tabs.add("🎨 Скины")
        self.t_srv = self.tabs.add("🖥 Сервер")
        self.t_install = self.tabs.add("📥 Установить игры")
        self.t_steam = self.tabs.add("🎮 Steam")
        self.t_settings = self.tabs.add("⚙ Настройки")
        self.tabs.configure(command=self._on_tab_change)

        self._build_play()
        self._build_accounts()
        self._build_modpacks()
        self._build_skins()
        self._build_servers()
        self._build_install()
        self._build_steam()
        self._build_settings()

    def _on_tab_change(self):
        try: cur = self.tabs.get()
        except Exception: return
        if cur == "📥 Установить игры" and hasattr(self, "install_frame"):
            self._install_loaded = True
            self._refresh_install_ui()

    # ---------- PLAY ----------
    def _build_play(self):
        f = self.t_play
        card = ctk.CTkFrame(f, fg_color=CARD, corner_radius=14)
        card.pack(fill="x", padx=20, pady=20)
        head = ctk.CTkFrame(card, fg_color="transparent")
        head.pack(pady=(18, 4), padx=30, fill="x")
        if self._cover_banner:
            ctk.CTkLabel(head, text="", image=self._cover_banner).pack(side="left", padx=(0, 16))
        ctk.CTkLabel(head, text="Запуск Minecraft",
                     font=("Segoe UI", 16, "bold"),
                     text_color=TEXT).pack(side="left")
        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(pady=(10, 20), padx=30, fill="x")
        self.mp_sel = ctk.CTkComboBox(row, variable=self.selected_modpack,
                                      values=["— выберите сборку —"],
                                      width=420, height=44, state="readonly",
                                      fg_color=PANEL, button_color=ACCENT,
                                      text_color=TEXT)
        self.mp_sel.pack(side="left", padx=(0, 14))
        ctk.CTkButton(row, text="▶  ИГРАТЬ", command=self.play,
                      height=46, width=200, font=("Segoe UI", 14, "bold"),
                      fg_color=ACCENT, hover_color=ACCENT_HOVER).pack(side="right")
        self.log_box = ctk.CTkTextbox(f, fg_color=BG, text_color=TEXT,
                                      font=("Consolas", self.settings.get("console_font_size", 11)))
        self.log_box.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        self.log_box.configure(state="disabled")

    def _log(self, msg):
        def do():
            try:
                self.log_box.configure(state="normal")
                self.log_box.insert("end", str(msg) + "\n")
                self.log_box.see("end")
                self.log_box.configure(state="disabled")
            except Exception: pass
        try: self.after(0, do)
        except Exception: pass

    def play(self):
        name = self.selected_modpack.get()
        if name == "— выберите сборку —" or not name:
            messagebox.showwarning("Играть", "Выберите сборку."); return
        acc = self.acc_mgr.current()
        if not acc:
            messagebox.showwarning("Играть", "Добавьте аккаунт."); return
        mp = next((m for m in load_modpacks() if m["name"] == name), None)
        if not mp:
            messagebox.showerror("Играть", "Сборка не найдена."); return

        def worker():
            try:
                self._log(f"▶ Запуск сборки «{name}»")
                vid = mp.get("version_id")
                if not vid:
                    self._log(f"📦 Установка {mp['loader']} для MC {mp['mc_version']}...")
                    vid = install_loader(mp["mc_version"], mp["loader"], self._log)
                    mp["version_id"] = vid
                    mps = load_modpacks()
                    for i, m in enumerate(mps):
                        if m["name"] == name: mps[i] = mp; break
                    save_modpacks(mps)
                vi = load_version(vid)
                java = find_java(self.settings)
                game_dir = get_modpack_game_dir(mp)
                memory_mb = get_modpack_memory(mp)
                self._log(f"🚀 Запуск {vid} (RAM {memory_mb} MB)...")
                cmd = build_launch_cmd(vi, acc, game_dir, java,
                                       skin_file=self.skin_file, memory_mb=memory_mb)
                p = subprocess.Popen(cmd, cwd=str(game_dir),
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, encoding="utf-8", errors="ignore")
                self._log("✅ Игра запущена")
                for line in p.stdout:
                    line = line.rstrip()
                    if line: self._log(line)
                self._log("⏹ Игра завершена")
            except Exception as e:
                self._log(f"❌ {e}")
        threading.Thread(target=worker, daemon=True).start()

    # ---------- ACCOUNTS ----------
    def _build_accounts(self):
        f = self.t_acc
        br = ctk.CTkFrame(f, fg_color="transparent")
        br.pack(fill="x", padx=20, pady=16)
        ctk.CTkButton(br, text="+ Локальный", command=self._add_offline,
                      fg_color=CARD, hover_color=CARD_HOVER).pack(side="left", padx=4)
        ctk.CTkButton(br, text="+ Microsoft", command=self._add_ms,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER).pack(side="left", padx=4)
        ctk.CTkButton(br, text="+ Ely.by", command=self._add_ely,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER).pack(side="left", padx=4)
        self.accs_frame = ctk.CTkScrollableFrame(f, fg_color=BG, corner_radius=12)
        self.accs_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def _refresh_accounts_ui(self):
        if not hasattr(self, "accs_frame"): return
        for w in self.accs_frame.winfo_children(): w.destroy()
        if not self.acc_mgr.accounts:
            ctk.CTkLabel(self.accs_frame, text="Нет аккаунтов",
                         text_color=TEXT_DIM).pack(pady=40); return
        for i, acc in enumerate(self.acc_mgr.accounts):
            cur = (i == self.acc_mgr.current_index)
            c = ctk.CTkFrame(self.accs_frame,
                             fg_color=CARD if not cur else CARD_HOVER,
                             corner_radius=12)
            c.pack(fill="x", pady=5, padx=4)
            ctk.CTkLabel(c, text=f"{'●' if cur else '○'}  {acc.label}",
                         font=("Segoe UI", 12, "bold"),
                         text_color=TEXT).pack(side="left", padx=14, pady=12)
            ctk.CTkButton(c, text="🗑", width=40, fg_color=DANGER,
                          command=lambda idx=i: self._remove_acc(idx)).pack(
                side="right", padx=10, pady=6)
            if not cur:
                ctk.CTkButton(c, text="Выбрать", width=100,
                              fg_color=ACCENT, hover_color=ACCENT_HOVER,
                              command=lambda idx=i: self._select_acc(idx)).pack(
                    side="right", padx=4, pady=6)
        cur = self.acc_mgr.current()
        if hasattr(self, "acc_label"):
            self.acc_label.configure(
                text=f"Аккаунт: {cur.label}" if cur else "Аккаунт: не выбран")
        self._refresh_skins_ui()

    def _select_acc(self, i):
        self.acc_mgr.set_current(i); self._refresh_accounts_ui()

    def _remove_acc(self, i):
        if messagebox.askyesno("Удалить", "Удалить аккаунт?"):
            self.acc_mgr.remove(i); self._refresh_accounts_ui()

    def _add_offline(self):
        dlg = ctk.CTkInputDialog(text="Введите ник:", title="Локальный аккаунт")
        name = dlg.get_input()
        if not name: return
        name = name.strip()
        if not name or len(name) > 16:
            messagebox.showwarning("Аккаунт", "Ник 1-16 символов."); return
        self.acc_mgr.add(Account.new_offline(name))
        self._refresh_all()

    def _add_ms(self):
        acc = Account({"type": "microsoft", "username": "…", "label": "Microsoft"})
        def status(msg):
            self._log(f"[MS] {msg}")
        def worker():
            try:
                MicrosoftAuth(acc).device_flow(status)
                self.acc_mgr.add(acc)
                self.after(0, self._refresh_all)
            except Exception as e:
                self._log(f"❌ Microsoft: {e}")
        threading.Thread(target=worker, daemon=True).start()

    def _add_ely(self):
        dlg = ctk.CTkToplevel(self); dlg.title("Ely.by вход"); dlg.geometry("360x260")
        dlg.configure(fg_color=BG); dlg.grab_set()
        ctk.CTkLabel(dlg, text="Ely.by", font=("Segoe UI", 14, "bold"),
                     text_color=TEXT).pack(pady=(14, 6))
        e_u = ctk.CTkEntry(dlg, width=300, placeholder_text="Логин или email",
                           fg_color=CARD, text_color=TEXT)
        e_u.pack(pady=4)
        e_p = ctk.CTkEntry(dlg, width=300, placeholder_text="Пароль", show="•",
                           fg_color=CARD, text_color=TEXT)
        e_p.pack(pady=4)
        def go():
            u, p = e_u.get().strip(), e_p.get().strip()
            if not u or not p: return
            acc = Account({"type": "ely", "username": u, "label": f"Ely.by · {u}"})
            dlg.destroy()
            def worker():
                try:
                    ElyByAuth(acc).login(u, p, lambda m: self._log(f"[Ely] {m}"))
                    self.acc_mgr.add(acc); self.after(0, self._refresh_all)
                except Exception as e: self._log(f"❌ Ely.by: {e}")
            threading.Thread(target=worker, daemon=True).start()
        ctk.CTkButton(dlg, text="Войти", command=go,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER).pack(pady=14)

    # ---------- MODPACKS ----------
    def _build_modpacks(self):
        f = self.t_mp
        br = ctk.CTkFrame(f, fg_color="transparent")
        br.pack(fill="x", padx=20, pady=16)
        ctk.CTkButton(br, text="+ Создать сборку", command=self._create_mp,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER).pack(side="left", padx=4)
        ctk.CTkButton(br, text="📥 Скачать сборку", command=self._open_modpack_browser,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER).pack(side="left", padx=4)
        ctk.CTkButton(br, text="🎨 Ресурспаки", command=self._open_default_rp_browser,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER).pack(side="left", padx=4)
        ctk.CTkButton(br, text="🔄 Обновить", command=self._refresh_modpacks_ui,
                      fg_color=CARD, hover_color=CARD_HOVER).pack(side="left", padx=4)
        self.mps_frame = ctk.CTkScrollableFrame(f, fg_color=BG, corner_radius=12)
        self.mps_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def _refresh_modpacks_ui(self):
        if not hasattr(self, "mps_frame"): return
        for w in self.mps_frame.winfo_children(): w.destroy()
        self.modpacks = load_modpacks()
        if not self.modpacks:
            ctk.CTkLabel(self.mps_frame, text="Сборок нет.\nСоздайте первую!",
                         text_color=TEXT_DIM, font=("Segoe UI", 13)).pack(pady=40)
            if hasattr(self, "mp_sel"): self.mp_sel.configure(values=["— выберите сборку —"])
            return
        names = ["— выберите сборку —"] + [m["name"] for m in self.modpacks]
        if hasattr(self, "mp_sel"): self.mp_sel.configure(values=names)
        for mp in self.modpacks:
            c = ctk.CTkFrame(self.mps_frame, fg_color=CARD, corner_radius=14)
            c.pack(fill="x", pady=6, padx=4)
            head = ctk.CTkFrame(c, fg_color="transparent")
            head.pack(fill="x", padx=16, pady=(10, 4))
            if self._cover_card:
                ctk.CTkLabel(head, text="", image=self._cover_card).pack(side="left", padx=(0, 10))
            info = ctk.CTkFrame(head, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(info, text=f"📦 {mp['name']}",
                         font=("Segoe UI", 14, "bold"),
                         text_color=TEXT).pack(anchor="w")
            ctk.CTkLabel(info,
                         text=f"MC {mp['mc_version']} · {mp['loader']} · "
                              f"моды: {len(mp.get('mods', []))} · "
                              f"ресурспаки: {len(mp.get('resourcepacks', []))} · "
                              f"RAM: {get_modpack_memory(mp)} MB",
                         font=("Segoe UI", 10),
                         text_color=TEXT_DIM).pack(anchor="w")
            btns = ctk.CTkFrame(c, fg_color="transparent")
            btns.pack(fill="x", padx=16, pady=10)
            ctk.CTkButton(btns, text="📂 Моды", width=120,
                          command=lambda m=mp: self._open_mod_browser(m)).pack(side="left", padx=4)
            ctk.CTkButton(btns, text="🎨 Ресурспаки", width=140,
                          command=lambda m=mp: self._open_resourcepack_browser(m)).pack(side="left", padx=4)
            ctk.CTkButton(btns, text="⚙ Настройки", width=140,
                          fg_color=ACCENT, hover_color=ACCENT_HOVER,
                          command=lambda m=mp: self._open_modpack_settings(m)).pack(side="left", padx=4)
            ctk.CTkButton(btns, text="🗑 Удалить", width=110,
                          fg_color=DANGER,
                          command=lambda m=mp: self._delete_mp(m)).pack(side="left", padx=4)

    def _create_mp(self):
        dlg = ctk.CTkToplevel(self); dlg.title("Создать сборку")
        dlg.geometry("460x420"); dlg.configure(fg_color=BG); dlg.grab_set()
        ctk.CTkLabel(dlg, text="📦 Новая сборка",
                     font=("Segoe UI", 16, "bold"),
                     text_color=TEXT).pack(pady=(16, 10))
        ctk.CTkLabel(dlg, text="Название:", text_color=TEXT_DIM).pack(anchor="w", padx=24)
        e_name = ctk.CTkEntry(dlg, width=400, height=38, fg_color=CARD, text_color=TEXT)
        e_name.pack(pady=6)
        ctk.CTkLabel(dlg, text="Версия MC:", text_color=TEXT_DIM).pack(anchor="w", padx=24)
        mc_var = ctk.StringVar(value=MODPACK_MC_VERSIONS[0])
        ctk.CTkOptionMenu(dlg, variable=mc_var, values=MODPACK_MC_VERSIONS,
                          width=400, height=38, fg_color=CARD,
                          button_color=ACCENT, text_color=TEXT).pack(pady=6)
        ctk.CTkLabel(dlg, text="Загрузчик:", text_color=TEXT_DIM).pack(anchor="w", padx=24)
        ld_var = ctk.StringVar(value="fabric")
        ctk.CTkSegmentedButton(dlg, values=LOADERS, variable=ld_var,
                               selected_color=ACCENT).pack(pady=(4, 10))
        def go():
            name = e_name.get().strip()
            if not name: return
            if any(m["name"] == name for m in load_modpacks()):
                messagebox.showwarning("Сборка", "Имя занято."); return
            mp = {"name": name, "mc_version": mc_var.get(),
                  "loader": ld_var.get(), "mods": [], "resourcepacks": [],
                  "memory_mb": 2048}
            save_modpacks(load_modpacks() + [mp])
            dlg.destroy(); self._refresh_modpacks_ui()
        ctk.CTkButton(dlg, text="Создать", command=go,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      width=400, height=44).pack(pady=14)

    def _delete_mp(self, mp):
        if not messagebox.askyesno("Удалить", f"Удалить «{mp['name']}»?"): return
        save_modpacks([m for m in load_modpacks() if m["name"] != mp["name"]])
        try: shutil.rmtree(get_modpack_dir(mp["name"]))
        except Exception: pass
        self._refresh_modpacks_ui()

    def _open_mod_browser(self, mp):
        ModBrowser(self, mp, self.settings.get("curseforge_api_key", ""),
                   on_change=self._refresh_modpacks_ui,
                   ptype="mod", target="mods", title_suffix="Моды")

    def _open_resourcepack_browser(self, mp):
        ModBrowser(self, mp, self.settings.get("curseforge_api_key", ""),
                   on_change=self._refresh_modpacks_ui,
                   ptype="resourcepack", target="resourcepacks",
                   title_suffix="Ресурспаки")

    def _open_default_rp_browser(self):
        mp = next((m for m in load_modpacks() if m["name"] == self.selected_modpack.get()), None)
        if not mp:
            mp = {"name": "_default_resources", "mc_version": "1.21.4",
                  "loader": "fabric", "mods": [], "resourcepacks": []}
        self._open_resourcepack_browser(mp)

    def _open_modpack_browser(self):
        ModpackBrowser(self, self.settings.get("curseforge_api_key", ""),
                       on_change=self._refresh_modpacks_ui)

    # ---------- MODPACK SETTINGS ----------
    def _open_modpack_settings(self, mp):
        dlg = ctk.CTkToplevel(self); dlg.title(f"⚙ Настройки — {mp['name']}")
        dlg.geometry("520x460"); dlg.configure(fg_color=BG); dlg.grab_set()
        ctk.CTkLabel(dlg, text="⚙ Настройки сборки",
                     font=("Segoe UI", 16, "bold"),
                     text_color=TEXT).pack(pady=(16, 4))
        ctk.CTkLabel(dlg, text=mp["name"], font=("Segoe UI", 13, "bold"),
                     text_color=ACCENT).pack(pady=(0, 10))
        ctk.CTkLabel(dlg,
                     text=f"MC {mp['mc_version']} · {mp['loader']} · "
                          f"моды: {len(mp.get('mods', []))} · "
                          f"ресурспаки: {len(mp.get('resourcepacks', []))}",
                     font=("Segoe UI", 11), text_color=TEXT_DIM).pack(pady=(0, 14))
        ctk.CTkLabel(dlg, text="Оперативная память (MB):",
                     font=("Segoe UI", 11), text_color=TEXT_DIM).pack(anchor="w", padx=30)
        mem_var = ctk.IntVar(value=get_modpack_memory(mp))
        mem_label = ctk.CTkLabel(dlg, text=f"{mem_var.get()} MB",
                                 font=("Segoe UI", 13, "bold"),
                                 text_color=ACCENT)
        mem_label.pack(pady=(6, 0))
        def on_slider(v):
            v = int(round(v / 512.0)) * 512
            mem_var.set(v)
            mem_label.configure(text=f"{v} MB")
        slider = ctk.CTkSlider(dlg, from_=512, to=16384, number_of_steps=31,
                               command=on_slider, button_color=ACCENT,
                               progress_color=ACCENT)
        slider.set(mem_var.get())
        slider.pack(padx=30, pady=(4, 12), fill="x")
        ctk.CTkLabel(dlg, text="Рекомендуется 2048–4096 MB для большинства сборок",
                     font=("Segoe UI", 9), text_color=TEXT_DIM).pack(pady=(0, 14))
        btn_row = ctk.CTkFrame(dlg, fg_color="transparent")
        btn_row.pack(fill="x", padx=30, pady=(0, 10))
        def open_files():
            d = get_modpack_dir(mp["name"])
            d.mkdir(parents=True, exist_ok=True)
            open_folder(d)
        ctk.CTkButton(btn_row, text="📂 Открыть файлы сборки",
                      command=open_files, fg_color=ACCENT,
                      hover_color=ACCENT_HOVER, width=280, height=42).pack()
        btn_row2 = ctk.CTkFrame(dlg, fg_color="transparent")
        btn_row2.pack(fill="x", padx=30, pady=(10, 16))
        def save():
            mp["memory_mb"] = int(mem_var.get())
            mps = load_modpacks()
            for i, m in enumerate(mps):
                if m["name"] == mp["name"]:
                    mps[i] = mp; break
            save_modpacks(mps)
            dlg.destroy()
            self._refresh_all()
            messagebox.showinfo("Настройки", "Сохранено.")
        ctk.CTkButton(btn_row2, text="💾 Сохранить", command=save,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      width=160, height=42).pack(side="left", padx=4)
        ctk.CTkButton(btn_row2, text="Отмена", command=dlg.destroy,
                      fg_color=CARD, hover_color=CARD_HOVER,
                      width=120, height=42).pack(side="left", padx=4)

    # ---------- SKINS ----------
    def _build_skins(self):
        f = self.t_skin
        ctk.CTkLabel(f, text="🎨 Скины", font=("Segoe UI", 16, "bold"),
                     text_color=TEXT).pack(pady=(20, 6))
        ctk.CTkLabel(f, text="Загрузить PNG · Нарисовать свой · Применить к аккаунту",
                     font=("Segoe UI", 11), text_color=TEXT_DIM).pack(pady=(0, 10))
        self.skin_acc_label = ctk.CTkLabel(f, text="Аккаунт не выбран",
                                           font=("Segoe UI", 13, "bold"),
                                           text_color=ACCENT)
        self.skin_acc_label.pack(pady=(0, 10))
        btn_row = ctk.CTkFrame(f, fg_color="transparent")
        btn_row.pack(pady=10)
        ctk.CTkButton(btn_row, text="📂 Выбрать PNG", command=self._select_skin_file,
                      fg_color=CARD, hover_color=CARD_HOVER, width=170).pack(side="left", padx=4)
        ctk.CTkButton(btn_row, text="✏ Нарисовать скин", command=self._open_skin_editor,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER, width=180).pack(side="left", padx=4)
        ctk.CTkButton(btn_row, text="✅ Применить", command=self._apply_skin,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER, width=150).pack(side="left", padx=4)
        ctk.CTkButton(btn_row, text="🗑 Сбросить", command=self._reset_skin,
                      fg_color=DANGER, width=130).pack(side="left", padx=4)
        self.skin_info = ctk.CTkLabel(f, text="", font=("Segoe UI", 11),
                                      text_color=TEXT_DIM)
        self.skin_info.pack(pady=10)
        ctk.CTkLabel(f, text="ℹ Для оффлайн-аккаунтов нужен мод OfflineSkinInjector",
                     font=("Segoe UI", 10), text_color=WARN).pack(pady=10)

    def _refresh_skins_ui(self):
        if not hasattr(self, "skin_acc_label"): return
        acc = self.acc_mgr.current()
        self.skin_acc_label.configure(
            text=f"Аккаунт: {acc.label}" if acc else "Аккаунт не выбран")

    def _select_skin_file(self):
        path = filedialog.askopenfilename(title="PNG скин 64×64",
                                          filetypes=[("PNG", "*.png")])
        if path:
            self.skin_file = path
            if hasattr(self, "skin_info"):
                self.skin_info.configure(text=f"Файл: {os.path.basename(path)}")

    def _open_skin_editor(self):
        def on_save(path):
            self.skin_file = path
            if hasattr(self, "skin_info"):
                self.skin_info.configure(text=f"Нарисовано: {os.path.basename(path)}")
        SkinEditor(self, on_save=on_save)

    def _apply_skin(self):
        acc = self.acc_mgr.current()
        if not acc or not self.skin_file:
            messagebox.showwarning("Скин", "Выберите аккаунт и PNG."); return
        try:
            if acc.type == "microsoft":
                upload_skin_microsoft(acc.access_token, self.skin_file)
                messagebox.showinfo("Скин", "Загружен на Mojang.")
            else:
                dest = save_offline_skin(acc, self.skin_file)
                messagebox.showinfo("Скин", f"Сохранено:\n{dest}")
            if hasattr(self, "skin_info"):
                self.skin_info.configure(text=f"✅ {os.path.basename(self.skin_file)}")
        except Exception as e:
            messagebox.showerror("Скин", str(e))

    def _reset_skin(self):
        acc = self.acc_mgr.current()
        if not acc: return
        try:
            if acc.type == "microsoft":
                reset_skin_microsoft(acc.access_token)
                messagebox.showinfo("Скин", "Сброшен.")
            else:
                p = skin_path_for_account(acc)
                if p.exists(): p.unlink()
                messagebox.showinfo("Скин", "Удалён.")
        except Exception as e:
            messagebox.showerror("Скин", str(e))

    # ---------- SERVERS ----------
    def _build_servers(self):
        f = self.t_srv
        top_row = ctk.CTkFrame(f, fg_color="transparent")
        top_row.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(top_row, text="🖥 Серверы",
                     font=("Segoe UI", 16, "bold"), text_color=TEXT).pack(side="left")
        ctk.CTkButton(top_row, text="+ Создать сервер",
                      command=self._create_server_dialog,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      width=200, height=36).pack(side="right")
        self.servers_frame = ctk.CTkScrollableFrame(f, fg_color=BG, corner_radius=12)
        self.servers_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def _refresh_servers_ui(self):
        if not hasattr(self, "servers_frame"): return
        for w in self.servers_frame.winfo_children(): w.destroy()
        self.servers = load_servers()
        if not self.servers:
            ctk.CTkLabel(self.servers_frame, text="Серверов нет.\nНажмите «+ Создать сервер»",
                         text_color=TEXT_DIM, font=("Segoe UI", 13)).pack(pady=60)
            return
        for srv in self.servers: self._server_card(srv)

    def _server_card(self, srv):
        name = srv["name"]
        proc = self._server_procs.get(name)
        running = proc and proc.running
        c = ctk.CTkFrame(self.servers_frame, fg_color=CARD, corner_radius=14)
        c.pack(fill="x", pady=6, padx=4)
        head = ctk.CTkFrame(c, fg_color="transparent")
        head.pack(fill="x", padx=16, pady=(12, 4))
        ctk.CTkLabel(head, text=f"🖥 {name}",
                     font=("Segoe UI", 14, "bold"),
                     text_color=TEXT).pack(side="left")
        ctk.CTkLabel(head, text="🟢 Работает" if running else "⚫ Остановлен",
                     font=("Segoe UI", 11, "bold"),
                     text_color=SUCCESS if running else TEXT_DIM).pack(side="left", padx=14)
        ctk.CTkLabel(head,
                     text=f"MC {srv['mc_version']} · {srv['type']} · порт {srv['port']} · "
                          f"RAM {srv['memory_mb']}MB",
                     font=("Segoe UI", 10),
                     text_color=TEXT_DIM).pack(side="left", padx=8)
        btns = ctk.CTkFrame(c, fg_color="transparent")
        btns.pack(fill="x", padx=16, pady=(4, 14))
        if running:
            ctk.CTkButton(btns, text="⏹ Остановить", width=160,
                          fg_color=DANGER, hover_color=DANGER,
                          command=lambda n=name: self._stop_server(n)).pack(side="left", padx=4)
            ctk.CTkButton(btns, text="🖥 Консоль", width=140,
                          fg_color=ACCENT, hover_color=ACCENT_HOVER,
                          command=lambda n=name: self._open_server_console(n)).pack(side="left", padx=4)
        else:
            ctk.CTkButton(btns, text="▶ Запустить", width=160,
                          fg_color=ACCENT, hover_color=ACCENT_HOVER,
                          command=lambda s=srv: self._start_server(s)).pack(side="left", padx=4)
            ctk.CTkButton(btns, text="⚙ Настройки", width=140,
                          fg_color=CARD_HOVER, hover_color=CARD_HOVER,
                          command=lambda s=srv: self._edit_server_config(s)).pack(side="left", padx=4)
        ctk.CTkButton(btns, text="📂 Папка", width=100,
                      fg_color=CARD_HOVER, hover_color=CARD_HOVER,
                      command=lambda s=srv: open_folder(s["path"])).pack(side="left", padx=4)
        ctk.CTkButton(btns, text="🗑 Удалить", width=110,
                      fg_color=DANGER,
                      command=lambda s=srv: self._delete_server(s)).pack(side="left", padx=4)

    def _create_server_dialog(self):
        dlg = ctk.CTkToplevel(self); dlg.title("Создать сервер")
        dlg.geometry("520x720"); dlg.configure(fg_color=BG); dlg.grab_set()
        ctk.CTkLabel(dlg, text="🖥 Новый сервер",
                     font=("Segoe UI", 18, "bold"),
                     text_color=TEXT).pack(pady=(20, 10))
        ctk.CTkLabel(dlg, text="Название:", text_color=TEXT_DIM).pack(anchor="w", padx=30)
        e_name = ctk.CTkEntry(dlg, width=440, height=38, placeholder_text="Мой сервер",
                              fg_color=CARD, text_color=TEXT)
        e_name.pack(pady=(4, 10))
        ctk.CTkLabel(dlg, text="Ядро:", text_color=TEXT_DIM).pack(anchor="w", padx=30)
        core_var = ctk.StringVar(value="paper")
        ctk.CTkSegmentedButton(dlg, values=["vanilla", "paper"], variable=core_var,
                               selected_color=ACCENT).pack(pady=(4, 10))
        ctk.CTkLabel(dlg, text="Версия MC:", text_color=TEXT_DIM).pack(anchor="w", padx=30)
        mc_var = ctk.StringVar(value=SERVER_FALLBACK_MC_VERSIONS[0])
        ctk.CTkOptionMenu(dlg, variable=mc_var, values=SERVER_FALLBACK_MC_VERSIONS,
                          width=440, height=38, fg_color=CARD,
                          button_color=ACCENT, text_color=TEXT).pack(pady=(4, 10))
        ctk.CTkLabel(dlg, text="Порт:", text_color=TEXT_DIM).pack(anchor="w", padx=30)
        e_port = ctk.CTkEntry(dlg, width=440, height=38, fg_color=CARD, text_color=TEXT)
        e_port.insert(0, "25565")
        e_port.pack(pady=(4, 10))
        ctk.CTkLabel(dlg, text="Память (MB):", text_color=TEXT_DIM).pack(anchor="w", padx=30)
        e_mem = ctk.CTkEntry(dlg, width=440, height=38, fg_color=CARD, text_color=TEXT)
        e_mem.insert(0, "2048")
        e_mem.pack(pady=(4, 10))
        om_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(dlg, text="online-mode (лицензия)",
                        variable=om_var, text_color=TEXT,
                        fg_color=ACCENT, hover_color=ACCENT_HOVER).pack(anchor="w", padx=30, pady=6)
        def go():
            name = e_name.get().strip()
            if not name:
                messagebox.showwarning("Сервер", "Введите название."); return
            try:
                port = int(e_port.get().strip()); mem = int(e_mem.get().strip())
                if not (1024 <= port <= 65535) or mem < 512: raise ValueError
            except ValueError:
                messagebox.showwarning("Сервер", "Порт 1024-65535, память ≥512"); return
            if any(s["name"] == name for s in load_servers()):
                messagebox.showwarning("Сервер", "Название занято."); return
            dlg.destroy()
            def worker():
                try:
                    create_server(name, core_var.get(), mc_var.get(),
                                  port, mem, om_var.get(), self._log)
                    self.after(0, self._refresh_servers_ui)
                except Exception as e: self._log(f"❌ {e}")
            threading.Thread(target=worker, daemon=True).start()
        ctk.CTkButton(dlg, text="📦 Создать", command=go,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      width=440, height=44,
                      font=("Segoe UI", 13, "bold")).pack(pady=16)

    def _start_server(self, srv):
        name = srv["name"]
        if name in self._server_procs and self._server_procs[name].running: return
        p = ServerProcess(srv, self._log)
        self._server_procs[name] = p
        p.start()
        self.after(500, self._refresh_servers_ui)

    def _stop_server(self, name):
        if name in self._server_procs:
            self._server_procs[name].stop()
        self.after(1000, self._refresh_servers_ui)

    def _open_server_console(self, name):
        if name not in self._server_procs: return
        proc = self._server_procs[name]
        dlg = ctk.CTkToplevel(self); dlg.title(f"🖥 {name}")
        dlg.geometry("900x600"); dlg.configure(fg_color=BG)
        ctk.CTkLabel(dlg, text=f"🖥 {name}",
                     font=("Segoe UI", 14, "bold"),
                     text_color=TEXT).pack(pady=(10, 6))
        ctk.CTkLabel(dlg,
                     text="op <ник> · say <текст> · stop · whitelist add <ник> · list",
                     font=("Segoe UI", 10), text_color=TEXT_DIM).pack(pady=(0, 6))
        console = ctk.CTkTextbox(dlg, fg_color=BG, text_color=TEXT, font=("Consolas", 10))
        console.pack(fill="both", expand=True, padx=10, pady=6)
        console.configure(state="disabled")
        row = ctk.CTkFrame(dlg, fg_color="transparent")
        row.pack(fill="x", padx=10, pady=(0, 10))
        e_cmd = ctk.CTkEntry(row, placeholder_text="op Steve", width=600,
                             fg_color=CARD, text_color=TEXT)
        e_cmd.pack(side="left", padx=4, fill="x", expand=True)
        def send():
            cmd = e_cmd.get().strip()
            if cmd: proc.send(cmd); e_cmd.delete(0, "end")
        e_cmd.bind("<Return>", lambda e: send())
        ctk.CTkButton(row, text="▶", width=60, fg_color=ACCENT,
                      hover_color=ACCENT_HOVER, command=send).pack(side="left", padx=4)
        ctk.CTkButton(row, text="⏹", width=60, fg_color=DANGER,
                      command=lambda: proc.stop()).pack(side="left", padx=4)
        def log_console(msg):
            def do():
                console.configure(state="normal")
                console.insert("end", str(msg) + "\n")
                console.see("end")
                console.configure(state="disabled")
            self.after(0, do)
        proc.log_callback = log_console

    def _edit_server_config(self, srv):
        p = Path(srv["path"]) / "server.properties"
        if not p.exists():
            messagebox.showerror("Сервер", "Файл не найден"); return
        dlg = ctk.CTkToplevel(self); dlg.title("Настройки")
        dlg.geometry("700x600"); dlg.configure(fg_color=BG); dlg.grab_set()
        ctk.CTkLabel(dlg, text=f"⚙ {srv['name']}",
                     font=("Segoe UI", 14, "bold"),
                     text_color=TEXT).pack(pady=10)
        text = ctk.CTkTextbox(dlg, fg_color=BG, text_color=TEXT, font=("Consolas", 11))
        text.pack(fill="both", expand=True, padx=14, pady=6)
        text.insert("1.0", p.read_text(encoding="utf-8"))
        def save():
            p.write_text(text.get("1.0", "end").rstrip(), encoding="utf-8")
            messagebox.showinfo("Сервер", "Сохранено"); dlg.destroy()
        ctk.CTkButton(dlg, text="💾 Сохранить", command=save,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER).pack(pady=10)

    def _delete_server(self, srv):
        if not messagebox.askyesno("Удалить", f"Удалить «{srv['name']}»?"): return
        if srv["name"] in self._server_procs:
            self._server_procs[srv["name"]].force_kill()
            del self._server_procs[srv["name"]]
        try: shutil.rmtree(srv["path"])
        except Exception: pass
        save_servers([s for s in load_servers() if s["name"] != srv["name"]])
        self._refresh_servers_ui()

    # ---------- INSTALL GAMES ----------
    def _build_install(self):
        f = self.t_install
        top_row = ctk.CTkFrame(f, fg_color="transparent")
        top_row.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(top_row, text="📥 Установка игр",
                     font=("Segoe UI", 16, "bold"), text_color=TEXT).pack(side="left")
        ctk.CTkButton(top_row, text="📂 .appx", command=self._install_appx,
                      fg_color=CARD, hover_color=CARD_HOVER,
                      width=120, height=36).pack(side="right", padx=4)
        ctk.CTkButton(top_row, text="🔄 Проверить снова",
                      command=self._refresh_install_ui,
                      fg_color=CARD, hover_color=CARD_HOVER,
                      width=180, height=36).pack(side="right", padx=4)
        self.install_frame = ctk.CTkScrollableFrame(f, fg_color=BG, corner_radius=12)
        self.install_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def _install_appx(self):
        path = filedialog.askopenfilename(title="Выберите .appx",
                                          filetypes=[("Appx", "*.appx *.msixbundle *.appxbundle")])
        if not path: return
        def worker():
            install_from_local_file(path, self._log)
            self.after(0, self._refresh_install_ui)
        threading.Thread(target=worker, daemon=True).start()

    def _refresh_install_ui(self):
        if not hasattr(self, "install_frame"): return
        def worker():
            exe_b = find_bedrock(); exe_d = find_dungeons(); exe_l = find_legends()
            self.after(0, lambda: self._populate_install_cards(exe_b, exe_d, exe_l))
        threading.Thread(target=worker, daemon=True).start()

    def _populate_install_cards(self, exe_b, exe_d, exe_l):
        for w in self.install_frame.winfo_children(): w.destroy()
        self._install_card("bedrock", "🧱 Minecraft Bedrock", "Minecraft for Windows",
                           BEDROCK_FALLBACK_VERSIONS, lambda: exe_b,
                           STORE_IDS["bedrock"], True)
        self._install_card("dungeons", "⚔ Minecraft Dungeons", "Экшен-RPG",
                           DUNGEONS_FALLBACK_VERSIONS, lambda: exe_d,
                           STORE_IDS["dungeons"], True)
        self._install_card("legends", "🏰 Minecraft Legends", "Стратегия",
                           None, lambda: exe_l, STORE_IDS["legends"], False)

    def _install_card(self, key, title, desc, versions, finder, pid, show_versions=True):
        exe = finder()
        installed = exe is not None
        c = ctk.CTkFrame(self.install_frame, fg_color=CARD, corner_radius=14)
        c.pack(fill="x", pady=6, padx=4)
        left = ctk.CTkFrame(c, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=16, pady=12)
        ctk.CTkLabel(left, text=title, font=("Segoe UI", 14, "bold"),
                     text_color=TEXT).pack(anchor="w")
        ctk.CTkLabel(left, text=desc, font=("Segoe UI", 10),
                     text_color=TEXT_DIM).pack(anchor="w")
        if installed:
            ctk.CTkLabel(left, text=f"✅ Найдено: {exe}", font=("Segoe UI", 9),
                         text_color=SUCCESS).pack(anchor="w", pady=(4, 0))
        right = ctk.CTkFrame(c, fg_color="transparent")
        right.pack(side="right", padx=16, pady=12)
        if installed:
            ctk.CTkButton(right, text="✓ Установлено", width=180, height=40,
                          fg_color=ACCENT, hover_color=ACCENT_HOVER,
                          state="disabled").pack()
            if exe:
                ctk.CTkButton(right, text="📂 Открыть папку", width=180, height=34,
                              fg_color=CARD_HOVER, hover_color=CARD_HOVER,
                              command=lambda p=exe: open_folder(Path(p).parent)
                              ).pack(pady=(6, 0))
            return
        ver_var = ctk.StringVar(value=(versions[0] if versions else ""))
        if show_versions and versions:
            ctk.CTkOptionMenu(right, variable=ver_var, values=versions,
                              width=180, height=36, fg_color=PANEL,
                              button_color=ACCENT, text_color=TEXT).pack(pady=(0, 6))
        def do_install():
            ver = ver_var.get()
            def worker():
                try:
                    if key == "bedrock":   install_bedrock(ver, self._log)
                    elif key == "dungeons": install_dungeons(ver, self._log)
                    elif key == "legends":  install_legends(self._log)
                    self.after(0, self._refresh_install_ui)
                except Exception as e:
                    self._log(f"❌ {e}")
            threading.Thread(target=worker, daemon=True).start()
        ctk.CTkButton(right, text="📥 Установить", width=180, height=40,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      command=do_install).pack()

    # ---------- STEAM ----------
    def _build_steam(self):
        f = self.t_steam
        top = ctk.CTkFrame(f, fg_color=CARD, corner_radius=12)
        top.pack(fill="x", padx=20, pady=16)
        ctk.CTkLabel(top, text="🎮 Steam", font=("Segoe UI", 16, "bold"),
                     text_color=TEXT).pack(side="left", padx=16, pady=12)
        self.steam_status = ctk.CTkLabel(top, text="Не подключён",
                                         font=("Segoe UI", 11), text_color=TEXT_DIM)
        self.steam_status.pack(side="left", padx=12)
        ctk.CTkButton(top, text="Войти", command=self._steam_login_dialog,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER, width=110).pack(side="right", padx=6)
        ctk.CTkButton(top, text="Выйти", command=self._steam_logout,
                      fg_color=DANGER, width=100).pack(side="right", padx=6)
        ctk.CTkButton(top, text="🔄", command=self._refresh_steam_ui,
                      width=50, fg_color=CARD_HOVER).pack(side="right", padx=6)

        body = ctk.CTkFrame(f, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        left = ctk.CTkFrame(body, fg_color=CARD, corner_radius=12)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        ctk.CTkLabel(left, text="👥 Друзья", font=("Segoe UI", 12, "bold"),
                     text_color=TEXT).pack(anchor="w", padx=12, pady=8)
        self.steam_friends_frame = ctk.CTkScrollableFrame(left, fg_color=BG)
        self.steam_friends_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        right = ctk.CTkFrame(body, fg_color=CARD, corner_radius=12)
        right.pack(side="right", fill="both", expand=True, padx=(8, 0))
        ctk.CTkLabel(right, text="📚 Игры", font=("Segoe UI", 12, "bold"),
                     text_color=TEXT).pack(anchor="w", padx=12, pady=8)
        self.steam_games_frame = ctk.CTkScrollableFrame(right, fg_color=BG)
        self.steam_games_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    def _refresh_steam_ui(self):
        if hasattr(self, "steam_games_frame"):
            for w in self.steam_games_frame.winfo_children(): w.destroy()
            ctk.CTkLabel(self.steam_games_frame, text="Нажмите 🔄 для обновления",
                         text_color=TEXT_DIM).pack(pady=20)

    def _steam_login_dialog(self):
        dlg = ctk.CTkToplevel(self); dlg.title("Steam вход"); dlg.geometry("380x300")
        dlg.configure(fg_color=BG); dlg.grab_set()
        ctk.CTkLabel(dlg, text="🎮 Steam", font=("Segoe UI", 16, "bold"),
                     text_color=TEXT).pack(pady=(16, 10))
        e_user = ctk.CTkEntry(dlg, width=300, placeholder_text="Логин",
                              fg_color=CARD, text_color=TEXT)
        e_user.pack(pady=4)
        e_pass = ctk.CTkEntry(dlg, width=300, placeholder_text="Пароль", show="•",
                              fg_color=CARD, text_color=TEXT)
        e_pass.pack(pady=4)
        e_key = ctk.CTkEntry(dlg, width=300, placeholder_text="Web API Key (опц.)",
                             fg_color=CARD, text_color=TEXT)
        e_key.insert(0, self.settings.get("steam_api_key", ""))
        e_key.pack(pady=4)
        def go():
            u, p, k = e_user.get().strip(), e_pass.get().strip(), e_key.get().strip()
            if not u or not p: return
            self.settings["steam_api_key"] = k
            save_settings(self.settings)
            dlg.destroy()
            if self.steam_mgr:
                self.steam_mgr.login(u, p, k)
        ctk.CTkButton(dlg, text="Войти", command=go,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER).pack(pady=14)

    def _steam_logout(self):
        if self.steam_mgr: self.steam_mgr.logout()

    def _steam_event_handler(self, ev, data):
        if ev == "steamguard_needed":
            self._log(f"[Steam] Требуется SteamGuard ({data})")
            def ask():
                dlg = ctk.CTkToplevel(self); dlg.title("SteamGuard")
                dlg.geometry("340x170"); dlg.configure(fg_color=BG); dlg.grab_set()
                ctk.CTkLabel(dlg, text="Введите код SteamGuard",
                             text_color=TEXT).pack(pady=12)
                e = ctk.CTkEntry(dlg, width=240, fg_color=CARD, text_color=TEXT)
                e.pack(pady=6)
                def ok():
                    code = e.get().strip()
                    dlg.destroy()
                    if self.steam_mgr: self.steam_mgr.provide_steamguard_code(code)
                ctk.CTkButton(dlg, text="OK", command=ok,
                              fg_color=ACCENT, hover_color=ACCENT_HOVER).pack(pady=8)
            self.after(0, ask)
        elif ev == "login":
            self.steam_logged_in = data is not None
            if hasattr(self, "steam_status"):
                self.steam_status.configure(
                    text=f"Вошёл: {data['steam_id']}" if data else "Не подключён")
        elif ev == "friends":
            if hasattr(self, "steam_friends_frame"):
                for w in self.steam_friends_frame.winfo_children(): w.destroy()
                if not data:
                    ctk.CTkLabel(self.steam_friends_frame, text="Нет друзей",
                                 text_color=TEXT_DIM).pack(pady=20)
                for fr in data:
                    ctk.CTkButton(self.steam_friends_frame,
                                  text=f"● {fr['name']}",
                                  fg_color=CARD, hover_color=CARD_HOVER,
                                  anchor="w").pack(fill="x", pady=2, padx=4)
        elif ev == "games":
            if hasattr(self, "steam_games_frame"):
                for w in self.steam_games_frame.winfo_children(): w.destroy()
                if not data:
                    ctk.CTkLabel(self.steam_games_frame, text="Игр не найдено",
                                 text_color=TEXT_DIM).pack(pady=20)
                for g in data[:100]:
                    ctk.CTkLabel(self.steam_games_frame,
                                 text=f"🎮 {g['name']} (ID {g['appid']})",
                                 text_color=TEXT, anchor="w").pack(fill="x", pady=2, padx=4)
        elif ev == "error":
            self._log(f"[Steam] ❌ {data}")

    # ---------- SETTINGS ----------
    def _build_settings(self):
        f = self.t_settings
        ctk.CTkLabel(f, text="⚙ Настройки", font=("Segoe UI", 18, "bold"),
                     text_color=TEXT).pack(pady=(20, 10))
        card = ctk.CTkFrame(f, fg_color=CARD, corner_radius=14)
        card.pack(fill="x", padx=30, pady=10)
        ctk.CTkLabel(card, text="Тема оформления:", text_color=TEXT_DIM).pack(anchor="w", padx=20, pady=(14, 4))
        self.theme_var = ctk.StringVar(value=self.settings.get("theme", "Green Dark"))
        ctk.CTkOptionMenu(card, variable=self.theme_var,
                          values=list(THEMES.keys()),
                          command=self._set_theme,
                          fg_color=PANEL, button_color=ACCENT,
                          text_color=TEXT).pack(anchor="w", padx=20, pady=(0, 12))
        ctk.CTkLabel(card, text="Путь к Java:", text_color=TEXT_DIM).pack(anchor="w", padx=20)
        row_j = ctk.CTkFrame(card, fg_color="transparent")
        row_j.pack(fill="x", padx=20, pady=(4, 12))
        self.java_entry = ctk.CTkEntry(row_j, width=420, fg_color=PANEL, text_color=TEXT)
        self.java_entry.insert(0, self.settings.get("java_path", ""))
        self.java_entry.pack(side="left", padx=(0, 8))
        ctk.CTkButton(row_j, text="📂", width=44, fg_color=CARD_HOVER,
                      command=self._pick_java).pack(side="left")
        ctk.CTkLabel(card, text="CurseForge API Key:", text_color=TEXT_DIM).pack(anchor="w", padx=20)
        self.cf_entry = ctk.CTkEntry(card, width=460, fg_color=PANEL, text_color=TEXT)
        self.cf_entry.insert(0, self.settings.get("curseforge_api_key", ""))
        self.cf_entry.pack(anchor="w", padx=20, pady=(4, 12))
        ctk.CTkButton(card, text="💾 Сохранить настройки", command=self._save_settings_ui,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER,
                      height=40).pack(padx=20, pady=(6, 16))
        ctk.CTkButton(f, text="🎨 Открыть быстрый выбор темы",
                      command=self._open_theme_dialog,
                      fg_color=CARD, hover_color=CARD_HOVER).pack(pady=10)

    def _pick_java(self):
        p = filedialog.askopenfilename(title="java.exe / java",
                                       filetypes=[("Java", "java java.exe *.*")])
        if p:
            self.java_entry.delete(0, "end")
            self.java_entry.insert(0, p)

    def _save_settings_ui(self):
        self.settings["java_path"] = self.java_entry.get().strip()
        self.settings["curseforge_api_key"] = self.cf_entry.get().strip()
        save_settings(self.settings)
        messagebox.showinfo("Настройки", "Сохранено.")

    def _open_theme_dialog(self):
        dlg = ctk.CTkToplevel(self); dlg.title("Тема")
        dlg.geometry("360x220"); dlg.configure(fg_color=BG); dlg.grab_set()
        ctk.CTkLabel(dlg, text="Выберите тему",
                     font=("Segoe UI", 14, "bold"),
                     text_color=TEXT).pack(pady=14)
        var = ctk.StringVar(value=self.settings.get("theme", "Green Dark"))
        ctk.CTkOptionMenu(dlg, variable=var, values=list(THEMES.keys()),
                          fg_color=CARD, button_color=ACCENT,
                          text_color=TEXT).pack(pady=6)
        def apply():
            self._set_theme(var.get())
            dlg.destroy()
        ctk.CTkButton(dlg, text="Применить", command=apply,
                      fg_color=ACCENT, hover_color=ACCENT_HOVER).pack(pady=14)

if __name__ == "__main__":
    app = RD5Launcher()
    app.mainloop()