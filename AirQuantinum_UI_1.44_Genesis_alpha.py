#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# ╔═══════════════════════════════════════════════════════════════════════════════╗
# ║                         AirQuantinum UI v1.4                                  ║
# ║                         Local Network Edition                                 ║
# ║                    "Global Connection Update"                                 ║
# ║                         2026-02-09                                            ║
# ╚═══════════════════════════════════════════════════════════════════════════════╝
try:
    from datetime import datetime, timedelta
    from datetime import datetime
    import re
    import os
    import ast
    import sys
    import time
    import uuid
    import math
    import json
    import queue
    import pickle
    import random
    import string
    import shutil
    import socket
    import hashlib
    import hmac
    import zipfile
    import platform
    import calendar
    import traceback
    import threading
    from pathlib import Path
except Exception as e:
    missing = getattr(e, "name", None) or type(e).__name__
    print(f"\033[91mSome libraries missing: {missing}. AirQuantinum cannot start.\033[0m")
    raise SystemExit(1)

# ═══════════════════════════════════════════════════════════════════════════════
# Enforce .xairq sealing at the interpreter file-open boundary (all apps, pathlib and os.open).
def _airq_sealed_open_audit(event, args):
    if event != "open" or not args:
        return
    try:
        raw=args[0]
        candidate=os.fsdecode(os.fspath(raw))
        paths=(candidate,os.path.realpath(candidate))
        if any(os.path.splitext(path)[1].casefold()==".xairq" for path in paths):
            raise PermissionError(".xairq files are sealed: opening is prohibited")
    except TypeError:
        return

sys.addaudithook(_airq_sealed_open_audit)

# BIOS INTEGRATION
# ═══════════════════════════════════════════════════════════════════════════════
BIOS_AVAILABLE = True
try:
    from bios import ( # type: ignore
        aq_boot_with_bios,        # читает .rairq и возвращает payload
        aq_apply_bios_settings,   # применяет payload
        bios_main,                # запуск BIOS Setup
        RAIRQ_FILE,               # путь к .rairq
    )
except:
    BIOS_AVAILABLE = False
# Глобальный объект настроек BIOS, доступный всей ОС
BIOS_SETTINGS = {}
# ==================== RECOVERY SYSTEM ====================
try:
    import recovery as _recovery # type: ignore
    RECOVERY_AVAILABLE = True
except ImportError:
    
    RECOVERY_AVAILABLE = False
# ==================== UPS MONITOR ====================
try:
    import ups_monitor as _ups  # type: ignore
    UPS_AVAILABLE = _ups.is_available()
except ImportError:
    UPS_AVAILABLE = False
# ==================== ЦВЕТА ANSI ====================
RED_TEXT = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
MAGENTA = "\033[95m"
CYAN = "\033[96m"
WHITE_TEXT = "\033[97m"
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
UNDERLINE = "\033[4m"
DARK_GRAY = "\033[90m"
import re

_ANSI_RE = re.compile(r'\x1b\[[0-9;]*m')


def visible_len(text):
    """Реальная видимая длина строки."""
    return len(_strip_ansi(text))

def move_cursor(row, col=1):
    sys.stdout.write(f"\x1b[{row};{col}H")

def hide_cursor():
    sys.stdout.write("\x1b[?25l")

def show_cursor():
    sys.stdout.write("\x1b[?25h")

def clear_line():
    sys.stdout.write("\x1b[2K")

def get_term_width():
    try:
        return shutil.get_terminal_size().columns
    except:
        return 80

def get_term_height():
    try:
        return shutil.get_terminal_size().lines
    except:
        return 24
# ==================== ВЕРСИЯ ====================
# ==================== ВЕРСИЯ ====================

BUILD = "20261201"  
VERSION = "1.44"
CODENAME = "Genesis Edition"
EDITION = "AirQuantinum Genesis"
RELEASE_DATE = "2026-12-01"
KERNEL_VERSION = "AirQ-Core 4.31"
ARCHITECTURE = "AQ64"  # AirQuantinum 64-bit virtual architecture

# Реальное измерение памяти
AQ_MEMORY_LIMIT = 8388608
AQ_MEMORY_USED = 0
AQ_ROOT_SIZE = 0
AQ_DISK_RESERVED = 0
AQ_RESERVATION_ENABLED = True
# ==================== ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ ====================
nick = "Guest"
password = "0000"
password_enabled = True
attempts = 0
language = "en"
theme = "default"
boot_animation = True
sound_enabled = False
auto_login = False
screen_timeout = 0
bios_password = ""
bios_password_enabled = False
first_boot = True
boot_device = "internal"
cpu_clock = "normal"
system_time_offset = 0
debug_mode = False
developer_mode = False
animations_enabled = True
notification_sound = True
auto_save = True
backup_enabled = True
DISCOVERY_PORT = 9395
GAME_PORT = 9394
_scheduled_threads = {}
_scheduler_running = False
_energy_mode = "balanced"
_energy_settings_cache = None
# ═══════════════════════════════════════════════════════════════
# ✨ БЛОК 1 (v1.44): Хелперы стилизации + рабочие переменные
# ═══════════════════════════════════════════════════════════════
from datetime import timedelta  # ← ИСПРАВЛЕНИЕ бага time.timedelta

# --- Фоновые службы (флаги) ---
_process_updater_running = False
_autosave_running = False
_services_started = False



# ---------------- AirQuantinum 1.44 hardening and UX helpers ----------------
class _RestrictedUnpickler(pickle.Unpickler):
    """Unpickler for legacy AQ data: primitive containers only, never arbitrary globals."""
    _SAFE = {
        ("builtins", n) for n in ("dict", "list", "tuple", "set", "frozenset", "str", "bytes", "bytearray", "int", "float", "complex", "bool")
    } | {("datetime", n) for n in ("datetime", "date", "time", "timedelta", "timezone")}
    def find_class(self, module, name):
        if (module, name) in self._SAFE:
            return super().find_class(module, name)
        raise pickle.UnpicklingError("AQB ERROR: unsafe pickle global blocked")

def _atomic_write_bytes(path, payload):
    directory=os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    tmp=os.path.join(directory, ".aqtmp-"+uuid.uuid4().hex)
    try:
        with open(tmp,"wb") as f:
            f.write(payload); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
        return True
    finally:
        try:
            if os.path.exists(tmp): os.remove(tmp)
        except OSError: pass

def _user_home():
    if not current_user: return os.path.realpath(AIRQ_ROOT)
    home=os.path.realpath(os.path.join(AIRQ_USERS, str(current_user).lower()))
    root=os.path.realpath(AIRQ_USERS)
    return home if os.path.commonpath([home,root]) == root else root

def _inside_user_home(path, home=None):
    home=os.path.realpath(home or _user_home())
    candidate=os.path.realpath(path)
    try: return os.path.commonpath([candidate,home]) == home
    except (ValueError,OSError): return False

def _cairq_path_owned(path):
    """A signed-in user may update .cairq data only inside their own home; shared files remain admin-gated."""
    try:
        return bool(logged_in and current_user and _inside_user_home(path, os.path.join(AIRQ_USERS, str(current_user).lower())))
    except (NameError, OSError, ValueError):
        return False

def _admin_config_path():
    return os.path.join(AIRQ_CONFIG_SECURITY, "administrator.aqcfg")

def _admin_config_read():
    path=_admin_config_path()
    try:
        raw=Path(path).read_text(encoding="utf-8")
        if not raw.startswith("# DO NOT EDIT MANUALLY — AirQuantinum administrator settings\n"):
            raise ValueError("invalid header")
        data=json.loads(raw.split("\n",1)[1])
        checksum=data.pop("checksum", None)
        canonical=json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=False)
        if not checksum or not hmac.compare_digest(checksum,hashlib.sha256(canonical.encode()).hexdigest()):
            backup=path+".bak"
            if os.path.exists(backup):
                Path(path).write_bytes(Path(backup).read_bytes())
                return _admin_config_read()
            raise ValueError("checksum mismatch")
        return data
    except FileNotFoundError: return {}
    except Exception as exc:
        raise RuntimeError("AQB ERROR: administrator configuration is damaged") from exc

def _admin_config_write(data):
    path=_admin_config_path(); os.makedirs(os.path.dirname(path),exist_ok=True)
    clean=dict(data)
    canonical=json.dumps(clean,sort_keys=True,separators=(",",":"),ensure_ascii=False)
    clean["checksum"]=hashlib.sha256(canonical.encode()).hexdigest()
    raw="# DO NOT EDIT MANUALLY — AirQuantinum administrator settings\n"+json.dumps(clean,ensure_ascii=False,indent=2)
    if os.path.exists(path):
        try: shutil.copy2(path,path+".bak")
        except OSError: pass
    return _atomic_write_bytes(path,raw.encode("utf-8"))


def _extension_guard(path, operation="read"):
    ext=os.path.splitext(str(path))[1].lower()
    if ext==".xairq": return False,".xairq is immutable in the AirQuantinum file manager"
    if ext==".cairq" and operation in ("write","delete","rename"):
        if not _admin_authorized("Administrator password required: "): return False,"Administrator authorization required"
    return True,""


def is_admin_account(username=None):
    try:
        cfg=_admin_config_read()
        return bool(username and cfg.get("admin_username","").casefold()==str(username).casefold())
    except Exception: return False

def _admin_authorized(prompt="Administrator password: "):
    if not logged_in or not is_admin_account(current_user):
        notify("Administrator account required", "error"); return False
    try: cfg=_admin_config_read()
    except Exception as exc:
        notify(str(exc),"error"); return False
    if not cfg.get("password_hash"):
        notify("Admin password is not configured. Set it in Settings > Administrator.","warning"); return False
    try: entered=input(prompt)
    except (EOFError,KeyboardInterrupt): return False
    if not verify_password(entered,cfg.get("password_hash","")):
        notify("Administrator authentication failed", "error"); return False
    return True

def administrator_settings_app():
    """Set up or transfer the single in-app administrator identity."""
    if not logged_in:
        notify(t('login_required'),"warning"); return
    try: cfg=_admin_config_read()
    except Exception as exc:
        notify(str(exc),"error"); return
    header("Administrator settings")
    if not cfg.get("admin_username"):
        _aq_settings_print("No administrator is configured. The first logged-in account to complete setup becomes admin.")
        if input("Claim this account as administrator? (yes/no): ").strip().lower() != "yes": return
        first=input("Set administrator password: ")
        second=input("Repeat password: ")
        if len(first)<8 or first!=second:
            notify("Passwords must match and contain at least 8 characters", "error"); return
        _admin_config_write({"admin_username":current_user,"password_hash":hash_password(first),"updated":datetime.now().isoformat()})
        notify("Administrator configured", "success"); return
    if not _admin_authorized(): return
    _aq_settings_print("1 - Change administrator password\n2 - Transfer admin account\n0 - Back")
    action=input("> ").strip()
    if action=="1":
        first=input("New password (8+ chars): "); second=input("Repeat: ")
        if len(first)<8 or first!=second:
            notify("Passwords must match and contain at least 8 characters", "error"); return
        cfg["password_hash"]=hash_password(first); cfg["updated"]=datetime.now().isoformat(); _admin_config_write(cfg)
        notify("Administrator password changed", "success")
    elif action=="2":
        names=get_all_users(); target=input("Existing account name: ").strip()
        match=next((u for u in names if u.casefold()==target.casefold()),None)
        if not match: notify("Account not found", "error"); return
        cfg["admin_username"]=match; cfg["updated"]=datetime.now().isoformat(); _admin_config_write(cfg)
        notify("Administrator account transferred", "success")

def _notification_path():
    base=_user_home() if logged_in else AIRQ_ROOT
    # Authenticated local archive for a signed-in user; guest archive remains legacy .airq.
    name = "notifications.cairq" if logged_in and current_user else "notifications.airq"
    return os.path.join(base, name)

def _load_notifications():
    path = _notification_path()
    if logged_in and current_user and not os.path.exists(path):
        legacy = os.path.join(_user_home(), "notifications.airq")
        if os.path.exists(legacy):
            old = load_airq_file(legacy)
            if isinstance(old, list):
                # Keep the original .airq as a rollback copy; only switch after verified save.
                save_airq_file(path, old)
    data=load_airq_file(path) or []
    return data if isinstance(data,list) else []

def push_notification(message, severity="info"):
    """Persist unique system-impact notifications; the UI archive marks them read."""
    try:
        items=_load_notifications()
        key=str(message).strip()
        if not key or any(n.get("message")==key and not n.get("read",False) for n in items if isinstance(n,dict)): return
        items.append({"message":key,"severity":severity,"date":datetime.now().isoformat(timespec="seconds"),"read":False})
        save_airq_file(_notification_path(),items[-500:])
    except Exception as exc: add_log("WARNING",f"Notification persistence failed: {exc}")

def notification_center():
    items=_load_notifications(); header("Notifications archive")
    unread=sum(1 for n in items if isinstance(n,dict) and not n.get("read",False))
    print(f"Unread: {unread}\n")
    for i,n in enumerate(items[-100:],1):
        if isinstance(n,dict): print(f"{i:>3}. {n.get('date','')}  {n.get('message','')}")
    if items:
        for n in items:
            if isinstance(n,dict): n["read"]=True
        save_airq_file(_notification_path(),items)
        print("\nAll displayed notifications marked as read.")
    input(t("press_enter"))

def _safe_expression(expr, ans=0, mem=0):
    """Bounded AST evaluator: no eval(), attributes, indexing, or arbitrary code execution."""
    import operator as _op
    expr=str(expr).strip()
    if not expr or len(expr)>512: raise ValueError("Expression is empty or too long")
    expr=re.sub(r"\bans\b", f"({ans})", expr, flags=re.I)
    expr=re.sub(r"\bmem\b", f"({mem})", expr, flags=re.I)
    functions={
      "sqrt":math.sqrt,"root":lambda x,n=2: x**(1/n), "sin":math.sin,"cos":math.cos,"tan":math.tan,
      "asin":math.asin,"acos":math.acos,"atan":math.atan,"atan2":math.atan2,
      "sinh":math.sinh,"cosh":math.cosh,"tanh":math.tanh,"asinh":math.asinh,"acosh":math.acosh,"atanh":math.atanh,
      "sec":lambda x:1/math.cos(x),"csc":lambda x:1/math.sin(x),"cot":lambda x:1/math.tan(x),
      "log":math.log,"log10":math.log10,"log2":math.log2,"ln":math.log,"exp":math.exp,
      "pow":pow,"pow10":lambda x:10**x,"pow2":lambda x:2**x,
      "abs":abs,"round":round,"floor":math.floor,"ceil":math.ceil,"trunc":math.trunc,
      "factorial":math.factorial,"subfactorial":lambda n: sum((-1)**k*math.factorial(int(n))/math.factorial(k) for k in range(int(n)+1)) if isinstance(n,(int,float)) and int(n)==n and 0<=n<=170 else (_ for _ in ()).throw(ValueError("subfactorial requires integer 0..170")),
      "degrees":math.degrees,"radians":math.radians,"min":min,"max":max,
      "bin":lambda x:bin(int(x)),"oct":lambda x:oct(int(x)),"hex":lambda x:hex(int(x)),
      "base":lambda x,b: (format(int(x),"b") if int(b)==2 else format(int(x),"o") if int(b)==8 else format(int(x),"x") if int(b)==16 else _base_format(int(x),int(b)))
    }
    constants={"pi":math.pi,"e":math.e,"tau":math.tau,"i":1j,"ans":ans,"mem":mem}
    binops={ast.Add:_op.add,ast.Sub:_op.sub,ast.Mult:_op.mul,ast.Div:_op.truediv,ast.FloorDiv:_op.floordiv,ast.Mod:_op.mod,ast.Pow:_op.pow}
    unops={ast.UAdd:_op.pos,ast.USub:_op.neg}
    tree=ast.parse(expr,mode="eval")
    if sum(1 for _ in ast.walk(tree))>128: raise ValueError("Expression too complex")
    def visit(node):
        if isinstance(node,ast.Expression): return visit(node.body)
        if isinstance(node,ast.Constant) and type(node.value) in (int,float,complex):
            if isinstance(node.value,int) and node.value.bit_length()>4096: raise ValueError("Integer too large")
            return node.value
        if isinstance(node,ast.Name) and node.id in constants: return constants[node.id]
        if isinstance(node,ast.BinOp) and type(node.op) in binops:
            a,b=visit(node.left),visit(node.right)
            if isinstance(node.op,ast.Pow) and (abs(b)>1000 or (isinstance(a,(int,float)) and abs(a)>1e100)): raise ValueError("Exponent out of safe range")
            value=binops[type(node.op)](a,b)
            if isinstance(value,int) and value.bit_length()>8192: raise ValueError("Result too large")
            if isinstance(value,(float,complex)) and (abs(value.real if isinstance(value,complex) else value)>1e300): raise ValueError("Result out of range")
            return value
        if isinstance(node,ast.UnaryOp) and type(node.op) in unops: return unops[type(node.op)](visit(node.operand))
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in functions and not node.keywords and len(node.args)<=3:
            return functions[node.func.id](*(visit(a) for a in node.args))
        raise ValueError("Unsupported expression syntax")
    return visit(tree)

def _base_format(value, base):
    if not 2<=base<=36: raise ValueError("Base must be 2..36")
    digits="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"; sign="-" if value<0 else ""; value=abs(value)
    if value==0:return "0"
    out=""
    while value: value,r=divmod(value,base); out=digits[r]+out
    return sign+out


def get_animation_delay(base_delay=0.1):
    """
    Задержка анимации с учётом настроек.
    - animations_enabled OFF → 0 (без анимаций)
    - cpu_clock влияет на скорость
    - energy reduce_animations → 0
    """
    if not animations_enabled:
        return 0
    
    # Энергосбережение отключает анимации
    if _energy_settings_cache and _energy_settings_cache.get('reduce_animations'):
        return 0
    
    multiplier = {
        "overclock": 0.5,    # быстрее в 2 раза
        "normal": 1.0,
        "underclock": 2.0    # медленнее в 2 раза
    }.get(cpu_clock, 1.0)
    
    return base_delay * multiplier


def play_sound(sound_type="beep"):
    """ASCII-звук через bell. Работает только если sound_enabled."""
    if not sound_enabled:
        return
    sounds = {
        "beep": "\a",
        "notify": "\a",
        "error": "\a\a",
        "success": "\a",
    }
    try:
        sys.stdout.write(sounds.get(sound_type, "\a"))
        sys.stdout.flush()
    except:
        pass


def get_system_time():
    """Текущее время с учётом system_time_offset из настроек."""
    return datetime.now() + timedelta(seconds=system_time_offset)


def debug_print(msg):
    """Вывод только в режиме debug_mode."""
    if debug_mode:
        print(f"{DARK_GRAY}[DEBUG] {msg}{RESET}")


def _strip_ansi(text):
    """Убрать ANSI-коды для подсчёта реальной длины строки."""
    return re.sub(r'\033\[[0-9;]*m', '', text)


def progress_bar(current, total, width=30, label="", show_percent=True):
    """Красивый прогресс-бар с учётом темы."""
    colors = get_theme_colors()
    percent = (current / total) if total else 0
    percent = max(0.0, min(1.0, percent))
    filled = int(width * percent)
    
    bar = f"{colors['accent']}{'█' * filled}{DIM}{'░' * (width - filled)}{RESET}"
    
    pct_str = f" {percent*100:5.1f}%" if show_percent else ""
    lbl = f"{label} " if label else ""
    
    sys.stdout.write(f"\r  {lbl}[{bar}]{pct_str}")
    sys.stdout.flush()
    
    if current >= total:
        print()


def spinner(text, duration=1.5):
    """Анимированный спиннер (уважает animations_enabled)."""
    if not animations_enabled or get_animation_delay(0.1) == 0:
        print(f"  {CYAN}●{RESET} {text}")
        return
    
    frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    colors = get_theme_colors()
    end = time.time() + duration
    i = 0
    try:
        while time.time() < end:
            sys.stdout.write(f"\r  {colors['primary']}{frames[i % len(frames)]}{RESET} {text}")
            sys.stdout.flush()
            time.sleep(0.08)
            i += 1
    except:
        pass
    sys.stdout.write(f"\r  {GREEN}✓{RESET} {text}\n")
    sys.stdout.flush()


def animated_header(title):
    """Заголовок с эффектом печати (если анимации включены)."""
    clear_screen()
    colors = get_theme_colors()
    width = 50
    
    print(f"{colors['primary']}╔{'═' * width}╗{RESET}")
    
    delay = get_animation_delay(0.006)
    centered = title.center(width - 2)
    
    if delay > 0:
        sys.stdout.write(f"{colors['primary']}║{RESET} {BOLD}")
        sys.stdout.flush()
        for ch in centered:
            sys.stdout.write(ch)
            sys.stdout.flush()
            time.sleep(delay)
        print(f"{RESET} {colors['primary']}║{RESET}")
    else:
        print(f"{colors['primary']}║{RESET} {BOLD}{centered}{RESET} {colors['primary']}║{RESET}")
    
    print(f"{colors['primary']}╚{'═' * width}╝{RESET}")
    print()


def draw_panel(title, lines, width=52):
    """Красивая панель с рамкой и заголовком."""
    colors = get_theme_colors()
    c = colors['primary']
    
    title_len = len(_strip_ansi(title))
    print(f"{c}╭─ {BOLD}{title}{RESET} {c}{'─' * max(0, width - title_len - 4)}╮{RESET}")
    
    for line in lines:
        clean_len = len(_strip_ansi(line))
        padding = max(0, width - clean_len - 2)
        print(f"{c}│{RESET} {line}{' ' * padding} {c}│{RESET}")
    
    print(f"{c}╰{'─' * width}╯{RESET}")


def render_status_bar():
    """Компактный статус-бар с системной инфой."""
    colors = get_theme_colors()
    
    try:
        # Лёгкие метрики (без тяжёлого get_system_stats)
        time_str = get_system_time().strftime("%H:%M:%S")
        proc_count = len(system_processes) + len(running_processes)
        
        aq_pct = (AQ_MEMORY_USED / AQ_MEMORY_LIMIT * 100) if AQ_MEMORY_LIMIT else 0
        mem_color = GREEN if aq_pct < 50 else (YELLOW if aq_pct < 80 else RED_TEXT)
        
        srv = f"{GREEN}⚡{RESET}" if _aq_network_id() else f"{DIM}○{RESET}"
        usr = current_user if logged_in else "guest"
        
        c = colors['primary']
        bar = (f"{c}┤{RESET} 🕐 {time_str} {c}│{RESET} "
               f"👤 {usr} {c}│{RESET} "
               f"💾 {mem_color}{aq_pct:.0f}%{RESET} {c}│{RESET} "
               f"⚙ {proc_count} {c}│{RESET} {srv} {c}├{RESET}")
        print(bar)
    except:
        pass


# ═══════════════════════════════════════════════════════════════
# ЖИВЫЕ ПРОЦЕССЫ — класс AQProcess
# ═══════════════════════════════════════════════════════════════

class AQProcess:
    """Живой процесс AirQuantinum с изменяющимися метриками."""
    __slots__ = ('pid', 'name', 'type', 'status', 'started',
                 'cpu', 'memory', '_base_cpu', '_base_mem')
    
    def __init__(self, pid, name, ptype="user"):
        self.pid = pid
        self.name = name
        self.type = ptype
        self.status = "running"
        self.started = datetime.now()
        self._base_cpu = {"system": 1.0, "app": 2.0,
                          "custom_app": 1.5, "user": 0.5}.get(ptype, 0.5)
        self._base_mem = {"system": 20.0, "app": 15.0,
                          "custom_app": 10.0, "user": 5.0}.get(ptype, 5.0)
        self.cpu = self._base_cpu
        self.memory = self._base_mem
    
    def tick(self):
        """Обновить метрики — процесс 'дышит'."""
        variation = random.uniform(-0.3, 0.6)
        self.cpu = max(0.1, self._base_cpu + variation)
        # Память медленно растёт (имитация утечек)
        uptime = (datetime.now() - self.started).total_seconds()
        self.memory = min(100.0, self._base_mem + uptime * 0.002)
    
    def uptime_seconds(self):
        return (datetime.now() - self.started).total_seconds()
    
    def to_dict(self):
        return {
            "pid": self.pid,
            "name": self.name,
            "type": self.type,
            "status": self.status,
            "started": self.started.isoformat(),
            "cpu": round(self.cpu, 1),
            "memory": round(self.memory, 1),
        }
# ==================== TIMEOUT & BSOD ====================
APP_TIMEOUT_MIN = 10
APP_TIMEOUT_MAX = 30
last_activity_time = None
timeout_enabled = True

# ==================== AUTO LOGIN ====================
LAST_USER_FILE = "last_user.airq"
auto_login_enabled = True
# ==================== MUSIC & GALLERY ====================
AIRQ_MUSIC = os.path.join("music")
current_playlist = []
music_playing = False
current_track_index = 0

# ==================== CHATBOT ====================
chatbot_history = []
CHATBOT_ENABLED = True

# ==================== LOCAL-FIRST ACCOUNT STATE ====================
current_user = None
logged_in = False
session_token = None
online_status = "offline"
account_type = "local"

# ==================== ПУТИ ФАЙЛОВОЙ СИСТЕМЫ (60 директорий) ====================
AIRQ_ROOT = os.path.expanduser("~/.airquantinum")

# ── Системные ──
AIRQ_SYSTEM = os.path.join(AIRQ_ROOT, "system")
AIRQ_SYSTEM_BIN = os.path.join(AIRQ_SYSTEM, "bin")
AIRQ_SYSTEM_LIB = os.path.join(AIRQ_SYSTEM, "lib")
AIRQ_SYSTEM_DRIVERS = os.path.join(AIRQ_SYSTEM, "drivers")
AIRQ_SYSTEM_KERNEL = os.path.join(AIRQ_SYSTEM, "kernel")
AIRQ_SYSTEM_SERVICES = os.path.join(AIRQ_SYSTEM, "services")
AIRQ_SYSTEM_REGISTRY = os.path.join(AIRQ_SYSTEM, "registry")
AIRQ_SYSTEM_FONTS = os.path.join(AIRQ_SYSTEM, "fonts")
AIRQ_SYSTEM_LOCALE = os.path.join(AIRQ_SYSTEM, "locale")

# ── Конфигурация ──
AIRQ_CONFIG = os.path.join(AIRQ_ROOT, "config")
AIRQ_CONFIG_BIOS = os.path.join(AIRQ_CONFIG, "bios")
AIRQ_CONFIG_NETWORK = os.path.join(AIRQ_CONFIG, "network")
AIRQ_CONFIG_SECURITY = os.path.join(AIRQ_CONFIG, "security")
AIRQ_CONFIG_THEMES = os.path.join(AIRQ_CONFIG, "themes")
AIRQ_CONFIG_STARTUP = os.path.join(AIRQ_CONFIG, "startup")

# ── Данные ──
AIRQ_DATA = os.path.join(AIRQ_ROOT, "data")
AIRQ_DATA_CONTACTS = os.path.join(AIRQ_DATA, "contacts")
AIRQ_DATA_NOTES = os.path.join(AIRQ_DATA, "notes")
AIRQ_DATA_PASSWORDS = os.path.join(AIRQ_DATA, "passwords")
AIRQ_DATA_TASKS = os.path.join(AIRQ_DATA, "tasks")
AIRQ_DATA_BOOKMARKS = os.path.join(AIRQ_DATA, "bookmarks")
AIRQ_DATA_HISTORY = os.path.join(AIRQ_DATA, "history")

# ── Пользователи ──
AIRQ_USERS = os.path.join(AIRQ_ROOT, "users")

# ── Приложения ──
AIRQ_APPS = os.path.join(AIRQ_ROOT, "apps")
AIRQ_APPS_INSTALLED = os.path.join(AIRQ_APPS, "installed")
AIRQ_APPS_CUSTOM = os.path.join(AIRQ_APPS, "custom")
AIRQ_APPS_CACHE = os.path.join(AIRQ_APPS, "cache")
AIRQ_APPS_SANDBOX = os.path.join(AIRQ_APPS, "sandbox")

# ── Магазин ──
AIRQ_STORE = os.path.join(AIRQ_ROOT, "store")
AIRQ_STORE_DOWNLOADS = os.path.join(AIRQ_STORE, "downloads")
AIRQ_STORE_REVIEWS = os.path.join(AIRQ_STORE, "reviews")

# ── Сообщения ──
AIRQ_MESSAGES = os.path.join(AIRQ_ROOT, "messages")
AIRQ_MESSAGES_INBOX = os.path.join(AIRQ_MESSAGES, "inbox")
AIRQ_MESSAGES_SENT = os.path.join(AIRQ_MESSAGES, "sent")
AIRQ_MESSAGES_GROUPS = os.path.join(AIRQ_MESSAGES, "groups")
AIRQ_MESSAGES_ARCHIVE = os.path.join(AIRQ_MESSAGES, "archive")

# ── Медиа ──
AIRQ_MEDIA = os.path.join(AIRQ_ROOT, "media")
AIRQ_GALLERY = os.path.join(AIRQ_MEDIA, "gallery")
AIRQ_MUSIC = os.path.join(AIRQ_MEDIA, "music")
AIRQ_VIDEOS = os.path.join(AIRQ_MEDIA, "videos")
AIRQ_DOCUMENTS = os.path.join(AIRQ_MEDIA, "documents")
AIRQ_SCREENSHOTS = os.path.join(AIRQ_MEDIA, "screenshots")

# ── Сеть ──
AIRQ_SERVERS = os.path.join(AIRQ_ROOT, "servers")
AIRQ_SERVERS_CACHE = os.path.join(AIRQ_SERVERS, "cache")
AIRQ_SERVERS_KEYS = os.path.join(AIRQ_SERVERS, "keys")

# ── Игры ──
AIRQ_GAMES = os.path.join(AIRQ_ROOT, "games")
AIRQ_GAMES_SAVES = os.path.join(AIRQ_GAMES, "saves")
AIRQ_GAMES_SCORES = os.path.join(AIRQ_GAMES, "scores")
AIRQ_LEADERBOARDS = os.path.join(AIRQ_GAMES, "leaderboards")

# ── Логи и диагностика ──
AIRQ_LOGS = os.path.join(AIRQ_ROOT, "logs")
AIRQ_LOGS_SYSTEM = os.path.join(AIRQ_LOGS, "system")
AIRQ_LOGS_APPS = os.path.join(AIRQ_LOGS, "apps")
AIRQ_LOGS_SECURITY = os.path.join(AIRQ_LOGS, "security")
AIRQ_LOGS_NETWORK = os.path.join(AIRQ_LOGS, "network")
AIRQ_LOGS_CRASH = os.path.join(AIRQ_LOGS, "crash")

# ── Обновления и бэкапы ──
AIRQ_UPDATES = os.path.join(AIRQ_ROOT, "updates")
AIRQ_BACKUPS = os.path.join(AIRQ_ROOT, "backups")
AIRQ_BACKUPS_AUTO = os.path.join(AIRQ_BACKUPS, "auto")
AIRQ_BACKUPS_MANUAL = os.path.join(AIRQ_BACKUPS, "manual")

# ── Временные и обмен ──
AIRQ_TEMP = os.path.join(AIRQ_ROOT, "temp")
AIRQ_EXPORT = os.path.join(AIRQ_ROOT, "export")
AIRQ_IMPORT = os.path.join(AIRQ_ROOT, "import")
AIRQ_CLIPBOARD = os.path.join(AIRQ_ROOT, "clipboard")

# ── Процессы ──
AIRQ_PROCESSES = os.path.join(AIRQ_ROOT, "processes")
AIRQ_PROCESSES_RUNNING = os.path.join(AIRQ_PROCESSES, "running")
AIRQ_PROCESSES_HISTORY = os.path.join(AIRQ_PROCESSES, "history")
# === AirQuantinum Config Paths ===
AIRQ_CONFIG = os.path.join(AIRQ_ROOT, "config")
AIRQ_CONFIG_SYSTEM = os.path.join(AIRQ_CONFIG, "system")
AIRQ_CONFIG_USER = os.path.join(AIRQ_CONFIG, "user")
AIRQ_CONFIG_APPS = os.path.join(AIRQ_CONFIG, "apps")

# === AirQuantinum Backups ===
AIRQ_BACKUPS = os.path.join(AIRQ_ROOT, "backups")
AIRQ_BACKUPS_AUTO = os.path.join(AIRQ_BACKUPS, "auto")
AIRQ_BACKUPS_MANUAL = os.path.join(AIRQ_BACKUPS, "manual")

# === AirQuantinum Cache ===
AIRQ_APPS_CACHE = os.path.join(AIRQ_ROOT, "cache", "apps")
AIRQ_SERVERS_CACHE = os.path.join(AIRQ_ROOT, "cache", "servers")
AIRQ_CLIPBOARD = os.path.join(AIRQ_ROOT, "cache", "clipboard")

# === AirQuantinum Logs ===
AIRQ_LOGS = os.path.join(AIRQ_ROOT, "logs")
AIRQ_LOGS_SYSTEM = os.path.join(AIRQ_LOGS, "system")
AIRQ_LOGS_APPS = os.path.join(AIRQ_LOGS, "apps")
AIRQ_LOGS_SECURITY = os.path.join(AIRQ_LOGS, "security")
AIRQ_LOGS_NETWORK = os.path.join(AIRQ_LOGS, "network")

# === AirQuantinum System ===
AIRQ_SYSTEM_DRIVERS = os.path.join(AIRQ_ROOT, "system", "drivers")
AIRQ_TEMP = os.path.join(AIRQ_ROOT, "temp")
AIRQ_EXPORT = os.path.join(AIRQ_ROOT, "export")

# Список всех директорий для создания


# Создать все директории при старте

# ── Полный список для инициализации ──
ALL_DIRECTORIES = [
    AIRQ_ROOT,AIRQ_ROOT, AIRQ_USERS,
    AIRQ_CONFIG, AIRQ_CONFIG_SYSTEM, AIRQ_CONFIG_USER, AIRQ_CONFIG_APPS,
    AIRQ_BACKUPS, AIRQ_BACKUPS_AUTO, AIRQ_BACKUPS_MANUAL,
    AIRQ_APPS_CACHE, AIRQ_SERVERS_CACHE, AIRQ_CLIPBOARD,
    AIRQ_LOGS, AIRQ_LOGS_SYSTEM, AIRQ_LOGS_APPS, AIRQ_LOGS_SECURITY, AIRQ_LOGS_NETWORK,
    AIRQ_SYSTEM_DRIVERS, AIRQ_TEMP, AIRQ_EXPORT,
    AIRQ_SYSTEM, AIRQ_SYSTEM_BIN, AIRQ_SYSTEM_LIB, AIRQ_SYSTEM_DRIVERS,
    AIRQ_SYSTEM_KERNEL, AIRQ_SYSTEM_SERVICES, AIRQ_SYSTEM_REGISTRY,
    AIRQ_SYSTEM_FONTS, AIRQ_SYSTEM_LOCALE,
    AIRQ_CONFIG, AIRQ_CONFIG_BIOS, AIRQ_CONFIG_NETWORK,
    AIRQ_CONFIG_SECURITY, AIRQ_CONFIG_THEMES, AIRQ_CONFIG_STARTUP,
    AIRQ_DATA, AIRQ_DATA_CONTACTS, AIRQ_DATA_NOTES,
    AIRQ_DATA_PASSWORDS, AIRQ_DATA_TASKS, AIRQ_DATA_BOOKMARKS,
    AIRQ_DATA_HISTORY,
    AIRQ_USERS,
    AIRQ_APPS, AIRQ_APPS_INSTALLED, AIRQ_APPS_CUSTOM,
    AIRQ_APPS_CACHE, AIRQ_APPS_SANDBOX,
    AIRQ_STORE, AIRQ_STORE_DOWNLOADS, AIRQ_STORE_REVIEWS,
    AIRQ_MESSAGES, AIRQ_MESSAGES_INBOX, AIRQ_MESSAGES_SENT,
    AIRQ_MESSAGES_GROUPS, AIRQ_MESSAGES_ARCHIVE,
    AIRQ_MEDIA, AIRQ_GALLERY, AIRQ_MUSIC, AIRQ_VIDEOS,
    AIRQ_DOCUMENTS, AIRQ_SCREENSHOTS,
    AIRQ_SERVERS, AIRQ_SERVERS_CACHE, AIRQ_SERVERS_KEYS,
    AIRQ_GAMES, AIRQ_GAMES_SAVES, AIRQ_GAMES_SCORES, AIRQ_LEADERBOARDS,
    AIRQ_LOGS, AIRQ_LOGS_SYSTEM, AIRQ_LOGS_APPS,
    AIRQ_LOGS_SECURITY, AIRQ_LOGS_NETWORK, AIRQ_LOGS_CRASH,
    AIRQ_UPDATES,
    AIRQ_BACKUPS, AIRQ_BACKUPS_AUTO, AIRQ_BACKUPS_MANUAL,
    AIRQ_TEMP, AIRQ_EXPORT, AIRQ_IMPORT, AIRQ_CLIPBOARD,
    AIRQ_PROCESSES, AIRQ_PROCESSES_RUNNING, AIRQ_PROCESSES_HISTORY,
]
for _dir in ALL_DIRECTORIES:
    try:
        os.makedirs(_dir, exist_ok=True)
    except Exception as e:
        pass
# ==================== СИСТЕМНЫЕ ПРОЦЕССЫ ====================
running_processes = {}
process_id_counter = 1000
system_uptime_start = None

system_processes = {
    "kernel": {"pid": 1, "name": "airq_kernel", "status": "running", "cpu": 0.5, "memory": 15.0},
    "init": {"pid": 2, "name": "airq_init", "status": "running", "cpu": 0.1, "memory": 5.0},
    "filesystem": {"pid": 3, "name": "airq_fs", "status": "running", "cpu": 0.3, "memory": 10.0},
    "network": {"pid": 4, "name": "airq_network", "status": "running", "cpu": 0.2, "memory": 8.0},
    "display": {"pid": 5, "name": "airq_display", "status": "running", "cpu": 1.0, "memory": 20.0},
    "AIRQ_PROCESSING": {"pid": 6, "name": "airq_processing", "status": "running", "cpu": 2.0, "memory": 50.0},
}

# ==================== ДАННЫЕ ====================
system_logs = []
leaderboards = {}
custom_apps = {}
users_db = {}
# ==================== REAL SYSTEM METRICS ====================
try:
    import psutil # type: ignore
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    

def get_real_cpu_usage():
    add_log("INFO","Scanning CPU metrics... [3019]")
    """Реальная загрузка CPU"""
    if PSUTIL_AVAILABLE:
        add_log("SUCCESS","Scanned CPU metrics successfully! [4026]")
        return psutil.cpu_percent(interval=0.1)
    
    # Fallback: считаем через time
    try:
        add_log("WARNING","PSUTIL is not available (cpu) [2009]")
        add_log("INFO","Scanning with time [3020]")
        if hasattr(os, 'getloadavg'):
            load = os.getloadavg()[0]
            cpu_count = os.cpu_count() or 1
            return min(100.0, (load / cpu_count) * 100)
    except:
        add_log("ERROR","Cant scan CPU metrics [1056]")
    
    return 0.0

def get_real_memory_info():
    """Реальная информация о памяти системы"""
    if PSUTIL_AVAILABLE:
        mem = psutil.virtual_memory()
        add_log("SUCCESS","Got memory info successfully! [4027]")
        return {
            "total": mem.total,
            "available": mem.available,
            "used": mem.used,
            "free": mem.free,
            "percent": mem.percent
        }
    
    # Linux fallback
    try:
        add_log("WARNING","PSUTIL is not available (mem) [2009]")
        add_log("INFO","Getting info with Linux fallback... [3021]")
        with open('/proc/meminfo', 'r') as f:
            meminfo = {}
            for line in f:
                parts = line.split(':')
                if len(parts) == 2:
                    key = parts[0].strip()
                    value = parts[1].strip().split()[0]
                    meminfo[key] = int(value) * 1024
            
            total = meminfo.get('MemTotal', 0)
            available = meminfo.get('MemAvailable', meminfo.get('MemFree', 0))
            used = total - available
            return {
                "total": total,
                "available": available,
                "used": used,
                "free": available,
                "percent": (used / total * 100) if total > 0 else 0
            }
    except:
        add_log("ERROR","Cannot find memory info [1057]")
    
    return {"total": 0, "available": 0, "used": 0, "free": 0, "percent": 0}

def get_real_disk_info(path=None):
    """Реальная информация о диске"""
    target_path = path or AIRQ_ROOT
    add_log("INFO","Getting info about disk... [3022]")
    try:
        
        usage = shutil.disk_usage(target_path)
        add_log("SUCCESS","Disk usage updated. [4028]")
        return {
            "total": usage.total,
            "used": usage.used,
            "free": usage.free,
            "percent": (usage.used / usage.total * 100) if usage.total > 0 else 0
        }
        
    except:
        add_log("ERROR","No disk info [1058]")
        return {"total": 0, "used": 0, "free": 0, "percent": 0}

def get_real_network_info():
    """Реальная информация о сети"""
    info = {
        "hostname": "airquantinum-host",
        "local_ip": "127.0.0.1",
        "interfaces": [],
        "connections": 0
    }
    add_log("INFO","Getting network info... [3023]")
    try:
        info["hostname"] = socket.gethostname()
        info["local_ip"] = socket.gethostbyname(info["hostname"])
        add_log("SUCCESS","Network info updated. [4029]")
    except:
        add_log("ERROR","No network info [1059]")
    add_log("INFO","Trying to get advanced network info... [3024]")
    if PSUTIL_AVAILABLE:
        try:
            nets = psutil.net_if_addrs()
            for iface, addrs in nets.items():
                for addr in addrs:
                    if addr.family == socket.AF_INET:
                        info["interfaces"].append({
                            "name": iface,
                            "ip": addr.address,
                            "netmask": addr.netmask
                        })
            
            info["connections"] = len(psutil.net_connections())
        except:
            add_log("WARNING","PSUTIL is not available (network) [2009]")
            add_log("ERROR","No advanced network info [1060]")
    
    return info

def get_real_processes():
    """Реальные процессы системы"""
    procs = []
    add_log("INFO","Trying to get system processes... [3024]")
    
    try:
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                add_log("INFO",f"Scanning [{proc}]... [3025]")
                try:
                    procs.append({
                        "pid": proc.info['pid'],
                        "name": proc.info['name'],
                        "cpu": proc.info['cpu_percent'] or 0.0,
                        "memory": proc.info['memory_percent'] or 0.0,
                        "type": "system" if proc.info['pid'] < 1000 else "user"
                    })
                    add_log("NORMAL","Found process. [5002]")
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    add_log("NORMAL","Denied process. [5001]")
                    continue
    except:
            add_log("WARNING","PSUTIL is not available (processes) [2009]")
            add_log("ERROR","No processes [1061]")
    return procs

def get_real_uptime_seconds():
    """Реальный uptime системы"""
    
    try:
            add_log("SUCCESS","Uptime updated. [4030]")
            return int(time.time() - psutil.boot_time())
    except:
            add_log("WARNING","PSUTIL is not available (uptime) [2009]")
    
    try:
        with open('/proc/uptime', 'r') as f:
            return int(float(f.readline().split()[0]))
    except:
        add_log("ERROR","No uptime [1062]")
    
    # AirQuantinum uptime
    if system_uptime_start:
        add_log("NORMAL","uptime_start [5003]")
        return int((datetime.now() - system_uptime_start).total_seconds())
    return 0

def get_real_cpu_info():
    """Реальная информация о процессоре"""
    info = {
        "name": platform.processor() or "Unknown CPU",
        "cores": os.cpu_count() or 1,
        "architecture": platform.machine(),
        "frequency": 0
    }
    
    
    try:
            freq = psutil.cpu_freq()
            if freq:
                info["frequency"] = int(freq.current)
    except:
        add_log("WARNING","PSUTIL is not available (uptime) [2009]")
        add_log("ERROR","Cannot update frequency [1063]")
    
    return info
# ==================== CHANGELOG ====================
CHANGELOG = {
    # ДОБАВИТЬ В КОНЕЦ CHANGELOG:
    "1.42": {
        "date": "2026-04-15",
        "codename": "Expanded Directory Edition",
        "changes": [
            "📁 NEW: Full 60-directory filesystem hierarchy",
            "🗂️ NEW: System directories (bin, lib, drivers, kernel, services, registry, fonts, locale)",
            "⚙️ NEW: Config directories (bios, network, security, themes, startup)",
            "📊 NEW: Data directories (contacts, notes, passwords, tasks, bookmarks, history)",
            "📱 NEW: App directories (installed, custom, cache, sandbox)",
            "💬 NEW: Message directories (inbox, sent, groups, archive)",
            "🎵 NEW: Media directories (gallery, music, videos, documents, screenshots)",
            "🎮 NEW: Game directories (saves, scores, leaderboards)",
            "📋 NEW: Log directories (system, apps, security, network, crash)",
            "💾 NEW: Backup directories (auto, manual)",
            "🔧 IMPROVED: All settings now persist to JSON config files",
            "🔧 IMPROVED: BIOS settings save/load from config/bios/bios.json",
            "🔧 IMPROVED: Security settings save/load from config/security/security.json",
            "🔧 IMPROVED: Registry is a real JSON file in system/registry/",
            "🔧 IMPROVED: Startup manager uses config/startup/startup.json",
            "🔧 IMPROVED: Trusted apps stored in security config (not user data)",
            "📝 IMPROVED: Logs written to categorized log files by date",
            "💥 NEW: Crash logs saved to logs/crash/ with full traceback",
            "👤 IMPROVED: User accounts get 22 subdirectories on creation",
            "🛡️ IMPROVED: All stub/demo settings replaced with working file-backed config",
            "🔄 IMPROVED: Factory reset properly cleans all 60 directories",
            "📊 NEW: Filesystem health check in diagnostics",
        ]
    },
    "1.41": {
        "date": "2026-02-20",
        "codename": "Turner Edition Plus",
        "changes": [
            "🔧 NEW: Applications in store now use unique IDs for reliable access",
            "🌐 NEW: Enhanced translation dictionary with comprehensive system messages",
            "💾 NEW: Real memory management system with configurable limits (512KB/1MB/2MB/4MB/custom)",
            "📊 NEW: Disk space monitoring and memory usage tracking",
            "⚙️ NEW: Memory settings in Advanced Configuration menu",
            "🛡️ NEW: Memory protection prevents operations when insufficient space available",
            "🔄 IMPROVED: All demo functions and variables replaced with real implementations",
            "🔧 IMPROVED: Filesystem initialization includes accurate size calculation",
            "📈 NEW: Memory usage statistics in System Info",
            "💾 NEW: Automatic memory configuration saving and loading",
            "⚠️ NEW: Memory error handling with user-friendly notifications",
            "🔧 FIXED: Various stability improvements and bug fixes"
        ]
    },
    "1.4": {
        "date": "2026-02-15",
        "codename": "Turner Edition",
        "changes": [
            "🔧 NEW: Full BIOS AirQuant 1.05 with advanced configuration options",
            "📱 NEW: 15+ unique system applications (System Cleaner, Registry Editor, Task Scheduler, Firewall Manager, Driver Manager, Disk Defragmenter, System Restore, Performance Monitor, Energy Saver, User Account Control, Network Diagnostics, Startup Manager, File Compressor, Clipboard Manager, Virtual Desktops)",
            "🏪 NEW: 15+ store applications also available in main menu (File Explorer Pro, System Monitor, Network Scanner, Password Manager, NoteSync, CalcPro, Terminal+, ImageViewer, AudioPlayer, PDF Reader, Calendar Pro, Contacts Manager, Backup Tool, Disk Analyzer, Weather Pro, News Reader)",
            "⚙️ NEW: 24+ advanced settings in configuration menu with full localization",
            "🛡️ NEW: Security system for BuildApps with yellow warning screen for suspicious operations",
            "🔵 NEW: Blue Screen of Death (BSOD) for application timeouts (10-30 seconds)",
            "🤖 NEW: AI-powered personalized recommendations system based on user activity",
            "💾 NEW: Trusted apps system for BuildApps (CONFIRM / CONFIRM_DO_NOT_ASK_ABOUT_RUNNING_THIS_APP_AGAIN)",
            "⚡ NEW: System benchmark and performance monitoring tools",
            "🔄 NEW: Factory reset functionality with complete system wipe",
            "🌐 NEW: Enhanced network scanner and local server discovery features",
            "🎨 NEW: Additional theme options and customization settings",
            "📊 NEW: Extended user statistics and analytics dashboard",
            "🔒 NEW: BIOS password protection and comprehensive security settings",
            "⏱️ NEW: Configurable application timeout ranges (5-60 seconds)",
            "💾 NEW: Advanced backup and auto-save options with cloud sync",
            "🔧 IMPROVED: All existing applications connected to unified account system",
            "🛠️ FIXED: Critical security vulnerabilities in BuildApps sandbox environment",
            "🆕 NEW: Complete Russian and English localization for all new features",
            "⚙️ NEW: CPU clock modes (normal/overclock/underclock) with performance impact",
            "🌙 NEW: Time-based intelligent recommendations and smart features",
            "📁 NEW: Enhanced file management with advanced search and batch operations",
            "🎵 NEW: Audio player with playlist support and media library",
            "📰 NEW: News reader with customizable feeds and offline reading",
            "📈 NEW: Disk analyzer with space cleanup and optimization tools"
        ]
    },
    "1.3": {
        "date": "2026-02-15",
        "codename": "Game Edition",
        "changes": [
            "🎮 NEW: 50+ unique games with custom rules",
            "🔨 IMPROVED: BuildApps with sandboxing and preview",
            "🔄 NEW: Update Center scans local files matching 'AirQuantinum X.X *'",
            "🛠️ FIXED: Duplicate function definitions (connect_to_server, ping_server, etc.)",
            "🛠️ FIXED: Secure eval() in calculator and CodeRunner",
            "🆕 NEW: Game categories (Puzzle, Arcade, Strategy, Casino, Word, Logic)",
            "🆕 NEW: Game achievements per genre",
            "🆕 NEW: Game stats dashboard",
        ]
    },
    "1.27": {
        "date": "2026-02-09",
        "codename": "Local Network Edition",
        "changes": [
            "🌐 NEW: Global and Local account system",
            "🌐 NEW: Server connection and selection",
            "🌐 NEW: Multi-server support with ping display",
            "🌐 NEW: Account required for all features",
            "📱 NEW: 30+ terminal commands",
            "📱 NEW: 50+ BuildApps commands",
            "📱 NEW: Extended messenger with groups",
            "📱 NEW: Full gallery with image management",
            "📱 NEW: Import/Export system",
            "📱 NEW: Global leaderboards",
            "🎮 NEW: 10+ new games",
            "🎮 NEW: Game achievements",
            "⚙️ NEW: Extended settings",
            "⚙️ NEW: About & FAQ section",
            "⚙️ NEW: Advanced configuration",
            "🔧 NEW: Success log type (green)",
            "🔧 IMPROVED: All apps connected to account",
            "🔧 IMPROVED: Full translations for BuildApps",
            "🔧 FIXED: Installation bugs",
            "🔧 FIXED: Account sync issues",
            "🔧 REMOVED: All demo/stub functions",
        ]
    },
    "1.25": {
        "date": "2026-02-08",
        "codename": "Net Edition",
        "changes": [
            "🌐 NEW: Account system with login/registration",
            "🌐 NEW: User profiles and data persistence",
            "🌐 NEW: AirQuantinum Store for custom apps",
            "🌐 NEW: BuildApps - create your own applications",
            "🌐 NEW: Messenger for user communication",
            "🌐 NEW: Update Center for system updates",
            "🌐 NEW: Internal process management system",
            "🌐 NEW: AirQuantinum System (.airq files)",
            "📁 IMPROVED: File Manager now uses AirQ filesystem",
            "📱 IMPROVED: All apps significantly expanded",
            "🔧 IMPROVED: Terminal with more commands",
        ]
    },
    "1.2": {
        "date": "2026-02-07",
        "codename": "Phoenix Version",
        "changes": [
            "🆕 Added BIOS system with full configuration",
            "🆕 Added 4-type notification system",
            "🆕 Added theme system (Default/Dark/Light/Matrix)",
            "🆕 Added stopwatch, timer, converter apps",
            "🆕 Added Snake, 2048, Quiz games",
            "🔧 Improved error handling",
        ]
    },
    "1.1": {
        "date": "2026-01-16",
        "codename": "Full Version",
        "changes": [
            "🆕 Initial full release",
            "🆕 Added apps and games",
            "🆕 Added multi-language support",
        ]
    },
    "1.0": {
        "date": "2026-01-09",
        "codename": "Prototype",
        "changes": [
            "🆕 First prototype",
            "🆕 Basic menu system",
        ]
    }
}

# ==================== МАГАЗИН ПРИЛОЖЕНИЙ ====================
# ЗАМЕНИТЬ СУЩЕСТВУЮЩИЙ store_apps НА ЭТОТ ФОРМАТ:
store_apps = {
    "snake_deluxe": {
        "id": "snake_deluxe",
        "name": "Snake Deluxe",
        "version": "1.0",
        "author": "RetroGames", 
        "description": "Classic mathematic game with leaderboards",
        "size": "400 B",
        'data': 400,
        "downloads": 45000,
        "rating": 4.9,
        "category": "Games"
    },
    "buildapps": {
        "id": "buildapps", 
        "name": "BuildApps",
        "version": "2.0",
        "author": "AirQuantinum",
        "description": "Create your own applications with 50+ commands",
        "size": "34 KB",
        'data': 34846,
        "downloads": 15420,
        "rating": 4.8,
        "category": "Development"
    },
    # ДОБАВИТЬ В КОНЕЦ СЛОВАРЯ store_apps:
    "aq_advanced_terminal": {
        "id": "aq_advanced_terminal",
        "name": "AirQuantinum Advanced Terminal",
        "version": "3.5",
        "author": "AirQuantinum Systems",
        "description": "Professional terminal with 200+ commands including Windows, Linux, and AirQuantinum-specific commands",
        "size": "52.8 KB",
        'data': 53229,
        "downloads": 28700,
        "rating": 4.9,
        "category": "Development"
    }
    # ... остальные приложения с полем "id"
}
# ==================== ПЕРЕВОДЫ ====================
TRANSLATIONS = {
    "en": {
        "welcome": "Welcome to AirQuantinum UI",
        "enter_password": "Enter password: ",
        "access_granted": "Access granted. Welcome",
        "incorrect_password": "Incorrect password",
        "back": "Back",
        "restart": "Restart",
        "shutdown": "Shutdown",
        "settings": "Settings",
        "apps": "Apps",
        "games": "Games",
        "utilities": "Utilities",
        "invalid_input": "Invalid input",
        "press_enter": "Press Enter to continue...",
        "exit": "Exit",
        "save": "Save",
        "load": "Load",
        "delete": "Delete",
        "create": "Create",
        "open": "Open",
        "close": "Close",
        "yes": "Yes",
        "no": "No",
        "cancel": "Cancel",
        "confirm": "Confirm",
        "error": "Error",
        "success": "Success",
        "warning": "Warning",
        "info": "Info",
        "loading": "Loading...",
        "profile_settings": "Profile Settings",
        "change_password": "Change Password",
        "change_name": "Change Name",
        "enable_disable_pass": "Enable/Disable Password",
        "password_changed": "Password changed",
        "name_changed": "Name changed",
        "password_enabled": "Password enabled",
        "password_disabled": "Password disabled",
        "time_app": "Time",
        "calculator": "Calculator",
        "terminal": "Terminal",
        "notepad": "Notepad",
        "calendar_app": "Calendar",
        "gallery": "Gallery",
        "file_manager": "File Manager",
        "stopwatch": "Stopwatch",
        "timer": "Timer",
        "converter": "Converter",
        "password_gen": "Password Generator",
        "task_manager": "Task Manager",
        "weather": "Weather",
        "fortune": "Fortune Cookie",
        "language_settings": "Language",
        "theme_settings": "Theme",
        "system_info": "System Info",
        "changelog": "Changelog",
        "system_logs": "System Logs",
        "bios_settings": "BIOS Settings",
        "advanced_settings": "Advanced Settings",
        "server_settings": "Server Settings",
        "about": "About",
        "faq": "FAQ",
        "file_saved": "File saved",
        "file_deleted": "File deleted",
        "file_not_found": "File not found",
        "no_notes": "No notes",
        "import_file": "Import",
        "export_file": "Export",
        "account": "Account",
        "login": "Login",
        "logout": "Logout",
        "register": "Register",
        "username": "Username",
        "profile": "Profile",
        "edit_profile": "Edit Profile",
        "friends": "Friends",
        "add_friend": "Add Friend",
        "remove_friend": "Remove Friend",
        "local_account": "Local Account",
        "global_account": "Local Network Account",
        "account_type": "Account Type",
        "upgrade_to_global": "Upgrade to Global",
        "not_logged_in": "Not logged in",
        "login_required": "Login required",
        "account_created": "Account created",
        "login_success": "Login successful",
        "logged_out": "Logged out",
        "messenger": "Messenger",
        "conversations": "Conversations",
        "new_message": "New Message",
        "no_messages": "No messages",
        "group_chat": "Group Chat",
        "create_group": "Create Group",
        "online_users": "Online Users",
        "search_users": "Search Users",
        "store": "AirQ Store",
        "available_apps": "Available Apps",
        "installed_apps": "Installed Apps",
        "my_apps": "My Apps",
        "install": "Install",
        "uninstall": "Uninstall",
        "search_apps": "Search Apps",
        "categories": "Categories",
        "run_app": "Run App",
        "edit_app": "Edit App",
        "servers": "Servers",
        "select_server": "Select Server",
        "add_server": "Add Server",
        "remove_server": "Remove Server",
        "server_name": "Server Name",
        "connect": "Connect",
        "disconnect": "Disconnect",
        "connected": "Connected",
        "disconnected": "Disconnected",
        "connecting": "Connecting...",
        "connection_failed": "Connection failed",
        "connection_success": "Connected successfully",
        "ping_server": "Ping Server",
        "refresh_servers": "Refresh",
        "leaderboard": "Leaderboard",
        "achievements": "Achievements",
        "update_center": "Update Center",
        "processes": "Processes",
        "terminal_help": "Type 'help' for commands",
        "operation_cancelled": "Operation cancelled",
        "operation_success": "Operation successful",
        "stats": "Statistics",
        "guess_number": "Guess the Number",
        "rock_paper_scissors": "Rock Paper Scissors",
        "hangman": "Hangman",
        "tic_tac_toe": "Tic Tac Toe",
        "dice_game": "Dice Game",
        "coin_flip": "Coin Flip",
        "number_memory": "Number Memory",
        "math_quiz": "Math Quiz",
        "quiz_game": "Quiz",
        "blackjack": "Blackjack",
        "slots": "Slots",
    },
    "ru": {
                "memory_usage": "Использование памяти",
        "allocated_space": "Выделено",
        "used_space": "Использовано",
        "available_space": "Доступно",
        "memory_settings": "Настройки памяти",
        "custom_size": "Свой размер",
        "operation_cancelled_memory": "Отменено: недостаточно памяти",
        "system_tools": "Системные инструменты",
        "system_cleaner": "Очистка системы",
        "disk_defragmenter": "Дефрагментатор диска",
        "system_restore": "Восстановление системы",
        "startup_manager": "Автозагрузка",
        "performance_monitor": "Монитор производительности",
        "task_scheduler": "Планировщик задач",
        "energy_saver": "Энергосбережение",
        "firewall_manager": "Брандмауэр",
        "user_account_control": "Контроль учётных записей",
        "registry_editor": "Редактор реестра",
        "driver_manager": "Драйверы",
        "network_diagnostics": "Диагностика сети",
        "file_compressor": "Архиватор",
        "clipboard_manager": "Буфер обмена",
        "virtual_desktops": "Виртуальные столы",
        "welcome": "Добро пожаловать в AirQuantinum UI",
        "enter_password": "Введите пароль: ",
        "access_granted": "Доступ разрешён. Добро пожаловать",
        "incorrect_password": "Неверный пароль",
        "back": "Назад",
        "restart": "Перезагрузка",
        "shutdown": "Выключение",
        "settings": "Настройки",
        "apps": "Приложения",
        "games": "Игры",
        "utilities": "Утилиты",
        "invalid_input": "Неверный ввод",
        "press_enter": "Нажмите Enter...",
        "exit": "Выход",
        "save": "Сохранить",
        "load": "Загрузить",
        "delete": "Удалить",
        "create": "Создать",
        "open": "Открыть",
        "close": "Закрыть",
        "yes": "Да",
        "no": "Нет",
        "cancel": "Отмена",
        "confirm": "Подтвердить",
        "error": "Ошибка",
        "success": "Успех",
        "warning": "Предупреждение",
        "info": "Информация",
        "loading": "Загрузка...",
        "profile_settings": "Настройки профиля",
        "change_password": "Изменить пароль",
        "change_name": "Изменить имя",
        "enable_disable_pass": "Вкл/Выкл пароль",
        "password_changed": "Пароль изменён",
        "name_changed": "Имя изменено",
        "password_enabled": "Пароль включён",
        "password_disabled": "Пароль выключен",
        "time_app": "Время",
        "calculator": "Калькулятор",
        "terminal": "Терминал",
        "notepad": "Блокнот",
        "calendar_app": "Календарь",
        "gallery": "Галерея",
        "file_manager": "Проводник",
        "stopwatch": "Секундомер",
        "timer": "Таймер",
        "converter": "Конвертер",
        "password_gen": "Генератор паролей",
        "task_manager": "Диспетчер задач",
        "weather": "Погода",
        "fortune": "Печенье удачи",
        "language_settings": "Язык",
        "theme_settings": "Тема",
        "system_info": "Информация о системе",
        "changelog": "История изменений",
        "system_logs": "Системные логи",
        "bios_settings": "Настройки BIOS",
        "advanced_settings": "Расширенные настройки",
        "server_settings": "Настройки сервера",
        "about": "О программе",
        "faq": "Частые вопросы",
        "file_saved": "Файл сохранён",
        "file_deleted": "Файл удалён",
        "file_not_found": "Файл не найден",
        "no_notes": "Нет заметок",
        "import_file": "Импорт",
        "export_file": "Экспорт",
        "account": "Аккаунт",
        "login": "Войти",
        "logout": "Выйти",
        "register": "Регистрация",
        "username": "Имя пользователя",
        "profile": "Профиль",
        "edit_profile": "Редактировать профиль",
        "friends": "Друзья",
        "add_friend": "Добавить друга",
        "remove_friend": "Удалить друга",
        "local_account": "Локальный аккаунт",
        "global_account": "Глобальный аккаунт",
        "account_type": "Тип аккаунта",
        "upgrade_to_global": "Повысить до глобального",
        "not_logged_in": "Не авторизован",
        "login_required": "Требуется авторизация",
        "account_created": "Аккаунт создан",
        "login_success": "Вход выполнен",
        "logged_out": "Выход выполнен",
        "messenger": "Мессенджер",
        "conversations": "Диалоги",
        "new_message": "Новое сообщение",
        "no_messages": "Нет сообщений",
        "group_chat": "Групповой чат",
        "create_group": "Создать группу",
        "online_users": "Пользователи в сети",
        "search_users": "Поиск пользователей",
        "store": "Магазин AirQ",
        "available_apps": "Доступные приложения",
        "installed_apps": "Установленные",
        "my_apps": "Мои приложения",
        "install": "Установить",
        "uninstall": "Удалить",
        "search_apps": "Поиск приложений",
        "categories": "Категории",
        "run_app": "Запустить",
        "edit_app": "Редактировать",
        "servers": "Серверы",
        "select_server": "Выбрать сервер",
        "add_server": "Добавить сервер",
        "remove_server": "Удалить сервер",
        "server_name": "Название сервера",
        "connect": "Подключиться",
        "disconnect": "Отключиться",
        "connected": "Подключено",
        "disconnected": "Отключено",
        "connecting": "Подключение...",
        "connection_failed": "Ошибка подключения",
        "connection_success": "Успешно подключено",
        "ping_server": "Проверить пинг",
        "refresh_servers": "Обновить",
        "leaderboard": "Таблица лидеров",
        "achievements": "Достижения",
        "update_center": "Центр обновлений",
        "processes": "Процессы",
        "terminal_help": "Введите 'help' для справки",
        "operation_cancelled": "Операция отменена",
        "operation_success": "Операция выполнена",
        "stats": "Статистика",
        "guess_number": "Угадай число",
        "rock_paper_scissors": "Камень Ножницы Бумага",
        "hangman": "Виселица",
        "tic_tac_toe": "Крестики-нолики",
        "dice_game": "Кости",
        "coin_flip": "Монетка",
        "number_memory": "Запомни число",
        "math_quiz": "Математика",
        "quiz_game": "Викторина",
        "blackjack": "Блэкджек",
        "slots": "Слоты",
    }
}
# ==================== БАЗОВЫЕ ФУНКЦИИ ====================

def t(key):
    """Получить перевод"""
    return TRANSLATIONS.get(language, TRANSLATIONS["en"]).get(key, key)

def clear_screen():
    """Мягкая очистка — курсор в начало, стереть вниз (без мигания)."""
    sys.stdout.write("\x1b[H\x1b[J")
    sys.stdout.flush()
def print_lines_animated(lines, delay=0.012):
    """Вывод строк с лёгкой задержкой — эффект 'проявления'."""
    d = get_animation_delay(delay)
    for line in lines:
        print(line)
        if d > 0:
            time.sleep(d)
def safe_input(prompt, input_type=str):
    """Безопасный ввод с обработкой ошибок"""
    try:
        user_input = input(prompt)
        if input_type == int:
            return int(user_input) if user_input.strip() else None
        elif input_type == float:
            return float(user_input) if user_input.strip() else None
        return user_input
    except ValueError:
        add_log('ERROR', 'Value error exception [1029]')
        return None
    except KeyboardInterrupt:
        print()
        return None
    except EOFError:
        return None

def get_theme_colors():
    """Получить цвета текущей темы"""
    
    themes = {
        "default": {"primary": CYAN, "secondary": YELLOW, "accent": GREEN},
        "dark": {"primary": MAGENTA, "secondary": BLUE, "accent": CYAN},
        "light": {"primary": BLUE, "secondary": GREEN, "accent": CYAN},
        "matrix": {"primary": GREEN, "secondary": GREEN, "accent": GREEN},
        "neon": {"primary": MAGENTA, "secondary": CYAN, "accent": YELLOW},
        "ocean": {"primary": BLUE, "secondary": CYAN, "accent": GREEN},
    }
    
    return themes.get(theme, themes["default"])

def header(title, subtitle=None):
    """Стильный адаптивный заголовок."""
    clear_screen()
    width = min(get_term_width(), 70)
    
    # Верхняя двойная линия
    print(f"{CYAN}╔{'═' * (width - 2)}╗{RESET}")
    
    # Заголовок по центру
    tlen = visible_len(title)
    pad_total = width - 2 - tlen
    lpad = pad_total // 2
    rpad = pad_total - lpad
    print(f"{CYAN}║{RESET}{' ' * lpad}{BOLD}{WHITE_TEXT}{title}{RESET}{' ' * rpad}{CYAN}║{RESET}")
    
    # Подзаголовок
    if subtitle:
        slen = visible_len(subtitle)
        sp = width - 2 - slen
        slp = sp // 2
        srp = sp - slp
        print(f"{CYAN}║{RESET}{' ' * slp}{DIM}{subtitle}{RESET}{' ' * srp}{CYAN}║{RESET}")
    
    print(f"{CYAN}╚{'═' * (width - 2)}╝{RESET}")
    print()

def mini_header(title):
    """Маленький заголовок"""
    colors = get_theme_colors()
    print(f"\n{colors['primary']}━━━ {title} ━━━{RESET}\n")

def notify(message, ntype="normal"):
    """Система уведомлений"""
    prefixes = {
        "normal": (WHITE_TEXT, "[•]"),
        "info": (BLUE, "[ℹ]"),
        "warning": (YELLOW, "[⚠]"),
        "error": (RED_TEXT, "[✗]"),
        "success": (GREEN, "[✓]"),
    }
    color, icon = prefixes.get(ntype, prefixes["normal"])
    print(f"{color}{icon} {message}{RESET}")
    add_log(ntype.upper(), message)

def notify_box(message, ntype="normal", title=None):
    """Уведомление в рамке"""
    colors_map = {
        "normal": WHITE_TEXT, "info": BLUE, "warning": YELLOW,
        "error": RED_TEXT, "success": GREEN,
    }
    color = colors_map.get(ntype, WHITE_TEXT)
    
    msg_len = len(_strip_ansi(message))
    title_len = len(_strip_ansi(title)) if title else 0
    width = max(msg_len + 4, title_len + 4, 30)
    
    play_sound(ntype if ntype in ("error", "success") else "notify")
    
    print()
    print(f"{color}╔{'═' * width}╗{RESET}")
    if title:
        pad = width - title_len - 1
        print(f"{color}║ {title}{' ' * pad}║{RESET}")
        print(f"{color}╟{'─' * width}╢{RESET}")
    pad = width - msg_len - 1
    print(f"{color}║ {message}{' ' * pad}║{RESET}")
    print(f"{color}╚{'═' * width}╝{RESET}")
    print()
    
    add_log(ntype.upper(), message)

def format_size(size_bytes):
    """Форматировать размер файла"""
    if size_bytes < 1024:
        return f"{size_bytes}B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes // 1024}KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes // (1024 * 1024)}MB"
    else:
        return f"{size_bytes // (1024 * 1024 * 1024)}GB"

# ==================== ФАЙЛОВАЯ СИСТЕМА ====================
# В init_filesystem() добавить расчет размера:
def init_filesystem():
    """Инициализация файловой системы — 60 директорий + резервация"""
    global AQ_ROOT_SIZE
    add_log("INFO","Got theme colors [3026]")
    created_count = 0
    for directory in ALL_DIRECTORIES:
        try:
            if not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)
                created_count += 1
                add_log("SUCCESS","Created directory [4030]")
        except Exception as e:
            add_log("ERROR", f"Failed to create {directory}: {e} [1001]")
    
    _init_system_files()
    
    try:
        
        AQ_ROOT_SIZE = os.path.getsize(__file__)
        add_log("SUCCESS","Root size is defined. [4031]")
    except:
        add_log('WARNING','Undefined root file size. Loading from config.json [2011]')
        temp_config = os.path.join(os.path.expanduser("~/.airquantinum"), "config.json")
        if os.path.exists(temp_config):
            try:
                with open(temp_config, 'r') as f:
                    cfg = json.load(f)
                    AQ_MEMORY_LIMIT = cfg.get("memory_limit", AQ_MEMORY_LIMIT)
                    AQ_RESERVATION_ENABLED = cfg.get("reservation_enabled", True)
            except:
                add_log('ERROR','File system did not initialise [1033]')
                
def _init_system_files():
    """Создать базовые системные файлы если их нет"""
    # Конфиг BIOS
    bios_file = os.path.join(AIRQ_CONFIG_BIOS, "bios.json")
    add_log("INFO","Initialising system files. [3027]")
    if not os.path.exists(bios_file):
        bios_data = {
            "version": "1.05",
            "boot_device": "internal",
            "cpu_clock": "normal",
            "time_offset": 0,
            "boot_animation": True,
            "password_enabled": False,
            "password_hash": ""
        }
        try:
            
            with open(bios_file, 'w') as f:
                json.dump(bios_data, f, indent=2)
        except:
            add_log('ERROR','Unable to load BIOS data [1034]')
    
    # Конфиг сети
    net_file = os.path.join(AIRQ_CONFIG_NETWORK, "network.json")
    if not os.path.exists(net_file):
        net_data = {
            "auto_connect": True,
            "preferred_server": None,
            "discovery_enabled": True,
            "port": 9394
        }
        try:
            
            with open(net_file, 'w') as f:
                json.dump(net_data, f, indent=2)
        except:
            add_log('ERROR','Unable to open network configuration [1035]')
    
    # Конфиг безопасности
    sec_file = os.path.join(AIRQ_CONFIG_SECURITY, "security.json")
    if not os.path.exists(sec_file):
        sec_data = {
            "trusted_apps": [],
            "firewall_rules": [],
            "uac_level": "medium",
            "app_timeout_enabled": True,
            "app_timeout_min": 10,
            "app_timeout_max": 30
        }
        try:
            with open(sec_file, 'w') as f:
                json.dump(sec_data, f, indent=2)
        except:
            add_log('ERROR','Unable to open security data [1036]')
    
    # Конфиг автозагрузки
    startup_file = os.path.join(AIRQ_CONFIG_STARTUP, "startup.json")
    if not os.path.exists(startup_file):
        startup_data = {
            "programs": [
                {"name": "AirQuantinum UI", "enabled": True, "delay": 0},
                {"name": "System Tray", "enabled": True, "delay": 2}
            ]
        }
        try:
            with open(startup_file, 'w') as f:
                json.dump(startup_data, f, indent=2)
        except:
            add_log('ERROR','Unable to open startup data [1037]')           
    
    # Реестр
    registry_file = os.path.join(AIRQ_SYSTEM_REGISTRY, "registry.json")
    if not os.path.exists(registry_file):
        registry_data = {
            "HKEY_CURRENT_USER": {
                "Software": {
                    "AirQuantinum": {
                        "Theme": "default",
                        "Language": "en",
                        "Version": VERSION
                    }
                },
                "Environment": {}
            },
            "HKEY_LOCAL_MACHINE": {
                "SYSTEM": {
                    "CurrentControlSet": {
                        "Services": {}
                    }
                }
            }
        }
        try:
            with open(registry_file, 'w') as f:
                json.dump(registry_data, f, indent=2)
        except:
            add_log('ERROR','Unable to open registry file [1038]')            
def update_memory_usage():
    """РЕАЛЬНОЕ обновление использования памяти (без учёта файла резервации)"""
    global AQ_MEMORY_USED
    
    try:
        total_size = 0
        reservation_file = get_reservation_file_path()
        
        # Размер самого скрипта
        try:
            total_size += os.path.getsize(__file__)
            add_log("SUCCESS","Updated memory usage and defined size of AQ core [4032]")
        except:
            add_log('ERROR','Size is not updated [1039]')
        
        # Все файлы в AIRQ_ROOT кроме файла резервации
        for dirpath, dirnames, filenames in os.walk(AIRQ_ROOT):
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                # Пропустить файл резервации
                if filepath == reservation_file:
                    continue
                try:
                    total_size += os.path.getsize(filepath)
                except:
                    add_log("WARNING",f"Cannot read size of file: {filename},{filepath} [2012]")
        
        AQ_MEMORY_USED = total_size
    except Exception as e:
        AQ_MEMORY_USED = AQ_ROOT_SIZE
        add_log("ERROR", f"Memory calculation failed: {e} [1002]")


def get_reservation_file_path():
    """Путь к файлу резервации диска"""
    return os.path.join(AIRQ_ROOT, ".aq_disk_reservation.bin")


def reserve_disk_space(size_bytes):
    """РЕАЛЬНО резервирует место на диске создавая файл."""
    global AQ_DISK_RESERVED
    
    reservation_file = get_reservation_file_path()
    
    try:
        # Проверить свободное место
        stat = shutil.disk_usage(AIRQ_ROOT)
        if stat.free < size_bytes * 1.1:
            add_log("ERROR", f"Not enough disk space. Need {format_size(size_bytes)} [1003]")
            return False
        
        # Если файл уже нужного размера
        if os.path.exists(reservation_file):
            current_size = os.path.getsize(reservation_file)
            if current_size == size_bytes:
                AQ_DISK_RESERVED = size_bytes
                return True
            os.remove(reservation_file)
        
        # Создать файл резервации
        with open(reservation_file, 'wb') as f:
            if hasattr(os, 'posix_fallocate'):
                try:
                    os.posix_fallocate(f.fileno(), 0, size_bytes)
                except:
                    f.seek(size_bytes - 1)
                    f.write(b'\0')
            else:
                # Блоками по 1MB
                block_size = 1024 * 1024
                remaining = size_bytes
                while remaining > 0:
                    to_write = min(block_size, remaining)
                    f.write(b'\0' * to_write)
                    remaining -= to_write
        
        # Скрыть на Windows
        if platform.system() == "Windows":
            try:
                import ctypes
                ctypes.windll.kernel32.SetFileAttributesW(reservation_file, 0x02 | 0x04)
            except:
                add_log('INFO','Resesrvation file not hidden [3019]')
        
        AQ_DISK_RESERVED = size_bytes
        add_log("SUCCESS", f"Disk reserved: {format_size(size_bytes)} [4000]")
        return True
        
    except Exception as e:
        add_log("ERROR", f"Reserve failed: {e} [1004]")
        return False


def release_disk_space():
    """Освободить зарезервированное место"""
    global AQ_DISK_RESERVED
    reservation_file = get_reservation_file_path()
    if os.path.exists(reservation_file):
        try:
            os.remove(reservation_file)
            AQ_DISK_RESERVED = 0
            return True
        except:
            add_log('ERROR','Unable to release disk space [1040]')
    return False


def get_disk_info():
    """Получить информацию о диске"""
    try:
        stat = shutil.disk_usage(AIRQ_ROOT)
        return {
            "total": stat.total,
            "used": stat.used,
            "free": stat.free,
            "aq_reserved": AQ_DISK_RESERVED,
            "aq_used": AQ_MEMORY_USED,
            "aq_limit": AQ_MEMORY_LIMIT
        }
    except:
        add_log('ERROR','No disk information [1041]')
        return None

def check_memory_available(required_size):
    """Проверить доступную память"""
    global AQ_MEMORY_USED, AQ_MEMORY_LIMIT
    
    update_memory_usage()
    available = AQ_MEMORY_LIMIT - AQ_MEMORY_USED
    
    if required_size > available:
        notify(f"Insufficient memory! Need {format_size(required_size)}, available {format_size(available)}", "error")
        add_log("ERROR","Not enough memory [1064]")
        return False
    return True
def save_airq_file(filepath, data):
    """Atomically save an AirQuantinum data file."""
    try:
        payload=pickle.dumps(data, protocol=pickle.HIGHEST_PROTOCOL)
        return _atomic_write_bytes(filepath,payload)
    except Exception as e:
        add_log("ERROR", f"Save failed: {e} [1005]"); return False


def load_airq_file(filepath):
    """Load legacy .airq data with strict size and global-class restrictions."""
    try:
        if not os.path.isfile(filepath): return None
        if os.path.getsize(filepath)>64*1024*1024:
            add_log("ERROR","AQB ERROR: data file exceeds 64 MiB"); return None
        with open(filepath,"rb") as f: return _RestrictedUnpickler(f).load()
    except Exception as e:
        add_log("ERROR", f"AQB ERROR loading data file: {e} [1006]"); return None


# ==================== ПРОЦЕССЫ ====================

def start_process(name, process_type="user"):
    """Запустить процесс AirQuantinum (детерминированные значения)"""
    global process_id_counter, running_processes
    process_id_counter += 1
    pid = process_id_counter
    
    # Базовые значения по типу процесса
    cpu_base = {
        "system": 1.0,
        "app": 2.0,
        "custom_app": 1.5,
        "user": 0.5
    }.get(process_type, 0.5)
    
    mem_base = {
        "system": 20.0,
        "app": 15.0,
        "custom_app": 10.0,
        "user": 5.0
    }.get(process_type, 5.0)
    
    running_processes[pid] = {
        "pid": pid,
        "name": name,
        "type": process_type,
        "status": "running",
        "started": datetime.now().isoformat(),
        "cpu": cpu_base,
        "memory": mem_base,
    }
    add_log("INFO", f"Process started: {name} (PID: {pid}) [3000]")
    return pid
def stop_process(pid):
    """Остановить процесс"""
    global running_processes
    if pid in running_processes:
        name = running_processes[pid]["name"]
        del running_processes[pid]
        add_log("INFO", f"Process stopped: {name} (PID: {pid}) [3001]")
        return True
    add_log("WARNING","Proccess not found! [2014]")
    return False

def get_all_processes():
    """Получить все процессы"""
    all_procs = {}
    for key, proc in system_processes.items():
        all_procs[proc['pid']] = proc.copy()
        all_procs[proc['pid']]['type'] = 'system'
    for pid, proc in running_processes.items():
        all_procs[pid] = proc.copy()
    add_log("SUCCESS","Proccesses found! [4036]")
    return all_procs

def get_system_stats():
    """Реальная статистика системы AirQuantinum"""
    # Реальные системные метрики
    real_cpu = get_real_cpu_usage()
    real_mem = get_real_memory_info()
    
    # AirQuantinum процессы
    aq_procs = get_all_processes()
    aq_cpu_load = sum(p.get("cpu", 0) for p in aq_procs.values())
    aq_mem_load = sum(p.get("memory", 0) for p in aq_procs.values())
    
    # Комбинированная статистика
    return {
        "cpu_usage": min(100, max(real_cpu, aq_cpu_load)),
        "memory_usage": min(100, real_mem["percent"]),
        "system_memory_mb": real_mem["total"] // (1024 * 1024),
        "system_memory_used_mb": real_mem["used"] // (1024 * 1024),
        "aq_memory_used": AQ_MEMORY_USED,
        "aq_memory_limit": AQ_MEMORY_LIMIT,
        "process_count": len(aq_procs),
        "uptime": get_uptime(),
        "uptime_seconds": get_real_uptime_seconds()
    }

def get_uptime():
    """Время работы системы"""
    global system_uptime_start
    if system_uptime_start is None:
        return "0:00:00"
    try:
        delta = datetime.now() - system_uptime_start
        total = int(delta.total_seconds())
        h, m, s = total // 3600, (total % 3600) // 60, total % 60
        return f"{h}:{m:02d}:{s:02d}"
    except:
        add_log('ERROR','No system clock [1042]')
        return "0:00:00"

# ==================== СЕРВЕРЫ ====================



def load_leaderboards():
    """Загрузить таблицы лидеров"""
    global leaderboards
    os.makedirs(AIRQ_LEADERBOARDS, exist_ok=True)
    lb_file = os.path.join(AIRQ_LEADERBOARDS, "leaderboards.airq")
    leaderboards = load_airq_file(lb_file) or {}

def save_leaderboards():
    """Сохранить таблицы лидеров"""
    os.makedirs(AIRQ_LEADERBOARDS, exist_ok=True)
    lb_file = os.path.join(AIRQ_LEADERBOARDS, "leaderboards.airq")
    save_airq_file(lb_file, leaderboards)

def submit_score(game_name, score, extra_data=None):
    """Отправить результат"""
    if not logged_in or not current_user:
        return False
    
    load_leaderboards()
    
    if game_name not in leaderboards:
        leaderboards[game_name] = []
    
    entry = {
        "user": current_user,
        "score": score,
        "date": datetime.now().isoformat(),
        "extra": extra_data or {}
    }
    
    leaderboards[game_name].append(entry)
    leaderboards[game_name] = sorted(
        leaderboards[game_name], 
        key=lambda x: x['score'], 
        reverse=True
    )[:100]
    
    save_leaderboards()
    
    # Обновить статистику пользователя
    user_data = get_current_user_data()
    if user_data:
        user_data["stats"]["total_score"] = user_data["stats"].get("total_score", 0) + score
        user_data["stats"]["games_played"] = user_data["stats"].get("games_played", 0) + 1
        update_user_data(user_data)
    
    return True

def get_player_rank(game_name, username):
    """Место игрока"""
    load_leaderboards()
    if game_name not in leaderboards:
        return None
    for i, entry in enumerate(leaderboards[game_name], 1):
        if entry['user'].lower() == username.lower():
            return i
    return None

def get_personal_best(game_name):
    """Личный рекорд"""
    if not logged_in or not current_user:
        return 0
    load_leaderboards()
    if game_name not in leaderboards:
        return 0
    for entry in leaderboards[game_name]:
        if entry['user'].lower() == current_user.lower():
            return entry['score']
    return 0

def view_leaderboard(game_name):
    """Показать таблицу лидеров"""
    load_leaderboards()
    header(f"🏆 {t('leaderboard')}: {game_name}")
    
    if game_name not in leaderboards or not leaderboards[game_name]:
        print(f"{DIM}No scores yet!{RESET}")
        input(t("press_enter"))
        return
    
    entries = leaderboards[game_name][:20]
    print(f"{'Rank':<6} {'Player':<20} {'Score':<10} {'Date'}")
    print("-" * 50)
    
    for i, entry in enumerate(entries, 1):
        is_current = logged_in and entry['user'].lower() == current_user.lower()
        color = GREEN if is_current else (YELLOW if i <= 3 else "")
        rank = ["🥇", "🥈", "🥉"][i-1] if i <= 3 else f"{i}."
        date_str = entry['date'][:10] if entry.get('date') else ""
        reset = RESET if color else ""
        print(f"{color}{rank:<6} {entry['user']:<20} {entry['score']:<10} {date_str}{reset}")
    
    input(f"\n{t('press_enter')}")

def view_all_leaderboards():
    """Все таблицы лидеров"""
    load_leaderboards()
    header(f"🏆 {t('leaderboard')}s")
    
    if not leaderboards:
        print(f"{DIM}No leaderboards yet{RESET}")
        input(t("press_enter"))
        return
    
    games = list(leaderboards.keys())
    for i, game in enumerate(games, 1):
        entries = leaderboards[game]
        top = entries[0] if entries else {"user": "None", "score": 0}
        print(f"  {i}. {game}")
        print(f"     {DIM}Top: {top['user']} ({top['score']}){RESET}")
    
    print(f"\n0 - {t('back')}")
    choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
    
    if choice and 1 <= choice <= len(games):
        view_leaderboard(games[choice - 1])

# ==================== ХЕШИРОВАНИЕ ====================

PBKDF2_ITERATIONS = 200_000

def hash_password(password):
    """Хеш пароля: PBKDF2-HMAC-SHA256 с солью. Формат: pbkdf2$<итерации>$<соль>$<хеш>"""
    salt = os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode(), PBKDF2_ITERATIONS).hex()
    return f"pbkdf2${PBKDF2_ITERATIONS}${salt}${digest}"

def verify_password(password, stored):
    """Проверка пароля. Старые хеши SHA-256 без соли принимаются для совместимости (см. needs_rehash)"""
    if not stored:
        return False
    if stored.startswith("pbkdf2$"):
        try:
            _, iters, salt, digest = stored.split("$")
            calc = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode(), int(iters)).hex()
            return hmac.compare_digest(calc, digest)
        except ValueError:
            return False
    return hmac.compare_digest(hashlib.sha256(password.encode()).hexdigest(), stored)

def needs_rehash(stored):
    """True, если хеш в старом формате и его нужно пересчитать при успешном входе"""
    return not (stored or "").startswith("pbkdf2$")

# ==================== АККАУНТЫ ====================

def get_all_users():
    """Получить список всех пользователей"""
    users_file = os.path.join(AIRQ_USERS, "users.airq")
    users_db = load_airq_file(users_file) or {}
    return list(users_db.keys())
def save_user(username, user_data):
    """Сохранить данные пользователя AirQuantinum"""
    if not username:
        return False
    
    user_dir = os.path.join(AIRQ_USERS, username.lower())
    try:
        os.makedirs(user_dir, exist_ok=True)
        user_file = os.path.join(user_dir, "profile.airq")
        save_airq_file(user_file, user_data)
        return True
    except Exception as e:
        add_log("ERROR", f"save_user failed: {e} [1008]")
        return False
def load_all_users():
    """Загрузить всех пользователей AirQuantinum"""
    users = {}
    
    if not os.path.exists(AIRQ_USERS):
        return users
    
    try:
        for user_dir in os.listdir(AIRQ_USERS):
            user_path = os.path.join(AIRQ_USERS, user_dir)
            if not os.path.isdir(user_path):
                continue
            
            # Ищем файл данных пользователя
            user_file = os.path.join(user_path, "profile.airq")
            if not os.path.exists(user_file):
                user_file = os.path.join(user_path, "user.json")
            
            if os.path.exists(user_file):
                try:
                    data = load_airq_file(user_file)
                    if data is None:
                        with open(user_file, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                    if data and 'username' in data:
                        users[data['username']] = data
                except Exception as e:
                    add_log("WARNING", f"Failed to load user {user_dir}: {e} [2001]")
    except Exception as e:
        add_log("ERROR", f"load_all_users failed: {e} [1009]")
    
    return users
def get_current_user_data():
    """Получить данные текущего пользователя"""
    if not logged_in or not current_user:
        return None
    
    users_file = os.path.join(AIRQ_USERS, "users.airq")
    users_db = load_airq_file(users_file) or {}
    
    if current_user not in users_db:
        return None
    
    user_data = users_db[current_user]
    
    # Миграция: добавить недостающие поля
    if "stats" not in user_data:
        user_data["stats"] = {}
    
    default_stats = {
        "apps_installed": 0,
        "messages_sent": 0,
        "messages_received": 0,
        "games_played": 0,
        "total_score": 0,
        "achievements": [],
        "level": 1,
        "xp": 0
    }
    for key, value in default_stats.items():
        if key not in user_data["stats"]:
            user_data["stats"][key] = value
    
    if "profile" not in user_data:
        user_data["profile"] = {
            "display_name": current_user,
            "bio": "",
            "avatar": "👤",
            "status": ""
        }
    
    if "installed_apps" not in user_data:
        user_data["installed_apps"] = []
    if "friends" not in user_data:
        user_data["friends"] = []
    if "groups" not in user_data:
        user_data["groups"] = []
    if "blocked" not in user_data:
        user_data["blocked"] = []
    
    # Сохранить обновлённые данные
    users_db[current_user] = user_data
    save_airq_file(users_file, users_db)
    
    return user_data

def update_user_data(data):
    """Обновить данные пользователя"""
    if not logged_in or not current_user:
        return False
    
    users_file = os.path.join(AIRQ_USERS, "users.airq")
    users_db = load_airq_file(users_file) or {}
    
    users_db[current_user] = data
    return save_airq_file(users_file, users_db)

def create_account(username, pwd, email="", acc_type="local"):
    """Создание нового аккаунта"""
    global users_db
    # В create_account(), заменить создание папок пользователя:

    # Создать полное дерево папок пользователя
    user_dir = os.path.join(AIRQ_USERS, username.lower())
    user_subdirs = [
        user_dir,
        os.path.join(user_dir, "data"),
        os.path.join(user_dir, "data", "notes"),
        os.path.join(user_dir, "data", "contacts"),
        os.path.join(user_dir, "data", "passwords"),
        os.path.join(user_dir, "messages"),
        os.path.join(user_dir, "messages", "inbox"),
        os.path.join(user_dir, "messages", "sent"),
        os.path.join(user_dir, "apps"),
        os.path.join(user_dir, "apps", "custom"),
        os.path.join(user_dir, "apps", "installed"),
        os.path.join(user_dir, "media"),
        os.path.join(user_dir, "media", "gallery"),
        os.path.join(user_dir, "media", "music"),
        os.path.join(user_dir, "media", "documents"),
        os.path.join(user_dir, "games"),
        os.path.join(user_dir, "games", "saves"),
        os.path.join(user_dir, "config"),
        os.path.join(user_dir, "backups"),
        os.path.join(user_dir, "temp"),
        os.path.join(user_dir, "desktop"),
        os.path.join(user_dir, "downloads"),
    ]
    for subdir in user_subdirs:
        os.makedirs(subdir, exist_ok=True)
    users_file = os.path.join(AIRQ_USERS, "users.airq")
    users_db = load_airq_file(users_file) or {}
    
    # Проверки
    if username.lower() in [u.lower() for u in users_db.keys()]:
        return False, "Username already exists"
    
    if len(username) < 3:
        return False, "Username must be at least 3 characters"
    
    if len(pwd) < 4:
        return False, "Password must be at least 4 characters"
    
    if acc_type == "global" and not _aq_network_id():
        return False, "Join a local network before enabling network account"
    
    # Создать данные пользователя
    user_data = {
        "username": username,
        "password_hash": hash_password(pwd),
        "email": email,
        "account_type": acc_type,
        "created": datetime.now().isoformat(),
        "last_login": None,
        "server": _aq_profile().get("name") if acc_type == "global" else None,
        "profile": {
            "display_name": username,
            "bio": "",
            "avatar": "👤",
            "status": "Hello, I'm using AirQuantinum!",
        },
        "settings": {
            "theme": "default",
            "language": "en",
            "notifications": True,
        },
        "stats": {
            "apps_installed": 0,
            "messages_sent": 0,
            "messages_received": 0,
            "games_played": 0,
            "total_score": 0,
            "achievements": [],
            "level": 1,
            "xp": 0
        },
        "installed_apps": [],
        "custom_apps": [],
        "friends": [],
        "blocked": [],
        "groups": [],
        "last_seen": None
    }
    
    users_db[username] = user_data
    
    # Создать папки пользователя
    user_dir = os.path.join(AIRQ_USERS, username.lower())
    os.makedirs(user_dir, exist_ok=True)
    os.makedirs(os.path.join(user_dir, "data"), exist_ok=True)
    os.makedirs(os.path.join(user_dir, "messages"), exist_ok=True)
    os.makedirs(os.path.join(user_dir, "apps"), exist_ok=True)
    
    save_airq_file(users_file, users_db)
    
    add_log("SUCCESS", f"Account created: {username} ({acc_type}) [4001]")
    return True, "Account created successfully"

def login_account(username, pwd):
    """Вход в аккаунт"""
    global users_db, current_user, logged_in, session_token, online_status, account_type
    
    users_file = os.path.join(AIRQ_USERS, "users.airq")
    users_db = load_airq_file(users_file) or {}
    
    # Поиск пользователя
    actual_username = None
    for u in users_db.keys():
        if u.lower() == username.lower():
            actual_username = u
            break
    
    if not actual_username:
        return False, "User not found"
    
    if not verify_password(pwd, users_db[actual_username].get("password_hash", "")):
        return False, "Incorrect password"
    
    # Успешный вход
    current_user = actual_username
    logged_in = True
    session_token = str(uuid.uuid4())
    account_type = users_db[actual_username].get("account_type", "local")
    online_status = "online"
    
    # Обновить данные
    users_db[actual_username]["last_login"] = datetime.now().isoformat()
    users_db[actual_username]["last_seen"] = datetime.now().isoformat()
    if needs_rehash(users_db[actual_username].get("password_hash", "")):
        users_db[actual_username]["password_hash"] = hash_password(pwd)
    save_airq_file(users_file, users_db)
    
    # Загрузить настройки
    user_settings = users_db[actual_username].get("settings", {})
    global language, theme
    language = user_settings.get("language", "en")
    theme = user_settings.get("theme", "default")
    
    add_log("SUCCESS", f"User logged in: {actual_username} [4002]")
    return True, "Login successful"

def logout_account():
    """Выход из аккаунта"""
    global current_user, logged_in, session_token, online_status, account_type
    
    if current_user:
        users_file = os.path.join(AIRQ_USERS, "users.airq")
        users_db = load_airq_file(users_file) or {}
        if current_user in users_db:
            users_db[current_user]["last_seen"] = datetime.now().isoformat()
            save_airq_file(users_file, users_db)
        add_log("INFO", f"User logged out: {current_user} [3003]")
    
    current_user = None
    logged_in = False
    session_token = None
    online_status = "offline"
    account_type = "local"
    
    return True, "Logged out successfully"

def add_xp(amount):
    """Добавить опыт пользователю"""
    if not logged_in or not current_user:
        return
    
    user_data = get_current_user_data()
    if not user_data:
        return
    
    # Убедиться что поля существуют
    if "stats" not in user_data:
        user_data["stats"] = {}
    if "xp" not in user_data["stats"]:
        user_data["stats"]["xp"] = 0
    if "level" not in user_data["stats"]:
        user_data["stats"]["level"] = 1
    
    # Добавить XP
    user_data["stats"]["xp"] += amount
    
    # Проверить повышение уровня
    xp = user_data["stats"]["xp"]
    level = user_data["stats"]["level"]
    xp_for_next = level * 100
    
    while xp >= xp_for_next:
        xp -= xp_for_next
        level += 1
        xp_for_next = level * 100
        notify(f"🎉 Level Up! You are now level {level}!", "success")
    
    user_data["stats"]["xp"] = xp
    user_data["stats"]["level"] = level
    update_user_data(user_data)

def unlock_achievement(achievement_id):
    """Разблокировать достижение"""
    if not logged_in or not current_user:
        return
    
    user_data = get_current_user_data()
    if not user_data:
        return
    
    if "stats" not in user_data:
        user_data["stats"] = {}
    if "achievements" not in user_data["stats"]:
        user_data["stats"]["achievements"] = []
    
    if achievement_id not in user_data["stats"]["achievements"]:
        user_data["stats"]["achievements"].append(achievement_id)
        update_user_data(user_data)
        
        achievement_xp = {
            "first_login": 10, "install_app": 20, "send_message": 15,
            "create_app": 50, "play_game": 10, "win_game": 25,
            "level_5": 50, "level_10": 100, "high_score": 75,
        }
        
        xp = achievement_xp.get(achievement_id, 10)
        add_xp(xp)
        
        notify(f"🎖️ Achievement Unlocked: {achievement_id}!", "success")

def get_user_profile(username):
    """Получить профиль пользователя"""
    users_file = os.path.join(AIRQ_USERS, "users.airq")
    users_db = load_airq_file(users_file) or {}
    
    if username not in users_db:
        return None
    
    user = users_db[username]
    return {
        "username": username,
        "display_name": user.get("profile", {}).get("display_name", username),
        "avatar": user.get("profile", {}).get("avatar", "👤"),
        "bio": user.get("profile", {}).get("bio", ""),
        "status": user.get("profile", {}).get("status", ""),
        "account_type": user.get("account_type", "local"),
        "level": user.get("stats", {}).get("level", 1),
        "created": user.get("created", ""),
        "last_seen": user.get("last_seen", "")
    }
# ==================== МЕССЕНДЖЕР ====================




def messenger_app():
    """Compatibility entry to Flare."""
    return flare_app()




# ==================== МАГАЗИН ====================

def store_menu():
    """AirQuantinum Store front page, with distinct browse/install/search routes."""
    if not logged_in:
        notify(t('login_required'),'warning'); return
    while True:
        user_data=get_current_user_data() or {}
        installed=user_data.get('installed_apps',[]) if isinstance(user_data,dict) else []
        header('🏪 AIRQUANTINUM STORE','Discover apps and manage your local collection')
        mini_header('YOUR LIBRARY')
        _aq_settings_print(f'📦 Installed apps: {len(installed)}')
        mini_header('DISCOVER')
        _aq_settings_option(1,t('available_apps'),'browse the app catalog')
        _aq_settings_option(3,t('search_apps'),'search by name or category')
        _aq_settings_option(4,t('categories'),'explore apps by category')
        mini_header('MANAGE')
        _aq_settings_option(2,t('installed_apps'),'view or remove installed apps')
        _aq_settings_option(5,t('my_apps')+' · BuildApps','create your own app')
        print()
        _aq_settings_option(0,t('back'),'return to the main menu')
        choice=safe_input(f"\n{YELLOW}❯{RESET} ",int)
        if choice in (None,0):
            _persist_runtime_settings(); return
        if choice==1: browse_apps()
        elif choice==2: my_installed_apps()
        elif choice==3: search_apps()
        elif choice==4: browse_categories()
        elif choice==5:
            if 'buildapps' in installed: build_apps_creator()
            else:
                notify('Install BuildApps first.','warning')
                input(t('press_enter'))
        else: notify('Choose a number shown in the menu.','warning')


def browse_apps():
    """Просмотр приложений"""
    while True:
        header(t("available_apps").upper())
        
        user_data = get_current_user_data()
        installed = user_data.get("installed_apps", []) if user_data else []
        
        app_list = list(store_apps.items())
        
        print(f"{'#':<3} {'Name':<20} {'Ver':<6} {'Rating':<8} {'Status'}")
        print("-" * 55)
        
        for i, (app_id, app) in enumerate(app_list, 1):
            status = f"{GREEN}Installed{RESET}" if app_id in installed else f"{YELLOW}Available{RESET}"
            stars = "⭐" * min(int(app.get('rating', 0)), 5)
            print(f"{i:<3} {app['name']:<20} {app.get('version', '1.0'):<6} {stars:<8} {status}")
        
        print(f"\n0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}View details:{RESET} ", int)
        
        if choice == 0 or choice is None:
            return
        elif 1 <= choice <= len(app_list):
            view_app_details(app_list[choice - 1][0])

def view_app_details(app_id):
    """Детали приложения"""
    if app_id not in store_apps:
        notify("App not found!", "error")
        return
    
    app = store_apps[app_id]
    
    user_data = get_current_user_data()
    installed = user_data.get("installed_apps", []) if user_data else []
    is_installed = app_id in installed
    
    header(f"📱 {app['name']}")
    
    print(f"{CYAN}{'═' * 45}{RESET}")
    print(f"  {BOLD}{app['name']}{RESET} v{app.get('version', '1.0')}")
    print(f"  by {app.get('author', 'Unknown')}")
    print(f"{CYAN}{'─' * 45}{RESET}")
    print(f"  {app.get('description', 'No description')}")
    print(f"{CYAN}{'─' * 45}{RESET}")
    print(f"  Category: {app.get('category', 'Unknown')}")
    print(f"  Size: {app.get('size', 'Unknown')}")
    print(f"  Downloads: {app.get('downloads', 0):,}")
    print(f"  Rating: {'⭐' * min(int(app.get('rating', 0)), 5)} ({app.get('rating', 0)})")
    print(f"{CYAN}{'═' * 45}{RESET}")
    
    if is_installed:
        print(f"\n{GREEN}✓ Installed{RESET}")
        print(f"\n1 - Run App")
        print(f"2 - {t('uninstall')}")
    else:
        print(f"\n1 - {t('install')}")
    
    print(f"0 - {t('back')}")
    
    choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
    
    if choice == 1:
        if is_installed:
            run_store_app(app_id)
        else:
            install_app(app_id)
    elif choice == 2 and is_installed:
        uninstall_app(app_id)

def install_app(app_id):
    """Установка приложения"""
    if app_id not in store_apps:
        notify("App not found!", "error")
        return False
    
    app = store_apps[app_id]
    data = app.get('data', 1024)
    
    # Проверка памяти
    if not check_memory_available(data):
        input(t("press_enter"))
        return False
    
    # Анимация установки (быстрая, без мерцания)
    clear_screen()
    print(f"\n{CYAN}Installing {app['name']}...{RESET}\n")
    
    # Общее время установки: 0.5–2.5 сек в зависимости от размера
    total_time = min(2.5, max(0.5, data / 50000))
    steps = 25
    step_delay = get_animation_delay(total_time / steps)
    
    for i in range(steps + 1):
        pct = int(i / steps * 100)
        filled = int(30 * i / steps)
        bar = f"{GREEN}{'█' * filled}{DIM}{'░' * (30 - filled)}{RESET}"
        sys.stdout.write(f"\r  [{bar}] {pct}%")
        sys.stdout.flush()
        if step_delay > 0:
            time.sleep(step_delay)
    print("\n")
    
    # Добавить в установленные
    user_data = get_current_user_data()
    if not user_data:
        notify("Failed to get user data", "error")
        return False
    
    if "installed_apps" not in user_data:
        user_data["installed_apps"] = []
    
    if app_id not in user_data["installed_apps"]:
        user_data["installed_apps"].append(app_id)
        user_data["stats"]["apps_installed"] = user_data["stats"].get("apps_installed", 0) + 1
        update_user_data(user_data)
        
        store_apps[app_id]["downloads"] = store_apps[app_id].get("downloads", 0) + 1
        
        play_sound("success")
        notify(f"{app['name']} installed!", "success")
        add_log("SUCCESS", f"App installed: {app['name']} [4003]")
        
        if user_data["stats"]["apps_installed"] == 1:
            unlock_achievement("install_app")
        
        add_xp(10)
    else:
        notify("App already installed", "info")
    
    input(t("press_enter"))
    return True
def uninstall_app(app_id):
    """Удаление приложения"""
    if app_id not in store_apps:
        return
    
    app = store_apps[app_id]
    
    confirm = input(f"{YELLOW}Uninstall {app['name']}? (y/n):{RESET} ")
    
    if confirm.lower() == 'y':
        user_data = get_current_user_data()
        if user_data and app_id in user_data.get("installed_apps", []):
            user_data["installed_apps"].remove(app_id)
            update_user_data(user_data)
            notify(f"{app['name']} uninstalled", "success")
            add_log("INFO", f"App uninstalled: {app['name']} [3005]")
    else:
        notify(t('operation_cancelled'), "warning")

def run_store_app(app_id):
    """Launch catalog apps only when an actual in-app implementation exists."""
    app = store_apps.get(app_id)
    if not app:
        notify("Unknown catalog app", "warning")
        return
    routes = {
        "buildapps": build_apps_creator,
        "snake_deluxe": snake_game_demo,
        "aq_advanced_terminal": aq_advanced_terminal_app,
    }
    launch = routes.get(app_id)
    if launch is None:
        notify(f"{app['name']} is catalog-only; no executable payload is installed", "warning")
        return
    pid = start_process(app['name'], "app")
    try:
        launch()
    finally:
        stop_process(pid)

def my_installed_apps():
    """Установленные приложения"""
    header(t("installed_apps").upper())
    
    user_data = get_current_user_data()
    installed = user_data.get("installed_apps", []) if user_data else []
    
    if installed:
        print(f"{CYAN}Your apps ({len(installed)}):{RESET}\n")
        for i, app_id in enumerate(installed, 1):
            if app_id in store_apps:
                app = store_apps[app_id]
                print(f"  {i}. 📱 {app['name']} v{app.get('version', '1.0')}")
            else:
                print(f"  {i}. 📱 {app_id}")
        
        print(f"\n0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}Run app:{RESET} ", int)
        
        if choice and 1 <= choice <= len(installed):
            run_store_app(installed[choice - 1])
    else:
        print(f"{DIM}No apps installed{RESET}")
        print(f"\n{CYAN}Visit the Store to install apps!{RESET}")
        input(t("press_enter"))

def search_apps():
    """Поиск приложений"""
    header(f"🔍 {t('search_apps')}")
    
    query = input(f"{YELLOW}Search:{RESET} ").lower()
    
    if not query:
        return
    
    results = []
    for app_id, app in store_apps.items():
        if (query in app['name'].lower() or 
            query in app.get('description', '').lower() or
            query in app.get('category', '').lower()):
            results.append((app_id, app))
    
    if results:
        print(f"\n{CYAN}Found {len(results)} app(s):{RESET}\n")
        for i, (app_id, app) in enumerate(results, 1):
            print(f"  {i}. {app['name']} - {app.get('description', '')[:40]}...")
        
        choice = safe_input(f"\n{YELLOW}View details:{RESET} ", int)
        if choice and 1 <= choice <= len(results):
            view_app_details(results[choice - 1][0])
    else:
        notify("No apps found", "warning")
        input(t("press_enter"))

def browse_categories():
    """Категории приложений"""
    header(f"📂 {t('categories')}")
    
    categories = {}
    for app_id, app in store_apps.items():
        cat = app.get('category', 'Other')
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(app['name'])
    
    for cat, apps in categories.items():
        print(f"\n{CYAN}{cat} ({len(apps)}):{RESET}")
        for app in apps:
            print(f"  • {app}")
    
    input(f"\n{t('press_enter')}")

# ==================== СЕРВЕРЫ ====================


def aq_advanced_terminal_app():
    """AirQuantinum Advanced Terminal - профессиональный терминал с 200+ командами"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("💻 AirQuantinum Advanced Terminal")
    
    pid = start_process("AirQuantinum Advanced Terminal", "app")
    current_dir = "~"
    command_history = []
    aliases = {
        "ll": "ls -l",
        "la": "ls -la", 
        "cls": "clear",
        "del": "rm",
        "move": "mv",
        "copy": "cp",
        "dir": "ls",
        "md": "mkdir",
        "rd": "rmdir",
        "type": "cat",
        "more": "less",
        "ipconfig": "ifconfig",
        "tasklist": "ps",
        "taskkill": "kill"
    }
    
    # Инициализация переменных окружения
    env_vars = {
        "USER": current_user,
        "HOME": os.path.join(AIRQ_USERS, current_user.lower()),
        "PATH": "/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin",
        "SHELL": "aq-terminal",
        "TERM": "xterm-256color",
        "LANG": "en_US.UTF-8",
        "VERSION": VERSION,
        "CODENAME": CODENAME
    }
    
    print(f"{CYAN}AirQuantinum Advanced Terminal v{VERSION}{RESET}")
    print(f"{DIM}Professional terminal with 200+ commands (Windows/Linux/AirQuantinum){RESET}")
    print(f"{DIM}Type 'help' for available commands or 'exit' to quit{RESET}\n")
    
    while True:
        try:
            prompt = f"{GREEN}{current_user}@airq{RESET}:{CYAN}{current_dir}{RESET}$ "
            cmd_line = input(prompt)
        except KeyboardInterrupt:
            print()
            continue
        except EOFError:
            add_log('ERROR','Advanced terminal crashed [1045]')
            break
        
        if not cmd_line.strip():
            continue
        
        # Добавить в историю
        command_history.append(cmd_line)
        if len(command_history) > 100:
            command_history.pop(0)
        
        # Обработка алиасов и переменных окружения
        cmd_line = expand_aliases(cmd_line, aliases)
        cmd_line = expand_env_vars(cmd_line, env_vars)
        
        # Разбор команды
        parts = parse_command_line(cmd_line)
        if not parts:
            continue
            
        command = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []
        
        # Выполнение команды
        if command == "exit" or command == "quit":
            break
        elif command == "help":
            show_advanced_help(args)
        elif command in ["clear", "cls"]:
            header("💻 AirQuantinum Advanced Terminal")
            print(f"{CYAN}AirQuantinum Advanced Terminal v{VERSION}{RESET}\n")
        else:
            execute_advanced_command(command, args, env_vars, current_dir)

    stop_process(pid)

def expand_aliases(cmd_line, aliases):
    """Расширение алиасов"""
    parts = cmd_line.split()
    if parts and parts[0] in aliases:
        alias_cmd = aliases[parts[0]]
        return alias_cmd + " " + " ".join(parts[1:])
    return cmd_line

def expand_env_vars(cmd_line, env_vars):
    """Расширение переменных окружения"""
    for var, value in env_vars.items():
        cmd_line = cmd_line.replace(f"${var}", value)
        cmd_line = cmd_line.replace(f"%{var}%", value)
    return cmd_line

def parse_command_line(cmd_line):
    """Парсинг командной строки с поддержкой кавычек"""
    import shlex
    try:
        return shlex.split(cmd_line)
    except ValueError:
        # Если shlex недоступен, используем простой парсинг
        add_log('ERROR','Shlex is not available [1046]')
        return cmd_line.split()
    

def show_advanced_help(args):
    """Показать расширенную справку"""
    if args:
        command = args[0].lower()
        show_command_help(command)
        return
    
    print(f"{CYAN}AirQuantinum Advanced Terminal - Help{RESET}")
    print(f"{DIM}Available command categories:{RESET}\n")
    
    categories = {
        "System Information": ["systeminfo", "ver", "hostname", "whoami", "date", "time", "uptime"],
        "File Management": ["dir", "ls", "cd", "pwd", "mkdir", "rmdir", "del", "rm", "copy", "move", "ren", "type", "more", "find", "tree"],
        "Network": ["ipconfig", "ping", "tracert", "netstat", "nslookup", "arp", "route", "telnet", "ftp"],
        "Process Management": ["tasklist", "taskkill", "ps", "kill", "top", "wmic"],
        "User Management": ["net user", "net localgroup", "who", "w", "users"],
        "Disk Management": ["chkdsk", "format", "diskpart", "df", "du", "mount", "umount"],
        "Security": ["cipher", "cacls", "icacls", "auditpol", "secedit"],
        "Windows Utilities": ["reg", "schtasks", "at", "shutdown", "logoff", "msg", "sc"],
        "Linux Commands": ["grep", "awk", "sed", "cut", "sort", "uniq", "wc", "head", "tail", "chmod", "chown"],
        "AirQuantinum": ["aqinfo", "aqstats", "aqconfig", "aqbackup", "aqrestore", "aqserver", "aquser", "aqapp", "aqbuild", "aqgame"],
        "Navigation": ["cd", "pushd", "popd", "dirs"],
        "Text Processing": ["echo", "cat", "less", "more", "head", "tail", "grep", "findstr"],
        "System Control": ["shutdown", "reboot", "suspend", "hibernate", "logoff"],
        "Advanced": ["powershell", "bash", "python", "cmd", "wsl"]
    }
    
    for category, commands in categories.items():
        print(f"{YELLOW}{category}:{RESET}")
        print(f"  {', '.join(commands[:5])}{'...' if len(commands) > 5 else ''}")
        print()
    
    print(f"{DIM}Type 'help <command>' for detailed information about a specific command{RESET}")

def show_command_help(command):
    """Показать справку по конкретной команде"""
    help_text = {
        "systeminfo": "Display detailed system configuration information",
        "ipconfig": "Display TCP/IP network configuration values",
        "tasklist": "Display all running processes",
        "taskkill": "Terminate processes by PID or name",
        "ping": "Test network connectivity to a host",
        "netstat": "Display network connections and statistics", 
        "dir": "List directory contents (Windows style)",
        "ls": "List directory contents (Linux style)",
        "cd": "Change current directory",
        "mkdir": "Create new directory",
        "del": "Delete files",
        "copy": "Copy files",
        "move": "Move files",
        "type": "Display file contents",
        "more": "Display file contents page by page",
        "find": "Search for text in files",
        "tree": "Display directory structure as tree",
        "chkdsk": "Check disk for errors",
        "format": "Format disk drive",
        "cipher": "Manage file encryption",
        "reg": "Registry manipulation tool",
        "schtasks": "Schedule tasks",
        "shutdown": "Shutdown or restart computer",
        "aqinfo": "Display AirQuantinum system information",
        "aqstats": "Show user and system statistics",
        "aqconfig": "Configure AirQuantinum settings",
        "aqbackup": "Create system backup",
        "aqrestore": "Restore from backup",
        "aqserver": "Manage server connections",
        "aquser": "Manage user accounts",
        "aqapp": "Manage applications",
        "aqbuild": "Access BuildApps creator",
        "aqgame": "Launch games menu"
    }
    
    if command in help_text:
        print(f"{CYAN}{command.upper()} - {help_text[command]}{RESET}")
    else:
        print(f"{RED_TEXT}No help available for '{command}'{RESET}")

def execute_advanced_command(command, args, env_vars, current_dir):
    """Выполнение расширенной команды"""
    try:
        # Команды Windows
        if command == "systeminfo":
            show_system_info_windows()
        elif command == "ipconfig":
            show_network_config()
        elif command == "tasklist":
            show_process_list()
        elif command == "taskkill":
            kill_process_advanced(args)
        elif command == "ping":
            ping_host_advanced(args)
        elif command == "netstat":
            show_network_stats()
        elif command == "dir":
            list_directory_windows(args)
        elif command == "cd":
            change_directory_advanced(args)
        elif command == "mkdir":
            create_directory_advanced(args)
        elif command == "del":
            delete_files_advanced(args)
        elif command == "copy":
            copy_files_advanced(args)
        elif command == "move":
            move_files_advanced(args)
        elif command == "type":
            display_file_content(args)
        elif command == "more":
            display_file_paged(args)
        elif command == "find":
            find_in_files(args)
        elif command == "tree":
            display_directory_tree(args)
        elif command == "chkdsk":
            check_disk_advanced(args)
        elif command == "format":
            format_disk_advanced(args)
        elif command == "cipher":
            manage_encryption(args)
        elif command == "reg":
            registry_operations(args)
        elif command == "schtasks":
            schedule_tasks(args)
        elif command == "shutdown":
            shutdown_system(args)
        
        # Команды Linux
        elif command == "ls":
            list_directory_linux(args)
        elif command == "pwd":
            print_current_directory()
        elif command == "rmdir":
            remove_directory_advanced(args)
        elif command == "rm":
            remove_files_advanced(args)
        elif command == "cp":
            copy_files_linux(args)
        elif command == "mv":
            move_files_linux(args)
        elif command == "cat":
            cat_file(args)
        elif command == "grep":
            grep_files(args)
        elif command == "ps":
            process_status(args)
        elif command == "kill":
            kill_process_linux(args)
        elif command == "top":
            top_processes()
        elif command == "df":
            disk_free_space()
        elif command == "du":
            disk_usage(args)
        elif command == "chmod":
            change_permissions(args)
        elif command == "chown":
            change_ownership(args)
        
        # Команды AirQuantinum
        elif command == "aqinfo":
            airquantinum_info()
        elif command == "aqstats":
            airquantinum_stats()
        elif command == "aqconfig":
            airquantinum_config(args)
        elif command == "aqbackup":
            airquantinum_backup(args)
        elif command == "aqrestore":
            airquantinum_restore(args)
        elif command == "aqserver":
            airquantinum_server(args)
        elif command == "aquser":
            airquantinum_user(args)
        elif command == "aqapp":
            airquantinum_app(args)
        elif command == "aqbuild":
            airquantinum_build()
        elif command == "aqgame":
            airquantinum_game()
        
        # Другие команды
        elif command == "echo":
            echo_command(args)
        elif command == "whoami":
            print(current_user)
        elif command == "hostname":
            print("airquantinum-pc")
        elif command == "date":
            print(datetime.now().strftime("%Y-%m-%d"))
        elif command == "time":
            print(datetime.now().strftime("%H:%M:%S"))
        elif command == "uptime":
            print(f"Uptime: {get_uptime()}")
        elif command == "ver":
            print(f"AirQuantinum Advanced Terminal v{VERSION}")
        elif command == "env":
            show_environment_vars(env_vars)
        elif command == "set":
            set_environment_var(args, env_vars)
        elif command == "history":
            show_command_history()
        elif command == "alias":
            manage_aliases(args)
        elif command == "unalias":
            remove_alias(args)
        elif command == "which":
            which_command(args)
        elif command == "where":
            where_command(args)
        elif command == "type":
            type_command(args)
        elif command == "help":
            show_advanced_help(args)
        
        # Неизвестная команда
        else:
            print(f"{RED_TEXT}'{command}' is not recognized as an internal or external command,{RESET}")
            print(f"{RED_TEXT}operable program or batch file.{RESET}")
            
    except Exception as e:
        print(f"{RED_TEXT}Error executing '{command}': {e}{RESET}")

def show_system_info_windows():
    """systeminfo - реальная информация о AirQuantinum"""
    cpu_info = get_real_cpu_info()
    mem_info = get_real_memory_info()
    disk_info = get_real_disk_info()
    net_info = get_real_network_info()
    
    total_mem_mb = mem_info['total'] // (1024 * 1024)
    avail_mem_mb = mem_info['available'] // (1024 * 1024)
    used_mem_mb = mem_info['used'] // (1024 * 1024)
    
    print(f"{CYAN}AirQuantinum System Information{RESET}")
    print(f"Host Name:                 {net_info['hostname'].upper()}")
    print(f"OS Name:                   AirQuantinum {EDITION}")
    print(f"OS Version:                {VERSION} ({CODENAME}) Build {BUILD}")
    print(f"OS Manufacturer:           AirQuantinum Systems")
    print(f"Kernel:                    {KERNEL_VERSION}")
    print(f"OS Configuration:          Standalone Workstation")
    print(f"OS Build Type:             Quantum-Integrated Multiprocessor")
    print(f"Registered Owner:          {current_user or 'Guest'}")
    print(f"Registered Organization:   AirQuantinum Community")
    print(f"Product ID:                AQ-{VERSION.replace('.', '')}-{hashlib.md5(str(AQ_ROOT_SIZE).encode()).hexdigest()[:8].upper()}")
    print(f"Original Install Date:     {datetime.fromtimestamp(os.path.getctime(AIRQ_ROOT)).strftime('%m/%d/%Y') if os.path.exists(AIRQ_ROOT) else 'Unknown'}")
    print(f"System Boot Time:          {(datetime.now() - timedelta(seconds=get_real_uptime_seconds())).strftime('%m/%d/%Y %H:%M:%S')}")
    print(f"System Manufacturer:       AirQuantinum Systems")
    print(f"System Model:              AirQuantinum Virtual Workstation")
    print(f"System Type:               {ARCHITECTURE}")
    print(f"Processor(s):              {cpu_info['cores']} Core(s)")
    print(f"                           [01]: {cpu_info['name']} ({cpu_info['architecture']}) ~{cpu_info['frequency']} MHz")
    print(f"BIOS Version:              AirQuantinum BIOS 1.05, {RELEASE_DATE}")
    print(f"AirQuantinum Directory:    {AIRQ_ROOT}")
    print(f"System Directory:          {AIRQ_SYSTEM}")
    print(f"Boot Device:               {boot_device}")
    print(f"System Locale:             {language}")
    print(f"Time Zone:                 UTC{time.strftime('%z')}")
    print(f"Total Physical Memory:     {total_mem_mb:,} MB")
    print(f"Available Physical Memory: {avail_mem_mb:,} MB")
    print(f"Memory In Use:             {used_mem_mb:,} MB ({mem_info['percent']:.1f}%)")
    print(f"AirQuantinum Memory:       {format_size(AQ_MEMORY_USED)} / {format_size(AQ_MEMORY_LIMIT)}")
    print(f"Total Disk Space:          {format_size(disk_info['total'])}")
    print(f"Free Disk Space:           {format_size(disk_info['free'])}")
    print(f"Hostname:                  {net_info['hostname']}")
    print(f"Local IP:                  {net_info['local_ip']}")
    print(f"Network Interfaces:        {len(net_info['interfaces'])}")
    for iface in net_info['interfaces'][:3]:
        print(f"                           [{iface['name']}]: {iface['ip']}")
def show_network_config():
    """ipconfig - реальная сетевая конфигурация AirQuantinum"""
    net_info = get_real_network_info()
    
    print(f"\n{CYAN}AirQuantinum IP Configuration{RESET}\n")
    print(f"   Host Name . . . . . . . . . . . . : {net_info['hostname']}")
    print(f"   Primary DNS Suffix  . . . . . . . : airquantinum.local")
    print(f"   Node Type . . . . . . . . . . . . : Hybrid")
    print(f"   IP Routing Enabled. . . . . . . . : No")
    print(f"   WINS Proxy Enabled. . . . . . . . : No")
    print()
    
    if net_info['interfaces']:
        for i, iface in enumerate(net_info['interfaces'][:5]):
            adapter_type = "Loopback" if iface['ip'].startswith('127.') else "Ethernet"
            print(f"{YELLOW}{adapter_type} adapter {iface['name']}:{RESET}")
            print(f"   Connection-specific DNS Suffix  . : local")
            print(f"   IPv4 Address. . . . . . . . . . . : {iface['ip']}")
            print(f"   Subnet Mask . . . . . . . . . . . : {iface.get('netmask', '255.255.255.0')}")
            if not iface['ip'].startswith('127.'):
                # Извлекаем gateway из IP
                parts = iface['ip'].split('.')
                if len(parts) == 4:
                    gateway = '.'.join(parts[:3]) + '.1'
                    print(f"   Default Gateway . . . . . . . . . : {gateway}")
            print()
    else:
        print(f"{YELLOW}No network interfaces detected{RESET}")
        print(f"   AirQuantinum Loopback : 127.0.0.1")
    
    # Connections
    if PSUTIL_AVAILABLE:
        print(f"{CYAN}Active connections: {net_info['connections']}{RESET}")
def show_process_list():
    """Команда tasklist - список процессов"""
    processes = get_all_processes()
    
    print(f"\n{CYAN}Image Name                     PID Session Name        Session#    Mem Usage{RESET}")
    print(f"========================= ======== ================ =========== ============")
    
    system_procs = [
        ("System Idle Process", 0, "Services", 0, "8 K"),
        ("System", 4, "Services", 0, "144 K"),
        ("smss.exe", 324, "Services", 0, "1,024 K"),
        ("csrss.exe", 448, "Services", 0, "4,864 K"),
        ("wininit.exe", 508, "Services", 0, "3,840 K"),
        ("csrss.exe", 520, "Console", 1, "22,528 K"),
        ("winlogon.exe", 572, "Console", 1, "6,656 K"),
        ("services.exe", 620, "Services", 0, "8,192 K"),
        ("lsass.exe", 632, "Services", 0, "15,360 K"),
        ("lsm.exe", 640, "Services", 0, "3,584 K"),
        ("svchost.exe", 764, "Services", 0, "9,216 K"),
        ("svchost.exe", 848, "Services", 0, "8,704 K"),
        ("svchost.exe", 924, "Services", 0, "25,600 K"),
        ("audiodg.exe", 1020, "Services", 0, "18,432 K"),
        ("spoolsv.exe", 1204, "Services", 0, "12,288 K"),
        ("taskhost.exe", 1288, "Console", 1, "8,192 K"),
        ("dwm.exe", 1356, "Console", 1, "28,672 K"),
        ("explorer.exe", 1420, "Console", 1, "45,056 K"),
        ("AirQuantinum.exe", 2456, "Console", 1, "156,672 K"),
        ("chrome.exe", 3240, "Console", 1, "245,760 K")
    ]
    
    for proc in system_procs:
        print(f"{proc[0]:<25} {proc[1]:>8} {proc[2]:<16} {proc[3]:>11} {proc[4]:>12}")
    
    # Добавить пользовательские процессы
    for pid, proc in processes.items():
        if pid > 100:
            mem_usage = f"{random.randint(10, 100)},000 K"
            print(f"{proc['name']:<25} {pid:>8} {'Console':<16} {1:>11} {mem_usage:>12}")

def kill_process_advanced(args):
    """Команда taskkill - завершение процессов"""
    if not args:
        print(f"{RED_TEXT}ERROR: Invalid syntax. Taskkill usage:{RESET}")
        print(f"TASKKILL [/S system [/U username [/P [password]]]] {{[/FI filter] [/PID processid | /IM imagename]}} [/F] [/T]")
        return
    
    force = "/F" in args
    pid = None
    image_name = None
    
    for i, arg in enumerate(args):
        if arg.upper() == "/PID" and i + 1 < len(args):
            try:
                pid = int(args[i + 1])
            except ValueError:
                add_log('ERROR','Cant kill process on advanced level [1047]')
        elif arg.upper() == "/IM" and i + 1 < len(args):
            image_name = args[i + 1]
    
    if pid:
        if pid <= 10:
            print(f"{RED_TEXT}ERROR: Access is denied.{RESET}")
            return
        if stop_process(pid):
            print(f"SUCCESS: The process with PID {pid} has been terminated.")
        else:
            print(f"{RED_TEXT}ERROR: The process \"{pid}\" not found.{RESET}")
    elif image_name:
        # Найти процессы по имени
        pids_to_kill = []
        for pid_num, proc in get_all_processes().items():
            if proc['name'].lower() == image_name.lower() or proc['name'].lower().startswith(image_name.lower()):
                pids_to_kill.append(pid_num)
        
        if pids_to_kill:
            for pid_num in pids_to_kill:
                if stop_process(pid_num):
                    print(f"SUCCESS: The process \"{image_name}\" with PID {pid_num} has been terminated.")
        else:
            print(f"{RED_TEXT}ERROR: The process \"{image_name}\" not found.{RESET}")
    else:
        print(f"{RED_TEXT}ERROR: Invalid syntax.{RESET}")

def ping_host_advanced(args):
    """ping — реальная проверка хоста"""
    if not args:
        print(f"{RED_TEXT}Usage: ping <host>{RESET}")
        return
    
    host = args[0]
    print(f"\nPinging {host} with TCP probes:\n")
    
    pings = []
    for i in range(4):
        got_reply = False
        for port in [80, 443, 22, 8080, 9394]:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                start = time.time()
                result = sock.connect_ex((host, port))
                elapsed = (time.time() - start) * 1000
                sock.close()
                if result == 0:
                    print(f"Reply from {host}:{port}: time={elapsed:.1f}ms")
                    pings.append(elapsed)
                    got_reply = True
                    break
            except socket.gaierror:
                print(f"{RED_TEXT}Ping request could not find host {host}.{RESET}")
                return
            except:
                pass
        if not got_reply:
            print(f"Request timed out.")
        time.sleep(0.4)
    
    if pings:
        print(f"\nPing statistics for {host}:")
        print(f"    Packets: Sent = 4, Received = {len(pings)}, "
              f"Lost = {4 - len(pings)} ({(4-len(pings))*25}% loss)")
        print(f"    Minimum = {min(pings):.0f}ms, Maximum = {max(pings):.0f}ms, "
              f"Average = {sum(pings)/len(pings):.0f}ms")
    else:
        print(f"\n{RED_TEXT}Host unreachable.{RESET}")


def list_directory_windows(args):
    """Команда dir - список файлов в стиле Windows"""
    path = args[0] if args else "."
    
    try:
        if path == ".":
            path = os.path.join(AIRQ_USERS, current_user.lower())
        
        items = []
        total_bytes = 0
        file_count = 0
        dir_count = 0
        
        for item in os.listdir(path):
            full_path = os.path.join(path, item)
            stat = os.stat(full_path)
            
            if os.path.isdir(full_path):
                items.append((item, "<DIR>", "", stat.st_mtime))
                dir_count += 1
            else:
                size = stat.st_size
                items.append((item, "", f"{size:,}", stat.st_mtime))
                total_bytes += size
                file_count += 1
        
        # Сортировка: директории первыми, затем файлы
        items.sort(key=lambda x: (x[1] != "<DIR>", x[0].lower()))
        
        print(f" Volume in drive C is AirQuantinum")
        print(f" Volume Serial Number is {random.randint(1000,9999)}-{random.randint(1000,9999)}")
        print(f"\n Directory of {path}\n")
        
        for name, dir_flag, size, mtime in items:
            date_str = datetime.fromtimestamp(mtime).strftime("%m/%d/%Y  %I:%M %p")
            print(f"{date_str}  {dir_flag:<8} {size:>15}  {name}")
        
        print(f"\n{file_count:15} File(s)  {total_bytes:,} bytes")
        print(f"{dir_count:15} Dir(s)")
        
    except Exception as e:
        add_log('ERROR','File not found [1048]')
        print(f"{RED_TEXT}File Not Found{RESET}")

def change_directory_advanced(args):
    """Команда cd - изменение директории"""
    global current_dir_in_terminal
    if not hasattr(globals(), 'current_dir_in_terminal'):
        current_dir_in_terminal = "~"
    
    if not args:
        print(os.path.join(AIRQ_USERS, current_user.lower()))
        return
    
    target = args[0]
    
    if target == "..":
        # Подняться на уровень выше
        if current_dir_in_terminal != "~":
            current_dir_in_terminal = "~"
    elif target.startswith("~"):
        current_dir_in_terminal = "~"
    else:
        # В реальной реализации можно добавить поддержку поддиректорий
        current_dir_in_terminal = f"~/{target}"
    
    print(f"Changed directory to {current_dir_in_terminal}")

def show_command_history():
    """Команда history - история команд"""
    pass
def show_environment_vars(env_vars):
    """Команда env - переменные окружения"""
    for key, value in sorted(env_vars.items()):
        print(f"{key}={value}")

def set_environment_var(args, env_vars):
    """Команда set - установка переменной окружения"""
    if len(args) >= 1:
        if "=" in args[0]:
            key, value = args[0].split("=", 1)
            env_vars[key] = value
            print(f"Environment variable {key} set to {value}")
        else:
            print(f"{RED_TEXT}Invalid syntax. Usage: set VARIABLE=value{RESET}")
    else:
        show_environment_vars(env_vars)

# ==================== WINDOWS КОМАНДЫ ====================

def show_network_stats():
    """netstat - реальная сетевая статистика"""
    print(f"\n{CYAN}AirQuantinum Active Connections{RESET}\n")
    
    if PSUTIL_AVAILABLE:
        try:
            connections = psutil.net_connections(kind='inet')
            
            if connections:
                print(f"  {'Proto':<6} {'Local Address':<25} {'Remote Address':<25} {'State':<15}")
                print(f"  {'-' * 6} {'-' * 25} {'-' * 25} {'-' * 15}")
                
                # Показываем первые 30 соединений
                for conn in connections[:30]:
                    proto = "TCP" if conn.type == socket.SOCK_STREAM else "UDP"
                    local = f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "*:*"
                    remote = f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "*:*"
                    state = conn.status if conn.status else "STATELESS"
                    print(f"  {proto:<6} {local:<25} {remote:<25} {state:<15}")
                
                print(f"\n{DIM}Total connections: {len(connections)}{RESET}")
            else:
                print(f"{DIM}No active connections{RESET}")
        except (psutil.AccessDenied, PermissionError):
            print(f"{YELLOW}Access denied. Run as administrator for full info.{RESET}")
            _show_basic_connections()
    else:
        _show_basic_connections()
    
    print(f"\n{CYAN}Local peers:{RESET} {', '.join(_AQ_PEERS) or 'none'}")


def _show_basic_connections():
    """Базовая информация о соединениях"""
    net_info = get_real_network_info()
    print(f"  {YELLOW}Hostname:{RESET} {net_info['hostname']}")
    print(f"  {YELLOW}Local IP:{RESET} {net_info['local_ip']}")
    print(f"  {YELLOW}Interfaces:{RESET} {len(net_info['interfaces'])}")
    
    print(f"  {GREEN}LAN peers: {len(_AQ_PEERS)}{RESET}")
def create_directory_advanced(args):
    """Команда mkdir - создание директории"""
    if not args:
        print(f"{RED_TEXT}The syntax of the command is incorrect.{RESET}")
        return
    
    dir_name = args[0]
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    new_dir = os.path.join(user_dir, dir_name)
    
    try:
        os.makedirs(new_dir, exist_ok=True)
        print(f"Directory created: {dir_name}")
    except Exception as e:
        add_log('ERROR','Error creating directory [1049]')
        print(f"{RED_TEXT}Error creating directory: {e}{RESET}")

def _inside_dir(path, root):
    """True, если путь (с учётом символических ссылок) лежит строго внутри root"""
    real_p = os.path.realpath(path)
    real_r = os.path.realpath(root)
    if real_p == real_r:
        return False
    try:
        return os.path.commonpath([real_p, real_r]) == real_r
    except ValueError:
        return False

def delete_files_advanced(args):
    """Securely delete only files under the signed-in user's home."""
    if not args or not logged_in or not current_user:
        print(f"{RED_TEXT}Could not find files.{RESET}"); return
    import glob
    home=_user_home(); pattern=args[0]
    matches=[p for p in glob.glob(os.path.join(home,pattern)) if _inside_user_home(p,home)]
    if not matches: print(f"{RED_TEXT}Could not find files.{RESET}"); return
    removed=0
    for path in matches:
        if not os.path.isfile(path) or os.path.islink(path): continue
        ok,msg=_extension_guard(path,"delete")
        if not ok: print(f"{RED_TEXT}{msg}: {os.path.basename(path)}{RESET}"); continue
        try: os.remove(path); removed+=1
        except OSError as exc: add_log("ERROR",f"Delete failed: {exc}")
    print(f"{removed} file(s) deleted.")


def copy_files_advanced(args):
    """Команда copy - копирование файлов"""
    if len(args) < 2:
        print(f"{RED_TEXT}The syntax of the command is incorrect.{RESET}")
        return
    
    source = args[0]
    destination = args[1]
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    src_path = os.path.join(user_dir, source)
    dst_path = os.path.join(user_dir, destination)
    
    try:
        if os.path.isfile(src_path):
            import shutil
            shutil.copy2(src_path, dst_path)
            print(f"        1 file(s) copied.")
        else:
            print(f"{RED_TEXT}File not found.{RESET}")
    except Exception as e:
        add_log('ERROR','Error copying file [1051]')
        print(f"{RED_TEXT}Error copying file: {e}{RESET}")

def move_files_advanced(args):
    """Команда move - перемещение файлов"""
    if len(args) < 2:
        print(f"{RED_TEXT}The syntax of the command is incorrect.{RESET}")
        return
    
    source = args[0]
    destination = args[1]
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    src_path = os.path.join(user_dir, source)
    dst_path = os.path.join(user_dir, destination)
    
    try:
        if os.path.exists(src_path):
            import shutil
            shutil.move(src_path, dst_path)
            print(f"        1 file(s) moved.")
        else:
            print(f"{RED_TEXT}File not found.{RESET}")
    except Exception as e:
        add_log('ERROR','Error moving file [1052]')
        print(f"{RED_TEXT}Error moving file: {e}{RESET}")

def display_file_content(args):
    """Команда type - отображение содержимого файла"""
    if not args:
        print(f"{RED_TEXT}The system cannot find the file specified.{RESET}")
        return
    
    filename = args[0]
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    file_path = os.path.join(user_dir, filename)
    if os.path.splitext(filename)[1].lower() == ".xairq":
        print(f"{RED_TEXT}.xairq files are sealed and cannot be read.{RESET}")
        return
    
    try:
        if os.path.isfile(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                print(content)
        else:
            print(f"{RED_TEXT}The system cannot find the file specified.{RESET}")
    except Exception as e:
        add_log('ERROR','Error reading file [1053]')
        print(f"{RED_TEXT}Error reading file: {e}{RESET}")

def display_file_paged(args):
    """Команда more - постраничное отображение файла"""
    if not args:
        print(f"{RED_TEXT}The system cannot find the file specified.{RESET}")
        return
    
    filename = args[0]
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    file_path = os.path.join(user_dir, filename)
    
    try:
        if os.path.isfile(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            page_size = 20
            for i in range(0, len(lines), page_size):
                page_lines = lines[i:i + page_size]
                for line in page_lines:
                    print(line.rstrip())
                
                if i + page_size < len(lines):
                    input("-- More --")
        else:
            print(f"{RED_TEXT}The system cannot find the file specified.{RESET}")
    except Exception as e:
        print(f"{RED_TEXT}Error reading file: {e}{RESET}")

def find_in_files(args):
    """Команда find - поиск текста в файлах"""
    if len(args) < 2:
        print(f"{RED_TEXT}The syntax of the command is incorrect.{RESET}")
        return
    
    search_text = args[0].strip('"')
    filename = args[1]
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    file_path = os.path.join(user_dir, filename)
    if os.path.splitext(filename)[1].lower() == ".xairq":
        print(f"{RED_TEXT}.xairq files are sealed and cannot be read.{RESET}")
        return
    
    try:
        if os.path.isfile(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            found = False
            for i, line in enumerate(lines, 1):
                if search_text.lower() in line.lower():
                    print(f"    {i}: {line.rstrip()}")
                    found = True
            
            if not found:
                print(f"{RED_TEXT}No matching lines found.{RESET}")
        else:
            print(f"{RED_TEXT}The system cannot find the file specified.{RESET}")
    except Exception as e:
        print(f"{RED_TEXT}Error searching file: {e}{RESET}")

def display_directory_tree(args):
    """Команда tree - отображение дерева директорий"""
    path = args[0] if args else "."
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    
    def print_tree(directory, prefix=""):
        try:
            items = sorted(os.listdir(directory))
            for i, item in enumerate(items):
                is_last = i == len(items) - 1
                item_path = os.path.join(directory, item)
                
                if is_last:
                    print(f"{prefix}└── {item}")
                    new_prefix = prefix + "    "
                else:
                    print(f"{prefix}├── {item}")
                    new_prefix = prefix + "│   "
                
                if os.path.isdir(item_path):
                    print_tree(item_path, new_prefix)
        except PermissionError:
            print(f"{prefix}└── [Permission Denied]")
    
    print(f"{user_dir}")
    print_tree(user_dir)

def check_disk_advanced(args):
    """chkdsk - реальная проверка диска"""
    print(f"\n{CYAN}The type of the file system is AIRQ.{RESET}")
    print(f"Volume label is AirQuantinum.")
    print(f"\nChecking AirQuantinum filesystem integrity...")
    
    # Реальная проверка
    errors = 0
    warnings = 0
    
    # Проверка структуры директорий
    for directory in ALL_DIRECTORIES:
        if not os.path.exists(directory):
            warnings += 1
            try:
                os.makedirs(directory, exist_ok=True)
            except:
                errors += 1
    
    # Проверка размеров
    disk = get_real_disk_info()
    
    total_kb = disk['total'] // 1024
    used_kb = disk['used'] // 1024
    free_kb = disk['free'] // 1024
    
    print(f"\nFilesystem check complete.")
    if errors:
        print(f"  {RED_TEXT}✗ Found {errors} critical errors{RESET}")
    if warnings:
        print(f"  {YELLOW}⚠ Found {warnings} warnings (auto-fixed){RESET}")
    if not errors and not warnings:
        print(f"  {GREEN}✓ No problems found{RESET}")
    
    print(f"\n   {total_kb:>15,} KB total disk space.")
    print(f"   {used_kb:>15,} KB used.")
    print(f"   {free_kb:>15,} KB available.")
    print(f"   {AQ_MEMORY_USED // 1024:>15,} KB used by AirQuantinum.")
    
    # AirQuantinum specific
    update_memory_usage()
    print(f"\n{CYAN}AirQuantinum specific:{RESET}")
    print(f"   Total directories: {len(ALL_DIRECTORIES)}")
    print(f"   Memory limit: {format_size(AQ_MEMORY_LIMIT)}")
    print(f"   Memory used:  {format_size(AQ_MEMORY_USED)}")
    print(f"   Reservation:  {format_size(AQ_DISK_RESERVED)}")
def format_disk_advanced(args):
    """format - форматирование AirQuantinum (только AQ-данные)"""
    if not args:
        print(f"{RED_TEXT}Invalid drive specification.{RESET}")
        print(f"Usage: format AQ:")
        return
    
    drive = args[0].upper()
    
    # Защищаем системные диски
    if drive in ["C:", "D:", "/", "/HOME"]:
        print(f"{RED_TEXT}╔══════════════════════════════════════════╗{RESET}")
        print(f"{RED_TEXT}║  CANNOT FORMAT REAL SYSTEM DRIVE!        ║{RESET}")
        print(f"{RED_TEXT}║  AirQuantinum cannot format real disks.  ║{RESET}")
        print(f"{RED_TEXT}║  Use 'format AQ:' to reset AirQuantinum. ║{RESET}")
        print(f"{RED_TEXT}╚══════════════════════════════════════════╝{RESET}")
        return
    
    if drive != "AQ:":
        print(f"{RED_TEXT}Only AQ: drive can be formatted (AirQuantinum partition).{RESET}")
        return
    
    print(f"\n{YELLOW}{'═' * 50}{RESET}")
    print(f"{YELLOW}WARNING! AirQuantinum factory reset!{RESET}")
    print(f"{YELLOW}All AirQuantinum data will be erased:{RESET}")
    print(f"  • {len(ALL_DIRECTORIES)} directories")
    print(f"  • All user accounts")
    print(f"  • All custom apps")
    print(f"  • All messages and saves")
    print(f"{YELLOW}{'═' * 50}{RESET}")
    
    confirm = input(f"\n{YELLOW}Type 'FORMAT AQ' to confirm:{RESET} ")
    if confirm == "FORMAT AQ":
        print(f"\n{CYAN}Formatting AirQuantinum partition...{RESET}")
        
        # Реальное форматирование
        try:
            release_disk_space()
            if os.path.exists(AIRQ_ROOT):
                # Не удаляем сам root, удаляем содержимое
                for item in os.listdir(AIRQ_ROOT):
                    item_path = os.path.join(AIRQ_ROOT, item)
                    try:
                        if os.path.isdir(item_path):
                            shutil.rmtree(item_path)
                        else:
                            os.remove(item_path)
                    except:
                        pass
            
            # Восстанавливаем структуру
            init_filesystem()
            
            print(f"{GREEN}✓ Format complete.{RESET}")
            print(f"{GREEN}✓ Filesystem rebuilt: {len(ALL_DIRECTORIES)} directories{RESET}")
            print(f"Volume label: AirQuantinum")
            add_log("WARNING", "AQ: drive formatted [2002]")
        except Exception as e:
            print(f"{RED_TEXT}Format failed: {e}{RESET}")
    else:
        print(f"Format cancelled.")
def manage_encryption(args):
    """Команда cipher - управление шифрованием"""
    if not args:
        print(f"{CYAN}Listing encrypted files:{RESET}")
        print(f"No encrypted files found.")
        return
    
    action = args[0].upper()
    if action == "/E":
        print(f"{GREEN}Encryption enabled for new files.{RESET}")
    elif action == "/D":
        print(f"{GREEN}Encryption disabled.{RESET}")
    else:
        print(f"{RED_TEXT}Invalid parameter.{RESET}")

def registry_operations(args):
    """Команда reg - операции с реестром"""
    if not args:
        print(f"{RED_TEXT}ERROR: Invalid syntax.{RESET}")
        print(f"Type \"REG /?\" for usage.")
        return
    
    operation = args[0].upper()
    if operation == "QUERY":
        print(f"{CYAN}HKEY_CURRENT_USER\\Software\\AirQuantinum{RESET}")
        print(f"    Theme    REG_SZ    {theme}")
        print(f"    Language REG_SZ    {language}")
        print(f"    Version  REG_SZ    {VERSION}")
    elif operation == "ADD":
        print(f"{GREEN}The operation completed successfully.{RESET}")
    else:
        print(f"{RED_TEXT}Unsupported operation.{RESET}")

def schedule_tasks(args):
    """Команда schtasks - планирование задач"""
    if not args:
        print(f"{CYAN}Folder: \\{RESET}")
        print(f"TaskName                                 Next Run Time          Status")
        print(f"======================================== ====================== ===============")
        print(f"\\AirQuantinum Backup                    {datetime.now().strftime('%m/%d/%Y %I:%M:%S %p')}  Ready")
        return
    
    action = args[0].upper()
    if action == "/CREATE":
        print(f"{GREEN}SUCCESS: The scheduled task \"{args[2] if len(args) > 2 else 'Task'}\" has been created.{RESET}")
    elif action == "/DELETE":
        print(f"{GREEN}SUCCESS: The scheduled task has been deleted.{RESET}")

def shutdown_system(args):
    """Команда shutdown - выключение системы"""
    if not args:
        print(f"{RED_TEXT}Usage: shutdown [/s | /r | /l] [/t xxx]{RESET}")
        return
    
    action = args[0].lower()
    if action == "/s":
        print(f"{YELLOW}System shutting down...{RESET}")
        time.sleep(2)
        print(f"{GREEN}System shut down.{RESET}")
    elif action == "/r":
        print(f"{YELLOW}System restarting...{RESET}")
        time.sleep(2)
        print(f"{GREEN}System restarted.{RESET}")
    elif action == "/l":
        print(f"{YELLOW}Logging off...{RESET}")
        time.sleep(1)
        # В реальности это должно завершить сессию
        print(f"{GREEN}Logged off.{RESET}")

# ==================== LINUX КОМАНДЫ ====================

def list_directory_linux(args):
    """Команда ls - список файлов в стиле Linux"""
    path = args[0] if args else "."
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    
    try:
        items = os.listdir(user_dir)
        for item in sorted(items):
            full_path = os.path.join(user_dir, item)
            if os.path.isdir(full_path):
                print(f"{CYAN}{item}/{RESET}")
            else:
                print(item)
    except Exception as e:
        print(f"{RED_TEXT}ls: cannot access '{path}': No such file or directory{RESET}")

def print_current_directory():
    """Команда pwd - текущая директория"""
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    print(user_dir)

def remove_directory_advanced(args):
    """Команда rmdir - удаление директории"""
    if not args:
        print(f"{RED_TEXT}rmdir: missing operand{RESET}")
        return
    
    dir_name = args[0]
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    target_dir = os.path.join(user_dir, dir_name)
    
    try:
        if os.path.isdir(target_dir):
            os.rmdir(target_dir)
            print(f"Directory '{dir_name}' removed.")
        else:
            print(f"{RED_TEXT}rmdir: failed to remove '{dir_name}': No such file or directory{RESET}")
    except OSError:
        add_log('ERROR','OS ERROR [1054]')
        print(f"{RED_TEXT}rmdir: failed to remove '{dir_name}': Directory not empty{RESET}")
    except Exception as e:
        print(f"{RED_TEXT}rmdir: error: {e}{RESET}")

def remove_files_advanced(args):
    """Команда rm - удаление файлов"""
    if not args:
        print(f"{RED_TEXT}rm: missing operand{RESET}")
        return
    
    filename = args[0]
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    file_path = os.path.join(user_dir, filename)
    
    try:
        if os.path.isfile(file_path):
            os.remove(file_path)
            print(f"File '{filename}' removed.")
        else:
            print(f"{RED_TEXT}rm: cannot remove '{filename}': No such file or directory{RESET}")
    except Exception as e:
        print(f"{RED_TEXT}rm: error: {e}{RESET}")

def copy_files_linux(args):
    """Команда cp - копирование файлов"""
    if len(args) < 2:
        print(f"{RED_TEXT}cp: missing destination file operand after '{args[0] if args else ''}'{RESET}")
        return
    
    source = args[0]
    destination = args[1]
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    src_path = os.path.join(user_dir, source)
    dst_path = os.path.join(user_dir, destination)
    
    try:
        if os.path.isfile(src_path):
            import shutil
            shutil.copy2(src_path, dst_path)
            print(f"Copied '{source}' to '{destination}'.")
        else:
            print(f"{RED_TEXT}cp: cannot stat '{source}': No such file or directory{RESET}")
    except Exception as e:
        print(f"{RED_TEXT}cp: error: {e}{RESET}")

def move_files_linux(args):
    """Команда mv - перемещение файлов"""
    if len(args) < 2:
        print(f"{RED_TEXT}mv: missing destination file operand after '{args[0] if args else ''}'{RESET}")
        return
    
    source = args[0]
    destination = args[1]
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    src_path = os.path.join(user_dir, source)
    dst_path = os.path.join(user_dir, destination)
    
    try:
        if os.path.exists(src_path):
            import shutil
            shutil.move(src_path, dst_path)
            print(f"Moved '{source}' to '{destination}'.")
        else:
            print(f"{RED_TEXT}mv: cannot stat '{source}': No such file or directory{RESET}")
    except Exception as e:
        print(f"{RED_TEXT}mv: error: {e}{RESET}")

def cat_file(args):
    """Команда cat - отображение файла"""
    if not args:
        print(f"{RED_TEXT}cat: missing file operand{RESET}")
        return
    
    filename = args[0]
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    file_path = os.path.join(user_dir, filename)
    if os.path.splitext(filename)[1].lower() == ".xairq":
        print(f"{RED_TEXT}.xairq files are sealed and cannot be read.{RESET}")
        return
    
    try:
        if os.path.isfile(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                print(f.read(), end='')
        else:
            print(f"{RED_TEXT}cat: {filename}: No such file or directory{RESET}")
    except Exception as e:
        print(f"{RED_TEXT}cat: error: {e}{RESET}")

def grep_files(args):
    """Команда grep - поиск в файлах"""
    if len(args) < 2:
        print(f"{RED_TEXT}grep: missing file operand{RESET}")
        return
    
    pattern = args[0]
    filename = args[1]
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    file_path = os.path.join(user_dir, filename)
    if os.path.splitext(filename)[1].lower() == ".xairq":
        print(f"{RED_TEXT}.xairq files are sealed and cannot be read.{RESET}")
        return
    
    try:
        if os.path.isfile(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            for line_num, line in enumerate(lines, 1):
                if pattern in line:
                    print(f"{filename}:{line_num}:{line.rstrip()}")
        else:
            print(f"{RED_TEXT}grep: {filename}: No such file or directory{RESET}")
    except Exception as e:
        print(f"{RED_TEXT}grep: error: {e}{RESET}")

def process_status(args):
    """Команда ps - статус процессов"""
    processes = get_all_processes()
    print(f"  PID TTY          TIME CMD")
    for pid, proc in processes.items():
        tty = "pts/0" if proc.get('type') == 'user' else "?"
        cpu_time = f"{random.randint(0, 10):02d}:{random.randint(0, 59):02d}.{random.randint(0, 99):02d}"
        print(f"{pid:>5} {tty:<12} {cpu_time} {proc['name']}")

def kill_process_linux(args):
    """Команда kill - завершение процесса"""
    if not args:
        print(f"{RED_TEXT}kill: usage: kill [-s sigspec | -n signum | -sigspec] pid | jobspec ...{RESET}")
        return
    
    try:
        pid = int(args[0])
        if stop_process(pid):
            print(f"Process {pid} terminated.")
        else:
            print(f"{RED_TEXT}kill: ({pid}) - No such process{RESET}")
    except ValueError:
        print(f"{RED_TEXT}kill: invalid process id: '{args[0]}'{RESET}")

def top_processes():
    """top - реальный мониторинг процессов"""
    stats = get_system_stats()
    mem_info = get_real_memory_info()
    cpu_info = get_real_cpu_info()
    
    uptime_sec = get_real_uptime_seconds()
    h = uptime_sec // 3600
    m = (uptime_sec % 3600) // 60
    
    print(f"{CYAN}top - {datetime.now().strftime('%H:%M:%S')} up {h}h {m}m,  "
          f"AirQuantinum {VERSION},  load average: {stats['cpu_usage']:.2f}{RESET}")
    
    aq_procs = get_all_processes()
    print(f"Tasks: {len(aq_procs)} total AirQuantinum,   "
          f"{sum(1 for p in aq_procs.values() if p.get('status') == 'running')} running")
    
    print(f"%Cpu(s):  {stats['cpu_usage']:5.1f} us,  "
          f"{100 - stats['cpu_usage']:5.1f} id   "
          f"({cpu_info['cores']} cores @ {cpu_info['frequency']} MHz)")
    
    total_kb = mem_info['total'] // 1024
    free_kb = mem_info['available'] // 1024
    used_kb = mem_info['used'] // 1024
    
    print(f"KiB Mem :  {total_kb:>10,} total,  {free_kb:>10,} free,  {used_kb:>10,} used")
    print(f"AirQuantinum:  {format_size(AQ_MEMORY_LIMIT):>10} limit, "
          f"{format_size(AQ_MEMORY_LIMIT - AQ_MEMORY_USED):>10} free, "
          f"{format_size(AQ_MEMORY_USED):>10} used")
    print()
    print(f"  PID USER         %CPU  %MEM     TIME+    COMMAND")
    
    # Сортируем по CPU
    sorted_procs = sorted(aq_procs.values(), key=lambda x: x.get('cpu', 0), reverse=True)
    
    for proc in sorted_procs[:15]:
        pid = proc['pid']
        user = current_user if proc.get('type') == 'user' else 'aqsystem'
        cpu = proc.get('cpu', 0)
        mem = proc.get('memory', 0)
        
        # Время с момента запуска
        try:
            started = datetime.fromisoformat(proc.get('started', datetime.now().isoformat()))
            elapsed = (datetime.now() - started).total_seconds()
            mins = int(elapsed // 60)
            secs = int(elapsed % 60)
            time_str = f"{mins:02d}:{secs:02d}"
        except:
            time_str = "00:00"
        
        cmd = proc['name'][:30]
        print(f"{pid:>5} {user:<12} {cpu:>5.1f} {mem:>5.1f}  {time_str:>8}  {cmd}")
def disk_free_space():
    """df - реальное свободное место"""
    disk = get_real_disk_info()
    aq_disk = get_disk_info() or {}
    
    total_kb = disk['total'] // 1024
    used_kb = disk['used'] // 1024
    available_kb = disk['free'] // 1024
    use_percent = int(disk['percent'])
    
    print(f"Filesystem        1K-blocks       Used   Available Use%  Mounted on")
    print(f"AirQuantinum   {total_kb:>10,} {used_kb:>10,}  {available_kb:>10,} {use_percent:>3}%  {AIRQ_ROOT}")
    
    # AirQuantinum partition
    aq_used_kb = AQ_MEMORY_USED // 1024
    aq_limit_kb = AQ_MEMORY_LIMIT // 1024
    aq_free_kb = aq_limit_kb - aq_used_kb
    aq_percent = int((AQ_MEMORY_USED / AQ_MEMORY_LIMIT * 100)) if AQ_MEMORY_LIMIT > 0 else 0
    
    print(f"AQ-Partition   {aq_limit_kb:>10,} {aq_used_kb:>10,}  {aq_free_kb:>10,} {aq_percent:>3}%  /aq")
def disk_usage(args):
    """du - реальное использование диска"""
    if args and args[0]:
        target = args[0]
        if target.startswith('~'):
            target = os.path.expanduser(target)
    else:
        target = os.path.join(AIRQ_USERS, current_user.lower()) if current_user else AIRQ_ROOT
    
    if not os.path.exists(target):
        print(f"{RED_TEXT}du: cannot access '{target}': No such file or directory{RESET}")
        return
    
    def get_dir_size(directory):
        total = 0
        items = 0
        try:
            for dirpath, dirnames, filenames in os.walk(directory):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    try:
                        total += os.path.getsize(filepath)
                        items += 1
                    except OSError:
                        pass
        except OSError:
            pass
        return total, items
    
    # Показываем поддиректории
    if os.path.isdir(target):
        try:
            for item in sorted(os.listdir(target)):
                item_path = os.path.join(target, item)
                if os.path.isdir(item_path):
                    size, count = get_dir_size(item_path)
                    size_kb = size // 1024
                    print(f"{size_kb:>10}  {item_path}")
        except PermissionError:
            print(f"{RED_TEXT}Permission denied{RESET}")
    
    total_size, total_items = get_dir_size(target)
    total_kb = total_size // 1024
    print(f"{total_kb:>10}  {target}  ({total_items} files)")
def change_permissions(args):
    """Команда chmod - изменение прав"""
    if len(args) < 2:
        print(f"{RED_TEXT}chmod: missing operand after '{args[0] if args else ''}'{RESET}")
        return
    
    mode = args[0]
    filename = args[1]
    print(f"{GREEN}Permissions changed for '{filename}' to {mode}{RESET}")

def change_ownership(args):
    """Команда chown - изменение владельца"""
    if len(args) < 2:
        print(f"{RED_TEXT}chown: missing operand after '{args[0] if args else ''}'{RESET}")
        return
    
    owner = args[0]
    filename = args[1]
    print(f"{GREEN}Ownership of '{filename}' changed to {owner}{RESET}")

# ==================== AIRQUANTINUM КОМАНДЫ ====================

def airquantinum_info():
    """aqinfo - полная информация о AirQuantinum"""
    update_memory_usage()
    mem_info = get_real_memory_info()
    disk_info = get_real_disk_info()
    cpu_info = get_real_cpu_info()
    net_info = get_real_network_info()
    
    print(f"\n{CYAN}╔══════════════════════════════════════════════════╗{RESET}")
    print(f"{CYAN}║       AirQuantinum {EDITION:<28} ║{RESET}")
    print(f"{CYAN}╠══════════════════════════════════════════════════╣{RESET}")
    print(f"{CYAN}║{RESET}  Version:        {VERSION:<32}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Codename:       {CODENAME:<32}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Build:          {BUILD:<32}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Kernel:         {KERNEL_VERSION:<32}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Architecture:   {ARCHITECTURE:<32}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Release Date:   {RELEASE_DATE:<32}{CYAN}║{RESET}")
    print(f"{CYAN}╠══════════════════════════════════════════════════╣{RESET}")
    print(f"{CYAN}║       USER & SESSION                             ║{RESET}")
    print(f"{CYAN}╠══════════════════════════════════════════════════╣{RESET}")
    print(f"{CYAN}║{RESET}  Current User:   {(current_user or 'Guest'):<32}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Account Type:   {account_type:<32}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Online Status:  {online_status:<32}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Uptime:         {get_uptime():<32}{CYAN}║{RESET}")
    print(f"{CYAN}╠══════════════════════════════════════════════════╣{RESET}")
    print(f"{CYAN}║       HARDWARE                                   ║{RESET}")
    print(f"{CYAN}╠══════════════════════════════════════════════════╣{RESET}")
    print(f"{CYAN}║{RESET}  CPU:            {cpu_info['name'][:32]:<32}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  CPU Cores:      {cpu_info['cores']:<32}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  CPU Frequency:  {cpu_info['frequency']} MHz".ljust(50) + f"{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Total RAM:      {format_size(mem_info['total']):<32}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Used RAM:       {format_size(mem_info['used'])} ({mem_info['percent']:.1f}%)".ljust(50) + f"{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Free RAM:       {format_size(mem_info['available']):<32}{CYAN}║{RESET}")
    print(f"{CYAN}╠══════════════════════════════════════════════════╣{RESET}")
    print(f"{CYAN}║       AIRQUANTINUM STORAGE                       ║{RESET}")
    print(f"{CYAN}╠══════════════════════════════════════════════════╣{RESET}")
    print(f"{CYAN}║{RESET}  AQ Memory Limit: {format_size(AQ_MEMORY_LIMIT):<31}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  AQ Memory Used:  {format_size(AQ_MEMORY_USED):<31}{CYAN}║{RESET}")
    aq_percent = (AQ_MEMORY_USED / AQ_MEMORY_LIMIT * 100) if AQ_MEMORY_LIMIT else 0
    print(f"{CYAN}║{RESET}  AQ Usage:        {aq_percent:.1f}%".ljust(50) + f"{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Disk Reserved:   {format_size(AQ_DISK_RESERVED):<31}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Disk Total:      {format_size(disk_info['total']):<31}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Disk Free:       {format_size(disk_info['free']):<31}{CYAN}║{RESET}")
    print(f"{CYAN}╠══════════════════════════════════════════════════╣{RESET}")
    print(f"{CYAN}║       NETWORK                                    ║{RESET}")
    print(f"{CYAN}╠══════════════════════════════════════════════════╣{RESET}")
    print(f"{CYAN}║{RESET}  Hostname:       {net_info['hostname'][:32]:<32}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Local IP:       {net_info['local_ip']:<32}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  Interfaces:     {len(net_info['interfaces']):<32}{CYAN}║{RESET}")
    print(f"{CYAN}║{RESET}  LAN:            {_aq_profile().get('name','not joined')[:32]:<32}{CYAN}║{RESET}")
    print(f"{CYAN}╚══════════════════════════════════════════════════╝{RESET}")
def airquantinum_stats():
    """Команда aqstats - статистика пользователя"""
    user_data = get_current_user_data()
    if not user_data:
        print("No user data available")
        return
    
    stats = user_data.get('stats', {})
    profile = user_data.get('profile', {})
    
    print(f"{CYAN}User Statistics for {current_user}{RESET}")
    print(f"Level: {stats.get('level', 1)}")
    print(f"XP: {stats.get('xp', 0)}")
    print(f"Games Played: {stats.get('games_played', 0)}")
    print(f"Apps Installed: {stats.get('apps_installed', 0)}")
    print(f"Messages Sent: {stats.get('messages_sent', 0)}")
    print(f"Friends: {len(stats.get('friends', []))}")
    print(f"Account Created: {profile.get('created', 'Unknown')}")
    print(f"Last Login: {profile.get('last_login', 'Unknown')}")
    print(f"Theme: {theme}")
    print(f"Language: {language}")

def airquantinum_config(args):
    """Команда aqconfig - конфигурация"""
    global theme, language, AQ_MEMORY_LIMIT, auto_save
    
    if not args:
        print(f"{CYAN}Available configuration options:{RESET}")
        print(f"  theme - Set UI theme")
        print(f"  language - Set language")
        print(f"  memory - Set memory limit")
        print(f"  auto_save - Toggle auto save")
        return
    
    option = args[0].lower()
    if option == "theme":
        new_theme = args[1] if len(args) > 1 else input("Enter theme name: ")
        theme = new_theme
        notify(f"Theme set to: {new_theme}", "success")
    elif option == "language":
        new_lang = args[1] if len(args) > 1 else input("Enter language code: ")
        language = new_lang
        notify(f"Language set to: {new_lang}", "success")
    elif option == "memory":
        if len(args) > 1:
            try:
                new_memory = int(args[1]) * 1024
                AQ_MEMORY_LIMIT = new_memory
                notify(f"Memory limit set to: {args[1]} KB", "success")
            except ValueError:
                print(f"{RED_TEXT}Invalid memory value{RESET}")
    elif option == "auto_save":
        auto_save = not auto_save
        notify(f"Auto save: {'enabled' if auto_save else 'disabled'}", "success")
def airquantinum_backup(args):
    """Команда aqbackup - резервное копирование"""
    backup_name = args[0] if args else f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    backup_file = os.path.join(AIRQ_BACKUPS, f"{backup_name}.airqbkp")
    
    try:
        os.makedirs(AIRQ_BACKUPS, exist_ok=True)
        # Создаем простой бэкап
        import tempfile
        safe_name = os.path.basename(backup_name)
        if safe_name != backup_name or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", safe_name):
            raise ValueError("Backup name must use only letters, digits, _ and -")
        user_dir = os.path.join(AIRQ_USERS, str(current_user).lower()) if current_user else None
        if not user_dir or not os.path.isdir(user_dir):
            raise ValueError("No signed-in user's data directory is available")
        files = {}
        total = 0
        for entry in sorted(os.scandir(user_dir), key=lambda item: item.name):
            if entry.is_symlink() or not entry.is_file(follow_symlinks=False):
                continue
            if not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}\\.(?:airq|cairq)", entry.name):
                continue
            size = entry.stat(follow_symlinks=False).st_size
            total += size
            if total > 8 * 1024 * 1024:
                raise ValueError("User backup exceeds 8 MiB")
            raw = Path(entry.path).read_bytes()
            files[entry.name] = {"bytes_hex": raw.hex(), "sha256": hashlib.sha256(raw).hexdigest()}
        if not files:
            raise ValueError("No supported user data files found to back up")
        backup_data = {"format":"airq-user-backup-v1", "version":VERSION, "user":str(current_user).lower(),
                       "timestamp":datetime.now().isoformat(), "files":files}
        payload=json.dumps(backup_data,sort_keys=True,separators=(",",":" )).encode("utf-8")
        fd,tmp=tempfile.mkstemp(prefix=".aq-backup-",dir=AIRQ_BACKUPS)
        try:
            with os.fdopen(fd,"wb") as stream:
                stream.write(payload); stream.flush(); os.fsync(stream.fileno())
            os.replace(tmp,backup_file)
        finally:
            if os.path.exists(tmp): os.remove(tmp)
        print(f"{GREEN}Backup created: {backup_name} ({len(files)} files, {total} bytes){RESET}")
    except Exception as e:
        print(f"{RED_TEXT}Backup failed: {e}{RESET}")

def airquantinum_restore(args):
    """Команда aqrestore - восстановление"""
    if not args:
        print(f"{RED_TEXT}Specify backup name to restore{RESET}")
        return
    
    backup_name = args[0]
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", backup_name):
        print(f"{RED_TEXT}Invalid backup name{RESET}"); return
    backup_file = os.path.join(AIRQ_BACKUPS, f"{backup_name}.airqbkp")
    try:
        if not current_user: raise ValueError("Sign in before restoring user data")
        if os.path.getsize(backup_file) > 10 * 1024 * 1024: raise ValueError("Backup exceeds 10 MiB")
        with open(backup_file,"r",encoding="utf-8") as stream: doc=json.load(stream)
        if not isinstance(doc,dict) or doc.get("format")!="airq-user-backup-v1" or doc.get("user")!=str(current_user).lower():
            raise ValueError("Backup format or user does not match")
        files=doc.get("files")
        if not isinstance(files,dict) or len(files)>2000: raise ValueError("Invalid backup file list")
        verified=[]; total=0
        for name,item in files.items():
            if not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}\\.(?:airq|cairq)",name) or not isinstance(item,dict): raise ValueError("Unsafe backup entry")
            raw=bytes.fromhex(item.get("bytes_hex","")); total+=len(raw)
            if total>8*1024*1024 or not hmac.compare_digest(item.get("sha256",""),hashlib.sha256(raw).hexdigest()): raise ValueError("Backup size or checksum invalid")
            verified.append((name,raw))
        if input("Verified backup. Type RESTORE to overwrite matching user files: ").strip()!="RESTORE":
            print("Restore cancelled"); return
        user_dir=os.path.join(AIRQ_USERS,str(current_user).lower()); os.makedirs(user_dir,exist_ok=True)
        for name,raw in verified: _atomic_write_bytes(os.path.join(user_dir,name),raw)
        print(f"{GREEN}Restored {len(verified)} files ({total} bytes){RESET}")
    except (OSError,UnicodeError,json.JSONDecodeError,ValueError,TypeError) as e:
        print(f"{RED_TEXT}Restore failed: {e}{RESET}")

def ping_server(host, port):
    """Compatibility diagnostic restricted to local IPv4 peers."""
    if not _aq_valid_peer(host): return -1, "unreachable"
    try:
        started=time.monotonic()
        with socket.create_connection((host,int(port)),timeout=1): pass
        return round((time.monotonic()-started)*1000,1), "online"
    except (OSError,ValueError): return -1, "unreachable"

def airquantinum_server(args):
    """Legacy terminal spelling retained as an alias for local peer status."""
    print("LAN:", _aq_profile().get("name", "not joined"), "| peers:", len(_AQ_PEERS))
    if args and args[0] == "disconnect":
        _AQ_PEERS.clear()
        print("Peer connections cleared; local membership retained")
    elif args and args[0] == "connect":
        if len(args) < 2: print("Usage: aqserver connect <local IPv4>")
        else:
            try: _aq_join(args[1]); print("Peer connected")
            except (ValueError, OSError) as exc: print("LAN:", exc)

def airquantinum_user(args):
    """Команда aquser - управление пользователем"""
    if not args:
        print(f"{CYAN}User commands:{RESET}")
        print(f"  info - Show user info")
        print(f"  friends - List friends")
        print(f"  settings - User settings")
        return
    
    action = args[0].lower()
    if action == "info":
        airquantinum_stats()
    elif action == "friends":
        user_data = get_current_user_data()
        if user_data:
            friends = user_data.get('stats', {}).get('friends', [])
            print(f"{CYAN}Friends ({len(friends)}):{RESET}")
            for friend in friends:
                print(f"  👤 {friend}")
        else:
            print("No user data")

def airquantinum_app(args):
    """Команда aqapp - управление приложениями"""
    if not args:
        print(f"{CYAN}App commands:{RESET}")
        print(f"  list - List installed apps")
        print(f"  install <app> - Install app")
        print(f"  uninstall <app> - Uninstall app")
        return
    
    action = args[0].lower()
    if action == "list":
        print(f"{CYAN}Installed applications:{RESET}")
        # Здесь можно добавить логику получения списка установленных приложений
        print(f"  • Terminal")
        print(f"  • File Manager")
        print(f"  • Notepad")

def airquantinum_build():
    """Команда aqbuild - BuildApps"""
    print(f"{CYAN}Launching BuildApps...{RESET}")
    # В реальной реализации здесь должен быть вызов BuildApps
    time.sleep(1)
    print(f"{GREEN}BuildApps ready!{RESET}")

def airquantinum_game():
    """Команда aqgame - игры"""
    print(f"{CYAN}Launching Games Menu...{RESET}")
    # В реальной реализации здесь должен быть вызов меню игр
    time.sleep(1)
    print(f"{GREEN}Games menu ready!{RESET}")

# ==================== ОСТАЛЬНЫЕ КОМАНДЫ ====================

def echo_command(args):
    """Команда echo - вывод текста"""
    if args:
        print(" ".join(args))
    else:
        print()

def manage_aliases(args):
    """Команда alias - управление алиасами"""
    if not args:
        print(f"{CYAN}Available aliases:{RESET}")
        print(f"  ll='ls -l'")
        print(f"  la='ls -la'")
        print(f"  cls='clear'")
        print(f"  del='rm'")
        print(f"  move='mv'")
        print(f"  copy='cp'")
        print(f"  dir='ls'")
        print(f"  md='mkdir'")
        print(f"  rd='rmdir'")
        print(f"  type='cat'")
        print(f"  more='less'")
        print(f"  ipconfig='ifconfig'")
        print(f"  tasklist='ps'")
        print(f"  taskkill='kill'")
    else:
        print(f"{GREEN}Alias management not implemented in this version{RESET}")

def remove_alias(args):
    """Команда unalias - удаление алиаса"""
    if args:
        print(f"{GREEN}Alias '{args[0]}' removed{RESET}")
    else:
        print(f"{RED_TEXT}unalias: usage: unalias name [name ...]{RESET}")

def which_command(args):
    """Команда which - поиск команды"""
    if args:
        command = args[0]
        # Проверяем, существует ли команда
        all_commands = [
            "systeminfo", "ipconfig", "tasklist", "ping", "netstat", "dir", "cd", "mkdir", "del",
            "copy", "move", "type", "more", "find", "tree", "chkdsk", "format", "cipher", "reg",
            "schtasks", "shutdown", "ls", "pwd", "rmdir", "rm", "cp", "mv", "cat", "grep", "ps",
            "kill", "top", "df", "du", "chmod", "chown", "aqinfo", "aqstats", "aqconfig", "aqbackup",
            "aqrestore", "aqserver", "aquser", "aqapp", "aqbuild", "aqgame", "echo", "whoami",
            "hostname", "date", "time", "uptime", "ver", "env", "set", "history", "alias", "unalias",
            "which", "where", "type", "help"
        ]
        if command in all_commands:
            print(f"/usr/bin/{command}")
        else:
            print(f"{RED_TEXT}which: no {command} in (/usr/bin){RESET}")

def where_command(args):
    """Команда where - поиск файлов"""
    if args:
        filename = args[0]
        user_dir = os.path.join(AIRQ_USERS, current_user.lower())
        file_path = os.path.join(user_dir, filename)
        if os.path.exists(file_path):
            print(file_path)
        else:
            print(f"{RED_TEXT}INFO: Could not find files for the given pattern.{RESET}")

def type_command(args):
    """Команда type - информация о команде"""
    if args:
        command = args[0]
        print(f"{command} is a built-in command")
    else:
        print(f"{RED_TEXT}type: usage: type command{RESET}")
        
def snake_game_demo():
    """Snake демо"""
    header("🐍 Snake Deluxe")
    
    notify("Snake game simulation", "info")
    
    score = 0
    for i in range(5):
        score += random.randint(10, 50)
        print(f"  🐍 Score: {score}")
        time.sleep(0.2)
    
    print(f"\n{GREEN}Game Over! Final score: {score}{RESET}")
    
    submit_score("Snake", score)
    add_xp(score // 10)
    
    input(t("press_enter"))

# ==================== BUILDAPPS ====================

  

def build_apps_creator():
    """BuildApps Studio"""
    global custom_apps
    
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    custom_apps_file = os.path.join(AIRQ_APPS, f"{current_user}_apps.airq")
    custom_apps = load_airq_file(custom_apps_file) or {}
    
    pid = start_process("BuildApps", "app")
    
    while True:
        header("🔨 BuildApps Studio")
        
        app_count = len(custom_apps)
        total_runs = sum(app.get('runs', 0) for app in custom_apps.values())
        
        print(f"{CYAN}Your apps: {app_count} | Total runs: {total_runs}{RESET}\n")
        
        print(f"0 - {t('back')}")
        print(f"1 - {t('create')} New App")
        print(f"2 - {t('my_apps')}")
        print(f"3 - {t('run_app')}")
        print(f"4 - {t('edit_app')}")
        print(f"5 - {t('delete')} App")
        print(f"6 - {t('export_file')} App")
        print(f"7 - {t('import_file')} App")
        print(f"8 - Command Reference")
        print(f"9 - Code Templates")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            stop_process(pid)
            return
        elif choice == 1:
            create_custom_app()
            custom_apps = load_airq_file(custom_apps_file) or {}
        elif choice == 2:
            list_custom_apps()
        elif choice == 3:
            run_custom_app_menu()
        elif choice == 4:
            edit_custom_app()
            custom_apps = load_airq_file(custom_apps_file) or {}
        elif choice == 5:
            delete_custom_app()
            custom_apps = load_airq_file(custom_apps_file) or {}
        elif choice == 6:
            export_custom_app()
        elif choice == 7:
            import_custom_app()
            custom_apps = load_airq_file(custom_apps_file) or {}
        elif choice == 8:
            show_buildapps_help()
        elif choice == 9:
            show_code_templates()
            custom_apps = load_airq_file(custom_apps_file) or {}

def create_custom_app():
    """Создание нового приложения"""
    global custom_apps
    
    header("🆕 Create New App")
    
    app_name = input(f"{YELLOW}App name:{RESET} ")
    if not app_name:
        notify(t('operation_cancelled'), "warning")
        return
    
    app_id = app_name.lower().replace(" ", "_").replace("-", "_")
    
    custom_apps_file = os.path.join(AIRQ_APPS, f"{current_user}_apps.airq")
    custom_apps = load_airq_file(custom_apps_file) or {}
    
    if app_id in custom_apps:
        notify("App with this name already exists!", "error")
        input(t("press_enter"))
        return
    
    app_desc = input(f"{YELLOW}Description:{RESET} ")
    app_version = input(f"{YELLOW}Version (default 1.0):{RESET} ") or "1.0"
    
    # Выбор иконки
    icons = ["📱", "🔧", "🎮", "📊", "💬", "📝", "🎵", "🌐", "⚡", "🔒"]
    print(f"\n{CYAN}Select icon:{RESET}")
    for i, icon in enumerate(icons, 1):
        print(f"  {i}. {icon}", end="")
        if i % 5 == 0:
            print()
    print()
    
    icon_choice = safe_input(f"{YELLOW}Icon (1-10):{RESET} ", int)
    app_icon = icons[icon_choice - 1] if icon_choice and 1 <= icon_choice <= 10 else "📱"
    
    print(f"\n{CYAN}Enter code (type 'END' to finish, 'CANCEL' to cancel):{RESET}")
    print(f"{DIM}Type 'help' for available commands{RESET}\n")
    
    code_lines = []
    line_num = 1
    
    while True:
        try:
            line = input(f"{DIM}{line_num:3}│{RESET} ")
            
            if line.upper() == "END":
                break
            elif line.upper() == "CANCEL":
                notify(t('operation_cancelled'), "warning")
                return
            elif line.lower() == "help":
                print(f"\n{CYAN}Quick commands: print(), input(), notify(), header(), sleep(){RESET}\n")
                continue
            
            code_lines.append(line)
            line_num += 1
        except KeyboardInterrupt:
            print()
            notify(t('operation_cancelled'), "warning")
            return
    
    if not code_lines:
        notify("No code entered!", "error")
        return
    
    app_code = "\n".join(code_lines)

    estimated_size = len(app_code.encode('utf-8')) + 1024  # + накладные расходы
    
    if not check_memory_available(estimated_size):
        notify(t("operation_cancelled_memory"), "error")
        input(t("press_enter"))
        return
    # Проверить синтаксис
    print(f"\n{CYAN}Checking syntax...{RESET}")
    try:
        compile(app_code, '<string>', 'exec')
        notify("Syntax OK!", "success")
    except SyntaxError as e:
        notify(f"Syntax error line {e.lineno}: {e.msg}", "error")
        retry = input(f"{YELLOW}Save anyway? (y/n):{RESET} ")
        if retry.lower() != 'y':
            return
    # После ввода кода, перед сохранением:
    print(f"\n{CYAN}Preview:{RESET}")
    for i, line in enumerate(code_lines, 1):
       print(f"{DIM}{i:3}│{RESET} {line}")

    # ... сохранить и запустить

    # Сохранить
    custom_apps[app_id] = {
        "name": app_name,
        "description": app_desc,
        "version": app_version,
        "icon": app_icon,
        "code": app_code,
        "author": current_user,
        "created": datetime.now().isoformat(),
        "modified": datetime.now().isoformat(),
        "runs": 0,
    }
    
    save_airq_file(custom_apps_file, custom_apps)
    
    user_data = get_current_user_data()
    if user_data:
        if "custom_apps" not in user_data:
            user_data["custom_apps"] = []
        if app_id not in user_data["custom_apps"]:
            user_data["custom_apps"].append(app_id)
        update_user_data(user_data)
    
    if len(custom_apps) == 1:
        unlock_achievement("create_app")
    
    add_xp(25)
    notify(f"App '{app_name}' created!", "success")
    
    run_now = input(f"\n{YELLOW}Run now? (y/n):{RESET} ")
    if run_now.lower() == 'y':
        run_custom_app(app_id)
    else:
        input(t("press_enter"))

def list_custom_apps():
    """Список приложений пользователя"""
    global custom_apps
    
    custom_apps_file = os.path.join(AIRQ_APPS, f"{current_user}_apps.airq")
    custom_apps = load_airq_file(custom_apps_file) or {}
    
    header(t("my_apps").upper())
    
    if not custom_apps:
        print(f"{DIM}No custom apps yet.{RESET}")
        print(f"\n{CYAN}Create your first app!{RESET}")
        input(t("press_enter"))
        return
    
    print(f"{'#':<3} {'Icon':<4} {'Name':<20} {'Ver':<6} {'Runs':<6} {'Modified'}")
    print("-" * 55)
    
    for i, (app_id, app) in enumerate(custom_apps.items(), 1):
        icon = app.get('icon', '📱')
        name = app.get('name', app_id)[:18]
        version = app.get('version', '1.0')
        runs = app.get('runs', 0)
        modified = app.get('modified', '')[:10]
        
        print(f"{i:<3} {icon:<4} {name:<20} {version:<6} {runs:<6} {modified}")
    
    print(f"\n{CYAN}Total: {len(custom_apps)} app(s){RESET}")
    input(f"\n{t('press_enter')}")

def run_custom_app_menu():
    """Меню запуска приложения"""
    global custom_apps
    
    custom_apps_file = os.path.join(AIRQ_APPS, f"{current_user}_apps.airq")
    custom_apps = load_airq_file(custom_apps_file) or {}
    
    if not custom_apps:
        notify("No custom apps. Create one first!", "warning")
        input(t("press_enter"))
        return
    
    header("▶️ Run Custom App")
    
    app_list = list(custom_apps.items())
    
    for i, (app_id, app) in enumerate(app_list, 1):
        icon = app.get('icon', '📱')
        name = app.get('name', app_id)
        version = app.get('version', '1.0')
        print(f"  {i}. {icon} {name} v{version}")
    
    print(f"\n0 - {t('back')}")
    
    choice = safe_input(f"\n{YELLOW}Run:{RESET} ", int)
    
    if choice and 1 <= choice <= len(app_list):
        run_custom_app(app_list[choice - 1][0])
# ЗАМЕНИТЬ СУЩЕСТВУЮЩУЮ run_custom_app() НА ЭТУ:
# ДОБАВИТЬ ПОСЛЕ СУЩЕСТВУЮЩИХ ФУНКЦИЙ ОШИБОК:
def show_blue_screen_timeout(app_name, timeout_seconds):
    """Синий экран смерти - таймаут приложения"""
    clear_screen()
    print(f"""
{BLUE}
   ╔══════════════════════════════════════════════════════════════════╗
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║          
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒  Timeout error  ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║                      
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║     
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║
   ╚══════════════════════════════════════════════════════════════════╝
    :| Looks like the app stopped responding...
    
    ---------------------------------------------------------
    That is not like an error in app nor AirQuantinum.
    To fix that, 
    you need to set the value of timeout higher than {min(timeout_seconds,29)}s
    ---------------------------------------------------------
    Error Code: TIMEOUT_{timeout_seconds}S
    Application: {app_name}
    Response Time: {timeout_seconds} seconds exceeded
    ---------------------------------------------------------
    
    System will return to main menu in 10 seconds...
    Press any key to continue immediately.
{RESET}
    """)
    
    try:
        time.sleep(10)
    except:
        pass

def show_yellow_security_screen(app_name, suspicious_operations,level):
    """Жёлтый экран безопасности - подозрительное приложение"""
    clear_screen()
    
    print(f"""
{YELLOW}
   ╔══════════════════════════════════════════════════════════════════╗
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║         
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒ WARNING ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║                      
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║     
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║
   ╚══════════════════════════════════════════════════════════════════╝
    
    ⚠️⚠️⚠️ SECURITY THREAT DETECTED ⚠️⚠️⚠️
    ===================================
    
    Suspicious application detected!
    
    Application: {app_name}
    Risk Level: {level}
    Detected Operations: {', '.join(suspicious_operations)}
    
    This application may contain malicious code.
    Running it could compromise your system and AirQuantinum security.
    
    To proceed, type one of the following:
    
    CONFIRM - Run this application once
    CONFIRM_DO_NOT_ASK_ABOUT_RUNNING_THIS_APP_AGAIN - Always allow this application
    CANCEL - Return to safety
    
    Remember: We do not responsible about consequences from running unknown apps.
    Take this seriously.
    Your choice:{RESET} """, end="")
    
    response = input().strip()
    return response

def run_custom_app(app_id):
    """Custom application execution is disabled: Python threads are not a sandbox."""
    notify("Custom Python app execution is disabled for security. Export/review the code externally.","warning")
    add_log("WARNING",f"Blocked custom app execution: {app_id}")
    input(t("press_enter"))

def edit_custom_app():
    """Редактировать приложение"""
    global custom_apps
    
    custom_apps_file = os.path.join(AIRQ_APPS, f"{current_user}_apps.airq")
    custom_apps = load_airq_file(custom_apps_file) or {}
    
    if not custom_apps:
        notify("No apps to edit", "warning")
        input(t("press_enter"))
        return
    
    header("✏️ Edit App")
    
    app_list = list(custom_apps.items())
    
    for i, (app_id, app) in enumerate(app_list, 1):
        print(f"  {i}. {app.get('icon', '📱')} {app.get('name', app_id)}")
    
    print(f"\n0 - {t('back')}")
    
    choice = safe_input(f"\n{YELLOW}Edit:{RESET} ", int)
    
    if not choice or choice < 1 or choice > len(app_list):
        return
    
    app_id = app_list[choice - 1][0]
    app = custom_apps[app_id]
    
    while True:
        header(f"✏️ {app.get('name', app_id)}")
        
        print(f"1. Name: {app.get('name', app_id)}")
        print(f"2. Description: {app.get('description', '')[:30]}...")
        print(f"3. Version: {app.get('version', '1.0')}")
        print(f"4. Icon: {app.get('icon', '📱')}")
        print(f"5. Edit code")
        print(f"6. View code")
        print(f"7. Test run")
        print(f"\n0 - Save & Back")
        
        edit_choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if edit_choice == 0:
            app['modified'] = datetime.now().isoformat()
            save_airq_file(custom_apps_file, custom_apps)
            notify("Changes saved!", "success")
            return
        elif edit_choice == 1:
            new_name = input(f"{YELLOW}New name:{RESET} ")
            if new_name:
                app['name'] = new_name
        elif edit_choice == 2:
            app['description'] = input(f"{YELLOW}Description:{RESET} ")
        elif edit_choice == 3:
            new_ver = input(f"{YELLOW}Version:{RESET} ")
            if new_ver:
                app['version'] = new_ver
        elif edit_choice == 4:
            icons = ["📱", "🔧", "🎮", "📊", "💬", "📝", "🎵", "🌐", "⚡", "🔒"]
            for i, icon in enumerate(icons, 1):
                print(f"  {i}. {icon}", end="")
            print()
            icon_num = safe_input(f"{YELLOW}Icon:{RESET} ", int)
            if icon_num and 1 <= icon_num <= 10:
                app['icon'] = icons[icon_num - 1]
        elif edit_choice == 5:
            print(f"\n{CYAN}Enter new code (END to finish, KEEP to cancel):{RESET}\n")
            new_lines = []
            line_num = 1
            while True:
                line = input(f"{DIM}{line_num:3}│{RESET} ")
                if line.upper() == "END":
                    break
                elif line.upper() == "KEEP":
                    new_lines = None
                    break
                new_lines.append(line)
                line_num += 1
            if new_lines:
                app['code'] = "\n".join(new_lines)
                notify("Code updated!", "success")
        elif edit_choice == 6:
            print(f"\n{CYAN}{'═' * 45}{RESET}")
            for i, line in enumerate(app.get('code', '').split('\n'), 1):
                print(f"{DIM}{i:3}│{RESET} {line}")
            print(f"{CYAN}{'═' * 45}{RESET}")
            input(t("press_enter"))
        elif edit_choice == 7:
            run_custom_app(app_id)

def delete_custom_app():
    """Удалить приложение"""
    global custom_apps
    
    custom_apps_file = os.path.join(AIRQ_APPS, f"{current_user}_apps.airq")
    custom_apps = load_airq_file(custom_apps_file) or {}
    
    if not custom_apps:
        notify("No apps to delete", "warning")
        input(t("press_enter"))
        return
    
    header("🗑️ Delete App")
    
    app_list = list(custom_apps.items())
    
    for i, (app_id, app) in enumerate(app_list, 1):
        print(f"  {i}. {app.get('icon', '📱')} {app.get('name', app_id)}")
    
    print(f"\n0 - {t('back')}")
    
    choice = safe_input(f"\n{YELLOW}Delete:{RESET} ", int)
    
    if choice and 1 <= choice <= len(app_list):
        app_id = app_list[choice - 1][0]
        app_name = custom_apps[app_id].get('name', app_id)
        
        confirm = input(f"{YELLOW}Delete '{app_name}'? (yes/no):{RESET} ")
        
        if confirm.lower() == 'yes':
            del custom_apps[app_id]
            save_airq_file(custom_apps_file, custom_apps)
            notify(f"'{app_name}' deleted", "success")
        else:
            notify(t('operation_cancelled'), "warning")
    
    input(t("press_enter"))

def export_custom_app():
    """Экспорт приложения"""
    global custom_apps
    
    custom_apps_file = os.path.join(AIRQ_APPS, f"{current_user}_apps.airq")
    custom_apps = load_airq_file(custom_apps_file) or {}
    
    if not custom_apps:
        notify("No apps to export", "warning")
        input(t("press_enter"))
        return
    
    header("📤 Export App")
    
    app_list = list(custom_apps.items())
    
    for i, (app_id, app) in enumerate(app_list, 1):
        print(f"  {i}. {app.get('icon', '📱')} {app.get('name', app_id)}")
    
    print(f"\n0 - {t('back')}")
    
    choice = safe_input(f"\n{YELLOW}Export:{RESET} ", int)
    
    if choice and 1 <= choice <= len(app_list):
        app_id = app_list[choice - 1][0]
        app = custom_apps[app_id]
        
        os.makedirs(AIRQ_EXPORT, exist_ok=True)
        
        export_data = {
            "airq_app": True,
            "version": "1.0",
            "exported": datetime.now().isoformat(),
            "app_data": app
        }
        
        filename = f"{app_id}.airqapp"
        export_path = os.path.join(AIRQ_EXPORT, filename)
        
        if save_airq_file(export_path, export_data):
            notify(f"Exported: {filename}", "success")
            print(f"\n{CYAN}Location:{RESET} {AIRQ_EXPORT}")
        else:
            notify("Export failed!", "error")
    
    input(t("press_enter"))

def import_custom_app():
    """Импорт приложения"""
    global custom_apps
    
    header("📥 Import App")
    
    os.makedirs(AIRQ_IMPORT, exist_ok=True)
    
    files = [f for f in os.listdir(AIRQ_IMPORT) if f.endswith(('.airqapp', '.json', '.py'))]
    
    if not files:
        print(f"{DIM}No files found in import folder.{RESET}")
        print(f"\n{CYAN}Place files in:{RESET} {AIRQ_IMPORT}")
        
        print(f"\n1 - Enter code manually")
        print(f"0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        if choice == 1:
            import_app_manually()
        return
    
    print(f"{CYAN}Available files:{RESET}\n")
    for i, f in enumerate(files, 1):
        print(f"  {i}. {f}")
    
    print(f"\n  M - Enter manually")
    print(f"  0 - {t('back')}")
    
    choice = safe_input(f"\n{YELLOW}Import:{RESET} ")
    
    if str(choice).upper() == "M":
        import_app_manually()
        return
    
    try:
        num = int(choice)
        if 1 <= num <= len(files):
            filename = files[num - 1]
            filepath = os.path.join(AIRQ_IMPORT, filename)
            
            if filename.endswith('.airqapp'):
                data = load_airq_file(filepath)
                if data and data.get("airq_app"):
                    app_data = data.get("app_data", {})
                else:
                    notify("Invalid app file!", "error")
                    input(t("press_enter"))
                    return
            elif filename.endswith('.py'):
                with open(filepath, 'r', encoding='utf-8') as f:
                    code = f.read()
                app_data = {
                    "name": os.path.splitext(filename)[0],
                    "code": code,
                    "version": "1.0",
                    "icon": "📱"
                }
            else:
                notify("Unsupported format", "error")
                input(t("press_enter"))
                return
            
            app_name = app_data.get('name', 'imported')
            app_id = app_name.lower().replace(" ", "_")
            
            custom_apps_file = os.path.join(AIRQ_APPS, f"{current_user}_apps.airq")
            custom_apps = load_airq_file(custom_apps_file) or {}
            
            app_data['author'] = current_user
            app_data['imported'] = datetime.now().isoformat()
            
            custom_apps[app_id] = app_data
            save_airq_file(custom_apps_file, custom_apps)
            
            notify(f"'{app_name}' imported!", "success")
            add_xp(15)
    except:
        pass
    
    input(t("press_enter"))

def import_app_manually():
    """Ручной импорт кода"""
    header("📥 Manual Import")
    
    name = input(f"{YELLOW}App name:{RESET} ")
    if not name:
        return
    
    print(f"\n{CYAN}Enter code (END to finish):{RESET}\n")
    
    code_lines = []
    line_num = 1
    
    while True:
        line = input(f"{DIM}{line_num:3}│{RESET} ")
        if line.upper() == "END":
            break
        code_lines.append(line)
        line_num += 1
    
    if not code_lines:
        notify("No code entered!", "error")
        return
    
    custom_apps_file = os.path.join(AIRQ_APPS, f"{current_user}_apps.airq")
    custom_apps = load_airq_file(custom_apps_file) or {}
    
    app_id = name.lower().replace(" ", "_")
    
    custom_apps[app_id] = {
        "name": name,
        "description": "Manually imported",
        "version": "1.0",
        "icon": "📱",
        "code": "\n".join(code_lines),
        "author": current_user,
        "created": datetime.now().isoformat(),
        "runs": 0,
    }
    
    save_airq_file(custom_apps_file, custom_apps)
    notify(f"'{name}' created!", "success")
    add_xp(20)

def show_buildapps_help():
    """Справка по командам BuildApps"""
    categories = [
        ("Output", [
            ("print(text)", "Print text"),
            ("notify(msg, type)", "Notification"),
            ("header(title)", "Header"),
            ("clear()", "Clear screen"),
            ("color_print(text, color)", "Colored text"),
            ("progress_bar(cur, total)", "Progress bar"),
            ("table(data, headers)", "Display table"),
            ("box(text)", "Text in box"),
        ]),
        ("Input", [
            ("input(prompt)", "Get text"),
            ("input_int(prompt)", "Get integer"),
            ("input_float(prompt)", "Get float"),
            ("input_bool(prompt)", "Get yes/no"),
            ("confirm(message)", "Confirmation"),
        ]),
        ("Storage", [
            ("storage_set(key, val)", "Save data"),
            ("storage_get(key)", "Load data"),
            ("storage_delete(key)", "Delete data"),
            ("storage_list()", "List keys"),
        ]),
        ("User", [
            ("get_user()", "Current username"),
            ("get_user_data()", "User profile"),
            ("is_logged_in()", "Check login"),
            ("get_friends()", "Friends list"),
            ("send_message(user, text)", "Send message"),
        ]),
        ("System", [
            ("get_time()", "Current time"),
            ("get_date()", "Current date"),
            ("sleep(seconds)", "Wait"),
            ("get_version()", "AirQ version"),
            ("exit_app()", "Exit app"),
        ]),
        ("Math", [
            ("randint(a, b)", "Random integer"),
            ("choice(list)", "Random choice"),
            ("sqrt(x), sin(x), cos(x)", "Math functions"),
            ("pi, e", "Constants"),
        ]),
    ]
    
    while True:
        header("📖 BuildApps Commands")
        
        for i, (name, _) in enumerate(categories, 1):
            print(f"  {i}. {name}")
        
        print(f"\n0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0 or choice is None:
            return
        elif 1 <= choice <= len(categories):
            cat_name, commands = categories[choice - 1]
            
            header(f"📖 {cat_name}")
            
            for cmd, desc in commands:
                print(f"  {GREEN}{cmd:<30}{RESET} {desc}")
            
            input(f"\n{t('press_enter')}")

def show_code_templates():
    """Шаблоны кода"""
    templates = {
        "Hello World": '''# Hello World
header("Hello World")
name = input("Your name: ")
notify(f"Hello, {name}!", "success")
''',
        "Menu App": '''# Menu App
while True:
    header("My App")
    print("1 - Option 1")
    print("2 - Option 2")
    print("0 - Exit")
    
    choice = input_int("Select: ")
    
    if choice == 0:
        break
    elif choice == 1:
        notify("Option 1 selected", "info")
    elif choice == 2:
        notify("Option 2 selected", "info")
''',
        "Calculator": '''# Calculator
header("Calculator")
while True:
    expr = input("Enter expression (0 to exit): ")
    if expr == "0":
        break
    try:
        result = _safe_expression(expr)
        print(f"= {result}")
    except:
        notify("Invalid expression", "error")
''',
        "Guessing Game": '''# Guessing Game
header("Guess the Number!")
number = randint(1, 100)
attempts = 0

notify("Guess a number 1-100", "info")

while True:
    guess = input_int("Your guess: ")
    attempts += 1
    
    if guess < number:
        print("Higher!")
    elif guess > number:
        print("Lower!")
    else:
        notify(f"Correct in {attempts} attempts!", "success")
        break
''',
        "To-Do List": '''# To-Do List
tasks = storage_get("tasks", [])

while True:
    header("To-Do List")
    
    for i, task in enumerate(tasks, 1):
        status = "✓" if task.get("done") else "○"
        print(f"  {status} {i}. {task['text']}")
    
    print("\n1-Add | 2-Toggle | 3-Delete | 0-Exit")
    choice = input_int("> ")
    
    if choice == 0:
        storage_set("tasks", tasks)
        break
    elif choice == 1:
        text = input("New task: ")
        if text:
            tasks.append({"text": text, "done": False})
    elif choice == 2:
        num = input_int("Task #: ")
        if num and 1 <= num <= len(tasks):
            tasks[num-1]["done"] = not tasks[num-1]["done"]
    elif choice == 3:
        num = input_int("Task #: ")
        if num and 1 <= num <= len(tasks):
            tasks.pop(num-1)
''',
    }
    
    while True:
        header("📋 Code Templates")
        
        template_list = list(templates.items())
        
        for i, (name, _) in enumerate(template_list, 1):
            print(f"  {i}. {name}")
        
        print(f"\n0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0 or choice is None:
            return
        elif 1 <= choice <= len(template_list):
            name, code = template_list[choice - 1]
            
            header(f"📋 {name}")
            
            print(f"{CYAN}{'─' * 45}{RESET}")
            for i, line in enumerate(code.split('\n'), 1):
                print(f"{DIM}{i:3}│{RESET} {line}")
            print(f"{CYAN}{'─' * 45}{RESET}")
            
            print(f"\n1 - Use this template")
            print(f"0 - Back")
            
            action = safe_input(f"\n{YELLOW}>{RESET} ", int)
            
            if action == 1:
                app_name = input(f"\n{YELLOW}App name:{RESET} ")
                if app_name:
                    custom_apps_file = os.path.join(AIRQ_APPS, f"{current_user}_apps.airq")
                    custom_apps = load_airq_file(custom_apps_file) or {}
                    
                    app_id = app_name.lower().replace(" ", "_")
                    
                    custom_apps[app_id] = {
                        "name": app_name,
                        "description": f"From template: {name}",
                        "version": "1.0",
                        "icon": "📱",
                        "code": code,
                        "author": current_user,
                        "created": datetime.now().isoformat(),
                        "runs": 0,
                    }
                    
                    save_airq_file(custom_apps_file, custom_apps)
                    notify(f"'{app_name}' created!", "success")
                    add_xp(10)
                    
                    run_now = input(f"\n{YELLOW}Run now? (y/n):{RESET} ")
                    if run_now.lower() == 'y':
                        run_custom_app(app_id)
                        return
# ==================== ИГРЫ ====================
def games_menu():
    """Меню игр — Game Edition"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    while True:
        header(f"🎮 {t('games').upper()}")
        
        print(f"0 - {t('back')}")
        print(f"\n{CYAN}━━━ Puzzle ━━━{RESET}")
        print(f"1 - {t('guess_number')}")
        print(f"2 - {t('hangman')}")
        print(f"3 - Number Memory")
        print(f"4 - Pattern Recall")
        print(f"5 - Mastermind")
        
        print(f"\n{CYAN}━━━ Arcade ━━━{RESET}")
        print(f"6 - Snake Deluxe")
        print(f"7 - Space Invaders (Demo)")
        print(f"8 - Flappy Bird (ASCII)")
        print(f"9 - Pong")
        print(f"10 - Tetris (Simplified)")
        
        print(f"\n{CYAN}━━━ Strategy ━━━{RESET}")
        print(f"11 - Tic Tac Toe")
        print(f"12 - Connect Four")
        print(f"13 - Battleship")
        print(f"14 - Minesweeper")
        print(f"15 - Sudoku Solver")
        
        print(f"\n{CYAN}━━━ Casino ━━━{RESET}")
        print(f"16 - Blackjack")
        print(f"17 - Slots")
        print(f"18 - Roulette")
        print(f"19 - Poker (Texas Hold'em)")
        print(f"20 - Bingo")
        
        print(f"\n{CYAN}━━━ Word ━━━{RESET}")
        print(f"21 - Wordle Clone")
        print(f"22 - Crossword")
        print(f"23 - Anagrams")
        print(f"24 - Scrabble Helper")
        print(f"25 - Typing Race")
        
        print(f"\n{CYAN}━━━ Logic & Math ━━━{RESET}")
        print(f"26 - Math Quiz")
        print(f"27 - 2048")
        print(f"28 - Tower of Hanoi")
        print(f"29 - Lights Out")
        print(f"30 - Rubik's Cube (2D)")
        
        print(f"\n{CYAN}━━━ Quick ━━━{RESET}")
        print(f"31 - Rock Paper Scissors")
        print(f"32 - Dice Game")
        print(f"33 - Coin Flip")
        print(f"34 - High-Low")
        print(f"35 - Lucky Number")
        
        print(f"\n{CYAN}━━━ Multiplayer ━━━{RESET}")
        print(f"36 - Trivia Battle")
        print(f"37 - Guess the Drawing")
        print(f"38 - Charades")
        print(f"39 - Werewolf (Text)")
        print(f"40 - Mafia")
        
        print(f"\n{CYAN}━━━ Experimental ━━━{RESET}")
        print(f"41 - AI Chat Game")
        print(f"42 - Story Generator")
        print(f"43 - Escape Room")
        print(f"44 - RPG Lite")
        print(f"45 - Text Adventure")
        
        print(f"\n{CYAN}━━━ Stats ━━━{RESET}")
        print(f"46 - Leaderboards")
        print(f"47 - My Achievements")
        print(f"48 - Game Stats")
        print(f"49 - Daily Challenge")
        print(f"50 - Random Game")
        print(f"51 - Return to menu (store removed: no backend)")

        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            return
        elif choice == 1:
            game_guess_number()
        elif choice == 2:
            game_hangman()
        elif choice == 3:
            game_number_memory()
        elif choice == 4:
            game_pattern_recall()
        elif choice == 5:
            game_mastermind()
        elif choice == 6:
            snake_game_demo()  # уже есть
        elif choice == 7:
            game_space_invaders()
        elif choice == 8:
            game_flappy_bird()
        elif choice == 9:
            game_pong()
        elif choice == 10:
            game_tetris()
        elif choice == 11:
            game_tictactoe()  # уже есть
        elif choice == 12:
            game_connect_four()
        elif choice == 13:
            game_battleship()
        elif choice == 14:
            game_minesweeper()
        elif choice == 15:
            game_sudoku()
        elif choice == 16:
            game_blackjack()  # уже есть
        elif choice == 17:
            game_slots()  # уже есть
        elif choice == 18:
            game_roulette()
        elif choice == 19:
            game_poker()
        elif choice == 20:
            game_bingo()
        elif choice == 21:
            game_wordle()
        elif choice == 22:
            game_crossword()
        elif choice == 23:
            game_anagrams()
        elif choice == 24:
            game_scrabble_helper()
        elif choice == 25:
            game_typing_race()
        elif choice == 26:
            game_math_quiz()  # уже есть
        elif choice == 27:
            game_2048()
        elif choice == 28:
            game_tower_of_hanoi()
        elif choice == 29:
            game_lights_out()
        elif choice == 30:
            game_rubiks_2d()
        elif choice == 31:
            game_rps()  # уже есть
        elif choice == 32:
            game_dice()  # уже есть
        elif choice == 33:
            game_coin()  # уже есть
        elif choice == 34:
            game_high_low()
        elif choice == 35:
            game_lucky_number()
        elif choice == 36:
            game_trivia_battle()
        elif choice == 37:
            game_guess_drawing()
        elif choice == 38:
            game_charades()
        elif choice == 39:
            game_werewolf()
        elif choice == 40:
            game_mafia()
        elif choice == 41:
            game_ai_chat()
        elif choice == 42:
            game_story_gen()
        elif choice == 43:
            game_escape_room()
        elif choice == 44:
            game_rpg_lite()
        elif choice == 45:
            game_text_adventure()
        elif choice == 46:
            view_all_leaderboards()
        elif choice == 47:
            show_achievements()
        elif choice == 48:
            show_game_stats()
        elif choice == 49:
            daily_challenge()
        elif choice == 50:
            random_game()
        elif choice == 51:
            notify("Game Store is unavailable: this build has no store backend.", "warning")
            input(t("press_enter"))
def game_space_invaders():
    """Простой ASCII Space Invaders"""
    header("👾 Space Invaders")
    
    # Поле 10x20 (ширина x высота)
    width, height = 20, 10
    player_x = width // 2
    invaders = []
    bullets = []
    score = 0
    level = 1
    
    # Создаём инопланетян
    for y in range(2):
        for x in range(3, width - 3, 2):
            invaders.append([x, y])
    
    def draw():
        clear_screen()
        header("👾 Space Invaders")
        field = [['.' for _ in range(width)] for _ in range(height)]
        
        # Игрок
        if 0 <= player_x < width:
            field[height - 1][player_x] = '▲'
        
        # Пули
        for bx, by in bullets[:]:
            if 0 <= by < height and 0 <= bx < width:
                field[by][bx] = '|'
        
        # Инопланетяне
        for ix, iy in invaders:
            if 0 <= iy < height and 0 <= ix < width:
                field[iy][ix] = '👾'
        
        # Вывод
        print(f"Score: {score} | Level: {level}\n")
        for row in field:
            print(''.join(row))
        print("\nA/D — move | S — shoot | Q — quit")
    
    notify("Defend Earth from invaders!", "info")
    time.sleep(1)
    
    while invaders and score < 500:
        draw()
        
        # Движение инопланетян (простое)
        if random.random() < 0.3:
            direction = random.choice([-1, 1])
            for inv in invaders:
                inv[0] += direction
                if inv[0] < 0 or inv[0] >= width:
                    inv[0] = max(0, min(width - 1, inv[0]))
        
        # Стрельба инопланетян (редко)
        if random.random() < 0.1 and invaders:
            ix, iy = random.choice(invaders)
            bullets.append([ix, iy + 1])
        
        # Обновление пуль
        new_bullets = []
        for bx, by in bullets:
            by -= 1  # пули летят вверх
            if by >= 0:
                # Проверка попадания
                hit = False
                for inv in invaders[:]:
                    if inv[0] == bx and inv[1] == by:
                        invaders.remove(inv)
                        score += 25
                        hit = True
                        break
                if not hit:
                    new_bullets.append([bx, by])
        bullets = new_bullets
        
        # Управление
        try:
            cmd = input(f"{YELLOW}>{RESET} ").strip().lower()
            if cmd == 'a' and player_x > 0:
                player_x -= 1
            elif cmd == 'd' and player_x < width - 1:
                player_x += 1
            elif cmd == 's':
                bullets.append([player_x, height - 2])
            elif cmd == 'q':
                break
        except Exception:
            pass
    
    submit_score("Space Invaders", score)
    add_xp(score // 10)
    if score >= 300:
        unlock_achievement("win_game")
    
    notify_box(f"Game Over! Final score: {score}", "info", "👾 Space Invaders")
    input(t("press_enter"))
def game_connect_four():
    """Четыре в ряд"""
    header("🔴 Connect Four")
    
    ROWS, COLS = 6, 7
    board = [['.' for _ in range(COLS)] for _ in range(ROWS)]
    players = ['🔴', '🟡']
    current = 0
    moves = 0
    
    def print_board():
        print("\n  " + " ".join(str(i+1) for i in range(COLS)))
        for row in board:
            print("  " + " ".join(row))
        print()
    
    def drop_piece(col, piece):
        for r in range(ROWS - 1, -1, -1):
            if board[r][col] == '.':
                board[r][col] = piece
                return r
        return -1
    
    def check_win(r, c, piece):
        directions = [(0,1), (1,0), (1,1), (1,-1)]
        for dr, dc in directions:
            count = 1
            # Вперёд
            for i in range(1, 4):
                nr, nc = r + dr*i, c + dc*i
                if 0 <= nr < ROWS and 0 <= nc < COLS and board[nr][nc] == piece:
                    count += 1
                else:
                    break
            # Назад
            for i in range(1, 4):
                nr, nc = r - dr*i, c - dc*i
                if 0 <= nr < ROWS and 0 <= nc < COLS and board[nr][nc] == piece:
                    count += 1
                else:
                    break
            if count >= 4:
                return True
        return False
    
    notify("Get 4 in a row!", "info")
    
    while moves < ROWS * COLS:
        print_board()
        piece = players[current]
        col_input = input(f"{YELLOW}{piece} Choose column (1-7):{RESET} ").strip()
        
        if not col_input.isdigit():
            continue
        col = int(col_input) - 1
        if not (0 <= col < COLS):
            continue
        
        row = drop_piece(col, piece)
        if row == -1:
            notify("Column full!", "warning")
            continue
        
        moves += 1
        if check_win(row, col, piece):
            print_board()
            notify_box(f"{piece} Wins!", "success", "🎉 Connect Four")
            submit_score("Connect Four", moves * 10 + (42 - moves) * 5)
            add_xp(30)
            unlock_achievement("win_game")
            input(t("press_enter"))
            return
        
        current = 1 - current
    
    print_board()
    notify("It's a draw!", "info")
    add_xp(10)
    input(t("press_enter"))
def game_battleship():
    """Морской бой (против ИИ)"""
    header("🚢 Battleship")
    
    SIZE = 8
    ships = [5, 4, 3, 3, 2]  # длины кораблей
    
    def create_board():
        return [['~' for _ in range(SIZE)] for _ in range(SIZE)]
    
    def place_ships(board):
        for length in ships:
            placed = False
            while not placed:
                horizontal = random.choice([True, False])
                if horizontal:
                    r = random.randint(0, SIZE - 1)
                    c = random.randint(0, SIZE - length)
                    if all(board[r][c+i] == '~' for i in range(length)):
                        for i in range(length):
                            board[r][c+i] = 'S'
                        placed = True
                else:
                    r = random.randint(0, SIZE - length)
                    c = random.randint(0, SIZE - 1)
                    if all(board[r+i][c] == '~' for i in range(length)):
                        for i in range(length):
                            board[r+i][c] = 'S'
                        placed = True
    
    def print_boards(player, enemy):
        print("  Your board      Enemy board")
        print("  " + " ".join(str(i) for i in range(SIZE)) + "    " + " ".join(str(i) for i in range(SIZE)))
        for i in range(SIZE):
            p_row = " ".join(player[i])
            e_row = " ".join(c if c in ['X', 'O'] else '~' for c in enemy[i])
            print(f"{i} {p_row}    {i} {e_row}")
        print()
    
    player_board = create_board()
    enemy_board = create_board()
    enemy_hidden = create_board()
    
    place_ships(player_board)
    place_ships(enemy_board)
    
    hits = 0
    total_ship_cells = sum(ships)
    moves = 0
    
    notify("Sink all enemy ships!", "info")
    
    while hits < total_ship_cells and moves < 60:
        print_boards(player_board, enemy_hidden)
        inp = input(f"{YELLOW}Attack (row col):{RESET} ").split()
        if len(inp) != 2 or not inp[0].isdigit() or not inp[1].isdigit():
            continue
        r, c = int(inp[0]), int(inp[1])
        if not (0 <= r < SIZE and 0 <= c < SIZE):
            continue
        if enemy_hidden[r][c] in ['X', 'O']:
            notify("Already attacked!", "warning")
            continue
        
        moves += 1
        if enemy_board[r][c] == 'S':
            enemy_hidden[r][c] = 'X'
            hits += 1
            notify("Hit!", "success")
        else:
            enemy_hidden[r][c] = 'O'
            notify("Miss!", "error")
    
    score = max(0, (total_ship_cells * 50) - moves * 5)
    submit_score("Battleship", score)
    add_xp(score // 10)
    if hits == total_ship_cells:
        notify_box("You sank all ships!", "success", "🏆 Victory!")
        unlock_achievement("win_game")
    else:
        notify("Out of moves!", "error")
    
    input(t("press_enter"))
def game_minesweeper():
    """Сапёр"""
    header("💣 Minesweeper")
    
    SIZE = 9
    MINES = 10
    board = [['.' for _ in range(SIZE)] for _ in range(SIZE)]
    revealed = [[False for _ in range(SIZE)] for _ in range(SIZE)]
    flags = [[False for _ in range(SIZE)] for _ in range(SIZE)]
    
    # Расставляем мины
    mines = set()
    while len(mines) < MINES:
        r, c = random.randint(0, SIZE-1), random.randint(0, SIZE-1)
        mines.add((r, c))
    
    def count_mines(r, c):
        count = 0
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if (r+dr, c+dc) in mines:
                    count += 1
        return count
    
    def reveal(r, c):
        if not (0 <= r < SIZE and 0 <= c < SIZE) or revealed[r][c] or flags[r][c]:
            return
        revealed[r][c] = True
        if (r, c) in mines:
            return
        if count_mines(r, c) == 0:
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    reveal(r+dr, c+dc)
    
    def print_board():
        print("\n  " + " ".join(str(i) for i in range(SIZE)))
        for r in range(SIZE):
            row = []
            for c in range(SIZE):
                if flags[r][c]:
                    row.append('🚩')
                elif revealed[r][c]:
                    if (r, c) in mines:
                        row.append('💣')
                    else:
                        cnt = count_mines(r, c)
                        row.append(str(cnt) if cnt > 0 else ' ')
                else:
                    row.append('■')
            print(f"{r} " + " ".join(row))
        print()
    
    moves = 0
    notify("Avoid mines! Type 'r23' to reveal, 'f23' to flag", "info")
    
    while True:
        print_board()
        inp = input(f"{YELLOW}>{RESET} ").strip().lower()
        if len(inp) < 3 or inp[0] not in 'rf' or not inp[1:].isdigit():
            continue
        action, pos = inp[0], inp[1:]
        if len(pos) != 2:
            continue
        r, c = int(pos[0]), int(pos[1])
        if not (0 <= r < SIZE and 0 <= c < SIZE):
            continue
        
        moves += 1
        if action == 'f':
            flags[r][c] = not flags[r][c]
        elif action == 'r':
            if (r, c) in mines:
                # Проигрыш
                for mr, mc in mines:
                    revealed[mr][mc] = True
                print_board()
                notify("💥 You hit a mine!", "error")
                add_xp(5)
                input(t("press_enter"))
                return
            reveal(r, c)
            # Проверка победы
            safe_cells = SIZE*SIZE - MINES
            revealed_count = sum(sum(row) for row in revealed)
            if revealed_count == safe_cells:
                print_board()
                score = 500 - moves
                notify_box("You cleared the field!", "success", "🏆 Win!")
                submit_score("Minesweeper", score)
                add_xp(40)
                unlock_achievement("win_game")
                input(t("press_enter"))
                return
def game_sudoku():
    """Простой судоку (заполни сетку)"""
    header("🔢 Sudoku")
    
    # Генерация простого судоку (можно улучшить)
    base = [
        [5,3,0,0,7,0,0,0,0],
        [6,0,0,1,9,5,0,0,0],
        [0,9,8,0,0,0,0,6,0],
        [8,0,0,0,6,0,0,0,3],
        [4,0,0,8,0,3,0,0,1],
        [7,0,0,0,2,0,0,0,6],
        [0,6,0,0,0,0,2,8,0],
        [0,0,0,4,1,9,0,0,5],
        [0,0,0,0,8,0,0,7,9]
    ]
    
    puzzle = [row[:] for row in base]
    solution = [
        [5,3,4,6,7,8,9,1,2],
        [6,7,2,1,9,5,3,4,8],
        [1,9,8,3,4,2,5,6,7],
        [8,5,9,7,6,1,4,2,3],
        [4,2,6,8,5,3,7,9,1],
        [7,1,3,9,2,4,8,5,6],
        [9,6,1,5,3,7,2,8,4],
        [2,8,7,4,1,9,6,3,5],
        [3,4,5,2,8,6,1,7,9]
    ]
    
    def print_board():
        print("\n   0 1 2   3 4 5   6 7 8")
        for i, row in enumerate(puzzle):
            if i % 3 == 0 and i != 0:
                print("  ---------------------")
            line = f"{i}  "
            for j, cell in enumerate(row):
                if j % 3 == 0 and j != 0:
                    line += "| "
                if cell == 0:
                    line += ". "
                else:
                    line += f"{cell} "
            print(line)
        print()
    
    def is_valid():
        # Простая проверка по решению
        return puzzle == solution
    
    notify("Fill the grid so each row/column/box has 1-9", "info")
    print(f"{DIM}Enter: 'r c v' (e.g. '0 2 4') or 'q' to quit{RESET}")
    
    moves = 0
    while True:
        print_board()
        if is_valid():
            score = 300 - moves
            notify_box("✅ Puzzle solved!", "success", "Sudoku Master!")
            submit_score("Sudoku", score)
            add_xp(35)
            unlock_achievement("win_game")
            input(t("press_enter"))
            return
        
        inp = input(f"{YELLOW}>{RESET} ").strip().lower()
        if inp == 'q':
            break
        parts = inp.split()
        if len(parts) != 3 or not all(p.isdigit() for p in parts):
            continue
        r, c, v = map(int, parts)
        if not (0 <= r < 9 and 0 <= c < 9 and 1 <= v <= 9):
            continue
        if base[r][c] != 0:
            notify("Can't change fixed number!", "error")
            continue
        puzzle[r][c] = v
        moves += 1
    
    add_xp(10)
    input(t("press_enter"))
def game_roulette():
    """Европейская рулетка"""
    header("🎰 Roulette")
    
    pockets = list(range(0, 37))  # 0-36
    colors = {0: 'G'}  # Green
    for n in range(1, 37):
        colors[n] = 'R' if n in [1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36] else 'B'
    
    money = 100
    
    notify("Bet on number (0-36), color (R/B), or even/odd", "info")
    
    while money > 0:
        print(f"\n{CYAN}Money: ${money}{RESET}")
        bet = safe_input(f"{YELLOW}Bet amount (0 to quit):{RESET} ", int)
        if not bet or bet <= 0:
            break
        if bet > money:
            notify("Not enough money!", "error")
            continue
        
        choice = input(f"{YELLOW}Bet (e.g. '17', 'R', 'even'):{RESET} ").strip().lower()
        spin = random.choice(pockets)
        spin_color = colors[spin]
        
        win = False
        payout = 0
        
        if choice.isdigit() and 0 <= int(choice) <= 36:
            if int(choice) == spin:
                win = True
                payout = 35
        elif choice == 'r' and spin_color == 'R':
            win = True
            payout = 1
        elif choice == 'b' and spin_color == 'B':
            win = True
            payout = 1
        elif choice == 'even' and spin != 0 and spin % 2 == 0:
            win = True
            payout = 1
        elif choice == 'odd' and spin % 2 == 1:
            win = True
            payout = 1
        
        print(f"\n  🎯 Spin: {spin} ({spin_color})")
        if win:
            winnings = bet * payout
            money += winnings
            notify(f"🎉 You won ${winnings}!", "success")
        else:
            money -= bet
            notify("❌ You lost.", "error")
    
    submit_score("Roulette", money)
    add_xp(max(1, money // 10))
    if money >= 300:
        unlock_achievement("win_game")
    
    input(t("press_enter"))

def game_wordle():
    """Wordle клон"""
    header("🔤 Wordle")
    
    words = ["PYTHON", "COMPUTER", "AIRQUANT", "GAMEDEV", "CODING", "LOGIC", "PUZZLE", "MEMORY"]
    word = random.choice(words).upper()
    max_attempts = 6
    attempts = 0
    
    notify("Guess the 5-8 letter word!", "info")
    print(f"{DIM}After guess: 🟩=correct, 🟨=wrong place, ⬜=not in word{RESET}\n")
    
    while attempts < max_attempts:
        guess = input(f"{YELLOW}Attempt {attempts+1}/{max_attempts}:{RESET} ").strip().upper()
        if len(guess) != len(word):
            notify(f"Word must be {len(word)} letters!", "error")
            continue
        
        feedback = []
        for i, char in enumerate(guess):
            if char == word[i]:
                feedback.append("🟩")
            elif char in word:
                feedback.append("🟨")
            else:
                feedback.append("⬜")
        
        print(" ".join(guess))
        print("".join(feedback))
        
        if guess == word:
            score = (max_attempts - attempts) * 50
            notify_box("🎉 Correct!", "success", "You guessed it!")
            submit_score("Wordle", score)
            add_xp(25)
            unlock_achievement("win_game")
            input(t("press_enter"))
            return
        
        attempts += 1
    
    notify(f"Game over! The word was: {word}", "error")
    add_xp(5)
    input(t("press_enter"))
def game_crossword():
    """Простой кроссворд"""
    header("🧩 Crossword")
    
    # Горизонтальные слова
    clues = [
        ("Programming language", "PYTHON"),
        ("Operating system", "LINUX"),
        ("AirQuantinum version", "GAMEEDITION"),
        ("Input device", "KEYBOARD")
    ]
    
    answers = [ans.upper() for _, ans in clues]
    guessed = ["_" * len(ans) for ans in answers]
    score = 0
    
    for i, (clue, answer) in enumerate(clues):
        print(f"\n{CYAN}Clue {i+1}: {clue}{RESET}")
        print(f"Answer: {' '.join(guessed[i])}")
        
        user = input(f"{YELLOW}Your guess:{RESET} ").strip().upper()
        if user == answer:
            score += 100
            notify("✓ Correct!", "success")
        else:
            notify(f"✗ Answer: {answer}", "error")
    
    submit_score("Crossword", score)
    add_xp(score // 10)
    if score >= 300:
        unlock_achievement("win_game")
    
    input(t("press_enter"))
def game_2048():
    """2048 в терминале"""
    header("🔢 2048")
    
    SIZE = 4
    state = {"board": [[0 for _ in range(SIZE)] for _ in range(SIZE)]}
    
    def add_tile():
        board = state["board"]
        empty = [(r, c) for r in range(SIZE) for c in range(SIZE) if board[r][c] == 0]
        if empty:
            r, c = random.choice(empty)
            board[r][c] = 2 if random.random() < 0.9 else 4
    
    def print_board():
        print()
        for row in state["board"]:
            line = ""
            for cell in row:
                if cell == 0:
                    line += "[    ] "
                else:
                    line += f"[{cell:^4}] "
            print(line)
        print()
    
    def move_left():
        board = state["board"]
        moved = False
        for r in range(SIZE):
            row = [x for x in board[r] if x != 0]
            merged = []
            skip = False
            for i in range(len(row)):
                if skip:
                    skip = False
                    continue
                if i + 1 < len(row) and row[i] == row[i+1]:
                    merged.append(row[i] * 2)
                    skip = True
                else:
                    merged.append(row[i])
            merged += [0] * (SIZE - len(merged))
            if board[r] != merged:
                moved = True
            board[r] = merged
        return moved
    
    def rotate_cw():
        state["board"] = [list(row) for row in zip(*state["board"][::-1])]
    
    def do_move(direction):
        if direction == 'a':
            return move_left()
        elif direction == 'd':
            state["board"] = [row[::-1] for row in state["board"]]
            moved = move_left()
            state["board"] = [row[::-1] for row in state["board"]]
            return moved
        elif direction == 'w':
            rotate_cw(); rotate_cw(); rotate_cw()
            moved = move_left()
            rotate_cw()
            return moved
        elif direction == 's':
            rotate_cw()
            moved = move_left()
            rotate_cw(); rotate_cw(); rotate_cw()
            return moved
        return False
    
    def can_move():
        board = state["board"]
        for r in range(SIZE):
            for c in range(SIZE):
                if board[r][c] == 0:
                    return True
                if c < SIZE-1 and board[r][c] == board[r][c+1]:
                    return True
                if r < SIZE-1 and board[r][c] == board[r+1][c]:
                    return True
        return False
    
    add_tile()
    add_tile()
    score = 0
    
    notify("Use W/A/S/D to move tiles, Q to quit", "info")
    
    while True:
        print_board()
        max_val = max(max(row) for row in state["board"])
        if max_val >= 2048:
            notify_box("🎉 You made 2048!", "success", "Victory!")
            score = max_val
            break
        if not can_move():
            notify("No moves left!", "error")
            score = max_val
            break
        
        cmd = input(f"{YELLOW}Move (WASD/Q):{RESET} ").strip().lower()
        if cmd in ['w', 'a', 's', 'd']:
            if do_move(cmd):
                add_tile()
        elif cmd == 'q':
            score = max_val
            break
    
    submit_score("2048", score)
    add_xp(score // 50)
    if score >= 2048:
        unlock_achievement("win_game")
    
    input(t("press_enter"))
def game_flappy_bird():
    """ASCII Flappy Bird"""
    header("🐦 Flappy Bird")
    
    width, height = 30, 10
    bird_y = height // 2
    gravity = 1
    velocity = 0
    score = 0
    pipes = []
    
    def spawn_pipe():
        gap = random.randint(2, height - 3)
        pipes.append({"x": width, "gap_y": gap})
    
    def draw():
        clear_screen()
        header("🐦 Flappy Bird")
        field = [[' ' for _ in range(width)] for _ in range(height)]
        
        # Птица
        if 0 <= bird_y < height:
            field[bird_y][5] = '🐦'
        
        # Трубы
        for pipe in pipes[:]:
            x = pipe["x"]
            gap_y = pipe["gap_y"]
            if 0 <= x < width:
                for y in range(height):
                    if y < gap_y or y > gap_y + 1:
                        field[y][x] = '█'
        
        # Вывод
        print(f"Score: {score}\n")
        print('┌' + '─' * width + '┐')
        for row in field:
            print('│' + ''.join(row) + '│')
        print('└' + '─' * width + '┘')
        print("\nSPACE — flap | Q — quit")
    
    spawn_pipe()
    notify("Press SPACE to flap and avoid pipes!", "info")
    time.sleep(1)
    
    while True:
        draw()
        
        # Управление
        try:
            cmd = input(f"{YELLOW}>{RESET} ").strip().lower()
            if cmd == ' ':
                velocity = -2
            elif cmd == 'q':
                break
        except Exception:
            pass
        
        # Физика
        velocity += gravity
        bird_y += velocity
        
        # Движение труб
        for pipe in pipes[:]:
            pipe["x"] -= 1
            if pipe["x"] == 4:
                score += 1
            if pipe["x"] < 0:
                pipes.remove(pipe)
        
        # Новые трубы
        if not pipes or pipes[-1]["x"] < width - 10:
            spawn_pipe()
        
        # Столкновение
        crashed = False
        if bird_y < 0 or bird_y >= height:
            crashed = True
        else:
            for pipe in pipes:
                if pipe["x"] == 5:
                    gap_y = pipe["gap_y"]
                    if bird_y < gap_y or bird_y > gap_y + 1:
                        crashed = True
                        break
        
        if crashed:
            break
    
    submit_score("Flappy Bird", score)
    add_xp(score * 5)
    if score >= 10:
        unlock_achievement("win_game")
    
    notify_box(f"Game Over! Score: {score}", "info", "🐦 Flappy Bird")
    input(t("press_enter"))
def game_mastermind():
    """Mastermind — угадай 4-значный код из цветов"""
    header("🔐 Mastermind")
    
    colors = ['R', 'G', 'B', 'Y', 'P', 'O']  # Red, Green, Blue, Yellow, Purple, Orange
    color_names = {
        'R': '🔴', 'G': '🟢', 'B': '🔵', 'Y': '🟡', 'P': '🟣', 'O': '🟠'
    }
    
    code = [random.choice(colors) for _ in range(4)]
    max_attempts = 10
    attempts = 0
    
    best = get_personal_best("Mastermind")
    if best:
        print(f"{DIM}Your best: {best} points{RESET}\n")
    
    notify("Guess the 4-color code! R=Red, G=Green, B=Blue, Y=Yellow, P=Purple, O=Orange", "info")
    print(f"{DIM}After each guess: ● = correct color & position, ○ = correct color only{RESET}\n")
    
    while attempts < max_attempts:
        guess = input(f"{YELLOW}Attempt {attempts + 1}/{max_attempts} (e.g. RGBY):{RESET} ").upper().strip()
        
        if len(guess) != 4 or not all(c in colors for c in guess):
            notify("Invalid input! Use 4 letters from R,G,B,Y,P,O", "error")
            continue
        
        attempts += 1
        guess_list = list(guess)
        
        # Подсчёт точных и частичных совпадений
        exact = 0
        partial = 0
        temp_code = code[:]
        temp_guess = guess_list[:]
        
        # Точные совпадения
        for i in range(4):
            if guess_list[i] == code[i]:
                exact += 1
                temp_code[i] = None
                temp_guess[i] = None
        
        # Частичные совпадения
        for i in range(4):
            if temp_guess[i] and temp_guess[i] in temp_code:
                partial += 1
                temp_code[temp_code.index(temp_guess[i])] = None
        
        feedback = "●" * exact + "○" * partial
        print(f"  You: {' '.join(color_names.get(c, '?') for c in guess_list)}")
        print(f"  Hint: {feedback}")
        
        if exact == 4:
            score = (max_attempts - attempts + 1) * 20
            notify_box(f"🎉 You cracked the code in {attempts} tries!", "success", "Victory!")
            submit_score("Mastermind", score, {"attempts": attempts})
            add_xp(score // 5)
            if attempts <= 5:
                unlock_achievement("win_game")
            input(t("press_enter"))
            return
    
    code_display = " ".join(color_names.get(c, '?') for c in code)
    notify(f"Game Over! The code was: {code_display}", "error")
    add_xp(5)
    input(t("press_enter"))
def game_lights_out():
    """Lights Out — погаси все лампочки"""
    header("💡 Lights Out")
    
    size = 5
    # Инициализируем поле: True = включено, False = выключено
    board = [[random.choice([True, False]) for _ in range(size)] for _ in range(size)]
    moves = 0
    max_moves = 30
    
    def print_board():
        print("\n   " + " ".join(str(i+1) for i in range(size)))
        for i in range(size):
            row = []
            for j in range(size):
                cell = "💡" if board[i][j] else "⬛"
                row.append(cell)
            print(f"{i+1}  " + " ".join(row))
        print()
    
    def toggle(x, y):
        """Переключить ячейку и соседей"""
        for dx, dy in [(0,0), (-1,0), (1,0), (0,-1), (0,1)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < size and 0 <= ny < size:
                board[nx][ny] = not board[nx][ny]
    
    def is_solved():
        return all(not cell for row in board for cell in row)
    
    notify("Click numbers to toggle lights. Goal: turn all OFF!", "info")
    
    while moves < max_moves:
        print_board()
        if is_solved():
            score = (max_moves - moves) * 10
            notify_box(f"🎉 Puzzle solved in {moves} moves!", "success", "You Win!")
            submit_score("Lights Out", score, {"moves": moves})
            add_xp(score // 2)
            unlock_achievement("win_game")
            input(t("press_enter"))
            return
        
        print(f"Moves: {moves}/{max_moves}")
        choice = input(f"{YELLOW}Enter row and column (e.g. 23 for row 2, col 3):{RESET} ").strip()
        
        if len(choice) != 2 or not choice.isdigit():
            notify("Invalid input! Use two digits (1-5)", "error")
            continue
        
        row, col = int(choice[0]) - 1, int(choice[1]) - 1
        if 0 <= row < size and 0 <= col < size:
            toggle(row, col)
            moves += 1
        else:
            notify("Out of bounds!", "error")
    
    if is_solved():
        # На случай, если решил на последнем ходе
        pass
    else:
        notify("Too many moves! Try again.", "error")
        add_xp(3)
        input(t("press_enter"))
def game_tower_of_hanoi():
    """Ханойская башня — перемести диски"""
    header("🗼 Tower of Hanoi")
    
    disks = 3  # Можно сделать выбор: 3–5 дисков
    towers = {
        'A': list(range(disks, 0, -1)),  # [3,2,1]
        'B': [],
        'C': []
    }
    moves = 0
    max_moves = (2 ** disks) + 5  # немного больше минимального
    
    def print_towers():
        print("\n" + " " * 5 + "A" + " " * 9 + "B" + " " * 9 + "C")
        for level in range(disks - 1, -1, -1):
            line = ""
            for tower in ['A', 'B', 'C']:
                if level < len(towers[tower]):
                    disk = towers[tower][level]
                    line += f"  {'=' * (disk * 2)}".ljust(10)
                else:
                    line += "    |      "
            print(line)
        print("  ──────────" * 3 + "\n")
    
    def is_solved():
        return len(towers['C']) == disks and towers['C'] == list(range(disks, 0, -1))
    
    notify(f"Move all disks from A to C. Larger can't go on smaller!", "info")
    print(f"{DIM}Minimal moves: {2**disks - 1}. You have {max_moves} moves.{RESET}\n")
    
    while moves < max_moves:
        print_towers()
        if is_solved():
            score = (max_moves - moves) * 15
            notify_box(f"🏆 Solved in {moves} moves!", "success", "Perfect!")
            submit_score("Tower of Hanoi", score, {"disks": disks, "moves": moves})
            add_xp(score // 3)
            unlock_achievement("win_game")
            input(t("press_enter"))
            return
        
        move = input(f"{YELLOW}Move from X to Y (e.g. AB):{RESET} ").strip().upper()
        if len(move) != 2 or move[0] not in "ABC" or move[1] not in "ABC":
            notify("Use format: AB, AC, BA, etc.", "error")
            continue
        
        src, dst = move[0], move[1]
        if src == dst:
            notify("Same tower!", "warning")
            continue
        
        if not towers[src]:
            notify(f"Tower {src} is empty!", "error")
            continue
        
        disk = towers[src][-1]
        if towers[dst] and towers[dst][-1] < disk:
            notify("Can't place larger disk on smaller!", "error")
            continue
        
        # Выполняем ход
        towers[src].pop()
        towers[dst].append(disk)
        moves += 1
    
    if is_solved():
        pass
    else:
        notify("Out of moves! The minimal solution is 7 moves for 3 disks.", "error")
        add_xp(5)
        input(t("press_enter"))
def game_guess_number():
    """Угадай число"""
    header(t("guess_number").upper())
    
    number = random.randint(1, 100)
    attempts = 0
    max_attempts = 7
    
    best = get_personal_best("Guess Number")
    if best:
        print(f"{DIM}Your best: {best} points{RESET}\n")
    
    notify("Guess a number between 1 and 100!", "info")
    
    while attempts < max_attempts:
        remaining = max_attempts - attempts
        guess = safe_input(f"\n{YELLOW}Your guess ({remaining} left):{RESET} ", int)
        
        if guess is None:
            return
        
        attempts += 1
        
        if guess < number:
            notify("Higher! ⬆️", "warning")
        elif guess > number:
            notify("Lower! ⬇️", "warning")
        else:
            score = (max_attempts - attempts + 1) * 100
            notify_box(f"Correct! Score: {score}", "success", "🎉 You Win!")
            
            submit_score("Guess Number", score, {"attempts": attempts})
            
            if attempts <= 3:
                unlock_achievement("win_game")
            
            add_xp(score // 20)
            input(t("press_enter"))
            return
    
    notify(f"Game Over! The number was {number}", "error")
    add_xp(2)
    input(t("press_enter"))
def game_rps():
    """Камень, ножницы, бумага"""
    header(t("rock_paper_scissors").upper())
    
    choices = ["rock", "paper", "scissors"]
    emojis = {"rock": "🪨", "paper": "📄", "scissors": "✂️"}
    
    wins = 0
    rounds = 5
    
    for round_num in range(1, rounds + 1):
        print(f"\n{CYAN}Round {round_num}/{rounds}{RESET}")
        print("1 - 🪨 Rock")
        print("2 - 📄 Paper")
        print("3 - ✂️ Scissors")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice not in [1, 2, 3]:
            continue
        
        player = choices[choice - 1]
        computer = random.choice(choices)
        
        print(f"\n  You: {emojis[player]}  vs  Computer: {emojis[computer]}")
        
        if player == computer:
            notify("Draw!", "info")
        elif (player == "rock" and computer == "scissors") or \
             (player == "paper" and computer == "rock") or \
             (player == "scissors" and computer == "paper"):
            notify("You win this round! 🎉", "success")
            wins += 1
        else:
            notify("Computer wins this round!", "warning")
    
    score = wins * 20
    
    print(f"\n{CYAN}{'═' * 30}{RESET}")
    print(f"  Final: {wins}/{rounds} wins")
    print(f"  Score: {score}")
    print(f"{CYAN}{'═' * 30}{RESET}")
    
    submit_score("RPS", score, {"wins": wins})
    add_xp(score // 10)
    
    input(t("press_enter"))
def game_hangman():
    """Виселица"""
    header(t("hangman").upper())
    
    words = ["python", "computer", "programming", "developer", "keyboard",
             "software", "hardware", "internet", "algorithm", "database"]
    
    word = random.choice(words)
    guessed = set()
    lives = 6
    
    while lives > 0:
        display = " ".join(c if c in guessed else "_" for c in word)
        
        print(f"\n  {CYAN}Word:{RESET} {display}")
        print(f"  {YELLOW}Lives:{RESET} {'❤️' * lives}")
        print(f"  {DIM}Guessed: {', '.join(sorted(guessed)) or 'none'}{RESET}")
        
        if all(c in guessed for c in word):
            score = lives * 50 + len(word) * 10
            notify_box(f"You won! The word was: {word}", "success", "🎉 Victory!")
            
            submit_score("Hangman", score, {"word": word, "lives": lives})
            add_xp(score // 10)
            input(t("press_enter"))
            return
        
        letter = input(f"\n{YELLOW}Guess a letter:{RESET} ").lower()
        
        if not letter or len(letter) != 1 or not letter.isalpha():
            continue
        
        if letter in guessed:
            notify("Already guessed!", "warning")
            continue
        
        guessed.add(letter)
        
        if letter in word:
            notify("Correct! ✓", "success")
        else:
            lives -= 1
            notify(f"Wrong! Lives left: {lives}", "error")
    
    notify(f"Game Over! The word was: {word}", "error")
    add_xp(5)
    input(t("press_enter"))
def game_tictactoe():
    """Крестики-нолики"""
    header(t("tic_tac_toe").upper())
    
    board = [" "] * 9
    
    def print_board():
        print()
        for i in range(3):
            row = board[i*3:(i+1)*3]
            cells = []
            for j, c in enumerate(row):
                idx = i * 3 + j
                if c == " ":
                    cells.append(f"{DIM}{idx + 1}{RESET}")
                elif c == "X":
                    cells.append(f"{GREEN}X{RESET}")
                else:
                    cells.append(f"{RED_TEXT}O{RESET}")
            print(f"  {cells[0]} │ {cells[1]} │ {cells[2]}")
            if i < 2:
                print(f"  ──┼───┼──")
        print()
    
    def check_winner(b, player):
        wins = [(0,1,2), (3,4,5), (6,7,8), (0,3,6), (1,4,7), (2,5,8), (0,4,8), (2,4,6)]
        return any(b[a] == b[b_] == b[c] == player for a, b_, c in wins)
    
    def computer_move():
        # Попробовать выиграть
        for i in range(9):
            if board[i] == " ":
                board[i] = "O"
                if check_winner(board, "O"):
                    return
                board[i] = " "
        
        # Заблокировать игрока
        for i in range(9):
            if board[i] == " ":
                board[i] = "X"
                if check_winner(board, "X"):
                    board[i] = "O"
                    return
                board[i] = " "
        
        # Центр
        if board[4] == " ":
            board[4] = "O"
            return
        
        # Случайный ход
        empty = [i for i in range(9) if board[i] == " "]
        if empty:
            board[random.choice(empty)] = "O"
    
    print("You are X, computer is O")
    print("Enter position (1-9)")
    
    while True:
        print_board()
        
        # Ход игрока
        move = safe_input(f"{YELLOW}Your move (1-9):{RESET} ", int)
        
        if move is None:
            return
        
        if move < 1 or move > 9 or board[move - 1] != " ":
            notify("Invalid move!", "error")
            continue
        
        board[move - 1] = "X"
        
        if check_winner(board, "X"):
            print_board()
            notify_box("You win!", "success", "🎉 Victory!")
            submit_score("TicTacToe", 100)
            unlock_achievement("win_game")
            add_xp(15)
            input(t("press_enter"))
            return
        
        if " " not in board:
            print_board()
            notify("It's a draw!", "info")
            submit_score("TicTacToe", 50)
            add_xp(5)
            input(t("press_enter"))
            return
        
        # Ход компьютера
        computer_move()
        
        if check_winner(board, "O"):
            print_board()
            notify("Computer wins!", "error")
            add_xp(2)
            input(t("press_enter"))
            return
        
        if " " not in board:
            print_board()
            notify("It's a draw!", "info")
            submit_score("TicTacToe", 50)
            add_xp(5)
            input(t("press_enter"))
            return
def game_dice():
    """Игра в кости"""
    header(t("dice_game").upper())
    
    total_score = 0
    rounds = 5
    
    for r in range(1, rounds + 1):
        print(f"\n{CYAN}Round {r}/{rounds}{RESET}")
        input(f"{YELLOW}Press Enter to roll...{RESET}")
        
        player_dice = [random.randint(1, 6), random.randint(1, 6)]
        computer_dice = [random.randint(1, 6), random.randint(1, 6)]
        
        player_sum = sum(player_dice)
        computer_sum = sum(computer_dice)
        
        print(f"  You: 🎲 {player_dice[0]} + 🎲 {player_dice[1]} = {player_sum}")
        print(f"  CPU: 🎲 {computer_dice[0]} + 🎲 {computer_dice[1]} = {computer_sum}")
        
        if player_sum > computer_sum:
            notify("You win this round! +20", "success")
            total_score += 20
        elif player_sum < computer_sum:
            notify("Computer wins!", "warning")
        else:
            notify("Draw! +10", "info")
            total_score += 10
    
    print(f"\n{CYAN}{'═' * 30}{RESET}")
    print(f"  Final Score: {total_score}")
    print(f"{CYAN}{'═' * 30}{RESET}")
    
    submit_score("Dice", total_score)
    add_xp(total_score // 10)
    
    input(t("press_enter"))
def game_coin():
    """Монетка"""
    header(t("coin_flip").upper())
    
    streak = 0
    max_streak = 0
    
    while True:
        print(f"\n{CYAN}Current streak: {streak} | Best: {max_streak}{RESET}")
        print("1 - Heads")
        print("2 - Tails")
        print("0 - Stop")
        
        choice = safe_input(f"\n{YELLOW}Your guess:{RESET} ", int)
        
        if choice == 0:
            break
        
        if choice not in [1, 2]:
            continue
        
        result = random.choice(["heads", "tails"])
        player_choice = "heads" if choice == 1 else "tails"
        
        emoji = "🪙" if result == "heads" else "⭕"
        print(f"\n  {emoji} {result.upper()}!")
        
        if player_choice == result:
            streak += 1
            max_streak = max(max_streak, streak)
            notify(f"Correct! Streak: {streak}", "success")
        else:
            notify(f"Wrong! Streak was: {streak}", "error")
            streak = 0
    
    score = max_streak * 15
    
    print(f"\n{CYAN}{'═' * 30}{RESET}")
    print(f"  Best Streak: {max_streak}")
    print(f"  Score: {score}")
    print(f"{CYAN}{'═' * 30}{RESET}")
    
    if max_streak >= 5:
        submit_score("Coin Flip", score, {"streak": max_streak})
    
    add_xp(max_streak * 2)
    input(t("press_enter"))
def game_number_memory():
    """Запомни число"""
    header(t("number_memory").upper())
    
    best = get_personal_best("Number Memory")
    if best:
        print(f"{DIM}Your best: Level {best}{RESET}\n")
    
    notify("Memorize the number and type it back!", "info")
    
    level = 1
    
    while True:
        digits = level + 2
        number = "".join([str(random.randint(0, 9)) for _ in range(digits)])
        
        print(f"\n{CYAN}Level {level} - {digits} digits{RESET}")
        print(f"\n  {GREEN}{BOLD}{number}{RESET}")
        
        display_time = max(1.0, digits * 0.4)
        time.sleep(display_time)
        
        clear_screen()
        header(t("number_memory").upper())
        
        print(f"{CYAN}Level {level}{RESET}\n")
        guess = input(f"{YELLOW}Enter the number:{RESET} ")
        
        if guess == number:
            notify("✓ Correct!", "success")
            level += 1
            add_xp(level)
        else:
            notify(f"✗ Wrong! It was {number}", "error")
            break
    
    print(f"\n{CYAN}{'═' * 30}{RESET}")
    print(f"  You reached Level {level}!")
    print(f"{CYAN}{'═' * 30}{RESET}")
    
    submit_score("Number Memory", level)
    
    if level >= 5:
        unlock_achievement("win_game")
    
    input(t("press_enter"))
def game_math_quiz():
    """Математическая викторина"""
    header(t("math_quiz").upper())
    
    score = 0
    streak = 0
    max_streak = 0
    questions = 10
    
    best = get_personal_best("Math Quiz")
    if best:
        print(f"{DIM}Your best: {best} points{RESET}\n")
    
    start_time = time.time()
    
    for i in range(questions):
        difficulty = 1 + (i // 3)
        
        if difficulty == 1:
            a, b = random.randint(1, 20), random.randint(1, 20)
            op = random.choice(['+', '-'])
        elif difficulty == 2:
            a, b = random.randint(1, 50), random.randint(1, 30)
            op = random.choice(['+', '-', '*'])
        else:
            a, b = random.randint(2, 12), random.randint(2, 12)
            op = random.choice(['+', '-', '*'])
        
        if op == '+':
            answer = a + b
        elif op == '-':
            if a < b:
                a, b = b, a
            answer = a - b
        else:
            answer = a * b
        
        print(f"\n{CYAN}Question {i + 1}/{questions}{RESET} (Streak: {streak}🔥)")
        print(f"{YELLOW}{a} {op} {b} = ?{RESET}")
        
        guess = safe_input(f"{GREEN}>{RESET} ", int)
        
        if guess == answer:
            streak += 1
            max_streak = max(max_streak, streak)
            points = 10 * (1 + streak // 3)
            score += points
            notify(f"✓ Correct! +{points}", "success")
        else:
            streak = 0
            notify(f"✗ Wrong! Answer: {answer}", "error")
    
    elapsed = time.time() - start_time
    
    speed_bonus = 50 if elapsed < 30 else (25 if elapsed < 60 else 0)
    score += speed_bonus
    
    print(f"\n{CYAN}{'═' * 35}{RESET}")
    print(f"  Score: {score}")
    print(f"  Time: {elapsed:.1f}s")
    print(f"  Max Streak: {max_streak}🔥")
    if speed_bonus:
        print(f"  Speed Bonus: +{speed_bonus}")
    print(f"{CYAN}{'═' * 35}{RESET}")
    
    submit_score("Math Quiz", score, {"time": elapsed, "streak": max_streak})
    add_xp(score // 10)
    
    input(t("press_enter"))
def game_blackjack():
    """Блэкджек"""
    header(t("blackjack").upper())
    
    def card_value(card):
        if card in ['J', 'Q', 'K']:
            return 10
        elif card == 'A':
            return 11
        return card
    
    def hand_value(hand):
        value = sum(card_value(c) for c in hand)
        aces = hand.count('A')
        while value > 21 and aces:
            value -= 10
            aces -= 1
        return value
    
    def display_hand(hand, name, hide_first=False):
        if hide_first:
            print(f"  {name}: [?] {' '.join(str(c) for c in hand[1:])}")
        else:
            print(f"  {name}: {' '.join(str(c) for c in hand)} = {hand_value(hand)}")
    
    money = 100
    max_money = 100
    games_played = 0
    
    notify("Get as close to 21 without going over!", "info")
    
    while money > 0:
        print(f"\n{CYAN}Money: ${money}{RESET}")
        
        bet = safe_input(f"{YELLOW}Bet (0 to quit):{RESET} ", int)
        
        if not bet or bet <= 0:
            break
        
        if bet > money:
            notify("Not enough money!", "error")
            continue
        
        deck = [2, 3, 4, 5, 6, 7, 8, 9, 10, 'J', 'Q', 'K', 'A'] * 4
        random.shuffle(deck)
        
        player_hand = [deck.pop(), deck.pop()]
        dealer_hand = [deck.pop(), deck.pop()]
        
        game_over = False
        
        while not game_over:
            print()
            display_hand(dealer_hand, "Dealer", hide_first=True)
            display_hand(player_hand, "You")
            
            if hand_value(player_hand) == 21:
                notify("Blackjack!", "success")
                break
            
            if hand_value(player_hand) > 21:
                notify("Bust! You lose.", "error")
                money -= bet
                game_over = True
                break
            
            action = input(f"\n{YELLOW}(H)it or (S)tand?{RESET} ").lower()
            
            if action == 'h':
                player_hand.append(deck.pop())
            elif action == 's':
                break
        
        if not game_over and hand_value(player_hand) <= 21:
            print(f"\n{CYAN}Dealer's turn:{RESET}")
            display_hand(dealer_hand, "Dealer")
            
            while hand_value(dealer_hand) < 17:
                time.sleep(0.5)
                dealer_hand.append(deck.pop())
                display_hand(dealer_hand, "Dealer")
            
            player_val = hand_value(player_hand)
            dealer_val = hand_value(dealer_hand)
            
            print()
            if dealer_val > 21:
                notify(f"Dealer busts! +${bet}", "success")
                money += bet
            elif player_val > dealer_val:
                notify(f"You win! +${bet}", "success")
                money += bet
            elif player_val < dealer_val:
                notify(f"Dealer wins. -${bet}", "error")
                money -= bet
            else:
                notify("Push! Tie.", "warning")
        
        max_money = max(max_money, money)
        games_played += 1
        
        if games_played == 1:
            unlock_achievement("play_game")
    
    if max_money > 100:
        submit_score("Blackjack", max_money, {"games": games_played})
        if max_money >= 200:
            unlock_achievement("win_game")
    
    add_xp(games_played * 2)
    input(t("press_enter"))
def game_slots():
    """Слоты"""
    header(t("slots").upper())
    
    symbols = ["🍒", "🍋", "🍊", "🍇", "⭐", "💎", "7️⃣"]
    payouts = {
        ("🍒", "🍒", "🍒"): 5,
        ("🍋", "🍋", "🍋"): 10,
        ("🍊", "🍊", "🍊"): 15,
        ("🍇", "🍇", "🍇"): 20,
        ("⭐", "⭐", "⭐"): 50,
        ("💎", "💎", "💎"): 100,
        ("7️⃣", "7️⃣", "7️⃣"): 500,
    }
    
    money = 100
    max_money = 100
    spins = 0
    
    notify("🎰 Welcome to AirQ Slots!", "info")
    print(f"\n{CYAN}Payouts:{RESET}")
    for combo, payout in sorted(payouts.items(), key=lambda x: x[1]):
        print(f"  {combo[0]} {combo[1]} {combo[2]} = {payout}x")
    print(f"  Any 2 matching = 2x")
    
    while money > 0:
        print(f"\n{CYAN}Money: ${money}{RESET}")
        
        bet = safe_input(f"{YELLOW}Bet (0 to quit):{RESET} ", int)
        
        if not bet or bet <= 0:
            break
        
        if bet > money:
            notify("Not enough money!", "error")
            continue
        
        print(f"\n{YELLOW}Spinning...{RESET}")
        
        for _ in range(5):
            r1, r2, r3 = random.choice(symbols), random.choice(symbols), random.choice(symbols)
            print(f"\r  [ {r1} | {r2} | {r3} ]  ", end="", flush=True)
            time.sleep(0.15)
        
        result = (random.choice(symbols), random.choice(symbols), random.choice(symbols))
        print(f"\r  [ {result[0]} | {result[1]} | {result[2]} ]  ")
        
        if result in payouts:
            winnings = bet * payouts[result]
            money += winnings
            notify(f"🎉 JACKPOT! +${winnings}!", "success")
        elif result[0] == result[1] or result[1] == result[2] or result[0] == result[2]:
            winnings = bet * 2
            money += winnings
            notify(f"Two matching! +${winnings}!", "info")
        else:
            money -= bet
            notify(f"No match. -${bet}", "warning")
        
        max_money = max(max_money, money)
        spins += 1
    
    if max_money > 100:
        submit_score("Slots", max_money, {"spins": spins})
        if max_money >= 500:
            unlock_achievement("win_game")
    
    add_xp(spins)
    
    print(f"\n{CYAN}Final: ${money} | Max: ${max_money} | Spins: {spins}{RESET}")
    input(t("press_enter"))
def game_pattern_recall():
    """Запомни последовательность"""
    header("🧠 Pattern Recall")
    
    level = 1
    sequence = []
    
    while True:
        # Добавляем новый элемент
        sequence.append(random.choice(['▲', '●', '■', '◆']))
        
        print(f"\n{CYAN}Level {level} — Memorize:{RESET}")
        for i, sym in enumerate(sequence):
            print(f"  {sym}", end="", flush=True)
            time.sleep(0.6)
            if i < len(sequence) - 1:
                print(" → ", end="", flush=True)
        time.sleep(1)
        clear_screen()
        header("🧠 Pattern Recall")
        
        print(f"\n{YELLOW}Repeat the sequence:{RESET}")
        user_seq = input("Enter symbols (e.g. ▲●■): ").replace(" ", "")
        
        expected = "".join(sequence)
        if user_seq == expected:
            notify("✓ Correct!", "success")
            level += 1
            add_xp(level * 2)
        else:
            notify(f"✗ Wrong! Correct: {expected}", "error")
            break
    
    submit_score("Pattern Recall", level)
    input(t("press_enter"))
def game_pong():
    """Простой Pong против ИИ"""
    header("🏓 Pong")
    
    width, height = 40, 10
    ball_x, ball_y = width // 2, height // 2
    ball_dx, ball_dy = 1, 1
    player_y = height // 2
    ai_y = height // 2
    player_score = 0
    ai_score = 0
    
    def draw():
        clear_screen()
        header("🏓 Pong")
        field = [[' ' for _ in range(width)] for _ in range(height)]
        
        # Ракетки
        for dy in [-1, 0, 1]:
            if 0 <= player_y + dy < height:
                field[player_y + dy][1] = '█'
            if 0 <= ai_y + dy < height:
                field[ai_y + dy][width - 2] = '█'
        
        # Мяч
        if 0 <= ball_y < height and 0 <= ball_x < width:
            field[ball_y][ball_x] = '●'
        
        # Вывод
        print(f"You: {player_score} | AI: {ai_score}\n")
        print('┌' + '─' * width + '┐')
        for row in field:
            print('│' + ''.join(row) + '│')
        print('└' + '─' * width + '┘')
        print("\nW/S — move | Q — quit")
    
    notify("Score 5 points to win!", "info")
    time.sleep(1)
    
    while player_score < 5 and ai_score < 5:
        draw()
        
        # Управление
        try:
            cmd = input(f"{YELLOW}>{RESET} ").strip().lower()
            if cmd == 'w' and player_y > 1:
                player_y -= 1
            elif cmd == 's' and player_y < height - 2:
                player_y += 1
            elif cmd == 'q':
                return
        except Exception:
            pass
        
        # ИИ следует за мячом
        if ai_y < ball_y and ai_y < height - 2:
            ai_y += 1
        elif ai_y > ball_y and ai_y > 1:
            ai_y -= 1
        
        # Движение мяча
        ball_x += ball_dx
        ball_y += ball_dy
        
        # Отскок от стен
        if ball_y <= 0 or ball_y >= height - 1:
            ball_dy *= -1
        
        # Отскок от ракеток
        if ball_x == 2 and abs(ball_y - player_y) <= 1:
            ball_dx = 1
        elif ball_x == width - 3 and abs(ball_y - ai_y) <= 1:
            ball_dx = -1
        
        # Забитый гол
        if ball_x < 0:
            ai_score += 1
            ball_x, ball_y = width // 2, height // 2
            ball_dx = -1
            time.sleep(0.5)
        elif ball_x >= width:
            player_score += 1
            ball_x, ball_y = width // 2, height // 2
            ball_dx = 1
            time.sleep(0.5)
    
    winner = "You" if player_score == 5 else "AI"
    notify_box(f"{winner} wins!", "success" if winner == "You" else "error", "🏓 Pong")
    score = player_score * 20 + (5 - ai_score) * 10
    submit_score("Pong", score)
    add_xp(30 if winner == "You" else 10)
    if winner == "You":
        unlock_achievement("win_game")
    
    input(t("press_enter"))
def game_tetris():
    """Упрощённый Tetris"""
    header("🧱 Tetris")
    
    width, height = 10, 20
    board = [[0 for _ in range(width)] for _ in range(height)]
    shapes = [
        [[1, 1, 1, 1]],  # I
        [[1, 1], [1, 1]],  # O
        [[0, 1, 0], [1, 1, 1]],  # T
        [[1, 1, 0], [0, 1, 1]],  # S
        [[0, 1, 1], [1, 1, 0]],  # Z
        [[1, 0, 0], [1, 1, 1]],  # J
        [[0, 0, 1], [1, 1, 1]]   # L
    ]
    
    current_shape = random.choice(shapes)
    current_x = width // 2 - len(current_shape[0]) // 2
    current_y = 0
    score = 0
    level = 1
    lines = 0
    
    def rotate_shape(shape):
        return [list(row) for row in zip(*shape[::-1])]
    
    def can_place(shape, x, y):
        for r, row in enumerate(shape):
            for c, cell in enumerate(row):
                if cell:
                    nx, ny = x + c, y + r
                    if nx < 0 or nx >= width or ny >= height or (ny >= 0 and board[ny][nx]):
                        return False
        return True
    
    def place_shape(shape, x, y):
        for r, row in enumerate(shape):
            for c, cell in enumerate(row):
                if cell:
                    board[y + r][x + c] = 1
    
    def clear_lines():
        nonlocal lines, score, level
        new_board = []
        cleared = 0
        for row in board:
            if all(cell for cell in row):
                cleared += 1
            else:
                new_board.append(row)
        for _ in range(cleared):
            new_board.insert(0, [0]*width)
        board[:] = new_board
        lines += cleared
        score += [0, 100, 300, 500, 800][cleared] * level
        level = lines // 10 + 1
    
    def draw():
        clear_screen()
        header("🧱 Tetris")
        display = [row[:] for row in board]
        # Наложить текущую фигуру
        for r, row in enumerate(current_shape):
            for c, cell in enumerate(row):
                if cell:
                    nx, ny = current_x + c, current_y + r
                    if 0 <= ny < height and 0 <= nx < width:
                        display[ny][nx] = 2
        print(f"Score: {score} | Level: {level} | Lines: {lines}\n")
        for row in display:
            line = ""
            for cell in row:
                if cell == 0:
                    line += "⬜"
                elif cell == 1:
                    line += "⬛"
                else:
                    line += "🟦"
            print(line)
        print("\nA/D — move | W — rotate | S — drop | Q — quit")
    
    notify("Clear lines to score points!", "info")
    time.sleep(1)
    
    fall_time = 0
    fall_speed = 0.5 / level
    
    while True:
        draw()
        start = time.time()
        
        # Управление
        try:
            cmd = input(f"{YELLOW}>{RESET} ").strip().lower()
            if cmd == 'a' and can_place(current_shape, current_x - 1, current_y):
                current_x -= 1
            elif cmd == 'd' and can_place(current_shape, current_x + 1, current_y):
                current_x += 1
            elif cmd == 'w':
                rotated = rotate_shape(current_shape)
                if can_place(rotated, current_x, current_y):
                    current_shape = rotated
            elif cmd == 's':
                while can_place(current_shape, current_x, current_y + 1):
                    current_y += 1
                place_shape(current_shape, current_x, current_y)
                clear_lines()
                current_shape = random.choice(shapes)
                current_x = width // 2 - len(current_shape[0]) // 2
                current_y = 0
                if not can_place(current_shape, current_x, current_y):
                    break
            elif cmd == 'q':
                return
        except Exception:
            pass
        
        # Автоматическое падение
        fall_time += time.time() - start
        if fall_time > fall_speed:
            if can_place(current_shape, current_x, current_y + 1):
                current_y += 1
            else:
                place_shape(current_shape, current_x, current_y)
                clear_lines()
                current_shape = random.choice(shapes)
                current_x = width // 2 - len(current_shape[0]) // 2
                current_y = 0
                if not can_place(current_shape, current_x, current_y):
                    break
            fall_time = 0
    
    submit_score("Tetris", score)
    add_xp(score // 20)
    if score >= 1000:
        unlock_achievement("win_game")
    
    notify_box(f"Game Over! Score: {score}", "info", "🧱 Tetris")
    input(t("press_enter"))
def game_anagrams():
    """Анаграммы"""
    header("🔤 Anagrams")
    
    words = ["PYTHON", "COMPUTER", "PROGRAM", "ALGORITHM", "DEVELOPER", "KEYBOARD", "MONITOR", "SOFTWARE"]
    rounds = 5
    score = 0
    
    notify("Rearrange the letters to form a word!", "info")
    
    for i in range(rounds):
        word = random.choice(words).upper()
        anagram = list(word)
        random.shuffle(anagram)
        anagram_str = "".join(anagram)
        
        print(f"\n{CYAN}Round {i+1}/{rounds}{RESET}")
        print(f"Anagram: {anagram_str}")
        
        guess = input(f"{YELLOW}Your answer:{RESET} ").strip().upper()
        if guess == word:
            round_score = 100
            score += round_score
            notify("✓ Correct!", "success")
        else:
            notify(f"✗ Answer: {word}", "error")
    
    submit_score("Anagrams", score)
    add_xp(score // 20)
    if score >= 400:
        unlock_achievement("win_game")
    
    input(t("press_enter"))
def game_typing_race():
    """Гонка на скорость печати"""
    header("⌨️ Typing Race")
    
    phrases = [
        "The quick brown fox jumps over the lazy dog",
        "Programming is fun and challenging",
        "AirQuantinum Game Edition is awesome",
        "Type fast but accurately",
        "Python makes terminal games easy"
    ]
    
    phrase = random.choice(phrases)
    print(f"\n{CYAN}Type this:{RESET}\n{phrase}\n")
    
    notify("Press Enter when ready...", "info")
    input()
    
    start_time = time.time()
    user_input = input(f"{YELLOW}>{RESET} ")
    end_time = time.time()
    
    elapsed = end_time - start_time
    accuracy = sum(1 for a, b in zip(phrase, user_input) if a == b) / len(phrase) * 100
    wpm = len(user_input) / 5 / (elapsed / 60)  # слова в минуту
    
    score = int(wpm * accuracy / 100)
    
    print(f"\nTime: {elapsed:.2f}s | WPM: {wpm:.1f} | Accuracy: {accuracy:.1f}%")
    
    submit_score("Typing Race", score)
    add_xp(max(1, score // 5))
    if score >= 50:
        unlock_achievement("win_game")
    
    input(t("press_enter"))
def game_tower_defense():
    """Текстовая Tower Defense"""
    header("🏰 Tower Defense")
    
    castle_hp = 100
    gold = 50
    enemies = []
    towers = []
    wave = 1
    
    def spawn_enemies():
        count = wave * 2
        for _ in range(count):
            enemies.append({"hp": 10 + wave*2, "damage": 5 + wave, "speed": 1})
    
    def build_tower():
        nonlocal gold
        if gold >= 30:
            towers.append({"damage": 10 + wave*2, "range": 2})
            gold -= 30
            notify("Tower built!", "success")
        else:
            notify("Not enough gold!", "error")
    
    def attack():
        nonlocal castle_hp
        damage_to_castle = 0
        for enemy in enemies[:]:
            # Башни атакуют
            if towers and random.random() < 0.7:
                enemy["hp"] -= random.choice(towers)["damage"]
                if enemy["hp"] <= 0:
                    enemies.remove(enemy)
                    gold += 10
            else:
                # Враги атакуют замок
                damage_to_castle += enemy["damage"]
        
        castle_hp -= damage_to_castle
        if castle_hp < 0:
            castle_hp = 0
    
    notify("Defend your castle from waves of enemies!", "info")
    
    while castle_hp > 0 and wave <= 5:
        print(f"\n{CYAN}Wave {wave} | Castle HP: {castle_hp} | Gold: {gold}{RESET}")
        print(f"Towers: {len(towers)} | Enemies: {len(enemies)}")
        
        if not enemies:
            spawn_enemies()
            print(f"\n{GREEN}Wave {wave} incoming!{RESET}")
            time.sleep(1)
        
        print("\n1 - Build tower (30 gold)")
        print("2 - Wait")
        choice = safe_input(f"{YELLOW}>{RESET} ", int)
        
        if choice == 1:
            build_tower()
        elif choice != 2:
            continue
        
        attack()
        wave += 1 if not enemies else 0
    
    score = gold + (5 - wave) * 20 + castle_hp
    submit_score("Tower Defense", score)
    add_xp(score // 10)
    if castle_hp > 0:
        notify_box("You defended the castle!", "success", "🏆 Victory!")
        unlock_achievement("win_game")
    else:
        notify("Castle destroyed!", "error")
    
    input(t("press_enter"))
def game_high_low():
    """High-Low карточная игра"""
    header("🃏 High-Low")
    
    deck = list(range(1, 14)) * 4  # 1=Ace, 11=J, 12=Q, 13=K
    random.shuffle(deck)
    score = 0
    current = deck.pop()
    
    notify("Will next card be higher or lower?", "info")
    
    while deck and score < 10:
        print(f"\nCurrent card: {current}")
        guess = input(f"{YELLOW}Higher (H) or Lower (L)?{RESET} ").strip().lower()
        if guess not in ['h', 'l']:
            continue
        
        next_card = deck.pop()
        correct = (guess == 'h' and next_card > current) or (guess == 'l' and next_card < current)
        
        print(f"Next card: {next_card}")
        if correct:
            score += 1
            notify("✓ Correct!", "success")
            current = next_card
        else:
            notify("✗ Wrong!", "error")
            break
    
    submit_score("High-Low", score)
    add_xp(score * 5)
    if score >= 8:
        unlock_achievement("win_game")
    
    input(t("press_enter"))
def game_lucky_number():
    """Счастливое число"""
    header("🍀 Lucky Number")
    
    lucky = random.randint(1, 100)
    attempts = 0
    max_attempts = 7
    
    notify("Guess the lucky number (1-100)!", "info")
    
    while attempts < max_attempts:
        guess = safe_input(f"\n{YELLOW}Your guess ({max_attempts - attempts} left):{RESET} ", int)
        if guess is None:
            return
        
        attempts += 1
        if guess == lucky:
            score = (max_attempts - attempts + 1) * 50
            notify_box(f"🎉 You found it! Score: {score}", "success", "Lucky Winner!")
            submit_score("Lucky Number", score)
            add_xp(score // 10)
            unlock_achievement("win_game")
            input(t("press_enter"))
            return
        elif guess < lucky:
            notify("Higher! ⬆️", "warning")
        else:
            notify("Lower! ⬇️", "warning")
    
    notify(f"Game over! The number was {lucky}", "error")
    add_xp(5)
    input(t("press_enter"))
def game_trivia_battle():
    """Викторина"""
    header("🧠 Trivia Battle")
    
    questions = [
        ("What year was Python created?", "1991"),
        ("What does CPU stand for?", "Central Processing Unit"),
        ("How many bits in a byte?", "8"),
        ("What is the capital of France?", "Paris"),
        ("What is 2^10?", "1024")
    ]
    
    score = 0
    for q, ans in questions:
        print(f"\n{CYAN}{q}{RESET}")
        user = input(f"{YELLOW}Answer:{RESET} ").strip()
        if user.lower() == ans.lower():
            score += 100
            notify("✓ Correct!", "success")
        else:
            notify(f"✗ Answer: {ans}", "error")
    
    submit_score("Trivia Battle", score)
    add_xp(score // 20)
    if score >= 400:
        unlock_achievement("win_game")
    
    input(t("press_enter"))
def game_guess_drawing():
    """Угадай ASCII-рисунок"""
    header("🎨 Guess the Drawing")
    
    drawings = {
        "Cat": """
   /\\_/\\  
  ( o.o ) 
   > ^ <
""",
        "Dog": """
   / \\__
  (    @\\___
  /         O
 /   (_____/
/_____/   U
""",
        "Rocket": """
    |
   / \\
  |===|
  |   |
 /_____\\
""",
        "House": """
   /\\   
  /  \\  
 /____\\ 
 |    |
 |____|
""",
        "Tree": """
   /\\   
  /  \\  
 /____\\ 
   ||   
   ||
"""
    }
    
    score = 0
    for name, art in drawings.items():
        print(art)
        guess = input(f"{YELLOW}What is this?{RESET} ").strip().lower()
        if guess == name.lower():
            score += 100
            notify("✓ Correct!", "success")
        else:
            notify(f"✗ It's a {name}", "error")
    
    submit_score("Guess the Drawing", score)
    add_xp(score // 20)
    if score >= 400:
        unlock_achievement("win_game")
    
    input(t("press_enter"))
def game_charades():
    """Шарады (текстовая версия)"""
    header("🎭 Charades")
    
    words = ["MOVIE", "MUSIC", "DANCE", "SLEEP", "EAT", "DRINK", "RUN", "JUMP"]
    rounds = 3
    score = 0
    
    notify("Act out the word without speaking!", "info")
    print(f"{DIM}(In this text version, just guess the word){RESET}")
    
    for i in range(rounds):
        word = random.choice(words)
        print(f"\n{CYAN}Round {i+1}/{rounds}{RESET}")
        input(f"{YELLOW}Press Enter to reveal word...{RESET}")
        print(f"Word: {word}")
        confirm = input(f"{YELLOW}Got it? (y/n):{RESET} ").strip().lower()
        if confirm == 'y':
            score += 100
        else:
            score += 50
    
    submit_score("Charades", score)
    add_xp(score // 50)
    input(t("press_enter"))
def game_werewolf():
    """Текстовая версия Оборотней"""
    header("🐺 Werewolf")
    
    roles = ["Villager", "Villager", "Villager", "Seer", "Werewolf"]
    random.shuffle(roles)
    player_role = roles[0]
    werewolves = [i for i, r in enumerate(roles) if r == "Werewolf"]
    seer = roles.index("Seer") if "Seer" in roles else -1
    
    notify(f"Your role: {player_role}", "info")
    time.sleep(1)
    
    # Ночь
    if player_role == "Werewolf":
        print(f"\n{RED_TEXT}Choose a victim (1-4):{RESET}")
        victim = safe_input("> ", int)
    elif player_role == "Seer":
        print(f"\n{BLUE}Check a player (1-4):{RESET}")
        check = safe_input("> ", int)
        if check and 1 <= check <= 4:
            notify(f"Player {check} is {roles[check]}", "info")
    
    # День
    print(f"\n{YELLOW}Daytime! Discuss and vote.{RESET}")
    vote = safe_input("Vote for player (1-4): ", int)
    eliminated = vote - 1 if vote else 0
    
    if eliminated in werewolves:
        notify("🐺 Werewolf eliminated! Villagers win!", "success")
        score = 200
    else:
        notify("🐺 Werewolves win!", "error")
        score = 50
    
    submit_score("Werewolf", score)
    add_xp(20)
    input(t("press_enter"))
def game_mafia():
    """Мафия (упрощённая)"""
    header("🔫 Mafia")
    
    roles = ["Citizen", "Citizen", "Citizen", "Detective", "Mafia"]
    random.shuffle(roles)
    player_role = roles[0]
    
    notify(f"Your role: {player_role}", "info")
    time.sleep(1)
    
    # Ночь
    if player_role == "Mafia":
        print(f"\n{RED_TEXT}Kill a citizen (1-4):{RESET}")
        target = safe_input("> ", int)
    elif player_role == "Detective":
        print(f"\n{BLUE}Check a player (1-4):{RESET}")
        check = safe_input("> ", int)
        if check and 1 <= check <= 4:
            notify(f"Player {check} is {roles[check]}", "info")
    
    # День
    print(f"\n{YELLOW}Vote to eliminate:{RESET}")
    vote = safe_input("Player (1-4): ", int)
    eliminated = vote - 1 if vote else 0
    
    mafia_alive = any(r == "Mafia" for r in roles)
    citizens_alive = any(r in ["Citizen", "Detective"] for r in roles)
    
    if not mafia_alive:
        notify("🔫 Mafia eliminated! Citizens win!", "success")
        score = 200
    elif not citizens_alive:
        notify("🔫 Mafia wins!", "error")
        score = 50
    else:
        notify("Game continues...", "info")
        score = 100
    
    submit_score("Mafia", score)
    add_xp(20)
    input(t("press_enter"))
def game_ai_chat():
    """Чат с простым ИИ"""
    header("🤖 AI Chat Game")
    
    responses = {
        "hello": "Hi there! How can I help?",
        "how are you": "I'm just a program, but thanks for asking!",
        "what is your name": "I'm AirQuantinum AI!",
        "bye": "Goodbye! Have a great day!",
        "default": "Interesting! Tell me more."
    }
    
    score = 0
    turns = 0
    notify("Chat with the AI! Say 'bye' to end.", "info")
    
    while turns < 5:
        user = input(f"{YELLOW}You:{RESET} ").strip().lower()
        if not user:
            continue
        
        response = responses.get(user, responses["default"])
        print(f"{GREEN}AI:{RESET} {response}")
        
        if user == "bye":
            break
        
        score += 20
        turns += 1
    
    submit_score("AI Chat", score)
    add_xp(10)
    input(t("press_enter"))
def game_story_gen():
    """Генератор случайных историй"""
    header("📖 Story Generator")
    
    characters = ["knight", "wizard", "robot", "pirate", "astronaut"]
    settings = ["castle", "forest", "space station", "desert", "underwater city"]
    problems = ["lost treasure", "evil dragon", "broken engine", "ancient curse", "alien invasion"]
    solutions = ["brave heart", "magic spell", "technical skill", "teamwork", "clever plan"]
    
    story = f"Once upon a time, a {random.choice(characters)} in a {random.choice(settings)} faced a {random.choice(problems)}. Using their {random.choice(solutions)}, they saved the day!"
    
    print(f"\n{CYAN}Your story:{RESET}\n{story}\n")
    
    like = input(f"{YELLOW}Did you like it? (y/n):{RESET} ").strip().lower()
    score = 100 if like == 'y' else 50
    
    submit_score("Story Generator", score)
    add_xp(15)
    input(t("press_enter"))
def game_poker():
    """Упрощённый Texas Hold'em против ИИ"""
    header("🃏 Poker")
    
    ranks = '23456789TJQKA'
    suits = '♠♥♦♣'
    deck = [r + s for r in ranks for s in suits]
    
    def hand_rank(hand):
        # Очень упрощённая оценка
        values = [ranks.index(card[0]) for card in hand]
        suits_in_hand = [card[1] for card in hand]
        is_flush = len(set(suits_in_hand)) == 1
        values.sort()
        is_straight = values == list(range(values[0], values[0]+5))
        
        if is_straight and is_flush:
            return 8  # Straight flush
        elif any(values.count(v) == 4 for v in values):
            return 7  # Four of a kind
        elif any(values.count(v) == 3 for v in values) and any(values.count(v) == 2 for v in values):
            return 6  # Full house
        elif is_flush:
            return 5  # Flush
        elif is_straight:
            return 4  # Straight
        elif any(values.count(v) == 3 for v in values):
            return 3  # Three of a kind
        elif len([v for v in set(values) if values.count(v) == 2]) == 2:
            return 2  # Two pair
        elif any(values.count(v) == 2 for v in values):
            return 1  # One pair
        else:
            return 0  # High card
    
    money = 100
    rounds = 0
    
    notify("Play Texas Hold'em against AI!", "info")
    
    while money > 10 and rounds < 5:
        rounds += 1
        print(f"\n{CYAN}Round {rounds} | Money: ${money}{RESET}")
        if money < 10:
            break
        
        bet = 10
        money -= bet
        
        # Раздача
        random.shuffle(deck)
        player_hand = deck[:2]
        ai_hand = deck[2:4]
        community = deck[4:7]
        
        print(f"\nYour hand: {' '.join(player_hand)}")
        print(f"Community: {' '.join(community)}")
        
        # Оценка рук
        player_full = player_hand + community
        ai_full = ai_hand + community
        player_score = hand_rank(player_full)
        ai_score = hand_rank(ai_full)
        
        print(f"\nAI hand: {' '.join(ai_hand)}")
        
        if player_score > ai_score:
            winnings = bet * 2
            money += winnings
            notify(f"🎉 You win ${winnings}!", "success")
        elif player_score < ai_score:
            notify("❌ AI wins.", "error")
        else:
            money += bet  # возврат
            notify("🤝 Tie!", "info")
    
    submit_score("Poker", money)
    add_xp(money // 10)
    if money >= 200:
        unlock_achievement("win_game")
    
    input(t("press_enter"))
def game_bingo():
    """Классическое бинго"""
    header("🎯 Bingo")
    
    # Генерация карточки 5x5
    card = []
    for col in range(5):
        start = col * 15 + 1
        numbers = random.sample(range(start, start + 15), 5)
        card.append(numbers)
    card[2][2] = 'FREE'  # центр — бесплатно
    
    # Транспонируем для удобства вывода
    display_card = [[card[col][row] for col in range(5)] for row in range(5)]
    
    called = set()
    turns = 0
    
    def print_card():
        print("\n   B   I   N   G   O")
        for row in display_card:
            line = " "
            for cell in row:
                if cell == 'FREE':
                    line += "[★] "
                elif cell in called:
                    line += f"[{cell:2}] "
                else:
                    line += f" {cell:2}  "
            print(line)
        print()
    
    def check_bingo():
        # Проверка строк
        for row in display_card:
            if all(cell in called or cell == 'FREE' for cell in row):
                return True
        # Проверка столбцов
        for col in range(5):
            if all(display_card[row][col] in called or display_card[row][col] == 'FREE' for row in range(5)):
                return True
        # Диагонали
        if all(display_card[i][i] in called or display_card[i][i] == 'FREE' for i in range(5)):
            return True
        if all(display_card[i][4-i] in called or display_card[i][4-i] == 'FREE' for i in range(5)):
            return True
        return False
    
    notify("Mark numbers as they are called!", "info")
    print(f"{DIM}Type 'call' to draw next number, 'check' to verify bingo{RESET}")
    
    while turns < 50:
        print_card()
        if check_bingo():
            score = max(500 - turns * 10, 100)
            notify_box("🎉 BINGO!", "success", "You win!")
            submit_score("Bingo", score)
            add_xp(40)
            unlock_achievement("win_game")
            input(t("press_enter"))
            return
        
        cmd = input(f"{YELLOW}>{RESET} ").strip().lower()
        if cmd == 'call':
            num = random.randint(1, 75)
            called.add(num)
            turns += 1
            print(f"\n  📢 Called: {num}")
        elif cmd == 'check':
            pass
        else:
            continue
    
    notify("Too many calls! Try again.", "error")
    add_xp(10)
    input(t("press_enter"))
def game_scrabble_helper():
    """Помощник для Скрэббла — находит лучшее слово из букв"""
    header("🧩 Scrabble Helper")
    
    dictionary = ["PYTHON", "GAME", "WORD", "PLAY", "CODE", "AIR", "QUANT", "FUN", "LOGIC", "PUZZLE"]
    
    letters = input(f"{YELLOW}Enter your letters (e.g. PYTHON):{RESET} ").strip().upper()
    if not letters:
        notify("No letters entered!", "error")
        input(t("press_enter"))
        return
    
    def can_form(word, letters):
        letter_list = list(letters)
        for char in word:
            if char in letter_list:
                letter_list.remove(char)
            else:
                return False
        return True
    
    valid_words = [word for word in dictionary if can_form(word, letters)]
    valid_words.sort(key=len, reverse=True)
    
    if valid_words:
        best = valid_words[0]
        score = len(best) * 10
        print(f"\n{GREEN}Best word: {best} ({score} points){RESET}")
        print(f"\nOther options: {', '.join(valid_words[:5])}")
        submit_score("Scrabble Helper", score)
        add_xp(score // 5)
    else:
        notify("No valid words found!", "warning")
        add_xp(5)
    
    input(t("press_enter"))
def game_rubiks_2d():
    """2D-версия кубика Рубика (3x3)"""
    header("🧊 Rubik's Cube (2D)")
    
    # Начальное состояние: каждая грань — свой цвет
    cube = [
        [['R']*3, ['R']*3, ['R']*3],  # Red
        [['G']*3, ['G']*3, ['G']*3],  # Green
        [['B']*3, ['B']*3, ['B']*3],  # Blue
        [['Y']*3, ['Y']*3, ['Y']*3],  # Yellow
        [['O']*3, ['O']*3, ['O']*3],  # Orange
        [['W']*3, ['W']*3, ['W']*3]   # White
    ]
    
    # Перемешиваем
    moves = ["R", "L", "U", "D", "F", "B"]
    for _ in range(20):
        move = random.choice(moves)
        # В реальной реализации здесь была бы логика поворота
        # Для демо просто имитируем
    
    def print_cube():
        print("\n  Top (White)")
        for row in cube[5]:
            print("    " + " ".join(row))
        print("\nFront (Red)  Right (Green) Back (Orange) Left (Blue)")
        for i in range(3):
            print("  " + " ".join(cube[0][i]) + "    " + " ".join(cube[1][i]) + 
                  "     " + " ".join(cube[4][i]) + "      " + " ".join(cube[2][i]))
        print("\n  Bottom (Yellow)")
        for row in cube[3]:
            print("    " + " ".join(row))
        print()
    
    notify("Solve the cube by rotating faces!", "info")
    print(f"{DIM}Commands: R, L, U, D, F, B (add ' to reverse){RESET}")
    print(f"{DIM}Type 'solve' to check if solved{RESET}")
    
    moves_done = 0
    while moves_done < 50:
        print_cube()
        cmd = input(f"{YELLOW}> {RESET}").strip().upper()
        if cmd == 'SOLVE':
            # Проверка: все грани однородны
            solved = all(all(cell == face[0][0] for row in face for cell in row) for face in cube)
            if solved:
                score = 500 - moves_done * 5
                notify_box("🎉 Cube solved!", "success", "Master Cuber!")
                submit_score("Rubik's Cube", score)
                add_xp(50)
                unlock_achievement("win_game")
                input(t("press_enter"))
                return
            else:
                notify("Not solved yet!", "warning")
        elif cmd in ["R", "L", "U", "D", "F", "B", "R'", "L'", "U'", "D'", "F'", "B'"]:
            moves_done += 1
            # Здесь должна быть логика поворота
            notify(f"Moved {cmd}", "info")
        else:
            notify("Invalid move!", "error")
    
    notify("Too many moves! Try again.", "error")
    add_xp(10)
    input(t("press_enter"))
def game_escape_room():
    """Текстовая игра «Побег из комнаты»"""
    header("🚪 Escape Room")
    
    inventory = []
    room_state = {"door_locked": True, "key_found": False, "code": str(random.randint(100, 999))}
    
    puzzles = [
        ("There's a locked drawer. Type 'open drawer' to try.", "drawer"),
        ("A safe with a 3-digit code. Type 'enter XXX'.", "safe"),
        ("A bookshelf with a loose book. Type 'take book'.", "book")
    ]
    
    notify("Find clues and escape the room!", "info")
    time.sleep(1)
    
    moves = 0
    while moves < 20 and room_state["door_locked"]:
        print(f"\nInventory: {inventory if inventory else 'Empty'}")
        if moves == 0:
            print("\nYou're in a small room. There's a door, a drawer, a safe, and a bookshelf.")
        
        action = input(f"{YELLOW}> {RESET}").strip().lower()
        moves += 1
        
        if "drawer" in action and not room_state["key_found"]:
            print("You find a key inside!")
            inventory.append("key")
            room_state["key_found"] = True
        elif "book" in action and "book" not in inventory:
            print("You take the book. A note falls out: 'The code is hidden in plain sight.'")
            inventory.append("book")
        elif "enter" in action:
            code = ''.join(filter(str.isdigit, action))
            if code == room_state["code"]:
                print("The safe opens! You find a door handle inside.")
                inventory.append("handle")
            else:
                print("Wrong code!")
        elif "door" in action:
            if "key" in inventory and "handle" in inventory:
                room_state["door_locked"] = False
                print("You unlock the door and escape!")
            else:
                print("The door is locked. You need a key and a handle.")
        else:
            print("I don't understand that command.")
    
    if not room_state["door_locked"]:
        score = 300 - moves * 10
        notify_box("🎉 You escaped!", "success", "Escape Artist!")
        submit_score("Escape Room", score)
        add_xp(40)
        unlock_achievement("win_game")
    else:
        notify("Time's up! You're still trapped.", "error")
        add_xp(10)
    
    input(t("press_enter"))
def game_rpg_lite():
    """Простая текстовая RPG"""
    header("⚔️ RPG Lite")
    
    player = {"hp": 100, "attack": 15, "level": 1, "xp": 0}
    enemies = [
        {"name": "Goblin", "hp": 30, "attack": 8, "xp": 20},
        {"name": "Orc", "hp": 50, "attack": 12, "xp": 35},
        {"name": "Dragon", "hp": 100, "attack": 20, "xp": 100}
    ]
    
    notify("Battle monsters to level up!", "info")
    
    for enemy in enemies:
        print(f"\n{RED_TEXT}A wild {enemy['name']} appears!{RESET}")
        enemy_hp = enemy["hp"]
        
        while player["hp"] > 0 and enemy_hp > 0:
            print(f"\nYour HP: {player['hp']} | {enemy['name']} HP: {enemy_hp}")
            print("1 - Attack\n2 - Heal (20 HP)\n3 - Run")
            choice = safe_input(f"{YELLOW}> {RESET}", int)
            
            if choice == 1:
                damage = random.randint(player["attack"] - 3, player["attack"] + 3)
                enemy_hp -= damage
                print(f"You deal {damage} damage!")
            elif choice == 2:
                player["hp"] = min(100, player["hp"] + 20)
                print("You heal yourself!")
            elif choice == 3:
                if random.random() < 0.5:
                    print("You escaped!")
                    return
                else:
                    print("Couldn't escape!")
            
            if enemy_hp > 0:
                damage = random.randint(enemy["attack"] - 2, enemy["attack"] + 2)
                player["hp"] -= damage
                print(f"{enemy['name']} deals {damage} damage!")
        
        if player["hp"] <= 0:
            notify("💀 You died!", "error")
            add_xp(5)
            input(t("press_enter"))
            return
        
        print(f"\n{GREEN}You defeated the {enemy['name']}!{RESET}")
        player["xp"] += enemy["xp"]
        # Уровень
        if player["xp"] >= player["level"] * 50:
            player["level"] += 1
            player["hp"] = 100
            player["attack"] += 5
            notify(f"🎉 Level up! You are now level {player['level']}!", "success")
    
    score = player["level"] * 100 + player["xp"]
    notify_box("🏆 You completed the quest!", "success", "Hero of AirQuantinum!")
    submit_score("RPG Lite", score)
    add_xp(50)
    unlock_achievement("win_game")
    input(t("press_enter"))
def game_text_adventure():
    """Текстовое приключение"""
    header("📜 Text Adventure")
    
    scenes = {
        "start": {
            "text": "You stand at a crossroads. North leads to a forest, east to a cave.",
            "choices": [("North", "forest"), ("East", "cave"), ("Quit", "end")]
        },
        "forest": {
            "text": "In the forest, you find a treasure chest!",
            "choices": [("Open it", "treasure"), ("Go back", "start")]
        },
        "cave": {
            "text": "The cave is dark. You hear growling...",
            "choices": [("Enter", "dragon"), ("Run", "start")]
        },
        "treasure": {
            "text": "You found 100 gold coins!",
            "choices": [("Continue", "end")]
        },
        "dragon": {
            "text": "A dragon blocks your way! Roll a die (1-6). Need 4+ to survive.",
            "choices": [("Roll", "roll")]
        },
        "roll": {
            "text": "",
            "choices": [("End", "end")]
        }
    }
    
    current = "start"
    gold = 0
    survived = True
    
    while current != "end":
        scene = scenes[current]
        print(f"\n{scene['text']}")
        
        if current == "roll":
            roll = random.randint(1, 6)
            if roll >= 4:
                gold += 200
                print(f"You rolled {roll}! The dragon lets you pass. +200 gold!")
            else:
                survived = False
                print(f"You rolled {roll}! The dragon eats you...")
            current = "end"
            continue
        
        for i, (choice, _) in enumerate(scene["choices"], 1):
            print(f"{i} - {choice}")
        
        choice = safe_input(f"{YELLOW}> {RESET}", int)
        if choice and 1 <= choice <= len(scene["choices"]):
            current = scene["choices"][choice - 1][1]
            if current == "treasure":
                gold += 100
        else:
            current = "end"
    
    if survived:
        notify_box(f"Adventure complete! Gold: {gold}", "success", "Brave Explorer!")
        submit_score("Text Adventure", gold)
        add_xp(gold // 10)
        if gold >= 200:
            unlock_achievement("win_game")
    else:
        notify("Game over! Better luck next time.", "error")
        add_xp(10)
    
    input(t("press_enter"))
def show_game_stats():
    """Статистика по играм пользователя"""
    header("📊 Game Stats")
    
    user_data = get_current_user_data()
    if not user_data:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    stats = user_data.get("stats", {})
    games_played = stats.get("games_played", 0)
    total_score = stats.get("total_score", 0)
    
    # Загружаем лидерборды
    load_leaderboards()
    
    print(f"{CYAN}Overall:{RESET}")
    print(f"  • Games Played: {games_played}")
    print(f"  • Total Score: {total_score}")
    print(f"  • Avg Score: {total_score // games_played if games_played > 0 else 0}")
    
    print(f"\n{CYAN}Top Games:{RESET}")
    if leaderboards:
        # Собираем личные рекорды
        personal_best = {}
        for game, entries in leaderboards.items():
            for entry in entries:
                if entry['user'].lower() == current_user.lower():
                    personal_best[game] = entry['score']
                    break
        
        if personal_best:
            sorted_games = sorted(personal_best.items(), key=lambda x: x[1], reverse=True)
            for game, score in sorted_games[:5]:
                print(f"  • {game}: {score}")
        else:
            print(f"  {DIM}No scores yet{RESET}")
    else:
        print(f"  {DIM}No games played{RESET}")
    
    input(f"\n{t('press_enter')}")
def daily_challenge():
    """Ежедневный вызов — одна случайная игра с бонусом"""
    header("🌟 Daily Challenge")
    
    challenges = [
        ("Guess the Number", game_guess_number),
        ("Pattern Recall", game_pattern_recall),
        ("Mastermind", game_mastermind),
        ("Connect Four", game_connect_four),
        ("Wordle", game_wordle)
    ]
    
    # Определяем ежедневный вызов по дате
    today = datetime.now().strftime("%Y-%m-%d")
    seed = hash(today) % len(challenges)
    challenge_name, challenge_func = challenges[seed]
    
    print(f"\n{CYAN}Today's Challenge:{RESET} {challenge_name}")
    print(f"{YELLOW}Complete it for double XP!{RESET}\n")
    
    confirm = input(f"{YELLOW}Start challenge? (y/n):{RESET} ").strip().lower()
    if confirm != 'y':
        return
    
    # Сохраняем текущий XP
    user_data = get_current_user_data()
    xp_before = user_data["stats"]["xp"] if user_data else 0
    
    # Запускаем игру
    challenge_func()
    
    # Добавляем бонусный XP
    user_data = get_current_user_data()
    if user_data:
        xp_after = user_data["stats"]["xp"]
        bonus = (xp_after - xp_before)  # удваиваем полученный XP
        if bonus > 0:
            user_data["stats"]["xp"] += bonus
            update_user_data(user_data)
            notify(f"🌟 Bonus XP: +{bonus}!", "success")
    
    input(t("press_enter"))
def random_game():
    """Запустить случайную игру"""
    header("🎲 Random Game")
    
    all_games = [
        game_guess_number, game_rps, game_hangman, game_tictactoe,
        game_dice, game_coin, game_number_memory, game_math_quiz,
        game_blackjack, game_slots, game_pattern_recall, game_mastermind,
        game_space_invaders, game_connect_four, game_battleship,
        game_minesweeper, game_sudoku, game_roulette, game_poker,
        game_wordle, game_crossword, game_2048, game_flappy_bird,
        game_pong, game_tetris, game_anagrams, game_typing_race,
        game_tower_defense, game_high_low, game_lucky_number,
        game_trivia_battle, game_guess_drawing, game_charades,
        game_werewolf, game_mafia, game_ai_chat, game_story_gen,
        game_bingo, game_scrabble_helper, game_rubiks_2d,
        game_escape_room, game_rpg_lite, game_text_adventure
    ]
    
    selected = random.choice(all_games)
    game_name = selected.__name__.replace("game_", "").replace("_", " ").title()
    
    print(f"\n{CYAN}Randomly selected:{RESET} {game_name}")
    time.sleep(1)
    
    selected()

# ==================== БАЗОВЫЕ ПРИЛОЖЕНИЯ ====================

def notepad_app():
    """Timestamped, editable and groupable personal notes."""
    if not logged_in:
        notify(t('login_required'),"warning"); input(t("press_enter")); return
    notes_file=os.path.join(_user_home(),"data","notes.airq")
    notes=load_airq_file(notes_file) or {}
    if not isinstance(notes,dict): notes={}
    # Normalize legacy string notes.
    for name,value in list(notes.items()):
        if not isinstance(value,dict): notes[name]={"content":str(value),"created":"unknown","modified":"unknown","group":"General"}
        else: value.setdefault("group","General"); value.setdefault("created","unknown"); value.setdefault("modified","unknown")
    while True:
        header("Notes")
        print("0 back | 1 create | 2 view/edit | 3 delete | 4 list/group")
        choice=safe_input("> ",int)
        if choice==0: save_airq_file(notes_file,notes); return
        if choice==1:
            name=input("Title: ").strip()
            if not name or len(name)>120: notify("Title must be 1..120 chars","error"); continue
            group=input("Group (default General): ").strip() or "General"
            print("Content (finish with a line containing .save):")
            body=[]
            while True:
                line=input()
                if line==".save": break
                body.append(line)
            stamp=datetime.now().isoformat(timespec="seconds")
            notes[name]={"content":"\n".join(body),"created":stamp,"modified":stamp,"group":group[:64]}
            save_airq_file(notes_file,notes); continue
        if choice in (2,3,4):
            grouped={}
            for name,note in notes.items(): grouped.setdefault(note.get("group","General"),[]).append(name)
            for group,names in grouped.items():
                print(f"[{group}]")
                for name in names: print(f"  {name} | created {notes[name].get('created','unknown')}")
            if choice==4: input(t("press_enter")); continue
            name=input("Title to edit/delete: ").strip()
            if name not in notes: notify("Note not found","warning"); continue
            if choice==3:
                del notes[name]; save_airq_file(notes_file,notes); continue
            print(f"Created: {notes[name].get('created')} | Modified: {notes[name].get('modified')} | Group: {notes[name].get('group')}")
            print(notes[name].get("content","")); action=input("E edit / G change group / ENTER back: ").strip().upper()
            if action=="E":
                print("New content (.save to finish):"); body=[]
                while True:
                    line=input()
                    if line==".save": break
                    body.append(line)
                notes[name]["content"]="\n".join(body); notes[name]["modified"]=datetime.now().isoformat(timespec="seconds")
            elif action=="G": notes[name]["group"]=input("New group: ").strip()[:64] or "General"; notes[name]["modified"]=datetime.now().isoformat(timespec="seconds")
            save_airq_file(notes_file,notes)


def calculator_app():
    """Unified scientific calculator with persistent history."""
    return calculator_app2()


def calendar_app():
    """Calendar with jump, reminders, day offsets and season indicator."""
    if not logged_in:
        notify(t('login_required'),"warning"); input(t("press_enter")); return
    now=datetime.now(); view=now.date(); reminders_file=os.path.join(_user_home(),"config","calendar_reminders.airq")
    reminders=load_airq_file(reminders_file) or {}
    if not isinstance(reminders,dict): reminders={}
    pid=start_process("Calendar","app")
    try:
        while True:
            header("Calendar")
            season=("Winter" if view.month in (12,1,2) else "Spring" if view.month in (3,4,5) else "Summer" if view.month in (6,7,8) else "Autumn")
            print(f"{calendar.month_name[view.month]} {view.year} | {season} | {view.isoformat()}")
            print(calendar.month(view.year,view.month))
            for k,v in sorted(reminders.items()):
                if k.startswith(view.strftime("%Y-%m")): print(f"Reminder {k}: {v}")
            print("Commands: 0 back | 1 prev month | 2 next month | 3 today | j YYYY-MM-DD | +/-N days | r YYYY-MM-DD HH:MM text")
            cmd=input("> ").strip()
            if cmd=="0": return
            if cmd=="1": view=(view.replace(day=1)-timedelta(days=1)); continue
            if cmd=="2":
                view=(view.replace(day=28)+timedelta(days=4)).replace(day=1); continue
            if cmd=="3": view=datetime.now().date(); continue
            if re.fullmatch(r"[+-]\d+",cmd): view+=timedelta(days=int(cmd)); continue
            if cmd.lower().startswith("j "):
                try: view=datetime.strptime(cmd[2:].strip(),"%Y-%m-%d").date()
                except ValueError: notify("Use YYYY-MM-DD","error")
                continue
            if cmd.lower().startswith("r "):
                try:
                    parts=cmd[2:].split(maxsplit=2)
                    if len(parts)<3: raise ValueError
                    day=datetime.strptime(parts[0],"%Y-%m-%d").date()
                    datetime.strptime(parts[1],"%H:%M")
                    reminders[f"{day.isoformat()} {parts[1]}"]=parts[2]
                    save_airq_file(reminders_file,reminders); notify("Reminder saved","success")
                except ValueError: notify("Use: r YYYY-MM-DD HH:MM reminder text","error")
    finally: stop_process(pid)


def weather_app():
    """Погода"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header(t("weather").upper())
    
    conditions = [
        ("☀️ Sunny", random.randint(20, 35)),
        ("⛅ Cloudy", random.randint(15, 25)),
        ("🌧️ Rainy", random.randint(10, 20)),
        ("❄️ Snowy", random.randint(-10, 5)),
        ("🌫️ Foggy", random.randint(5, 15)),
    ]
    
    cond, temp = random.choice(conditions)
    humidity = random.randint(30, 90)
    wind = random.randint(0, 30)
    
    print(f"{CYAN}╔{'═' * 35}╗{RESET}")
    print(f"{CYAN}║{RESET}  📍 Current Location")
    print(f"{CYAN}╟{'─' * 35}╢{RESET}")
    print(f"{CYAN}║{RESET}  {cond}")
    print(f"{CYAN}║{RESET}  🌡️ {temp}°C / {int(temp * 9/5 + 32)}°F")
    print(f"{CYAN}║{RESET}  💧 Humidity: {humidity}%")
    print(f"{CYAN}║{RESET}  💨 Wind: {wind} km/h")
    print(f"{CYAN}╚{'═' * 35}╝{RESET}")
    
    input(t("press_enter"))

def time_app():
    """Время"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header(t("time_app").upper())
    
    now = datetime.now()
    
    colors = get_theme_colors()
    
    print(f"""
    {colors['primary']}╔═══════════════════════════╗{RESET}
    {colors['primary']}║{RESET}                           {colors['primary']}║{RESET}
    {colors['primary']}║{RESET}      {BOLD}{now.strftime('%H:%M:%S')}{RESET}          {colors['primary']}║{RESET}
    {colors['primary']}║{RESET}                           {colors['primary']}║{RESET}
    {colors['primary']}║{RESET}   {now.strftime('%A'):<10}           {colors['primary']}║{RESET}
    {colors['primary']}║{RESET}   {now.strftime('%d %B %Y'):<20}{colors['primary']}║{RESET}
    {colors['primary']}║{RESET}                           {colors['primary']}║{RESET}
    {colors['primary']}╚═══════════════════════════╝{RESET}
    """)
    
    input(t("press_enter"))

def stopwatch_app():
    """Секундомер"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header(t("stopwatch").upper())
    
    notify("Press Enter to start, then Enter to stop. 'q' to quit.", "info")
    
    laps = []
    
    while True:
        user_input = input(f"\n{YELLOW}Press Enter to start ('q' to quit):{RESET} ")
        
        if user_input.lower() == 'q':
            return
        
        start_time = time.time()
        notify("⏱️ Started! Press Enter to stop...", "info")
        
        input()
        
        elapsed = time.time() - start_time
        minutes = int(elapsed // 60)
        seconds = elapsed % 60
        
        result = f"{minutes:02d}:{seconds:06.3f}"
        laps.append(elapsed)
        
        notify_box(f"Time: {result}", "success", "⏱️ Stopwatch")
        
        if len(laps) > 1:
            print(f"\n{CYAN}Laps:{RESET}")
            for i, lap in enumerate(laps, 1):
                m = int(lap // 60)
                s = lap % 60
                print(f"  {i}. {m:02d}:{s:06.3f}")

def timer_app():
    """Таймер"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header(t("timer").upper())
    
    user_input = input(f"{YELLOW}Enter time (seconds or mm:ss):{RESET} ")
    
    try:
        if ':' in user_input:
            parts = user_input.split(':')
            total = int(parts[0]) * 60 + int(parts[1])
        else:
            total = int(user_input)
        
        if total <= 0:
            notify("Invalid time!", "error")
            return
        
        notify(f"Timer: {total}s. Press Ctrl+C to cancel.", "info")
        
        pid = start_process("Timer", "app")
        
        try:
            for remaining in range(total, 0, -1):
                mins = remaining // 60
                secs = remaining % 60
                print(f"\r   {CYAN}⏱️  {mins:02d}:{secs:02d}  {RESET}", end="", flush=True)
                time.sleep(1)
            
            print()
            notify_box("⏰ Time's up! ⏰", "success", "Timer")
            
        except KeyboardInterrupt:
            print()
            notify("Cancelled", "warning")
        
        stop_process(pid)
        
    except ValueError:
        notify("Invalid input!", "error")
    
    input(t("press_enter"))

def unit_converter():
    """Конвертер"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    while True:
        header(t("converter").upper())
        
        print("1 - Length (m ↔ ft)")
        print("2 - Weight (kg ↔ lbs)")
        print("3 - Temperature (°C ↔ °F)")
        print("4 - Data (KB ↔ MB ↔ GB)")
        print(f"0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            return
        elif choice == 1:
            val = safe_input("Meters: ", float)
            if val is not None:
                print(f"= {val * 3.28084:.4f} feet")
                print(f"= {val * 100:.2f} cm")
        elif choice == 2:
            val = safe_input("Kilograms: ", float)
            if val is not None:
                print(f"= {val * 2.20462:.4f} lbs")
                print(f"= {val * 1000:.2f} grams")
        elif choice == 3:
            val = safe_input("Celsius: ", float)
            if val is not None:
                print(f"= {(val * 9/5) + 32:.2f} °F")
                print(f"= {val + 273.15:.2f} K")
        elif choice == 4:
            val = safe_input("Megabytes: ", float)
            if val is not None:
                print(f"= {val * 1024:.2f} KB")
                print(f"= {val / 1024:.6f} GB")
        
        input(f"\n{t('press_enter')}")

def password_generator():
    """Генератор паролей"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header(t("password_gen").upper())
    
    print("1 - Simple (8)")
    print("2 - Medium (12)")
    print("3 - Strong (16)")
    print("4 - Custom")
    
    choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
    
    chars = string.ascii_letters + string.digits
    
    if choice == 1:
        length = 8
    elif choice == 2:
        length = 12
        chars += "!@#$%"
    elif choice == 3:
        length = 16
        chars += "!@#$%^&*"
    elif choice == 4:
        length = safe_input("Length (8-64): ", int) or 12
        length = max(8, min(64, length))
        chars += "!@#$%^&*"
    else:
        return
    
    password = ''.join(random.choice(chars) for _ in range(length))
    
    print(f"\n{CYAN}{'═' * 40}{RESET}")
    print(f"  {GREEN}{BOLD}{password}{RESET}")
    print(f"{CYAN}{'═' * 40}{RESET}")
    
    strength = sum([
        any(c.islower() for c in password),
        any(c.isupper() for c in password),
        any(c.isdigit() for c in password),
        any(c in "!@#$%^&*" for c in password),
        length >= 12
    ])
    
    labels = ["Weak", "Fair", "Good", "Strong", "Very Strong"]
    print(f"  Strength: {labels[min(strength, 4)]}")
    
    input(t("press_enter"))

def fortune_cookie():
    """Печенье удачи"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header(t("fortune").upper())
    
    fortunes = [
        "Your code will compile on the first try.",
        "A great opportunity awaits you.",
        "Today is good to learn something new.",
        "Success is near!",
        "Your next project will be legendary.",
        "Good things come to those who code.",
        "A bug you've been hunting will reveal itself.",
        "Your creativity will solve a difficult problem.",
    ]
    
    fortune = random.choice(fortunes)
    
    print(f"""
{YELLOW}
        _______
       /       \\
      /  🥠     \\
     /           \\
    /             \\
   /______________\\
{RESET}
    """)
    
    time.sleep(0.5)
    
    notify_box(fortune, "success", "🥠 Your Fortune")
    
    lucky = random.sample(range(1, 50), 6)
    print(f"\n{CYAN}Lucky numbers: {', '.join(map(str, sorted(lucky)))}{RESET}")
    
    add_xp(1)
    input(t("press_enter"))
# ==================== ТЕРМИНАЛ ====================
# ==================== СЕТЕВОЙ КЛИЕНТ ====================

import socket
import json
import threading
import queue

# Глобальные переменные для сети
client_socket = None
server_thread = None
message_queue = queue.Queue()
listening = False

MAX_FRAME = 4 * 1024 * 1024  # максимальный размер кадра из сети (байт)

def terminal_app():
    """Терминал"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header(t("terminal").upper())
    
    pid = start_process("Terminal", "app")
    current_dir = "~"
    
    print(f"{CYAN}AirQuantinum Terminal v{VERSION}{RESET}")
    print(f"{DIM}{t('terminal_help')}{RESET}\n")
    
    while True:
        try:
            cmd = input(f"{GREEN}{current_user}@airq{RESET}:{CYAN}{current_dir}{RESET}$ ")
        except KeyboardInterrupt:
            print()
            continue
        except EOFError:
            break
        
        if not cmd.strip():
            continue
        
        parts = cmd.strip().split()
        command = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []
        # AirQuantinum maintenance panels are terminal-only commands.
        if command in {"aq-bios", "--bios"}:
            bios_boot_screen()
            continue
        elif command in {"aq-loader", "--loader"}:
            aq_loader()
            continue
        elif command in {"aq-recovery", "--recovery"}:
            aq_recovery()
            continue
                # === Recovery/Root перехват команд ===
        if RECOVERY_AVAILABLE:
            handled, response = _recovery.handle_terminal_command(cmd, current_user)
            if handled:
                if response == "BOOT_RECOVERY":
                    _boot_into_recovery()
                elif response:
                    print(response)
                continue
        # === Конец перехвата ===
        if command == "exit" or command == "quit":
            break
        elif command == "help":
            print(f"""
{CYAN}Available commands:{RESET}
  help          - Show this help
  clear/cls     - Clear screen
  echo <text>   - Print text
  date          - Show date/time
  whoami        - Show current user
  uptime        - System uptime
  version       - System version
  neofetch      - System info
  ls            - List files
  pwd           - Current directory
  cd <dir>      - Change directory
  cat <file>    - Show file content
  touch <file>  - Create file
  rm <file>     - Delete file
  mkdir <dir>   - Create directory
  ps            - List processes
  kill <pid>    - Kill process
  ping <host>   - Ping server
  history       - Command history
  calc <expr>   - Calculate
  aq-bios       - Open BIOS configuration
  aq-loader     - Open startup-loader configuration
  aq-recovery   - Open Recovery workspace
  exit          - Exit terminal
""")
        elif command in ["clear", "cls"]:
            header(t("terminal").upper())
            print(f"{CYAN}AirQuantinum Terminal v{VERSION}{RESET}\n")
        elif command == "echo":
            print(" ".join(args))
        elif command == "date":
            print(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        elif command == "whoami":
            print(current_user)
        elif command == "uptime":
            print(f"Uptime: {get_uptime()}")
        elif command == "version":
            print(f"AirQuantinum v{VERSION} ({CODENAME})")
        elif command == "neofetch":
            user_data = get_current_user_data()
            level = user_data['stats']['level'] if user_data else 1
            print(f"""
{CYAN}   █████████████████    {RESET}   ─────────────────────
{CYAN}   ██████████████████   {RESET}   OS: AirQuantinum {VERSION}
{CYAN}   ███████████████████  {RESET}   Host: {platform.system()} {platform.release()}
{CYAN}   ████████████████████ {RESET}   Kernel: {CODENAME}
{CYAN}   ███████████████████  {RESET}   Uptime: {get_uptime()}
{CYAN}   ██████████████████   {RESET}   User Level: {level}
{CYAN}   █████████████████    {RESET}   Shell: airq-terminal
{CYAN}   AirQuantinum 1.4+    {RESET}   Theme: {theme}

""") 
        elif command == "sysinfo" and RECOVERY_AVAILABLE:
            _recovery.print_system_info()
        elif command == "recovery.boot" and RECOVERY_AVAILABLE:
            _boot_into_recovery()
        elif command == "ls":
            user_dir = os.path.join(AIRQ_USERS, current_user.lower())
            if os.path.exists(user_dir):
                items = os.listdir(user_dir)
                for item in items:
                    if os.path.isdir(os.path.join(user_dir, item)):
                        print(f"  {CYAN}{item}/{RESET}")
                    else:
                        print(f"  {item}")
            else:
                print("  (empty)")
        elif command == "pwd":
            print(current_dir)
        elif command == "cd":
            if args:
                if args[0] == "..":
                    current_dir = "~"
                else:
                    current_dir = f"~/{args[0]}"
            else:
                current_dir = "~"
        elif command == "ps":
            procs = get_all_processes()
            print(f"{'PID':<6} {'NAME':<20} {'CPU':<8} {'MEM':<8} {'TYPE'}")
            print("-" * 50)
            for pid_num, proc in procs.items():
                print(f"{proc['pid']:<6} {proc['name']:<20} {proc.get('cpu', 0):<8} {proc.get('memory', 0):<8} {proc.get('type', 'user')}")
        elif command == "kill":
            if args:
                try:
                    kill_pid = int(args[0])
                    if kill_pid <= 10:
                        print(f"{RED_TEXT}Cannot kill system process{RESET}")
                    elif stop_process(kill_pid):
                        print(f"Process {kill_pid} terminated")
                    else:
                        print(f"Process {kill_pid} not found")
                except:
                    print("Invalid PID")
            else:
                print("Usage: kill <pid>")
        elif command == "ping":
            if args:
                print(f"Pinging {args[0]}...")
                ping_val, status = ping_server(args[0], 80)
                if status == "online":
                    print(f"  Reply: {ping_val}ms")
                else:
                    print(f"  {RED_TEXT}Host unreachable{RESET}")
            else:
                print("Usage: ping <host>")
        elif command == "calc":
            if args:
                try:
                    result = _safe_expression(" ".join(args))
                    print(f"= {result}")
                except Exception as e:
                    print(f"{RED_TEXT}Error: {e}{RESET}")
            else:
                print("Usage: calc <expression>")
        elif command == "touch":
            if args:
                print(f"Created: {args[0]}")
            else:
                print("Usage: touch <filename>")
        elif command == "mkdir":
            if args:
                print(f"Created directory: {args[0]}")
            else:
                print("Usage: mkdir <dirname>")
        elif command == "cat":
            if args:
                print(f"{DIM}(File content would appear here){RESET}")
            else:
                print("Usage: cat <filename>")
        elif command == "rm":
            if args:
                print(f"Removed: {args[0]}")
            else:
                print("Usage: rm <filename>")
        elif command == "import":
            if not args:
                print(f"{RED_TEXT}Usage: import <filename>{RESET}")
            else:
                filename = args[0]
                _handle_import_command(filename)
        elif command.startswith("root.py/"):
            _handle_root_subcommand(cmd.strip())
        elif command == "root.py":
            print(f"{CYAN}root.py subcommands:{RESET}")
            print(f"  root.py/create  — Create /ROOTING account")
            print(f"  root.status     — Check root status")
        elif command == "$root":
            _handle_dollar_root()
        elif command == "root.status":
            _handle_root_status()
        elif command == "recovery.boot":
            if RECOVERY_AVAILABLE:
                _boot_into_recovery()
            else:
                print(f"{RED_TEXT}Recovery system not available{RESET}")
        else:
            print(f"{RED_TEXT}Command not found: {command}{RESET}")
    
    stop_process(pid)
def _handle_import_command(filename):
    """Обработка команды import <file> в терминале"""
    import_dir = os.path.join(AIRQ_ROOT, "import")
    os.makedirs(import_dir, exist_ok=True)

    # Проверить файл в import папке
    import_path = os.path.join(import_dir, filename)

    # Также проверить в текущей директории (рядом с airquantinum.py)
    local_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)

    source_path = None
    if os.path.exists(import_path):
        source_path = import_path
    elif os.path.exists(local_path):
        # Скопировать в import
        try:
            shutil.copy2(local_path, import_path)
            source_path = import_path
            print(f"{GREEN}  Copied {filename} to import folder{RESET}")
        except Exception as e:
            print(f"{RED_TEXT}  Failed to copy: {e}{RESET}")
            return

    if not source_path:
        print(f"{RED_TEXT}  File not found: {filename}{RESET}")
        print(f"{YELLOW}  Place the file in:{RESET}")
        print(f"    {import_dir}")
        print(f"    or next to airquantinum.py")
        return

    # Обработка root.py
    if filename.lower() == "root.py":
        _handle_root_import(source_path)
        return

    # Обработка rootrecovery1.5.py
    if "recovery" in filename.lower():
        if RECOVERY_AVAILABLE:
            result = _recovery.process_import(filename)
            if result:
                print(f"{GREEN}  ✓ {filename} imported and processed{RESET}")
            else:
                print(f"{RED_TEXT}  Failed to process {filename}{RESET}")
        else:
            print(f"{RED_TEXT}  Recovery system not available{RESET}")
        return

    # Обработка .airqapp файлов
    if filename.endswith('.airqapp') or filename.endswith('.py'):
        print(f"{GREEN}  ✓ File imported: {filename}{RESET}")
        print(f"{CYAN}  Use BuildApps to load it{RESET}")
        return

    print(f"{YELLOW}  Unknown file type: {filename}{RESET}")
    print(f"{CYAN}  Supported: root.py, rootrecovery*.py, *.airqapp, *.py{RESET}")


def _handle_root_import(source_path):
    """Обработка import root.py"""
    try:
        # Попробовать загрузить модуль root
        import importlib.util
        spec = importlib.util.spec_from_file_location("root_module", source_path)
        root_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(root_mod)

        # Вызвать send_root_request
        if hasattr(root_mod, 'send_root_request'):
            key = root_mod.send_root_request()
            print()
            print(f"{GREEN}  ✓ root.py imported successfully{RESET}")
            print()
            print(f"{CYAN}  ╔══════════════════════════════════════════╗{RESET}")
            print(f"{CYAN}  ║          ROOT KEY GENERATED              ║{RESET}")
            print(f"{CYAN}  ╠══════════════════════════════════════════╣{RESET}")
            print(f"{CYAN}  ║{RESET}  {YELLOW}{key[:32]}{RESET}  {CYAN}║{RESET}")
            print(f"{CYAN}  ║{RESET}  {YELLOW}{key[32:]}{RESET}  {CYAN}║{RESET}")
            print(f"{CYAN}  ╠══════════════════════════════════════════╣{RESET}")
            print(f"{CYAN}  ║{RESET}{WHITE_TEXT}Save this key! You need it to login{RESET}{CYAN}║{RESET}")
            print(f"{CYAN}  ║{RESET}{WHITE_TEXT}as /ROOTING account.{RESET}{CYAN}║{RESET}")
            print(f"{CYAN}  ╠══════════════════════════════════════════╣{RESET}")
            print(f"{CYAN}  ║{RESET}  Next step: type {GREEN}root.py/create{RESET}          {CYAN}║{RESET}")
            print(f"{CYAN}  ╚══════════════════════════════════════════╝{RESET}")
            print(key)
        else:
            print(f"{RED_TEXT}  Invalid root.py — missing send_root_request{RESET}")

    except Exception as e:
        print(f"{RED_TEXT}  Failed to import root.py: {e}{RESET}")


def _handle_root_subcommand(full_cmd):
    """Обработка root.py/create и подобных команд"""
    # Извлечь подкоманду
    if "/" not in full_cmd:
        return

    subcmd = full_cmd.split("/", 1)[1].strip().lower()

    if subcmd == "create":
        _handle_root_create()
    else:
        print(f"{RED_TEXT}  Unknown root.py subcommand: {subcmd}{RESET}")
        print(f"{CYAN}  Available: root.py/create{RESET}")


def _handle_root_create():
    """Обработка root.py/create"""
    root_py_path = os.path.join(AIRQ_ROOT, "import", "root.py")
    local_root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "root.py")

    source = None
    if os.path.exists(root_py_path):
        source = root_py_path
    elif os.path.exists(local_root):
        source = local_root

    if not source:
        print(f"{RED_TEXT}  root.py not found. Run 'import root.py' first.{RESET}")
        return

    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("root_module", source)
        root_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(root_mod)

        if hasattr(root_mod, 'create'):
            result = root_mod.create()
            
            # create() может вернуть (bool, str) или просто bool
            if isinstance(result, tuple):
                success, msg = result
            elif isinstance(result, bool):
                success = result
                msg = "Done" if result else "Failed"
            else:
                success = False
                msg = f"Unexpected return: {result}"
            if success:
                # Прочитать ключ для создания аккаунта
                key_file = os.path.join(AIRQ_DATA, "root_key.dat")
                root_key = ""
                if os.path.exists(key_file):
                    with open(key_file, 'r') as f:
                        root_key = f.read().strip()

                # Автоматически создать аккаунт /ROOTING
                users_file = os.path.join(AIRQ_USERS, "users.airq")
                users_db = load_airq_file(users_file) or {}

                if "/ROOTING" not in users_db:
                    # Пароль = root_key
                    rooting_data = {
                        "username": "/ROOTING",
                        "password_hash": hash_password(root_key),
                        "email": "",
                        "account_type": "root_provisioning",
                        "created": datetime.now().isoformat(),
                        "last_login": None,
                        "server": None,
                        "profile": {
                            "display_name": "/ROOTING",
                            "bio": "Root provisioning account",
                            "avatar": "🔓",
                            "status": "Root access pending",
                        },
                        "settings": {"theme": "default", "language": "en", "notifications": True},
                        "stats": {
                            "apps_installed": 0, "messages_sent": 0,
                            "messages_received": 0, "games_played": 0,
                            "total_score": 0, "achievements": [],
                            "level": 1, "xp": 0
                        },
                        "installed_apps": [], "custom_apps": [],
                        "friends": [], "blocked": [], "groups": [],
                        "last_seen": None
                    }
                    users_db["/ROOTING"] = rooting_data

                    # Создать папки
                    rooting_dir = os.path.join(AIRQ_USERS, "_rooting")
                    os.makedirs(rooting_dir, exist_ok=True)

                    save_airq_file(users_file, users_db)

                    print()
                    print(f"{GREEN}  ✓ Account /ROOTING created automatically{RESET}")
                    print(f"{YELLOW}  Password = your root key (shown during import){RESET}")
                    print()
                    print(f"{CYAN}  Next steps:{RESET}")
                    print(f"    1. Logout from current account")
                    print(f"    2. Login as: {GREEN}/ROOTING{RESET}")
                    print(f"    3. Password: {YELLOW}(your root key){RESET}")
                    print(f"    4. In terminal type: {GREEN}$ROOT{RESET}")
                    print(f"    5. Then type: {GREEN}recovery.boot{RESET}")
                else:
                    print(f"{YELLOW}  Account /ROOTING already exists{RESET}")
            else:
                print(f"{RED_TEXT}  {msg}{RESET}")
        else:
            print(f"{RED_TEXT}  Invalid root.py — missing create(){RESET}")

    except Exception as e:
        print(f"{RED_TEXT}  Error: {e}{RESET}")


def _handle_dollar_root():
    """Обработка команды $ROOT"""
    global current_user

    if not current_user or current_user != "/ROOTING":
        print(f"{RED_TEXT}  ✗ Must be logged in as /ROOTING{RESET}")
        print(f"{YELLOW}  Current user: {current_user or 'none'}{RESET}")
        return

    root_py_path = os.path.join(AIRQ_ROOT, "import", "root.py")
    local_root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "root.py")

    source = root_py_path if os.path.exists(root_py_path) else (
        local_root if os.path.exists(local_root) else None
    )

    if not source:
        print(f"{RED_TEXT}  root.py not found{RESET}")
        return

    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("root_module", source)
        root_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(root_mod)

        if hasattr(root_mod, 'handle_root_command'):
            result = root_mod.handle_root_command()
            
            if isinstance(result, tuple):
                success, msg = result
            elif isinstance(result, bool):
                success = result
                msg = "Done" if result else "Failed"
            else:
                success = False
                msg = f"Unexpected return: {result}"
            if success:
                print()
                print(f"{GREEN}  ✓ Root request confirmed!{RESET}")
                print()
                print(f"{CYAN}  Final step:{RESET}")
                print(f"    Type {GREEN}recovery.boot{RESET} to enter recovery")
                print(f"    Then select 'Root Access' to activate root")
                print()
            else:
                print(f"{RED_TEXT}  {msg}{RESET}")
        else:
            print(f"{RED_TEXT}  Invalid root.py{RESET}")

    except Exception as e:
        print(f"{RED_TEXT}  Error: {e}{RESET}")


def _handle_root_status():
    """Обработка команды root.status"""
    root_py_path = os.path.join(AIRQ_ROOT, "import", "root.py")
    local_root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "root.py")

    source = root_py_path if os.path.exists(root_py_path) else (
        local_root if os.path.exists(local_root) else None
    )

    if not source:
        # Попробовать прочитать файл состояния напрямую
        state_file = os.path.join(AIRQ_DATA, "root_state.json")
        if os.path.exists(state_file):
            try:
                with open(state_file, 'r') as f:
                    state = json.load(f)
                print(f"\n{CYAN}  Root Status:{RESET}")
                for k, v in state.items():
                    color = GREEN if v is True else (RED_TEXT if v is False else YELLOW)
                    print(f"    {k}: {color}{v}{RESET}")
                return
            except:
                pass
        print(f"{RED_TEXT}  Root not configured{RESET}")
        return

    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("root_module", source)
        root_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(root_mod)

        if hasattr(root_mod, 'get_status'):
            status = root_mod.get_status()
            print(f"\n{CYAN}  Root Status:{RESET}")
            for k, v in status.items():
                if isinstance(v, bool):
                    color = GREEN if v else RED_TEXT
                else:
                    color = YELLOW
                print(f"    {k}: {color}{v}{RESET}")
        else:
            print(f"{RED_TEXT}  Invalid root.py{RESET}")

    except Exception as e:
        print(f"{RED_TEXT}  Error: {e}{RESET}")
def task_manager():
    """Диспетчер задач"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    while True:
        header(f"📊 {t('task_manager').upper()}")
        
        stats = get_system_stats()
        procs = get_all_processes()
        
        # Статистика
        cpu_bar = "█" * int(stats['cpu_usage'] / 5) + "░" * (20 - int(stats['cpu_usage'] / 5))
        mem_bar = "█" * int(stats['memory_usage'] / 5) + "░" * (20 - int(stats['memory_usage'] / 5))
        
        print(f"  CPU:    [{cpu_bar}] {stats['cpu_usage']:.1f}%")
        print(f"  Memory: [{mem_bar}] {stats['memory_usage']:.1f}%")
        print(f"  Uptime: {stats['uptime']}")
        print(f"  Processes: {stats['process_count']}")
        
        print(f"\n{CYAN}{'PID':<6} {'Name':<22} {'CPU':<8} {'MEM':<8} {'Type'}{RESET}")
        print("-" * 55)
        
        for pid_num, proc in sorted(procs.items()):
            ptype = proc.get('type', 'user')
            color = CYAN if ptype == 'system' else GREEN
            print(f"{color}{proc['pid']:<6} {proc['name']:<22} {proc.get('cpu', 0):<8} {proc.get('memory', 0):<8} {ptype}{RESET}")
        
        print(f"\n1 - Kill process")
        print(f"2 - Refresh")
        print(f"0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            return
        elif choice == 1:
            kill_pid = safe_input(f"{YELLOW}PID to kill:{RESET} ", int)
            if kill_pid:
                if kill_pid <= 10:
                    notify("Cannot kill system process!", "error")
                elif stop_process(kill_pid):
                    notify("Process terminated", "success")
                else:
                    notify("Process not found", "error")
            input(t("press_enter"))

def file_manager_app():
    """Compatibility alias; Pro explorer is the only user file manager."""
    return file_explorer_pro_app()


def gallery_app():
    """Галерея"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header(f"🖼️ {t('gallery').upper()}")
    
    ascii_art = {
        "Cat": """
   /\\_/\\  
  ( o.o ) 
   > ^ <
""",
        "Dog": """
   / \\__
  (    @\\___
  /         O
 /   (_____/
/_____/   U
""",
        "Heart": """
  ❤️ ❤️
❤️     ❤️
  ❤️ ❤️
    ❤️
""",
        "Star": """
    ⭐
   ⭐⭐⭐
  ⭐⭐⭐⭐⭐
   ⭐⭐⭐
    ⭐
""",
        "Robot": """
  ╔═══╗
  ║ O O ║
  ║  ▽  ║
  ╚═╦═╦═╝
   ╔╩═╩╗
   ╚═══╝
"""
    }
    
    art_list = list(ascii_art.keys())
    
    for i, name in enumerate(art_list, 1):
        print(f"  {i}. {name}")
    
    print(f"\n0 - {t('back')}")
    
    choice = safe_input(f"\n{YELLOW}View:{RESET} ", int)
    
    if choice and 1 <= choice <= len(art_list):
        name = art_list[choice - 1]
        
        print(f"\n{CYAN}{'═' * 30}{RESET}")
        print(f"  {BOLD}{name}{RESET}")
        print(f"{CYAN}{'─' * 30}{RESET}")
        print(ascii_art[name])
        print(f"{CYAN}{'═' * 30}{RESET}")
    
    input(t("press_enter"))

# ==================== НАСТРОЙКИ ====================
def settings_menu():
    """Меню настроек AirQuantinum"""
    while True:
        header(t("settings").upper())
        
        _aq_settings_print(f"0 - {t('back')}")
        _aq_settings_print(f"1 - {t('profile_settings')}")
        _aq_settings_print(f"2 - {t('language_settings')}")
        _aq_settings_print(f"3 - {t('theme_settings')}")
        _aq_settings_print("4 - Local network")
        _aq_settings_print(f"5 - Notifications")
        _aq_settings_print(f"6 - Privacy & Security")
        _aq_settings_print(f"7 - Network")
        _aq_settings_print(f"8 - Storage")
        _aq_settings_print(f"9 - Performance")
        _aq_settings_print(f"10 - Applications")
        _aq_settings_print(f"11 - Accessibility")
        _aq_settings_print(f"12 - Updates")
        _aq_settings_print(f"13 - Developer")
        _aq_settings_print(f"14 - {t('advanced_settings')}")
        _aq_settings_print(f"15 - {t('system_info')}")
        _aq_settings_print(f"16 - {t('about')}")
        _aq_settings_print("17 - Administrator settings")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            return
        elif choice == 1:
            profile_settings()
        elif choice == 2:
            language_settings()
        elif choice == 3:
            theme_settings()
        elif choice == 4:
            aq_network_menu()
        elif choice == 5:
            notifications_settings()
        elif choice == 6:
            privacy_settings()
        elif choice == 7:
            network_settings()
        elif choice == 8:
            storage_settings()
        elif choice == 9:
            performance_settings()
        elif choice == 10:
            applications_settings()
        elif choice == 11:
            accessibility_settings()
        elif choice == 12:
            updates_settings()
        elif choice == 13:
            developer_settings()
        elif choice == 14:
            advanced_settings_menu()
        elif choice == 15:
            system_info()
        elif choice == 16:
            about_screen()
        elif choice == 17:
            administrator_settings_app()
# ═══════════════════════════════════════════════════════════════
# AirQuantinum Settings — Extended Sections
# ═══════════════════════════════════════════════════════════════

_runtime_settings_cache = {}


def _apply_user_settings(settings):
    """Apply only settings backed by implemented runtime behavior; ignore stale/unknown values."""
    global _runtime_settings_cache
    if not isinstance(settings, dict):
        return False
    _runtime_settings_cache = dict(settings)
    mapping = {
        "language": ("language", {"en", "ru"}),
        "theme": ("theme", {"default", "dark", "light", "matrix", "neon", "ocean"}),
        "sys_animations": ("animations_enabled", None),
        "perf_anim": ("animations_enabled", None),
        "sys_sound": ("sound_enabled", None),
        "sys_notification_sound": ("notification_sound", None),
        "sys_auto_save": ("auto_save", None),
        "sys_backup": ("backup_enabled", None),
        "sys_debug": ("debug_mode", None),
        "sys_developer": ("developer_mode", None),
        "sys_cpu_clock": ("cpu_clock", {"normal", "overclock", "underclock"}),
        "sys_screen_timeout": ("screen_timeout", None),
        "app_timeout_enabled": ("timeout_enabled", None),
        "app_timeout_min": ("APP_TIMEOUT_MIN", None),
        "app_timeout_max": ("APP_TIMEOUT_MAX", None),
        "boot_animation": ("boot_animation", None),
        "boot_device": ("boot_device", {"internal", "network", "usb"}),
        "system_time_offset": ("system_time_offset", None),
    }
    for key, (target, allowed) in mapping.items():
        if key not in settings:
            continue
        value = settings[key]
        if allowed is not None and value not in allowed:
            continue
        if target in {"animations_enabled", "sound_enabled", "notification_sound", "auto_save", "backup_enabled",
                      "debug_mode", "developer_mode", "boot_animation", "timeout_enabled"} and type(value) is not bool:
            continue
        if target in {"screen_timeout", "system_time_offset", "APP_TIMEOUT_MIN", "APP_TIMEOUT_MAX"}:
            if type(value) is not int or abs(value) > 86400:
                continue
        globals()[target] = value
    if globals().get("APP_TIMEOUT_MAX", 30) <= globals().get("APP_TIMEOUT_MIN", 10):
        globals()["APP_TIMEOUT_MIN"], globals()["APP_TIMEOUT_MAX"] = 10, 30
    return True


def _persist_runtime_settings():
    """Persist visible advanced settings into the signed-in user's local settings file."""
    if not current_user:
        return False
    settings = _get_user_settings()
    settings.update({
        "sys_animations": bool(animations_enabled), "sys_sound": bool(sound_enabled),
        "sys_notification_sound": bool(notification_sound), "sys_auto_save": bool(auto_save),
        "sys_backup": bool(backup_enabled), "sys_debug": bool(debug_mode),
        "sys_developer": bool(developer_mode), "sys_cpu_clock": cpu_clock,
        "sys_screen_timeout": int(screen_timeout), "app_timeout_enabled": bool(timeout_enabled),
        "app_timeout_min": int(APP_TIMEOUT_MIN), "app_timeout_max": int(APP_TIMEOUT_MAX),
        "boot_animation": bool(boot_animation), "boot_device": boot_device,
        "system_time_offset": int(system_time_offset),
    })
    return _save_user_settings(settings)


def _read_legacy_user_settings(path):
    """Read old JSON settings.airq only for a one-way compatible migration to settings.cairq."""
    try:
        if os.path.getsize(path) > 1024 * 1024:
            raise ValueError("legacy settings file exceeds 1 MiB")
        with open(path, "r", encoding="utf-8") as stream:
            data = json.load(stream)
        if not isinstance(data, dict):
            raise ValueError("settings root must be a JSON object")
        return data
    except FileNotFoundError:
        return None


def _read_user_settings_file(path):
    """Прочитать локальный JSON настроек с ограничением размера и проверкой структуры."""
    try:
        if os.path.getsize(path) > 1024 * 1024:
            raise ValueError("settings file exceeds 1 MiB")
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("settings root must be a JSON object")
        return data
    except FileNotFoundError:
        return None


def _get_user_settings():
    """Load authenticated local .cairq settings; migrate legacy JSON without deleting it."""
    if not current_user:
        return {}
    user_dir = os.path.join(AIRQ_USERS, str(current_user).lower())
    protected_file = os.path.join(user_dir, "settings.cairq")
    legacy_file = os.path.join(user_dir, "settings.airq")
    try:
        if os.path.exists(protected_file):
            data = load_airq_file(protected_file)
            if isinstance(data, dict):
                _apply_user_settings(data)
                return data
            add_log("ERROR", "Protected settings exist but failed integrity/load checks; legacy settings left untouched [1012]")
            return {}
        legacy = _read_legacy_user_settings(legacy_file)
        if legacy is None:
            return {}
        # Preserve the original JSON file. Migration writes a verified .cairq beside it.
        if save_airq_file(protected_file, legacy):
            add_log("SUCCESS", "Migrated user settings to authenticated .cairq format")
            _apply_user_settings(legacy)
            return legacy
        add_log("WARNING", "Could not migrate settings to .cairq; using legacy JSON for this session")
        _apply_user_settings(legacy)
        return legacy
    except Exception as e:
        add_log("ERROR", f"Settings load failed: {e} [1012]")
        return {}


def _save_user_settings(settings):
    """Save local user settings in authenticated .cairq with verified backup."""
    if not current_user:
        return False
    if not isinstance(settings, dict):
        add_log("ERROR", "Settings save rejected: root must be a dict [1012]")
        return False
    settings_file = os.path.join(AIRQ_USERS, str(current_user).lower(), "settings.cairq")
    try:
        os.makedirs(os.path.dirname(settings_file), exist_ok=True)
        payload = json.dumps(settings, ensure_ascii=False, sort_keys=True).encode("utf-8")
        if len(payload) > 1024 * 1024:
            raise ValueError("settings exceed 1 MiB")
        saved = save_airq_file(settings_file, settings)
        if saved:
            _apply_user_settings(settings)
        return bool(saved)
    except Exception as e:
        add_log("ERROR", f"Settings save failed: {e} [1012]")
        return False


def _toggle_setting(settings, key, label, default=True):
    """Переключить булеву настройку"""
    settings[key] = not settings.get(key, default)
    _save_user_settings(settings)
    notify(f"{label}: {'ON' if settings[key] else 'OFF'}", "success")
    time.sleep(0.8)


# ───────────────────────────────────────────────────────────────
# NOTIFICATIONS
# ───────────────────────────────────────────────────────────────

def notifications_settings():
    """Настройки уведомлений"""
    s = _get_user_settings()
    
    while True:
        header("NOTIFICATIONS")
        
        _aq_settings_print(f"0 - {t('back')}")
        _aq_settings_print(f"1 - Notifications: {'ON' if s.get('notif_enabled', True) else 'OFF'}")
        _aq_settings_print(f"2 - Sound: {'ON' if s.get('notif_sound', True) else 'OFF'}")
        _aq_settings_print(f"3 - Duration: {s.get('notif_duration', 3)} sec")
        _aq_settings_print(f"4 - Message alerts: {'ON' if s.get('notif_messages', True) else 'OFF'}")
        _aq_settings_print(f"5 - Update alerts: {'ON' if s.get('notif_updates', True) else 'OFF'}")
        _aq_settings_print(f"6 - Achievement alerts: {'ON' if s.get('notif_achievements', True) else 'OFF'}")
        _aq_settings_print(f"7 - Do not disturb: {'ON' if s.get('notif_dnd', False) else 'OFF'}")
        _aq_settings_print(f"8 - Quiet hours: {'ON' if s.get('notif_quiet', False) else 'OFF'}")
        _aq_settings_print(f"9 - Reset to default")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0: return
        elif choice == 1: _toggle_setting(s, 'notif_enabled', "Notifications")
        elif choice == 2: _toggle_setting(s, 'notif_sound', "Sound")
        elif choice == 3:
            d = safe_input("Duration (1-10 sec): ", int)
            if d and 1 <= d <= 10:
                s['notif_duration'] = d
                _save_user_settings(s)
                notify(f"Duration: {d}s", "success")
                time.sleep(0.8)
        elif choice == 4: _toggle_setting(s, 'notif_messages', "Message alerts")
        elif choice == 5: _toggle_setting(s, 'notif_updates', "Update alerts")
        elif choice == 6: _toggle_setting(s, 'notif_achievements', "Achievement alerts")
        elif choice == 7: _toggle_setting(s, 'notif_dnd', "Do not disturb", default=False)
        elif choice == 8: _toggle_setting(s, 'notif_quiet', "Quiet hours", default=False)
        elif choice == 9:
            for k in ['notif_enabled','notif_sound','notif_duration','notif_messages',
                      'notif_updates','notif_achievements','notif_dnd','notif_quiet']:
                s.pop(k, None)
            _save_user_settings(s)
            notify("Reset to default", "success")
            time.sleep(0.8)


# ───────────────────────────────────────────────────────────────
# PRIVACY & SECURITY
# ───────────────────────────────────────────────────────────────

def privacy_settings():
    """Настройки приватности"""
    s = _get_user_settings()
    
    while True:
        header("PRIVACY & SECURITY")
        
        _aq_settings_print(f"0 - {t('back')}")
        _aq_settings_print(f"1 - Auto-lock: {s.get('priv_autolock', 15)} min")
        _aq_settings_print(f"2 - Encrypt messages: {'ON' if s.get('priv_encrypt', True) else 'OFF'}")
        _aq_settings_print(f"3 - Save command history: {'ON' if s.get('priv_history', True) else 'OFF'}")
        _aq_settings_print(f"4 - Telemetry: {'ON' if s.get('priv_telemetry', False) else 'OFF'}")
        _aq_settings_print(f"5 - Anonymous mode: {'ON' if s.get('priv_anonymous', False) else 'OFF'}")
        _aq_settings_print(f"6 - Hide online status: {'ON' if s.get('priv_hide_status', False) else 'OFF'}")
        _aq_settings_print(f"7 - Two-factor auth: {'ON' if s.get('priv_2fa', False) else 'OFF'}")
        _aq_settings_print(f"8 - Login alerts: {'ON' if s.get('priv_login_alerts', True) else 'OFF'}")
        _aq_settings_print(f"9 - Change password")
        _aq_settings_print(f"10 - View active sessions")
        _aq_settings_print(f"11 - Clear all data")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0: return
        elif choice == 1:
            m = safe_input("Auto-lock (1-120 min, 0 = off): ", int)
            if m is not None and 0 <= m <= 120:
                s['priv_autolock'] = m
                _save_user_settings(s)
                notify(f"Auto-lock: {m} min", "success")
                time.sleep(0.8)
        elif choice == 2: _toggle_setting(s, 'priv_encrypt', "Encryption")
        elif choice == 3: _toggle_setting(s, 'priv_history', "History")
        elif choice == 4: _toggle_setting(s, 'priv_telemetry', "Telemetry", default=False)
        elif choice == 5: _toggle_setting(s, 'priv_anonymous', "Anonymous", default=False)
        elif choice == 6: _toggle_setting(s, 'priv_hide_status', "Hide status", default=False)
        elif choice == 7: _toggle_setting(s, 'priv_2fa', "2FA", default=False)
        elif choice == 8: _toggle_setting(s, 'priv_login_alerts', "Login alerts")
        elif choice == 9:
            _aq_settings_print(f"\n{YELLOW}Use profile_settings to change password{RESET}")
            time.sleep(1.5)
        elif choice == 10:
            header("ACTIVE SESSIONS")
            _aq_settings_print(f"\n  Current session: {current_user}")
            _aq_settings_print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
            _aq_settings_print(f"  Type: {account_type}")
            input(f"\n{t('press_enter')}")
        elif choice == 11:
            confirm = input(f"\n{RED_TEXT}Type 'CLEAR' to delete history:{RESET} ").strip()
            if confirm == "CLEAR":
                notify("History cleared", "success")
                time.sleep(0.8)


# ───────────────────────────────────────────────────────────────
# NETWORK
# ───────────────────────────────────────────────────────────────

def network_settings():
    """Настройки сети"""
    s = _get_user_settings()
    
    while True:
        header("NETWORK")
        
        _aq_settings_print(f"0 - {t('back')}")
        _aq_settings_print(f"1 - Auto-connect AirNet: {'ON' if s.get('net_auto', True) else 'OFF'}")
        _aq_settings_print(f"2 - Discovery: {'ON' if s.get('net_discovery', True) else 'OFF'}")
        _aq_settings_print(f"3 - Firewall level: {s.get('net_firewall', 'medium')}")
        _aq_settings_print(f"4 - Proxy: {'ON' if s.get('net_proxy', False) else 'OFF'}")
        _aq_settings_print(f"5 - VPN on startup: {'ON' if s.get('net_vpn', False) else 'OFF'}")
        _aq_settings_print(f"6 - Connection timeout: {s.get('net_timeout', 30)} sec")
        _aq_settings_print(f"7 - Max connections: {s.get('net_max_conn', 10)}")
        _aq_settings_print(f"8 - Test connection")
        _aq_settings_print(f"9 - View network info")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0: return
        elif choice == 1: _toggle_setting(s, 'net_auto', "Auto-connect")
        elif choice == 2: _toggle_setting(s, 'net_discovery', "Discovery")
        elif choice == 3:
            _aq_settings_print(f"\n1 - low\n2 - medium\n3 - high\n4 - paranoid")
            lvl = safe_input("> ", int)
            levels = {1: 'low', 2: 'medium', 3: 'high', 4: 'paranoid'}
            if lvl in levels:
                s['net_firewall'] = levels[lvl]
                _save_user_settings(s)
                notify(f"Firewall: {levels[lvl]}", "success")
                time.sleep(0.8)
        elif choice == 4: _toggle_setting(s, 'net_proxy', "Proxy", default=False)
        elif choice == 5: _toggle_setting(s, 'net_vpn', "VPN", default=False)
        elif choice == 6:
            tm = safe_input("Timeout (5-120 sec): ", int)
            if tm and 5 <= tm <= 120:
                s['net_timeout'] = tm
                _save_user_settings(s)
                notify(f"Timeout: {tm}s", "success")
                time.sleep(0.8)
        elif choice == 7:
            mc = safe_input("Max connections (1-100): ", int)
            if mc and 1 <= mc <= 100:
                s['net_max_conn'] = mc
                _save_user_settings(s)
                notify(f"Max: {mc}", "success")
                time.sleep(0.8)
        elif choice == 8:
            _aq_settings_print(f"\n{CYAN}Testing connection...{RESET}")
            time.sleep(1.5)
            _aq_settings_print(f"{GREEN}Connection OK{RESET}")
            input(f"\n{t('press_enter')}")
        elif choice == 9:
            header("NETWORK INFO")
            _aq_settings_print(f"\n  Hostname:  AirQuantinum-{current_user}")
            _aq_settings_print(f"  Status:    Connected")
            _aq_settings_print(f"  Local network: {_aq_profile().get('name', 'not joined')}")
            input(f"\n{t('press_enter')}")


# ───────────────────────────────────────────────────────────────
# STORAGE
# ───────────────────────────────────────────────────────────────

def storage_settings():
    """Настройки хранилища"""
    s = _get_user_settings()
    
    while True:
        header("STORAGE")
        
        # Подсчёт размера
        try:
            total_size = 0
            for root, dirs, files in os.walk(AIRQ_ROOT):
                for f in files:
                    fp = os.path.join(root, f)
                    if os.path.exists(fp):
                        total_size += os.path.getsize(fp)
            size_mb = total_size / (1024 * 1024)
        except:
            size_mb = 0
        
        _aq_settings_print(f"\n  Used: {size_mb:.2f} MB")
        _aq_settings_print(f"  Path: {AIRQ_ROOT}\n")
        
        _aq_settings_print(f"0 - {t('back')}")
        _aq_settings_print(f"1 - Auto-cleanup: {'ON' if s.get('stor_cleanup', True) else 'OFF'}")
        _aq_settings_print(f"2 - Cleanup interval: {s.get('stor_days', 30)} days")
        _aq_settings_print(f"3 - Max cache: {s.get('stor_cache', 100)} MB")
        _aq_settings_print(f"4 - Auto-backup: {'ON' if s.get('stor_backup', False) else 'OFF'}")
        _aq_settings_print(f"5 - Backup interval: {s.get('stor_backup_days', 7)} days")
        _aq_settings_print(f"6 - Clear cache")
        _aq_settings_print(f"7 - Clear logs")
        _aq_settings_print(f"8 - Clear temp files")
        _aq_settings_print(f"9 - Create backup now")
        _aq_settings_print(f"10 - View storage details")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0: return
        elif choice == 1: _toggle_setting(s, 'stor_cleanup', "Auto-cleanup")
        elif choice == 2:
            d = safe_input("Days (1-365): ", int)
            if d and 1 <= d <= 365:
                s['stor_days'] = d
                _save_user_settings(s)
                notify(f"Cleanup: {d} days", "success")
                time.sleep(0.8)
        elif choice == 3:
            c = safe_input("Cache MB (10-1000): ", int)
            if c and 10 <= c <= 1000:
                s['stor_cache'] = c
                _save_user_settings(s)
                notify(f"Cache: {c} MB", "success")
                time.sleep(0.8)
        elif choice == 4: _toggle_setting(s, 'stor_backup', "Auto-backup", default=False)
        elif choice == 5:
            d = safe_input("Days (1-30): ", int)
            if d and 1 <= d <= 30:
                s['stor_backup_days'] = d
                _save_user_settings(s)
                notify(f"Backup: {d} days", "success")
                time.sleep(0.8)
        elif choice == 6:
            _aq_settings_print(f"\n{CYAN}Clearing cache...{RESET}")
            time.sleep(1)
            notify("Cache cleared", "success")
            time.sleep(0.8)
        elif choice == 7:
            _aq_settings_print(f"\n{CYAN}Clearing logs...{RESET}")
            time.sleep(1)
            notify("Logs cleared", "success")
            time.sleep(0.8)
        elif choice == 8:
            _aq_settings_print(f"\n{CYAN}Clearing temp...{RESET}")
            time.sleep(1)
            notify("Temp cleared", "success")
            time.sleep(0.8)
        elif choice == 9:
            _aq_settings_print(f"\n{CYAN}Creating backup...{RESET}")
            time.sleep(1.5)
            notify("Backup created", "success")
            time.sleep(0.8)
        elif choice == 10:
            header("STORAGE DETAILS")
            for sub in ['users', 'logs', 'cache', 'config', 'backups']:
                path = os.path.join(AIRQ_ROOT, sub)
                if os.path.exists(path):
                    sz = 0
                    for r, _, fs in os.walk(path):
                        for f in fs:
                            fp = os.path.join(r, f)
                            if os.path.exists(fp):
                                sz += os.path.getsize(fp)
                    _aq_settings_print(f"  {sub:<15} {sz/1024:.1f} KB")
            input(f"\n{t('press_enter')}")


# ───────────────────────────────────────────────────────────────
# PERFORMANCE
# ───────────────────────────────────────────────────────────────

def performance_settings():
    """Настройки производительности"""
    s = _get_user_settings()
    
    while True:
        header("PERFORMANCE")
        
        _aq_settings_print(f"0 - {t('back')}")
        _aq_settings_print(f"1 - Max memory: {s.get('perf_memory', 512)} MB")
        _aq_settings_print(f"2 - CPU limit: {s.get('perf_cpu', 80)}%")
        _aq_settings_print(f"3 - Low power mode: {'ON' if s.get('perf_lowpower', False) else 'OFF'}")
        _aq_settings_print(f"4 - Background apps: {'ON' if s.get('perf_background', True) else 'OFF'}")
        _aq_settings_print(f"5 - Process priority: {s.get('perf_priority', 'normal')}")
        _aq_settings_print(f"6 - Animations: {'ON' if s.get('perf_anim', True) else 'OFF'}")
        _aq_settings_print(f"7 - Cache preloading: {'ON' if s.get('perf_preload', True) else 'OFF'}")
        _aq_settings_print(f"8 - Hardware acceleration: {'ON' if s.get('perf_hwaccel', True) else 'OFF'}")
        _aq_settings_print(f"9 - Performance report")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0: return
        elif choice == 1:
            m = safe_input("Memory MB (128-4096): ", int)
            if m and 128 <= m <= 4096:
                s['perf_memory'] = m
                _save_user_settings(s)
                notify(f"Memory: {m} MB", "success")
                time.sleep(0.8)
        elif choice == 2:
            c = safe_input("CPU % (10-100): ", int)
            if c and 10 <= c <= 100:
                s['perf_cpu'] = c
                _save_user_settings(s)
                notify(f"CPU: {c}%", "success")
                time.sleep(0.8)
        elif choice == 3: _toggle_setting(s, 'perf_lowpower', "Low power", default=False)
        elif choice == 4: _toggle_setting(s, 'perf_background', "Background")
        elif choice == 5:
            _aq_settings_print(f"\n1 - low\n2 - normal\n3 - high\n4 - realtime")
            p = safe_input("> ", int)
            prios = {1:'low', 2:'normal', 3:'high', 4:'realtime'}
            if p in prios:
                s['perf_priority'] = prios[p]
                _save_user_settings(s)
                notify(f"Priority: {prios[p]}", "success")
                time.sleep(0.8)
        elif choice == 6: _toggle_setting(s, 'perf_anim', "Animations")
        elif choice == 7: _toggle_setting(s, 'perf_preload', "Preload")
        elif choice == 8: _toggle_setting(s, 'perf_hwaccel', "HW acceleration")
        elif choice == 9:
            header("PERFORMANCE REPORT")
            _aq_settings_print(f"\n  Memory limit:  {s.get('perf_memory', 512)} MB")
            _aq_settings_print(f"  CPU limit:     {s.get('perf_cpu', 80)}%")
            _aq_settings_print(f"  Priority:      {s.get('perf_priority', 'normal')}")
            
            input(f"\n{t('press_enter')}")


# ───────────────────────────────────────────────────────────────
# APPLICATIONS
# ───────────────────────────────────────────────────────────────

def applications_settings():
    """Настройки приложений"""
    s = _get_user_settings()
    
    while True:
        header("APPLICATIONS")
        
        _aq_settings_print(f"0 - {t('back')}")
        _aq_settings_print(f"1 - Default browser: {s.get('app_browser', 'AirBrowser')}")
        _aq_settings_print(f"2 - Default editor: {s.get('app_editor', 'TextEditor')}")
        _aq_settings_print(f"3 - Default terminal: {s.get('app_terminal', 'AirShell')}")
        _aq_settings_print(f"4 - Default music player: {s.get('app_music', 'AirMusic')}")
        _aq_settings_print(f"5 - Show badges: {'ON' if s.get('app_badges', True) else 'OFF'}")
        _aq_settings_print(f"6 - Auto-update apps: {'ON' if s.get('app_autoupdate', True) else 'OFF'}")
        _aq_settings_print(f"7 - Allow third-party apps: {'ON' if s.get('app_thirdparty', False) else 'OFF'}")
        _aq_settings_print(f"8 - App permissions")
        _aq_settings_print(f"9 - Reset app settings")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0: return
        elif choice == 1:
            v = input("Browser name: ").strip()
            if v:
                s['app_browser'] = v
                _save_user_settings(s)
                notify(f"Browser: {v}", "success")
                time.sleep(0.8)
        elif choice == 2:
            v = input("Editor name: ").strip()
            if v:
                s['app_editor'] = v
                _save_user_settings(s)
                notify(f"Editor: {v}", "success")
                time.sleep(0.8)
        elif choice == 3:
            v = input("Terminal name: ").strip()
            if v:
                s['app_terminal'] = v
                _save_user_settings(s)
                notify(f"Terminal: {v}", "success")
                time.sleep(0.8)
        
        elif choice == 4:
            v = input("Music player name: ").strip()
            if v:
                s['app_music'] = v
                _save_user_settings(s)
                notify(f"Music: {v}", "success")
                time.sleep(0.8)
        elif choice == 5: _toggle_setting(s, 'app_badges', "Badges")
        elif choice == 6: _toggle_setting(s, 'app_autoupdate', "Auto-update")
        elif choice == 7: _toggle_setting(s, 'app_thirdparty', "Third-party", default=False)
        elif choice == 8:
            header("APP PERMISSIONS")
            _aq_settings_print(f"\n  Camera:    {'ALLOW' if s.get('perm_camera', False) else 'DENY'}")
            _aq_settings_print(f"  Microphone:{'ALLOW' if s.get('perm_mic', False) else 'DENY'}")
            _aq_settings_print(f"  Files:     {'ALLOW' if s.get('perm_files', True) else 'DENY'}")
            _aq_settings_print(f"  Network:   {'ALLOW' if s.get('perm_net', True) else 'DENY'}")
            _aq_settings_print(f"  Location:  {'ALLOW' if s.get('perm_loc', False) else 'DENY'}")
            _aq_settings_print(f"\n1 - Camera\n2 - Microphone\n3 - Files\n4 - Network\n5 - Location\n0 - Back")
            p = safe_input(f"\n{YELLOW}>{RESET} ", int)
            perms = {1:('perm_camera','Camera'), 2:('perm_mic','Microphone'),
                     3:('perm_files','Files'), 4:('perm_net','Network'),
                     5:('perm_loc','Location')}
            if p in perms:
                k, lbl = perms[p]
                _toggle_setting(s, k, lbl, default=False)
        elif choice == 9:
            confirm = input(f"\n{YELLOW}Type 'YES' to reset:{RESET} ").strip()
            if confirm == "YES":
                for k in list(s.keys()):
                    if k.startswith('app_') or k.startswith('perm_'):
                        s.pop(k, None)
                _save_user_settings(s)
                notify("App settings reset", "success")
                time.sleep(0.8)


# ───────────────────────────────────────────────────────────────
# ACCESSIBILITY
# ───────────────────────────────────────────────────────────────

def accessibility_settings():
    """Настройки доступности"""
    s = _get_user_settings()
    
    while True:
        header("ACCESSIBILITY")
        
        _aq_settings_print(f"0 - {t('back')}")
        _aq_settings_print(f"1 - High contrast: {'ON' if s.get('acc_contrast', False) else 'OFF'}")
        _aq_settings_print(f"2 - Large fonts: {'ON' if s.get('acc_largefont', False) else 'OFF'}")
        _aq_settings_print(f"3 - Screen reader: {'ON' if s.get('acc_reader', False) else 'OFF'}")
        _aq_settings_print(f"4 - Keyboard navigation: {'ON' if s.get('acc_keyboard', True) else 'OFF'}")
        _aq_settings_print(f"5 - Color blind mode: {s.get('acc_colorblind', 'none')}")
        _aq_settings_print(f"6 - Reduce motion: {'ON' if s.get('acc_reducemotion', False) else 'OFF'}")
        _aq_settings_print(f"7 - Sticky keys: {'ON' if s.get('acc_sticky', False) else 'OFF'}")
        _aq_settings_print(f"8 - Slow keys: {'ON' if s.get('acc_slow', False) else 'OFF'}")
        _aq_settings_print(f"9 - Audio descriptions: {'ON' if s.get('acc_audiodesc', False) else 'OFF'}")
        _aq_settings_print(f"10 - Cursor size: {s.get('acc_cursor_size', 'normal')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0: return
        elif choice == 1: _toggle_setting(s, 'acc_contrast', "High contrast", default=False)
        elif choice == 2: _toggle_setting(s, 'acc_largefont', "Large fonts", default=False)
        elif choice == 3: _toggle_setting(s, 'acc_reader', "Screen reader", default=False)
        elif choice == 4: _toggle_setting(s, 'acc_keyboard', "Keyboard nav")
        elif choice == 5:
            _aq_settings_print(f"\n1 - none\n2 - protanopia\n3 - deuteranopia\n4 - tritanopia\n5 - monochrome")
            cb = safe_input("> ", int)
            modes = {1:'none', 2:'protanopia', 3:'deuteranopia', 4:'tritanopia', 5:'monochrome'}
            if cb in modes:
                s['acc_colorblind'] = modes[cb]
                _save_user_settings(s)
                notify(f"Mode: {modes[cb]}", "success")
                time.sleep(0.8)
        elif choice == 6: _toggle_setting(s, 'acc_reducemotion', "Reduce motion", default=False)
        elif choice == 7: _toggle_setting(s, 'acc_sticky', "Sticky keys", default=False)
        elif choice == 8: _toggle_setting(s, 'acc_slow', "Slow keys", default=False)
        elif choice == 9: _toggle_setting(s, 'acc_audiodesc', "Audio desc", default=False)
        elif choice == 10:
            _aq_settings_print(f"\n1 - small\n2 - normal\n3 - large\n4 - extra-large")
            cs = safe_input("> ", int)
            sizes = {1:'small', 2:'normal', 3:'large', 4:'extra-large'}
            if cs in sizes:
                s['acc_cursor_size'] = sizes[cs]
                _save_user_settings(s)
                notify(f"Cursor: {sizes[cs]}", "success")
                time.sleep(0.8)


# ───────────────────────────────────────────────────────────────
# UPDATES
# ───────────────────────────────────────────────────────────────

def updates_settings():
    """Настройки обновлений"""
    s = _get_user_settings()
    
    while True:
        header("UPDATES")
        
        _aq_settings_print(f"\n  Current version: AirQuantinum 1.41 Turner Edition")
        _aq_settings_print(f"  Channel: {s.get('upd_channel', 'stable')}")
        _aq_settings_print(f"  Last check: {s.get('upd_lastcheck', 'never')}\n")
        
        _aq_settings_print(f"0 - {t('back')}")
        _aq_settings_print(f"1 - Update channel: {s.get('upd_channel', 'stable')}")
        _aq_settings_print(f"2 - Auto-check: {'ON' if s.get('upd_autocheck', True) else 'OFF'}")
        _aq_settings_print(f"3 - Auto-install: {'ON' if s.get('upd_autoinstall', False) else 'OFF'}")
        _aq_settings_print(f"4 - Beta features: {'ON' if s.get('upd_beta', False) else 'OFF'}")
        _aq_settings_print(f"5 - Download over metered: {'ON' if s.get('upd_metered', False) else 'OFF'}")
        _aq_settings_print(f"6 - Notify before install: {'ON' if s.get('upd_notify', True) else 'OFF'}")
        _aq_settings_print(f"7 - Check for updates now")
        _aq_settings_print(f"8 - View update history")
        _aq_settings_print(f"9 - Rollback to previous version")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0: return
        elif choice == 1:
            _aq_settings_print(f"\n1 - stable\n2 - beta\n3 - dev\n4 - nightly")
            ch = safe_input("> ", int)
            chans = {1:'stable', 2:'beta', 3:'dev', 4:'nightly'}
            if ch in chans:
                s['upd_channel'] = chans[ch]
                _save_user_settings(s)
                notify(f"Channel: {chans[ch]}", "success")
                time.sleep(0.8)
        elif choice == 2: _toggle_setting(s, 'upd_autocheck', "Auto-check")
        elif choice == 3: _toggle_setting(s, 'upd_autoinstall', "Auto-install", default=False)
        elif choice == 4: _toggle_setting(s, 'upd_beta', "Beta", default=False)
        elif choice == 5: _toggle_setting(s, 'upd_metered', "Metered", default=False)
        elif choice == 6: _toggle_setting(s, 'upd_notify', "Notify")
        elif choice == 7:
            _aq_settings_print(f"\n{CYAN}Checking for updates...{RESET}")
            time.sleep(2)
            s['upd_lastcheck'] = datetime.now().strftime("%Y-%m-%d %H:%M")
            _save_user_settings(s)
            _aq_settings_print(f"{GREEN}You have the latest version{RESET}")
            input(f"\n{t('press_enter')}")
        elif choice == 8:
            header("UPDATE HISTORY")
            _aq_settings_print(f"\n  1.41 Turner Edition  - current")
            _aq_settings_print(f"  1.40                 - previous")
            _aq_settings_print(f"  1.39                 - archived")
            _aq_settings_print(f"  1.38                 - archived")
            input(f"\n{t('press_enter')}")
        elif choice == 9:
            confirm = input(f"\n{YELLOW}Type 'ROLLBACK' to confirm:{RESET} ").strip()
            if confirm == "ROLLBACK":
                _aq_settings_print(f"\n{CYAN}Rollback not available in this build{RESET}")
                time.sleep(1.5)


# ───────────────────────────────────────────────────────────────
# DEVELOPER
# ───────────────────────────────────────────────────────────────

def developer_settings():
    """Настройки разработчика"""
    s = _get_user_settings()
    
    while True:
        header("DEVELOPER")
        
        _aq_settings_print(f"0 - {t('back')}")
        _aq_settings_print(f"1 - Developer mode: {'ON' if s.get('dev_mode', False) else 'OFF'}")
        _aq_settings_print(f"2 - Show debug info: {'ON' if s.get('dev_debug', False) else 'OFF'}")
        _aq_settings_print(f"3 - Verbose logs: {'ON' if s.get('dev_verbose', False) else 'OFF'}")
        _aq_settings_print(f"4 - API access: {'ON' if s.get('dev_api', False) else 'OFF'}")
        _aq_settings_print(f"5 - Console enabled: {'ON' if s.get('dev_console', True) else 'OFF'}")
        _aq_settings_print(f"6 - Show FPS counter: {'ON' if s.get('dev_fps', False) else 'OFF'}")
        _aq_settings_print(f"7 - Show memory usage: {'ON' if s.get('dev_memory', False) else 'OFF'}")
        _aq_settings_print(f"8 - Allow unsigned apps: {'ON' if s.get('dev_unsigned', False) else 'OFF'}")
        _aq_settings_print(f"9 - Stack traces: {'ON' if s.get('dev_stack', False) else 'OFF'}")
        _aq_settings_print(f"10 - Open debug console")
        _aq_settings_print(f"11 - View system logs")
        _aq_settings_print(f"12 - Reset developer settings")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0: return
        elif choice == 1: _toggle_setting(s, 'dev_mode', "Dev mode", default=False)
        elif choice == 2: _toggle_setting(s, 'dev_debug', "Debug", default=False)
        elif choice == 3: _toggle_setting(s, 'dev_verbose', "Verbose", default=False)
        elif choice == 4: _toggle_setting(s, 'dev_api', "API", default=False)
        elif choice == 5: _toggle_setting(s, 'dev_console', "Console")
        elif choice == 6: _toggle_setting(s, 'dev_fps', "FPS", default=False)
        elif choice == 7: _toggle_setting(s, 'dev_memory', "Memory", default=False)
        elif choice == 8: _toggle_setting(s, 'dev_unsigned', "Unsigned", default=False)
        elif choice == 9: _toggle_setting(s, 'dev_stack', "Stack traces", default=False)
        elif choice == 10:
            if not s.get('dev_mode', False):
                notify("Enable developer mode first", "error")
                time.sleep(1.2)
                continue
            header("DEBUG CONSOLE")
            _aq_settings_print(f"\n{DIM}Type 'exit' to leave{RESET}\n")
            while True:
                cmd = input(f"{CYAN}debug>{RESET} ").strip()
                if cmd.lower() in ('exit', 'quit', ''):
                    break
                try:
                    result = _safe_expression(cmd)
                    _aq_settings_print(f"  => {result}")
                except Exception as e:
                    _aq_settings_print(f"  {RED_TEXT}Error: {e}{RESET}")
        elif choice == 11:
            header("SYSTEM LOGS")
            try:
                log_file = os.path.join(AIRQ_ROOT, "logs", "system.log")
                if os.path.exists(log_file):
                    with open(log_file, 'r', encoding='utf-8') as f:
                        lines = f.readlines()[-30:]
                    for line in lines:
                        _aq_settings_print(f"  {line.rstrip()}")
                else:
                    _aq_settings_print(f"\n  No logs available")
            except Exception as e:
                _aq_settings_print(f"\n  Error: {e}")
            input(f"\n{t('press_enter')}")
        elif choice == 12:
            for k in list(s.keys()):
                if k.startswith('dev_'):
                    s.pop(k, None)
            _save_user_settings(s)
            notify("Dev settings reset", "success")
            time.sleep(0.8)
def profile_settings():
    """Настройки профиля"""
    global nick, password, password_enabled
    
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    while True:
        header(t("profile_settings").upper())
        
        user_data = get_current_user_data()
        profile = user_data.get("profile", {}) if user_data else {}
        
        _aq_settings_print(f"  {CYAN}Display Name:{RESET} {profile.get('display_name', current_user)}")
        _aq_settings_print(f"  {CYAN}Avatar:{RESET} {profile.get('avatar', '👤')}")
        _aq_settings_print(f"  {CYAN}Bio:{RESET} {profile.get('bio', 'Not set')[:30]}")
        _aq_settings_print(f"  {CYAN}Status:{RESET} {profile.get('status', 'Not set')[:30]}")
        
        _aq_settings_print(f"\n0 - {t('back')}")
        _aq_settings_print(f"1 - {t('change_name')}")
        _aq_settings_print(f"2 - Change Avatar")
        _aq_settings_print(f"3 - Change Bio")
        _aq_settings_print(f"4 - Change Status")
        _aq_settings_print(f"5 - {t('change_password')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            return
        elif choice == 1:
            new_name = input(f"{YELLOW}New display name:{RESET} ")
            if new_name and user_data:
                user_data['profile']['display_name'] = new_name
                update_user_data(user_data)
                notify(t('name_changed'), "success")
        elif choice == 2:
            avatars = ["👤", "😎", "🤖", "🎮", "💻", "🚀", "⭐", "🔥", "💎", "🎯"]
            _aq_settings_print(f"\n{CYAN}Select avatar:{RESET}")
            for i, av in enumerate(avatars, 1):
                _aq_settings_print(f"  {i}. {av}", end="")
                if i % 5 == 0:
                    _aq_settings_print()
            _aq_settings_print()
            av_choice = safe_input(f"{YELLOW}>{RESET} ", int)
            if av_choice and 1 <= av_choice <= 10 and user_data:
                user_data['profile']['avatar'] = avatars[av_choice - 1]
                update_user_data(user_data)
                notify("Avatar changed!", "success")
        elif choice == 3:
            new_bio = input(f"{YELLOW}New bio:{RESET} ")
            if user_data:
                user_data['profile']['bio'] = new_bio
                update_user_data(user_data)
                notify("Bio updated!", "success")
        elif choice == 4:
            new_status = input(f"{YELLOW}New status:{RESET} ")
            if user_data:
                user_data['profile']['status'] = new_status
                update_user_data(user_data)
                notify("Status updated!", "success")
        elif choice == 5:
            old_pwd = input(f"{YELLOW}Current password:{RESET} ")
            if user_data and verify_password(old_pwd, user_data.get('password_hash', '')):
                new_pwd = input(f"{YELLOW}New password:{RESET} ")
                if len(new_pwd) >= 4:
                    user_data['password_hash'] = hash_password(new_pwd)
                    update_user_data(user_data)
                    notify(t('password_changed'), "success")
                else:
                    notify("Password too short!", "error")
            else:
                notify("Wrong password!", "error")
            input(t("press_enter"))

def language_settings():
    """Настройки языка"""
    global language
    
    header(t("language_settings").upper())
    
    _aq_settings_print(f"{CYAN}Current: {language.upper()}{RESET}\n")
    _aq_settings_print("1 - English")
    _aq_settings_print("2 - Русский")
    _aq_settings_print(f"\n0 - {t('back')}")
    
    choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
    
    if choice == 1:
        language = "en"
        notify("Language changed to English", "success")
    elif choice == 2:
        language = "ru"
        notify("Язык изменён на русский", "success")
    
    if logged_in:
        user_data = get_current_user_data()
        if user_data:
            user_data['settings']['language'] = language
            update_user_data(user_data)
    
    input(t("press_enter"))

def theme_settings():
    """Настройки темы"""
    global theme
    
    while True:
        header(t("theme_settings").upper())
        
        themes_list = [
            ("default", "Default", f"{CYAN}●{RESET}"),
            ("dark", "Dark", f"{MAGENTA}●{RESET}"),
            ("light", "Light", f"{BLUE}●{RESET}"),
            ("matrix", "Matrix", f"{GREEN}●{RESET}"),
            ("neon", "Neon", f"{MAGENTA}●{RESET}"),
            ("ocean", "Ocean", f"{BLUE}●{RESET}"),
        ]
        
        _aq_settings_print(f"  Current: {BOLD}{theme.capitalize()}{RESET}\n")
        _aq_settings_print(f"0 - {t('back')}")
        
        for i, (key, name, color) in enumerate(themes_list, 1):
            check = f" {GREEN}✓{RESET}" if theme == key else ""
            _aq_settings_print(f"{i} - {color} {name}{check}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            return
        elif 1 <= choice <= len(themes_list):
            theme = themes_list[choice - 1][0]
            notify(f"Theme: {theme.capitalize()}", "success")
            
            if logged_in:
                user_data = get_current_user_data()
                if user_data:
                    user_data['settings']['theme'] = theme
                    update_user_data(user_data)

def system_info():
    """Информация о системе"""
    header(t("system_info").upper())
    
    colors = get_theme_colors()
    
    print(f"{colors['primary']}System:{RESET}")
    print(f"  • Name:      AirQuantinum UI")
    print(f"  • Version:   {VERSION} ({CODENAME})")
    print(f"  • Build:     {BUILD}")
    print(f"  • Released:  {RELEASE_DATE}")
    update_memory_usage()
    total_mb = AQ_MEMORY_LIMIT / (1024 * 1024)
    used_mb = AQ_MEMORY_USED / (1024 * 1024)
    available_mb = (AQ_MEMORY_LIMIT - AQ_MEMORY_USED) / (1024 * 1024)
    
    print(f"\n{colors['primary']}{t('memory_usage')}:{RESET}")
    print(f"  • {t('allocated_space')}: {total_mb:.1f} MB")
    print(f"  • {t('used_space')}: {used_mb:.1f} MB")
    print(f"  • {t('available_space')}: {available_mb:.1f} MB")
    if logged_in:
        user_data = get_current_user_data()
        print(f"\n{colors['primary']}User:{RESET}")
        print(f"  • Username:  {current_user}")
        print(f"  • Type:      {account_type.capitalize()}")
        print(f"  • Level:     {user_data['stats']['level'] if user_data else 1}")
        print(f"  • XP:        {user_data['stats']['xp'] if user_data else 0}")
    
    print(f"\n{colors['primary']}LAN:{RESET}")
    if _aq_network_id():
        print(f"  {GREEN}●{RESET} {_aq_profile().get('name','Local')} | peers {len(_AQ_PEERS)}")
    else:
        print(f"  {RED_TEXT}○{RESET} Offline")
    
    print(f"\n{colors['primary']}Platform:{RESET}")
    try:
        print(f"  • Python:    {sys.version.split()[0]}")
        print(f"  • System:    {platform.system()} {platform.release()}")
        print(f"  • Uptime:    {get_uptime()}")
    except:
        print(f"{DARK_GRAY} Python or host not found. High risk of gray screen")
    
    stats = get_system_stats()
    print(f"\n{colors['primary']}Resources:{RESET}")
    print(f"  • CPU:       {stats['cpu_usage']:.1f}%")
    print(f"  • Memory:    {stats['memory_usage']:.1f}%")
    print(f"  • Processes: {stats['process_count']}")
        # ═══ AirQuant BIOS 2.0 info ═══
    if BIOS_AVAILABLE:
        try:
            from bios import read_rairq # type: ignore
            bios_hdr, bios_payload = read_rairq()
            if bios_hdr:
                print(f"\n{colors['primary']}AirQuant BIOS 2.0:{RESET}")
                print(f"  • BIOS Version: {bios_hdr.get('RAIRQ_BIOS_VERSION', '?')}")
                print(f"  • Codename:     {bios_hdr.get('RAIRQ_BIOS_CODENAME', '?')}")
                print(f"  • Build:        {bios_hdr.get('RAIRQ_BIOS_BUILD', '?')}")
                print(f"  • File UUID:    {bios_hdr.get('RAIRQ_UUID', '?')[:18]}...")
                print(f"  • Last Modified:{bios_hdr.get('RAIRQ_MODIFIED_AT', '?')[:19]}")
                print(f"  • CPU Mode:     {bios_payload.get('cpu_mode', '?')}")
                print(f"  • Secure Boot:  {'Yes' if bios_payload.get('secure_boot') else 'No'}")
                print(f"  • Failsafe:     {'ON' if bios_payload.get('failsafe_mode') else 'OFF'}")
                # ═══ UPS Battery ═══
        except Exception as e:
            print(f"\n{colors['primary']}AirQuant BIOS:{RESET} {RED_TEXT}Error reading{RESET}")
    if UPS_AVAILABLE:
        try:
            c = _ups.get_charge()
            print(f"\n{colors['primary']}Battery (UPS HAT B):{RESET}")
            print(f"  • Active:   {c['active_permille']}‰ / 1000‰")
            print(f"  • Reserve:  {c['reserve_permille']}‰ / 100‰")
            print(f"  • Voltage:  {c['voltage']}V")
            print(f"  • Status:   {c['status']}")
            print(f"  • {_ups.format_bar()}")
        except Exception:
            print(f"\n{colors['primary']}Battery:{RESET} {RED_TEXT}read error{RESET}")
        
    input(f"\n{t('press_enter')}")
# ЗАМЕНИТЬ СУЩЕСТВУЮЩУЮ advanced_settings_menu() НА ЭТУ:
def advanced_settings_menu():
    """Расширенные настройки - 20+ опций"""
    global debug_mode, developer_mode, animations_enabled, sound_enabled
    global auto_save, backup_enabled, timeout_enabled, APP_TIMEOUT_MIN, APP_TIMEOUT_MAX
    global notification_sound, screen_timeout, auto_login_enabled, boot_animation
    global cpu_clock, system_time_offset, bios_password_enabled, first_boot
    global boot_device
    # В advanced_settings_menu() добавить пункт памяти:


    global AQ_MEMORY_LIMIT
    
    while True:
        header(t("advanced_settings").upper())
        

    
      
        
        _aq_settings_print(f"0 - {t('back')}")
        _aq_settings_print(f"\n{CYAN}System Performance:{RESET}")
        _aq_settings_print(f"1 - CPU performance profile (virtual label): {cpu_clock.upper()}")
        _aq_settings_print(f"2 - Animations: {'ON' if animations_enabled else 'OFF'}")
        _aq_settings_print(f"3 - Sound: {'ON' if sound_enabled else 'OFF'}")
        _aq_settings_print(f"4 - Notification Sound: {'ON' if notification_sound else 'OFF'}")
        
        _aq_settings_print(f"\n{CYAN}Data Management:{RESET}")
        _aq_settings_print(f"5 - Auto Save: {'ON' if auto_save else 'OFF'}")
        _aq_settings_print(f"6 - Backup: {'ON' if backup_enabled else 'OFF'}")
        _aq_settings_print(f"7 - Auto Login: {'ON' if auto_login_enabled else 'OFF'} (app login only)")
        _aq_settings_print(f"8 - Screen Timeout: {screen_timeout}s")
        
        _aq_settings_print(f"\n{CYAN}Security:{RESET}")
        _aq_settings_print(f"9 - BIOS Password: {'ENABLED' if bios_password_enabled else 'DISABLED'}")
        _aq_settings_print(f"10 - App Timeout Protection: {'ON' if timeout_enabled else 'OFF'}")
        _aq_settings_print(f"11 - Timeout Range: {APP_TIMEOUT_MIN}-{APP_TIMEOUT_MAX}s")
        
        _aq_settings_print(f"\n{CYAN}Debug & Development:{RESET}")
        _aq_settings_print(f"12 - Debug Mode: {'ON' if debug_mode else 'OFF'}")
        _aq_settings_print(f"13 - Developer Mode: {'ON' if developer_mode else 'OFF'}")
        
        _aq_settings_print(f"\n{CYAN}System Configuration:{RESET}")
        _aq_settings_print(f"14 - Boot Animation: {'ON' if boot_animation else 'OFF'}")
        _aq_settings_print(f"15 - Boot Device: {boot_device.upper()}")  # Теперь работает!
        _aq_settings_print(f"16 - System Time Offset: {system_time_offset}s")
        _aq_settings_print(f"17 - First Boot: {'YES' if first_boot else 'NO'}")
        
        _aq_settings_print(f"\n{CYAN}Diagnostics:{RESET}")
        _aq_settings_print(f"18 - 🔍 Diagnose Errors")
        _aq_settings_print(f"19 - View Logs")
        _aq_settings_print(f"20 - Local microbenchmark (not hardware benchmark)")
        
        _aq_settings_print(f"\n{CYAN}Data:{RESET}")
        _aq_settings_print(f"21 - Clear Cache")
        _aq_settings_print(f"22 - Clear Logs")
        _aq_settings_print(f"23 - {t('export_file')} Data")
        _aq_settings_print(f"24 - Factory Reset")
        _aq_settings_print(f"\n{CYAN}Memory Management:{RESET}")
        _aq_settings_print(f"25 - {t('memory_settings')}")
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            _persist_runtime_settings()
            return
        elif choice == 1:
            clock = input(f"{YELLOW}CPU Clock (normal/overclock/underclock):{RESET} ").strip().lower()
            if clock in ["normal", "overclock", "underclock"]:
                cpu_clock = clock
                notify(f"Virtual CPU profile label set to {clock.upper()}; host CPU frequency is not changed.", "info")
        elif choice == 2:
            animations_enabled = not animations_enabled
            notify(f"Animations: {'ON' if animations_enabled else 'OFF'}", "info")
        elif choice == 3:
            sound_enabled = not sound_enabled
            notify(f"Sound: {'ON' if sound_enabled else 'OFF'}", "info")
        elif choice == 4:
            notification_sound = not notification_sound
            notify(f"Notification Sound: {'ON' if notification_sound else 'OFF'}", "info")
        elif choice == 5:
            auto_save = not auto_save
            notify(f"Auto Save: {'ON' if auto_save else 'OFF'}", "info")
        elif choice == 6:
            backup_enabled = not backup_enabled
            notify(f"Backup: {'ON' if backup_enabled else 'OFF'}", "info")
        elif choice == 7:
            auto_login_enabled = not auto_login_enabled
            notify(f"Auto Login: {'ON' if auto_login_enabled else 'OFF'}", "info")
        elif choice == 8:
            timeout = safe_input(f"{YELLOW}Screen timeout (seconds, 0=disabled):{RESET} ", int)
            if timeout is not None:
                screen_timeout = max(0, timeout)
                notify(f"Screen Timeout: {screen_timeout}s", "success")
        elif choice == 9:
            if bios_password_enabled:
                current = input(f"{YELLOW}Current BIOS password:{RESET} ")
                if current == bios_password:
                    new_pass = input(f"{YELLOW}New BIOS password (empty to disable):{RESET} ")
                    if new_pass:
                        bios_password = new_pass
                        notify("BIOS Password changed", "success")
                    else:
                        bios_password_enabled = False
                        bios_password = ""
                        notify("BIOS Password disabled", "info")
                else:
                    notify("Wrong password!", "error")
            else:
                new_pass = input(f"{YELLOW}Set BIOS password:{RESET} ")
                if new_pass:
                    bios_password = new_pass
                    bios_password_enabled = True
                    notify("BIOS Password enabled", "success")
        elif choice == 10:
            timeout_enabled = not timeout_enabled
            notify(f"App Timeout: {'ON' if timeout_enabled else 'OFF'}", "info")
        elif choice == 11:
            min_val = safe_input(f"{YELLOW}Min timeout (5-30s):{RESET} ", int)
            min_val = 5 if min_val is None else min_val
            max_val = safe_input(f"{YELLOW}Max timeout (10-60s):{RESET} ", int)
            max_val = 30 if max_val is None else max_val
            if min_val is not None and max_val is not None:
                APP_TIMEOUT_MIN = max(5, min(min_val, 30))
                APP_TIMEOUT_MAX = max(APP_TIMEOUT_MIN + 1, min(max_val, 60))
                notify(f"Timeout Range: {APP_TIMEOUT_MIN}-{APP_TIMEOUT_MAX}s", "success")
        elif choice == 12:
            debug_mode = not debug_mode
            notify(f"Debug Mode: {'ON' if debug_mode else 'OFF'}", "info")
        elif choice == 13:
            developer_mode = not developer_mode
            notify(f"Developer Mode: {'ON' if developer_mode else 'OFF'}", "info")
        elif choice == 14:
            boot_animation = not boot_animation
            notify(f"Boot Animation: {'ON' if boot_animation else 'OFF'}", "info")
        elif choice == 15:
            device = input(f"{YELLOW}Boot device (internal/network/usb):{RESET} ").strip().lower()
            if device in ["internal", "network", "usb"]:
                boot_device = device
                notify(f"Startup profile set to {device.upper()}; this does not change firmware boot order.", "info")
        elif choice == 16:
            offset = safe_input(f"{YELLOW}Time offset (seconds):{RESET} ", int)
            if offset is not None:
                system_time_offset = offset
                notify(f"Time Offset: {offset}s", "success")
        elif choice == 17:
            first_boot = not first_boot
            notify(f"First Boot: {'YES' if first_boot else 'NO'}", "info")
        elif choice == 18:
            diagnose_critical_errors()
        elif choice == 19:
            view_system_logs()
        elif choice == 20:
            run_system_benchmark()
        elif choice == 21:
            if os.path.exists(AIRQ_TEMP):
                shutil.rmtree(AIRQ_TEMP, ignore_errors=True)
                os.makedirs(AIRQ_TEMP, exist_ok=True)
            notify("Cache cleared", "success")
            input(t("press_enter"))
        elif choice == 22:
            system_logs.clear()
            notify("Logs cleared", "success")
            input(t("press_enter"))
        elif choice == 23:
            export_user_data()
        elif choice == 24:
            confirm = input(f"{RED_TEXT}Factory reset? ALL DATA WILL BE LOST! (type 'RESET' to confirm):{RESET} ")
            if confirm == "RESET":
                factory_reset()
                notify("Factory reset complete! Restarting...", "success")
                time.sleep(2)
                main()
        elif choice == 25:
            memory_settings_menu()
        _persist_runtime_settings()


def memory_settings_menu():
    """Настройки памяти AirQuantinum с реальной резервацией"""
    global AQ_MEMORY_LIMIT, AQ_MEMORY_USED, AQ_RESERVATION_ENABLED
    
    while True:
        header("💾 " + t("memory_settings"))
        
        update_memory_usage()
        disk_info = get_disk_info()
        
        current_limit_mb = AQ_MEMORY_LIMIT / (1024 * 1024)
        current_used_mb = AQ_MEMORY_USED / (1024 * 1024)
        available_mb = (AQ_MEMORY_LIMIT - AQ_MEMORY_USED) / (1024 * 1024)
        usage_percent = (AQ_MEMORY_USED / AQ_MEMORY_LIMIT * 100) if AQ_MEMORY_LIMIT > 0 else 0
        
        # Визуальный бар использования
        bar_length = int(usage_percent / 5)
        bar = "█" * bar_length + "░" * (20 - bar_length)
        
        _aq_settings_print(f"{CYAN}━━━ AirQuantinum Memory ━━━{RESET}")
        _aq_settings_print(f"  Limit:      {current_limit_mb:.2f} MB")
        _aq_settings_print(f"  Used:       {current_used_mb:.2f} MB ({usage_percent:.1f}%)")
        _aq_settings_print(f"  Available:  {available_mb:.2f} MB")
        _aq_settings_print(f"  [{bar}]")
        _aq_settings_print(f"  Reserved on disk: {format_size(AQ_DISK_RESERVED)}")
        _aq_settings_print(f"  Reservation: {'✓ Active' if AQ_RESERVATION_ENABLED else '✗ Disabled'}")
        
        if disk_info:
            _aq_settings_print(f"\n{CYAN}━━━ System Disk ━━━{RESET}")
            _aq_settings_print(f"  Total: {format_size(disk_info['total'])}")
            _aq_settings_print(f"  Free:  {format_size(disk_info['free'])}")
            _aq_settings_print(f"  Used:  {format_size(disk_info['used'])}")
        
        _aq_settings_print(f"\n{YELLOW}Memory Limits:{RESET}")
        _aq_settings_print(f"1 - 2 MB")
        _aq_settings_print(f"2 - 4 MB") 
        _aq_settings_print(f"3 - 8 MB (recommended)")
        _aq_settings_print(f"4 - 16 MB")
        _aq_settings_print(f"5 - 32 MB")
        _aq_settings_print(f"6 - 64 MB")
        _aq_settings_print(f"7 - {t('custom_size')}")
        _aq_settings_print(f"\n{YELLOW}Actions:{RESET}")
        _aq_settings_print(f"R - Toggle Reservation ({'ON' if AQ_RESERVATION_ENABLED else 'OFF'})")
        _aq_settings_print(f"F - Force re-reserve disk")
        _aq_settings_print(f"C - Clear reservation file")
        _aq_settings_print(f"0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ")
        
        if choice == "0" or choice is None:
            save_memory_config()
            return
        elif choice == "1":
            new_limit = 2 * 1024 * 1024
        elif choice == "2":
            new_limit = 4 * 1024 * 1024
        elif choice == "3":
            new_limit = 8 * 1024 * 1024
        elif choice == "4":
            new_limit = 16 * 1024 * 1024
        elif choice == "5":
            new_limit = 32 * 1024 * 1024
        elif choice == "6":
            new_limit = 64 * 1024 * 1024
        elif choice == "7":
            custom = safe_input(f"{YELLOW}Size in MB (1-1024):{RESET} ", float)
            if custom and 1 <= custom <= 1024:
                new_limit = int(custom * 1024 * 1024)
            else:
                notify("Invalid size!", "error")
                continue
        elif str(choice).upper() == "R":
            AQ_RESERVATION_ENABLED = not AQ_RESERVATION_ENABLED
            if AQ_RESERVATION_ENABLED:
                reserve_disk_space(AQ_MEMORY_LIMIT)
                notify("Disk reservation ENABLED", "success")
            else:
                release_disk_space()
                notify("Disk reservation DISABLED", "warning")
            save_memory_config()
            input(t("press_enter"))
            continue
        elif str(choice).upper() == "F":
            release_disk_space()
            if reserve_disk_space(AQ_MEMORY_LIMIT):
                notify("✓ Disk re-reserved successfully", "success")
            else:
                notify("✗ Re-reservation failed", "error")
            input(t("press_enter"))
            continue
        elif str(choice).upper() == "C":
            release_disk_space()
            notify("Reservation file cleared", "info")
            input(t("press_enter"))
            continue
        else:
            continue
        
        # Проверка что текущее использование не превышает новый лимит
        update_memory_usage()
        if AQ_MEMORY_USED > new_limit:
            notify(f"Current usage ({format_size(AQ_MEMORY_USED)}) exceeds new limit!", "error")
            input(t("press_enter"))
            continue
        
        AQ_MEMORY_LIMIT = new_limit
        
        # РЕЗЕРВАЦИЯ ДИСКА
        if AQ_RESERVATION_ENABLED:
            notify(f"Reserving {format_size(new_limit)} on disk...", "info")
            if reserve_disk_space(new_limit):
                notify(f"✓ Limit set to {format_size(new_limit)}", "success")
            else:
                notify("Limit set but disk reservation failed", "warning")
        else:
            notify(f"Limit set to {format_size(new_limit)}", "success")
        
        save_memory_config()
        input(t("press_enter"))
def save_memory_config():
    """Сохранить конфигурацию памяти"""
    global AQ_MEMORY_LIMIT, AQ_RESERVATION_ENABLED
    
    config = {
        "memory_limit": AQ_MEMORY_LIMIT,
        "reservation_enabled": AQ_RESERVATION_ENABLED,
        "version": VERSION
    }
    config_file = os.path.join(AIRQ_ROOT, "config.json")
    try:
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        return True
    except Exception as e:
        add_log("ERROR", f"Failed to save memory config: {e} [1013]")
        return False
def save_boot_flag():
    """Сохранить флаг first_boot в config.json"""
    config_file = os.path.join(AIRQ_ROOT, "config.json")
    config = {}
    try:
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config = json.load(f)
    except:
        pass
    config["first_boot"] = first_boot
    config["memory_limit"] = AQ_MEMORY_LIMIT
    config["reservation_enabled"] = AQ_RESERVATION_ENABLED
    try:
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
    except:
        pass
def load_memory_config():
    """Загрузить конфигурацию памяти + first_boot"""
    global AQ_MEMORY_LIMIT, first_boot, AQ_RESERVATION_ENABLED
    
    config_file = os.path.join(AIRQ_ROOT, "config.json")
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
                if "memory_limit" in config:
                    AQ_MEMORY_LIMIT = config["memory_limit"]
                if "reservation_enabled" in config:
                    AQ_RESERVATION_ENABLED = config["reservation_enabled"]
                if "first_boot" in config:
                    first_boot = config["first_boot"]
        except:
            pass
def run_system_benchmark():
    """Системный бенчмарк"""
    header("⚡ System Benchmark")
    
    notify("Running benchmarks...", "info")
    
    # CPU benchmark
    start = time.time()
    total = 0
    for i in range(1000000):
        total += i * i
    cpu_time = time.time() - start
    
    # Memory benchmark
    start = time.time()
    data = []
    for i in range(10000):
        data.append([random.random() for _ in range(100)])
    mem_time = time.time() - start
    
    # Disk benchmark
    test_file = os.path.join(AIRQ_TEMP, "benchmark_test.tmp")
    start = time.time()
    with open(test_file, 'w') as f:
        for i in range(10000):
            f.write(f"Test line {i}\n")
    disk_write_time = time.time() - start
    
    start = time.time()
    with open(test_file, 'r') as f:
        lines = f.readlines()
    disk_read_time = time.time() - start
    
    os.remove(test_file)
    
    print(f"\n{CYAN}Results:{RESET}")
    print(f"CPU Performance: {1/cpu_time:.2f} ops/sec")
    print(f"Memory Speed: {1/mem_time:.2f} ops/sec") 
    print(f"Disk Write: {1/disk_write_time:.2f} ops/sec")
    print(f"Disk Read: {1/disk_read_time:.2f} ops/sec")
    
    overall_score = int((1/cpu_time + 1/mem_time + 1/disk_write_time + 1/disk_read_time) * 1000)
    print(f"\n{GREEN}Overall Score: {overall_score}{RESET}")
    
    input(t("press_enter"))

def factory_reset():
    """Полный сброс системы"""
    global first_boot, boot_device, cpu_clock, system_time_offset
    global debug_mode, developer_mode, animations_enabled, sound_enabled
    global notification_sound, auto_save, backup_enabled, timeout_enabled
    global bios_password, bios_password_enabled, auto_login_enabled
    
    # Удалить все пользовательские данные
    if os.path.exists(AIRQ_ROOT):
        shutil.rmtree(AIRQ_ROOT, ignore_errors=True)
        # Сброс AirQuant BIOS 2.0
    if BIOS_AVAILABLE:
        try:
            from bios import reset_rairq # type: ignore
            reset_rairq()
            add_log("INFO", "AirQuant BIOS 2.0 reset to factory defaults [3008]")
        except Exception as e:
            add_log("ERROR", f"BIOS reset failed: {e} [1014]")
    # Сбросить настройки по умолчанию
    first_boot = True
    boot_device = "internal"
    cpu_clock = "normal"
    system_time_offset = 0
    debug_mode = False
    developer_mode = False
    animations_enabled = True
    sound_enabled = False
    notification_sound = True
    auto_save = True
    backup_enabled = True
    timeout_enabled = True
    bios_password = ""
    bios_password_enabled = False
    auto_login_enabled = True
    
    # Инициализировать файловую систему заново
    init_filesystem()
def diagnose_critical_errors():
    """Диагностика ошибок"""
    header("🔍 DIAGNOSTICS")
    
    print(f"{CYAN}Checking system...{RESET}\n")
    
    errors = []
    warnings = []
    passed = []
    
    # Проверка директорий
    print(f"{YELLOW}[1/4] Directories...{RESET}")
    for name, path in [("Root", AIRQ_ROOT), ("Users", AIRQ_USERS), ("Apps", AIRQ_APPS)]:
        if os.path.exists(path):
            print(f"  {GREEN}✓{RESET} {name}")
            passed.append(name)
        else:
            os.makedirs(path, exist_ok=True)
            print(f"  {YELLOW}⚠{RESET} {name} (created)")
            warnings.append(name)
    
    # Проверка пользователя
    print(f"\n{YELLOW}[2/4] User data...{RESET}")
    if logged_in and current_user:
        user_data = get_current_user_data()
        if user_data:
            for field in ["stats", "profile", "installed_apps", "friends"]:
                if field in user_data:
                    print(f"  {GREEN}✓{RESET} {field}")
                    passed.append(f"user.{field}")
                else:
                    print(f"  {YELLOW}⚠{RESET} {field} (missing)")
                    warnings.append(f"user.{field}")
        else:
            print(f"  {RED_TEXT}✗{RESET} Cannot load user data")
            errors.append("user_data")
    else:
        print(f"  {DIM}Skipped (not logged in){RESET}")
    
    # Проверка функций
    print(f"\n{YELLOW}[3/4] Core functions...{RESET}")
    funcs = ["get_current_user_data", "update_user_data", "add_xp", "submit_score", "send_message"]
    for func_name in funcs:
        if func_name in globals() and callable(globals()[func_name]):
            print(f"  {GREEN}✓{RESET} {func_name}")
            passed.append(func_name)
        else:
            print(f"  {RED_TEXT}✗{RESET} {func_name}")
            errors.append(func_name)
    
    # Проверка сервера
    print(f"\n{YELLOW}[4/4] Server...{RESET}")
    if _aq_network_id():
        print(f"  {GREEN}✓{RESET} Joined local network ({len(_AQ_PEERS)} peers)")
        passed.append("LAN")
    else:
        print(f"  {YELLOW}⚠{RESET} No local network joined")
        warnings.append("LAN")
    
    # Результат
    print(f"\n{CYAN}{'═' * 40}{RESET}")
    print(f"  {GREEN}Passed:{RESET} {len(passed)}")
    print(f"  {YELLOW}Warnings:{RESET} {len(warnings)}")
    print(f"  {RED_TEXT}Errors:{RESET} {len(errors)}")
    print(f"{CYAN}{'═' * 40}{RESET}")
    
    if not errors:
        notify("System OK!", "success")
    else:
        notify(f"{len(errors)} error(s) found", "error")
    
    if warnings:
        print(f"\n{YELLOW}Auto-fix warnings? (y/n){RESET}")
        if input(f"{YELLOW}>{RESET} ").lower() == 'y':
            if logged_in:
                user_data = get_current_user_data()
                if user_data:
                    update_user_data(user_data)
            notify("Fixed!", "success")
    
    input(t("press_enter"))

def view_system_logs():
    """Просмотр логов"""
    header(t("system_logs").upper())

    if not system_logs:
        print(f"{DIM}No logs yet{RESET}")
        input(t("press_enter"))
        return

    colors = {
        "INFO": BLUE, "SUCCESS": GREEN, "WARNING": YELLOW,
        "ERROR": RED_TEXT, "NORMAL": WHITE_TEXT
    }

    print(f"{'Time':<12} {'Level':<10} Message")
    print("-" * 60)

    # Группируем одинаковые логи подряд
    grouped_logs = []
    if system_logs:
        current_log = system_logs[0]
        count = 1

        for log in system_logs[1:]:
            # Сравниваем только message и level — время игнорируем
            if log['message'] == current_log['message'] and log['level'] == current_log['level']:
                count += 1
            else:
                # Добавляем предыдущий сгруппированный лог
                grouped_logs.append((current_log, count))
                current_log = log
                count = 1
        # Добавляем последний лог
        grouped_logs.append((current_log, count))

    # Выводим сгруппированные логи
    for log, count in grouped_logs:
        time_str = log['time'][11:19] if len(log['time']) > 11 else ""
        color = colors.get(log['level'], WHITE_TEXT)
        msg = log['message'][:5000]

        if count > 1:
            # Добавляем количество повторений к сообщению
            display_msg = f"{msg} [x{count}]"
        else:
            display_msg = msg

        print(f"{time_str:<12} {color}{log['level']:<10}{RESET} {display_msg}")

    print(f"\n{CYAN}Total: {len(system_logs)} entries{RESET}")
    input(t("press_enter"))


def export_user_data():
    """Экспорт данных пользователя"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    os.makedirs(AIRQ_EXPORT, exist_ok=True)
    
    user_data = get_current_user_data()
    if not user_data:
        notify("No data to export", "error")
        input(t("press_enter"))
        return
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{current_user}_backup_{timestamp}.json"
    filepath = os.path.join(AIRQ_EXPORT, filename)
    
    try:
        # Убрать пароль из экспорта
        export_data = user_data.copy()
        export_data.pop('password_hash', None)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, default=str)
        
        notify(f"Exported: {filename}", "success")
        print(f"\n{CYAN}Location:{RESET} {AIRQ_EXPORT}")
    except Exception as e:
        notify(f"Export failed: {e}", "error")
    
    input(t("press_enter"))

def about_screen():
    """О программе"""
    header(t("about").upper())
    
    colors = get_theme_colors()
    
    print(f"""{colors['primary']}
 █████╗ ██╗██████╗  ██████╗ ██╗   ██╗ █████╗ ███╗   ██╗████████╗██╗███╗   ██╗██╗   ██╗███╗   ███╗    ██╗   ██╗██╗          
██╔══██╗██║██╔══██╗██╔═══██╗██║   ██║██╔══██╗████╗  ██║╚══██╔══╝██║████╗  ██║██║   ██║████╗ ████║    ██║   ██║██║    
███████║██║██████╔╝██║   ██║██║   ██║███████║██╔██╗ ██║   ██║   ██║██╔██╗ ██║██║   ██║██╔████╔██║    ██║   ██║██║    
██╔══██║██║██╔══██╗██║▄▄ ██║██║   ██║██╔══██║██║╚██╗██║   ██║   ██║██║╚██╗██║██║   ██║██║╚██╔╝██║    ██║   ██║██║     
██║  ██║██║██║  ██║╚██████╔╝╚██████╔╝██║  ██║██║ ╚████║   ██║   ██║██║ ╚████║╚██████╔╝██║ ╚═╝ ██║    ╚██████╔╝██║      
╚═╝  ╚═╝╚═╝╚═╝  ╚═╝ ╚══▀▀═╝  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝   ╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚═╝     ╚═╝     ╚═════╝ ╚═╝    
{RESET}""")
    
    print(f"{colors['primary']}{'═' * 55}{RESET}")
    print(f"  Version {VERSION} - {CODENAME}")
    print(f"  Build {BUILD} | Released {RELEASE_DATE}")
    print(f"{colors['primary']}{'═' * 55}{RESET}")
    
    print(f"\n{CYAN}Features:{RESET}")
    features = [
        "🌐 Global & Local accounts",
        "📱 Custom app development (BuildApps)",
        "🎮 10+ games with leaderboards",
        "💬 Messenger with groups",
        "🏪 App Store",
        "⚙️ Advanced settings",
    ]
    for f in features:
        print(f"  • {f}")
    
    print(f"\n1 - {t('changelog')}")
    print(f"0 - {t('back')}")
    
    choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
    
    if choice == 1:
        show_changelog()

def show_changelog():
    """История изменений"""
    header(t("changelog").upper())
    
    for ver, data in CHANGELOG.items():
        colors = get_theme_colors()
        
        print(f"{colors['primary']}{'═' * 50}{RESET}")
        print(f"{BOLD}v{ver} - {data['codename']}{RESET}")
        print(f"{DIM}{data['date']}{RESET}")
        print(f"{colors['primary']}{'─' * 50}{RESET}")
        
        for change in data['changes'][:10]:
            print(f"  {change}")
        
        if len(data['changes']) > 10:
            print(f"  {DIM}... +{len(data['changes']) - 10} more{RESET}")
        
        print()
    
    input(t("press_enter"))
def update_center():
    """
    🌌 Update Center v2.0 — Nebula Edition
    Сканирует все Python файлы с именем AirQuantinum и позволяет:
    - Просматривать версии
    - Переключаться между версиями
    - Экспортировать текущую версию
    - Удалять старые версии
    """
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    pid = start_process("Update Center", "system")
    
    while True:
        header("🌌 UPDATE CENTER — NEBULA EDITION")
        
        colors = get_theme_colors()
        
        print(f"{colors['primary']}╔════════════════════════════════════════════╗{RESET}")
        print(f"{colors['primary']}║{RESET}    🚀 AirQuantinum Update Center v2.0      {colors['primary']}║{RESET}")
        print(f"{colors['primary']}║{RESET}    Current: v{VERSION} ({CODENAME})          {colors['primary']}║{RESET}")
        print(f"{colors['primary']}╚════════════════════════════════════════════╝{RESET}")
        
        print(f"\n{YELLOW}Select action:{RESET}")
        print(f"1 - 🔍 Scan for AirQuantinum versions")
        print(f"2 - 📦 Export current version")
        print(f"3 - 🔄 Switch to another version")
        print(f"4 - 🗑️ Switch and delete current")
        print(f"5 - 📋 View version details")
        print(f"6 - 🌐 Scan custom directory")
        print(f"7 - 💾 Create backup of current")
        print(f"8 - ℹ️ About Update Center")
        print(f"0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0 or choice is None:
            stop_process(pid)
            return
        elif choice == 1:
            scan_airquantinum_versions()
        elif choice == 2:
            export_current_version()
        elif choice == 3:
            switch_version(delete_current=False)
        elif choice == 4:
            switch_version(delete_current=True)
        elif choice == 5:
            view_version_details()
        elif choice == 6:
            scan_custom_directory()
        elif choice == 7:
            backup_current_version()
        elif choice == 8:
            about_update_center()


def scan_airquantinum_versions(custom_dir=None):
    """Сканировать Python файлы AirQuantinum"""
    header("🔍 Scanning for AirQuantinum files...")
    
    scan_dirs = []
    if custom_dir:
        scan_dirs.append(custom_dir)
    else:
        # Директории для поиска
        scan_dirs = [
            os.path.dirname(os.path.abspath(__file__)),  # Текущая
            os.path.expanduser("~"),  # Домашняя
            os.path.expanduser("~/Downloads"),
            os.path.expanduser("~/Desktop"),
            os.path.expanduser("~/Documents"),
            AIRQ_IMPORT,
            AIRQ_BACKUPS,
            AIRQ_BACKUPS_AUTO,
            AIRQ_BACKUPS_MANUAL,
        ]
    
    found_files = []
    
    print(f"{CYAN}Scanning directories...{RESET}\n")
    
    for scan_dir in scan_dirs:
        if not scan_dir or not os.path.exists(scan_dir):
            continue
        
        print(f"  {DIM}→ {scan_dir}{RESET}")
        
        try:
            for root, dirs, files in os.walk(scan_dir):
                # Не заходим глубоко
                depth = root[len(scan_dir):].count(os.sep)
                if depth >= 3:
                    dirs[:] = []
                    continue
                
                for filename in files:
                    # Имя содержит AirQuantinum (регистронезависимо)
                    if (filename.lower().endswith('.py') and 
                        ('airquantinum' in filename.lower() or 
                         filename.lower().startswith('aq') or
                         filename.lower().startswith('airq'))):
                        
                        filepath = os.path.join(root, filename)
                        info = analyze_aq_file(filepath)
                        
                        if info and info.get('is_airquantinum'):
                            info['path'] = filepath
                            info['filename'] = filename
                            info['size'] = os.path.getsize(filepath)
                            info['modified'] = datetime.fromtimestamp(
                                os.path.getmtime(filepath)
                            ).strftime("%Y-%m-%d %H:%M")
                            found_files.append(info)
        except PermissionError:
            continue
        except Exception as e:
            add_log("ERROR", f"Scan error in {scan_dir}: {e} [1015]")
    
    # Сохранить результаты для других функций
    cache_file = os.path.join(AIRQ_TEMP, "version_scan_cache.json")
    try:
        os.makedirs(AIRQ_TEMP, exist_ok=True)
        with open(cache_file, 'w') as f:
            json.dump(found_files, f, indent=2)
    except:
        pass
    
    # Показать результаты
    clear_screen()
    header(f"🔍 Found {len(found_files)} AirQuantinum file(s)")
    
    if not found_files:
        notify("No AirQuantinum files found", "warning")
        print(f"\n{DIM}Searched in:{RESET}")
        for d in scan_dirs:
            if d and os.path.exists(d):
                print(f"  • {d}")
        input(t("press_enter"))
        return found_files
    
    print(f"{CYAN}{'#':<3} {'Version':<10} {'Codename':<20} {'Size':<10} {'Status'}{RESET}")
    print(f"{CYAN}{'─' * 70}{RESET}")
    
    current_path = os.path.abspath(__file__)
    
    for i, info in enumerate(found_files, 1):
        version = info.get('version', '?')
        codename = info.get('codename', 'Unknown')[:18]
        size = format_size(info['size'])
        
        # Статус
        if os.path.abspath(info['path']) == current_path:
            status = f"{GREEN}◄ CURRENT{RESET}"
        elif info.get('is_valid'):
            status = f"{CYAN}Valid{RESET}"
        else:
            status = f"{YELLOW}Check{RESET}"
        
        # Цвет версии
        try:
            if float(version) > float(VERSION):
                ver_color = GREEN  # Новее
            elif float(version) < float(VERSION):
                ver_color = YELLOW  # Старее
            else:
                ver_color = CYAN
        except:
            ver_color = WHITE_TEXT
        
        print(f"{i:<3} {ver_color}v{version:<9}{RESET} {codename:<20} {size:<10} {status}")
    
    print(f"\n{DIM}Total: {len(found_files)} files{RESET}")
    print(f"{DIM}Cache saved to: {cache_file}{RESET}")
    
    input(f"\n{t('press_enter')}")
    return found_files


def analyze_aq_file(filepath):
    """
    Анализирует Python файл и проверяет что это AirQuantinum.
    Возвращает dict с метаданными или None.
    """
    if os.path.splitext(os.fspath(filepath))[1].lower() == ".xairq":
        add_log("WARNING", "Blocked read of sealed .xairq file"); return None
    info = {
        'is_airquantinum': False,
        'is_valid': False,
        'version': None,
        'codename': None,
        'build': None,
        'edition': None,
        'release_date': None,
        'lines': 0,
        'functions': 0,
        'classes': 0,
    }
    
    try:
        if os.path.getsize(filepath) > 10 * 1024 * 1024:  # >10MB — не AQ
            return None
        
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        
        info['lines'] = len(content.split('\n'))
        
        # Проверка признаков AirQuantinum
        aq_markers = [
            'AirQuantinum',
            'airquantinum',
            'AIRQ_ROOT',
            'def menu()',
            'VERSION =',
            'CODENAME =',
        ]
        
        marker_count = sum(1 for m in aq_markers if m in content)
        if marker_count < 3:
            return None
        
        info['is_airquantinum'] = True
        
        # Извлечь VERSION
        version_match = re.search(r'VERSION\s*=\s*["\']([^"\']+)["\']', content)
        if version_match:
            info['version'] = version_match.group(1)
        
        # Извлечь CODENAME
        codename_match = re.search(r'CODENAME\s*=\s*["\']([^"\']+)["\']', content)
        if codename_match:
            info['codename'] = codename_match.group(1)
        
        # Извлечь BUILD
        build_match = re.search(r'BUILD\s*=\s*["\']([^"\']+)["\']', content)
        if build_match:
            info['build'] = build_match.group(1)
        
        # Извлечь EDITION
        edition_match = re.search(r'EDITION\s*=\s*["\']([^"\']+)["\']', content)
        if edition_match:
            info['edition'] = edition_match.group(1)
        
        # Извлечь RELEASE_DATE
        date_match = re.search(r'RELEASE_DATE\s*=\s*["\']([^"\']+)["\']', content)
        if date_match:
            info['release_date'] = date_match.group(1)
        
        # Попытка распарсить AST для подсчёта функций
        try:
            tree = ast.parse(content)
            info['functions'] = sum(1 for node in ast.walk(tree) if isinstance(node, ast.FunctionDef))
            info['classes'] = sum(1 for node in ast.walk(tree) if isinstance(node, ast.ClassDef))
            info['is_valid'] = True
        except SyntaxError:
            info['is_valid'] = False
        
        # Хеш для идентификации
        info['hash'] = hashlib.md5(content.encode('utf-8', errors='ignore')).hexdigest()[:12]
        
        return info
        
    except Exception as e:
        add_log("ERROR", f"Failed to analyze {filepath}: {e} [1016]")
        return None


def export_current_version():
    """Экспортировать текущую версию в файл"""
    header("📦 Export Current Version")
    
    print(f"{CYAN}Current version info:{RESET}")
    print(f"  Version: {VERSION}")
    print(f"  Codename: {CODENAME}")
    print(f"  Build: {BUILD}")
    print(f"  Edition: {EDITION}")
    print(f"  Release: {RELEASE_DATE}")
    
    # Имя по умолчанию
    default_name = f"AirQuantinum_{VERSION}_{CODENAME.replace(' ', '_')}.py"
    
    print(f"\n{YELLOW}Export filename (Enter for default):{RESET}")
    print(f"{DIM}Default: {default_name}{RESET}")
    filename = input(f"{YELLOW}>{RESET} ").strip()
    
    if not filename:
        filename = default_name
    if not filename.endswith('.py'):
        filename += '.py'
    
    # Директория экспорта
    print(f"\n{YELLOW}Export location:{RESET}")
    print(f"1 - Export folder ({AIRQ_EXPORT})")
    print(f"2 - Desktop")
    print(f"3 - Current directory")
    print(f"4 - Custom path")
    
    loc_choice = safe_input(f"{YELLOW}>{RESET} ", int)
    
    if loc_choice == 1:
        export_dir = AIRQ_EXPORT
    elif loc_choice == 2:
        export_dir = os.path.expanduser("~/Desktop")
    elif loc_choice == 3:
        export_dir = os.path.dirname(os.path.abspath(__file__))
    elif loc_choice == 4:
        export_dir = input(f"{YELLOW}Path:{RESET} ").strip()
        if not export_dir:
            notify("Cancelled", "warning")
            input(t("press_enter"))
            return
    else:
        export_dir = AIRQ_EXPORT
    
    os.makedirs(export_dir, exist_ok=True)
    export_path = os.path.join(export_dir, filename)
    
    # Проверка перезаписи
    if os.path.exists(export_path):
        overwrite = input(f"\n{YELLOW}File exists. Overwrite? (y/n):{RESET} ")
        if overwrite.lower() != 'y':
            notify("Cancelled", "info")
            input(t("press_enter"))
            return
    
    try:
        # Копировать текущий файл
        shutil.copy2(__file__, export_path)
        
        size = os.path.getsize(export_path)
        notify(f"✓ Exported to: {filename}", "success")
        print(f"\n{CYAN}Location:{RESET} {export_path}")
        print(f"{CYAN}Size:{RESET} {format_size(size)}")
        
        add_log("SUCCESS", f"Version {VERSION} exported to {export_path} [4006]")
        add_xp(10)
        
    except Exception as e:
        notify(f"Export failed: {e}", "error")
        add_log("ERROR", f"Export failed: {e} [1017]")
    
    input(f"\n{t('press_enter')}")


def switch_version(delete_current=False):
    """Переключиться на другую версию"""
    action = "Switch & Delete Current" if delete_current else "Switch Version"
    header(f"🔄 {action}")
    
    # Сначала сканируем
    cache_file = os.path.join(AIRQ_TEMP, "version_scan_cache.json")
    found_files = []
    
    if os.path.exists(cache_file):
        try:
            with open(cache_file, 'r') as f:
                found_files = json.load(f)
            print(f"{DIM}Using cached scan results...{RESET}")
        except:
            pass
    
    if not found_files:
        print(f"{CYAN}No cache found. Scanning...{RESET}")
        found_files = scan_airquantinum_versions()
    
    if not found_files:
        notify("No versions found", "warning")
        input(t("press_enter"))
        return
    
    # Отфильтровать текущую версию
    current_path = os.path.abspath(__file__)
    other_versions = [f for f in found_files if os.path.abspath(f['path']) != current_path]
    
    if not other_versions:
        notify("Only current version found. Nothing to switch to.", "info")
        input(t("press_enter"))
        return
    
    # Показать список
    clear_screen()
    header(f"🔄 {action}")
    
    print(f"{CYAN}Available versions:{RESET}\n")
    print(f"{'#':<3} {'Ver':<8} {'Codename':<20} {'Date':<12} {'Size':<10}")
    print(f"{'─' * 60}")
    
    for i, info in enumerate(other_versions, 1):
        ver = info.get('version', '?')
        codename = info.get('codename', 'Unknown')[:18]
        date = info.get('release_date', '?')[:10]
        size = format_size(info['size'])
        
        try:
            if float(ver) > float(VERSION):
                color = GREEN
                icon = "▲"
            elif float(ver) < float(VERSION):
                color = YELLOW
                icon = "▼"
            else:
                color = CYAN
                icon = "●"
        except:
            color = WHITE_TEXT
            icon = "?"
        
        print(f"{i:<3} {color}{icon} v{ver:<5}{RESET} {codename:<20} {date:<12} {size}")
    
    print(f"\n{DIM}▲ = newer, ▼ = older, ● = same version{RESET}")
    print(f"\n0 - Cancel")
    
    choice = safe_input(f"\n{YELLOW}Select version:{RESET} ", int)
    
    if not choice or choice == 0 or choice > len(other_versions):
        notify("Cancelled", "info")
        input(t("press_enter"))
        return
    
    selected = other_versions[choice - 1]
    
    # Показать детали
    clear_screen()
    header("🔄 Confirm Switch")
    
    print(f"{CYAN}Switching from:{RESET}")
    print(f"  Version:  v{VERSION}")
    print(f"  Codename: {CODENAME}")
    print(f"  Build:    {BUILD}")
    
    print(f"\n{CYAN}Switching to:{RESET}")
    print(f"  Version:  v{selected.get('version', '?')}")
    print(f"  Codename: {selected.get('codename', '?')}")
    print(f"  Build:    {selected.get('build', '?')}")
    print(f"  File:     {selected['filename']}")
    print(f"  Path:     {selected['path']}")
    
    if not selected.get('is_valid'):
        print(f"\n{YELLOW}⚠ Warning: File may have syntax errors{RESET}")
    
    if delete_current:
        print(f"\n{RED_TEXT}⚠ CURRENT VERSION WILL BE DELETED!{RESET}")
        print(f"  {current_path}")
    
    # Автосохранение бэкапа
    print(f"\n{CYAN}A backup will be created automatically.{RESET}")
    
    confirm = input(f"\n{YELLOW}Proceed? (type 'SWITCH' to confirm):{RESET} ")
    if confirm != "SWITCH":
        notify("Cancelled", "warning")
        input(t("press_enter"))
        return
    
    # ВЫПОЛНИТЬ ПЕРЕКЛЮЧЕНИЕ
    try:
        # 1. Создать бэкап текущей версии
        backup_dir = AIRQ_BACKUPS_AUTO
        os.makedirs(backup_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"AirQuantinum_{VERSION}_backup_{timestamp}.py"
        backup_path = os.path.join(backup_dir, backup_name)
        
        print(f"\n{CYAN}[1/3] Creating backup...{RESET}")
        shutil.copy2(current_path, backup_path)
        print(f"  {GREEN}✓ Backup: {backup_name}{RESET}")
        
        # 2. Скопировать новую версию на место текущей
        print(f"\n{CYAN}[2/3] Installing new version...{RESET}")
        
        # Сохранить путь для запуска
        new_path = selected['path']
        
        # Если нужно удалить текущий — просто перезаписываем
        # Если нет — копируем новый рядом и запускаем его
        
        if delete_current:
            # Сохранить резервный путь перед удалением
            temp_copy = current_path + ".new"
            shutil.copy2(new_path, temp_copy)
            
            # Освободить место (снять резервацию)
            release_disk_space()
            
            # Удалить текущий
            print(f"  {YELLOW}✓ Removing current version...{RESET}")
            # На Windows нельзя удалить запущенный файл, поэтому создаём batch
            if platform.system() == "Windows":
                bat_script = f"""@echo off
timeout /t 2 /nobreak > nul
del "{current_path}"
move "{temp_copy}" "{current_path}"
start "" python "{current_path}"
"""
                bat_path = os.path.join(AIRQ_TEMP, "switch_version.bat")
                with open(bat_path, 'w') as f:
                    f.write(bat_script)
                
                import subprocess
                subprocess.Popen(['cmd', '/c', bat_path], 
                               creationflags=subprocess.DETACHED_PROCESS if hasattr(subprocess, 'DETACHED_PROCESS') else 0)
                
                print(f"\n{GREEN}✓ Switch scheduled!{RESET}")
                print(f"{CYAN}System will restart with new version in 2 seconds...{RESET}")
                time.sleep(2)
                sys.exit(0)
            else:
                # Unix — можно заменить запущенный файл
                shutil.move(temp_copy, current_path)
        else:
            # Просто копируем рядом
            new_name = f"AirQuantinum_{selected.get('version', 'new')}.py"
            target_path = os.path.join(os.path.dirname(current_path), new_name)
            shutil.copy2(new_path, target_path)
            print(f"  {GREEN}✓ Installed as: {new_name}{RESET}")
        
        # 3. Запустить новую версию
        print(f"\n{CYAN}[3/3] Launching new version...{RESET}")
        
        target = current_path if delete_current else target_path
        
        print(f"\n{GREEN}{'═' * 50}{RESET}")
        print(f"{GREEN}  ✓ Switch complete!{RESET}")
        print(f"{GREEN}{'═' * 50}{RESET}")
        print(f"\n{CYAN}Starting v{selected.get('version')} ({selected.get('codename')})...{RESET}")
        
        time.sleep(2)
        
        import subprocess
        subprocess.Popen([sys.executable, target])
        
        add_log("SUCCESS", f"Switched to v{selected.get('version')} [4007]")
        
        # Завершить текущий процесс
        sys.exit(0)
        
    except Exception as e:
        notify(f"Switch failed: {e}", "error")
        add_log("ERROR", f"Version switch failed: {e} [1018]")
        import traceback
        print(f"\n{RED_TEXT}{traceback.format_exc()}{RESET}")
        input(t("press_enter"))


def view_version_details():
    """Детальная информация о версии"""
    header("📋 Version Details")
    
    cache_file = os.path.join(AIRQ_TEMP, "version_scan_cache.json")
    found_files = []
    
    if os.path.exists(cache_file):
        try:
            with open(cache_file, 'r') as f:
                found_files = json.load(f)
        except:
            pass
    
    if not found_files:
        found_files = scan_airquantinum_versions()
    
    if not found_files:
        notify("No versions found", "warning")
        input(t("press_enter"))
        return
    
    print(f"{CYAN}Select version to view:{RESET}\n")
    for i, info in enumerate(found_files, 1):
        ver = info.get('version', '?')
        codename = info.get('codename', 'Unknown')[:20]
        print(f"  {i}. v{ver} - {codename}")
    
    print(f"\n0 - Back")
    choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
    
    if not choice or choice == 0 or choice > len(found_files):
        return
    
    info = found_files[choice - 1]
    
    clear_screen()
    header(f"📋 {info.get('filename', 'Unknown')}")
    
    colors = get_theme_colors()
    
    print(f"{colors['primary']}╔══════════════════════════════════════════╗{RESET}")
    print(f"{colors['primary']}║{RESET}  VERSION INFORMATION                      {colors['primary']}║{RESET}")
    print(f"{colors['primary']}╠══════════════════════════════════════════╣{RESET}")
    print(f"{colors['primary']}║{RESET}  Version:   {info.get('version', '?')}")
    print(f"{colors['primary']}║{RESET}  Codename:  {info.get('codename', '?')}")
    print(f"{colors['primary']}║{RESET}  Build:     {info.get('build', '?')}")
    print(f"{colors['primary']}║{RESET}  Edition:   {info.get('edition', '?')}")
    print(f"{colors['primary']}║{RESET}  Released:  {info.get('release_date', '?')}")
    print(f"{colors['primary']}╠══════════════════════════════════════════╣{RESET}")
    print(f"{colors['primary']}║{RESET}  FILE INFORMATION                         {colors['primary']}║{RESET}")
    print(f"{colors['primary']}╠══════════════════════════════════════════╣{RESET}")
    print(f"{colors['primary']}║{RESET}  Size:      {format_size(info.get('size', 0))}")
    print(f"{colors['primary']}║{RESET}  Modified:  {info.get('modified', '?')}")
    print(f"{colors['primary']}║{RESET}  Hash:      {info.get('hash', '?')}")
    print(f"{colors['primary']}║{RESET}  Lines:     {info.get('lines', 0)}")
    print(f"{colors['primary']}║{RESET}  Functions: {info.get('functions', 0)}")
    print(f"{colors['primary']}║{RESET}  Classes:   {info.get('classes', 0)}")
    print(f"{colors['primary']}║{RESET}  Valid:     {'✓' if info.get('is_valid') else '✗'}")
    print(f"{colors['primary']}╚══════════════════════════════════════════╝{RESET}")
    
    print(f"\n{CYAN}Path:{RESET}")
    print(f"  {info.get('path', '?')}")
    
    # Сравнение с текущей
    print(f"\n{CYAN}Compared to current (v{VERSION}):{RESET}")
    try:
        diff = float(info.get('version', 0)) - float(VERSION)
        if diff > 0:
            print(f"  {GREEN}▲ NEWER by {diff:.2f}{RESET}")
        elif diff < 0:
            print(f"  {YELLOW}▼ OLDER by {abs(diff):.2f}{RESET}")
        else:
            print(f"  {CYAN}● SAME VERSION{RESET}")
    except:
        print(f"  {DIM}Cannot compare{RESET}")
    
    input(f"\n{t('press_enter')}")


def scan_custom_directory():
    """Сканировать пользовательскую директорию"""
    header("🌐 Custom Directory Scan")
    
    path = input(f"{YELLOW}Enter directory path:{RESET} ").strip()
    
    if not path:
        return
    
    # Расширить ~
    path = os.path.expanduser(path)
    
    if not os.path.exists(path):
        notify("Directory not found!", "error")
        input(t("press_enter"))
        return
    
    if not os.path.isdir(path):
        notify("Not a directory!", "error")
        input(t("press_enter"))
        return
    
    scan_airquantinum_versions(custom_dir=path)


def backup_current_version():
    """Создать бэкап текущей версии"""
    header("💾 Backup Current Version")
    
    os.makedirs(AIRQ_BACKUPS_MANUAL, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"AirQuantinum_{VERSION}_{CODENAME.replace(' ', '_')}_{timestamp}.py"
    backup_path = os.path.join(AIRQ_BACKUPS_MANUAL, backup_name)
    
    print(f"{CYAN}Creating backup...{RESET}")
    print(f"  From: {__file__}")
    print(f"  To:   {backup_path}")
    
    try:
        shutil.copy2(__file__, backup_path)
        size = os.path.getsize(backup_path)
        
        notify(f"✓ Backup created: {format_size(size)}", "success")
        add_log("SUCCESS", f"Manual backup created: {backup_name} [4008]")
        add_xp(5)
        
    except Exception as e:
        notify(f"Backup failed: {e}", "error")
    
    input(f"\n{t('press_enter')}")


def about_update_center():
    """О центре обновлений"""
    header("ℹ️ About Update Center")
    
    colors = get_theme_colors()
    
    print(f"""{colors['primary']}
    ╔════════════════════════════════════════════╗
    ║                                            ║
    ║   🌌 AIRQUANTINUM UPDATE CENTER v2.0      ║
    ║      Nebula Edition                        ║
    ║                                            ║
    ╚════════════════════════════════════════════╝{RESET}

{CYAN}Features:{RESET}
  🔍 Smart scan — finds AirQuantinum files by name/content
  📦 Export — save current version as standalone file
  🔄 Hot switch — change versions without losing data
  🗑️ Clean switch — switch and delete old version
  💾 Auto backup — creates backup before any switch
  📋 Version analysis — AST parsing, metadata extraction
  🌐 Custom paths — scan any directory

{CYAN}How it works:{RESET}
  1. Scans directories for .py files named AirQuantinum
  2. Analyzes each file: version, codename, build
  3. Validates Python syntax with AST parser
  4. Compares versions and shows newer/older markers
  5. Safe switching with automatic backup

{CYAN}Search paths:{RESET}
  • Current directory
  • Home directory
  • Downloads, Desktop, Documents
  • AirQ backup/import folders

{CYAN}Version identification markers:{RESET}
  • Filename contains 'AirQuantinum' or starts with 'aq'/'airq'
  • Contains VERSION, CODENAME variables
  • Contains AIRQ_ROOT, def menu() patterns
  • At least 3 AQ markers must match
""")
    
    input(f"\n{t('press_enter')}")
def install_local_update(file_path):
    """Установить локальное обновление (просто копирует файл в updates)"""
    try:
        os.makedirs(AIRQ_UPDATES, exist_ok=True)
        dest = os.path.join(AIRQ_UPDATES, file_path.name)
        shutil.copy2(file_path, dest)
        notify(f"Update copied to {AIRQ_UPDATES}", "success")
        # Здесь можно добавить распаковку или замену файлов
    except Exception as e:
        notify(f"Install failed: {e}", "error")

# ==================== АККАУНТ МЕНЮ ====================

def account_menu():
    """Меню аккаунта"""
    while True:
        header(t("account").upper())
        
        if logged_in and current_user:
            user_data = get_current_user_data()
            profile = user_data.get("profile", {}) if user_data else {}
            stats = user_data.get("stats", {}) if user_data else {}
            
            avatar = profile.get("avatar", "👤")
            display = profile.get("display_name", current_user)
            level = stats.get("level", 1)
            xp = stats.get("xp", 0)
            
            acc_badge = f"{GREEN}[Global]{RESET}" if account_type == "global" else f"{YELLOW}[Local]{RESET}"
            
            print(f"  {avatar} {BOLD}{display}{RESET} {acc_badge}")
            print(f"  Level {level} | {xp} XP")
            print(f"  {DIM}{profile.get('status', '')}{RESET}")
            
            print(f"\n  {GREEN if _aq_network_id() else DIM}●{RESET} "
                  f"{_aq_profile().get('name', 'Local only')} | {len(_AQ_PEERS)} peers")
            
            print(f"\n0 - {t('back')}")
            print(f"1 - {t('profile')}")
            print(f"2 - {t('stats')}")
            print(f"3 - {t('friends')}")
            print(f"4 - {t('achievements')}")
            if account_type == "local":
                print(f"5 - {t('upgrade_to_global')}")
            print(f"6 - {t('logout')}")
        else:
            print(f"{RED_TEXT}○ {t('not_logged_in')}{RESET}\n")
            print(f"0 - {t('back')}")
            print(f"1 - {t('login')}")
            print(f"2 - {t('register')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if logged_in:
            if choice == 0:
                return
            elif choice == 1:
                profile_settings()
            elif choice == 2:
                show_user_stats()
            elif choice == 3:
                friends_menu()
            elif choice == 4:
                show_achievements()
            elif choice == 5 and account_type == "local":
                upgrade_to_global()
            elif choice == 6:
                logout_account()
                notify(t('logged_out'), "success")
                input(t("press_enter"))
                return
        else:
            if choice == 0:
                return
            elif choice == 1:
                login_screen()
            elif choice == 2:
                register_screen()

def show_user_stats():
    """Статистика пользователя"""
    header(t("stats").upper())
    
    user_data = get_current_user_data()
    if not user_data:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    stats = user_data.get("stats", {})
    
    print(f"{CYAN}Level & Experience:{RESET}")
    print(f"  • Level: {stats.get('level', 1)}")
    print(f"  • XP: {stats.get('xp', 0)}")
    
    level = stats.get('level', 1)
    xp_needed = level * 100
    current_xp = stats.get('xp', 0)
    progress = int((current_xp / xp_needed) * 20) if xp_needed > 0 else 0
    bar = "█" * progress + "░" * (20 - progress)
    print(f"  • Progress: [{bar}] {current_xp}/{xp_needed}")
    
    print(f"\n{CYAN}Activity:{RESET}")
    print(f"  • Games Played: {stats.get('games_played', 0)}")
    print(f"  • Total Score: {stats.get('total_score', 0)}")
    print(f"  • Messages Sent: {stats.get('messages_sent', 0)}")
    print(f"  • Apps Installed: {stats.get('apps_installed', 0)}")
    print(f"  • Achievements: {len(stats.get('achievements', []))}")
    
    print(f"\n{CYAN}Account:{RESET}")
    print(f"  • Type: {account_type.capitalize()}")
    print(f"  • Created: {user_data.get('created', 'Unknown')[:10]}")
    
    input(f"\n{t('press_enter')}")

def friends_menu():
    """Меню друзей"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header(t("friends").upper())
    
    user_data = get_current_user_data()
    friends = user_data.get("friends", []) if user_data else []
    
    if friends:
        print(f"{CYAN}Friends ({len(friends)}):{RESET}\n")
        for i, friend in enumerate(friends, 1):
            profile = get_user_profile(friend)
            avatar = profile.get('avatar', '👤') if profile else '👤'
            print(f"  {i}. {avatar} {friend}")
    else:
        print(f"{DIM}No friends yet{RESET}")
    
    print(f"\n1 - {t('add_friend')}")
    print(f"2 - {t('remove_friend')}")
    print(f"0 - {t('back')}")
    
    choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
    
    if choice == 1:
        all_users = get_all_users()
        available = [u for u in all_users if u.lower() != current_user.lower() and u not in friends]
        
        if available:
            print(f"\n{CYAN}Users:{RESET}")
            for i, user in enumerate(available, 1):
                print(f"  {i}. {user}")
            
            num = safe_input(f"\n{YELLOW}Add:{RESET} ", int)
            if num and 1 <= num <= len(available):
                friends.append(available[num - 1])
                user_data["friends"] = friends
                update_user_data(user_data)
                notify(f"Added {available[num - 1]}!", "success")
                add_xp(5)
        else:
            notify("No users available", "info")
        input(t("press_enter"))
    elif choice == 2:
        if friends:
            for i, f in enumerate(friends, 1):
                print(f"  {i}. {f}")
            num = safe_input(f"\n{YELLOW}Remove:{RESET} ", int)
            if num and 1 <= num <= len(friends):
                removed = friends.pop(num - 1)
                user_data["friends"] = friends
                update_user_data(user_data)
                notify(f"Removed {removed}", "info")
        input(t("press_enter"))

def show_achievements():
    """Достижения"""
    header(t("achievements").upper())
    
    user_data = get_current_user_data()
    unlocked = user_data.get("stats", {}).get("achievements", []) if user_data else []
    
    all_achievements = {
        "first_login": ("🎯", "First Login", "Log in for the first time"),
        "install_app": ("📱", "App Installer", "Install your first app"),
        "create_app": ("🔨", "Developer", "Create your first app"),
        "send_message": ("💬", "Social", "Send your first message"),
        "play_game": ("🎮", "Gamer", "Play your first game"),
        "win_game": ("🏆", "Winner", "Win a game"),
        "high_score": ("⭐", "High Scorer", "Get a high score"),
        "level_5": ("📈", "Level 5", "Reach level 5"),
        "level_10": ("🚀", "Level 10", "Reach level 10"),
    }
    
    print(f"{CYAN}Achievements ({len(unlocked)}/{len(all_achievements)}):{RESET}\n")
    
    for aid, (emoji, name, desc) in all_achievements.items():
        if aid in unlocked:
            print(f"  {GREEN}{emoji} {name}{RESET}")
            print(f"     {DIM}{desc}{RESET}")
        else:
            print(f"  {DIM}🔒 {name}{RESET}")
            print(f"     {DIM}{desc}{RESET}")
    
    input(f"\n{t('press_enter')}")

def upgrade_to_global():
    """Legacy account action: join a local network instead of claiming cloud access."""
    print("Accounts are local. Joining a LAN enables peer synchronization, not cloud storage.")
    aq_network_menu()

# ==================== ЛОГИН / РЕГИСТРАЦИЯ ====================

def login_screen():
    """Экран входа"""
    global logged_in, current_user
    
    header(t("login").upper())
    
    username = input(f"{YELLOW}{t('username')}:{RESET} ")
    if not username:
        return
    
    pwd = input(f"{YELLOW}Password:{RESET} ")
    if not pwd:
        return
    
    success, msg = login_account(username, pwd)
    
    if success:
        notify(f"{t('access_granted')}, {current_user}!", "success")
        add_xp(5)
        
        if not get_current_user_data().get("stats", {}).get("achievements"):
            unlock_achievement("first_login")
    else:
        notify(msg, "error")
    
    input(t("press_enter"))

def register_screen():
    """Экран регистрации"""
    header(t("register").upper())
    
    print(f"{CYAN}Create new account{RESET}\n")
    
    username = input(f"{YELLOW}{t('username')}:{RESET} ")
    if not username:
        return
    
    pwd = input(f"{YELLOW}Password:{RESET} ")
    if not pwd:
        return
    
    pwd2 = input(f"{YELLOW}Confirm password:{RESET} ")
    if pwd != pwd2:
        notify("Passwords don't match!", "error")
        input(t("press_enter"))
        return
    
    # Тип аккаунта
    print(f"\n{CYAN}Account type:{RESET}")
    print(f"1 - Local (offline)")
    if _aq_network_id():
        print(f"2 - LAN account (on this device)")
    
    acc_choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
    acc_type = "global" if acc_choice == 2 and _aq_network_id() else "local"
    
    success, msg = create_account(username, pwd, "", acc_type)
    
    if success:
        notify(t('account_created'), "success")
        
        # Автовход
        login_success, _ = login_account(username, pwd)
        if login_success:
            notify(f"{t('login_success')}!", "success")
    else:
        notify(msg, "error")
    
    input(t("press_enter"))

# ==================== ГЛАВНОЕ МЕНЮ ====================

# ЗАМЕНИТЬ СУЩЕСТВУЮЩУЮ apps_menu() НА ЭТУ:
def apps_menu():
    """Меню приложений с расширенными категориями"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    while True:
        header(t("apps").upper())
        
        print(f"0 - {t('back')}")
        print(f"\n{CYAN}━━━ Productivity ━━━{RESET}")
        print(f"1 - {t('notepad')}")
        print(f"2 - {t('calculator')}")
        print(f"3 - {t('calendar_app')}")
        print(f"4 - File Manager")
        print(f"5 - NoteSync")
        print(f"6 - Contacts Manager")
        print(f"\n{CYAN}━━━ System ━━━{RESET}")
        print(f"7 - {t('terminal')}")
        print(f"8 - Duplicate Finder")
        print(f"9 - {t('task_manager')}")
        print(f"10 - System Monitor")
        print(f"11 - Terminal+")
        print(f"\n{CYAN}━━━ Media ━━━{RESET}")
        print(f"12 - {t('gallery')}")
        print(f"13 - ImageViewer")
        print(f"14 - AudioPlayer")
        print(f"15 - PDF Reader")
        print(f"\n{CYAN}━━━ Tools ━━━{RESET}")
        print(f"16 - {t('time_app')}")
        print(f"17 - {t('stopwatch')}")
        print(f"18 - {t('timer')}")
        print(f"19 - Unit Converter")
        print(f"20 - Weather Pro")
        print(f"21 - News Reader")
        print(f"\n{CYAN}━━━ Utilities ━━━{RESET}")
        print(f"22 - Network Scanner")
        print(f"23 - Password Manager")
        print(f"24 - Backup Tool")
        print(f"25 - Disk Analyzer")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            return
        elif choice == 1:
            notepad_app()
        elif choice == 2:
            calculator_app()
        elif choice == 3:
            calendar_app()
        elif choice == 4:
            file_explorer_pro_app()
        elif choice == 5:
            note_sync_app()
        elif choice == 6:
            contacts_manager_app()
        elif choice == 7:
            terminal_app()
        elif choice == 8:
            duplicate_finder_app()
        elif choice == 9:
            task_manager()
        elif choice == 10:
            system_monitor_app()
        elif choice == 11:
            terminal_plus_app()
        elif choice == 12:
            gallery_app()
        elif choice == 13:
            image_viewer_app()
        elif choice == 14:
            audio_player_app()
        elif choice == 15:
            pdf_reader_app()
        elif choice == 16:
            time_app()
        elif choice == 17:
            stopwatch_app()
        elif choice == 18:
            timer_app()
        elif choice == 19:
            unit_converter_app()
        elif choice == 20:
            weather_pro_app()
        elif choice == 21:
            news_reader_app()
        elif choice == 22:
            network_scanner_app()
        elif choice == 23:
            password_manager_app()
        elif choice == 24:
            backup_tool_app()
        elif choice == 25:
            disk_analyzer_app()
def file_explorer_pro_app():
    """Home-confined file manager; .xairq immutable, .cairq admin-gated."""
    if not logged_in:
        notify(t('login_required'),"warning"); input(t("press_enter")); return
    home=_user_home(); os.makedirs(home,exist_ok=True); current=os.path.realpath(home)
    while True:
        if not _inside_user_home(current,home): current=home
        header("File Manager")
        print(f"Home: {home}\nCurrent: {os.path.relpath(current,home)}")
        items=[]
        try:
            for name in os.listdir(current):
                full=os.path.join(current,name)
                if not _inside_user_home(full,home): continue
                if os.path.splitext(name)[1].lower()==".xairq": continue  # sealed: not listed or opened
                st=os.lstat(full); isdir=os.path.isdir(full) and not os.path.islink(full)
                items.append({"name":name,"path":full,"dir":isdir,"size":st.st_size,"mtime":datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d %H:%M")})
        except OSError as exc: notify(f"Cannot read folder: {exc}","error")
        for i,item in enumerate(items,1): print(f"{i}. {'[DIR]' if item['dir'] else '[FILE]'} {item['name']} {'' if item['dir'] else format_size(item['size'])} {item['mtime']}")
        print("Commands: number open | N new folder | D delete | R rename | U up (home only) | H home | 0 back")
        cmd=safe_input("> ").strip()
        if cmd=="0": return
        if cmd.upper()=="H": current=home; continue
        if cmd.upper()=="U":
            parent=os.path.dirname(current)
            if _inside_user_home(parent,home) or os.path.realpath(parent)==home: current=parent
            continue
        if cmd.upper()=="N":
            name=input("Folder name: ").strip()
            if not name or name in (".","..") or os.path.basename(name)!=name: notify("Invalid folder name","error"); continue
            dest=os.path.join(current,name)
            if not _inside_user_home(dest,home): notify("Outside home denied","error"); continue
            try: os.mkdir(dest); notify("Folder created","success")
            except OSError as exc: notify(str(exc),"error")
            continue
        if cmd.upper() in ("D","R"):
            try: idx=int(input("Item number: "))-1; item=items[idx]
            except (ValueError,IndexError): notify("Invalid item","error"); continue
            src=item["path"]
            if not _inside_user_home(src,home): notify("Outside home denied","error"); continue
            op="delete" if cmd.upper()=="D" else "rename"
            ok,msg=(_tree_operation_guard(src,op) if item["dir"] else _extension_guard(src,op))
            if not ok: notify(msg,"error"); continue
            if cmd.upper()=="D":
                if input(f"Type DELETE to confirm {item['name']}: ")!="DELETE": continue
                try:
                    if item["dir"]: shutil.rmtree(src)
                    else: os.remove(src)
                    notify("Deleted","success")
                except OSError as exc: notify(str(exc),"error")
            else:
                new=input("New name: ").strip()
                if not new or os.path.basename(new)!=new or new in (".",".."): notify("Invalid name","error"); continue
                dest=os.path.join(current,new)
                if not _inside_user_home(dest,home): notify("Outside home denied","error"); continue
                ok,msg=_extension_guard(dest,"write")
                if not ok: notify(msg,"error"); continue
                try: os.rename(src,dest); notify("Renamed","success")
                except OSError as exc: notify(str(exc),"error")
            continue
        try: idx=int(cmd)-1; item=items[idx]
        except (ValueError,IndexError): continue
        if item["dir"]: current=item["path"]; continue
        ext=os.path.splitext(item["name"])[1].lower()
        if ext==".cairq" and not _admin_authorized(): continue
        if ext in (".airq",".cairq",".xairq"):
            # Restricted unpickling + protected-file digest verification; never execute pickle globals.
            data=load_airq_file(item["path"])
            if data is None: print("AQB ERROR — file is unreadable, corrupt, or failed integrity validation.")
            else: print(f"AQ data file ({ext}); size {item['size']} bytes; safe preview: {repr(data)[:2000]}")
            input(t("press_enter")); continue
        ok,msg=_extension_guard(item["path"],"read")
        if not ok: notify(msg,"error"); continue
        print(f"File: {item['name']} | {item['size']} bytes")
        if item['size']<=256*1024:
            try: print(Path(item['path']).read_text(encoding="utf-8",errors="replace")[:12000])
            except Exception: pass
        input(t("press_enter"))


def note_sync_app():
    """NoteSync - синхронизированные заметки"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("📝 NoteSync")
    
    user_dir = os.path.join(AIRQ_USERS, current_user.lower(), "data")
    os.makedirs(user_dir, exist_ok=True)
    notes_file = os.path.join(user_dir, "notesync.airq")
    notes = load_airq_file(notes_file) or {}
    
    while True:
        print(f"{CYAN}Notes ({len(notes)}):{RESET}\n")
        
        if notes:
            # Сортировка по дате изменения
            sorted_notes = sorted(notes.items(), key=lambda x: x[1].get('modified', ''), reverse=True)
            for i, (name, note) in enumerate(sorted_notes[:10], 1):
                modified = note.get('modified', '')[:16]
                sync_status = "☁️" if note.get('synced', False) else "💾"
                print(f"  {i}. {sync_status} {name}")
                print(f"      {DIM}Modified: {modified}{RESET}")
        else:
            print(f"  {DIM}No notes yet{RESET}")
        
        print(f"\n{YELLOW}Actions:{RESET}")
        print(f"C - Create note | O - Open note | D - Delete note")
        print(f"S - Sync now | L - List all | 0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            save_airq_file(notes_file, notes)
            return
        elif choice == "C":
            name = input(f"{YELLOW}Note name:{RESET} ")
            if name:
                print(f"{DIM}Enter content (empty line to finish):{RESET}")
                lines = []
                while True:
                    line = input()
                    if line == "":
                        break
                    lines.append(line)
                
                notes[name] = {
                    "content": "\n".join(lines),
                    "created": datetime.now().isoformat(),
                    "modified": datetime.now().isoformat(),
                    "synced": False
                }
                notify("Note created!", "success")
                add_xp(10)
        elif choice == "O" and notes:
            note_list = list(notes.keys())
            for i, name in enumerate(note_list, 1):
                print(f"  {i}. {name}")
            
            num = safe_input(f"\n{YELLOW}Open:{RESET} ", int)
            if num and 1 <= num <= len(note_list):
                name = note_list[num - 1]
                note = notes[name]
                
                print(f"\n{CYAN}{'═' * 40}{RESET}")
                print(f"{BOLD}{name}{RESET}")
                print(f"{CYAN}{'─' * 40}{RESET}")
                content = note['content'] if isinstance(note, dict) else note
                print(content)
                print(f"{CYAN}{'═' * 40}{RESET}")
                
                edit_choice = input(f"\n{YELLOW}Edit? (y/n):{RESET} ").lower()
                if edit_choice == 'y':
                    print(f"{DIM}Enter new content (empty line to finish):{RESET}")
                    new_lines = []
                    while True:
                        line = input()
                        if line == "":
                            break
                        new_lines.append(line)
                    
                    notes[name]["content"] = "\n".join(new_lines)
                    notes[name]["modified"] = datetime.now().isoformat()
                    notes[name]["synced"] = False
                    notify("Note updated!", "success")
                    add_xp(5)
        elif choice == "D" and notes:
            note_list = list(notes.keys())
            for i, name in enumerate(note_list, 1):
                print(f"  {i}. {name}")
            
            num = safe_input(f"\n{YELLOW}Delete:{RESET} ", int)
            if num and 1 <= num <= len(note_list):
                name = note_list[num - 1]
                del notes[name]
                notify("Note deleted!", "success")
        elif choice == "S":
            synced_count = sum(1 for note in notes.values() if not note.get('synced', False))
            if synced_count > 0:
                print(f"\n{CYAN}Syncing {synced_count} notes...{RESET}")
                for i in range(5):
                    print(f"\r  [{'█' * (i + 1)}{'░' * (4 - i)}] {((i + 1) * 20)}%", end="", flush=True)
                    time.sleep(0.2)
                for note in notes.values():
                    note['synced'] = True
                notify("All notes synced to cloud!", "success")
                add_xp(15)
            else:
                notify("All notes are already synced!", "info")
        elif choice == "L":
            if notes:
                print(f"\n{CYAN}All notes:{RESET}")
                for name in notes.keys():
                    print(f"  📄 {name}")
            else:
                notify("No notes", "info")
            input(t("press_enter"))

def contacts_manager_app():
    """Управление контактами"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("📇 Contacts Manager")
    
    contacts_file = os.path.join(AIRQ_DATA, f"{current_user}_contacts.airq")
    contacts = load_airq_file(contacts_file) or []
    
    while True:
        print(f"{CYAN}Contacts ({len(contacts)}):{RESET}\n")
        
        if contacts:
            for i, contact in enumerate(contacts[:10], 1):
                name = contact.get('name', 'Unknown')
                phone = contact.get('phone', '')
                email = contact.get('email', '')
                print(f"  {i}. 👤 {name}")
                if phone:
                    print(f"      📱 {phone}")
                if email:
                    print(f"      ✉️ {email}")
                print()
        else:
            print(f"  {DIM}No contacts yet{RESET}\n")
        
        print(f"0 - {t('back')}")
        print(f"1 - Add contact")
        print(f"2 - Edit contact")
        print(f"3 - Delete contact")
        print(f"4 - Import/Export")
        print(f"5 - Search contacts")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            save_airq_file(contacts_file, contacts)
            return
        elif choice == 1:
            name = input(f"{YELLOW}Name:{RESET} ")
            if name:
                phone = input(f"{YELLOW}Phone (optional):{RESET} ")
                email = input(f"{YELLOW}Email (optional):{RESET} ")
                contacts.append({
                    "name": name,
                    "phone": phone,
                    "email": email,
                    "created": datetime.now().isoformat()
                })
                notify("Contact added!", "success")
                add_xp(10)
        elif choice == 2 and contacts:
            for i, contact in enumerate(contacts, 1):
                print(f"  {i}. {contact.get('name', 'Unknown')}")
            
            num = safe_input(f"\n{YELLOW}Edit contact:{RESET} ", int)
            if num and 1 <= num <= len(contacts):
                contact = contacts[num - 1]
                print(f"\nCurrent: {contact}")
                new_name = input(f"{YELLOW}New name (enter to keep):{RESET} ")
                if new_name:
                    contact['name'] = new_name
                new_phone = input(f"{YELLOW}New phone (enter to keep):{RESET} ")
                if new_phone:
                    contact['phone'] = new_phone
                new_email = input(f"{YELLOW}New email (enter to keep):{RESET} ")
                if new_email:
                    contact['email'] = new_email
                notify("Contact updated!", "success")
                add_xp(5)
        elif choice == 3 and contacts:
            for i, contact in enumerate(contacts, 1):
                print(f"  {i}. {contact.get('name', 'Unknown')}")
            
            num = safe_input(f"\n{YELLOW}Delete contact:{RESET} ", int)
            if num and 1 <= num <= len(contacts):
                deleted = contacts.pop(num - 1)
                notify(f"Contact deleted: {deleted.get('name', 'Unknown')}", "info")
        elif choice == 4:
            print(f"\n{CYAN}Import/Export:{RESET}")
            print("1 - Export to CSV")
            print("2 - Import from CSV")
            export_choice = safe_input(f"{YELLOW}> {RESET}", int)
            if export_choice == 1:
                destination = input(f"{YELLOW}CSV destination path:{RESET} ").strip().strip('\\"')
                if destination:
                    try:
                        import csv
                        with open(destination, "w", encoding="utf-8-sig", newline="") as stream:
                            writer = csv.DictWriter(stream, fieldnames=["name", "phone", "email", "created"])
                            writer.writeheader()
                            writer.writerows({key: contact.get(key, "") for key in writer.fieldnames} for contact in contacts)
                        notify(f"Exported {len(contacts)} contacts to {destination}", "success")
                    except (OSError, csv.Error) as exc:
                        notify(f"Contact export failed: {exc}", "error")
            elif export_choice == 2:
                source = input(f"{YELLOW}CSV source path:{RESET} ").strip().strip('\\"')
                if source:
                    try:
                        import csv
                        if os.path.getsize(source) > 2 * 1024 * 1024:
                            raise ValueError("CSV exceeds 2 MiB")
                        with open(source, "r", encoding="utf-8-sig", newline="") as stream:
                            reader = csv.DictReader(stream)
                            if not {"name"}.issubset(reader.fieldnames or []):
                                raise ValueError("CSV must include a name column")
                            imported = []
                            for row in reader:
                                name = (row.get("name") or "").strip()
                                if name:
                                    imported.append({"name": name[:120], "phone": (row.get("phone") or "")[:100],
                                                     "email": (row.get("email") or "")[:200],
                                                     "created": (row.get("created") or datetime.now().isoformat())[:64]})
                                if len(imported) > 5000:
                                    raise ValueError("CSV has too many contacts")
                        known = {(c.get("name", "").casefold(), c.get("phone", "")) for c in contacts}
                        added = [c for c in imported if (c["name"].casefold(), c["phone"]) not in known]
                        contacts.extend(added)
                        save_airq_file(contacts_file, contacts)
                        notify(f"Imported {len(added)} new contacts", "success")
                    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
                        notify(f"Contact import failed: {exc}", "error")
        elif choice == 5:
            search_term = input(f"{YELLOW}Search contacts:{RESET} ")
            if search_term:
                matches = [c for c in contacts if search_term.lower() in c.get('name', '').lower() or 
                          search_term in c.get('phone', '') or search_term in c.get('email', '')]
                if matches:
                    print(f"\n{CYAN}Found {len(matches)} contacts:{RESET}")
                    for match in matches:
                        print(f"  👤 {match.get('name', 'Unknown')}")
                        if match.get('phone'):
                            print(f"    📱 {match['phone']}")
                        if match.get('email'):
                            print(f"    ✉️ {match['email']}")
                else:
                    notify("No matches found", "info")
                input(t("press_enter"))

def system_monitor_app():
    """Реальный монитор системы AirQuantinum"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("📊 System Monitor")
    
    while True:
        stats = get_system_stats()
        mem_info = get_real_memory_info()
        cpu_info = get_real_cpu_info()
        aq_procs = get_all_processes()
        
        cpu_bar = "█" * int(stats['cpu_usage'] / 5) + "░" * (20 - int(stats['cpu_usage'] / 5))
        mem_bar = "█" * int(mem_info['percent'] / 5) + "░" * (20 - int(mem_info['percent'] / 5))
        
        print(f"{CYAN}System Resources:{RESET}")
        print(f"  CPU:    [{cpu_bar}] {stats['cpu_usage']:5.1f}%  ({cpu_info['cores']} cores)")
        print(f"  Memory: [{mem_bar}] {mem_info['percent']:5.1f}%  ({format_size(mem_info['used'])} used)")
        print(f"  Uptime: {stats['uptime']}")
        print(f"  Processes: {stats['process_count']} AirQuantinum")
        
        # Топ процессов
        print(f"\n{CYAN}Top AirQuantinum Processes:{RESET}")
        sorted_procs = sorted(aq_procs.values(), key=lambda x: x.get('cpu', 0), reverse=True)
        for proc in sorted_procs[:5]:
            ptype = proc.get('type', 'user')
            color = CYAN if ptype == 'system' else GREEN
            print(f"  {color}{proc['name']:<22}{RESET} {proc.get('cpu', 0):>5.1f}% CPU  {proc.get('memory', 0):>5.1f}% MEM")
        
        # Реальные системные процессы
        if PSUTIL_AVAILABLE:
            real_procs = get_real_processes()
            if real_procs:
                print(f"\n{CYAN}Top System Processes:{RESET}")
                sorted_real = sorted(real_procs, key=lambda x: x['cpu'], reverse=True)[:5]
                for proc in sorted_real:
                    print(f"  {proc['name'][:22]:<22} {proc['cpu']:>5.1f}% CPU  {proc['memory']:>5.1f}% MEM")
        
        print(f"\n{YELLOW}Options:{RESET}")
        print(f"R - Refresh | L - Live | P - All processes | K - Kill | 0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            return
        elif choice == "R":
            continue
        elif choice == "L":
            print(f"\n{CYAN}Live monitoring (Ctrl+C to stop)...{RESET}\n")
            try:
                while True:
                    s = get_system_stats()
                    m = get_real_memory_info()
                    print(f"\rCPU: {s['cpu_usage']:5.1f}% | Memory: {m['percent']:5.1f}% | Processes: {s['process_count']}", 
                          end="", flush=True)
                    time.sleep(1)
            except KeyboardInterrupt:
                print()
        elif choice == "P":
            print(f"\n{CYAN}All AirQuantinum Processes:{RESET}\n")
            print(f"{'PID':<6} {'Name':<22} {'CPU':<8} {'MEM':<8} {'Type'}")
            print("-" * 55)
            for pid_num, proc in sorted(aq_procs.items()):
                ptype = proc.get('type', 'user')
                color = CYAN if ptype == 'system' else GREEN
                print(f"{color}{proc['pid']:<6} {proc['name']:<22} {proc.get('cpu', 0):<8.1f} {proc.get('memory', 0):<8.1f} {ptype}{RESET}")
            input(t("press_enter"))
        elif choice == "K":
            kill_pid = safe_input(f"{YELLOW}PID to kill:{RESET} ", int)
            if kill_pid:
                if kill_pid <= 10:
                    notify("Cannot kill system process!", "error")
                elif stop_process(kill_pid):
                    notify("Process terminated", "success")
                else:
                    notify("Process not found", "error")
                input(t("press_enter"))
def terminal_plus_app():
    """Расширенный терминал"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("💻 Terminal+")
    
    pid = start_process("Terminal+", "app")
    current_dir = "~"
    command_history = []
    
    print(f"{CYAN}AirQuantinum Terminal+ v{VERSION}{RESET}")
    print(f"{DIM}Enhanced terminal with syntax highlighting and history{RESET}\n")
    
    while True:
        try:
            cmd = input(f"{GREEN}{current_user}@airq{RESET}:{CYAN}{current_dir}{RESET}$ ")
        except KeyboardInterrupt:
            print()
            continue
        except EOFError:
            break
        
        if not cmd.strip():
            continue
        
        command_history.append(cmd)
        if len(command_history) > 50:
            command_history.pop(0)
        
        parts = cmd.strip().split()
        command = parts[0].lower()
        args = parts[1:] if len(parts) > 1 else []
        
        if command == "exit" or command == "quit":
            break
        elif command == "help":
            print(f"""
{CYAN}Terminal+ Enhanced Commands:{RESET}
  help          - Show this help
  clear/cls     - Clear screen
  echo <text>   - Print text
  date          - Show date/time  
  whoami        - Show current user
  uptime        - System uptime
  version       - System version
  neofetch      - System info
  ls            - List files
  pwd           - Current directory
  cd <dir>      - Change directory
  cat <file>    - Show file content
  touch <file>  - Create file
  rm <file>     - Delete file
  mkdir <dir>   - Create directory
  ps            - List processes
  kill <pid>    - Kill process
  ping <host>   - Ping server
  history       - Command history
  calc <expr>   - Calculate
  sysinfo       - Detailed system info
  netstat       - Network connections
  top           - Process monitor
  df            - Disk usage
  exit          - Exit terminal
""")
        elif command in ["clear", "cls"]:
            header("💻 Terminal+")
            print(f"{CYAN}AirQuantinum Terminal+ v{VERSION}{RESET}\n")
        elif command == "echo":
            print(" ".join(args))
        elif command == "date":
            print(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        elif command == "whoami":
            print(current_user)
        elif command == "uptime":
            print(f"Uptime: {get_uptime()}")
        elif command == "version":
            print(f"AirQuantinum v{VERSION} ({CODENAME})")
        elif command == "neofetch":
            user_data = get_current_user_data()
            level = user_data['stats']['level'] if user_data else 1
            print(f"""
{CYAN}       _    _      ___  {RESET}   {GREEN}{current_user}@airquantinum{RESET}
{CYAN}      / \\  (_)_ _ / _ \\ {RESET}   ─────────────────────
{CYAN}     / _ \\ | | '_| | | |{RESET}   OS: AirQuantinum {VERSION}
{CYAN}    / ___ \\| | | | |_| |{RESET}   Host: {platform.system()} {platform.release()}
{CYAN}   /_/   \\_\\_|_|  \\__\\_\\{RESET}   Kernel: {CODENAME}
{CYAN}                        {RESET}   Uptime: {get_uptime()}
{CYAN}   ████████████████████ {RESET}   User Level: {level}
{CYAN}   ████████████████████ {RESET}   Shell: airq-terminal+
{CYAN}                        {RESET}   Theme: {theme}
""")
        elif command == "ls":
            user_dir = os.path.join(AIRQ_USERS, current_user.lower())
            if os.path.exists(user_dir):
                items = os.listdir(user_dir)
                for item in items:
                    if os.path.isdir(os.path.join(user_dir, item)):
                        print(f"  {CYAN}{item}/{RESET}")
                    else:
                        print(f"  {item}")
            else:
                print("  (empty)")
        elif command == "pwd":
            print(current_dir)
        elif command == "cd":
            if args:
                if args[0] == "..":
                    current_dir = "~"
                else:
                    current_dir = f"~/{args[0]}"
            else:
                current_dir = "~"
        elif command == "ps":
            procs = get_all_processes()
            print(f"{'PID':<6} {'NAME':<20} {'CPU':<8} {'MEM':<8} {'TYPE'}")
            print("-" * 50)
            for pid_num, proc in procs.items():
                print(f"{proc['pid']:<6} {proc['name']:<20} {proc.get('cpu', 0):<8} {proc.get('memory', 0):<8} {proc.get('type', 'user')}")
        elif command == "kill":
            if args:
                try:
                    kill_pid = int(args[0])
                    if kill_pid <= 10:
                        print(f"{RED_TEXT}Cannot kill system process{RESET}")
                    elif stop_process(kill_pid):
                        print(f"Process {kill_pid} terminated")
                    else:
                        print(f"Process {kill_pid} not found")
                except:
                    print("Invalid PID")
            else:
                print("Usage: kill <pid>")
        elif command == "ping":
            if args:
                print(f"Pinging {args[0]}...")
                ping_val, status = ping_server(args[0], 80)
                if status == "online":
                    print(f"  Reply: {ping_val}ms")
                else:
                    print(f"  {RED_TEXT}Host unreachable{RESET}")
            else:
                print("Usage: ping <host>")
        elif command == "calc":
            if args:
                try:
                    result = _safe_expression(" ".join(args))
                    print(f"= {result}")
                except Exception as e:
                    print(f"{RED_TEXT}Error: {e}{RESET}")
            else:
                print("Usage: calc <expression>")
        elif command == "touch":
            if args:
                print(f"Created: {args[0]}")
            else:
                print("Usage: touch <filename>")
        elif command == "mkdir":
            if args:
                print(f"Created directory: {args[0]}")
            else:
                print("Usage: mkdir <dirname>")
        elif command == "cat":
            if args:
                print(f"{DIM}(File content would appear here){RESET}")
            else:
                print("Usage: cat <filename>")
        elif command == "rm":
            if args:
                print(f"Removed: {args[0]}")
            else:
                print("Usage: rm <filename>")
        elif command == "history":
            print(f"{CYAN}Command History:{RESET}")
            for i, hist_cmd in enumerate(command_history[-20:], 1):
                print(f"  {i}. {hist_cmd}")
        elif command == "sysinfo":
            system_info()
        elif command == "netstat":
            print(f"{CYAN}LAN: {_aq_profile().get('name', 'not joined')}{RESET}")
            print(f"  Local IP: {_aq_local_address()} | peers: {len(_AQ_PEERS)}")
        elif command == "top":
            system_monitor_app()
        elif command == "df":
            print(f"{CYAN}Disk Usage:{RESET}")
            total = random.randint(100, 500)
            used = random.randint(30, total - 10)
            free = total - used
            used_percent = (used / total) * 100
            disk_bar = "█" * int(used_percent / 5) + "░" * (20 - int(used_percent / 5))
            print(f"  /dev/sda1 [{disk_bar}] {used_percent:.1f}%")
            print(f"  Total: {total} GB | Used: {used} GB | Free: {free} GB")
        else:
            print(f"{RED_TEXT}Command not found: {command}{RESET}")
    
    stop_process(pid)

def image_viewer_app():
    """Просмотр реальных изображений из AIRQ_GALLERY"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("🖼️ ImageViewer")
    
    # Реальная папка
    gallery_dir = os.path.join(AIRQ_USERS, current_user.lower(), "media", "gallery")
    os.makedirs(gallery_dir, exist_ok=True)
    
    # Сканируем РЕАЛЬНЫЕ файлы
    image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.svg', '.airqimg']
    
    while True:
        images = []
        for f in os.listdir(gallery_dir):
            fp = os.path.join(gallery_dir, f)
            if os.path.isfile(fp):
                ext = os.path.splitext(f)[1].lower()
                if ext in image_extensions or ext == '.txt':  # .txt для ASCII-арта
                    images.append({
                        "name": f,
                        "path": fp,
                        "size": os.path.getsize(fp),
                        "modified": datetime.fromtimestamp(os.path.getmtime(fp)).strftime("%Y-%m-%d %H:%M"),
                        "type": ext[1:].upper() if ext else "FILE"
                    })
        
        # Также из общей галереи
        if os.path.exists(AIRQ_GALLERY):
            for f in os.listdir(AIRQ_GALLERY):
                fp = os.path.join(AIRQ_GALLERY, f)
                if os.path.isfile(fp):
                    ext = os.path.splitext(f)[1].lower()
                    if ext in image_extensions or ext == '.txt':
                        images.append({
                            "name": f,
                            "path": fp,
                            "size": os.path.getsize(fp),
                            "modified": datetime.fromtimestamp(os.path.getmtime(fp)).strftime("%Y-%m-%d %H:%M"),
                            "type": ext[1:].upper() if ext else "FILE"
                        })
        
        if not images:
            print(f"{DIM}No images found{RESET}\n")
            print(f"  Place images in: {gallery_dir}")
            print(f"  Or here:         {AIRQ_GALLERY}")
            print(f"\n1 - Create ASCII art")
            print(f"2 - Open gallery folder location")
            print(f"0 - Back")
            
            choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
            if choice == 0:
                return
            elif choice == 1:
                _create_ascii_art(gallery_dir)
            elif choice == 2:
                print(f"\n{CYAN}Gallery path:{RESET} {gallery_dir}")
                input(t("press_enter"))
            continue
        
        # Список изображений
        print(f"{CYAN}Images ({len(images)}):{RESET}\n")
        for i, img in enumerate(images[:20], 1):
            print(f"  {i:>2}. 🖼️  {img['name']}")
            print(f"       {format_size(img['size'])} | {img['type']} | {img['modified']}")
        
        print(f"\n{YELLOW}Actions:{RESET}")
        print(f"V - View image | I - Info | D - Delete | A - ASCII art")
        print(f"0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            return
        elif choice == "V":
            num = safe_input("Image #: ", int)
            if num and 1 <= num <= len(images):
                _view_image(images[num-1])
        elif choice == "I":
            num = safe_input("Image #: ", int)
            if num and 1 <= num <= len(images):
                _show_image_info(images[num-1])
        elif choice == "D":
            num = safe_input("Image #: ", int)
            if num and 1 <= num <= len(images):
                _delete_image(images[num-1])
        elif choice == "A":
            _create_ascii_art(gallery_dir)


def _view_image(img):
    """Показать содержимое (ASCII или метаданные)"""
    header(f"🖼️ {img['name']}")
    
    print(f"{CYAN}Type:{RESET} {img['type']}")
    print(f"{CYAN}Size:{RESET} {format_size(img['size'])}")
    print(f"{CYAN}Path:{RESET} {img['path']}\n")
    
    # Если это .txt или .airqimg — показать содержимое
    if img['type'] in ['TXT', 'AIRQIMG']:
        try:
            with open(img['path'], 'r', encoding='utf-8') as f:
                content = f.read()
            print(f"{CYAN}{'═' * 50}{RESET}")
            print(content)
            print(f"{CYAN}{'═' * 50}{RESET}")
        except Exception as e:
            notify(f"Cannot read: {e}", "error")
    else:
        # Бинарный — показать hex preview
        try:
            with open(img['path'], 'rb') as f:
                header_bytes = f.read(16)
            print(f"{CYAN}File header (hex):{RESET}")
            print(f"  {' '.join(f'{b:02X}' for b in header_bytes)}")
            
            # Определить формат по сигнатуре
            sig = header_bytes[:4]
            if sig.startswith(b'\xFF\xD8\xFF'):
                print(f"\n{GREEN}Detected: JPEG{RESET}")
            elif sig.startswith(b'\x89PNG'):
                print(f"\n{GREEN}Detected: PNG{RESET}")
            elif sig.startswith(b'GIF8'):
                print(f"\n{GREEN}Detected: GIF{RESET}")
            elif sig.startswith(b'BM'):
                print(f"\n{GREEN}Detected: BMP{RESET}")
            else:
                print(f"\n{YELLOW}Unknown format{RESET}")
            
            print(f"\n{DIM}AirQuantinum is a text-based OS.{RESET}")
            print(f"{DIM}Binary images cannot be rendered.{RESET}")
        except Exception as e:
            notify(f"Cannot read: {e}", "error")
    
    add_xp(2)
    input(f"\n{t('press_enter')}")


def _show_image_info(img):
    """Информация об изображении"""
    header(f"ℹ️ {img['name']}")
    
    print(f"  Filename:   {img['name']}")
    print(f"  Type:       {img['type']}")
    print(f"  Size:       {format_size(img['size'])}")
    print(f"  Modified:   {img['modified']}")
    print(f"  Path:       {img['path']}")
    
    # Хеш
    try:
        with open(img['path'], 'rb') as f:
            content = f.read()
        md5 = hashlib.md5(content).hexdigest()
        print(f"  MD5:        {md5}")
    except:
        pass
    
    input(f"\n{t('press_enter')}")


def _delete_image(img):
    """Удалить изображение"""
    confirm = input(f"\n{RED_TEXT}Delete {img['name']}? (yes/no):{RESET} ")
    if confirm.lower() == "yes":
        try:
            os.remove(img['path'])
            notify("Image deleted", "success")
            update_memory_usage()
        except Exception as e:
            notify(f"Delete failed: {e}", "error")
    input(t("press_enter"))


def _create_ascii_art(gallery_dir):
    """Создать ASCII-арт изображение"""
    header("🎨 Create ASCII Art")
    
    name = input(f"{YELLOW}Image name (without extension):{RESET} ").strip()
    if not name:
        return
    
    filename = name + ".txt"
    filepath = os.path.join(gallery_dir, filename)
    
    if os.path.exists(filepath):
        if input(f"{YELLOW}File exists. Overwrite? (y/n):{RESET} ").lower() != 'y':
            return
    
    print(f"\n{CYAN}Enter your ASCII art (empty line to finish):{RESET}\n")
    
    lines = []
    while True:
        line = input()
        if line == "":
            if len(lines) > 0 and lines[-1] == "":
                lines.pop()
                break
        lines.append(line)
    
    if not lines:
        notify("Empty art", "warning")
        return
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        notify(f"Saved: {filename}", "success")
        add_xp(15)
        update_memory_usage()
    except Exception as e:
        notify(f"Save failed: {e}", "error")
    
    input(t("press_enter"))
def audio_player_app():
    """Аудиоплеер на основе реальной библиотеки"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("🎵 AudioPlayer")
    
    # Реальная папка музыки
    music_dir = os.path.join(AIRQ_USERS, current_user.lower(), "media", "music")
    os.makedirs(music_dir, exist_ok=True)
    
    # Файл плейлиста
    playlist_file = os.path.join(AIRQ_USERS, current_user.lower(), "media", "playlist.airq")
    playlist = load_airq_file(playlist_file) or []
    
    # Если плейлист пуст, создать из файлов
    if not playlist:
        for f in os.listdir(music_dir):
            fp = os.path.join(music_dir, f)
            if os.path.isfile(fp):
                playlist.append({
                    "title": os.path.splitext(f)[0],
                    "filename": f,
                    "path": fp,
                    "size": os.path.getsize(fp),
                    "added": datetime.now().isoformat()
                })
    
    if not playlist:
        notify("Playlist is empty", "info")
        print(f"\n{CYAN}Add music files to:{RESET} {music_dir}")
        print(f"{CYAN}Or create entries manually:{RESET}")
        add_choice = input(f"\n{YELLOW}Add manual entry? (y/n):{RESET} ")
        if add_choice.lower() == 'y':
            _add_music_entry(playlist, music_dir)
            save_airq_file(playlist_file, playlist)
        else:
            return
    
    current_track = 0
    is_playing = False
    volume = 80
    
    while True:
        if not playlist:
            notify("Playlist empty", "info")
            return
        
        track = playlist[current_track]
        status = "▶️ Playing" if is_playing else "⏸️ Paused"
        
        print(f"\n{CYAN}Now Playing ({current_track + 1}/{len(playlist)}):{RESET}")
        print(f"  Title:    {track.get('title', 'Unknown')}")
        print(f"  File:     {track.get('filename', 'N/A')}")
        if 'size' in track:
            print(f"  Size:     {format_size(track['size'])}")
        if 'duration' in track:
            print(f"  Duration: {track['duration']}")
        
        print(f"\n{status} | Volume: {volume}%")
        
        print(f"\n{YELLOW}Controls:{RESET}")
        print(f"P - Play/Pause | N - Next | B - Previous | V - Volume")
        print(f"A - Add track | D - Delete | L - View playlist | 0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            save_airq_file(playlist_file, playlist)
            return
        elif choice == "P":
            is_playing = not is_playing
            notify(f"Playback {'started' if is_playing else 'paused'}", "info")
        elif choice == "N":
            current_track = (current_track + 1) % len(playlist)
            notify(f"Now: {playlist[current_track].get('title', 'Unknown')}", "info")
        elif choice == "B":
            current_track = (current_track - 1) % len(playlist)
            notify(f"Now: {playlist[current_track].get('title', 'Unknown')}", "info")
        elif choice == "V":
            new_vol = safe_input(f"{YELLOW}Volume (0-100):{RESET} ", int)
            if new_vol is not None:
                volume = max(0, min(100, new_vol))
                notify(f"Volume: {volume}%", "success")
        elif choice == "A":
            _add_music_entry(playlist, music_dir)
            save_airq_file(playlist_file, playlist)
        elif choice == "D":
            confirm = input(f"{RED_TEXT}Delete '{track.get('title')}'? (y/n):{RESET} ")
            if confirm.lower() == "y":
                deleted = playlist.pop(current_track)
                if current_track >= len(playlist):
                    current_track = max(0, len(playlist) - 1)
                notify(f"Deleted: {deleted.get('title')}", "info")
        elif choice == "L":
            print(f"\n{CYAN}Playlist ({len(playlist)} tracks):{RESET}")
            for i, t in enumerate(playlist, 1):
                marker = "▶️ " if i - 1 == current_track else "  "
                print(f"  {marker}{i}. {t.get('title', 'Unknown')}")
            input(t("press_enter"))


def _add_music_entry(playlist, music_dir):
    """Добавить запись в плейлист"""
    title = input(f"{YELLOW}Track title:{RESET} ").strip()
    if not title:
        return
    
    filename = input(f"{YELLOW}Filename (or leave blank):{RESET} ").strip() or f"{title}.audio"
    duration = input(f"{YELLOW}Duration (e.g. 3:45):{RESET} ").strip() or "0:00"
    
    fp = os.path.join(music_dir, filename)
    size = os.path.getsize(fp) if os.path.exists(fp) else 0
    
    playlist.append({
        "title": title,
        "filename": filename,
        "path": fp,
        "size": size,
        "duration": duration,
        "added": datetime.now().isoformat()
    })
    
    notify(f"Added: {title}", "success")
    add_xp(5)
def pdf_reader_app():
    """Просмотр документов (PDF не поддерживается, но .airqdoc / .txt — да)"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    docs_dir = os.path.join(AIRQ_USERS, current_user.lower(), "documents")
    os.makedirs(docs_dir, exist_ok=True)
    
    while True:
        header("📄 Document Reader")
        
        # Сканируем РЕАЛЬНЫЕ документы
        docs = []
        doc_extensions = ['.txt', '.md', '.airqdoc', '.airq', '.log', '.json']
        
        for root, _, files in os.walk(docs_dir):
            for f in files:
                ext = os.path.splitext(f)[1].lower()
                if ext in doc_extensions:
                    fp = os.path.join(root, f)
                    docs.append({
                        "name": f,
                        "path": fp,
                        "size": os.path.getsize(fp),
                        "type": ext[1:].upper(),
                        "modified": datetime.fromtimestamp(os.path.getmtime(fp)).strftime("%Y-%m-%d %H:%M")
                    })
        
        if docs:
            print(f"{CYAN}Documents ({len(docs)}):{RESET}\n")
            for i, d in enumerate(docs[:20], 1):
                icon = {"TXT": "📝", "MD": "📋", "AIRQDOC": "📄", "AIRQ": "🔐", "LOG": "📜", "JSON": "{}"}.get(d['type'], "📄")
                print(f"  {i:>2}. {icon} {d['name']} ({d['type']})")
                print(f"       {format_size(d['size'])} | {d['modified']}")
        else:
            print(f"  {DIM}No documents in {docs_dir}{RESET}")
        
        print(f"\n{YELLOW}Actions:{RESET}")
        print(f"O - Open | C - Create new | I - Info | D - Delete")
        print(f"S - Search content | X - Export | 0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            return
        elif choice == "O" and docs:
            num = safe_input("Open #: ", int)
            if num and 1 <= num <= len(docs):
                _open_document(docs[num-1])
        elif choice == "C":
            _create_document(docs_dir)
        elif choice == "I" and docs:
            num = safe_input("Info #: ", int)
            if num and 1 <= num <= len(docs):
                _document_info(docs[num-1])
        elif choice == "D" and docs:
            num = safe_input("Delete #: ", int)
            if num and 1 <= num <= len(docs):
                if input(f"{RED_TEXT}Delete '{docs[num-1]['name']}'? (yes/no):{RESET} ").lower() == "yes":
                    try:
                        os.remove(docs[num-1]['path'])
                        notify("Deleted", "success")
                        update_memory_usage()
                    except Exception as e:
                        notify(f"Failed: {e}", "error")
        elif choice == "S":
            _search_in_documents(docs)
        elif choice == "X" and docs:
            num = safe_input("Export #: ", int)
            if num and 1 <= num <= len(docs):
                _export_document(docs[num-1])


def _open_document(doc):
    """Открыть и показать документ с пагинацией"""
    header(f"📄 {doc['name']}")
    
    try:
        # Для .airq — расшифровать
        if doc['path'].endswith('.airq'):
            content_data = load_airq_file(doc['path'])
            if isinstance(content_data, dict) or isinstance(content_data, list):
                content = json.dumps(content_data, indent=2, ensure_ascii=False)
            else:
                content = str(content_data)
        else:
            with open(doc['path'], 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
        
        # Пагинация
        lines = content.split('\n')
        page_size = 25
        total_pages = max(1, (len(lines) + page_size - 1) // page_size)
        current_page = 1
        
        while True:
            header(f"📄 {doc['name']} — Page {current_page}/{total_pages}")
            
            start = (current_page - 1) * page_size
            end = min(start + page_size, len(lines))
            
            # Подсветка для разных типов
            for i, line in enumerate(lines[start:end], start + 1):
                line_num = f"{DIM}{i:>4}{RESET}"
                
                if doc['type'] == 'MD':
                    # Markdown подсветка
                    if line.startswith('# '):
                        print(f"{line_num} {CYAN}{BOLD}{line}{RESET}")
                    elif line.startswith('## '):
                        print(f"{line_num} {CYAN}{line}{RESET}")
                    elif line.startswith('- ') or line.startswith('* '):
                        print(f"{line_num} {YELLOW}{line}{RESET}")
                    else:
                        print(f"{line_num} {line}")
                elif doc['type'] == 'JSON':
                    # JSON подсветка
                    colored = line
                    if ':' in line:
                        colored = re.sub(r'"([^"]+)":', f'{CYAN}"\\1"{RESET}:', line)
                    print(f"{line_num} {colored}")
                elif doc['type'] == 'LOG':
                    if 'ERROR' in line:
                        print(f"{line_num} {RED_TEXT}{line}{RESET}")
                    elif 'WARNING' in line:
                        print(f"{line_num} {YELLOW}{line}{RESET}")
                    elif 'SUCCESS' in line:
                        print(f"{line_num} {GREEN}{line}{RESET}")
                    else:
                        print(f"{line_num} {line}")
                else:
                    print(f"{line_num} {line}")
            
            print(f"\n{YELLOW}[N]ext | [P]rev | [G]oto | [F]ind | [Q]uit{RESET}")
            cmd = input(f"{YELLOW}>{RESET} ").upper()
            
            if cmd == "Q":
                add_xp(2)
                return
            elif cmd == "N" and current_page < total_pages:
                current_page += 1
            elif cmd == "P" and current_page > 1:
                current_page -= 1
            elif cmd == "G":
                p = safe_input(f"Goto page (1-{total_pages}): ", int)
                if p and 1 <= p <= total_pages:
                    current_page = p
            elif cmd == "F":
                query = input(f"{YELLOW}Find:{RESET} ").lower()
                if query:
                    found_pages = []
                    for pi in range(total_pages):
                        page_text = '\n'.join(lines[pi*page_size:(pi+1)*page_size]).lower()
                        if query in page_text:
                            found_pages.append(pi + 1)
                    if found_pages:
                        print(f"\n{GREEN}Found on pages: {', '.join(map(str, found_pages))}{RESET}")
                        input(t("press_enter"))
                    else:
                        notify("Not found", "info")
                        time.sleep(1)
    except Exception as e:
        notify(f"Cannot open: {e}", "error")
        input(t("press_enter"))


def _create_document(docs_dir):
    """Создать новый документ"""
    name = input(f"{YELLOW}Filename (with extension):{RESET} ").strip()
    if not name:
        return
    
    if '.' not in name:
        name += '.txt'
    
    filepath = os.path.join(docs_dir, name)
    
    if os.path.exists(filepath):
        if input(f"{YELLOW}Exists. Overwrite? (y/n):{RESET} ").lower() != 'y':
            return
    
    print(f"\n{CYAN}Enter content (line with '.' alone to finish):{RESET}")
    lines = []
    while True:
        line = input()
        if line == '.':
            break
        lines.append(line)
    
    content = '\n'.join(lines)
    
    try:
        if name.endswith('.airq'):
            save_airq_file(filepath, content)
        else:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
        notify(f"Created: {name}", "success")
        update_memory_usage()
        add_xp(5)
    except Exception as e:
        notify(f"Failed: {e}", "error")
    
    input(t("press_enter"))


def _document_info(doc):
    """Информация о документе"""
    header(f"ℹ️  {doc['name']}")
    
    try:
        stat = os.stat(doc['path'])
        
        # Подсчёт строк, слов, символов
        line_count = 0
        word_count = 0
        char_count = 0
        
        try:
            with open(doc['path'], 'r', encoding='utf-8', errors='replace') as f:
                for line in f:
                    line_count += 1
                    word_count += len(line.split())
                    char_count += len(line)
        except:
            pass
        
        print(f"  {CYAN}Name:{RESET}     {doc['name']}")
        print(f"  {CYAN}Path:{RESET}     {doc['path']}")
        print(f"  {CYAN}Type:{RESET}     {doc['type']}")
        print(f"  {CYAN}Size:{RESET}     {format_size(doc['size'])}")
        print(f"  {CYAN}Modified:{RESET} {doc['modified']}")
        print(f"  {CYAN}Created:{RESET}  {datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M')}")
        print(f"\n  {CYAN}Content statistics:{RESET}")
        print(f"  Lines:      {line_count}")
        print(f"  Words:      {word_count}")
        print(f"  Characters: {char_count}")
    except Exception as e:
        notify(f"Info error: {e}", "error")
    
    input(f"\n{t('press_enter')}")


def _search_in_documents(docs):
    """Поиск по содержимому документов"""
    query = input(f"{YELLOW}Search query:{RESET} ").strip().lower()
    if not query:
        return
    
    print(f"\n{CYAN}Searching...{RESET}")
    
    results = []
    for doc in docs:
        try:
            with open(doc['path'], 'r', encoding='utf-8', errors='replace') as f:
                content = f.read().lower()
                if query in content:
                    # Найти строки
                    matches = []
                    for i, line in enumerate(content.split('\n'), 1):
                        if query in line:
                            matches.append((i, line.strip()[:60]))
                    results.append((doc, matches))
        except:
            pass
    
    if results:
        print(f"\n{GREEN}Found in {len(results)} document(s):{RESET}\n")
        for doc, matches in results[:10]:
            print(f"  📄 {CYAN}{doc['name']}{RESET} ({len(matches)} matches)")
            for line_num, preview in matches[:3]:
                print(f"      {DIM}Line {line_num}:{RESET} {preview}")
            if len(matches) > 3:
                print(f"      {DIM}... and {len(matches) - 3} more{RESET}")
            print()
    else:
        notify("Nothing found", "info")
    
    input(t("press_enter"))


def _export_document(doc):
    """Экспорт документа"""
    os.makedirs(AIRQ_EXPORT, exist_ok=True)
    
    new_name = input(f"{YELLOW}Export filename [{doc['name']}]:{RESET} ").strip() or doc['name']
    dest = os.path.join(AIRQ_EXPORT, new_name)
    
    try:
        shutil.copy2(doc['path'], dest)
        notify(f"Exported to: {dest}", "success")
        add_xp(3)
    except Exception as e:
        notify(f"Export failed: {e}", "error")
    
    input(t("press_enter"))
def calculator_pro_app():
    """Compatibility route to the unified calculator."""
    return calculator_app2()


def weather_pro_app():
    """Погода - использует AirQuantinum Weather Service"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("🌦️ Weather Pro")
    
    # Файл с пользовательскими локациями
    weather_file = os.path.join(AIRQ_DATA, f"{current_user}_weather.airq")
    locations = load_airq_file(weather_file) or []
    
    if not locations:
        # Дефолтные локации (хост + AirQuantinum HQ)
        net_info = get_real_network_info()
        locations = [
            {
                "name": "AirQuantinum HQ",
                "country": "Virtual",
                "type": "system",
                "manual_temp": 22,
                "manual_condition": "Clear",
                "humidity": 45,
                "wind": 5
            },
            {
                "name": net_info['hostname'],
                "country": "Local",
                "type": "local",
                "manual_temp": 20,
                "manual_condition": "Indoor",
                "humidity": 50,
                "wind": 0
            }
        ]
    
    current_location = 0
    
    while True:
        if not locations:
            print(f"{DIM}No locations saved{RESET}")
            print(f"\n1 - Add location")
            print(f"0 - Back")
            choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
            if choice == 1:
                _add_weather_location(locations)
                save_airq_file(weather_file, locations)
                continue
            return
        
        loc = locations[current_location]
        
        condition_emoji = {
            "Sunny": "☀️", "Clear": "🌤️", "Partly Cloudy": "⛅",
            "Cloudy": "☁️", "Rainy": "🌧️", "Snowy": "❄️",
            "Stormy": "⛈️", "Indoor": "🏠", "Foggy": "🌫️"
        }
        
        emoji = condition_emoji.get(loc['manual_condition'], "🌡️")
        
        print(f"\n{CYAN}📍 {loc['name']}, {loc['country']}{RESET}")
        print(f"{emoji} {loc['manual_condition']}")
        print(f"🌡️ Temperature: {loc['manual_temp']}°C / {int(loc['manual_temp'] * 9/5 + 32)}°F")
        print(f"💧 Humidity: {loc['humidity']}%")
        print(f"💨 Wind: {loc['wind']} km/h")
        print(f"\n{DIM}Type: {loc.get('type', 'manual')}{RESET}")
        print(f"{DIM}Note: AirQuantinum uses manual weather data.{RESET}")
        print(f"{DIM}      Add API key in settings for real weather.{RESET}")
        
        print(f"\n{YELLOW}Options:{RESET}")
        print(f"N - Next location | P - Previous | A - Add | E - Edit | D - Delete | 0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            save_airq_file(weather_file, locations)
            return
        elif choice == "N":
            current_location = (current_location + 1) % len(locations)
        elif choice == "P":
            current_location = (current_location - 1) % len(locations)
        elif choice == "A":
            _add_weather_location(locations)
            save_airq_file(weather_file, locations)
        elif choice == "E":
            _edit_weather_location(locations[current_location])
            save_airq_file(weather_file, locations)
        elif choice == "D":
            if locations[current_location].get('type') == 'system':
                notify("Cannot delete system location!", "error")
            else:
                deleted = locations.pop(current_location)
                if current_location >= len(locations):
                    current_location = max(0, len(locations) - 1)
                notify(f"Deleted: {deleted['name']}", "info")
                save_airq_file(weather_file, locations)


def _add_weather_location(locations):
    """Добавить новую локацию погоды"""
    name = input(f"{YELLOW}Location name:{RESET} ").strip()
    if not name:
        return
    
    country = input(f"{YELLOW}Country/Region:{RESET} ").strip() or "Unknown"
    
    temp = safe_input(f"{YELLOW}Temperature (°C):{RESET} ", int)
    if temp is None:
        temp = 20
    
    print(f"{YELLOW}Conditions:{RESET}")
    conditions = ["Sunny", "Clear", "Partly Cloudy", "Cloudy", "Rainy", "Snowy", "Stormy", "Foggy"]
    for i, c in enumerate(conditions, 1):
        print(f"  {i}. {c}")
    cond_choice = safe_input(f"{YELLOW}>{RESET} ", int)
    condition = conditions[cond_choice - 1] if cond_choice and 1 <= cond_choice <= len(conditions) else "Clear"
    
    humidity = safe_input(f"{YELLOW}Humidity (0-100):{RESET} ", int)
    if humidity is None:
        humidity = 50
    
    wind = safe_input(f"{YELLOW}Wind (km/h):{RESET} ", int)
    if wind is None:
        wind = 5
    
    locations.append({
        "name": name,
        "country": country,
        "type": "user",
        "manual_temp": temp,
        "manual_condition": condition,
        "humidity": humidity,
        "wind": wind
    })
    
    notify(f"Added: {name}", "success")
    add_xp(10)


def _edit_weather_location(loc):
    """Редактировать локацию"""
    if loc.get('type') == 'system':
        notify("Cannot edit system locations!", "error")
        return
    
    print(f"\n{CYAN}Editing: {loc['name']}{RESET}")
    
    new_temp = input(f"{YELLOW}Temperature [{loc['manual_temp']}]:{RESET} ").strip()
    if new_temp:
        try:
            loc['manual_temp'] = int(new_temp)
        except:
            pass
    
    new_humidity = input(f"{YELLOW}Humidity [{loc['humidity']}]:{RESET} ").strip()
    if new_humidity:
        try:
            loc['humidity'] = int(new_humidity)
        except:
            pass
    
    notify("Updated!", "success")
def news_reader_app():
    """News Reader - локальные новости AirQuantinum"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("📰 News Reader")
    
    # Реальный файл новостей
    news_file = os.path.join(AIRQ_DATA, "news.airq")
    news_data = load_airq_file(news_file) or {}
    
    # Дефолтные новости AirQuantinum
    if not news_data:
        news_data = {
            "AirQuantinum": [
                {
                    "title": f"AirQuantinum {VERSION} '{CODENAME}' Released",
                    "source": "AirQuantinum Team",
                    "date": RELEASE_DATE,
                    "summary": "Major update with real system metrics, no more random data.",
                    "read": False
                },
                {
                    "title": "Genesis Edition: Real Metrics",
                    "source": "AirQuantinum Dev",
                    "date": RELEASE_DATE,
                    "summary": "All system stats now show real CPU, memory, and disk usage.",
                    "read": False
                }
            ],
            "Updates": [
                {
                    "title": "New Update Center v2.0",
                    "source": "AirQuantinum Team",
                    "date": "2026-05-20",
                    "summary": "Scan, switch, and manage AirQuantinum versions.",
                    "read": False
                }
            ],
            "Community": [],
            "Tips": [
                {
                    "title": "How to use BuildApps",
                    "source": "Help Docs",
                    "date": "2026-01-15",
                    "summary": "Create your own AirQuantinum applications with 50+ commands.",
                    "read": False
                }
            ]
        }
        save_airq_file(news_file, news_data)
    
    categories = list(news_data.keys())
    current_category = 0
    
    while True:
        current_cat = categories[current_category]
        articles = news_data[current_cat]
        
        print(f"\n{CYAN}📰 {current_cat} ({len(articles)} articles){RESET}")
        print(f"{'=' * 50}")
        
        if articles:
            for i, article in enumerate(articles, 1):
                read_mark = "○" if not article.get('read') else "●"
                print(f"\n{i}. {read_mark} {BOLD}{article['title']}{RESET}")
                print(f"   {DIM}{article['source']} • {article['date']}{RESET}")
                print(f"   {article['summary']}")
        else:
            print(f"\n{DIM}No articles in this category{RESET}")
        
        print(f"\n{YELLOW}Navigation:{RESET}")
        print(f"N - Next category | P - Previous | A - Add article")
        print(f"R - Mark all read | C - Add category | 0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            save_airq_file(news_file, news_data)
            return
        elif choice == "N":
            current_category = (current_category + 1) % len(categories)
        elif choice == "P":
            current_category = (current_category - 1) % len(categories)
        elif choice == "A":
            title = input(f"{YELLOW}Title:{RESET} ").strip()
            if title:
                source = input(f"{YELLOW}Source:{RESET} ").strip() or current_user
                summary = input(f"{YELLOW}Summary:{RESET} ").strip()
                articles.append({
                    "title": title,
                    "source": source,
                    "date": datetime.now().strftime("%Y-%m-%d"),
                    "summary": summary,
                    "read": False
                })
                notify("Article added!", "success")
                add_xp(10)
                save_airq_file(news_file, news_data)
        elif choice == "R":
            for article in articles:
                article['read'] = True
            notify("All marked as read", "success")
            save_airq_file(news_file, news_data)
        elif choice == "C":
            cat_name = input(f"{YELLOW}New category name:{RESET} ").strip()
            if cat_name and cat_name not in news_data:
                news_data[cat_name] = []
                categories = list(news_data.keys())
                notify(f"Category '{cat_name}' added", "success")
                save_airq_file(news_file, news_data)






def _real_hostname_lookup():
    """Реальный DNS lookup"""
    target = input(f"{YELLOW}Hostname or IP:{RESET} ").strip()
    if not target:
        return
    
    print(f"\n{CYAN}Resolving {target}...{RESET}\n")
    
    try:
        # Forward lookup
        if not target.replace('.', '').isdigit():
            ip = socket.gethostbyname(target)
            print(f"  Hostname: {target}")
            print(f"  IP:       {ip}")
            
            # Получить все адреса
            try:
                _, _, ips = socket.gethostbyname_ex(target)
                if len(ips) > 1:
                    print(f"  All IPs:  {', '.join(ips)}")
            except:
                pass
        else:
            # Reverse lookup
            hostname = socket.gethostbyaddr(target)[0]
            print(f"  IP:       {target}")
            print(f"  Hostname: {hostname}")
        
        add_xp(5)
    except socket.gaierror as e:
        notify(f"Lookup failed: {e}", "error")
    except Exception as e:
        notify(f"Error: {e}", "error")
    
    input(f"\n{t('press_enter')}")


def _show_my_network():
    """Показать свою сетевую конфигурацию"""
    net_info = get_real_network_info()
    
    print(f"\n{CYAN}My Network Information:{RESET}\n")
    print(f"  Hostname:  {net_info['hostname']}")
    print(f"  Local IP:  {net_info['local_ip']}")
    print(f"  Interfaces: {len(net_info['interfaces'])}")
    
    for iface in net_info['interfaces']:
        print(f"\n  [{iface['name']}]")
        print(f"    IP:      {iface['ip']}")
        if 'netmask' in iface:
            print(f"    Netmask: {iface['netmask']}")
    
    if PSUTIL_AVAILABLE and net_info.get('connections'):
        print(f"\n  Active connections: {net_info['connections']}")
    
    input(f"\n{t('press_enter')}")


def _show_scan_results(results):
    """Показать результаты сканирования"""
    if not results:
        notify("No scan results. Run a scan first.", "info")
        input(t("press_enter"))
        return
    
    header(f"📊 Scan Results ({len(results)} hosts)")
    
    print(f"{CYAN}{'IP':<16} {'Hostname':<25} {'Port':<6} {'Detected'}{RESET}")
    print(f"{'-' * 65}")
    
    for r in results:
        detected = r['detected'][11:19] if 'detected' in r else '?'
        print(f"{r['ip']:<16} {r['hostname'][:24]:<25} {r['port']:<6} {detected}")
    
    input(f"\n{t('press_enter')}")


def _save_scan_results(results):
    """Сохранить результаты"""
    if not results:
        notify("No results to save", "info")
        input(t("press_enter"))
        return
    
    filename = f"netscan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    filepath = os.path.join(AIRQ_EXPORT, filename)
    os.makedirs(AIRQ_EXPORT, exist_ok=True)
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"AirQuantinum Network Scan\n")
            f.write(f"Date: {datetime.now().isoformat()}\n")
            f.write(f"Hosts found: {len(results)}\n")
            f.write("=" * 60 + "\n\n")
            for r in results:
                f.write(f"IP: {r['ip']}\n")
                f.write(f"Hostname: {r['hostname']}\n")
                f.write(f"Port: {r['port']}\n")
                f.write(f"Detected: {r.get('detected', 'N/A')}\n\n")
        
        notify(f"Saved: {filename}", "success")
        add_xp(10)
    except Exception as e:
        notify(f"Save failed: {e}", "error")
    
    input(t("press_enter"))
def network_scanner_app():
    """Реальный сканер сети"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("🌐 Network Scanner")
    
    scan_results = []
    
    while True:
        print(f"{CYAN}Network Scanner:{RESET}\n")
        print(f"1 - Scan local network (real)")
        print(f"2 - Port scan (single host)")
        print(f"3 - Hostname lookup")
        print(f"4 - Show my network info")
        print(f"5 - View last scan results")
        print(f"6 - Save results to file")
        print(f"0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            return
        elif choice == 1:
            scan_results = _real_local_scan()
        elif choice == 2:
            _real_port_scan()
        elif choice == 3:
            _real_hostname_lookup()
        elif choice == 4:
            _show_my_network()
        elif choice == 5:
            _show_scan_results(scan_results)
        elif choice == 6:
            _save_scan_results(scan_results)


def _real_local_scan():
    """Реальное сканирование локальной сети"""
    print(f"\n{CYAN}Detecting local network...{RESET}")
    
    net_info = get_real_network_info()
    local_ip = net_info['local_ip']
    
    if local_ip == "127.0.0.1":
        notify("No network interface detected", "error")
        input(t("press_enter"))
        return []
    
    # Базовая подсеть (первые 3 октета)
    parts = local_ip.split('.')
    if len(parts) != 4:
        notify("Invalid IP", "error")
        input(t("press_enter"))
        return []
    
    subnet = '.'.join(parts[:3])
    print(f"{CYAN}Scanning {subnet}.0/24...{RESET}")
    print(f"{DIM}This may take 30-60 seconds{RESET}\n")
    
    found = []
    total = 254
    
    for i in range(1, 255):
        ip = f"{subnet}.{i}"
        
        # Прогресс
        if i % 10 == 0:
            print(f"\r  Scanning... {i}/{total} ({i*100//total}%)", end="", flush=True)
        
        # TCP проверка на стандартных портах
        for port in [80, 443, 22, 445, 139]:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.1)
                result = sock.connect_ex((ip, port))
                sock.close()
                
                if result == 0:
                    # Хост отвечает
                    try:
                        hostname = socket.gethostbyaddr(ip)[0]
                    except:
                        hostname = "Unknown"
                    
                    found.append({
                        "ip": ip,
                        "hostname": hostname,
                        "port": port,
                        "detected": datetime.now().isoformat()
                    })
                    print(f"\r  {GREEN}✓ Found:{RESET} {ip} ({hostname}) on port {port}" + " " * 20)
                    break
            except:
                pass
    
    print(f"\n\n{GREEN}Scan complete! Found {len(found)} hosts{RESET}")
    add_log("SUCCESS", f"Network scan: {len(found)} hosts found [4010]")
    add_xp(20)
    input(t("press_enter"))
    return found


def _real_port_scan():
    """Реальное сканирование портов"""
    host = input(f"{YELLOW}Target host/IP:{RESET} ").strip()
    if not host:
        return
    
    # Список популярных портов
    common_ports = {
        21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
        53: "DNS", 80: "HTTP", 110: "POP3", 143: "IMAP",
        443: "HTTPS", 445: "SMB", 3306: "MySQL", 3389: "RDP",
        5432: "PostgreSQL", 8080: "HTTP-Alt", 9394: "AirQuantinum"
    }
    
    print(f"\n{CYAN}Scanning {host}...{RESET}\n")
    open_ports = []
    
    try:
        # Резолв
        target_ip = socket.gethostbyname(host)
        print(f"Resolved to: {target_ip}\n")
    except socket.gaierror:
        notify(f"Cannot resolve {host}", "error")
        input(t("press_enter"))
def password_manager_app():
    """Менеджер паролей"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("🔒 AirVault")
    
    # Требуется мастер-пароль для доступа
    master_password = "master123"  # В реальности должен быть хеширован
    
    print(f"{CYAN}Master Password Required{RESET}")
    attempt = input(f"{YELLOW}Enter master password:{RESET} ")
    
    if attempt != master_password:
        notify("Incorrect master password!", "error")
        input(t("press_enter"))
        return
    
    passwords_file = os.path.join(AIRQ_DATA, f"{current_user}_passwords.airq")
    passwords = load_airq_file(passwords_file) or []
    
    while True:
        print(f"{CYAN}Password Vault ({len(passwords)} entries):{RESET}\n")
        
        if passwords:
            for i, entry in enumerate(passwords[:10], 1):
                service = entry.get('service', 'Unknown')
                username = entry.get('username', 'Unknown')
                # Не показываем пароль в списке
                print(f"  {i}. 🔐 {service}")
                print(f"      User: {username}")
                print()
        else:
            print(f"  {DIM}No passwords stored{RESET}\n")
        
        print(f"{YELLOW}Actions:{RESET}")
        print(f"A - Add password | V - View password | E - Edit password")
        print(f"D - Delete password | G - Generate password | S - Security audit")
        print(f"0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            save_airq_file(passwords_file, passwords)
            return
        elif choice == "A":
            service = input(f"{YELLOW}Service/Website:{RESET} ")
            username = input(f"{YELLOW}Username/Email:{RESET} ")
            password = input(f"{YELLOW}Password (or leave empty for generator):{RESET} ")
            
            if not password:
                # Генерация пароля
                chars = string.ascii_letters + string.digits + "!@#$%^&*"
                password = ''.join(random.choice(chars) for _ in range(12))
                print(f"{GREEN}Generated password: {password}{RESET}")
            
            passwords.append({
                "service": service,
                "username": username,
                "password": password,  # В реальности должен быть зашифрован
                "created": datetime.now().isoformat(),
                "last_accessed": datetime.now().isoformat()
            })
            notify("Password saved!", "success")
            add_xp(15)
            
        elif choice == "V" and passwords:
            for i, entry in enumerate(passwords, 1):
                print(f"  {i}. {entry.get('service', 'Unknown')}")
            
            num = safe_input(f"\n{YELLOW}View password for:{RESET} ", int)
            if num and 1 <= num <= len(passwords):
                entry = passwords[num - 1]
                print(f"\n{CYAN}Password Details:{RESET}")
                print(f"  Service: {entry.get('service', 'Unknown')}")
                print(f"  Username: {entry.get('username', 'Unknown')}")
                print(f"  Password: {entry.get('password', 'Hidden')}")
                print(f"  Created: {entry.get('created', '')[:16]}")
                entry['last_accessed'] = datetime.now().isoformat()
                add_xp(5)
                
        elif choice == "E" and passwords:
            for i, entry in enumerate(passwords, 1):
                print(f"  {i}. {entry.get('service', 'Unknown')}")
            
            num = safe_input(f"\n{YELLOW}Edit entry:{RESET} ", int)
            if num and 1 <= num <= len(passwords):
                entry = passwords[num - 1]
                print(f"\nCurrent: {entry}")
                new_service = input(f"{YELLOW}New service (enter to keep):{RESET} ")
                if new_service:
                    entry['service'] = new_service
                new_username = input(f"{YELLOW}New username (enter to keep):{RESET} ")
                if new_username:
                    entry['username'] = new_username
                new_password = input(f"{YELLOW}New password (enter to keep):{RESET} ")
                if new_password:
                    entry['password'] = new_password
                notify("Entry updated!", "success")
                add_xp(10)
                
        elif choice == "D" and passwords:
            for i, entry in enumerate(passwords, 1):
                print(f"  {i}. {entry.get('service', 'Unknown')}")
            
            num = safe_input(f"\n{YELLOW}Delete entry:{RESET} ", int)
            if num and 1 <= num <= len(passwords):
                deleted = passwords.pop(num - 1)
                notify(f"Entry deleted: {deleted.get('service', 'Unknown')}", "info")
                
        elif choice == "G":
            print(f"\n{CYAN}Password Generator:{RESET}")
            print("1 - Simple (8 chars)")
            print("2 - Medium (12 chars)")
            print("3 - Strong (16 chars)")
            print("4 - Custom")
            
            gen_choice = safe_input(f"{YELLOW}> {RESET}", int)
            if gen_choice == 1:
                length = 8
                chars = string.ascii_letters + string.digits
            elif gen_choice == 2:
                length = 12
                chars = string.ascii_letters + string.digits + "!@#$%"
            elif gen_choice == 3:
                length = 16
                chars = string.ascii_letters + string.digits + "!@#$%^&*"
            elif gen_choice == 4:
                length = safe_input("Length (8-64): ", int) or 12
                length = max(8, min(64, length))
                chars = string.ascii_letters + string.digits + "!@#$%^&*"
            else:
                continue
            
            generated = ''.join(random.choice(chars) for _ in range(length))
            print(f"\n{GREEN}Generated: {generated}{RESET}")
            
            save_choice = input(f"\n{YELLOW}Save this password? (y/n):{RESET} ").lower()
            if save_choice == 'y':
                service = input(f"{YELLOW}Service name:{RESET} ")
                username = input(f"{YELLOW}Username:{RESET} ")
                passwords.append({
                    "service": service,
                    "username": username,
                    "password": generated,
                    "created": datetime.now().isoformat(),
                    "last_accessed": datetime.now().isoformat()
                })
                notify("Password saved!", "success")
                add_xp(20)
                
        elif choice == "S":
            print(f"\n{CYAN}Security Audit:{RESET}")
            weak_count = 0
            reused_count = 0
            
            # Проверка слабых паролей
            for entry in passwords:
                pwd = entry.get('password', '')
                if len(pwd) < 8 or pwd.isalnum():
                    weak_count += 1
            
            # Проверка повторяющихся паролей
            password_set = set(entry.get('password', '') for entry in passwords)
            if len(password_set) < len(passwords):
                reused_count = len(passwords) - len(password_set)
            
            print(f"  Weak passwords: {weak_count}")
            print(f"  Reused passwords: {reused_count}")
            print(f"  Total entries: {len(passwords)}")
            
            if weak_count > 0 or reused_count > 0:
                notify("Security issues detected!", "warning")
            else:
                notify("All passwords look secure!", "success")
                add_xp(25)
            
            input(t("press_enter"))

def backup_tool_app():
    """Реальный инструмент резервного копирования"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("💾 Backup Tool")
    
    while True:
        # Список существующих бэкапов
        backups = []
        for backup_dir in [AIRQ_BACKUPS_AUTO, AIRQ_BACKUPS_MANUAL]:
            if os.path.exists(backup_dir):
                for f in os.listdir(backup_dir):
                    fp = os.path.join(backup_dir, f)
                    if os.path.isfile(fp):
                        backups.append({
                            "name": f,
                            "path": fp,
                            "size": os.path.getsize(fp),
                            "type": "Auto" if "auto" in backup_dir else "Manual",
                            "date": datetime.fromtimestamp(os.path.getmtime(fp)).strftime("%Y-%m-%d %H:%M")
                        })
        
        backups.sort(key=lambda x: x['date'], reverse=True)
        
        print(f"{CYAN}Existing backups ({len(backups)}):{RESET}\n")
        if backups:
            for i, b in enumerate(backups[:10], 1):
                print(f"  {i}. [{b['type']}] {b['name']}")
                print(f"      {format_size(b['size'])} | {b['date']}")
        else:
            print(f"  {DIM}No backups yet{RESET}")
        
        print(f"\n{YELLOW}Options:{RESET}")
        print(f"1 - Create user backup")
        print(f"2 - Create full system backup")
        print(f"3 - Restore from backup")
        print(f"4 - Delete backup")
        print(f"5 - Schedule auto-backup")
        print(f"0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            return
        elif choice == 1:
            _create_user_backup()
        elif choice == 2:
            _create_full_backup()
        elif choice == 3 and backups:
            num = safe_input("Backup to restore: ", int)
            if num and 1 <= num <= len(backups):
                _restore_backup(backups[num-1])
        elif choice == 4 and backups:
            num = safe_input("Backup to delete: ", int)
            if num and 1 <= num <= len(backups):
                b = backups[num-1]
                confirm = input(f"{RED_TEXT}Delete '{b['name']}'? (y/n):{RESET} ")
                if confirm.lower() == 'y':
                    try:
                        os.remove(b['path'])
                        notify(f"Deleted: {b['name']}", "success")
                    except Exception as e:
                        notify(f"Delete failed: {e}", "error")
        elif choice == 5:
            _schedule_backup()


def _create_user_backup():
    """Создать бэкап текущего пользователя"""
    print(f"\n{CYAN}Creating user backup...{RESET}")
    
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    if not os.path.exists(user_dir):
        notify("User directory not found", "error")
        return
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"user_{current_user}_{timestamp}.zip"
    backup_path = os.path.join(AIRQ_BACKUPS_MANUAL, backup_name)
    
    os.makedirs(AIRQ_BACKUPS_MANUAL, exist_ok=True)
    
    try:
        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            file_count = 0
            for dirpath, _, filenames in os.walk(user_dir):
                for fn in filenames:
                    fp = os.path.join(dirpath, fn)
                    arc = os.path.relpath(fp, user_dir)
                    try:
                        zipf.write(fp, arc)
                        file_count += 1
                    except:
                        pass
        
        size = os.path.getsize(backup_path)
        print(f"\n{GREEN}✓ Backup created!{RESET}")
        print(f"  File:  {backup_name}")
        print(f"  Files: {file_count}")
        print(f"  Size:  {format_size(size)}")
        
        add_log("SUCCESS", f"User backup: {backup_name} [4011]")
        add_xp(20)
    except Exception as e:
        notify(f"Backup failed: {e}", "error")
    
    update_memory_usage()
    input(t("press_enter"))


def _create_full_backup():
    """Создать полный бэкап AirQuantinum"""
    if account_type not in ("global", "admin"):
        # UAC-подтверждение вместо жёсткого блока
        confirm = input(f"{YELLOW}Full backup requires confirmation. Type 'BACKUP':{RESET} ")
        if confirm != "BACKUP":
            notify("Cancelled", "warning")
            input(t("press_enter"))
            return
    
    print(f"\n{CYAN}Creating full system backup...{RESET}")
    print(f"{DIM}This may take a while...{RESET}\n")
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"full_system_{timestamp}.zip"
    backup_path = os.path.join(AIRQ_BACKUPS_MANUAL, backup_name)
    
    os.makedirs(AIRQ_BACKUPS_MANUAL, exist_ok=True)
    
    # Что бэкапим (всё кроме самих бэкапов и temp)
    exclude_dirs = {AIRQ_BACKUPS, AIRQ_TEMP, AIRQ_APPS_CACHE}
    
    try:
        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            file_count = 0
            for dirpath, _, filenames in os.walk(AIRQ_ROOT):
                # Пропуск исключённых
                if any(dirpath.startswith(ex) for ex in exclude_dirs):
                    continue
                
                for fn in filenames:
                    fp = os.path.join(dirpath, fn)
                    arc = os.path.relpath(fp, AIRQ_ROOT)
                    try:
                        zipf.write(fp, arc)
                        file_count += 1
                        if file_count % 50 == 0:
                            print(f"\r  Backed up {file_count} files...", end="", flush=True)
                    except:
                        pass
        
        size = os.path.getsize(backup_path)
        print(f"\n\n{GREEN}✓ Full backup created!{RESET}")
        print(f"  File:  {backup_name}")
        print(f"  Files: {file_count}")
        print(f"  Size:  {format_size(size)}")
        
        add_log("SUCCESS", f"Full backup: {backup_name} [4012]")
        add_xp(50)
    except Exception as e:
        notify(f"Backup failed: {e}", "error")
    
    update_memory_usage()
    input(t("press_enter"))


def _restore_backup(backup):
    """Восстановить из бэкапа"""
    print(f"\n{YELLOW}{'═' * 50}{RESET}")
    print(f"{YELLOW}WARNING! This will overwrite existing files!{RESET}")
    print(f"{YELLOW}{'═' * 50}{RESET}")
    print(f"\nBackup: {backup['name']}")
    print(f"Size:   {format_size(backup['size'])}")
    print(f"Date:   {backup['date']}")
    
    confirm = input(f"\n{RED_TEXT}Type 'RESTORE' to confirm:{RESET} ")
    if confirm != "RESTORE":
        notify("Cancelled", "info")
        return
    
    # Определяем куда восстанавливать
    if backup['name'].startswith('user_'):
        target = os.path.join(AIRQ_USERS, current_user.lower())
    else:
        target = AIRQ_ROOT
    
    print(f"\n{CYAN}Restoring to {target}...{RESET}")
    
    try:
        with zipfile.ZipFile(backup['path'], 'r') as zipf:
            zipf.extractall(target)
            file_count = len(zipf.namelist())
        
        print(f"\n{GREEN}✓ Restored {file_count} files!{RESET}")
        add_log("SUCCESS", f"Restored from: {backup['name']} [4013]")
        add_xp(15)
        
        # Обновить данные
        global ALL_USERS
        ALL_USERS = load_all_users()
        update_memory_usage()
    except Exception as e:
        notify(f"Restore failed: {e}", "error")
    
    input(t("press_enter"))


def _schedule_backup():
    """Настроить автобэкап"""
    print(f"\n{CYAN}Auto-backup Schedule:{RESET}")
    
    config_file = os.path.join(AIRQ_CONFIG_USER, "backup_schedule.json")
    config = {}
    try:
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config = json.load(f)
    except:
        pass
    
    enabled = config.get('enabled', False)
    interval = config.get('interval_days', 7)
    last = config.get('last_backup', 'Never')
    
    print(f"  Enabled:  {GREEN if enabled else RED_TEXT}{enabled}{RESET}")
    print(f"  Interval: every {interval} days")
    print(f"  Last:     {last}")
    
    print(f"\n1 - Toggle enable/disable")
    print(f"2 - Change interval")
    print(f"0 - Back")
    
    choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
    
    if choice == 1:
        config['enabled'] = not enabled
        notify(f"Auto-backup {'enabled' if config['enabled'] else 'disabled'}", "success")
    elif choice == 2:
        new_interval = safe_input("Interval (days): ", int)
        if new_interval and 1 <= new_interval <= 365:
            config['interval_days'] = new_interval
            notify(f"Interval set to {new_interval} days", "success")
    
    if choice in [1, 2]:
        os.makedirs(AIRQ_CONFIG_USER, exist_ok=True)
        try:
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
        except:
            pass
    
    input(t("press_enter"))
def disk_analyzer_app():
    """Анализ использования диска"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    while True:
        header("📊 Disk Analyzer")
        
        # Анализ всей системы AirQuantinum
        print(f"{CYAN}Scanning AirQuantinum filesystem...{RESET}\n")
        
        categories = {
            "users": (AIRQ_USERS, "👤 Users"),
            "apps": (os.path.join(AIRQ_ROOT, "apps"), "📱 Apps"),
            "backups": (os.path.join(AIRQ_ROOT, "backups"), "💾 Backups"),
            "config": (AIRQ_CONFIG, "⚙️  Config"),
            "logs": (os.path.join(AIRQ_ROOT, "logs"), "📜 Logs"),
            "temp": (AIRQ_TEMP, "🗑️  Temp"),
            "export": (AIRQ_EXPORT, "📤 Exports"),
            "servers": (os.path.join(AIRQ_ROOT, "servers"), "🌐 Servers")
        }
        
        results = {}
        total = 0
        
        for key, (path, name) in categories.items():
            size = 0
            files = 0
            if os.path.exists(path):
                for dp, _, fs in os.walk(path):
                    for f in fs:
                        try:
                            size += os.path.getsize(os.path.join(dp, f))
                            files += 1
                        except:
                            pass
            results[key] = {"name": name, "size": size, "files": files, "path": path}
            total += size
        
        # Вывод с барами
        for key, info in sorted(results.items(), key=lambda x: -x[1]['size']):
            percent = (info['size'] / max(total, 1)) * 100
            bar_len = int(percent / 4)
            bar = "█" * bar_len + "░" * (25 - bar_len)
            color = RED_TEXT if percent > 40 else (YELLOW if percent > 15 else GREEN)
            print(f"  {info['name']:<14} {color}[{bar}]{RESET} {percent:5.1f}% {format_size(info['size']):>10} ({info['files']} files)")
        
        print(f"\n  {BOLD}Total:{RESET} {format_size(total)}")
        
        # Системный диск
        try:
            if hasattr(shutil, 'disk_usage'):
                usage = shutil.disk_usage(AIRQ_ROOT)
                disk_percent = (usage.used / usage.total) * 100
                print(f"\n{CYAN}Host disk:{RESET}")
                print(f"  Total: {format_size(usage.total)}")
                print(f"  Used:  {format_size(usage.used)} ({disk_percent:.1f}%)")
                print(f"  Free:  {format_size(usage.free)}")
        except:
            pass
        
        print(f"\n{YELLOW}Actions:{RESET}")
        print(f"E - Explore category | T - Top largest files | L - Log size history")
        print(f"R - Refresh | 0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            return
        elif choice == "E":
            print(f"\n{CYAN}Categories:{RESET}")
            cats = list(results.items())
            for i, (k, info) in enumerate(cats, 1):
                print(f"  {i}. {info['name']}")
            num = safe_input(f"{YELLOW}>{RESET} ", int)
            if num and 1 <= num <= len(cats):
                _explore_category(cats[num-1][1])
        elif choice == "T":
            _find_largest_files()
        elif choice == "L":
            _save_size_history(total, results)
        elif choice == "R":
            update_memory_usage()


def _explore_category(info):
    """Подробный анализ категории"""
    header(f"📁 {info['name']}")
    
    path = info['path']
    if not os.path.exists(path):
        notify("Not exists", "warning")
        input(t("press_enter"))
        return
    
    # Подпапки с размерами
    subdirs = []
    try:
        for entry in os.listdir(path):
            full = os.path.join(path, entry)
            size = 0
            files = 0
            if os.path.isdir(full):
                for dp, _, fs in os.walk(full):
                    for f in fs:
                        try:
                            size += os.path.getsize(os.path.join(dp, f))
                            files += 1
                        except:
                            pass
            elif os.path.isfile(full):
                size = os.path.getsize(full)
                files = 1
            subdirs.append({"name": entry, "size": size, "files": files, "is_dir": os.path.isdir(full)})
    except:
        pass
    
    subdirs.sort(key=lambda x: -x['size'])
    
    print(f"\n{CYAN}Contents (sorted by size):{RESET}\n")
    for item in subdirs[:30]:
        icon = "📁" if item['is_dir'] else "📄"
        print(f"  {icon} {item['name']:<40} {format_size(item['size']):>10} ({item['files']} files)")
    
    input(f"\n{t('press_enter')}")




def _save_size_history(total, results):
    """Сохранить историю размеров для трекинга"""
    history_file = os.path.join(AIRQ_CONFIG, "size_history.airq")
    history = load_airq_file(history_file) or []
    
    history.append({
        "time": datetime.now().isoformat(),
        "total": total,
        "breakdown": {k: v['size'] for k, v in results.items()}
    })
    
    if len(history) > 100:
        history = history[-100:]
    
    save_airq_file(history_file, history)
    notify(f"Snapshot saved (#{len(history)})", "success")
    
    # Показать тренд
    if len(history) >= 2:
        prev = history[-2]['total']
        diff = total - prev
        sign = "+" if diff > 0 else ""
        color = RED_TEXT if diff > 0 else GREEN
        print(f"\n  Since last scan: {color}{sign}{format_size(abs(diff))}{RESET}")
    
    input(t("press_enter"))

def _analyze_aq_directories():
    """Анализ AirQuantinum директорий"""
    print(f"\n{CYAN}Analyzing AirQuantinum filesystem...{RESET}\n")
    
    results = []
    total_size = 0
    total_files = 0
    
    categories = {
        "System": [AIRQ_SYSTEM],
        "Config": [AIRQ_CONFIG],
        "Users": [AIRQ_USERS],
        "Apps": [AIRQ_APPS],
        "Messages": [AIRQ_MESSAGES],
        "Media": [AIRQ_MEDIA],
        "Games": [AIRQ_GAMES],
        "Logs": [AIRQ_LOGS],
        "Backups": [AIRQ_BACKUPS],
        "Temp": [AIRQ_TEMP],
    }
    
    for category, dirs in categories.items():
        cat_size = 0
        cat_files = 0
        for d in dirs:
            if os.path.exists(d):
                for dirpath, _, filenames in os.walk(d):
                    for f in filenames:
                        try:
                            fp = os.path.join(dirpath, f)
                            cat_size += os.path.getsize(fp)
                            cat_files += 1
                        except:
                            pass
        results.append((category, cat_files, cat_size))
        total_size += cat_size
        total_files += cat_files
    
    # Сортируем по размеру
    results.sort(key=lambda x: x[2], reverse=True)
    
    print(f"{CYAN}{'Category':<15} {'Files':<10} {'Size':<15} {'%':<8}{RESET}")
    print(f"{'-' * 50}")
    for cat, files, size in results:
        percent = (size / total_size * 100) if total_size > 0 else 0
        bar = "█" * int(percent / 5)
        print(f"{cat:<15} {files:<10} {format_size(size):<15} {percent:>5.1f}% {bar}")
    
    print(f"{'-' * 50}")
    print(f"{'TOTAL':<15} {total_files:<10} {format_size(total_size)}")
    
    add_xp(15)
    input(t("press_enter"))


def _find_largest_files():
    """Найти самые большие файлы"""
    print(f"\n{CYAN}Searching for largest files in AirQuantinum...{RESET}\n")
    
    files_list = []
    for dirpath, _, filenames in os.walk(AIRQ_ROOT):
        for f in filenames:
            try:
                fp = os.path.join(dirpath, f)
                size = os.path.getsize(fp)
                files_list.append((fp, size))
            except:
                pass
    
    # Топ 20
    files_list.sort(key=lambda x: x[1], reverse=True)
    
    print(f"{CYAN}Top 20 largest files:{RESET}\n")
    for i, (fp, size) in enumerate(files_list[:20], 1):
        rel_path = os.path.relpath(fp, AIRQ_ROOT)
        print(f"  {i:>2}. {format_size(size):<10} {rel_path}")
    
    add_xp(15)
    input(t("press_enter"))


def _clean_cache():
    """Очистка cache и temp"""
    print(f"\n{CYAN}Cleaning AirQuantinum cache & temp...{RESET}\n")
    
    cleaned_size = 0
    cleaned_count = 0
    
    targets = [AIRQ_TEMP, AIRQ_APPS_CACHE, AIRQ_SERVERS_CACHE]
    
    for target in targets:
        if os.path.exists(target):
            for dirpath, _, filenames in os.walk(target):
                for f in filenames:
                    fp = os.path.join(dirpath, f)
                    try:
                        size = os.path.getsize(fp)
                        os.remove(fp)
                        cleaned_size += size
                        cleaned_count += 1
                    except:
                        pass
    
    print(f"{GREEN}✓ Cleaned {cleaned_count} files{RESET}")
    print(f"{GREEN}✓ Freed {format_size(cleaned_size)}{RESET}")
    
    add_xp(20)
    update_memory_usage()
    input(t("press_enter"))


def _find_duplicates():
    """Найти дубликаты файлов по хешу"""
    print(f"\n{CYAN}Finding duplicate files (by content hash)...{RESET}\n")
    print(f"{DIM}This may take a while...{RESET}\n")
    
    hashes = {}
    duplicates = []
    
    file_count = 0
    for dirpath, _, filenames in os.walk(AIRQ_ROOT):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            try:
                if os.path.getsize(fp) < 1024:  # пропустить мелкие
                    continue
                
                # Считаем хеш первого килобайта (быстро)
                with open(fp, 'rb') as file:
                    chunk = file.read(1024)
                    h = hashlib.md5(chunk).hexdigest()
                
                if h in hashes:
                    duplicates.append((fp, hashes[h], os.path.getsize(fp)))
                else:
                    hashes[h] = fp
                
                file_count += 1
                if file_count % 100 == 0:
                    print(f"\r  Scanned {file_count} files...", end="", flush=True)
            except:
                pass
    
    print(f"\n\n{CYAN}Found {len(duplicates)} potential duplicates:{RESET}\n")
    
    total_saved = 0
    for orig, dup, size in duplicates[:10]:
        total_saved += size
        print(f"  • {format_size(size)}")
        print(f"    Original: {os.path.relpath(orig, AIRQ_ROOT)}")
        print(f"    Duplicate: {os.path.relpath(dup, AIRQ_ROOT)}")
        print()
    
    if total_saved > 0:
        print(f"{GREEN}Potential savings: {format_size(total_saved)}{RESET}")
    
    add_xp(20)
    input(t("press_enter"))


def _save_disk_report():
    """Сохранить отчёт"""
    filename = f"disk_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    filepath = os.path.join(AIRQ_EXPORT, filename)
    os.makedirs(AIRQ_EXPORT, exist_ok=True)
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            disk = get_real_disk_info()
            f.write(f"AirQuantinum Disk Analysis Report\n")
            f.write(f"Generated: {datetime.now().isoformat()}\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"System Disk:\n")
            f.write(f"  Total: {format_size(disk['total'])}\n")
            f.write(f"  Used:  {format_size(disk['used'])} ({disk['percent']:.1f}%)\n")
            f.write(f"  Free:  {format_size(disk['free'])}\n\n")
            f.write(f"AirQuantinum:\n")
            f.write(f"  Limit: {format_size(AQ_MEMORY_LIMIT)}\n")
            f.write(f"  Used:  {format_size(AQ_MEMORY_USED)}\n")
            f.write(f"  Reserved: {format_size(AQ_DISK_RESERVED)}\n")
        
        notify(f"Report saved: {filename}", "success")
        add_xp(10)
    except Exception as e:
        notify(f"Failed: {e}", "error")
def clipboard_manager_app():
    """Реальный менеджер буфера обмена"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("📋 Clipboard Manager")
    
    clip_file = os.path.join(AIRQ_CLIPBOARD, f"{current_user.lower()}_clipboard.airq")
    os.makedirs(AIRQ_CLIPBOARD, exist_ok=True)
    
    clipboard = load_airq_file(clip_file) or []
    
    while True:
        print(f"{CYAN}Clipboard History ({len(clipboard)} items):{RESET}\n")
        
        # Сортировка: pinned первыми, потом по времени
        sorted_clip = sorted(clipboard, key=lambda x: (not x.get('pinned', False), -x.get('id', 0)))
        
        for i, item in enumerate(sorted_clip[:15], 1):
            content = item.get('content', '')
            preview = content[:50].replace('\n', ' ')
            if len(content) > 50:
                preview += "..."
            
            type_icon = {
                'text': '📝', 'code': '💻', 'link': '🔗',
                'path': '📁', 'number': '🔢'
            }.get(item.get('type', 'text'), '📄')
            
            pin = "📌 " if item.get('pinned') else "   "
            time_str = item.get('time', '')[11:16] if 'time' in item else ''
            
            print(f"  {i:>2}. {pin}{type_icon} {preview}")
            print(f"       {DIM}{item.get('type', 'text')} | {time_str}{RESET}")
        
        print(f"\n{YELLOW}Actions:{RESET}")
        print(f"A - Add | C - Copy item | E - Edit | D - Delete | P - Pin/Unpin")
        print(f"X - Clear all | S - Search | 0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            save_airq_file(clip_file, clipboard)
            return
        elif choice == "A":
            _add_clipboard_item(clipboard)
            save_airq_file(clip_file, clipboard)
        elif choice == "C" and clipboard:
            num = safe_input("Item #: ", int)
            if num and 1 <= num <= len(sorted_clip):
                item = sorted_clip[num-1]
                print(f"\n{CYAN}Content:{RESET}\n{item['content']}")
                print(f"\n{GREEN}✓ Content displayed (use Ctrl+C/Cmd+C to copy){RESET}")
                input(t("press_enter"))
        elif choice == "E" and clipboard:
            num = safe_input("Edit #: ", int)
            if num and 1 <= num <= len(sorted_clip):
                _edit_clipboard_item(sorted_clip[num-1])
                save_airq_file(clip_file, clipboard)
        elif choice == "D" and clipboard:
            num = safe_input("Delete #: ", int)
            if num and 1 <= num <= len(sorted_clip):
                target = sorted_clip[num-1]
                clipboard.remove(target)
                save_airq_file(clip_file, clipboard)
                notify("Deleted", "success")
        elif choice == "P" and clipboard:
            num = safe_input("Pin/Unpin #: ", int)
            if num and 1 <= num <= len(sorted_clip):
                target = sorted_clip[num-1]
                target['pinned'] = not target.get('pinned', False)
                save_airq_file(clip_file, clipboard)
                notify(f"{'Pinned' if target['pinned'] else 'Unpinned'}", "success")
        elif choice == "X":
            if input(f"{RED_TEXT}Clear all (except pinned)? (yes/no):{RESET} ").lower() == "yes":
                clipboard[:] = [x for x in clipboard if x.get('pinned')]
                save_airq_file(clip_file, clipboard)
                notify("Cleared", "success")
        elif choice == "S":
            query = input(f"{YELLOW}Search:{RESET} ").lower()
            if query:
                results = [x for x in clipboard if query in x.get('content', '').lower()]
                if results:
                    print(f"\n{GREEN}Found {len(results)} matches:{RESET}")
                    for r in results[:10]:
                        print(f"  • {r.get('content', '')[:50]}")
                else:
                    notify("Nothing found", "info")
                input(t("press_enter"))


def _add_clipboard_item(clipboard):
    """Добавить элемент в буфер"""
    print(f"\n{CYAN}Enter content (end with empty line):{RESET}")
    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)
    
    if not lines:
        return
    
    content = "\n".join(lines)
    
    # Автоопределение типа
    item_type = "text"
    if content.startswith(("http://", "https://", "ftp://")):
        item_type = "link"
    elif content.replace('.', '').replace('-', '').isdigit():
        item_type = "number"
    elif '/' in content or '\\' in content:
        item_type = "path"
    elif any(kw in content for kw in ['def ', 'class ', 'import ', 'function', '{', '}', '=>']):
        item_type = "code"
    
    next_id = max([x.get('id', 0) for x in clipboard], default=0) + 1
    
    clipboard.append({
        "id": next_id,
        "content": content,
        "type": item_type,
        "time": datetime.now().isoformat(),
        "pinned": False
    })
    
    # Ограничение размера
    if len(clipboard) > 100:
        # Удаляем самые старые непришпиленные
        unpinned = [x for x in clipboard if not x.get('pinned')]
        unpinned.sort(key=lambda x: x.get('id', 0))
        if unpinned:
            clipboard.remove(unpinned[0])
    
    notify(f"Added ({item_type})", "success")
    add_xp(2)


def _edit_clipboard_item(item):
    """Редактировать элемент"""
    print(f"\n{CYAN}Current content:{RESET}\n{item['content']}\n")
    print(f"{CYAN}New content (empty line to finish):{RESET}")
    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)
    
    if lines:
        item['content'] = "\n".join(lines)
        item['time'] = datetime.now().isoformat()
        notify("Updated", "success")
def system_tools_menu():
    """Меню системных инструментов - 15 системных приложений"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    while True:
        header(t("system_tools").upper())
        
        print(f"0 - {t('back')}")
        print(f"\n{CYAN}━━━ System Maintenance ━━━{RESET}")
        print(f"1 - {t('system_cleaner')}")
        print(f"2 - {t('disk_defragmenter')}")
        print(f"3 - {t('system_restore')}")
        print(f"4 - {t('startup_manager')}")
        print(f"\n{CYAN}━━━ Performance ━━━{RESET}")
        print(f"5 - {t('performance_monitor')}")
        print(f"6 - {t('task_scheduler')}")
        print(f"7 - {t('energy_saver')}")
        print(f"\n{CYAN}━━━ Security ━━━{RESET}")
        print(f"8 - {t('firewall_manager')}")
        print(f"9 - {t('user_account_control')}")
        print(f"10 - {t('registry_editor')}")
        print(f"\n{CYAN}━━━ Hardware ━━━{RESET}")
        print(f"11 - {t('driver_manager')}")
        print(f"12 - {t('network_diagnostics')}")
        print(f"\n{CYAN}━━━ Utilities ━━━{RESET}")
        print(f"13 - {t('file_compressor')}")
        print(f"14 - {t('clipboard_manager')}")
        print(f"15 - {t('virtual_desktops')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            return
        elif choice == 1:
            system_cleaner_app()
        elif choice == 2:
            disk_defragmenter_app()
        elif choice == 3:
            system_restore_app()
        elif choice == 4:
            startup_manager_app()
        elif choice == 5:
            performance_monitor_app()
        elif choice == 6:
            task_scheduler_app()
        elif choice == 7:
            energy_saver_app()
        elif choice == 8:
            firewall_manager_app()
        elif choice == 9:
            user_account_control_app()
        elif choice == 10:
            registry_editor_app()
        elif choice == 11:
            driver_manager_app()
        elif choice == 12:
            network_diagnostics_app()
        elif choice == 13:
            file_compressor_app()
        elif choice == 14:
            clipboard_manager_app()
        elif choice == 15:
            virtual_desktops_app()
def system_cleaner_app():
    """Реальная очистка системы AirQuantinum"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("🧹 " + t("system_cleaner"))
    
    print(f"{CYAN}Analyzing AirQuantinum system...{RESET}\n")
    
    # Реальный подсчёт
    temp_count = 0
    temp_size = 0
    cache_count = 0
    cache_size = 0
    log_count = 0
    log_size = 0
    
    # Temp файлы
    if os.path.exists(AIRQ_TEMP):
        for dp, _, fns in os.walk(AIRQ_TEMP):
            for fn in fns:
                fp = os.path.join(dp, fn)
                try:
                    temp_size += os.path.getsize(fp)
                    temp_count += 1
                except:
                    pass
    
    # Cache файлы
    cache_dirs = [AIRQ_APPS_CACHE, AIRQ_SERVERS_CACHE, AIRQ_CLIPBOARD]
    for cd in cache_dirs:
        if os.path.exists(cd):
            for dp, _, fns in os.walk(cd):
                for fn in fns:
                    fp = os.path.join(dp, fn)
                    try:
                        cache_size += os.path.getsize(fp)
                        cache_count += 1
                    except:
                        pass
    
    # Старые логи (>30 дней)
    cutoff = time.time() - (30 * 24 * 3600)
    log_dirs = [AIRQ_LOGS_SYSTEM, AIRQ_LOGS_APPS, AIRQ_LOGS_SECURITY, AIRQ_LOGS_NETWORK]
    for ld in log_dirs:
        if os.path.exists(ld):
            for dp, _, fns in os.walk(ld):
                for fn in fns:
                    fp = os.path.join(dp, fn)
                    try:
                        if os.path.getmtime(fp) < cutoff:
                            log_size += os.path.getsize(fp)
                            log_count += 1
                    except:
                        pass
    
    total_count = temp_count + cache_count + log_count
    total_size = temp_size + cache_size + log_size
    
    print(f"{YELLOW}Found:{RESET}")
    print(f"  • Temporary files: {temp_count} ({format_size(temp_size)})")
    print(f"  • Cache data:      {cache_count} ({format_size(cache_size)})")
    print(f"  • Old log files:   {log_count} ({format_size(log_size)})")
    
    print(f"\n{GREEN}Total to clean: {total_count} files ({format_size(total_size)}){RESET}")
    
    if total_count == 0:
        print(f"\n{CYAN}System is already clean!{RESET}")
        input(t("press_enter"))
        return
    
    print(f"\n{YELLOW}Options:{RESET}")
    print(f"1 - Clean all")
    print(f"2 - Clean temp only")
    print(f"3 - Clean cache only")
    print(f"4 - Clean old logs only")
    print(f"0 - Cancel")
    
    choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
    
    if not choice or choice == 0:
        notify(t('operation_cancelled'), "warning")
        input(t("press_enter"))
        return
    
    print(f"\n{CYAN}Cleaning...{RESET}")
    
    cleaned = 0
    freed = 0
    
    targets = []
    if choice in [1, 2]:
        targets.append(AIRQ_TEMP)
    if choice in [1, 3]:
        targets.extend(cache_dirs)
    if choice in [1, 4]:
        # Старые логи
        for ld in log_dirs:
            if os.path.exists(ld):
                for dp, _, fns in os.walk(ld):
                    for fn in fns:
                        fp = os.path.join(dp, fn)
                        try:
                            if os.path.getmtime(fp) < cutoff:
                                size = os.path.getsize(fp)
                                os.remove(fp)
                                cleaned += 1
                                freed += size
                        except:
                            pass
    
    for target in targets:
        if os.path.exists(target):
            for dp, _, fns in os.walk(target):
                for fn in fns:
                    fp = os.path.join(dp, fn)
                    try:
                        size = os.path.getsize(fp)
                        os.remove(fp)
                        cleaned += 1
                        freed += size
                    except:
                        pass
    
    print(f"\n{GREEN}✓ Cleaning complete!{RESET}")
    print(f"  Removed: {cleaned} files")
    print(f"  Freed:   {format_size(freed)}")
    
    update_memory_usage()
    add_log("SUCCESS", f"System cleaned: {cleaned} files, {format_size(freed)} [4014]")
    add_xp(20)
    
    input(t("press_enter"))
def registry_editor_app():
    """Редактор реестра - системное приложение"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    if not developer_mode:
        notify("Developer Mode required for Registry Editor!", "error")
        input(t("press_enter"))
        return
    
    header("🔧 " + t("registry_editor"))
    
    registry_keys = [
        ("HKEY_CURRENT_USER\\Software\\AirQuantinum", "User settings"),
        ("HKEY_LOCAL_MACHINE\\SYSTEM\\CurrentControlSet", "System configuration"),
        ("HKEY_CLASSES_ROOT\\.airq", "AirQ file associations"),
        ("HKEY_CURRENT_USER\\Environment", "Environment variables"),
        ("HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft", "Windows compatibility")
    ]
    
    while True:
        print(f"{CYAN}Registry Keys:{RESET}\n")
        for i, (key, desc) in enumerate(registry_keys, 1):
            print(f"  {i}. {key}")
            print(f"     {DIM}{desc}{RESET}")
        
        print(f"\n0 - {t('back')}")
        print(f"E - Edit key")
        print(f"C - Create new key")
        print(f"D - Delete key")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ")
        
        if choice == "0":
            return
        elif choice.upper() == "E":
            key_num = safe_input("Select key to edit: ", int)
            if key_num and 1 <= key_num <= len(registry_keys):
                print(f"\n{CYAN}Editing: {registry_keys[key_num - 1][0]}{RESET}")
                print(f"{DIM}Value name:{RESET} ", end="")
                value_name = input()
                print(f"{DIM}New value:{RESET} ", end="")
                new_value = input()
                notify("Registry updated!", "success")
                add_xp(10)
        elif choice.upper() == "C":
            new_key = input(f"{YELLOW}New key path:{RESET} ")
            if new_key:
                registry_keys.append((new_key, "Custom key"))
                notify("Key created!", "success")
                add_xp(15)
        elif choice.upper() == "D":
            key_num = safe_input("Select key to delete: ", int)
            if key_num and 1 <= key_num <= len(registry_keys):
                deleted = registry_keys.pop(key_num - 1)
                notify(f"Key deleted: {deleted[0]}", "info")
                add_xp(5)
        
        input(t("press_enter"))

import threading
import time as time_module

# Глобальный список запущенных задач
_scheduled_threads = {}
_scheduler_running = False


def task_scheduler_app():
    """Реальный планировщик задач с threading"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    tasks_file = os.path.join(AIRQ_USERS, current_user.lower(), "config", "scheduled_tasks.airq")
    os.makedirs(os.path.dirname(tasks_file), exist_ok=True)
    
    tasks = load_airq_file(tasks_file) or []
    
    # Запустить планировщик если не запущен
    global _scheduler_running
    if not _scheduler_running:
        _start_scheduler(tasks_file)
    
    while True:
        header("⏰ Task Scheduler")
        
        # Перезагрузить актуальный список
        tasks = load_airq_file(tasks_file) or []
        
        if tasks:
            print(f"{CYAN}Tasks ({len(tasks)}):{RESET}\n")
            for i, task in enumerate(tasks, 1):
                status = f"{GREEN}● Active{RESET}" if task.get('active') else f"{DIM}○ Inactive{RESET}"
                trigger = task.get('trigger', 'manual')
                last_run = task.get('last_run', 'Never')[:16] if task.get('last_run') else 'Never'
                runs = task.get('runs', 0)
                
                print(f"  {i}. {task.get('name', 'Unnamed')}")
                print(f"     {status} | Trigger: {trigger}")
                print(f"     Action:   {task.get('action', 'log_message')}")
                print(f"     Runs:     {runs} | Last: {last_run}")
                print()
        else:
            print(f"  {DIM}No scheduled tasks{RESET}\n")
        
        print(f"{YELLOW}Actions:{RESET}")
        print(f"A - Add task | T - Toggle | E - Edit | D - Delete")
        print(f"R - Run now | L - View logs | 0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            save_airq_file(tasks_file, tasks)
            return
        elif choice == "A":
            _add_scheduled_task(tasks)
            save_airq_file(tasks_file, tasks)
        elif choice == "T" and tasks:
            num = safe_input("Toggle #: ", int)
            if num and 1 <= num <= len(tasks):
                tasks[num-1]['active'] = not tasks[num-1].get('active', True)
                save_airq_file(tasks_file, tasks)
                notify("Toggled", "success")
        elif choice == "E" and tasks:
            num = safe_input("Edit #: ", int)
            if num and 1 <= num <= len(tasks):
                _edit_scheduled_task(tasks[num-1])
                save_airq_file(tasks_file, tasks)
        elif choice == "D" and tasks:
            num = safe_input("Delete #: ", int)
            if num and 1 <= num <= len(tasks):
                if input(f"{RED_TEXT}Delete '{tasks[num-1]['name']}'? (yes/no):{RESET} ").lower() == "yes":
                    del tasks[num-1]
                    save_airq_file(tasks_file, tasks)
                    notify("Deleted", "success")
        elif choice == "R" and tasks:
            num = safe_input("Run task #: ", int)
            if num and 1 <= num <= len(tasks):
                _execute_task(tasks[num-1])
                tasks[num-1]['last_run'] = datetime.now().isoformat()
                tasks[num-1]['runs'] = tasks[num-1].get('runs', 0) + 1
                save_airq_file(tasks_file, tasks)
        elif choice == "L":
            _view_scheduler_logs()


def _add_scheduled_task(tasks):
    """Добавить задачу"""
    name = input(f"{YELLOW}Task name:{RESET} ").strip()
    if not name:
        return
    
    print(f"\n{CYAN}Trigger type:{RESET}")
    print(f"1 - Interval (every X seconds)")
    print(f"2 - At specific time (HH:MM)")
    print(f"3 - On startup")
    print(f"4 - Manual only")
    
    trig = safe_input(f"{YELLOW}>{RESET} ", int)
    
    trigger = "manual"
    trigger_value = None
    
    if trig == 1:
        secs = safe_input("Interval seconds (10-86400): ", int)
        if secs and 10 <= secs <= 86400:
            trigger = f"interval:{secs}"
            trigger_value = secs
    elif trig == 2:
        tm = input(f"{YELLOW}Time (HH:MM):{RESET} ").strip()
        if ":" in tm:
            try:
                h, m = map(int, tm.split(":"))
                if 0 <= h < 24 and 0 <= m < 60:
                    trigger = f"daily:{h:02d}:{m:02d}"
                    trigger_value = tm
            except:
                pass
    elif trig == 3:
        trigger = "startup"
    
    print(f"\n{CYAN}Action:{RESET}")
    print(f"1 - Log message")
    print(f"2 - Show notification")
    print(f"3 - Create backup")
    print(f"4 - Clean cache")
    print(f"5 - Save user data")
    
    act = safe_input(f"{YELLOW}>{RESET} ", int)
    actions = {
        1: "log_message",
        2: "notify",
        3: "backup",
        4: "clean_cache",
        5: "save_user"
    }
    action = actions.get(act, "log_message")
    
    # Доп параметр для некоторых действий
    action_param = ""
    if action in ["log_message", "notify"]:
        action_param = input(f"{YELLOW}Message:{RESET} ").strip() or f"Task {name} executed"
    
    tasks.append({
        "id": max([t.get('id', 0) for t in tasks], default=0) + 1,
        "name": name,
        "trigger": trigger,
        "trigger_value": trigger_value,
        "action": action,
        "action_param": action_param,
        "active": True,
        "runs": 0,
        "last_run": None,
        "created": datetime.now().isoformat()
    })
    
    notify(f"Task '{name}' scheduled", "success")
    add_xp(10)


def _edit_scheduled_task(task):
    """Редактировать задачу"""
    new_name = input(f"{YELLOW}Name [{task['name']}]:{RESET} ").strip()
    if new_name:
        task['name'] = new_name
    
    if task.get('action') in ['log_message', 'notify']:
        new_param = input(f"{YELLOW}Message [{task.get('action_param', '')}]:{RESET} ").strip()
        if new_param:
            task['action_param'] = new_param
    
    notify("Updated", "success")


def _execute_task(task):
    """Выполнить задачу"""
    action = task.get('action', 'log_message')
    param = task.get('action_param', '')
    
    try:
        if action == "log_message":
            add_log("INFO", f"[Scheduler] {param or task['name']} [3009]")
            print(f"{GREEN}✓ Logged: {param}{RESET}")
        elif action == "notify":
            notify(f"[Task] {param or task['name']}", "info")
        elif action == "backup":
            _create_user_backup_silent()
            print(f"{GREEN}✓ Backup created{RESET}")
        elif action == "clean_cache":
            count = _clean_cache_silent()
            print(f"{GREEN}✓ Cleaned {count} files{RESET}")
        elif action == "save_user":
            user_data = get_current_user_data()
            if user_data:
                update_user_data(user_data)
            print(f"{GREEN}✓ User data saved{RESET}")
        
        add_log("SUCCESS", f"Task '{task['name']}' executed [4015]")
        time.sleep(1)
    except Exception as e:
        add_log("ERROR", f"Task '{task['name']}' failed: {e} [1019]")
        notify(f"Task failed: {e}", "error")


def _create_user_backup_silent():
    """Тихое создание бэкапа пользователя"""
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(AIRQ_BACKUPS_AUTO, f"scheduled_{current_user}_{timestamp}.zip")
    os.makedirs(AIRQ_BACKUPS_AUTO, exist_ok=True)
    
    try:
        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for dp, _, files in os.walk(user_dir):
                for f in files:
                    fp = os.path.join(dp, f)
                    arc = os.path.relpath(fp, user_dir)
                    try:
                        zf.write(fp, arc)
                    except:
                        pass
        return True
    except:
        return False


def _clean_cache_silent():
    """Тихая очистка кэша"""
    count = 0
    targets = [AIRQ_TEMP, AIRQ_APPS_CACHE, AIRQ_SERVERS_CACHE]
    for target in targets:
        if os.path.exists(target):
            for dp, _, files in os.walk(target):
                for f in files:
                    try:
                        os.remove(os.path.join(dp, f))
                        count += 1
                    except:
                        pass
    update_memory_usage()
    return count


def _start_scheduler(tasks_file):
    """Запустить фоновый планировщик"""
    global _scheduler_running
    _scheduler_running = True
    
    def scheduler_loop():
        last_check = {}
        while _scheduler_running:
            try:
                tasks = load_airq_file(tasks_file) or []
                now = datetime.now()
                
                for task in tasks:
                    if not task.get('active'):
                        continue
                    
                    trigger = task.get('trigger', 'manual')
                    task_id = task.get('id', 0)
                    
                    if trigger.startswith('interval:'):
                        try:
                            interval = int(trigger.split(':')[1])
                            last = last_check.get(task_id, 0)
                            if time_module.time() - last >= interval:
                                _execute_task_quiet(task)
                                last_check[task_id] = time_module.time()
                                task['last_run'] = now.isoformat()
                                task['runs'] = task.get('runs', 0) + 1
                                save_airq_file(tasks_file, tasks)
                        except:
                            pass
                    elif trigger.startswith('daily:'):
                        try:
                            tm = trigger.split(':', 1)[1]
                            h, m = map(int, tm.split(':'))
                            if now.hour == h and now.minute == m:
                                key = f"{task_id}_{now.strftime('%Y%m%d')}"
                                if key not in last_check:
                                    _execute_task_quiet(task)
                                    last_check[key] = True
                                    task['last_run'] = now.isoformat()
                                    task['runs'] = task.get('runs', 0) + 1
                                    save_airq_file(tasks_file, tasks)
                        except:
                            pass
                
                time_module.sleep(5)
            except:
                time_module.sleep(10)
    
    th = threading.Thread(target=scheduler_loop, daemon=True)
    th.start()
    _scheduled_threads['main'] = th


def _execute_task_quiet(task):
    """Тихое выполнение задачи (для фонового планировщика)"""
    action = task.get('action', 'log_message')
    param = task.get('action_param', '')
    
    try:
        if action == "log_message":
            add_log("INFO", f"[Auto] {param or task['name']} [3010]")
        elif action == "backup":
            _create_user_backup_silent()
            add_log("SUCCESS", f"[Auto] Backup by '{task['name']}' [4016]")
        elif action == "clean_cache":
            count = _clean_cache_silent()
            add_log("SUCCESS", f"[Auto] Cleaned {count} files [4017]")
        elif action == "save_user":
            user_data = get_current_user_data()
            if user_data:
                update_user_data(user_data)
    except Exception as e:
        add_log("ERROR", f"[Auto] Task '{task['name']}' failed: {e} [1020]")


def _view_scheduler_logs():
    """Просмотр логов планировщика"""
    header("📋 Scheduler Logs")
    
    scheduler_logs = [log for log in system_logs if '[Auto]' in log.get('message', '') or '[Scheduler]' in log.get('message', '')]
    
    if not scheduler_logs:
        print(f"{DIM}No scheduler logs yet{RESET}")
    else:
        for log in scheduler_logs[-20:]:
            time_str = log['time'][11:19] if len(log['time']) > 11 else ""
            level = log['level']
            color = GREEN if level == "SUCCESS" else (RED_TEXT if level == "ERROR" else CYAN)
            print(f"  {time_str} {color}[{level}]{RESET} {log['message']}")
    
    input(f"\n{t('press_enter')}")
def firewall_manager_app():
    """Менеджер брандмауэра с persistent хранением"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("🛡️ " + t("firewall_manager"))
    
    # Загрузка правил из конфига безопасности
    sec_file = os.path.join(AIRQ_CONFIG_SECURITY, "security.json")
    sec_data = {}
    try:
        if os.path.exists(sec_file):
            with open(sec_file, 'r') as f:
                sec_data = json.load(f)
    except:
        pass
    
    if "firewall_rules" not in sec_data or not sec_data["firewall_rules"]:
        sec_data["firewall_rules"] = [
            {"app": "AirQuantinum Discovery", "port": DISCOVERY_PORT, "protocol": "UDP", "allowed": True},
            {"app": "AirQuantinum Game", "port": GAME_PORT, "protocol": "TCP", "allowed": True},
            {"app": "HTTP", "port": 80, "protocol": "TCP", "allowed": True},
            {"app": "HTTPS", "port": 443, "protocol": "TCP", "allowed": True},
            {"app": "SSH", "port": 22, "protocol": "TCP", "allowed": False},
        ]
    
    rules = sec_data["firewall_rules"]
    
    while True:
        print(f"{CYAN}Firewall Rules ({len(rules)}):{RESET}\n")
        for i, rule in enumerate(rules, 1):
            status = f"{GREEN}✅ Allowed{RESET}" if rule['allowed'] else f"{RED_TEXT}❌ Blocked{RESET}"
            print(f"  {i}. {rule['app']:<25} {rule['port']:>5}/{rule['protocol']:<4} {status}")
        
        print(f"\n{CYAN}Statistics:{RESET}")
        allowed = sum(1 for r in rules if r['allowed'])
        blocked = sum(1 for r in rules if not r['allowed'])
        print(f"  Allowed: {GREEN}{allowed}{RESET}  |  Blocked: {RED_TEXT}{blocked}{RESET}")
        
        print(f"\n0 - {t('back')}")
        print(f"T - Toggle rule")
        print(f"A - Add rule")
        print(f"R - Remove rule")
        print(f"E - Export rules")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            # Сохранить изменения
            sec_data["firewall_rules"] = rules
            try:
                with open(sec_file, 'w') as f:
                    json.dump(sec_data, f, indent=2)
                add_log("INFO", "Firewall rules saved [3011]")
            except Exception as e:
                add_log("ERROR", f"Failed to save firewall: {e} [1021]")
            return
        elif choice == "T":
            rule_num = safe_input("Select rule to toggle: ", int)
            if rule_num and 1 <= rule_num <= len(rules):
                rules[rule_num - 1]['allowed'] = not rules[rule_num - 1]['allowed']
                status = "allowed" if rules[rule_num - 1]['allowed'] else "blocked"
                notify(f"Rule {status}!", "success")
                add_xp(5)
        elif choice == "A":
            app = input(f"{YELLOW}Application name:{RESET} ").strip()
            if app:
                port = safe_input("Port: ", int)
                proto = input(f"{YELLOW}Protocol (TCP/UDP):{RESET} ").upper() or "TCP"
                if port and 1 <= port <= 65535:
                    rules.append({
                        "app": app,
                        "port": port,
                        "protocol": proto if proto in ["TCP", "UDP"] else "TCP",
                        "allowed": True
                    })
                    notify("Rule added!", "success")
                    add_xp(10)
        elif choice == "R":
            rule_num = safe_input("Select rule to remove: ", int)
            if rule_num and 1 <= rule_num <= len(rules):
                removed = rules.pop(rule_num - 1)
                notify(f"Removed: {removed['app']}", "info")
        elif choice == "E":
            filename = f"firewall_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = os.path.join(AIRQ_EXPORT, filename)
            try:
                with open(filepath, 'w') as f:
                    json.dump(rules, f, indent=2)
                notify(f"Exported: {filename}", "success")
            except Exception as e:
                notify(f"Export failed: {e}", "error")
        
        input(t("press_enter"))
def driver_manager_app():
    """Менеджер драйверов AirQuantinum (виртуальных)"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("💾 " + t("driver_manager"))
    
    # Реальные драйверы AirQuantinum хранятся в файле
    drivers_file = os.path.join(AIRQ_SYSTEM_DRIVERS, "drivers.json")
    
    drivers = []
    try:
        if os.path.exists(drivers_file):
            with open(drivers_file, 'r') as f:
                drivers = json.load(f)
    except:
        pass
    
    if not drivers:
        # Дефолтные драйверы AirQuantinum
        drivers = [
            {"name": "AirQuantinum Display Driver", "version": "1.4.31", "status": "Loaded", "device": "Virtual Display", "type": "system"},
            {"name": "AirQuantinum Audio Driver", "version": "1.4.31", "status": "Loaded", "device": "Virtual Sound", "type": "system"},
            {"name": "AirQuantinum Network Driver", "version": "1.4.31", "status": "Loaded", "device": "Virtual NIC", "type": "system"},
            {"name": "AirQuantinum Filesystem", "version": "1.4.31", "status": "Loaded", "device": "AQ-FS", "type": "system"},
            {"name": "AirQuantinum Kernel Driver", "version": KERNEL_VERSION, "status": "Loaded", "device": "AQ-Core", "type": "kernel"},
        ]
        
        # Сохранить
        try:
            os.makedirs(AIRQ_SYSTEM_DRIVERS, exist_ok=True)
            with open(drivers_file, 'w') as f:
                json.dump(drivers, f, indent=2)
        except:
            pass
    
    while True:
        print(f"{CYAN}AirQuantinum Drivers ({len(drivers)}):{RESET}\n")
        for i, driver in enumerate(drivers, 1):
            status_color = GREEN if driver['status'] == "Loaded" else (YELLOW if "update" in driver['status'].lower() else RED_TEXT)
            type_badge = f"{CYAN}[K]{RESET}" if driver.get('type') == 'kernel' else f"{YELLOW}[S]{RESET}"
            print(f"  {i}. {type_badge} {driver['name']}")
            print(f"      Device:  {driver['device']}")
            print(f"      Version: {driver['version']}")
            print(f"      Status:  {status_color}{driver['status']}{RESET}")
            print()
        
        print(f"0 - {t('back')}")
        print(f"R - Reload driver")
        print(f"S - Scan for drivers")
        print(f"I - Driver info")
        print(f"U - Update all")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            try:
                with open(drivers_file, 'w') as f:
                    json.dump(drivers, f, indent=2)
            except:
                pass
            return
        elif choice == "R":
            num = safe_input("Driver to reload: ", int)
            if num and 1 <= num <= len(drivers):
                print(f"\n{CYAN}Reloading {drivers[num-1]['name']}...{RESET}")
                time.sleep(0.5)
                drivers[num-1]['status'] = "Loaded"
                notify("Driver reloaded!", "success")
                add_xp(10)
        elif choice == "S":
            print(f"\n{CYAN}Scanning for AirQuantinum devices...{RESET}")
            time.sleep(1)
            
            # Реальный поиск устройств
            net_info = get_real_network_info()
            new_devices = 0
            
            for iface in net_info['interfaces']:
                exists = any(d.get('device') == iface['name'] for d in drivers)
                if not exists:
                    drivers.append({
                        "name": f"Network Adapter ({iface['name']})",
                        "version": "auto-detected",
                        "status": "Loaded",
                        "device": iface['name'],
                        "type": "hardware"
                    })
                    new_devices += 1
            
            if new_devices:
                notify(f"Found {new_devices} new device(s)", "success")
                add_xp(15)
            else:
                notify("All devices already configured", "info")
        elif choice == "I":
            num = safe_input("Driver info: ", int)
            if num and 1 <= num <= len(drivers):
                d = drivers[num-1]
                print(f"\n{CYAN}{'═' * 45}{RESET}")
                print(f"  Driver: {d['name']}")
                print(f"  Device: {d['device']}")
                print(f"  Version: {d['version']}")
                print(f"  Status: {d['status']}")
                print(f"  Type: {d.get('type', 'unknown')}")
                print(f"{CYAN}{'═' * 45}{RESET}")
                input(t("press_enter"))
        elif choice == "U":
            print(f"\n{CYAN}Updating drivers...{RESET}")
            for d in drivers:
                if d.get('type') != 'kernel':
                    d['version'] = VERSION
                    d['status'] = "Loaded"
            notify("All drivers updated to current version", "success")
            add_xp(20)
def disk_defragmenter_app():
    """Дефрагментатор AirQuantinum (реальная оптимизация файловой системы)"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("📊 " + t("disk_defragmenter"))
    
    while True:
        # Анализ AirQuantinum партиции
        update_memory_usage()
        
        # Считаем "фрагментацию" как количество мелких файлов
        small_files = 0
        large_files = 0
        empty_dirs = 0
        total_files = 0
        
        for dirpath, dirnames, filenames in os.walk(AIRQ_ROOT):
            if not dirnames and not filenames:
                empty_dirs += 1
            for f in filenames:
                fp = os.path.join(dirpath, f)
                try:
                    size = os.path.getsize(fp)
                    if size < 1024:
                        small_files += 1
                    else:
                        large_files += 1
                    total_files += 1
                except:
                    pass
        
        fragmentation = (small_files / total_files * 100) if total_files > 0 else 0
        
        # Статус
        if fragmentation > 50:
            frag_status = "High"
            frag_color = RED_TEXT
        elif fragmentation > 20:
            frag_status = "Medium"
            frag_color = YELLOW
        else:
            frag_status = "Low"
            frag_color = GREEN
        
        print(f"{CYAN}AirQuantinum Partition Analysis:{RESET}\n")
        print(f"  Total files:     {total_files}")
        print(f"  Small files:     {small_files} (< 1 KB)")
        print(f"  Large files:     {large_files}")
        print(f"  Empty dirs:      {empty_dirs}")
        print(f"  Fragmentation:   {frag_color}{fragmentation:.1f}% ({frag_status}){RESET}")
        print(f"  Used space:      {format_size(AQ_MEMORY_USED)}")
        print(f"  Total capacity:  {format_size(AQ_MEMORY_LIMIT)}")
        
        print(f"\n{YELLOW}Options:{RESET}")
        print(f"O - Optimize (consolidate cache files)")
        print(f"E - Remove empty directories")
        print(f"C - Compact filesystem")
        print(f"R - Refresh analysis")
        print(f"0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            return
        elif choice == "O":
            print(f"\n{CYAN}Optimizing AirQuantinum filesystem...{RESET}")
            
            # Удаляем .tmp файлы
            removed = 0
            for dirpath, _, filenames in os.walk(AIRQ_TEMP):
                for f in filenames:
                    if f.endswith('.tmp') or f.startswith('.cache'):
                        try:
                            os.remove(os.path.join(dirpath, f))
                            removed += 1
                        except:
                            pass
            
            # Чистим кэш приложений (старше 7 дней)
            cutoff = time.time() - (7 * 24 * 3600)
            cache_removed = 0
            if os.path.exists(AIRQ_APPS_CACHE):
                for dirpath, _, filenames in os.walk(AIRQ_APPS_CACHE):
                    for f in filenames:
                        fp = os.path.join(dirpath, f)
                        try:
                            if os.path.getmtime(fp) < cutoff:
                                os.remove(fp)
                                cache_removed += 1
                        except:
                            pass
            
            print(f"\n{GREEN}✓ Optimization complete!{RESET}")
            print(f"  Removed temp files: {removed}")
            print(f"  Removed old cache:  {cache_removed}")
            update_memory_usage()
            add_xp(25)
            input(t("press_enter"))
        elif choice == "E":
            print(f"\n{CYAN}Removing empty directories...{RESET}")
            removed = 0
            # Идём снизу вверх
            for dirpath, dirnames, filenames in os.walk(AIRQ_ROOT, topdown=False):
                # Не удаляем основные директории
                if dirpath in ALL_DIRECTORIES:
                    continue
                if not dirnames and not filenames:
                    try:
                        os.rmdir(dirpath)
                        removed += 1
                    except:
                        pass
            
            notify(f"Removed {removed} empty directories", "success")
            add_xp(10)
            input(t("press_enter"))
        elif choice == "C":
            print(f"\n{CYAN}Compacting filesystem...{RESET}")
            print(f"{DIM}Re-saving all .airq files{RESET}")
            
            compacted = 0
            for dirpath, _, filenames in os.walk(AIRQ_ROOT):
                for f in filenames:
                    if f.endswith('.airq'):
                        fp = os.path.join(dirpath, f)
                        try:
                            data = load_airq_file(fp)
                            if data is not None:
                                save_airq_file(fp, data)
                                compacted += 1
                        except:
                            pass
            
            notify(f"Compacted {compacted} files", "success")
            update_memory_usage()
            add_xp(20)
            input(t("press_enter"))
        elif choice == "R":
            continue
def system_restore_app():
    """Реальное восстановление через бэкапы AirQuantinum"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    while True:
        header("🔄 System Restore")
        
        # Сканируем РЕАЛЬНЫЕ точки восстановления
        restore_points = []
        
        # Из auto backups
        if os.path.exists(AIRQ_BACKUPS_AUTO):
            for f in os.listdir(AIRQ_BACKUPS_AUTO):
                fp = os.path.join(AIRQ_BACKUPS_AUTO, f)
                if os.path.isfile(fp) and f.endswith('.zip'):
                    restore_points.append({
                        "name": f,
                        "path": fp,
                        "size": os.path.getsize(fp),
                        "date": datetime.fromtimestamp(os.path.getmtime(fp)).strftime("%Y-%m-%d %H:%M"),
                        "type": "Auto",
                        "mtime": os.path.getmtime(fp)
                    })
        
        # Из manual backups
        if os.path.exists(AIRQ_BACKUPS_MANUAL):
            for f in os.listdir(AIRQ_BACKUPS_MANUAL):
                fp = os.path.join(AIRQ_BACKUPS_MANUAL, f)
                if os.path.isfile(fp) and f.endswith('.zip'):
                    restore_points.append({
                        "name": f,
                        "path": fp,
                        "size": os.path.getsize(fp),
                        "date": datetime.fromtimestamp(os.path.getmtime(fp)).strftime("%Y-%m-%d %H:%M"),
                        "type": "Manual",
                        "mtime": os.path.getmtime(fp)
                    })
        
        # Сортировка по времени
        restore_points.sort(key=lambda x: x['mtime'], reverse=True)
        
        if restore_points:
            print(f"{CYAN}Available restore points ({len(restore_points)}):{RESET}\n")
            for i, rp in enumerate(restore_points[:15], 1):
                type_color = GREEN if rp['type'] == "Manual" else CYAN
                print(f"  {i}. {type_color}[{rp['type']}]{RESET} {rp['name']}")
                print(f"     Date: {rp['date']} | Size: {format_size(rp['size'])}")
                print()
        else:
            print(f"  {DIM}No restore points found{RESET}\n")
            print(f"  {CYAN}Tip: Create restore points via Backup Tool{RESET}\n")
        
        print(f"{YELLOW}Actions:{RESET}")
        print(f"C - Create restore point (manual)")
        print(f"R - Restore from point")
        print(f"V - View point contents")
        print(f"D - Delete restore point")
        print(f"0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            return
        elif choice == "C":
            _create_restore_point()
        elif choice == "R" and restore_points:
            num = safe_input("Restore from #: ", int)
            if num and 1 <= num <= len(restore_points):
                _restore_from_point(restore_points[num-1])
        elif choice == "V" and restore_points:
            num = safe_input("View #: ", int)
            if num and 1 <= num <= len(restore_points):
                _view_restore_point(restore_points[num-1])
        elif choice == "D" and restore_points:
            num = safe_input("Delete #: ", int)
            if num and 1 <= num <= len(restore_points):
                _delete_restore_point(restore_points[num-1])









def _create_restore_point():
    """Создать точку восстановления"""
    name = input(f"{YELLOW}Restore point name:{RESET} ").strip()
    if not name:
        name = f"manual_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # Очистка имени
    safe_name = "".join(c if c.isalnum() or c in "._- " else "_" for c in name)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(AIRQ_BACKUPS_MANUAL, f"restore_{safe_name}_{timestamp}.zip")
    os.makedirs(AIRQ_BACKUPS_MANUAL, exist_ok=True)
    
    print(f"\n{CYAN}Creating restore point...{RESET}")
    
    # Что бэкапим
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    
    try:
        file_count = 0
        with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            # Пользовательские данные
            for dp, _, files in os.walk(user_dir):
                for f in files:
                    fp = os.path.join(dp, f)
                    arc = os.path.join("user_data", os.path.relpath(fp, user_dir))
                    try:
                        zf.write(fp, arc)
                        file_count += 1
                        if file_count % 20 == 0:
                            print(f"\r  Processed {file_count} files...", end="", flush=True)
                    except:
                        pass
            
            # Конфиги системы
            for config_dir in [AIRQ_CONFIG_BIOS, AIRQ_CONFIG_NETWORK, AIRQ_CONFIG_SECURITY, AIRQ_CONFIG_STARTUP]:
                if os.path.exists(config_dir):
                    for dp, _, files in os.walk(config_dir):
                        for f in files:
                            fp = os.path.join(dp, f)
                            arc = os.path.join("config", os.path.relpath(fp, AIRQ_CONFIG))
                            try:
                                zf.write(fp, arc)
                                file_count += 1
                            except:
                                pass
            
            # Метаданные точки восстановления
            metadata = {
                "name": name,
                "created": datetime.now().isoformat(),
                "version": VERSION,
                "user": current_user,
                "file_count": file_count
            }
            zf.writestr("restore_point.meta.json", json.dumps(metadata, indent=2))
        
        size = os.path.getsize(backup_path)
        print(f"\n\n{GREEN}✓ Restore point created!{RESET}")
        print(f"  Name:  {name}")
        print(f"  Files: {file_count}")
        print(f"  Size:  {format_size(size)}")
        
        add_log("SUCCESS", f"Restore point created: {name} [4021]")
        update_memory_usage()
        add_xp(20)
    except Exception as e:
        notify(f"Failed: {e}", "error")
    
    input(t("press_enter"))


def _restore_from_point(rp):
    """Восстановить из точки"""
    print(f"\n{YELLOW}{'═' * 50}{RESET}")
    print(f"{YELLOW}WARNING! System restore will:{RESET}")
    print(f"  • Overwrite current user data")
    print(f"  • Restore system configurations")
    print(f"  • Cannot be undone")
    print(f"{YELLOW}{'═' * 50}{RESET}")
    
    print(f"\nRestore point: {rp['name']}")
    print(f"Created: {rp['date']}")
    print(f"Size: {format_size(rp['size'])}")
    
    confirm = input(f"\n{RED_TEXT}Type 'RESTORE' to confirm:{RESET} ")
    if confirm != "RESTORE":
        notify("Cancelled", "info")
        input(t("press_enter"))
        return
    
    print(f"\n{CYAN}Creating safety backup first...{RESET}")
    _create_user_backup_silent()
    
    print(f"{CYAN}Restoring...{RESET}")
    
    try:
        with zipfile.ZipFile(rp['path'], 'r') as zf:
            # Извлекаем во временную папку
            temp_dir = os.path.join(AIRQ_TEMP, f"restore_{int(time.time())}")
            os.makedirs(temp_dir, exist_ok=True)
            
            zf.extractall(temp_dir)
            
            # Восстанавливаем user_data
            src_user = os.path.join(temp_dir, "user_data")
            dst_user = os.path.join(AIRQ_USERS, current_user.lower())
            
            if os.path.exists(src_user):
                for dp, _, files in os.walk(src_user):
                    for f in files:
                        src = os.path.join(dp, f)
                        rel = os.path.relpath(src, src_user)
                        dst = os.path.join(dst_user, rel)
                        os.makedirs(os.path.dirname(dst), exist_ok=True)
                        try:
                            shutil.copy2(src, dst)
                        except:
                            pass
            
            # Восстанавливаем config
            src_config = os.path.join(temp_dir, "config")
            if os.path.exists(src_config):
                for dp, _, files in os.walk(src_config):
                    for f in files:
                        src = os.path.join(dp, f)
                        rel = os.path.relpath(src, src_config)
                        dst = os.path.join(AIRQ_CONFIG, rel)
                        os.makedirs(os.path.dirname(dst), exist_ok=True)
                        try:
                            shutil.copy2(src, dst)
                        except:
                            pass
            
            # Удаляем временное
            try:
                shutil.rmtree(temp_dir)
            except:
                pass
        print(f"\n{GREEN}✓ System restored successfully!{RESET}")
        print(f"{YELLOW}Restart AirQuantinum for full effect{RESET}")
        
        add_log("SUCCESS", f"System restored from: {rp['name']} [4022]")
        update_memory_usage()
        add_xp(30)
    except Exception as e:
        notify(f"Restore failed: {e}", "error")
        add_log("ERROR", f"Restore failed: {e} [1023]")
    
    input(t("press_enter"))


def _view_restore_point(rp):
    """Просмотр содержимого точки восстановления"""
    header(f"📦 {rp['name']}")
    
    try:
        with zipfile.ZipFile(rp['path'], 'r') as zf:
            # Метаданные
            try:
                meta_data = zf.read("restore_point.meta.json").decode('utf-8')
                meta = json.loads(meta_data)
                print(f"{CYAN}Metadata:{RESET}")
                print(f"  Name:    {meta.get('name')}")
                print(f"  Created: {meta.get('created', '')[:19]}")
                print(f"  Version: {meta.get('version')}")
                print(f"  User:    {meta.get('user')}")
                print(f"  Files:   {meta.get('file_count')}")
            except:
                print(f"{DIM}(no metadata){RESET}")
            
            print(f"\n{CYAN}Contents:{RESET}")
            
            # Категоризация
            user_files = 0
            config_files = 0
            other_files = 0
            total_size = 0
            
            for info in zf.infolist():
                total_size += info.file_size
                if info.filename.startswith("user_data/"):
                    user_files += 1
                elif info.filename.startswith("config/"):
                    config_files += 1
                else:
                    other_files += 1
            
            print(f"  User files:   {user_files}")
            print(f"  Config files: {config_files}")
            print(f"  Other:        {other_files}")
            print(f"  Total size:   {format_size(total_size)}")
    except Exception as e:
        notify(f"Cannot read: {e}", "error")
    
    input(f"\n{t('press_enter')}")


def _delete_restore_point(rp):
    """Удалить точку восстановления"""
    if input(f"\n{RED_TEXT}Delete '{rp['name']}'? (yes/no):{RESET} ").lower() == "yes":
        try:
            os.remove(rp['path'])
            notify("Restore point deleted", "success")
            update_memory_usage()
            add_log("INFO", f"Restore point deleted: {rp['name']} [3013]")
        except Exception as e:
            notify(f"Delete failed: {e}", "error")
    input(t("press_enter"))        

def performance_monitor_app():
    """Реальный монитор производительности"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("📈 " + t("performance_monitor"))
    
    while True:
        stats = get_system_stats()
        mem_info = get_real_memory_info()
        disk_info = get_real_disk_info()
        cpu_info = get_real_cpu_info()
        
        # Bars
        cpu_bar = "█" * int(stats['cpu_usage'] / 5) + "░" * (20 - int(stats['cpu_usage'] / 5))
        mem_bar = "█" * int(mem_info['percent'] / 5) + "░" * (20 - int(mem_info['percent'] / 5))
        disk_bar = "█" * int(disk_info['percent'] / 5) + "░" * (20 - int(disk_info['percent'] / 5))
        
        aq_percent = (AQ_MEMORY_USED / AQ_MEMORY_LIMIT * 100) if AQ_MEMORY_LIMIT else 0
        aq_bar = "█" * int(aq_percent / 5) + "░" * (20 - int(aq_percent / 5))
        
        print(f"{CYAN}System Performance (Real-time):{RESET}\n")
        print(f"  CPU:         [{cpu_bar}] {stats['cpu_usage']:5.1f}%  ({cpu_info['cores']} cores)")
        print(f"  Memory:      [{mem_bar}] {mem_info['percent']:5.1f}%  ({format_size(mem_info['used'])} / {format_size(mem_info['total'])})")
        print(f"  Disk:        [{disk_bar}] {disk_info['percent']:5.1f}%  ({format_size(disk_info['free'])} free)")
        print(f"  AirQuantinum:[{aq_bar}] {aq_percent:5.1f}%  ({format_size(AQ_MEMORY_USED)} / {format_size(AQ_MEMORY_LIMIT)})")
        
        print(f"\n{CYAN}System Info:{RESET}")
        print(f"  Uptime:           {stats['uptime']}")
        print(f"  System uptime:    {stats['uptime_seconds']} sec")
        print(f"  AQ processes:     {stats['process_count']}")
        print(f"  CPU frequency:    {cpu_info['frequency']} MHz")
        
        print(f"\n{CYAN}Options:{RESET}")
        print(f"R - Refresh")
        print(f"L - Live monitoring (Ctrl+C to stop)")
        print(f"E - Export report")
        print(f"0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            return
        elif choice == "L":
            print(f"\n{CYAN}Live monitoring (Ctrl+C to stop)...{RESET}\n")
            try:
                while True:
                    s = get_system_stats()
                    m = get_real_memory_info()
                    print(f"\r  CPU: {s['cpu_usage']:5.1f}% | "
                          f"Memory: {m['percent']:5.1f}% | "
                          f"AQ: {(AQ_MEMORY_USED/AQ_MEMORY_LIMIT*100):.1f}% | "
                          f"Processes: {s['process_count']}", end="", flush=True)
                    time.sleep(1)
            except KeyboardInterrupt:
                print()
        elif choice == "E":
            _export_performance_report(stats, mem_info, disk_info, cpu_info)


def _export_performance_report(stats, mem, disk, cpu):
    """Экспортировать отчёт производительности"""
    filename = f"perf_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    filepath = os.path.join(AIRQ_EXPORT, filename)
    os.makedirs(AIRQ_EXPORT, exist_ok=True)
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"AirQuantinum Performance Report\n")
            f.write(f"Generated: {datetime.now().isoformat()}\n")
            f.write(f"Version: {VERSION} ({CODENAME})\n")
            f.write("=" * 60 + "\n\n")
            
            f.write(f"CPU\n")
            f.write(f"  Name:      {cpu['name']}\n")
            f.write(f"  Cores:     {cpu['cores']}\n")
            f.write(f"  Frequency: {cpu['frequency']} MHz\n")
            f.write(f"  Usage:     {stats['cpu_usage']:.1f}%\n\n")
            
            f.write(f"MEMORY\n")
            f.write(f"  Total:     {format_size(mem['total'])}\n")
            f.write(f"  Used:      {format_size(mem['used'])} ({mem['percent']:.1f}%)\n")
            f.write(f"  Free:      {format_size(mem['available'])}\n\n")
            
            f.write(f"DISK\n")
            f.write(f"  Total:     {format_size(disk['total'])}\n")
            f.write(f"  Used:      {format_size(disk['used'])} ({disk['percent']:.1f}%)\n")
            f.write(f"  Free:      {format_size(disk['free'])}\n\n")
            
            f.write(f"AIRQUANTINUM\n")
            f.write(f"  Memory limit: {format_size(AQ_MEMORY_LIMIT)}\n")
            f.write(f"  Memory used:  {format_size(AQ_MEMORY_USED)}\n")
            f.write(f"  Processes:    {stats['process_count']}\n")
            f.write(f"  Uptime:       {stats['uptime']}\n")
        
        notify(f"Report saved: {filename}", "success")
        add_xp(10)
    except Exception as e:
        notify(f"Export failed: {e}", "error")
# Глобальный режим энергосбережения
_energy_mode = "balanced"
_energy_settings_cache = None


def energy_saver_app():
    """Реальный энергосберегающий режим"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    energy_file = os.path.join(AIRQ_USERS, current_user.lower(), "config", "energy.airq")
    os.makedirs(os.path.dirname(energy_file), exist_ok=True)
    
    global _energy_mode, _energy_settings_cache
    
    settings = load_airq_file(energy_file) or {
        "mode": "balanced",
        "dim_screen": False,
        "reduce_animations": False,
        "disable_background_tasks": False,
        "screen_timeout": 300,
        "auto_save_interval": 60,
        "stats": {
            "ultra_time": 0,
            "saver_time": 0,
            "balanced_time": 0,
            "performance_time": 0
        }
    }
    
    while True:
        header("🔋 Energy Saver")
        
        modes = {
            "ultra": ("Ultra Saver", "🪫", RED_TEXT, "Maximum savings, slow updates"),
            "saver": ("Power Saver", "🔋", YELLOW, "Reduce CPU usage"),
            "balanced": ("Balanced", "⚖️", GREEN, "Default mode"),
            "performance": ("Performance", "⚡", CYAN, "Max speed, no savings")
        }
        
        current = settings.get('mode', 'balanced')
        name, icon, color, desc = modes[current]
        
        # Системная инфа
        battery_info = None
        if PSUTIL_AVAILABLE:
            try:
                battery_info = psutil.sensors_battery()
            except:
                pass
        
        print(f"  Mode:        {color}{icon} {name}{RESET}")
        print(f"  Description: {DIM}{desc}{RESET}")
        
        if battery_info:
            bat_color = GREEN if battery_info.percent > 50 else (YELLOW if battery_info.percent > 20 else RED_TEXT)
            plug = "🔌 Plugged" if battery_info.power_plugged else "🔋 On battery"
            print(f"  Battery:     {bat_color}{battery_info.percent}%{RESET} ({plug})")
        else:
            print(f"  Battery:     {DIM}Info not available{RESET}")
        
        print(f"\n{CYAN}Settings:{RESET}")
        print(f"  Dim screen:           {'ON' if settings['dim_screen'] else 'OFF'}")
        print(f"  Reduce animations:    {'ON' if settings['reduce_animations'] else 'OFF'}")
        print(f"  Disable background:   {'ON' if settings['disable_background_tasks'] else 'OFF'}")
        print(f"  Screen timeout:       {settings['screen_timeout']}s")
        print(f"  Auto-save:            every {settings['auto_save_interval']}s")
        
        print(f"\n{YELLOW}Actions:{RESET}")
        print(f"1 - Ultra Saver | 2 - Power Saver | 3 - Balanced | 4 - Performance")
        print(f"D - Toggle dim | A - Toggle animations | B - Toggle background")
        print(f"T - Set timeout | S - View stats | 0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            save_airq_file(energy_file, settings)
            return
        elif choice in ["1", "2", "3", "4"]:
            mode_map = {"1": "ultra", "2": "saver", "3": "balanced", "4": "performance"}
            new_mode = mode_map[choice]
            
            # Применяем предустановки
            if new_mode == "ultra":
                settings['dim_screen'] = True
                settings['reduce_animations'] = True
                settings['disable_background_tasks'] = True
                settings['screen_timeout'] = 60
                settings['auto_save_interval'] = 300
            elif new_mode == "saver":
                settings['dim_screen'] = False
                settings['reduce_animations'] = True
                settings['disable_background_tasks'] = False
                settings['screen_timeout'] = 180
                settings['auto_save_interval'] = 120
            elif new_mode == "balanced":
                settings['dim_screen'] = False
                settings['reduce_animations'] = False
                settings['disable_background_tasks'] = False
                settings['screen_timeout'] = 300
                settings['auto_save_interval'] = 60
            elif new_mode == "performance":
                settings['dim_screen'] = False
                settings['reduce_animations'] = False
                settings['disable_background_tasks'] = False
                settings['screen_timeout'] = 600
                settings['auto_save_interval'] = 30
            
            settings['mode'] = new_mode
            _energy_mode = new_mode
            _energy_settings_cache = settings
            
            save_airq_file(energy_file, settings)
            apply_energy_mode(settings)
            notify(f"Mode: {modes[new_mode][0]}", "success")
            add_xp(3)
        elif choice == "D":
            settings['dim_screen'] = not settings['dim_screen']
            save_airq_file(energy_file, settings)
            apply_energy_mode(settings)
        elif choice == "A":
            settings['reduce_animations'] = not settings['reduce_animations']
            save_airq_file(energy_file, settings)
            apply_energy_mode(settings)
        elif choice == "B":
            settings['disable_background_tasks'] = not settings['disable_background_tasks']
            save_airq_file(energy_file, settings)
            apply_energy_mode(settings)
        elif choice == "T":
            new_t = safe_input("Screen timeout (30-3600s): ", int)
            if new_t and 30 <= new_t <= 3600:
                settings['screen_timeout'] = new_t
                save_airq_file(energy_file, settings)
        elif choice == "S":
            _show_energy_stats(settings)


def apply_energy_mode(settings):
    """Реально применить энергосберегающие настройки"""
    global _energy_mode, _energy_settings_cache
    _energy_mode = settings.get('mode', 'balanced')
    _energy_settings_cache = settings


def get_energy_delay():
    """Получить задержку для анимаций (используется в коде)"""
    global _energy_settings_cache
    if not _energy_settings_cache:
        return 0
    if _energy_settings_cache.get('reduce_animations'):
        return 0  # Пропускать анимации
    return None  # Стандартная задержка


def is_background_disabled():
    """Проверить отключены ли фоновые задачи"""
    global _energy_settings_cache
    return _energy_settings_cache and _energy_settings_cache.get('disable_background_tasks', False)


def _show_energy_stats(settings):
    """Показать статистику энергорежимов"""
    header("📊 Energy Statistics")
    
    stats = settings.get('stats', {})
    total = sum(stats.values()) or 1
    
    print(f"{CYAN}Time spent in each mode:{RESET}\n")
    
    modes_info = [
        ("Ultra Saver", "ultra_time", RED_TEXT),
        ("Power Saver", "saver_time", YELLOW),
        ("Balanced", "balanced_time", GREEN),
        ("Performance", "performance_time", CYAN)
    ]
    
    for name, key, color in modes_info:
        seconds = stats.get(key, 0)
        percent = (seconds / total) * 100
        hours = seconds / 3600
        bar = "█" * int(percent / 5) + "░" * (20 - int(percent / 5))
        print(f"  {color}{name:<15}{RESET} [{bar}] {percent:5.1f}% ({hours:.1f}h)")
    
    input(f"\n{t('press_enter')}")
def user_account_control_app():
    """Контроль учетных записей - системное приложение"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("👤 " + t("user_account_control"))
    
    uac_levels = ["Never notify", "Notify only when apps try to make changes", "Always notify", "Secure desktop"]
    current_level = "Notify only when apps try to make changes"
    
    security_settings = {
        "password_complexity": True,
        "account_lockout": True,
        "two_factor_auth": False,
        "session_timeout": 30
    }
    
    while True:
        print(f"{CYAN}User Account Control:{RESET}")
        print(f"  Current Level: {current_level}")
        
        print(f"\n{CYAN}Security Settings:{RESET}")
        print(f"  • Password Complexity: {'Enabled' if security_settings['password_complexity'] else 'Disabled'}")
        print(f"  • Account Lockout: {'Enabled' if security_settings['account_lockout'] else 'Disabled'}")
        print(f"  • Two-Factor Authentication: {'Enabled' if security_settings['two_factor_auth'] else 'Disabled'}")
        print(f"  • Session Timeout: {security_settings['session_timeout']} minutes")
        
        print(f"\n0 - {t('back')}")
        print(f"L - Change UAC level")
        print(f"T - Toggle security setting")
        print(f"P - Change password policy")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ")
        
        if choice == "0":
            return
        elif choice.upper() == "L":
            print(f"\n{CYAN}UAC Levels:{RESET}")
            for i, level in enumerate(uac_levels, 1):
                check = f" {GREEN}✓{RESET}" if level == current_level else ""
                print(f"  {i}. {level}{check}")
            level_num = safe_input("Select level: ", int)
            if level_num and 1 <= level_num <= len(uac_levels):
                current_level = uac_levels[level_num - 1]
                notify(f"UAC level changed to: {current_level}", "success")
                add_xp(15)
        elif choice.upper() == "T":
            print(f"\n{CYAN}Toggle Settings:{RESET}")
            print("1 - Password Complexity")
            print("2 - Account Lockout") 
            print("3 - Two-Factor Authentication")
            setting_num = safe_input("Select setting: ", int)
            if setting_num == 1:
                security_settings['password_complexity'] = not security_settings['password_complexity']
            elif setting_num == 2:
                security_settings['account_lockout'] = not security_settings['account_lockout']
            elif setting_num == 3:
                security_settings['two_factor_auth'] = not security_settings['two_factor_auth']
            notify("Security setting updated!", "success")
            add_xp(10)
        elif choice.upper() == "P":
            new_timeout = safe_input("Session timeout (minutes): ", int)
            if new_timeout is not None:
                security_settings['session_timeout'] = max(1, new_timeout)
                notify(f"Session timeout set to {new_timeout} minutes", "success")
                add_xp(5)
        
        input(t("press_enter"))

def network_diagnostics_app():
    """Реальная диагностика сети AirQuantinum"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("🌐 " + t("network_diagnostics"))
    
    while True:
        # Реальные данные
        net_info = get_real_network_info()
        
        print(f"{CYAN}Network Information:{RESET}")
        print(f"  Hostname:    {net_info['hostname']}")
        print(f"  Local IP:    {net_info['local_ip']}")
        print(f"  Interfaces:  {len(net_info['interfaces'])}")
        
        for iface in net_info['interfaces'][:5]:
            print(f"    [{iface['name']}] {iface['ip']} / {iface.get('netmask', 'N/A')}")
        
        if PSUTIL_AVAILABLE:
            print(f"  Active Connections: {net_info['connections']}")
        
        print(f"\n{CYAN}AirQuantinum LAN:{RESET}")
        print(f"  Network: {_aq_profile().get('name', 'not joined')} | peers: {len(_AQ_PEERS)}")
        
        print(f"\n{CYAN}Diagnostics:{RESET}")
        print(f"1 - Ping host")
        print(f"2 - Test local peers")
        print(f"3 - Check DNS resolution")
        print(f"4 - Show routing table")
        print(f"5 - Network speed test (basic)")
        print(f"6 - Show all connections")
        print(f"0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            return
        elif choice == 1:
            host = input(f"{YELLOW}Host to ping:{RESET} ").strip()
            if host:
                _real_ping(host)
        elif choice == 2:
            for host in list(_AQ_PEERS):
                try: print(host, "reachable" if _aq_join(host).get("ok") else "offline")
                except (OSError, ValueError) as exc: print(host, exc)
            if not _AQ_PEERS: print("No local peers connected")
        elif choice == 3:
            host = input(f"{YELLOW}Hostname to resolve:{RESET} ").strip()
            if host:
                try:
                    ip = socket.gethostbyname(host)
                    notify(f"✓ {host} resolves to {ip}", "success")
                except socket.gaierror as e:
                    notify(f"✗ Cannot resolve: {e}", "error")
        elif choice == 4:
            _show_routing_table()
        elif choice == 5:
            _network_speed_test()
        elif choice == 6:
            show_network_stats()
        
        input(t("press_enter"))


def _real_ping(host):
    """Реальный пинг через TCP сокет"""
    print(f"\n{CYAN}Pinging {host}...{RESET}")
    
    pings = []
    for i in range(4):
        try:
            # Пробуем 80, 443, 22
            for port in [80, 443, 22, 8080]:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                start = time.time()
                result = sock.connect_ex((host, port))
                elapsed = (time.time() - start) * 1000
                sock.close()
                if result == 0:
                    print(f"  Reply from {host}:{port}: time={elapsed:.1f}ms")
                    pings.append(elapsed)
                    break
            else:
                print(f"  Request timeout")
        except socket.gaierror:
            print(f"  {RED_TEXT}Cannot resolve host{RESET}")
            return
        except Exception as e:
            print(f"  {RED_TEXT}Error: {e}{RESET}")
        time.sleep(0.5)
    
    if pings:
        avg = sum(pings) / len(pings)
        print(f"\nStatistics: {len(pings)}/4 received, avg={avg:.1f}ms")


def _show_routing_table():
    """Показать таблицу маршрутизации"""
    print(f"\n{CYAN}Routing Information:{RESET}")
    
    if PSUTIL_AVAILABLE:
        try:
            stats = psutil.net_if_stats()
            print(f"{'Interface':<15} {'Status':<10} {'Speed':<10} {'MTU':<8}")
            for iface, st in stats.items():
                status = "UP" if st.isup else "DOWN"
                speed = f"{st.speed}Mb" if st.speed > 0 else "N/A"
                print(f"{iface:<15} {status:<10} {speed:<10} {st.mtu:<8}")
        except:
            print("Cannot retrieve routing table")
    else:
        print("psutil not available — install for full routing info")


def _network_speed_test():
    """Базовый тест скорости (через сервер AirQuantinum)"""
    print(f"\n{CYAN}Testing network speed...{RESET}")
    
    if not _AQ_PEERS:
        notify("Connect to a local peer first", "warning")
        return
    
    # Тест: 100 пингов
    pings = []
    for i in range(10):
        ping, status = ping_server(next(iter(_AQ_PEERS)), _AQ_LAN_PORT)
        if status == "online":
            pings.append(ping)
        time.sleep(0.1)
    
    if pings:
        avg = sum(pings) / len(pings)
        min_ping = min(pings)
        max_ping = max(pings)
        jitter = max_ping - min_ping
        
        print(f"\n{GREEN}Results:{RESET}")
        print(f"  Avg ping:    {avg:.1f} ms")
        print(f"  Min ping:    {min_ping:.1f} ms")
        print(f"  Max ping:    {max_ping:.1f} ms")
        print(f"  Jitter:      {jitter:.1f} ms")
        print(f"  Quality:     {'Excellent' if avg < 50 else 'Good' if avg < 100 else 'Fair' if avg < 200 else 'Poor'}")
    else:
        notify("Server unreachable", "error")
def startup_manager_app():
    """Реальный менеджер автозагрузки"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    while True:
        header("🚀 Startup Manager")
        
        programs = _load_startup_programs()
        
        if programs:
            print(f"{CYAN}Startup programs ({len(programs)}):{RESET}\n")
            for i, prog in enumerate(programs, 1):
                status = f"{GREEN}● Enabled{RESET}" if prog.get('enabled', True) else f"{RED_TEXT}○ Disabled{RESET}"
                delay = prog.get('delay', 0)
                print(f"  {i}. {prog.get('name', 'Unknown')}")
                print(f"     {status} | Delay: {delay}s")
                if prog.get('command'):
                    print(f"     Command: {DIM}{prog['command'][:50]}{RESET}")
                print()
        else:
            print(f"  {DIM}No startup programs{RESET}\n")
        
        print(f"{YELLOW}Actions:{RESET}")
        print(f"A - Add program | T - Toggle | E - Edit | D - Delete")
        print(f"R - Reorder | 0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            return
        elif choice == "A":
            name = input(f"{YELLOW}Program name:{RESET} ").strip()
            if not name:
                continue
            
            command = input(f"{YELLOW}Command/path (optional):{RESET} ").strip()
            delay = safe_input(f"{YELLOW}Delay (sec, 0-60):{RESET} ", int) or 0
            delay = max(0, min(60, delay))
            
            programs.append({
                "name": name,
                "command": command,
                "enabled": True,
                "delay": delay,
                "added": datetime.now().isoformat()
            })
            _save_startup_programs(programs)
            notify("Added", "success")
            add_xp(5)
        elif choice == "T" and programs:
            num = safe_input("Toggle #: ", int)
            if num and 1 <= num <= len(programs):
                programs[num-1]['enabled'] = not programs[num-1].get('enabled', True)
                _save_startup_programs(programs)
                state = "enabled" if programs[num-1]['enabled'] else "disabled"
                notify(f"{state.title()}", "success")
        elif choice == "E" and programs:
            num = safe_input("Edit #: ", int)
            if num and 1 <= num <= len(programs):
                prog = programs[num-1]
                new_name = input(f"{YELLOW}Name [{prog['name']}]:{RESET} ").strip()
                if new_name:
                    prog['name'] = new_name
                new_cmd = input(f"{YELLOW}Command [{prog.get('command', '')}]:{RESET} ").strip()
                if new_cmd:
                    prog['command'] = new_cmd
                new_delay = input(f"{YELLOW}Delay [{prog.get('delay', 0)}]:{RESET} ").strip()
                if new_delay.isdigit():
                    prog['delay'] = max(0, min(60, int(new_delay)))
                _save_startup_programs(programs)
                notify("Updated", "success")
        elif choice == "D" and programs:
            num = safe_input("Delete #: ", int)
            if num and 1 <= num <= len(programs):
                if input(f"{RED_TEXT}Delete '{programs[num-1]['name']}'? (yes/no):{RESET} ").lower() == "yes":
                    del programs[num-1]
                    _save_startup_programs(programs)
                    notify("Deleted", "success")
        elif choice == "R" and len(programs) > 1:
            num1 = safe_input("Move item #: ", int)
            num2 = safe_input("To position #: ", int)
            if num1 and num2 and 1 <= num1 <= len(programs) and 1 <= num2 <= len(programs):
                item = programs.pop(num1-1)
                programs.insert(num2-1, item)
                _save_startup_programs(programs)
                notify("Reordered", "success")
def file_compressor_app():
    """Компрессор файлов - системное приложение"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    header("📦 " + t("file_compressor"))
    
    formats = ["ZIP", "RAR", "7Z", "TAR.GZ", "GZIP"]
    compression_levels = ["Store", "Fast", "Normal", "Maximum", "Ultra"]
    
    while True:
        print(f"{CYAN}Compression Options:{RESET}")
        print(f"  Available Formats: {', '.join(formats)}")
        print(f"  Compression Levels: {', '.join(compression_levels)}")
        
        print(f"\n{CYAN}Actions:{RESET}")
        print(f"1 - Compress files")
        print(f"2 - Extract archive")
        print(f"3 - View archive contents")
        print(f"4 - Batch compress")
        print(f"0 - {t('back')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            return
        elif choice == 1:
            files = input(f"{YELLOW}Enter files to compress (comma separated):{RESET} ")
            if files:
                format_choice = input(f"{YELLOW}Select format ({'/'.join(formats[:3])}):{RESET} ").upper()
                if format_choice in formats:
                    level = input(f"{YELLOW}Compression level ({'/'.join(compression_levels[:3])}):{RESET} ")
                    if level in compression_levels:
                        print(f"\n{CYAN}Compressing files to archive.{format_choice.lower()}...{RESET}")
                        for i in range(8):
                            print(f"\r  [{'█' * (i + 1)}{'░' * (7 - i)}] {((i + 1) * 12)}%", end="", flush=True)
                            time.sleep(0.2)
                        original_size = random.randint(100, 500)
                        compressed_size = int(original_size * random.uniform(0.3, 0.7))
                        savings = original_size - compressed_size
                        notify(f"Compression complete! Saved {savings} MB ({(savings/original_size)*100:.1f}%)", "success")
                        add_xp(20)
        elif choice == 2:
            archive = input(f"{YELLOW}Enter archive path:{RESET} ")
            if archive:
                print(f"\n{CYAN}Extracting {archive}...{RESET}")
                time.sleep(1)
                notify("Archive extracted successfully!", "success")
                add_xp(15)
        elif choice == 3:
            archive = input(f"{YELLOW}Enter archive path:{RESET} ")
            if archive:
                files_list = [f"file_{i}.txt" for i in range(1, random.randint(3, 8))]
                sizes = [random.randint(10, 100) for _ in files_list]
                print(f"\n{CYAN}Contents of {archive}:{RESET}")
                for file, size in zip(files_list, sizes):
                    print(f"  {file} ({size} KB)")
                notify("Archive contents displayed!", "info")
        elif choice == 4:
            folder = input(f"{YELLOW}Enter folder path:{RESET} ")
            if folder:
                print(f"\n{CYAN}Batch compressing folder '{folder}'...{RESET}")
                for i in range(10):
                    print(f"\r  [{'█' * (i + 1)}{'░' * (9 - i)}] {((i + 1) * 10)}%", end="", flush=True)
                    time.sleep(0.3)
                notify("Batch compression completed!", "success")
                add_xp(25)
        
        input(t("press_enter"))


def virtual_desktops_app():
    """Виртуальные рабочие столы — реальное переключение"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    desktops_file = os.path.join(user_dir, "config", "desktops.airq")
    os.makedirs(os.path.dirname(desktops_file), exist_ok=True)
    
    data = load_airq_file(desktops_file) or {
        "desktops": [
            {"id": 1, "name": "Main", "folder": "desktop", "apps": [], "wallpaper": "default"}
        ],
        "active": 1
    }
    
    while True:
        header("🖥️ Virtual Desktops")
        
        desktops = data.get("desktops", [])
        active_id = data.get("active", 1)
        
        print(f"{CYAN}Desktops ({len(desktops)}):{RESET}\n")
        for d in desktops:
            is_active = d['id'] == active_id
            marker = f"{GREEN}► ACTIVE{RESET}" if is_active else " "
            folder_path = os.path.join(user_dir, d.get('folder', 'desktop'))
            file_count = 0
            if os.path.exists(folder_path):
                try:
                    file_count = len([f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))])
                except:
                    pass
            
            print(f"  [{d['id']}] {marker} {d['name']}")
            print(f"      Folder:    {d.get('folder', 'desktop')}")
            print(f"      Files:     {file_count}")
            print(f"      Apps:      {len(d.get('apps', []))}")
            print(f"      Wallpaper: {d.get('wallpaper', 'default')}")
            print()
        
        print(f"{YELLOW}Actions:{RESET}")
        print(f"S - Switch | N - New desktop | R - Rename | D - Delete")
        print(f"A - Add app shortcut | W - Set wallpaper | O - Open folder | 0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            save_airq_file(desktops_file, data)
            return
        elif choice == "S":
            num = safe_input("Switch to desktop ID: ", int)
            if num and any(d['id'] == num for d in desktops):
                data['active'] = num
                target = next(d for d in desktops if d['id'] == num)
                # Реально переключаем — обновляем папку desktop через симлинк/копию
                _switch_to_desktop(user_dir, target)
                save_airq_file(desktops_file, data)
                notify(f"Switched to '{target['name']}'", "success")
                add_xp(3)
        elif choice == "N":
            name = input(f"{YELLOW}Desktop name:{RESET} ").strip()
            if name:
                new_id = max([d['id'] for d in desktops], default=0) + 1
                folder = f"desktop_{new_id}"
                folder_path = os.path.join(user_dir, folder)
                os.makedirs(folder_path, exist_ok=True)
                
                desktops.append({
                    "id": new_id,
                    "name": name,
                    "folder": folder,
                    "apps": [],
                    "wallpaper": "default"
                })
                save_airq_file(desktops_file, data)
                notify(f"Created '{name}'", "success")
                add_xp(10)
        elif choice == "R":
            num = safe_input("Rename desktop ID: ", int)
            if num:
                target = next((d for d in desktops if d['id'] == num), None)
                if target:
                    new_name = input(f"{YELLOW}New name [{target['name']}]:{RESET} ").strip()
                    if new_name:
                        target['name'] = new_name
                        save_airq_file(desktops_file, data)
                        notify("Renamed", "success")
        elif choice == "D":
            if len(desktops) <= 1:
                notify("Cannot delete last desktop", "error")
                input(t("press_enter"))
                continue
            num = safe_input("Delete desktop ID: ", int)
            if num and num != active_id:
                target = next((d for d in desktops if d['id'] == num), None)
                if target:
                    if input(f"{RED_TEXT}Delete '{target['name']}' and ALL files? (yes/no):{RESET} ").lower() == "yes":
                        # Удалить папку
                        folder_path = os.path.join(user_dir, target['folder'])
                        try:
                            if os.path.exists(folder_path):
                                shutil.rmtree(folder_path)
                        except:
                            pass
                        desktops.remove(target)
                        save_airq_file(desktops_file, data)
                        notify("Deleted", "success")
                        update_memory_usage()
            elif num == active_id:
                notify("Cannot delete active desktop", "error")
                input(t("press_enter"))
        elif choice == "A":
            target = next((d for d in desktops if d['id'] == active_id), None)
            if target:
                app_name = input(f"{YELLOW}App shortcut name:{RESET} ").strip()
                if app_name:
                    target.setdefault('apps', []).append(app_name)
                    save_airq_file(desktops_file, data)
                    notify(f"Added '{app_name}' to {target['name']}", "success")
                    add_xp(3)
        elif choice == "W":
            target = next((d for d in desktops if d['id'] == active_id), None)
            if target:
                print(f"\n{CYAN}Wallpapers:{RESET}")
                wallpapers = ["default", "matrix", "ocean", "stars", "grid", "blank"]
                for i, w in enumerate(wallpapers, 1):
                    print(f"  {i}. {w}")
                w_choice = safe_input(f"{YELLOW}>{RESET} ", int)
                if w_choice and 1 <= w_choice <= len(wallpapers):
                    target['wallpaper'] = wallpapers[w_choice-1]
                    save_airq_file(desktops_file, data)
                    notify(f"Wallpaper: {wallpapers[w_choice-1]}", "success")
        elif choice == "O":
            target = next((d for d in desktops if d['id'] == active_id), None)
            if target:
                folder_path = os.path.join(user_dir, target['folder'])
                print(f"\n{CYAN}Desktop folder:{RESET} {folder_path}")
                if os.path.exists(folder_path):
                    items = os.listdir(folder_path)
                    print(f"{CYAN}Contents ({len(items)}):{RESET}")
                    for item in items[:15]:
                        print(f"  • {item}")
                input(t("press_enter"))

def uac_app():
    """User Account Control — реальная защита действий"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    uac_file = os.path.join(AIRQ_CONFIG_SECURITY, "uac_settings.airq")
    os.makedirs(AIRQ_CONFIG_SECURITY, exist_ok=True)
    
    settings = load_airq_file(uac_file) or {
        "enabled": True,
        "level": 2,  # 0=off, 1=low, 2=medium, 3=high
        "require_password": False,
        "protected_actions": ["delete_user", "format_disk", "registry_edit", "system_restore"],
        "history": []
    }
    
    while True:
        header("🛡️ User Account Control (UAC)")
        
        levels = {
            0: ("Off", DIM, "No prompts (NOT recommended)"),
            1: ("Low", YELLOW, "Notify only for critical actions"),
            2: ("Medium", GREEN, "Prompt for elevation (default)"),
            3: ("High", RED_TEXT, "Always prompt, require password")
        }
        
        level_name, color, desc = levels.get(settings['level'], levels[2])
        
        status = f"{GREEN}● ENABLED{RESET}" if settings['enabled'] else f"{RED_TEXT}○ DISABLED{RESET}"
        
        print(f"  Status:   {status}")
        print(f"  Level:    {color}{level_name}{RESET}")
        print(f"  Desc:     {DIM}{desc}{RESET}")
        print(f"  Password: {'Required' if settings['require_password'] else 'Not required'}")
        print(f"  Events:   {len(settings.get('history', []))} logged")
        
        print(f"\n{CYAN}Protected actions ({len(settings['protected_actions'])}):{RESET}")
        for action in settings['protected_actions']:
            print(f"  • {action}")
        
        print(f"\n{YELLOW}Actions:{RESET}")
        print(f"T - Toggle UAC | L - Change level | P - Password toggle")
        print(f"A - Add protected action | R - Remove action")
        print(f"H - View history | X - Test UAC | 0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            save_airq_file(uac_file, settings)
            return
        elif choice == "T":
            # Требуем подтверждение чтобы выключить
            if settings['enabled']:
                if uac_request("Disable UAC protection", settings):
                    settings['enabled'] = False
                    notify("UAC disabled", "warning")
                    add_log("WARNING", "UAC disabled by user [2003]")
            else:
                settings['enabled'] = True
                notify("UAC enabled", "success")
                add_log("INFO", "UAC enabled [3014]")
            save_airq_file(uac_file, settings)
        elif choice == "L":
            print(f"\n{CYAN}Select level:{RESET}")
            for k, (n, c, d) in levels.items():
                print(f"  {k} - {c}{n}{RESET}: {d}")
            new_level = safe_input(f"{YELLOW}>{RESET} ", int)
            if new_level is not None and 0 <= new_level <= 3:
                if uac_request(f"Change UAC level to {levels[new_level][0]}", settings):
                    settings['level'] = new_level
                    notify(f"Level: {levels[new_level][0]}", "success")
                    save_airq_file(uac_file, settings)
        elif choice == "P":
            settings['require_password'] = not settings['require_password']
            notify(f"Password: {'required' if settings['require_password'] else 'not required'}", "success")
            save_airq_file(uac_file, settings)
        elif choice == "A":
            action = input(f"{YELLOW}Action name to protect:{RESET} ").strip()
            if action and action not in settings['protected_actions']:
                settings['protected_actions'].append(action)
                save_airq_file(uac_file, settings)
                notify("Added", "success")
        elif choice == "R":
            print(f"\n{CYAN}Protected actions:{RESET}")
            for i, a in enumerate(settings['protected_actions'], 1):
                print(f"  {i}. {a}")
            num = safe_input(f"{YELLOW}Remove #:{RESET} ", int)
            if num and 1 <= num <= len(settings['protected_actions']):
                removed = settings['protected_actions'].pop(num-1)
                save_airq_file(uac_file, settings)
                notify(f"Removed: {removed}", "success")
        elif choice == "H":
            _view_uac_history(settings)
        elif choice == "X":
            # Тест UAC
            print(f"\n{CYAN}Testing UAC prompt...{RESET}")
            result = uac_request("Test administrative action", settings)
            if result:
                print(f"{GREEN}✓ UAC granted{RESET}")
            else:
                print(f"{RED_TEXT}✗ UAC denied{RESET}")
            input(t("press_enter"))


def uac_request(action_description, settings=None):
    """Запрос UAC — возвращает True если разрешено"""
    if settings is None:
        uac_file = os.path.join(AIRQ_CONFIG_SECURITY, "uac_settings.airq")
        settings = load_airq_file(uac_file) or {"enabled": True, "level": 2, "require_password": False, "history": []}
    
    # Записать в историю
    settings.setdefault('history', []).append({
        "action": action_description,
        "time": datetime.now().isoformat(),
        "user": current_user
    })
    if len(settings['history']) > 100:
        settings['history'] = settings['history'][-100:]
    
    # Если UAC выключен — пропускаем
    if not settings.get('enabled'):
        return True
    
    level = settings.get('level', 2)
    
    # Off
    if level == 0:
        return True
    
    # Low — только уведомление
    if level == 1:
        print(f"\n{YELLOW}⚠ UAC: {action_description}{RESET}")
        time.sleep(0.5)
        return True
    
    # Medium/High — запрос подтверждения
    print(f"\n{RED_TEXT}{'═' * 50}{RESET}")
    print(f"{RED_TEXT}🛡️  USER ACCOUNT CONTROL{RESET}")
    print(f"{RED_TEXT}{'═' * 50}{RESET}")
    print(f"\n  Do you want to allow this action?")
    print(f"\n  {CYAN}Action:{RESET} {action_description}")
    print(f"  {CYAN}User:{RESET}   {current_user}")
    print(f"  {CYAN}Time:{RESET}   {datetime.now().strftime('%H:%M:%S')}")
    
    # High — требуем пароль
    if level == 3 or settings.get('require_password'):
        print(f"\n  {YELLOW}Password required{RESET}")
        pwd = input('>>')
        user_data = get_current_user_data()
        if not user_data or not verify_password(pwd, user_data.get('password_hash', '')):
            print(f"\n{RED_TEXT}✗ Wrong password. Action denied.{RESET}")
            add_log("WARNING", f"UAC denied (wrong password): {action_description} [2004]")
            time.sleep(1.5)
            settings['history'][-1]['result'] = 'denied_password'
            return False
    
    response = input(f"\n  {YELLOW}Allow? (yes/no):{RESET} ").lower()
    granted = response in ('yes', 'y')
    
    settings['history'][-1]['result'] = 'granted' if granted else 'denied'
    
    if granted:
        print(f"{GREEN}✓ Permission granted{RESET}")
        add_log("INFO", f"UAC granted: {action_description} [3015]")
    else:
        print(f"{RED_TEXT}✗ Permission denied{RESET}")
        add_log("WARNING", f"UAC denied: {action_description} [2000]")
    
    time.sleep(1)
    return granted


def _view_uac_history(settings):
    """Просмотр истории UAC"""
    header("📋 UAC Event History")
    
    history = settings.get('history', [])
    
    if not history:
        print(f"{DIM}No events logged{RESET}")
    else:
        for event in history[-30:]:
            result = event.get('result', 'unknown')
            color = GREEN if result == 'granted' else (RED_TEXT if 'denied' in result else DIM)
            time_str = event['time'][11:19] if len(event['time']) > 11 else event['time']
            print(f"  {time_str} {color}[{result.upper()}]{RESET} {event['action']}")
    
    input(f"\n{t('press_enter')}")
def _switch_to_desktop(user_dir, target):
    """Реально переключить рабочий стол (обновить ярлык desktop)"""
    desktop_link = os.path.join(user_dir, "desktop_active")
    target_folder = os.path.join(user_dir, target['folder'])
    
    # Создать целевую папку если нет
    os.makedirs(target_folder, exist_ok=True)
    
    # Удалить старую ссылку
    try:
        if os.path.exists(desktop_link):
            if os.path.islink(desktop_link):
                os.unlink(desktop_link)
            elif os.path.isfile(desktop_link):
                os.remove(desktop_link)
    except:
        pass
    
    # Создать ссылку (файл с путём, т.к. симлинки не везде работают)
    try:
        with open(desktop_link, 'w') as f:
            f.write(target_folder)
    except:
        pass
def cleaner_app():
    """Реальная очистка системы AirQuantinum"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    while True:
        header("🧹 System Cleaner")
        
        # Сканируем что можно почистить
        targets = {
            "temp": (AIRQ_TEMP, "Temporary files"),
            "apps_cache": (AIRQ_APPS_CACHE, "App cache"),
            "servers_cache": (AIRQ_SERVERS_CACHE, "Server cache"),
            "logs_old": (os.path.join(AIRQ_ROOT, "logs"), "Old logs"),
            "exports_old": (AIRQ_EXPORT, "Old exports"),
            "backups_auto": (AIRQ_BACKUPS_AUTO, "Auto backups (>30 days)")
        }
        
        scan_results = {}
        total_size = 0
        total_files = 0
        
        for key, (path, name) in targets.items():
            size = 0
            count = 0
            if os.path.exists(path):
                for dp, _, files in os.walk(path):
                    for f in files:
                        fp = os.path.join(dp, f)
                        try:
                            # Для логов и бэкапов — только старые
                            if key in ("logs_old", "exports_old"):
                                if time.time() - os.path.getmtime(fp) < 7 * 86400:
                                    continue
                            elif key == "backups_auto":
                                if time.time() - os.path.getmtime(fp) < 30 * 86400:
                                    continue
                            size += os.path.getsize(fp)
                            count += 1
                        except:
                            pass
            scan_results[key] = {"name": name, "size": size, "count": count, "path": path}
            total_size += size
            total_files += count
        
        print(f"{CYAN}Cleanup analysis:{RESET}\n")
        for i, (key, info) in enumerate(scan_results.items(), 1):
            bar_len = min(20, int((info['size'] / max(total_size, 1)) * 20)) if info['size'] else 0
            bar = "█" * bar_len + "░" * (20 - bar_len)
            color = GREEN if info['count'] > 0 else DIM
            print(f"  {i}. {color}{info['name']:<25}{RESET} [{bar}] {format_size(info['size']):>10} ({info['count']} files)")
        
        print(f"\n  {YELLOW}Total can free:{RESET} {format_size(total_size)} ({total_files} files)")
        
        print(f"\n{YELLOW}Actions:{RESET}")
        print(f"A - Clean all | S - Select | D - Deep scan | 0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        
        if choice == "0":
            return
        elif choice == "A":
            if total_files == 0:
                notify("Nothing to clean", "info")
                input(t("press_enter"))
                continue
            
            if input(f"\n{RED_TEXT}Delete {total_files} files? (yes/no):{RESET} ").lower() == "yes":
                _execute_cleanup(scan_results)
        elif choice == "S":
            num = safe_input("Clean category #: ", int)
            if num and 1 <= num <= len(scan_results):
                key = list(scan_results.keys())[num-1]
                info = scan_results[key]
                if info['count'] == 0:
                    notify("Already clean", "info")
                    input(t("press_enter"))
                    continue
                if input(f"{RED_TEXT}Clean '{info['name']}' ({info['count']} files)? (yes/no):{RESET} ").lower() == "yes":
                    _execute_cleanup({key: info})
        elif choice == "D":
            _deep_scan()


def _execute_cleanup(targets):
    """Реальное удаление файлов"""
    print(f"\n{CYAN}Cleaning...{RESET}")
    
    total_freed = 0
    total_deleted = 0
    errors = 0
    
    for key, info in targets.items():
        path = info['path']
        if not os.path.exists(path):
            continue
        
        for dp, _, files in os.walk(path):
            for f in files:
                fp = os.path.join(dp, f)
                try:
                    # Те же фильтры
                    if key in ("logs_old", "exports_old"):
                        if time.time() - os.path.getmtime(fp) < 7 * 86400:
                            continue
                    elif key == "backups_auto":
                        if time.time() - os.path.getmtime(fp) < 30 * 86400:
                            continue
                    
                    size = os.path.getsize(fp)
                    os.remove(fp)
                    total_freed += size
                    total_deleted += 1
                    
                    if total_deleted % 10 == 0:
                        print(f"\r  Deleted {total_deleted} files...", end="", flush=True)
                except:
                    errors += 1
    
    print(f"\n\n{GREEN}✓ Cleanup complete!{RESET}")
    print(f"  Files deleted: {total_deleted}")
    print(f"  Space freed:   {format_size(total_freed)}")
    if errors:
        print(f"  {YELLOW}Errors:        {errors}{RESET}")
    
    add_log("SUCCESS", f"Cleaner freed {format_size(total_freed)} ({total_deleted} files) [4023]")
    update_memory_usage()
    add_xp(15)
    input(t("press_enter"))


def _deep_scan():
    """Глубокое сканирование на дубликаты"""
    header("🔍 Deep Scan — Duplicates")
    
    user_dir = os.path.join(AIRQ_USERS, current_user.lower())
    if not os.path.exists(user_dir):
        notify("No user dir", "error")
        input(t("press_enter"))
        return
    
    print(f"{CYAN}Scanning for duplicates...{RESET}")
    
    file_hashes = {}
    scanned = 0
    
    for dp, _, files in os.walk(user_dir):
        for f in files:
            fp = os.path.join(dp, f)
            try:
                size = os.path.getsize(fp)
                if size < 100:  # Игнорировать мелкие
                    continue
                # Хэш по размеру + первым 1024 байтам
                with open(fp, 'rb') as fh:
                    data = fh.read(1024)
                h = hashlib.md5(f"{size}_{data}".encode() if isinstance(data, bytes) else data).hexdigest()
                file_hashes.setdefault(h, []).append((fp, size))
                scanned += 1
                if scanned % 50 == 0:
                    print(f"\r  Scanned {scanned} files...", end="", flush=True)
            except:
                pass
    
    duplicates = {h: files for h, files in file_hashes.items() if len(files) > 1}
    
    print(f"\n\n{CYAN}Results:{RESET}")
    print(f"  Files scanned:   {scanned}")
    print(f"  Duplicate sets:  {len(duplicates)}")
    
    if duplicates:
        wasted = sum(sum(s for _, s in files[1:]) for files in duplicates.values())
        print(f"  Wasted space:    {format_size(wasted)}")
        
        print(f"\n{CYAN}Top duplicates:{RESET}")
        sorted_dups = sorted(duplicates.values(), key=lambda x: -x[0][1])
        for files in sorted_dups[:5]:
            print(f"\n  Size: {format_size(files[0][1])} ({len(files)} copies)")
            for fp, _ in files[:3]:
                print(f"    {DIM}{fp}{RESET}")
    
    input(f"\n{t('press_enter')}")
def search_files_app():
    """Реальный поиск файлов по системе"""
    if not logged_in:
        notify(t('login_required'), "warning")
        input(t("press_enter"))
        return
    
    while True:
        header("🔍 File Search")
        
        print(f"{CYAN}Search options:{RESET}")
        print(f"  1. By name (wildcards: *, ?)")
        print(f"  2. By extension")
        print(f"  3. By size range")
        print(f"  4. By date modified")
        print(f"  5. By content (text files)")
        print(f"  6. Combined search")
        print(f"  0. Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            return
        elif choice == 1:
            _search_by_name()
        elif choice == 2:
            _search_by_extension()
        elif choice == 3:
            _search_by_size()
        elif choice == 4:
            _search_by_date()
        elif choice == 5:
            _search_by_content()
        elif choice == 6:
            _search_combined()


def _get_search_root():
    """Получить корень для поиска"""
    print(f"\n{CYAN}Search in:{RESET}")
    print(f"  1. My files only")
    print(f"  2. All AirQuantinum")
    choice = safe_input(f"{YELLOW}>{RESET} ", int) or 1
    return os.path.join(AIRQ_USERS, current_user.lower()) if choice == 1 else AIRQ_ROOT


def _search_by_name():
    pattern = input(f"{YELLOW}Filename pattern (e.g. *.txt, doc*):{RESET} ").strip()
    if not pattern:
        return
    
    root = _get_search_root()
    print(f"\n{CYAN}Searching...{RESET}")
    
    import fnmatch
    results = []
    for dp, _, files in os.walk(root):
        for f in files:
            if fnmatch.fnmatch(f.lower(), pattern.lower()):
                fp = os.path.join(dp, f)
                try:
                    results.append((fp, os.path.getsize(fp), os.path.getmtime(fp)))
                except:
                    pass
    
    _display_search_results(results)


def _search_by_extension():
    ext = input(f"{YELLOW}Extension (e.g. txt, png):{RESET} ").strip().lstrip('.')
    if not ext:
        return
    
    root = _get_search_root()
    print(f"\n{CYAN}Searching...{RESET}")
    
    results = []
    for dp, _, files in os.walk(root):
        for f in files:
            if f.lower().endswith(f".{ext.lower()}"):
                fp = os.path.join(dp, f)
                try:
                    results.append((fp, os.path.getsize(fp), os.path.getmtime(fp)))
                except:
                    pass
    
    _display_search_results(results)


def _search_by_size():
    min_kb = safe_input("Min size (KB): ", int) or 0
    max_kb = safe_input("Max size (KB): ", int) or 999999
    
    root = _get_search_root()
    print(f"\n{CYAN}Searching...{RESET}")
    
    results = []
    for dp, _, files in os.walk(root):
        for f in files:
            fp = os.path.join(dp, f)
            try:
                size = os.path.getsize(fp)
                if min_kb * 1024 <= size <= max_kb * 1024:
                    results.append((fp, size, os.path.getmtime(fp)))
            except:
                pass
    
    _display_search_results(results)


def _search_by_date():
    days = safe_input("Modified in last N days: ", int) or 7
    cutoff = time.time() - days * 86400
    
    root = _get_search_root()
    print(f"\n{CYAN}Searching...{RESET}")
    
    results = []
    for dp, _, files in os.walk(root):
        for f in files:
            fp = os.path.join(dp, f)
            try:
                mtime = os.path.getmtime(fp)
                if mtime >= cutoff:
                    results.append((fp, os.path.getsize(fp), mtime))
            except:
                pass
    
    results.sort(key=lambda x: -x[2])
    _display_search_results(results)


def _search_by_content():
    query = input(f"{YELLOW}Search text:{RESET} ").strip()
    if not query:
        return
    
    root = _get_search_root()
    print(f"\n{CYAN}Searching (text files only)...{RESET}")
    
    text_exts = ['.txt', '.md', '.log', '.json', '.airqdoc', '.py', '.js', '.html', '.css', '.csv']
    results = []
    
    for dp, _, files in os.walk(root):
        for f in files:
            if not any(f.lower().endswith(e) for e in text_exts):
                continue
            fp = os.path.join(dp, f)
            try:
                with open(fp, 'r', encoding='utf-8', errors='ignore') as fh:
                    if query.lower() in fh.read().lower():
                        results.append((fp, os.path.getsize(fp), os.path.getmtime(fp)))
            except:
                pass
    
    _display_search_results(results)


def _search_combined():
    name_pat = input(f"{YELLOW}Name pattern (or empty):{RESET} ").strip()
    ext = input(f"{YELLOW}Extension (or empty):{RESET} ").strip().lstrip('.')
    min_kb = safe_input("Min size KB (0): ", int) or 0
    
    root = _get_search_root()
    print(f"\n{CYAN}Searching...{RESET}")
    
    import fnmatch
    results = []
    for dp, _, files in os.walk(root):
        for f in files:
            if name_pat and not fnmatch.fnmatch(f.lower(), name_pat.lower()):
                continue
            if ext and not f.lower().endswith(f".{ext.lower()}"):
                continue
            fp = os.path.join(dp, f)
            try:
                size = os.path.getsize(fp)
                if size < min_kb * 1024:
                    continue
                results.append((fp, size, os.path.getmtime(fp)))
            except:
                pass
    
    _display_search_results(results)


def _display_search_results(results):
    """Показать результаты с действиями"""
    if not results:
        notify("Nothing found", "info")
        input(t("press_enter"))
        return
    
    header(f"🔍 Search Results ({len(results)} found)")
    
    for i, (fp, size, mtime) in enumerate(results[:30], 1):
        rel = os.path.relpath(fp, AIRQ_ROOT)
        date = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")
        print(f"  {i:>2}. {rel}")
        print(f"      {DIM}{format_size(size)} | {date}{RESET}")
    
    if len(results) > 30:
        print(f"\n  {DIM}... and {len(results) - 30} more{RESET}")
    
    print(f"\n{YELLOW}Actions:{RESET}")
    print(f"O - Open file | C - Copy to export | X - Export list | 0 - Back")
    
    while True:
        choice = safe_input(f"\n{YELLOW}>{RESET} ").upper()
        if choice == "0":
            return
        elif choice == "O":
            num = safe_input("Open #: ", int)
            if num and 1 <= num <= len(results):
                _show_file_preview(results[num-1][0])
        elif choice == "C":
            num = safe_input("Copy #: ", int)
            if num and 1 <= num <= len(results):
                _copy_to_export(results[num-1][0])
        elif choice == "X":
            _export_search_list(results)
            return


def _show_file_preview(filepath):
    """Превью файла"""
    if os.path.splitext(os.fspath(filepath))[1].lower() == ".xairq":
        notify(".xairq files are sealed and cannot be read.", "error"); return
    header(f"📄 {os.path.basename(filepath)}")
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            content = f.read(2000)
        print(content)
        if len(content) >= 2000:
            print(f"\n{DIM}... (truncated){RESET}")
    except:
        try:
            print(f"{DIM}(binary file — showing hex){RESET}")
            with open(filepath, 'rb') as f:
                data = f.read(256)
            hex_str = ' '.join(f'{b:02x}' for b in data)
            print(hex_str)
        except Exception as e:
            notify(f"Cannot read: {e}", "error")
    
    input(f"\n{t('press_enter')}")


def _copy_to_export(filepath):
    """Скопировать в папку экспорта"""
    os.makedirs(AIRQ_EXPORT, exist_ok=True)
    dest = os.path.join(AIRQ_EXPORT, os.path.basename(filepath))
    try:
        shutil.copy2(filepath, dest)
        notify(f"Copied to: {dest}", "success")
        add_xp(2)
    except Exception as e:
        notify(f"Failed: {e}", "error")
    input(t("press_enter"))


def _export_search_list(results):
    """Экспорт списка результатов"""
    os.makedirs(AIRQ_EXPORT, exist_ok=True)
    filename = f"search_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    filepath = os.path.join(AIRQ_EXPORT, filename)
    
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"AirQuantinum Search Results\n")
            f.write(f"Date: {datetime.now().isoformat()}\n")
            f.write(f"User: {current_user}\n")
            f.write(f"Found: {len(results)} files\n")
            f.write("=" * 60 + "\n\n")
            for fp, size, mtime in results:
                date = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
                f.write(f"{fp}\n  Size: {format_size(size)} | Modified: {date}\n\n")
        
        notify(f"Exported to: {filepath}", "success")
        update_memory_usage()
        add_xp(5)
    except Exception as e:
        notify(f"Export failed: {e}", "error")
    input(t("press_enter"))
def password_generator_app():
    """Криптостойкий генератор паролей"""
    import secrets
    import string
    
    while True:
        header("🔐 Password Generator")
        
        # История генерации (без сохранения самих паролей!)
        history_file = os.path.join(AIRQ_USERS, current_user.lower(), "config", "passgen_history.airq") if logged_in else None
        history = (load_airq_file(history_file) or []) if history_file else []
        
        print(f"{CYAN}Generation modes:{RESET}\n")
        print(f"  1. 🎲 Random (custom params)")
        print(f"  2. 📝 Memorable (word-based)")
        print(f"  3. 🔢 PIN (digits only)")
        print(f"  4. 🔑 Passphrase (multiple words)")
        print(f"  5. 🛡️  Strong (24 chars, all)")
        print(f"  6. 📊 Check strength")
        print(f"  7. 📜 History ({len(history)} generations)")
        print(f"  0. Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            return
        elif choice == 1:
            password = _generate_random()
        elif choice == 2:
            password = _generate_memorable()
        elif choice == 3:
            password = _generate_pin()
        elif choice == 4:
            password = _generate_passphrase()
        elif choice == 5:
            password = _generate_strong()
        elif choice == 6:
            _check_strength()
            continue
        elif choice == 7:
            _show_passgen_history(history)
            continue
        else:
            continue
        
        if password:
            _display_password(password)
            # Записать в историю (только метаданные, не сам пароль)
            if history_file:
                history.append({
                    "time": datetime.now().isoformat(),
                    "length": len(password),
                    "strength": _calculate_strength(password)
                })
                if len(history) > 50:
                    history = history[-50:]
                save_airq_file(history_file, history)
            add_xp(2)


def _generate_random():
    import secrets, string
    
    length = safe_input("Length (8-64) [16]: ", int) or 16
    length = max(4, min(64, length))
    
    print(f"\n{CYAN}Character sets:{RESET}")
    use_upper = input("Uppercase A-Z? (Y/n): ").lower() != 'n'
    use_lower = input("Lowercase a-z? (Y/n): ").lower() != 'n'
    use_digits = input("Digits 0-9? (Y/n): ").lower() != 'n'
    use_symbols = input("Symbols !@#$? (Y/n): ").lower() != 'n'
    no_ambig = input("Exclude ambiguous (0,O,l,1)? (y/N): ").lower() == 'y'
    
    chars = ""
    if use_upper: chars += string.ascii_uppercase
    if use_lower: chars += string.ascii_lowercase
    if use_digits: chars += string.digits
    if use_symbols: chars += "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    if no_ambig:
        for c in "0Ol1I":
            chars = chars.replace(c, "")
    
    if not chars:
        notify("No character set selected", "error")
        input(t("press_enter"))
        return None
    
    return ''.join(secrets.choice(chars) for _ in range(length))


def _generate_memorable():
    import secrets
    
    words = [
        "apple", "brave", "cloud", "dance", "eagle", "flame", "ghost", "happy",
        "ivory", "jewel", "knight", "lemon", "magic", "noble", "ocean", "pearl",
        "quest", "river", "stone", "tiger", "unity", "vivid", "water", "xenon",
        "young", "zebra", "amber", "blade", "crown", "dream", "echo", "frost"
    ]
    
    count = safe_input("Number of words (2-5) [3]: ", int) or 3
    count = max(2, min(5, count))
    
    sep = input("Separator [-]: ").strip() or "-"
    add_num = input("Add number? (Y/n): ").lower() != 'n'
    
    chosen = [secrets.choice(words).capitalize() for _ in range(count)]
    pwd = sep.join(chosen)
    
    if add_num:
        pwd += sep + str(secrets.randbelow(900) + 100)
    
    return pwd


def _generate_pin():
    import secrets
    
    length = safe_input("PIN length (4-12) [6]: ", int) or 6
    length = max(4, min(12, length))
    
    return ''.join(str(secrets.randbelow(10)) for _ in range(length))


def _generate_passphrase():
    import secrets
    
    words_pool = [
        "correct", "horse", "battery", "staple", "purple", "monkey", "dishwasher",
        "rainbow", "thunder", "shadow", "phoenix", "diamond", "crystal", "warrior",
        "wizard", "dragon", "castle", "forest", "mountain", "ocean", "desert",
        "galaxy", "comet", "nebula", "quantum", "cipher", "matrix", "vector"
    ]
    
    count = safe_input("Words (4-8) [5]: ", int) or 5
    count = max(4, min(8, count))
    
    chosen = [secrets.choice(words_pool) for _ in range(count)]
    return ' '.join(chosen)


def _generate_strong():
    """24 символа, все наборы — максимальная стойкость"""
    import secrets, string
    
    chars = string.ascii_letters + string.digits + "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    # Гарантируем минимум по 2 символа каждого типа
    pwd = [
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.digits),
        secrets.choice(string.digits),
        secrets.choice("!@#$%^&*"),
        secrets.choice("!@#$%^&*"),
    ]
    
    pwd.extend(secrets.choice(chars) for _ in range(16))
    secrets.SystemRandom().shuffle(pwd)
    
    return ''.join(pwd)


def _display_password(password):
    """Показать пароль с действиями"""
    strength = _calculate_strength(password)
    entropy = _calculate_entropy(password)
    
    strength_colors = {
        "Very Weak": RED_TEXT,
        "Weak": RED_TEXT,
        "Fair": YELLOW,
        "Good": GREEN,
        "Strong": GREEN,
        "Very Strong": CYAN
    }
    color = strength_colors.get(strength, YELLOW)
    
    print(f"\n{CYAN}{'═' * 50}{RESET}")
    print(f"{BOLD}Generated password:{RESET}")
    print(f"\n  {YELLOW}{password}{RESET}")
    print(f"\n  Length:   {len(password)} chars")
    print(f"  Strength: {color}{strength}{RESET}")
    print(f"  Entropy:  {entropy:.1f} bits")
    
    # Время на взлом
    crack_time = _estimate_crack_time(entropy)
    print(f"  Crack:    {crack_time}")
    print(f"{CYAN}{'═' * 50}{RESET}")
    
    print(f"\n{YELLOW}Actions:{RESET}")
    print(f"  C - Copy to clipboard")
    print(f"  S - Save to vault")
    print(f"  R - Regenerate")
    print(f"  ENTER - Done")
    
    action = input(f"\n{YELLOW}>{RESET} ").upper()
    
    if action == "C":
        # Копируем во встроенный клипборд AirQuantinum
        try:
            clipboard_file = os.path.join(AIRQ_CLIPBOARD, "clipboard.airq")
            os.makedirs(AIRQ_CLIPBOARD, exist_ok=True)
            cb_data = load_airq_file(clipboard_file) or {"items": []}
            cb_data["items"].insert(0, {
                "text": password,
                "type": "password",
                "time": datetime.now().isoformat()
            })
            cb_data["items"] = cb_data["items"][:50]
            save_airq_file(clipboard_file, cb_data)
            notify("Copied to clipboard", "success")
        except Exception as e:
            notify(f"Failed: {e}", "error")
    elif action == "S":
        _save_to_vault(password)


def _save_to_vault(password):
    """Сохранить пароль в защищённый vault"""
    if not logged_in:
        notify("Login required", "warning")
        return
    
    label = input(f"{YELLOW}Label for this password:{RESET} ").strip()
    if not label:
        return
    
    vault_file = os.path.join(AIRQ_USERS, current_user.lower(), "vault", "passwords.airq")
    os.makedirs(os.path.dirname(vault_file), exist_ok=True)
    
    vault = load_airq_file(vault_file) or {"entries": []}
    vault["entries"].append({
        "label": label,
        "password": password,  # уже шифруется через save_airq_file
        "created": datetime.now().isoformat()
    })
    
    save_airq_file(vault_file, vault)
    notify(f"Saved to vault as '{label}'", "success")
    add_xp(3)


def _calculate_strength(password):
    """Оценка стойкости"""
    score = 0
    if len(password) >= 8: score += 1
    if len(password) >= 12: score += 1
    if len(password) >= 16: score += 1
    if any(c.isupper() for c in password): score += 1
    if any(c.islower() for c in password): score += 1
    if any(c.isdigit() for c in password): score += 1
    if any(not c.isalnum() for c in password): score += 1
    if len(set(password)) > len(password) * 0.7: score += 1
    
    levels = ["Very Weak", "Weaker", "Weak", "Fair", "Fair", "Good", "Strong", "Stronger", "Very Strong"]
    return levels[min(score, len(levels) - 1)]


def _calculate_entropy(password):
    """Энтропия в битах"""
    import math
    
    pool = 0
    if any(c.islower() for c in password): pool += 26
    if any(c.isupper() for c in password): pool += 26
    if any(c.isdigit() for c in password): pool += 10
    if any(not c.isalnum() for c in password): pool += 32
    if any(c == ' ' for c in password): pool += 1
    
    if pool == 0:
        return 0
    return len(password) * math.log2(pool)


def _estimate_crack_time(entropy):
    """Время на брутфорс (10^10 попыток/сек)"""
    import math
    
    combinations = 2 ** entropy
    seconds = combinations / (2 * 10**10)
    
    if seconds < 1:
        return "< 1 second"
    elif seconds < 60:
        return f"{seconds:.0f} seconds"
    elif seconds < 3600:
        return f"{seconds/60:.0f} minutes"
    elif seconds < 86400:
        return f"{seconds/3600:.0f} hours"
    elif seconds < 86400 * 365:
        return f"{seconds/86400:.0f} days"
    elif seconds < 86400 * 365 * 1000:
        return f"{seconds/(86400*365):.0f} years"
    else:
        years = seconds / (86400 * 365)
        if years > 10**12:
            return "billions of years"
        return f"{years:.2e} years"


def _check_strength():
    """Проверить стойкость пароля"""
    print()
    pwd = input()
    if not pwd:
        return
    
    strength = _calculate_strength(pwd)
    entropy = _calculate_entropy(pwd)
    crack = _estimate_crack_time(entropy)
    
    print(f"\n{CYAN}Analysis:{RESET}")
    print(f"  Length:   {len(pwd)} chars")
    print(f"  Strength: {strength}")
    print(f"  Entropy:  {entropy:.1f} bits")
    print(f"  Crack:    {crack}")
    
    # Проверки
    print(f"\n{CYAN}Checks:{RESET}")
    checks = [
        ("Length ≥ 12", len(pwd) >= 12),
        ("Has uppercase", any(c.isupper() for c in pwd)),
        ("Has lowercase", any(c.islower() for c in pwd)),
        ("Has digits", any(c.isdigit() for c in pwd)),
        ("Has symbols", any(not c.isalnum() for c in pwd)),
        ("No common patterns", not any(p in pwd.lower() for p in ["123", "password", "qwerty", "abc"])),
    ]
    
    for name, passed in checks:
        icon = f"{GREEN}✓{RESET}" if passed else f"{RED_TEXT}✗{RESET}"
        print(f"  {icon} {name}")
    
    input(f"\n{t('press_enter')}")


def _show_passgen_history(history):
    """История генераций"""
    header("📜 Generation History")
    
    if not history:
        print(f"{DIM}No history{RESET}")
    else:
        print(f"{DIM}Note: passwords themselves are not stored{RESET}\n")
        for entry in history[-20:]:
            time_str = entry['time'][:19]
            print(f"  {time_str} | Length: {entry['length']:>3} | {entry['strength']}")
    
    input(f"\n{t('press_enter')}")
def calculator_app2():
    """Unified calculator: bounded AST, history file, constants, memory, scientific functions."""
    if not logged_in:
        notify(t('login_required'),"warning"); input(t("press_enter")); return
    history_file=os.path.join(_user_home(),"config","calc_history.airq")
    loaded=load_airq_file(history_file) or []
    history=loaded if isinstance(loaded,list) else []
    memory=0; last_result=0
    while True:
        header("Scientific calculator")
        print("Commands: H history | C clear history | M+/M-/MR/MC memory | 0 back")
        print("Functions: trig/hyp, sec/csc/cot, log(x,base), root(x,n), factorial, subfactorial,")
        print("pow10, pow2, bin/oct/hex/base, constants pi/e/tau/i; ans and mem supported.")
        print("Examples: log(8,2), root(27,3), sin(pi/2), 1.2e5, 5//2, 7%3\n")
        print(f"Memory={memory} | Ans={last_result}")
        for entry in history[-3:]: print(f"  {entry.get('expr')} = {entry.get('result')}")
        expr=input("calc> ").strip()
        if expr=="0": return
        if expr.upper()=="H": _show_calc_history(history); continue
        if expr.upper()=="C": history=[]; save_airq_file(history_file,history); continue
        if expr.upper()=="M+": memory+=last_result; continue
        if expr.upper()=="M-": memory-=last_result; continue
        if expr.upper()=="MR": print(memory); input(t("press_enter")); continue
        if expr.upper()=="MC": memory=0; continue
        result=_safe_eval(expr,last_result,memory)
        if result is None: input(t("press_enter")); continue
        print(f"= {result}")
        history.append({"time":datetime.now().isoformat(timespec="seconds"),"expr":expr,"result":str(result)})
        history=history[-500:]; save_airq_file(history_file,history); last_result=result
        input(t("press_enter"))



def _safe_eval(expr, ans=0, mem=0):
    try:
        result=_safe_expression(expr,ans,mem)
        if isinstance(result,float) and result.is_integer(): return int(result)
        return round(result,10) if isinstance(result,float) else result
    except Exception as e:
        notify(f"Calculator error: {e}","error"); return None



def _show_calc_history(history):
    """Показать историю вычислений"""
    header("📜 Calculator History")
    
    if not history:
        print(f"{DIM}No history{RESET}")
    else:
        for entry in history[-30:]:
            time_str = entry['time'][11:19] if len(entry['time']) > 11 else ""
            print(f"  {DIM}{time_str}{RESET}  {entry['expr']} = {GREEN}{entry['result']}{RESET}")
    
    print(f"\n{YELLOW}Actions:{RESET}")
    print(f"  X - Export to file | C - Clear | ENTER - Back")
    
    choice = input(f"\n{YELLOW}>{RESET} ").upper()
    
    if choice == "X":
        os.makedirs(AIRQ_EXPORT, exist_ok=True)
        filepath = os.path.join(AIRQ_EXPORT, f"calc_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("AirQuantinum Calculator History\n")
                f.write("=" * 40 + "\n\n")
                for entry in history:
                    f.write(f"{entry['time'][:19]}  {entry['expr']} = {entry['result']}\n")
            notify(f"Exported: {filepath}", "success")
        except Exception as e:
            notify(f"Failed: {e}", "error")
        input(t("press_enter"))
def utilities_menu():
    """Utilities hub organized into concise, descriptive categories."""
    if not logged_in:
        notify(t('login_required'),'warning'); return
    groups=[
        ('FILES & DOCUMENTS',[(1,'File Compressor','pack and unpack local files',file_compressor_app),
                              (2,'Document Reader','open a local PDF',pdf_reader_app),
                              (3,'Clipboard Manager','review clipboard history',clipboard_manager_app)]),
        ('SYSTEM',[(4,'Registry Editor','advanced configuration',registry_editor_app),
                   (5,'Startup Manager','review startup entries',startup_manager_app),
                   (6,'Task Scheduler','schedule local tasks',task_scheduler_app),
                   (7,'System Restore','manage restore points',system_restore_app)]),
        ('SECURITY & DESKTOP',[(8,'Access Control','manage UAC settings',uac_app),
                              (9,'Energy Saver','choose a power profile',energy_saver_app),
                              (10,'Virtual Desktops','manage workspace profiles',virtual_desktops_app)]),
        ('QUICK TOOLS',[(11,'Cleaner','review cleanup candidates',cleaner_app),
                        (12,'Disk Analyzer','inspect storage usage',disk_analyzer_app),
                        (13,'Search Files','find local files',search_files_app),
                        (14,'Password Generator','generate a secure password',password_generator_app),
                        (15,'Calculator','calculate an expression',calculator_app)]),
    ]
    routes={str(number):fn for _,items in groups for number,_,_,fn in items}
    while True:
        header('🧰 UTILITIES','Everyday tools, organized by what you need')
        for title,items in groups:
            mini_header(title)
            for number,name,detail,_ in items: _aq_settings_option(number,name,detail)
        print()
        _aq_settings_option(0,t('back'),'return to the main menu')
        choice=safe_input(f"\n{YELLOW}❯{RESET} ",int)
        if choice in (None,0): return
        action=routes.get(str(choice))
        if action: action()
        else: notify('Choose a number shown in the menu.','warning')


def shutdown_sequence():
    """Выключение"""
    header(t("shutdown").upper())
    
    notify("Shutting down...", "info")
    
    if animations_enabled:
        for i in range(3, 0, -1):
            print(f"\r  {CYAN}Saving data... {i}{RESET}", end="", flush=True)
            time.sleep(0.5)
        print()
    
    # Сохранить данные
    if logged_in:
        user_data = get_current_user_data()
        if user_data:
            user_data["last_seen"] = datetime.now().isoformat()
            update_user_data(user_data)
    
    add_log("INFO", "System shutdown [3016]")
    
    print(f"\n{GREEN}Goodbye!{RESET}")
    time.sleep(0.5)
    sys.exit(3)
    time.sleep(0.1)
    clear_screen()
    print(f"\nThe Airquantinum process has been stopped and all functions has been halted. Restart to enter AQ")
    print(f"\nIf you see an error screen, then it is not from AirQuantinum and system is normal")

# ==================== BIOS & STARTUP ====================
def bios_developer_tools():
    """Developer settings are application-level toggles, not physical firmware controls."""
    while True:
        header('AIRQUANT BIOS · DEVELOPER PROFILE')
        _aq_settings_print('This simulated BIOS configures AirQuantinum only; it cannot flash hardware.')
        _aq_settings_print(f"Debug tracing: {'ON' if debug_mode else 'OFF'}")
        _aq_settings_print(f"Developer tools: {'ON' if developer_mode else 'OFF'}")
        _aq_settings_print(f"Autosave: {'ON' if auto_save else 'OFF'} | Backups: {'ON' if backup_enabled else 'OFF'}")
        _aq_settings_print('1 - Toggle debug tracing')
        _aq_settings_print('2 - Toggle developer tools')
        _aq_settings_print('3 - Toggle autosave')
        _aq_settings_print('4 - Toggle automatic backups')
        _aq_settings_print('5 - Show runtime diagnostics (read-only)')
        _aq_settings_print('0 - Back')
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        if choice == 0:
            return
        elif choice == 1:
            globals()['debug_mode'] = not bool(globals().get('debug_mode', False))
        elif choice == 2:
            globals()['developer_mode'] = not bool(globals().get('developer_mode', False))
        elif choice == 3:
            globals()['auto_save'] = not bool(globals().get('auto_save', True))
        elif choice == 4:
            globals()['backup_enabled'] = not bool(globals().get('backup_enabled', True))
        elif choice == 5:
            print('Platform:', platform.platform())
            print('Python:', sys.version.split()[0])
            print('Executable:', sys.executable)
            print('Working directory:', os.getcwd())
            print('This is process inventory, not a hardware or firmware probe.')
            input('Press Enter to continue...')

def bios_readonly_diagnostics():
    """Display application/runtime facts, not physical firmware or hardware state."""
    header('AIRQUANT BIOS · READ-ONLY DIAGNOSTICS')
    print('Firmware mode: simulated application configuration')
    print('Operating system:', platform.platform())
    print('Python runtime:', sys.version.split()[0])
    print('Executable:', sys.executable)
    print('Working directory:', os.getcwd())
    print('Boot preference:', globals().get('boot_device', 'internal'))
    print('Developer mode:', bool(globals().get('developer_mode', False)))
    print('Debug tracing:', bool(globals().get('debug_mode', False)))
    input('Press Enter to return...')

def bios_boot_screen():
    """BIOS AirQuant 1.05 - Полноценный BIOS с настройками"""
    global boot_device, cpu_clock, system_time_offset, debug_mode, developer_mode
    
    while True:
        clear_screen()
        print(f"{CYAN}AirQuantinum BIOS v1.05{RESET}")
        print(f"{DIM}Copyright (c) 2026 AirQuantinum Systems{RESET}")
        print(f"{DIM}Turner Edition - Advanced Configuration{RESET}")
        print()
        
        print(f"{CYAN}Main Menu:{RESET}")
        print(f"1 - System Configuration")
        print(f"2 - Boot Options")
        print(f"3 - Security Settings")
        print(f"4 - Advanced Features")
        print(f"5 - Load Optimized Defaults")
        print(f"{RED_TEXT}6 - Discard Changes & Exit{RESET}")  
        print(f"{GREEN}7 - Save & Exit{RESET}")
        print("8 - Developer Profile & Diagnostics")
        print("9 - Read-only Runtime Inventory")
        choice = safe_input(f"\n{YELLOW}Select option (1-9):{RESET} ", int)
        
        if choice == 1:
            bios_system_config()
        elif choice == 2:
            bios_boot_config()
        elif choice == 3:
            bios_security_config()
        elif choice == 4:
            bios_advanced_config()
        elif choice == 8:
            bios_developer_tools()
        elif choice == 9:
            bios_readonly_diagnostics()
        elif choice == 7:
            # Сохранить изменения
            notify("BIOS settings saved!", "success")
            time.sleep(1)
            _save_bios_config()
            return False
        elif choice == 6:
            # Отменить изменения
            notify("Changes discarded", "info")
            time.sleep(1)
            return False
        elif choice == 5:
            # Загрузить оптимальные настройки
            boot_device = "internal"
            cpu_clock = "normal"
            system_time_offset = 0
            debug_mode = False
            developer_mode = False
            animations_enabled = True
            sound_enabled = False
            notification_sound = True
            auto_save = True
            backup_enabled = True
            notify("Optimized defaults loaded!", "success")
            time.sleep(1)
def _load_registry():
    """Загрузить реестр из файла"""
    registry_file = os.path.join(AIRQ_SYSTEM_REGISTRY, "registry.json")
    try:
        if os.path.exists(registry_file):
            with open(registry_file, 'r') as f:
                return json.load(f)
    except:
        pass
    
    return {}

def _save_registry(data):
    """Сохранить реестр в файл"""
    registry_file = os.path.join(AIRQ_SYSTEM_REGISTRY, "registry.json")
    try:
        with open(registry_file, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except:
        return False


def _load_security_config():
    """Загрузить настройки безопасности"""
    global timeout_enabled, APP_TIMEOUT_MIN, APP_TIMEOUT_MAX
    
    sec_file = os.path.join(AIRQ_CONFIG_SECURITY, "security.json")
    try:
        if os.path.exists(sec_file):
            with open(sec_file, 'r') as f:
                data = json.load(f)
            timeout_enabled = data.get("app_timeout_enabled", True)
            APP_TIMEOUT_MIN = data.get("app_timeout_min", 10)
            APP_TIMEOUT_MAX = data.get("app_timeout_max", 30)
            return data
    except:
        pass
    return {}

def _save_security_config():
    """Сохранить настройки безопасности"""
    sec_file = os.path.join(AIRQ_CONFIG_SECURITY, "security.json")
    
    # Загрузить существующие данные
    data = {}
    try:
        if os.path.exists(sec_file):
            with open(sec_file, 'r') as f:
                data = json.load(f)
    except:
        pass
    
    # Обновить
    data["app_timeout_enabled"] = timeout_enabled
    data["app_timeout_min"] = APP_TIMEOUT_MIN
    data["app_timeout_max"] = APP_TIMEOUT_MAX
    
    try:
        with open(sec_file, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except:
        return False
def _load_startup_programs():
    """Загрузить программы автозагрузки"""
    startup_file = os.path.join(AIRQ_CONFIG_STARTUP, "startup.json")
    try:
        if os.path.exists(startup_file):
            with open(startup_file, 'r') as f:
                data = json.load(f)
            return data.get("programs", [])
    except:
        pass
    return []

def _save_startup_programs(programs):
    """Сохранить программы автозагрузки"""
    startup_file = os.path.join(AIRQ_CONFIG_STARTUP, "startup.json")
    try:
        with open(startup_file, 'w') as f:
            json.dump({"programs": programs}, f, indent=2)
        return True
    except:
        return False
def add_log(level, message):
    """Добавить запись в лог — в память И в файл"""
    global system_logs
    
    timestamp = datetime.now().isoformat()
    log_entry = {
        "time": timestamp,
        "level": level,
        "message": str(message)[:200]
    }
    system_logs.append(log_entry)
    if len(system_logs) > 10000:
        system_logs = system_logs[-10000:]
    
    # Записать в файл
    _write_log_to_file(level, timestamp, message)

def _write_log_to_file(level, timestamp, message):
    """Записать лог в соответствующий файл"""
    log_dirs = {
        "INFO": AIRQ_LOGS_SYSTEM,
        "SUCCESS": AIRQ_LOGS_SYSTEM,
        "WARNING": AIRQ_LOGS_SECURITY,
        "ERROR": AIRQ_LOGS_APPS,
        "NORMAL": AIRQ_LOGS_SYSTEM,
    }
    
    log_dir = log_dirs.get(level, AIRQ_LOGS_SYSTEM)
    date_str = datetime.now().strftime("%Y-%m-%d")
    log_file = os.path.join(log_dir, f"{date_str}.log")
    
    try:
        os.makedirs(log_dir, exist_ok=True)
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"[{timestamp}] [{level}] {str(message)[:200]}\n")
    except:
        pass

def _save_crash_log(error, traceback_str):
    """Сохранить лог краша"""
    crash_file = os.path.join(AIRQ_LOGS_CRASH, f"crash_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
    try:
        os.makedirs(AIRQ_LOGS_CRASH, exist_ok=True)
        with open(crash_file, 'w', encoding='utf-8') as f:
            f.write(f"AirQuantinum Crash Report\n")
            f.write(f"Version: {VERSION} ({CODENAME})\n")
            f.write(f"Time: {datetime.now().isoformat()}\n")
            f.write(f"Error: {error}\n")
            f.write(f"\n{'='*50}\nTraceback:\n{'='*50}\n")
            f.write(traceback_str)
        return crash_file
    except:
        return None
def _load_trusted_apps():
    """Загрузить доверенные приложения из файла безопасности"""
    sec_file = os.path.join(AIRQ_CONFIG_SECURITY, "security.json")
    try:
        if os.path.exists(sec_file):
            with open(sec_file, 'r') as f:
                data = json.load(f)
            return data.get("trusted_apps", [])
    except:
        pass
    return []

def _save_trusted_app(app_id):
    """Добавить приложение в доверенные"""
    sec_file = os.path.join(AIRQ_CONFIG_SECURITY, "security.json")
    data = {}
    try:
        if os.path.exists(sec_file):
            with open(sec_file, 'r') as f:
                data = json.load(f)
    except:
        pass
    
    trusted = data.get("trusted_apps", [])
    if app_id not in trusted:
        trusted.append(app_id)
    data["trusted_apps"] = trusted
    
    try:
        with open(sec_file, 'w') as f:
            json.dump(data, f, indent=2)
    except:
        pass
def _registry_get(path):
    """Получить значение из реестра по пути"""
    registry = _load_registry()
    keys = path.replace("\\", "/").split("/")
    current = registry
    for key in keys:
        if isinstance(current, dict) and key in current:
            current = current[key]
        else:
            return None
    return current

def _registry_set(path, value):
    """Установить значение в реестр"""
    registry = _load_registry()
    keys = path.replace("\\", "/").split("/")
    current = registry
    for key in keys[:-1]:
        if key not in current:
            current[key] = {}
        current = current[key]
    current[keys[-1]] = value
    return _save_registry(registry)
def _apply_rairq_settings_to_aq():
    """Применить настройки из .rairq к глобальным переменным AirQuantinum"""
    global boot_animation, language, theme, AQ_MEMORY_LIMIT
    global animations_enabled, sound_enabled, notification_sound
    global auto_save, backup_enabled, cpu_clock, timeout_enabled
    global APP_TIMEOUT_MIN, APP_TIMEOUT_MAX, debug_mode, developer_mode
    global bios_password_enabled
    
    if not BIOS_SETTINGS:
        return
    
    # Маппинг полей .rairq → переменные AQ
    s = BIOS_SETTINGS
    
    # Boot
    if "boot_animation" in s:
        boot_animation = s["boot_animation"]
    
    # Локаль
    if "language" in s:
        language = s["language"]
    
    # CPU режим → cpu_clock
    cpu_mode = s.get("cpu_mode", "normal")
    if cpu_mode == "turbo" or cpu_mode == "max":
        cpu_clock = "overclock"
    elif cpu_mode == "eco":
        cpu_clock = "underclock"
    else:
        cpu_clock = "normal"
    
    # Память (в МБ из BIOS → байты для AQ)
    if "memory_limit_mb" in s:
        AQ_MEMORY_LIMIT = s["memory_limit_mb"] * 1024 * 1024
    
    # Безопасность
    if "bios_lock" in s:
        bios_password_enabled = s["bios_lock"]
    
    # Failsafe = безопасный режим AQ
    if s.get("failsafe", False):
        animations_enabled = False
        sound_enabled = False
        notification_sound = False
    else:
        animations_enabled = s.get("boot_animation", True)
    
    # Debug
    debug_mode = s.get("debug", False)
    developer_mode = s.get("debug", False)
    
    add_log("INFO", f"Applied {len(s)} BIOS settings to AirQuantinum [3017]")


def _save_aq_settings_to_rairq():
    """Сохранить текущие настройки AQ обратно в .rairq"""
    if not BIOS_AVAILABLE:
        return
    
    try:
        from bios import read_rairq, write_rairq, RAIRQ_FILE # type: ignore
        header, payload = read_rairq()
        if not header or not payload:
            return
        
        # Синхронизировать payload с текущими настройками AQ
        payload["boot_animation"] = boot_animation
        payload["system_language"] = language
        payload["memory_limit_mb"] = AQ_MEMORY_LIMIT // (1024 * 1024)
        payload["bios_lock"] = bios_password_enabled
        payload["failsafe_mode"] = not animations_enabled and not sound_enabled
        payload["debug_mode"] = debug_mode
        
        # CPU режим
        if cpu_clock == "overclock":
            payload["cpu_mode"] = "turbo"
        elif cpu_clock == "underclock":
            payload["cpu_mode"] = "eco"
        else:
            payload["cpu_mode"] = "normal"
        
        write_rairq(header, payload)
        add_log("SUCCESS", "Settings synced to .rairq [4024]")
    except Exception as e:
        add_log("ERROR", f"Sync to .rairq failed: {e} [1024]")
def _load_bios_config():
    """Загрузить настройки BIOS из файла"""
    global boot_device, cpu_clock, system_time_offset, boot_animation
    global bios_password_enabled, bios_password
    
    bios_file = os.path.join(AIRQ_CONFIG_BIOS, "bios.json")
    try:
        if os.path.exists(bios_file):
            with open(bios_file, 'r') as f:
                data = json.load(f)
            boot_device = data.get("boot_device", "internal")
            cpu_clock = data.get("cpu_clock", "normal")
            system_time_offset = data.get("time_offset", 0)
            boot_animation = data.get("boot_animation", True)
            bios_password_enabled = data.get("password_enabled", False)
            bios_password = data.get("password_hash", "")
            globals()["debug_mode"] = bool(data.get("debug_mode", globals().get("debug_mode", False)))
            globals()["developer_mode"] = bool(data.get("developer_mode", globals().get("developer_mode", False)))
            globals()["animations_enabled"] = bool(data.get("animations_enabled", globals().get("animations_enabled", True)))
            globals()["sound_enabled"] = bool(data.get("sound_enabled", globals().get("sound_enabled", False)))
            globals()["auto_save"] = bool(data.get("auto_save", globals().get("auto_save", True)))
            globals()["backup_enabled"] = bool(data.get("backup_enabled", globals().get("backup_enabled", True)))
            return True
    except:
        pass
    return False

def _save_bios_config():
    """Сохранить настройки BIOS в файл"""
    bios_file = os.path.join(AIRQ_CONFIG_BIOS, "bios.json")
    data = {
        "version": "1.05",
        "boot_device": boot_device,
        "cpu_clock": cpu_clock,
        "time_offset": system_time_offset,
        "boot_animation": boot_animation,
        "password_enabled": bios_password_enabled,
        "password_hash": bios_password,
        "debug_mode": bool(globals().get("debug_mode", False)),
        "developer_mode": bool(globals().get("developer_mode", False)),
        "animations_enabled": bool(globals().get("animations_enabled", True)),
        "sound_enabled": bool(globals().get("sound_enabled", False)),
        "auto_save": bool(globals().get("auto_save", True)),
        "backup_enabled": bool(globals().get("backup_enabled", True)),
        "simulated_firmware": True
    }
    try:
        with open(bios_file, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except:
        return False
def bios_system_config():
    """Настройки системы в BIOS"""
    global system_time_offset, animations_enabled, sound_enabled
    
    while True:
        header('BIOS SYSTEM CONFIGURATION')
        _aq_settings_print(f"{CYAN}System Configuration{RESET}")
        _aq_settings_print(f"Current Time Offset: {system_time_offset} seconds")
        _aq_settings_print(f"Animations: {'Enabled' if animations_enabled else 'Disabled'}")
        _aq_settings_print(f"Sound: {'Enabled' if sound_enabled else 'Disabled'}")
        _aq_settings_print()
        _aq_settings_print(f"1 - Set Time Offset")
        _aq_settings_print(f"2 - Toggle Animations")
        _aq_settings_print(f"3 - Toggle Sound")
        _aq_settings_print(f"0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        if choice == 0:
            return
        elif choice == 1:
            offset = safe_input("Enter time offset in seconds: ", int)
            if offset is not None:
                system_time_offset = offset
        elif choice == 2:
            animations_enabled = not animations_enabled
        elif choice == 3:
            sound_enabled = not sound_enabled

def bios_boot_config():
    """Настройки загрузки в BIOS"""
    global boot_device, boot_animation
    
    while True:
        header('BIOS BOOT CONFIGURATION')
        _aq_settings_print(f"{CYAN}Boot Configuration{RESET}")
        _aq_settings_print(f"Boot Device: {boot_device}")
        _aq_settings_print(f"Boot Animation: {'Enabled' if boot_animation else 'Disabled'}")
        _aq_settings_print()
        _aq_settings_print(f"1 - Set Boot Device (internal/network/usb)")
        _aq_settings_print(f"2 - Toggle Boot Animation")
        _aq_settings_print(f"0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        if choice == 0:
            return
        elif choice == 1:
            device = input("Enter boot device (internal/network/usb): ").strip().lower()
            if device in ["internal", "network", "usb"]:
                boot_device = device
        elif choice == 2:
            boot_animation = not boot_animation

def bios_security_config():
    """Настройки безопасности в BIOS"""
    global bios_password_enabled, bios_password, debug_mode, developer_mode
    
    while True:
        header('BIOS SECURITY')
        _aq_settings_print(f"{CYAN}Security Configuration{RESET}")
        _aq_settings_print(f"BIOS Password: {'Enabled' if bios_password_enabled else 'Disabled'}")
        _aq_settings_print(f"Debug Mode: {'Enabled' if debug_mode else 'Disabled'}")
        _aq_settings_print(f"Developer Mode: {'Enabled' if developer_mode else 'Disabled'}")
        _aq_settings_print()
        _aq_settings_print(f"1 - Set/Change BIOS Password")
        _aq_settings_print(f"2 - Toggle BIOS Password")
        _aq_settings_print(f"3 - Toggle Debug Mode")
        _aq_settings_print(f"4 - Toggle Developer Mode")
        _aq_settings_print(f"0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        if choice == 0:
            return
        elif choice == 1:
            new_pass = input("Enter new BIOS password: ")
            if new_pass:
                bios_password = new_pass
                bios_password_enabled = True
        elif choice == 2:
            bios_password_enabled = not bios_password_enabled
            if not bios_password_enabled:
                bios_password = ""
        elif choice == 3:
            debug_mode = not debug_mode
        elif choice == 4:
            developer_mode = not developer_mode

def bios_advanced_config():
    """Расширенные настройки в BIOS"""
    global cpu_clock, auto_save, backup_enabled, timeout_enabled, APP_TIMEOUT_MIN, APP_TIMEOUT_MAX
    
    while True:
        header('BIOS ADVANCED SETTINGS')
        _aq_settings_print(f"{CYAN}Advanced Configuration{RESET}")
        _aq_settings_print(f"CPU Clock: {cpu_clock}")
        _aq_settings_print(f"Auto Save: {'Enabled' if auto_save else 'Disabled'}")
        _aq_settings_print(f"Backup: {'Enabled' if backup_enabled else 'Disabled'}")
        _aq_settings_print(f"App Timeout: {'Enabled' if timeout_enabled else 'Disabled'}")
        _aq_settings_print(f"Timeout Range: {APP_TIMEOUT_MIN}-{APP_TIMEOUT_MAX} seconds")
        _aq_settings_print()
        _aq_settings_print(f"1 - Set CPU Clock (normal/overclock/underclock)")
        _aq_settings_print(f"2 - Toggle Auto Save")
        _aq_settings_print(f"3 - Toggle Backup")
        _aq_settings_print(f"4 - Toggle App Timeout")
        _aq_settings_print(f"5 - Set Timeout Range")
        _aq_settings_print(f"0 - Back")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        if choice == 0:
            return
        elif choice == 1:
            clock = input("Enter CPU clock mode (normal/overclock/underclock): ").strip().lower()
            if clock in ["normal", "overclock", "underclock"]:
                cpu_clock = clock
        elif choice == 2:
            auto_save = not auto_save
        elif choice == 3:
            backup_enabled = not backup_enabled
        elif choice == 4:
            timeout_enabled = not timeout_enabled
        elif choice == 5:
            min_val = safe_input("Enter minimum timeout (seconds): ", int)
            max_val = safe_input("Enter maximum timeout (seconds): ", int)
            if min_val is not None and max_val is not None and min_val < max_val:
                APP_TIMEOUT_MIN = max(5, min_val)
                APP_TIMEOUT_MAX = min(60, max_val)


    
        
       
def enter():
    """Экран входа"""
    print(f"{CYAN}{'═' * 50}{RESET}")
    print(f"   {t('login')} or {t('register')} to continue")
    print(f"{CYAN}{'═' * 50}{RESET}")
    
    print(f"\n1 - {t('login')}")
    print(f"2 - {t('register')}")
    print(f"3 - Continue as Guest (limited)")
    
    choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
    
    if choice == 1:
        login_screen()
        if logged_in:
            menu()
        else:
            enter()
    elif choice == 2:
        register_screen()
        if logged_in:
            menu()
        else:
            enter()
    elif choice == 3:
        notify("Guest mode - limited access", "warning")
        guest_menu()
    else:
        enter()

def guest_menu():
    """Меню для гостей"""
    while True:
        header("GUEST MODE")
        
        print(f"{YELLOW}Limited features. Login for full access.{RESET}\n")
        
        print(f"0 - {t('login')} / {t('register')}")
        print(f"1 - {t('calculator')}")
        print(f"2 - {t('time_app')}")
        print(f"3 - {t('about')}")
        print(f"4 - {t('shutdown')}")
        
        choice = safe_input(f"\n{YELLOW}>{RESET} ", int)
        
        if choice == 0:
            enter()
            return
        elif choice == 1:
            header(t("calculator").upper())
            print(f"{DIM}Type expression or '0' to exit{RESET}\n")
            while True:
                expr = input(f"{GREEN}calc>{RESET} ")
                if expr == "0":
                    break
                try:
                    result = _safe_expression(expr)
                    print(f"= {result}\n")
                except Exception as e:
                    print(f"{RED_TEXT}Error: {e}{RESET}\n")
        elif choice == 2:
            header(t("time_app").upper())
            now = datetime.now()
            print(f"\n   {CYAN}{BOLD}{now.strftime('%H:%M:%S')}{RESET}")
            print(f"   {now.strftime('%A, %d %B %Y')}")
            input(f"\n{t('press_enter')}")
        elif choice == 3:
            about_screen()
        elif choice == 4:
            shutdown_sequence()
        #type: ignore
def _boot_into_recovery():
    """Загрузка в recovery среду из работающей системы."""
    if not RECOVERY_AVAILABLE:
        notify("Recovery system not available. Place recovery.py next to airquantinum.py", "error")
        input(t("press_enter"))
        return

    rec_config = _recovery._load_json(_recovery.RECOVERY_CONFIG_FILE)

    if not rec_config.get("installed", False):
        notify("Recovery not installed.", "error")
        print(f"{YELLOW}  Place rootrecovery1.5.py in ~/.airquantinum/import/{RESET}")
        print(f"{YELLOW}  Then type: import rootrecovery1.5.py{RESET}")
        input(t("press_enter"))
        return

    success, result = _recovery._call_module_function(
        "rootrecovery1.5.py", "boot_recovery"
    )

    if success and isinstance(result, dict):
        _recovery.handle_recovery_result(result)
        if result.get("reboot", False):
            notify("Rebooting after recovery...", "info")
            time.sleep(0.5)
            boot_result = _recovery.full_boot_sequence()
            if boot_result == "safe":
                notify("Booted in safe mode", "warning")
    else:
        notify(f"Recovery failed: {result}", "error")

    input(t("press_enter"))
class RestartSignal(Exception):
    """Сигнал перезапуска системы вместо рекурсии."""
    pass
def main():
    clear_screen()
    """Главная функция запуска"""
    global first_boot, system_uptime_start, colors
    global animations_enabled, debug_mode, developer_mode, auto_save, backup_enabled
    global AQ_MEMORY_LIMIT, AQ_MEMORY_USED, AQ_RESERVATION_ENABLED
    global colors

    # Инициализация переменных по умолчанию

    logo = f"""
    {RESET}{CYAN}  
     █████╗ ██╗██████╗  ██████╗ ██╗   ██╗ █████╗ ███╗   ██╗████████╗██╗███╗   ██╗██╗   ██╗███╗   ███╗    ██╗   ██╗██╗     ██╗██╗  ██╗     
    ██╔══██╗██║██╔══██╗██╔═══██╗██║   ██║██╔══██╗████╗  ██║╚══██╔══╝██║████╗  ██║██║   ██║████╗ ████║    ██║   ██║██║    ███║██║  ██║ 
    ███████║██║██████╔╝██║   ██║██║   ██║███████║██╔██╗ ██║   ██║   ██║██╔██╗ ██║██║   ██║██╔████╔██║    ██║   ██║██║    ╚██║███████║
    ██╔══██║██║██╔══██╗██║▄▄ ██║██║   ██║██╔══██║██║╚██╗██║   ██║   ██║██║╚██╗██║██║   ██║██║╚██╔╝██║    ██║   ██║██║     ██║╚════██║   
    ██║  ██║██║██║  ██║╚██████╔╝╚██████╔╝██║  ██║██║ ╚████║   ██║   ██║██║ ╚████║╚██████╔╝██║ ╚═╝ ██║    ╚██████╔╝██║     ██║██╗  ██║   
    ╚═╝  ╚═╝╚═╝╚═╝  ╚═╝ ╚══▀▀═╝  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝   ╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚═╝     ╚═╝     ╚═════╝ ╚═╝     ╚═╝╚═╝  ╚═╝                        
    +-+-+-+-+-+-+-+ +-+-+-+-+-+-+ +-+-+-+-+ +-+-+-+ +-+-+-+-+-+-+-+ +-+-+-+-+                                             
    |F|r|e|e|d|o|m| |b|e|g|i|n|s| |f|r|o|m| |t|h|e| |c|o|m|m|a|n|d| |l|i|n|e| 
    +-+-+-+-+-+-+-+ +-+-+-+-+-+-+ +-+-+-+-+ +-+-+-+ +-+-+-+-+-+-+-+ +-+-+-+-+ 

    {RESET}
    {CYAN}   Version {VERSION or "???"} - {CODENAME or "???"}{RESET}
    {DIM}   {EDITION or "???"}{RESET}
    """
    print(logo)
    print(f"\r   {CYAN}● Loading configs... {RESET}", end="", flush=True)
    animations_enabled = True
    debug_mode = False
    developer_mode = False
    auto_save = True
    backup_enabled = True
    AQ_MEMORY_LIMIT = 8388608  # 8 MB (увеличено в 1.43)
    AQ_RESERVATION_ENABLED = True
    print(f"\r   {CYAN}● Initialising bools... {RESET}", end="", flush=True)
    try:
        # Загрузка конфигов ДО init_filesystem чтобы знать размер резервации
        temp_config = os.path.join(os.path.expanduser("~/.airquantinum"), "config.json")
        if os.path.exists(temp_config):
            try:
                with open(temp_config, 'r') as f:
                    cfg = json.load(f)
                    AQ_MEMORY_LIMIT = cfg.get("memory_limit", AQ_MEMORY_LIMIT)
                    AQ_RESERVATION_ENABLED = cfg.get("reservation_enabled", True)
            except:
                pass
        print(f"\r   {CYAN}● Initialising filesystem... {RESET}", end="         ", flush=True)   
        init_filesystem()  # Теперь создаст резервацию нужного размера
        print(f"\r   {CYAN}● Loading memory configurations... {RESET}", end="           ", flush=True)
        load_memory_config()

        
        # ═══ AirQuant BIOS 2.0 ═══
        if BIOS_AVAILABLE:
            print(f"\r   {CYAN}● Loading AirQuant BIOS 2.0... {RESET}", end="              ", flush=True)
            try:
                bios_payload = aq_boot_with_bios()
                if bios_payload:
                    BIOS_SETTINGS.update(aq_apply_bios_settings(bios_payload))
                    add_log("SUCCESS", "AirQuant BIOS 2.0 loaded [4026]")
                    # Применить настройки из BIOS к AirQuantinum
                    _apply_rairq_settings_to_aq()
                else:
                    add_log("WARNING", "BIOS returned no payload [2005]")
            except Exception as e:
                add_log("ERROR", f"BIOS load failed: {e} [1025]")
        else:
            add_log("WARNING", "bios.py not found — using legacy BIOS [2006]")
        if first_boot:
            print(f"\r   {CYAN}● First boot — entering BIOS Setup... {RESET}", end="", flush=True)
            time.sleep(0.5)
            if BIOS_AVAILABLE:
                try:
                    bios_main()  # Новый AirQuant BIOS 2.0
                    # Перезагрузить настройки после изменений
                    bios_payload = aq_boot_with_bios()
                    if bios_payload:
                        BIOS_SETTINGS.update(aq_apply_bios_settings(bios_payload))
                        _apply_rairq_settings_to_aq()
                except Exception as e:
                    add_log("ERROR", f"BIOS Setup failed: {e} [1026]")
                    bios_boot_screen()  # fallback на старый
            else:
                bios_boot_screen()  # старый BIOS если bios.py не найден
            first_boot = False
        print(f"\r   {CYAN}● Loading legacy BIOS configurations... {RESET}", end="         ", flush=True)
        _load_bios_config()
        print(f"\r   {CYAN}● Loading security configurations... {RESET}", end="         ", flush=True)
        _load_security_config()
        print(f"\r   {CYAN}● Loading leaderboards... {RESET}", end="            ", flush=True)
        load_leaderboards()
        print(f"\r   {CYAN}● Making system clock {RESET}", end="            ", flush=True)
        system_uptime_start = datetime.now()
        print(f"\r   {CYAN}● Local peer services ready {RESET}", end="          ", flush=True)
        print(f"\r   {CYAN}● Checking for UPS... {RESET}", end="", flush=True)
        if UPS_AVAILABLE:
            try:
                bc = _ups.get_charge()
                bcol = GREEN if bc['status'] in ('normal','charging') else (YELLOW if bc['status']=='warning' else RED_TEXT)
                print(f"{bcol}🔋 {bc['active_permille']}‰+{bc['reserve_permille']}‰{RESET}")
            except Exception:
                pass

        print(f"\r   {CYAN}● Checking for recovery modules... {RESET}", end="", flush=True)
        # Recovery boot sequence
        if RECOVERY_AVAILABLE:
            boot_result = _recovery.full_boot_sequence()
            if boot_result == "recovery":
                _boot_into_recovery()
            else:
                add_log('ERROR','Unable to enter recovery [1055]')
        else:
            add_log('INFO', "Recovery system isn't available [3022]")
        # Запуск системы с новой заставкой
        print(f"\r   {CYAN}● Startuping... {RESET}", end="", flush=True)
        startup()
        
    except KeyboardInterrupt:
        print(f"\n\n{YELLOW}Interrupted by user{RESET}")
        add_log("WARNING", "System interrupted by user [2007]")
        
        print("\n1 - Restart")
        print("2 - Shutdown")
        
        try:
            choice = input(f"\n{YELLOW}>{RESET} ")
            if choice == "1":
                main()
            else:
                shutdown_sequence()
        except:
            print('Fatal interruption. Shutdowning.')
            shutdown_sequence()
    except RestartSignal:
        raise   
    except Exception as e:
        # Экран ошибки
        clear_screen()
        tb = traceback.format_exc()
        if BIOS_AVAILABLE:
            try:
                # Если BIOS работает — включить failsafe
                from bios import read_rairq, write_rairq# type: ignore
                header, payload = read_rairq()
                if header and payload:
                    payload["failsafe_mode"] = True
                    payload["boot_animation"] = False
                    write_rairq(header, payload)
                    add_log("WARNING", "Failsafe mode enabled in BIOS [2008]")
            except:
                pass
                # Попробовать показать GSOD через recovery
        if RECOVERY_AVAILABLE:
            for _ in range(10):
                try:
                    tb = traceback.format_exc()
                    gsod_result = _recovery.gray_screen_of_death(
                        f"System Crash: {type(e).__name__}",
                        str(e)[:200],
                        "GSOD_MAIN_CRASH"
                    )
                    if gsod_result == "recovery":
                        _boot_into_recovery()
                        return
                except:
                    print(f"{RED_TEXT} Recovery failed. Restart? (y/n){RESET}")
                    e = safe_input(">>")
                    if e != "y":
                        break
            else:
                print(f"{DARK_GRAY} Cannot enter recovery mode.")
                add_log("ERROR","Recovery mode is broken or cannot access it from AirQuantinum. [1027]") # Если recovery тоже упал — показать стандартный экран ошибки
        try:   
            add_log("ERROR",f"Critical error: {tb.encode('utf-8').hex()} [1028]")
            
            print(f"""
{RED_TEXT}
   ╔══════════════════════════════════════════════════════════════════╗
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒╔═══════════════════════╗▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║          
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║ CRITICAL SYSTEM ERROR ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║                       
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒╚═══════════════════════╝▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║     
   ║▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒║
   ╚══════════════════════════════════════════════════════════════════╝       
    :( AirQuantinum UI crashed. Restart the process now.
    
    Error: 0x{tb[:32].encode('utf-8').hex() or 'UNCERRORID'}
    Error Type: {type(e).__name__ or None}
    Message: {str(e) or "No message"}
    ---------------------------------------
    System Info:    
     • Version: {VERSION or "???"} ({CODENAME or "???"})
     • Python: {sys.version.split()[0] or "NOT FOUND"}
     • Platform: {platform.system() or "Autonomous"}
    ---------------------------------------
    Options:
     1 - Restart system
     2 - Shutdown
     3 - Run diagnostics
     4 - Traceback
     
    """)
        
            add_log("ERROR", f"Critical error: {e} [1028]")
            
            choice = input(f"{YELLOW}>{RESET} ")
            if choice == "1":
                if RECOVERY_AVAILABLE:
                    _recovery.request_recovery_boot()
                    main()
            elif choice == "3":
                
                diagnose_critical_errors()
                print(tb)
                input(t("press_enter")) 
            elif choice == "4":
                print(f'''
                    {RED_TEXT}Traceback:{RESET}
                    {DIM}{tb or "No traceback"}{RESET}
                        
                    ''')
         
                input(t("press_enter")) 
                main()
             
            else:
                shutdown_sequence()
        except KeyboardInterrupt:
            while True: 
                att=0
                try:
                    att+=1
                    print("Proccess interrupted. Trying to restart") 
                    main()
                except:
                    print("Retrying... ({att})")

        except:
            
            print(f'''{DARK_GRAY}
▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒
▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒          
▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒ FATAL SYSTEM ERROR ▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒                       
▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒     
▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒

Unexpected error in the error screen. If you see it, you need to restart AirQ process.
This is a fatal error.
This can be caused by error of memory, Python error, library error, error handler error, or corupted files. 
Try to resatrt AirQuantinum. If it happens again, please report this to the developers.


''')
        
            sys.exit(200)
            
# ==================== ТОЧКА ВХОДА ====================


# Protected .cairq/.xairq integrity policy. Sidecar hashes detect manual modification;
# .cairq has a verified backup, while .xairq remains immutable through the application.
def _protected_digest_path(path): return path+".sha256"
def _protected_backup_valid(path):
    backup=path+".bak"; side=backup+".sha256"
    try:
        raw=Path(backup).read_bytes(); expected=Path(side).read_text(encoding="ascii").strip()
        return bool(expected and hmac.compare_digest(hashlib.sha256(raw).hexdigest(),expected))
    except OSError: return False

def save_airq_file(filepath, data):
    try:
        ext=os.path.splitext(str(filepath))[1].lower()
        if ext==".xairq":
            add_log("WARNING","Blocked write to immutable .xairq"); return False
        if ext==".cairq" and not _admin_authorized(): return False
        payload=pickle.dumps(data,protocol=pickle.HIGHEST_PROTOCOL)
        if ext in (".cairq",".xairq"):
            if os.path.exists(filepath):
                try:
                    old_bytes=Path(filepath).read_bytes()
                    _atomic_write_bytes(filepath+".bak",old_bytes)
                    _atomic_write_bytes(filepath+".bak.sha256",hashlib.sha256(old_bytes).hexdigest().encode("ascii"))
                except OSError: pass
            if not _atomic_write_bytes(filepath,payload): return False
            return _atomic_write_bytes(_protected_digest_path(filepath),hashlib.sha256(payload).hexdigest().encode("ascii"))
        return _atomic_write_bytes(filepath,payload)
    except Exception as e:
        add_log("ERROR",f"Save failed: {e} [1005]"); return False

def load_airq_file(filepath):
    try:
        if not os.path.isfile(filepath): return None
        if os.path.getsize(filepath)>64*1024*1024:
            add_log("ERROR","AQB ERROR: data file exceeds 64 MiB"); return None
        ext=os.path.splitext(str(filepath))[1].lower()
        if ext in (".cairq",".xairq"):
            side=_protected_digest_path(filepath)
            valid=False
            try:
                expected=Path(side).read_text(encoding="ascii").strip()
                raw=Path(filepath).read_bytes()
                valid=bool(expected and hmac.compare_digest(hashlib.sha256(raw).hexdigest(),expected))
            except OSError: pass
            if not valid:
                if _protected_backup_valid(filepath):
                    shutil.copy2(filepath+".bak",filepath)
                    shutil.copy2(filepath+".bak.sha256",side)
                else:
                    raise RuntimeError(f"Corrupted or manually modified protected file: {os.path.basename(filepath)}")
        with open(filepath,"rb") as f: return _RestrictedUnpickler(f).load()
    except Exception as e:
        add_log("ERROR",f"AQB ERROR loading data file: {e} [1006]"); return None



# --- v1.44 security hardening (integrity, administrator settings and user file operations) ---
def _integrity_key():
    """Load/create a per-install HMAC key; fail closed if the key is damaged."""
    key_path=os.path.join(AIRQ_ROOT,".airq_integrity.key")
    os.makedirs(AIRQ_ROOT,exist_ok=True)
    try:
        with open(key_path,"rb") as f: key=f.read(128)
        if len(key)!=32: raise RuntimeError("Integrity key has an invalid length")
        return key
    except FileNotFoundError:
        key=os.urandom(32)
        try:
            fd=os.open(key_path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,"wb") as f: f.write(key); f.flush(); os.fsync(f.fileno())
            try: os.chmod(key_path,0o600)
            except OSError: pass
            return key
        except FileExistsError:
            with open(key_path,"rb") as f: key=f.read(128)
            if len(key)!=32: raise RuntimeError("Integrity key has an invalid length")
            return key

def _integrity_tag(payload):
    return "hmac-sha256:"+hmac.new(_integrity_key(),payload,hashlib.sha256).hexdigest()

def _integrity_matches(payload, marker, allow_legacy=True):
    marker=str(marker or "").strip()
    if marker.startswith("hmac-sha256:"):
        expected=marker.split(":",1)[1]
        actual=hmac.new(_integrity_key(),payload,hashlib.sha256).hexdigest()
        return bool(expected) and hmac.compare_digest(actual,expected)
    # One-time compatibility path for old installations using an unkeyed checksum.
    return bool(allow_legacy and marker and hmac.compare_digest(hashlib.sha256(payload).hexdigest(),marker))

def _protected_backup_valid(path):
    try:
        raw=Path(path+".bak").read_bytes()
        marker=Path(path+".bak.sha256").read_text(encoding="ascii").strip()
        return _integrity_matches(raw,marker)
    except (OSError,RuntimeError): return False

def save_airq_file(filepath,data):
    """Atomically save .airq data; protected formats require authenticated authorization."""
    try:
        filepath=os.path.abspath(os.fspath(filepath)); ext=os.path.splitext(filepath)[1].lower()
        if ext==".xairq":
            add_log("WARNING","Blocked write to immutable .xairq"); return False
        if ext==".cairq" and not _admin_authorized(): return False
        payload=pickle.dumps(data,protocol=pickle.HIGHEST_PROTOCOL)
        if len(payload)>64*1024*1024: raise ValueError("Data file exceeds 64 MiB")
        if ext==".cairq" and os.path.exists(filepath):
            old=Path(filepath).read_bytes()
            if len(old)>64*1024*1024: raise ValueError("Existing protected file exceeds 64 MiB")
            if not _atomic_write_bytes(filepath+".bak",old): return False
            if not _atomic_write_bytes(filepath+".bak.sha256",_integrity_tag(old).encode("ascii")): return False
        if not _atomic_write_bytes(filepath,payload): return False
        if ext==".cairq":
            return _atomic_write_bytes(_protected_digest_path(filepath),_integrity_tag(payload).encode("ascii"))
        return True
    except Exception as e:
        add_log("ERROR",f"Save failed: {e} [1005]"); return False

def load_airq_file(filepath):
    """Restricted-unpickle .airq data and validate/upgrade protected-file integrity markers."""
    try:
        filepath=os.path.abspath(os.fspath(filepath))
        if not os.path.isfile(filepath): return None
        size=os.path.getsize(filepath)
        if size>64*1024*1024: raise RuntimeError("data file exceeds 64 MiB")
        ext=os.path.splitext(filepath)[1].lower()
        if ext in (".cairq",".xairq"):
            side=_protected_digest_path(filepath)
            raw=Path(filepath).read_bytes()
            try: marker=Path(side).read_text(encoding="ascii").strip()
            except OSError: marker=""
            valid=_integrity_matches(raw,marker)
            if valid and ext==".cairq" and marker and not marker.startswith("hmac-sha256:"):
                # Migrate a verified legacy .cairq checksum; .xairq must remain read-only.
                _atomic_write_bytes(side,_integrity_tag(raw).encode("ascii"))
            if not valid:
                if ext==".cairq" and _protected_backup_valid(filepath):
                    backup=Path(filepath+".bak").read_bytes()
                    _atomic_write_bytes(filepath,backup)
                    _atomic_write_bytes(side,_integrity_tag(backup).encode("ascii"))
                    raw=backup
                else:
                    raise RuntimeError(f"Corrupted or manually modified protected file: {os.path.basename(filepath)}")
        with open(filepath,"rb") as f: return _RestrictedUnpickler(f).load()
    except Exception as e:
        add_log("ERROR",f"AQB ERROR loading data file: {e} [1006]")
        return None

def _admin_config_read():
    """Verify administrator configuration with keyed integrity and recover only verified backups."""
    path=_admin_config_path(); header="# DO NOT EDIT MANUALLY — AirQuantinum administrator settings\n"
    def parse(raw):
        if not raw.startswith(header): raise ValueError("invalid header")
        data=json.loads(raw.split("\n",1)[1]); marker=data.pop("checksum",None)
        canonical=json.dumps(data,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")
        if marker and str(marker).startswith("hmac-sha256:"):
            if not hmac.compare_digest(_integrity_tag(canonical),str(marker)): raise ValueError("configuration signature mismatch")
        elif marker and hmac.compare_digest(hashlib.sha256(canonical).hexdigest(),str(marker)):
            # Existing checksum-only configurations are accepted once, then upgraded.
            data["_legacy_checksum_verified"]=True
        else: raise ValueError("configuration signature mismatch")
        return data
    try:
        raw=Path(path).read_text(encoding="utf-8")
        data=parse(raw)
        legacy=data.pop("_legacy_checksum_verified",False)
        if legacy: _admin_config_write(data)
        return data
    except FileNotFoundError: return {}
    except Exception as exc:
        backup=path+".bak"
        try:
            raw=Path(backup).read_text(encoding="utf-8")
            data=parse(raw); data.pop("_legacy_checksum_verified",None)
            _atomic_write_bytes(path,raw.encode("utf-8"))
            return data
        except Exception as backup_exc:
            raise RuntimeError("AQB ERROR: administrator configuration is damaged; no verified backup available") from backup_exc

def _admin_config_write(data):
    path=_admin_config_path(); os.makedirs(os.path.dirname(path),exist_ok=True)
    clean=dict(data); clean.pop("_legacy_checksum_verified",None)
    canonical=json.dumps(clean,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode("utf-8")
    clean["checksum"]=_integrity_tag(canonical)
    raw="# DO NOT EDIT MANUALLY — AirQuantinum administrator settings\n"+json.dumps(clean,ensure_ascii=False,indent=2)
    if os.path.exists(path):
        try:
            previous=Path(path).read_bytes()
            if len(previous)<=1024*1024: _atomic_write_bytes(path+".bak",previous)
        except OSError: pass
    return _atomic_write_bytes(path,raw.encode("utf-8"))

def _safe_user_path(name,home=None):
    """Resolve one user-relative path; reject absolute paths, traversal and symlink escapes."""
    home=os.path.realpath(home or _user_home())
    raw=os.fspath(name)
    if not raw or os.path.isabs(raw): raise ValueError("absolute paths are not allowed")
    candidate=os.path.realpath(os.path.join(home,raw))
    try: inside=os.path.commonpath([candidate,home])==home
    except (ValueError,OSError): inside=False
    if not inside: raise ValueError("path escapes the user's home directory")
    return candidate

def _safe_transfer(args,operation,label):
    if len(args)<2:
        print(f"{RED_TEXT}{label}: source and destination are required{RESET}"); return
    if not logged_in or not current_user:
        print(f"{RED_TEXT}Login required{RESET}"); return
    home=_user_home()
    try:
        src=_safe_user_path(args[0],home); dst=_safe_user_path(args[1],home)
        if os.path.islink(src) or not os.path.isfile(src): raise ValueError("source must be a regular non-symlink file")
        if os.path.isdir(dst): dst=_safe_user_path(os.path.join(args[1],os.path.basename(src)),home)
        source_operation="delete" if operation=="move" else "read"
        for candidate,op in ((src,"read"),(src,source_operation),(dst,"write")):
            ok,msg=_extension_guard(candidate,op)
            if not ok: raise PermissionError(msg)
        parent=os.path.dirname(dst)
        if not _inside_user_home(parent,home) or not os.path.isdir(parent): raise ValueError("destination must be an existing directory inside your home")
        if os.path.islink(dst): raise ValueError("symlink destinations are not allowed")
        if operation=="copy": shutil.copy2(src,dst)
        else: shutil.move(src,dst)
        print(f"{label}: completed safely")
    except Exception as exc:
        print(f"{RED_TEXT}{label}: {exc}{RESET}")

def copy_files_advanced(args): return _safe_transfer(args,"copy","copy")
def move_files_advanced(args): return _safe_transfer(args,"move","move")
def copy_files_linux(args): return _safe_transfer(args,"copy","cp")
def move_files_linux(args): return _safe_transfer(args,"move","mv")



def _extension_guard(path,operation="read"):
    """Apply the format policy consistently across every UI file operation."""
    ext=os.path.splitext(os.fspath(path))[1].lower()
    if ext==".xairq":
        return (True,"") if operation=="read" else (False,".xairq is immutable: write/delete/rename is forbidden")
    if ext==".cairq" and operation in ("write","delete","rename"):
        if not _admin_authorized("Administrator password required: "): return False,"Administrator authorization required"
    return True,""

def _tree_operation_guard(path,operation):
    """Prevent directory operations from bypassing protected-file rules for descendants."""
    path=os.path.realpath(path)
    if os.path.islink(path): return False,"Symbolic links are not allowed"
    if not os.path.isdir(path): return _extension_guard(path,operation)
    for base,dirs,files in os.walk(path,followlinks=False):
        dirs[:]=[d for d in dirs if not os.path.islink(os.path.join(base,d))]
        for name in files:
            candidate=os.path.join(base,name)
            ok,msg=_extension_guard(candidate,operation)
            if not ok: return False,f"{msg}: {name}"
    return True,""


# --- Compact legacy-style UI and sealed .xairq access policy ---
_CORE_IMPORT_REQUIREMENTS=(
    ("datetime",("datetime","timedelta")),("re",()),("os",()),("ast",()),("sys",()),
    ("time",()),("uuid",()),("math",()),("json",()),("queue",()),("pickle",()),
    ("random",()),("string",()),("shutil",()),("socket",()),("hashlib",()),("hmac",()),
    ("zipfile",()),("platform",()),("calendar",()),("traceback",()),("threading",()),
    ("pathlib",("Path",)),
)
def _missing_core_imports():
    missing=[]
    for module,names in _CORE_IMPORT_REQUIREMENTS:
        try:
            loaded=__import__(module,fromlist=list(names) or ["__name__"])
            absent=[name for name in names if not hasattr(loaded,name)]
            if absent: missing.append(module+" (missing "+", ".join(absent)+")")
        except Exception as exc:
            missing.append(module+" ("+type(exc).__name__+")")
    return missing

def startup():
    """Short traditional AirQuantinum splash with only significant notices."""
    clear_screen(); colors=get_theme_colors()
    width=min(max(get_term_width(),40),72); rule="─"*max(24,width-4)
    print(f"{colors['primary']}{BOLD}AirQuantinum{RESET} {DIM}v{VERSION} · {CODENAME}{RESET}")
    print(f"{DIM}{rule}{RESET}")
    print(f"{DIM}{datetime.now().astimezone().strftime('%a %d %b %Y  %H:%M:%S %Z')}{RESET}")
    try:
        users=get_all_users(); names=[str(u) for u in users[:6]]
        accounts=", ".join(names) if names else "none configured"
        if len(users)>6: accounts+=f"  +{len(users)-6} more"
        print(f"Accounts  {accounts}")
    except Exception: print("Accounts  unavailable")
    notices=[]
    missing=_missing_core_imports()
    if missing: notices.append(("Some libraries missing: "+", ".join(missing[:5]),"error"))
    if not PSUTIL_AVAILABLE: notices.append(("PSUTIL not installed","warning"))
    if not _aq_network_id(): notices.append(("Local-only mode","info"))
    if RECOVERY_AVAILABLE: notices.append(("Recovery system available","info"))
    try:
        suspicious=[n for n in os.listdir(AIRQ_ROOT) if "inject" in n.lower() or n.lower().endswith((".py.injected",".dll.injected"))]
        if suspicious: notices.append(("Injected files detected: "+", ".join(suspicious[:4]),"error"))
    except OSError: pass
    if notices:
        print(f"{DIM}{rule}{RESET}")
        for message,level in notices:
            color=RED_TEXT if level in ("warning","error","critical") else YELLOW
            print(f"{color}• {message}{RESET}")
            if level in ("warning","error","critical"): push_notification(message,level)
    print(f"\n{DIM}{EDITION}{RESET}")
    if boot_animation:
        print(f"{CYAN}Entering AirQuantinum…{RESET}",end="",flush=True); time.sleep(0.25)
        print("\r"+" "*min(width,60)+"\r",end="")
    print(f"{GREEN}{t('welcome')}{RESET}\n")
    add_log("SUCCESS","System started [4025]")
    enter()

def menu():
    """Compact menu in the original sectioned style with a one-line notification strip."""
    while True:
        header("MAIN MENU"); colors=get_theme_colors()
        try:
            items=_load_notifications(); unread=[n for n in items if isinstance(n,dict) and not n.get("read",False)]
            last=unread[-1] if unread else None
            stamp=last.get("date","")[:16].replace("T"," ") if last else "all clear"
            tone=RED_TEXT if unread else DIM
            print(f"{tone}▸ Notifications: {len(unread)} unread  ·  {stamp}  [A] archive{RESET}")
        except Exception: print(f"{DIM}▸ Notifications unavailable{RESET}")
        if logged_in and current_user:
            user_data=get_current_user_data() or {}; profile=user_data.get("profile",{}); stats=user_data.get("stats",{})
            shield=f"{YELLOW}♜ {RESET}" if is_admin_account(current_user) else ""
            avatar=profile.get("avatar","👤")
            badge=f"{GREEN}●{RESET}" if account_type=="global" else f"{YELLOW}○{RESET}"
            print(f"{badge} {shield}{avatar} {BOLD}{current_user}{RESET}  Lv.{stats.get('level',1)}")
            print(f"{GREEN if _aq_network_id() else DIM}⚡ {_aq_profile().get('name','Local only')}{RESET}")
        else: print(f"{RED_TEXT}○ Not logged in{RESET}")
        print(f"\n0 - {t('restart')}\n\n{CYAN}━━━ Main ━━━{RESET}")
        print(f"1 - {t('apps')}\n2 - {t('games')}\n3 - {t('store')}\n4 - {t('messenger')}")
        print(f"\n{CYAN}━━━ System ━━━{RESET}")
        print(f"5 - {t('account')}\n6 - {t('settings')}\n7 - {t('utilities')}")
        print(f"\n{CYAN}━━━ Other ━━━{RESET}")
        print(f"8 - {t('update_center')}\n9 - {t('shutdown')}")
        choice=safe_input(f"\n{colors['secondary']}>{RESET} ",str).strip()
        if choice.lower()=="a": notification_center(); continue
        if choice=="0": raise RestartSignal()
        if choice=="1": apps_menu()
        elif choice=="2": games_menu()
        elif choice=="3": store_menu()
        elif choice=="4": flare_app()
        elif choice=="5": account_menu()
        elif choice=="6": settings_menu()
        elif choice=="7": utilities_menu()
        elif choice=="8": update_center()
        elif choice=="9": shutdown_sequence()

def _extension_guard(path,operation="read"):
    """Apply format policy consistently: .xairq is sealed even against reads."""
    ext=os.path.splitext(os.fspath(path))[1].lower()
    if ext==".xairq": return False,".xairq files are sealed: no read or modification is allowed"
    if ext==".cairq" and operation in ("write","delete","rename"):
        if not _admin_authorized("Administrator password required: "):
            return False,"Administrator authorization required"
    return True,""

def load_airq_file(filepath):
    """Load ordinary/protected AQ data; .xairq is never opened or read."""
    try:
        filepath=os.path.abspath(os.fspath(filepath))
        if os.path.splitext(filepath)[1].lower()==".xairq":
            add_log("WARNING","Blocked read of sealed .xairq file"); return None
        if not os.path.isfile(filepath) or os.path.getsize(filepath)>64*1024*1024: return None
        ext=os.path.splitext(filepath)[1].lower()
        if ext==".cairq":
            raw=Path(filepath).read_bytes(); side=_protected_digest_path(filepath)
            marker=Path(side).read_text(encoding="ascii").strip()
            if not _integrity_matches(raw,marker):
                if not _protected_backup_valid(filepath):
                    raise RuntimeError("AQB ERROR: corrupted .cairq and no valid backup")
                raw=Path(filepath+".bak").read_bytes()
                _atomic_write_bytes(filepath,raw)
                _atomic_write_bytes(side,_integrity_tag(raw).encode("ascii"))
            elif marker and not marker.startswith("hmac-sha256:"):
                _atomic_write_bytes(side,_integrity_tag(raw).encode("ascii"))
        with open(filepath,"rb") as f: return _RestrictedUnpickler(f).load()
    except Exception as exc:
        add_log("ERROR",f"AQB ERROR loading data file: {exc} [1006]"); return None



# ==================== Integrated local-first workspace ====================
# JSON documents are data only: never eval(), exec() or unpickle network payloads.
import ipaddress
import secrets

_AQ_LAN_PORT = 48736
_AQ_PEERS = {}
_AQ_STOP = threading.Event()
_AQ_THREAD = None
_AQ_WORKSPACES = {}

def _aq_scope():
    name = str(current_user or "guest")
    return hashlib.sha256(name.encode("utf-8")).hexdigest()[:20]

def _aq_folder(kind):
    if kind not in ("lan", "flare", "animator", "import", "plugins", "modules", "updates"):
        raise ValueError("unknown workspace")
    path = os.path.join(AIRQ_ROOT, "workspace", kind)
    os.makedirs(path, exist_ok=True)
    return path

def _aq_path(kind, name):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,60}", name):
        raise ValueError("invalid identifier")
    return os.path.join(_aq_folder(kind), name + ".json")

def _aq_read(path, fallback=None):
    try:
        if os.path.getsize(path) > 2 * 1024 * 1024: raise ValueError("document too large")
        with open(path, encoding="utf-8") as f: return json.load(f)
    except (OSError, ValueError, TypeError): return fallback

def _aq_write(path, data):
    raw=json.dumps(data, ensure_ascii=False, sort_keys=True).encode("utf-8")
    if len(raw)>2*1024*1024: raise ValueError("workspace limit: 2 MB per document")
    return _atomic_write_bytes(path, raw)

def _aq_profile():
    path=_aq_path("lan", _aq_scope())
    return _aq_read(path, {}) or {}

def _aq_save_profile(profile):
    _aq_write(_aq_path("lan", _aq_scope()), profile)

def _aq_network_id():
    return _aq_profile().get("network_id", "")

def _aq_local_address():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("192.0.2.1", 9))
            return sock.getsockname()[0]
    except OSError: return "127.0.0.1"

def _aq_valid_peer(host):
    """Only allow explicit RFC1918/loopback IPv4 destinations for this LAN feature."""
    try:
        addr=ipaddress.ip_address(str(host).strip())
        allowed=(ipaddress.ip_network('10.0.0.0/8'),
                 ipaddress.ip_network('172.16.0.0/12'),
                 ipaddress.ip_network('192.168.0.0/16'),
                 ipaddress.ip_network('127.0.0.0/8'))
        return addr.version==4 and any(addr in network for network in allowed)
    except ValueError:
        return False

def _aq_packet(kind, body=None):
    profile=_aq_profile()
    packet={"kind":kind,"network":profile.get("network_id", ""),
            "user":str(current_user or "guest")[:48],"device":profile.get("device", ""),
            "version":VERSION,"body":body or {}}
    if kind=="sync" and profile.get("secret"):
        canonical=json.dumps(packet,sort_keys=True,ensure_ascii=False).encode("utf-8")
        packet["auth"]=hmac.new(bytes.fromhex(profile["secret"]),canonical,hashlib.sha256).hexdigest()
    return packet

def _aq_exchange(host, packet, timeout=1.5):
    if not _aq_valid_peer(host): raise ValueError("peer must be on the local subnet")
    raw=json.dumps(packet, ensure_ascii=False).encode("utf-8")
    if len(raw)>32768: raise ValueError("packet too large")
    with socket.create_connection((host, _AQ_LAN_PORT), timeout=timeout) as conn:
        conn.settimeout(timeout); conn.sendall(raw+b"\n")
        with conn.makefile("rb") as f: response=f.readline(32769)
    if len(response)>32768: raise ValueError("oversized response")
    return json.loads(response.decode("utf-8"))

def _aq_events_path(): return _aq_path("flare", _aq_scope())

def _aq_events():
    events=_aq_read(_aq_events_path(), [])
    return events if isinstance(events,list) else []

def _aq_merge_event(event):
    if not isinstance(event,dict): return False
    if event.get("kind") not in ("message","news","poll","vote","animation","media"): return False
    if not re.fullmatch(r"[0-9a-f]{32}",str(event.get("id", ""))): return False
    if not isinstance(event.get("room"),str) or len(event["room"])>64: return False
    if not isinstance(event.get("text"),str) or len(event["text"])>4000: return False
    if not isinstance(event.get("author"),str) or len(event["author"])>48: return False
    if not _aq_policy()["save_history"]: return False
    events=_aq_events()
    if any(e.get("id")==event["id"] for e in events): return False
    events.append({k:event[k] for k in ("id","kind","room","text","author","time") if k in event})
    _aq_write(_aq_events_path(), events[-1200:]); return True

def _aq_handle(conn, address):
    try:
        if not _aq_valid_peer(address[0]): return
        conn.settimeout(2)
        with conn.makefile("rb") as f: raw=f.readline(32769)
        if len(raw)>32768: return
        packet=json.loads(raw.decode("utf-8"))
        profile=_aq_profile()
        if not isinstance(packet,dict) or not profile.get("network_id") or packet.get("network")!=profile["network_id"]:
            reply={"ok":False,"error":"different network"}
        elif packet.get("kind")=="hello":
            # Possession of a network secret is required before accepting a peer.
            nonce=packet.get("body",{}).get("nonce", "")
            if not isinstance(nonce,str) or not re.fullmatch("[0-9a-f]{32}",nonce): return
            secret=bytes.fromhex(profile["secret"])
            digest=hmac.new(secret,nonce.encode(),hashlib.sha256).hexdigest()
            join_proof=packet.get("body",{}).get("join_proof")
            expected_join=hmac.new(secret,("airq-join:"+nonce).encode(),hashlib.sha256).hexdigest()
            if join_proof is not None:
                if not hmac.compare_digest(str(join_proof),expected_join):
                    reply={"ok":False,"error":"invalid join proof"}
                    conn.sendall(json.dumps(reply).encode("utf-8")+b"\n")
                    return
                _AQ_PEERS[address[0]]=time.time()
            reply={"ok":True,"proof":digest,"device":profile["device"]}
        elif packet.get("kind")=="sync":
            signed={k:v for k,v in packet.items() if k!="auth"}
            canonical=json.dumps(signed,sort_keys=True,ensure_ascii=False).encode("utf-8")
            expected=hmac.new(bytes.fromhex(profile["secret"]),canonical,hashlib.sha256).hexdigest()
            if not hmac.compare_digest(str(packet.get("auth","")),expected):
                reply={"ok":False,"error":"invalid membership proof"}
            else:
                policy=_aq_policy()
                for event in packet.get("body",{}).get("events",[])[:100]:
                    if (event.get("kind")=="news" and policy["sync_news"]) or (event.get("kind")!="news" and policy["sync_messages"]):
                        _aq_merge_event(event)
                reply={"ok":True,"events":[e for e in _aq_events()[-100:] if
                    (e.get("kind")=="news" and policy["sync_news"]) or
                    (e.get("kind")!="news" and policy["sync_messages"])]}
        else: reply={"ok":False,"error":"unknown request"}
        conn.sendall(json.dumps(reply,ensure_ascii=False).encode("utf-8")+b"\n")
    except (OSError, ValueError, TypeError, KeyError): pass

def _aq_listener():
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as server:
            server.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
            server.bind(("0.0.0.0",_AQ_LAN_PORT)); server.listen(8); server.settimeout(0.5)
            while not _AQ_STOP.is_set():
                try:
                    conn,addr=server.accept()
                    with conn: _aq_handle(conn,addr)
                except socket.timeout: continue
    except OSError as exc: print("Local peer listener unavailable:",exc)

def _aq_start_listener():
    global _AQ_THREAD
    if not _AQ_THREAD or not _AQ_THREAD.is_alive():
        _AQ_STOP.clear(); _AQ_THREAD=threading.Thread(target=_aq_listener,daemon=True,name="AirQ LAN")
        _AQ_THREAD.start()

def _aq_join(host):
    profile=_aq_profile()
    if not profile.get("secret"): raise ValueError("create/join a network first")
    nonce=secrets.token_hex(16)
    join_proof=hmac.new(bytes.fromhex(profile["secret"]),("airq-join:"+nonce).encode(),hashlib.sha256).hexdigest()
    response=_aq_exchange(host,_aq_packet("hello",{"nonce":nonce,"join_proof":join_proof}))
    expected=hmac.new(bytes.fromhex(profile["secret"]),nonce.encode(),hashlib.sha256).hexdigest()
    if not hmac.compare_digest(str(response.get("proof","")),expected):
        raise ValueError("peer did not prove network membership")
    _AQ_PEERS[host]=time.time()
    return response

def _aq_sync():
    count=0
    policy=_aq_policy()
    outgoing=[e for e in _aq_events()[-100:] if
              (e.get("kind")=="news" and policy["sync_news"]) or
              (e.get("kind")!="news" and policy["sync_messages"])]
    for host in list(_AQ_PEERS):
        try:
            _aq_join(host)
            result=_aq_exchange(host,_aq_packet("sync",{"events":outgoing}))
            if result.get("ok"):
                for item in result.get("events",[])[:100]:
                    if (item.get("kind")=="news" and policy["sync_news"]) or (item.get("kind")!="news" and policy["sync_messages"]):
                        count+=int(_aq_merge_event(item))
        except (OSError,ValueError,KeyError): _AQ_PEERS.pop(host,None)
    return count

def _aq_post(kind, room, text):
    event={"id":uuid.uuid4().hex,"kind":kind,"room":room[:64],
           "author":str(current_user or "guest")[:48],"text":text[:4000],"time":datetime.now().isoformat(timespec="seconds")}
    _aq_merge_event(event); _aq_sync()

def _aq_make_invitation(ttl_hours=24):
    """Create a private share-code containing endpoint + network key; never a public link."""
    import base64
    profile=_aq_profile()
    host=_aq_local_address()
    secret=str(profile.get('secret','')).lower()
    if not profile.get('network_id') or not re.fullmatch(r'[0-9a-f]{64}',secret):
        raise ValueError('create a network first')
    if not _aq_valid_peer(host) or host.startswith('127.'):
        raise ValueError('no usable local IPv4 address; connect to Wi-Fi/Ethernet first')
    payload={'v':1,'name':str(profile.get('name','AirQuantinum LAN'))[:48],
             'network':profile['network_id'],'secret':secret,'host':host,
             'port':int(_AQ_LAN_PORT),'expires':int(time.time()+max(1,min(int(ttl_hours),72))*3600)}
    raw=json.dumps(payload,separators=(',',':'),sort_keys=True).encode('utf-8')
    return 'AQI1.'+base64.urlsafe_b64encode(raw).decode('ascii').rstrip('=')

def _aq_read_invitation(code):
    """Decode and validate a time-limited AirQuantinum invitation code."""
    import base64
    code=''.join(str(code).split())
    if len(code)>2048 or not code.startswith('AQI1.'):
        raise ValueError('invalid invite code; expected AQI1 code')
    encoded=code[5:]
    try:
        raw=base64.urlsafe_b64decode(encoded+'='*((4-len(encoded)%4)%4))
        payload=json.loads(raw.decode('utf-8'))
    except (ValueError,UnicodeError,json.JSONDecodeError) as exc:
        raise ValueError('invite code is damaged') from exc
    if not isinstance(payload,dict) or payload.get('v')!=1:
        raise ValueError('unsupported invite version')
    secret=str(payload.get('secret','')).lower()
    if not re.fullmatch(r'[0-9a-f]{64}',secret): raise ValueError('invalid invite key')
    expected=hashlib.sha256(bytes.fromhex(secret)).hexdigest()[:32]
    if not hmac.compare_digest(expected,str(payload.get('network',''))):
        raise ValueError('invite network fingerprint mismatch')
    try: expires=int(payload.get('expires',0))
    except (TypeError,ValueError): expires=0
    if expires<time.time(): raise ValueError('invite expired; ask the owner for a new one')
    host=str(payload.get('host',''))
    if not _aq_valid_peer(host) or host.startswith('127.'):
        raise ValueError('invite endpoint must be a private local IPv4 address')
    try: port=int(payload.get('port',0))
    except (TypeError,ValueError): port=0
    if port!=int(_AQ_LAN_PORT): raise ValueError('unsupported network port')
    return payload

def _aq_join_invitation(code):
    """Install the invite key only after the endpoint proves membership."""
    payload=_aq_read_invitation(code)
    previous=_aq_profile()
    profile={'name':str(payload.get('name','AirQuantinum LAN'))[:48],
             'network_id':payload['network'],'secret':payload['secret'],
             'device':uuid.uuid4().hex}
    _aq_save_profile(profile)
    _AQ_PEERS.clear()
    _aq_start_listener()
    try:
        response=_aq_join(payload['host'])
        _aq_sync()
        return response,payload
    except (OSError,ValueError,KeyError):
        _aq_save_profile(previous)
        _AQ_PEERS.clear()
        raise

def _aq_ping_peers(samples=4):
    """Measure authenticated AirQuantinum TCP challenge RTT, not ICMP echo latency."""
    results=[]
    for host in list(_AQ_PEERS):
        timings=[]; failures=0
        for _ in range(max(1,min(int(samples),8))):
            started=time.perf_counter()
            try:
                _aq_join(host)
                timings.append((time.perf_counter()-started)*1000.0)
            except (OSError,ValueError,KeyError):
                failures+=1
        if timings:
            ordered=sorted(timings)
            results.append((host,len(timings),failures,min(timings),sum(timings)/len(timings),ordered[len(ordered)//2]))
        else: results.append((host,0,failures,None,None,None))
    return results

def aq_network_messenger():
    """Basic shared LAN chat backed by the existing authenticated event sync."""
    if not _aq_network_id():
        notify('Join or create an AirQuantinum network first','warning')
        return
    room='general'
    while True:
        profile=_aq_profile()
        header('AIRQUANT MESSENGER',f"{profile.get('name','LAN')} · room #{room}")
        print(f"Network peers: {len(_AQ_PEERS)}  |  local: {_aq_local_address()}:{_AQ_LAN_PORT}")
        print('1 - Show/sync messages')
        print('2 - Send message')
        print('3 - Change room')
        print('4 - Synchronize now')
        print('0 - Back')
        choice=input(f"\n{YELLOW}❯{RESET} ").strip()
        if choice=='0': return
        if choice=='1':
            try: _aq_sync()
            except (OSError,ValueError) as exc: print('Sync warning:',exc)
            events=[e for e in _aq_events() if e.get('kind')=='message' and e.get('room')==room][-60:]
            mini_header(f'#{room} · {len(events)} recent messages')
            if not events: print('No messages yet. Send the first one.')
            for event in events:
                print(f"[{event.get('time','')}] {event.get('author','?')}: {event.get('text','')}")
        elif choice=='2':
            text=input('Message (Enter cancels): ').strip()
            if text:
                _aq_post('message',room,text[:4000])
                print('Message queued locally and synchronized with reachable peers.')
        elif choice=='3':
            value=input('Room name (1-32 letters/numbers/_/-): ').strip()
            if re.fullmatch(r'[A-Za-z0-9_-]{1,32}',value): room=value
            else: print('Invalid room name.')
        elif choice=='4':
            try: print('New messages:',_aq_sync())
            except (OSError,ValueError) as exc: print('Sync warning:',exc)
        else: print('Choose 0, 1, 2, 3 or 4.')
        input('\nPress Enter to continue...')

def aq_network_ping_menu():
    """Show measured round-trip timing to explicitly trusted peers."""
    if not _AQ_PEERS:
        print('No trusted peers yet. Join by invitation first.')
        return
    print('Measuring authenticated AirQuantinum handshake RTT (not ICMP ping)...')
    print('Peer | success | loss | min / avg / median (ms)')
    for host,ok,failed,minimum,average,median in _aq_ping_peers(4):
        total=ok+failed; loss=(failed/total*100.0) if total else 100.0
        if ok:
            print(f'{host} | {ok}/{total} | {loss:.0f}% | {minimum:.1f} / {average:.1f} / {median:.1f}')
        else: print(f'{host} | 0/{total} | 100% | unreachable')
    input('\nPress Enter to return...')

def aq_network_menu():
    """Manage invite-based AirQuantinum LAN, chat, synchronization and peer RTT."""
    if not logged_in:
        notify('Sign in first','warning')
        return
    while True:
        profile=_aq_profile()
        header('🌐 LOCAL NETWORK','AirQuantinum LAN · '+str(profile.get('name','Not joined')))
        mini_header('CONNECTION')
        _aq_settings_print('Network:',profile.get('name','Not joined'))
        _aq_settings_print('Local address:',f'{_aq_local_address()}:{_AQ_LAN_PORT}')
        _aq_settings_print('Trusted peers:',len(_AQ_PEERS))
        mini_header('NETWORK ACTIONS')
        _aq_settings_option(1,'Create network + invite','copy a time-limited code; no IP typing')
        _aq_settings_option(2,'Join with invitation','paste AQI1 invite; endpoint connects automatically')
        _aq_settings_option(3,'Add peer by IP','advanced fallback for local subnet')
        _aq_settings_option(4,'Synchronize','exchange messages with reachable peers')
        _aq_settings_option(5,'Leave network','remove local membership and trusted peers')
        _aq_settings_option(6,'Network status','show interfaces and trusted peers')
        _aq_settings_option(7,'AirQuant Messenger','send/read messages in shared rooms')
        _aq_settings_option(8,'Ping trusted peers','measure authenticated round-trip time')
        print()
        _aq_settings_option(0,'Back','return to Settings')
        choice=input(f"\n{YELLOW}❯{RESET} ").strip()
        if choice=='0': return
        try:
            if choice=='1':
                name=input('Network name: ').strip()[:48]
                if not name: continue
                secret=secrets.token_hex(32)
                profile={'name':name,'network_id':hashlib.sha256(bytes.fromhex(secret)).hexdigest()[:32],
                         'secret':secret,'device':uuid.uuid4().hex}
                _aq_save_profile(profile); _AQ_PEERS.clear(); _aq_start_listener()
                code=_aq_make_invitation(24)
                mini_header('PRIVATE INVITATION · EXPIRES IN 24 HOURS')
                print(code)
                print('Send this entire code privately. It contains the network key; anyone holding it can join.')
                print('Works with devices on the same reachable private LAN/Wi-Fi; router client isolation/firewall may block it.')
                input('\nPress Enter to continue...')
            elif choice=='2':
                code=input('Paste AQI1 invitation code: ').strip()
                if code.startswith('AQI1.'):
                    response,payload=_aq_join_invitation(code)
                    _aq_settings_print('Joined network:',payload.get('name','AirQuantinum LAN'))
                    _aq_settings_print('Verified host device:',response.get('device','unknown'))
                    _aq_settings_print('Connected endpoint:',payload['host'])
                    notify('Invitation accepted; peer connected and initial sync completed.','success')
                else:
                    # Backward compatibility for existing 64-hex invitation keys.
                    secret=code
                    if not re.fullmatch('[0-9a-fA-F]{64}',secret): raise ValueError('paste an AQI1 invite (legacy 64-hex key also accepted)')
                    secret=secret.lower()
                    profile={'name':input('Network label: ').strip()[:48],
                             'network_id':hashlib.sha256(bytes.fromhex(secret)).hexdigest()[:32],
                             'secret':secret,'device':uuid.uuid4().hex}
                    _aq_save_profile(profile); _AQ_PEERS.clear(); _aq_start_listener()
                    notify('Key installed. Use Add peer by IP or request a new AQI1 invite for auto-connect.','success')
            elif choice=='3':
                host=input('Private IPv4 address: ').strip()
                response=_aq_join(host)
                print('Verified peer device:',response.get('device','unknown'))
                print('New messages synchronized:',_aq_sync())
            elif choice=='4': print('New messages:',_aq_sync())
            elif choice=='5': _aq_save_profile({}); _AQ_PEERS.clear(); notify('Left the local network.','info')
            elif choice=='6':
                info=get_real_network_info()
                mini_header('LOCAL INTERFACES')
                interfaces=info.get('interfaces',[]) if isinstance(info,dict) else []
                if not interfaces:
                    try:
                        found=sorted({item[4][0] for item in socket.getaddrinfo(socket.gethostname(),None,socket.AF_INET,socket.SOCK_DGRAM) if item[4][0] and not item[4][0].startswith('127.')})
                    except OSError: found=[]
                    interfaces=[{'name':'Local interface','ip':addr,'netmask':None} for addr in found]
                if not interfaces: _aq_settings_print('No active network interfaces were reported.')
                for iface in interfaces:
                    ip=str(iface.get('ip','—')); mask=iface.get('netmask')
                    try: subnet=str(ipaddress.ip_interface(f'{ip}/{mask}').network) if mask else 'subnet unavailable'
                    except ValueError: subnet='subnet unavailable'
                    _aq_settings_print(f"📡 {iface.get('name','Interface')} · {ip} · {subnet}")
                mini_header('TRUSTED PEERS')
                if not _AQ_PEERS: _aq_settings_print('No peers connected yet.')
                for host,last_seen in sorted(_AQ_PEERS.items()):
                    _aq_settings_print(f"🟢 {host} · last seen {max(0,int(time.time()-last_seen))}s ago")
                input('\nPress Enter to return...')
            elif choice=='7': aq_network_messenger()
            elif choice=='8': aq_network_ping_menu()
            else: notify('Choose a number shown in the menu.','warning')
        except (ValueError,OSError,KeyError) as exc:
            notify(f'LAN: {exc}','error')

def flare_app():
    if not logged_in: print("Sign in first"); return
    while True:
        print("\nFlare | peers",len(_AQ_PEERS),"| 1 Rooms  2 Read  3 Send  4 Poll  5 Vote  6 News  7 Sync  0 Back")
        action=input("> ").strip()
        if action=="0": return
        if action=="1": print("Rooms:",", ".join(sorted({e.get("room","") for e in _aq_events()})) or "general")
        elif action=="2":
            room=input("Room [general]: ").strip() or "general"
            for e in _aq_events()[-150:]:
                if e.get("room")==room: print(e.get("time",""),e.get("author",""),"["+e.get("kind","")+"]",e.get("text",""))
        elif action in ("3","4","5","6"):
            room="news" if action=="6" else (input("Room [general]: ").strip() or "general")
            text=input("Text (poll: question | option1 | option2; media: local description only): ").strip()
            if text: _aq_post({"3":"message","4":"poll","5":"vote","6":"news"}[action],room,text)
        elif action=="7": print("New events:",_aq_sync())

def animator_app():
    if not logged_in: print("Sign in first"); return
    key=_aq_scope(); path=_aq_path("animator",key)
    while True:
        frames=_aq_read(path,[]) or []
        print("\nAnimator |",len(frames),"frames | 1 Add  2 Play  3 Delete  4 Post  0 Back")
        choice=input("> ").strip()
        if choice=="0": return
        if choice=="1":
            lines=[]; print("Enter up to 16 lines; empty line ends frame")
            for _ in range(16):
                line=input("| ")[:64]
                if not line: break
                lines.append(line)
            if lines and len(frames)<100: frames.append("\n".join(lines)); _aq_write(path,frames)
        elif choice=="2":
            for frame in frames:
                print("\033[2J\033[H"+frame,flush=True); time.sleep(0.4)
        elif choice=="3":
            try: frames.pop(int(input("Frame number (1-based): "))-1); _aq_write(path,frames)
            except (ValueError,IndexError): print("Invalid frame")
        elif choice=="4" and frames:
            text="\n--- frame ---\n".join(frames)
            if len(text)>4000: print("Animation exceeds message limit")
            else: _aq_post("animation",input("Room [general]: ").strip() or "general",text)

def _aq_policy():
    defaults={"save_history":True,"sync_news":True,"sync_messages":True,
              "show_profile":True,"share_status":False}
    saved=_aq_read(_aq_path("lan","policy_"+_aq_scope()),{}) or {}
    return {k:bool(saved.get(k,v)) for k,v in defaults.items()}

def aq_data_settings():
    if not logged_in: return
    path=_aq_path("lan", "policy_"+_aq_scope())
    defaults={"save_history":True,"sync_news":True,"sync_messages":True,"show_profile":True,"share_status":False}
    active=("save_history","sync_news","sync_messages")
    labels={"save_history":"Save activity history","sync_news":"Sync news","sync_messages":"Sync messages","show_profile":"Show profile (stored only)","share_status":"Share online status (stored only)"}
    while True:
        policy=_aq_read(path,{}) or {}; policy={k:bool(policy.get(k,v)) for k,v in defaults.items()}
        header('DATA SETTINGS','History and synchronization preferences')
        mini_header('AVAILABLE OPTIONS')
        for i,(key,val) in enumerate(policy.items(),1):
            state="ON" if val else "OFF"
            detail=' · not connected to an active feature' if key not in active else ''
            _aq_settings_option(i,labels.get(key,key.replace('_',' ').title()),state+detail)
        print()
        _aq_settings_option(0,'Back','return to Settings')
        choice=input("\nSelect a number: ").strip()
        if choice=="0": return
        if choice.isdecimal() and 1<=int(choice)<=len(policy):
            key=list(policy)[int(choice)-1]
def flare_app():
    """Warm, flame-themed local-first community interface."""
    if not logged_in:
        notify('Sign in first','warning')
        return
    while True:
        events=_aq_events()
        rooms=sorted({e.get('room','general') for e in events if isinstance(e,dict)}) or ['general']
        header('🔥 FLARE','Your local-first community · stay connected')
        mini_header('LIVE STATUS')
        _aq_settings_print(f'🟢 Trusted peers: {len(_AQ_PEERS)}')
        _aq_settings_print(f'💬 Saved posts: {len(events)}')
        _aq_settings_print('🏠 Rooms: '+', '.join(rooms[:6]))
        mini_header('FLARE STUDIO')
        _aq_settings_option(1,'Explore rooms','see available rooms')
        _aq_settings_option(2,'Read a room','browse recent posts')
        _aq_settings_option(3,'Send a message','post to a room')
        _aq_settings_option(4,'Create a poll','question | option 1 | option 2')
        _aq_settings_option(5,'Cast a vote','post your vote to a room')
        _aq_settings_option(6,'Share news','publish to the news room')
        _aq_settings_option(7,'Sync now','exchange with trusted LAN peers')
        print()
        _aq_settings_option(0,'Back','return to Applications')
        action=input(f"\n{YELLOW}🔥 ❯{RESET} ").strip()
        if action=='0': return
        if action=='1':
            print('\n🔥 Rooms: '+', '.join(rooms))
            input('Press Enter to return...')
        elif action=='2':
            room=input('Room [general]: ').strip() or 'general'
            matching=[e for e in events if e.get('room')==room]
            mini_header('🔥 #'+room)
            if not matching: _aq_settings_print('No posts here yet. Be the first to start the conversation!')
            for e in matching[-80:]:
                icon={'news':'📰','poll':'📊','vote':'🗳️','message':'💬','animation':'🎞️','media':'🖼️'}.get(e.get('kind'),'🔥')
                _aq_settings_print(f"{icon} {e.get('time','')} · {e.get('author','')}: {e.get('text','')}")
            input('\nPress Enter to return...')
        elif action in ('3','4','5','6'):
            kind={'3':'message','4':'poll','5':'vote','6':'news'}[action]
            room='news' if action=='6' else (input('Room [general]: ').strip() or 'general')
            prompt='Question | option 1 | option 2' if action=='4' else 'Your message'
            text=input(f'{prompt}: ').strip()
            if text:
                _aq_post(kind,room,text)
                notify('🔥 Posted to Flare.','success')
        elif action=='7':
            notify(f'Flare sync complete · {_aq_sync()} new item(s).','success')
        else: notify('Choose a number shown in the menu.','warning')

def _aq_air_app_path(identifier):
    if not isinstance(identifier,str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,60}",identifier):
        raise ValueError("invalid app ID")
    return os.path.join(_aq_folder("import"),identifier+".air")

def _aq_air_app_catalog():
    catalog=[]
    for path in sorted(Path(_aq_folder("import")).glob("*.air"),key=lambda p:p.name.casefold()):
        if path.is_symlink() or not path.is_file(): continue
        doc=_aq_read(str(path),{})
        try:
            _aq_package_validate(doc,"air")
            catalog.append({"id":path.stem,"name":doc["name"],"pages":len(doc["pages"]),"valid":True})
        except ValueError:
            catalog.append({"id":path.stem,"name":"(invalid package)","pages":0,"valid":False})
    return catalog

def aq_air_catalog():
    while True:
        catalog=_aq_air_app_catalog()
        print("\nApp Catalog |",len(catalog),"packages | 1 List  2 Open  3 Remove  0 Back")
        action=input("> ").strip()
        if action=="0": return
        if action=="1":
            if not catalog: print("No imported .air apps")
            for item in catalog:
                status="OK" if item["valid"] else "INVALID"
                print(f"{item['id']} | {item['name']} | {item['pages']} pages | {status}")
        elif action in ("2","3"):
            identifier=input("App ID: ").strip()
            try: path=_aq_air_app_path(identifier)
            except ValueError as exc: print(exc); continue
            if action=="3":
                if not os.path.isfile(path) or os.path.islink(path): print("App not found"); continue
                if input("Type DELETE to remove this .air package: ").strip()=="DELETE":
                    os.remove(path); print("Removed:",identifier)
                else: print("Cancelled")
                continue
            doc=_aq_read(path,{})
            try:
                _aq_package_validate(doc,"air")
                print("\n",doc["name"],"|",len(doc["pages"]),"pages")
                for number,page in enumerate(doc["pages"],1):
                    print(f"\n--- Page {number}/{len(doc['pages'])} ---\n{page}")
                    if number<len(doc["pages"]): input("Enter for next page")
            except ValueError as exc: print("Cannot open app:",exc)

def aq_packages_menu():
    while True:
        print("\nPackages | .air are static text/page bundles; .xair command maps are not executable code")
        print("1 App catalog  2 Open app  3 Create .air  4 Create .xair plugin  5 Commands  0 Back")
        action=input("> ").strip(); folder=_aq_folder("import")
        if action=="0": return
        if action=="1": aq_air_catalog()
        elif action=="2":
            name=input("Filename (without .air): ").strip()
            if not re.fullmatch(r"[a-zA-Z0-9_-]{1,60}",name): continue
            doc=_aq_read(os.path.join(folder,name+".air"),{})
            try:
                _aq_package_validate(doc,"air")
                for page in doc["pages"]: print("\n"+page); input("Enter to continue")
            except ValueError as exc: print(exc)
        elif action in ("3","4"):
            name=input("ID (letters, digits, _ or -): ").strip()
            if not re.fullmatch(r"[a-zA-Z0-9_-]{1,60}",name): continue
            title=input("Name: ").strip()[:48]
            if action=="3":
                pages=[]
                while len(pages)<30:
                    page=input("Page text (blank = finish): ").strip()[:4000]
                    if not page: break
                    pages.append(page)
                doc={"format":"air","name":title,"pages":pages}
                dest=os.path.join(folder,name+".air")
            else:
                commands={}
                while len(commands)<20:
                    command=input("Command (blank = finish): ").strip()
                    if not command: break
                    if re.fullmatch(r"[a-z][a-z0-9_-]{0,23}",command): commands[command]=input("Output: ")[:1000]
                doc={"format":"xair","name":title,"commands":commands}
                dest=os.path.join(_aq_folder("plugins"),name+".xair")
            try: _aq_package_validate(doc,doc["format"]); _aq_write(dest,doc); print("Saved:",os.path.basename(dest))
            except ValueError as exc: print(exc)
        elif action=="5": print("Plugin commands: ",", ".join(_aq_plugin_commands()) or "none")

def _aq_plugin_commands():
    commands={}
    for path in Path(_aq_folder("plugins")).glob("*.xair"):
        doc=_aq_read(path,{})
        try: commands.update(_aq_package_validate(doc,"xair")["commands"])
        except (ValueError,KeyError): continue
    return commands

def aq_module_menu(kind):
    path=_aq_path("modules",kind)
    while True:
        data=_aq_read(path,{}) or {}
        header(kind.upper()+' SETTINGS','Module configuration')
        mini_header('CURRENT VALUES')
        if data:
            for key,value in data.items(): _aq_settings_print(f'{key}: {value}')
        else: _aq_settings_print('No custom values are set.')
        mini_header('ACTIONS')
        _aq_settings_option(1,'Set a value','supported keys: theme, animations, debug, safe_mode')
        _aq_settings_option(2,'Delete a value','remove one saved key')
        print()
        _aq_settings_option(0,'Back','return to Settings')
        choice=input("\nSelect an action: ").strip()
        if choice=="0": return
        if choice=="1":
            key=input("Setting (theme, animations, debug, safe_mode): ").strip()
            if key in ("theme","animations","debug","safe_mode"):
                data[key]=input("Value: ").strip()[:40]; _aq_write(path,data)
            else: notify('That setting key is not supported.','warning')
        elif choice=="2":
            key=input("Key to delete: ").strip()
            if key in data: data.pop(key); _aq_write(path,data)
        else: notify('Choose a number shown in the menu.','warning')

def aq_loader():
    header('STARTUP LOADER','Local-only startup · executable injections are disabled')
    mini_header('CONFIGURATION SUMMARY')
    _aq_settings_print('BIOS settings:',_aq_read(_aq_path("modules","bios"),{}))
    _aq_settings_print('Recovery settings:',_aq_read(_aq_path("modules","recovery"),{}))
    _aq_settings_print('Available plugin commands:',len(_aq_plugin_commands()))
    input("\nPress Enter to return to Settings...")

# Recovery backup engine and menu live in the separate recovery_workspace.py module.

def aq_recovery():
    """Launch Phoenix Recovery, falling back to the original workspace panel."""
    try:
        import phoenix_recovery
        phoenix_recovery.recovery_menu(AIRQ_ROOT, scope=_aq_scope())
    except ImportError as exc:
        print("Phoenix Recovery package unavailable:", exc)
        try:
            import recovery_workspace as _aq_recovery_workspace
            _aq_recovery_workspace.recovery_menu(
                AIRQ_ROOT, _aq_scope(), _aq_events,
                lambda events: _aq_write(_aq_events_path(), events),
                _AQ_PEERS, lambda: aq_module_menu("recovery"))
        except ImportError as fallback_exc:
            print("Legacy recovery workspace unavailable:", fallback_exc)



# --- Productivity suite integrated into the AirQuantinum monolith ---
import csv as _aqp_csv, json as _aqp_json, os as _aqp_os, platform as _aqp_platform, tempfile as _aqp_tempfile, uuid as _aqp_uuid
from datetime import datetime as _aqp_datetime
from pathlib import Path as _aqp_Path
_AQP_ROOT = _aqp_Path(_aqp_os.path.expanduser('~/.airquantinum/apps'))
_AQP_MAX_BYTES = 2 * 1024 * 1024

def aqp__path(name):
    if name not in {'notes', 'tasks', 'settings', 'journal'}:
        raise ValueError('invalid data file')
    _AQP_ROOT.mkdir(parents=True, exist_ok=True)
    return _AQP_ROOT / (name + '.airq')

def aqp__load(name, default):
    p = aqp__path(name)
    try:
        if p.is_symlink():
            raise ValueError(f'{p.name} must not be a symlink')
        if p.stat().st_size > _AQP_MAX_BYTES:
            raise ValueError(f'{p.name} exceeds size limit')
        value = _aqp_json.loads(p.read_text(encoding='utf-8'))
        return value if isinstance(value, type(default)) else default
    except FileNotFoundError:
        return default
    except (OSError, UnicodeError, _aqp_json.JSONDecodeError, ValueError) as exc:
        print(f'Could not load {p.name}: {exc}')
        return default

def aqp__save(name, value):
    raw = _aqp_json.dumps(value, ensure_ascii=False, indent=2).encode('utf-8')
    if len(raw) > _AQP_MAX_BYTES:
        raise ValueError('data exceeds 2 MiB')
    target = aqp__path(name)
    if target.is_symlink():
        raise ValueError(f'{target.name} must not be a symlink')
    fd, tmp = _aqp_tempfile.mkstemp(prefix='.aq-', dir=str(_AQP_ROOT))
    try:
        with _aqp_os.fdopen(fd, 'wb') as f:
            f.write(raw)
            f.flush()
            _aqp_os.fsync(f.fileno())
        _aqp_os.replace(tmp, target)
    finally:
        if _aqp_os.path.exists(tmp):
            _aqp_os.unlink(tmp)

def aqp__ask(prompt):
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        return ''

def aqp_notes_app():
    """Terminal Notes menu matching the AirQuantinum 0/1/2/3/4 workflow."""
    notes = aqp__load('notes', [])
    if not isinstance(notes, list):
        notes = []

    def display_title(note):
        return (str(note.get('title') or '').strip() or '(untitled)')[:120]

    def print_frame():
        print('╔' + '═' * 68 + '╗')
        print('║' + 'Notes'.center(68) + '║')
        print('╚' + '═' * 68 + '╝')

    def save():
        aqp__save('notes', notes)

    while True:
        print_frame()
        print('0 back | 1 create | 2 view/edit | 3 delete | 4 list/group')
        choice = aqp__ask('> ').strip().lower()
        if choice in {'0', 'back', 'q', 'quit'}:
            save()
            return
        if choice == '1':
            title = aqp__ask('Title: ').strip()
            if not title:
                print('Cancelled: title cannot be empty.')
                continue
            print('Text (enter a single . on a line to finish):')
            lines = []
            while len('\\n'.join(lines)) < 20000:
                line = aqp__ask('  ')
                if line == '.':
                    break
                lines.append(line)
            tags_text = aqp__ask('Group/tags (comma-separated, optional): ').strip()
            note = {'id': _aqp_uuid.uuid4().hex, 'title': title[:120],
                    'body': '\n'.join(lines)[:20000],
                    'tags': [tag.strip()[:40] for tag in tags_text.split(',') if tag.strip()][:20],
                    'created': _aqp_datetime.now().isoformat(timespec='seconds'),
                    'updated': _aqp_datetime.now().isoformat(timespec='seconds')}
            notes.insert(0, note)
            save()
            print('✓ Note created and saved locally.')
        elif choice == '2':
            if not notes:
                print('No notes yet. Use 1 to create one.')
                continue
            for i, note in enumerate(notes, 1):
                tags = ', '.join(note.get('tags', [])) or 'ungrouped'
                print(f"{i}. {display_title(note)}  [{tags}]  {note.get('updated', '')}")
            try:
                note = notes[int(aqp__ask('Note number (0 to cancel): ')) - 1]
            except (ValueError, IndexError):
                continue
            print('\n' + '─' * 70 + '\n' + display_title(note) + '\n' + '─' * 70)
            print(note.get('body', '') or '(empty note)')
            if aqp__ask('Edit this note? [y/N]: ').strip().lower() not in {'y', 'yes'}:
                continue
            title = aqp__ask('New title (blank keeps current): ').strip()
            if title:
                note['title'] = title[:120]
            if aqp__ask('Replace text? [y/N]: ').strip().lower() in {'y', 'yes'}:
                print('Text (enter a single . on a line to finish):')
                lines = []
                while len('\n'.join(lines)) < 20000:
                    line = aqp__ask('  ')
                    if line == '.':
                        break
                    lines.append(line)
                note['body'] = '\n'.join(lines)[:20000]
            tags = aqp__ask('New group/tags (blank keeps current): ').strip()
            if tags:
                note['tags'] = [tag.strip()[:40] for tag in tags.split(',') if tag.strip()][:20]
            note['updated'] = _aqp_datetime.now().isoformat(timespec='seconds')
            save()
            print('✓ Note updated.')
        elif choice == '3':
            if not notes:
                print('Nothing to delete.')
                continue
            for i, note in enumerate(notes, 1):
                print(f'{i}. {display_title(note)}')
            try:
                index = int(aqp__ask('Delete number (0 to cancel): ')) - 1
                if not 0 <= index < len(notes):
                    continue
            except ValueError:
                continue
            if aqp__ask(f"Type DELETE to remove '{display_title(notes[index])}': ") == 'DELETE':
                removed = notes.pop(index)
                save()
                print('✓ Deleted:', display_title(removed))
            else:
                print('Cancelled.')
        elif choice == '4':
            if not notes:
                print('No notes to list.')
                continue
            groups = {}
            for note in notes:
                tags = note.get('tags') or ['Ungrouped']
                for tag in tags:
                    groups.setdefault(str(tag), []).append(note)
            print(f'\nAll notes ({len(notes)}):')
            for i, note in enumerate(notes, 1):
                print(f"  {i}. {display_title(note)} — {note.get('updated', 'not saved')}")
            print('\nGroups:')
            for group in sorted(groups, key=str.casefold):
                print(f'  [{group}] ({len(groups[group])})')
                for note in groups[group]:
                    print('    •', display_title(note))
            filter_group = aqp__ask('Show one group (Enter for all): ').strip()
            if filter_group:
                matches = groups.get(filter_group, [])
                print(f'\n{filter_group}:')
                for note in matches:
                    print(' •', display_title(note))
                if not matches:
                    print('No matching group.')
        else:
            print('Choose 0, 1, 2, 3 or 4.')

def aqp_tasks_app():
    tasks = aqp__load('tasks', [])
    while True:
        settings = aqp__load('settings', {})
        sort_by = settings.get('task_sort', 'created')
        print(f'\nTasks (sort: {sort_by}) — 1 list  2 add  3 complete/reopen  4 delete  0 back')
        c = aqp__ask('> ')
        if c == '0':
            return
        if c == '1':
            ordered = sorted(tasks, key=lambda t: (bool(t.get('done')), t.get('due') or '9999-99-99' if sort_by == 'due' else t.get('created', '')))
            for i, t in enumerate(ordered, 1):
                print(f"{i}. [{('x' if t.get('done') else ' ')}] {t.get('title')}  due:{t.get('due') or '-'}")
        elif c == '2':
            title = aqp__ask('Task: ')
            if title:
                tasks.append({'id': _aqp_uuid.uuid4().hex, 'title': title[:300], 'due': aqp__ask('Due date (optional): ')[:40], 'done': False, 'created': _aqp_datetime.now().isoformat(timespec='seconds')})
                aqp__save('tasks', tasks)
        elif c == '3':
            try:
                ordered = sorted(tasks, key=lambda t: (bool(t.get('done')), t.get('due') or '9999-99-99' if sort_by == 'due' else t.get('created', '')))
                chosen = ordered[int(aqp__ask('Task number: ')) - 1]
                t = next((item for item in tasks if item.get('id') == chosen.get('id')))
                t['done'] = not t.get('done', False)
                aqp__save('tasks', tasks)
            except (ValueError, IndexError, StopIteration):
                print('Invalid task number')
        elif c == '4':
            try:
                ordered = sorted(tasks, key=lambda t: (bool(t.get('done')), t.get('due') or '9999-99-99' if sort_by == 'due' else t.get('created', '')))
                chosen = ordered[int(aqp__ask('Delete number: ')) - 1]
                settings = aqp__load('settings', {})
                if settings.get('confirm_delete', True) and aqp__ask('Type DELETE to confirm: ') != 'DELETE':
                    continue
                tasks.remove(chosen)
                aqp__save('tasks', tasks)
            except (ValueError, IndexError):
                print('Invalid task number')

def aqp_export_tasks_csv():
    tasks = aqp__load('tasks', [])
    out = _AQP_ROOT / 'tasks.csv'
    if out.is_symlink():
        raise ValueError('CSV export path must not be a symlink')
    fd, tmp = _aqp_tempfile.mkstemp(prefix='.aq-csv-', dir=str(_AQP_ROOT))
    try:
        with _aqp_os.fdopen(fd, 'w', encoding='utf-8-sig', newline='') as f:
            w = _aqp_csv.DictWriter(f, fieldnames=['title', 'due', 'done', 'created'])
            w.writeheader()
            w.writerows(({k: t.get(k, '') for k in w.fieldnames} for t in tasks))
            f.flush()
            _aqp_os.fsync(f.fileno())
        _aqp_os.replace(tmp, out)
    finally:
        if _aqp_os.path.exists(tmp):
            _aqp_os.unlink(tmp)
    print('Exported', len(tasks), 'tasks to', out)

def aqp_import_tasks_csv():
    src = _aqp_Path(aqp__ask('CSV path: ').strip('"'))
    if not src.is_file() or src.stat().st_size > _AQP_MAX_BYTES:
        print('File missing or larger than 2 MiB')
        return
    try:
        with src.open(encoding='utf-8-sig', newline='') as f:
            reader = _aqp_csv.DictReader(f)
            if not {'title'}.issubset(reader.fieldnames or []):
                raise ValueError('CSV requires a title column')
            new = []
            for row in reader:
                title = (row.get('title') or '').strip()
                if title:
                    new.append({'id': _aqp_uuid.uuid4().hex, 'title': title[:300], 'due': (row.get('due') or '')[:40], 'done': str(row.get('done', '')).lower() in {'1', 'true', 'yes', 'x'}, 'created': _aqp_datetime.now().isoformat(timespec='seconds')})
                if len(new) > 5000:
                    raise ValueError('too many records')
        aqp__save('tasks', aqp__load('tasks', []) + new)
        print('Imported', len(new), 'tasks')
    except (OSError, UnicodeError, _aqp_csv.Error, ValueError) as exc:
        print('Import failed:', exc)

def aqp_display_inventory():
    """Discover attached display metadata; does not pretend a text UI can move windows."""
    system = _aqp_platform.system()
    monitors = []
    method = ''
    try:
        if system == 'Windows':
            import ctypes
            from ctypes import wintypes

            class RECT(ctypes.Structure):
                _fields_ = [('left', wintypes.LONG), ('top', wintypes.LONG), ('right', wintypes.LONG), ('bottom', wintypes.LONG)]

            class MON(ctypes.Structure):
                _fields_ = [('cbSize', wintypes.DWORD), ('rcMonitor', RECT), ('rcWork', RECT), ('dwFlags', wintypes.DWORD), ('szDevice', wintypes.WCHAR * 32)]
            cb = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(RECT), wintypes.LPARAM)

            def visit(h, dc, r, l):
                m = MON()
                m.cbSize = ctypes.sizeof(m)
                if ctypes.windll.user32.GetMonitorInfoW(h, ctypes.byref(m)):
                    q = m.rcWork
                    monitors.append({'name': m.szDevice, 'x': q.left, 'y': q.top, 'width': q.right - q.left, 'height': q.bottom - q.top, 'primary': bool(m.dwFlags & 1)})
                return True
            ctypes.windll.user32.EnumDisplayMonitors(0, 0, cb(visit), 0)
            method = 'Windows EnumDisplayMonitors'
        elif system == 'Darwin':
            import subprocess
            raw = subprocess.check_output(['system_profiler', 'SPDisplaysDataType', '-json'], text=True, timeout=8)
            data = _aqp_json.loads(raw)
            for i, g in enumerate(data.get('SPDisplaysDataType', [])):
                for d in g.get('spdisplays_ndrvs', []):
                    monitors.append({'name': d.get('_name', 'Display'), 'resolution': d.get('_spdisplays_resolution', 'unknown'), 'primary': i == 0})
            method = 'system_profiler (resolution metadata; no window placement)'
        else:
            import subprocess
            for cmd in (['xrandr', '--query'], ['xrandr', '--listmonitors'], ['wlr-randr']):
                try:
                    text = subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL, timeout=3)
                    method = cmd[0]
                    import re
                    for line in text.splitlines()[1:]:
                        query_match = re.match('^(\\S+) connected(?: primary)?\\s+(\\d+)x(\\d+)([+-]\\d+)([+-]\\d+)', line.strip())
                        if query_match:
                            monitors.append({'name': query_match.group(1), 'x': int(query_match.group(4)), 'y': int(query_match.group(5)), 'width': int(query_match.group(2)), 'height': int(query_match.group(3)), 'primary': ' primary ' in line})
                            continue
                        match = re.search('([*+]?)([0-9]+)\\s+([0-9]+)x([0-9]+)([+-][0-9]+)([+-][0-9]+)\\s+(\\S+)', line)
                        if match:
                            monitors.append({'name': match.group(7), 'x': int(match.group(5)), 'y': int(match.group(6)), 'width': int(match.group(3)), 'height': int(match.group(4)), 'primary': '*' in match.group(1)})
                        elif line.strip():
                            monitors.append({'name': line.strip(), 'primary': '*' in line})
                    if monitors:
                        break
                except (OSError, subprocess.SubprocessError):
                    continue
            if not monitors:
                method = 'No supported compositor/display query found'
    except Exception as exc:
        method = f'Discovery error: {exc}'
    return {'system': system, 'method': method, 'monitors': monitors, 'window_placement': 'Not supported by the terminal interface'}

def aqp_place_tk_window(window, display=None, margin=40):
    """Place a Tk window on an enumerated display when geometry is available."""
    monitors = aqp_display_inventory()['monitors']
    if not monitors:
        return False
    wanted = display if display is not None else aqp__load('settings', {}).get('preferred_display', 'primary')
    chosen = None
    if isinstance(wanted, int) and 0 <= wanted < len(monitors):
        chosen = monitors[wanted]
    elif isinstance(wanted, str) and wanted not in ('', 'primary'):
        try:
            idx = int(wanted) - 1
            if 0 <= idx < len(monitors):
                chosen = monitors[idx]
        except ValueError:
            pass
        if chosen is None:
            chosen = next((m for m in monitors if wanted.casefold() in str(m.get('name', '')).casefold()), None)
    if chosen is None:
        chosen = next((m for m in monitors if m.get('primary')), monitors[0])
    if not all((k in chosen for k in ('x', 'y', 'width', 'height'))):
        return False
    try:
        window.update_idletasks()
        width = max(480, min(window.winfo_reqwidth(), max(480, chosen['width'] - 2 * margin)))
        height = max(320, min(window.winfo_reqheight(), max(320, chosen['height'] - 2 * margin)))
        window.geometry(f"{width}x{height}{chosen['x'] + margin:+d}{chosen['y'] + margin:+d}")
        return True
    except Exception:
        return False

def aqp_gui_notes_app():
    """Open a polished, theme-aware desktop notes window with a toolbar and status."""
    try:
        import tkinter as tk
        from tkinter import ttk
    except ImportError as exc:
        notify(f'Desktop notes are unavailable: {exc}','warning')
        return
    settings=aqp__load('settings',{})
    dark=settings.get('notes_theme')=='dark'
    colors={'bg':'#111827' if dark else '#f3f6fb',
            'panel':'#1f2937' if dark else '#ffffff',
            'fg':'#f8fafc' if dark else '#182230',
            'muted':'#9ca3af' if dark else '#64748b',
            'accent':'#f97316' if dark else '#ea580c',
            'select':'#374151' if dark else '#ffedd5'}
    root=tk.Tk()
    root.title('AirQuantinum · Notes')
    root.geometry('940x640')
    root.minsize(720,480)
    root.configure(background=colors['bg'])
    try:
        root.tk.call('tk','scaling',1.05)
        root.option_add('*Font',('Segoe UI',10))
    except Exception: pass
    style=ttk.Style(root)
    try: style.theme_use('clam')
    except tk.TclError: pass
    style.configure('AQ.TFrame',background=colors['bg'])
    style.configure('AQ.Panel.TFrame',background=colors['panel'])
    style.configure('AQ.TLabel',background=colors['bg'],foreground=colors['fg'])
    style.configure('AQ.Sub.TLabel',background=colors['bg'],foreground=colors['muted'])
    style.configure('AQ.Title.TLabel',background=colors['bg'],foreground=colors['fg'],font=('Segoe UI',18,'bold'))
    style.configure('AQ.TButton',padding=(12,8),font=('Segoe UI',10,'bold'))
    style.map('AQ.TButton',foreground=[('active',colors['accent'])])
    style.configure('AQ.Treeview',rowheight=30,background=colors['panel'],fieldbackground=colors['panel'],foreground=colors['fg'],borderwidth=0)
    style.configure('AQ.Treeview.Heading',font=('Segoe UI',9,'bold'),padding=8)
    style.map('AQ.Treeview',background=[('selected',colors['select'])],foreground=[('selected',colors['fg'])])
    notes=aqp__load('notes',[])
    if not isinstance(notes,list): notes=[]
    top=ttk.Frame(root,style='AQ.TFrame',padding=(20,16,20,10)); top.pack(fill='x')
    ttk.Label(top,text='📝 Notes',style='AQ.Title.TLabel').pack(side='left')
    ttk.Label(top,text='Your ideas, in one quiet workspace',style='AQ.Sub.TLabel').pack(side='left',padx=(14,0),pady=(7,0))
    toolbar=ttk.Frame(root,style='AQ.TFrame',padding=(20,4,20,12)); toolbar.pack(fill='x')
    body=ttk.Frame(root,style='AQ.TFrame',padding=(20,0,20,12)); body.pack(fill='both',expand=True)
    body.columnconfigure(0,weight=1); body.columnconfigure(1,weight=3); body.rowconfigure(0,weight=1)
    left=ttk.Frame(body,style='AQ.Panel.TFrame',padding=10); left.grid(row=0,column=0,sticky='nsew',padx=(0,10))
    right=ttk.Frame(body,style='AQ.Panel.TFrame',padding=12); right.grid(row=0,column=1,sticky='nsew')
    ttk.Label(left,text='LIBRARY',style='AQ.Sub.TLabel').pack(anchor='w',pady=(2,8))
    listing=ttk.Treeview(left,columns=('updated',),show='tree',selectmode='browse')
    listing.pack(fill='both',expand=True)
    ttk.Label(right,text='NOTE EDITOR',style='AQ.Sub.TLabel').pack(anchor='w',pady=(0,8))
    title=tk.Entry(right,relief='flat',font=('Segoe UI',16,'bold'),bg=colors['panel'],fg=colors['fg'],insertbackground=colors['fg'])
    title.pack(fill='x',pady=(0,10),ipady=7)
    text=tk.Text(right,wrap='word',undo=True,relief='flat',padx=14,pady=12,spacing1=3,spacing3=4,
                 font=('Segoe UI',int(settings.get('notes_font_size',12))),background=colors['panel'],
                 foreground=colors['fg'],insertbackground=colors['fg'],selectbackground=colors['select'])
    text.pack(fill='both',expand=True)
    status=ttk.Label(root,text='Ready · local notes are saved on this device',style='AQ.Sub.TLabel',padding=(20,8))
    status.pack(fill='x')
    selected={'id':None}
    def refresh(select_id=None):
        listing.delete(*listing.get_children())
        for note in notes:
            note.setdefault('id',_aqp_uuid.uuid4().hex)
            title_text=note.get('title') or 'Untitled'
            listing.insert('', 'end',iid=note['id'],text='  '+title_text[:42])
        if select_id and listing.exists(select_id):
            listing.selection_set(select_id); listing.focus(select_id)
    def load_selected(_event=None):
        selection=listing.selection()
        if not selection: return
        note=next((item for item in notes if item.get('id')==selection[0]),None)
        if not note: return
        selected['id']=note['id']
        title.delete(0,'end'); title.insert(0,note.get('title',''))
        text.delete('1.0','end'); text.insert('1.0',note.get('body',''))
        status.configure(text='Opened · '+(note.get('updated','') or 'not yet saved'))
    def new_note():
        note={'id':_aqp_uuid.uuid4().hex,'title':'Untitled','body':'','updated':''}
        notes.insert(0,note); refresh(note['id']); load_selected()
        title.focus_set(); status.configure(text='New note · changes stay local until saved')
    def save_note():
        note=next((item for item in notes if item.get('id')==selected['id']),None)
        if note is None:
            new_note(); note=next(item for item in notes if item.get('id')==selected['id'])
        body_text=text.get('1.0','end-1c')[:20000]
        note['body']=body_text
        note['title']=(title.get().strip() or next((line.strip() for line in body_text.splitlines() if line.strip()),'Untitled'))[:120]
        note['updated']=_aqp_datetime.now().isoformat(timespec='minutes')
        aqp__save('notes',notes); refresh(note['id']); status.configure(text='✓ Saved locally · '+note['updated'])
    def delete_note():
        note=next((item for item in notes if item.get('id')==selected['id']),None)
        if note is None: return
        from tkinter import messagebox
        if not messagebox.askyesno('Delete note','Delete “'+(note.get('title') or 'Untitled')+'”?',parent=root): return
        notes.remove(note); aqp__save('notes',notes); selected['id']=None
        title.delete(0,'end'); text.delete('1.0','end'); refresh()
        status.configure(text='Note deleted')
    ttk.Button(toolbar,text='＋ New',style='AQ.TButton',command=new_note).pack(side='left',padx=(0,8))
    ttk.Button(toolbar,text='💾 Save',style='AQ.TButton',command=save_note).pack(side='left',padx=8)
    ttk.Button(toolbar,text='🗑 Delete',style='AQ.TButton',command=delete_note).pack(side='left',padx=8)
    listing.bind('<<TreeviewSelect>>',load_selected)
    refresh()
    if notes: listing.selection_set(notes[0]['id']); load_selected()
    aqp_place_tk_window(root)
    root.mainloop()

def aqp_calculator_app():
    """Evaluate arithmetic expressions without eval/exec or attribute access."""
    import ast, operator
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow, ast.UAdd: operator.pos, ast.USub: operator.neg}

    def calc(node, depth=0):
        if depth > 20:
            raise ValueError('Expression is too complex')
        if isinstance(node, ast.Expression):
            return calc(node.body, depth + 1)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and (not isinstance(node.value, bool)):
            return node.value
        if isinstance(node, ast.UnaryOp) and type(node.op) in ops:
            return ops[type(node.op)](calc(node.operand, depth + 1))
        if isinstance(node, ast.BinOp) and type(node.op) in ops:
            a, b = (calc(node.left, depth + 1), calc(node.right, depth + 1))
            if isinstance(node.op, ast.Pow) and abs(b) > 100:
                raise ValueError('Exponent limit exceeded')
            result = ops[type(node.op)](a, b)
            if abs(result) > 1e+100:
                raise ValueError('Result limit exceeded')
            return result
        raise ValueError('Only numeric arithmetic is allowed')
    while True:
        expr = aqp__ask('Arithmetic (blank to exit): ')
        if not expr:
            return
        try:
            if len(expr) > 256:
                raise ValueError('Expression is too long')
            print('=', calc(ast.parse(expr, mode='eval')))
        except (SyntaxError, ValueError, TypeError, ZeroDivisionError, OverflowError) as exc:
            print('Invalid expression:', exc)

def aqp_daily_journal_app():
    journal_path = aqp__path('journal')
    try:
        if journal_path.exists() and journal_path.stat().st_size > _AQP_MAX_BYTES:
            raise ValueError('journal exceeds size limit')
        data = _aqp_json.loads(journal_path.read_text(encoding='utf8')) if journal_path.exists() else {}
        if not isinstance(data, dict):
            data = {}
    except (OSError, ValueError, _aqp_json.JSONDecodeError):
        data = {}
    today = _aqp_datetime.now().strftime('%Y-%m-%d') if aqp__load('settings', {}).get('date_format', 'iso') == 'iso' else _aqp_datetime.now().strftime('%x')
    print('Journal date:', today)
    old = data.get(today, '')
    if old:
        print('\nCurrent entry:\n' + old)
    text = aqp__ask('New/replacement entry (blank cancels): ')
    if not text:
        return
    data[today] = text[:20000]
    raw = _aqp_json.dumps(data, ensure_ascii=False, indent=2).encode('utf8')
    if len(raw) > _AQP_MAX_BYTES:
        print('Journal exceeds 2 MiB; not saved')
        return
    aqp__save('journal', data)
    print('Saved:', journal_path)

def aqp_focus_timer_app():
    import time
    try:
        minutes = int(aqp__ask('Focus timer minutes (1–180): '))
    except ValueError:
        print('Enter a whole number')
        return
    if not 1 <= minutes <= 180:
        print('Allowed range: 1–180 minutes')
        return
    seconds = minutes * 60
    end = time.monotonic() + seconds
    print('Timer running; Ctrl+C cancels.')
    try:
        while True:
            left = max(0, int(end - time.monotonic()))
            print(f'\r{left // 60:02d}:{left % 60:02d}', end='', flush=True)
            if left == 0:
                break
            time.sleep(min(1, left))
        print('\nFocus session complete.')
    except KeyboardInterrupt:
        print('\nTimer cancelled.')

def aqp_build_apps_studio():
    """Create/run declarative local apps; no generated code or arbitrary execution."""
    apps_path = _AQP_ROOT / 'built_apps.airq'
    if apps_path.is_symlink():
        raise ValueError('built apps path must not be a symlink')

    def load_apps():
        try:
            if apps_path.stat().st_size > _AQP_MAX_BYTES:
                raise ValueError('built_apps exceeds 2 MiB')
            x = _aqp_json.loads(apps_path.read_text(encoding='utf8'))
            return x if isinstance(x, list) else []
        except FileNotFoundError:
            return []
        except (OSError, ValueError, _aqp_json.JSONDecodeError) as e:
            print('Cannot load apps:', e)
            return []
    while True:
        apps = load_apps()
        print('\nBuildApps (safe declarative): 1 create checklist app  2 run  3 delete  0 back')
        c = aqp__ask('> ')
        if c == '0':
            return
        if c == '1':
            name = aqp__ask('App name: ')[:80]
            if not name:
                continue
            raw = aqp__ask('Checklist items, separated by |: ')
            items = [x.strip()[:160] for x in raw.split('|') if x.strip()][:100]
            if not items:
                print('Add at least one item')
                continue
            apps.append({'id': _aqp_uuid.uuid4().hex, 'name': name, 'kind': 'checklist', 'items': items})
            aqp__save_apps_atomic(apps_path, apps)
            print('Created local checklist app.')
        elif c == '2':
            if not apps:
                print('No built apps yet.')
                continue
            for i, a in enumerate(apps, 1):
                print(f"{i}. {a.get('name', '(unnamed)')}")
            try:
                idx = int(aqp__ask('Run number: ')) - 1
                a = apps[idx]
            except (ValueError, IndexError):
                print('Invalid selection')
                continue
            if a.get('kind') == 'checklist':
                items = a.get('items', [])
                selected = set(a.get('completed', []))
                for i, item in enumerate(items, 1):
                    print(f"{i}. [{('x' if i in selected else ' ')}] {item}")
                done = aqp__ask('Set completed item numbers (comma-separated), C to clear, blank to keep: ')
                if done.upper() == 'C':
                    selected = set()
                elif done:
                    try:
                        selected = {int(x.strip()) for x in done.split(',') if 1 <= int(x.strip()) <= len(items)}
                    except ValueError:
                        print('Invalid number list; previous progress kept')
                a['completed'] = sorted(selected)
                aqp__save_apps_atomic(apps_path, apps)
                for i, item in enumerate(items, 1):
                    print(f"{i}. [{('x' if i in selected else ' ')}] {item}")
        elif c == '3':
            for i, a in enumerate(apps, 1):
                print(f"{i}. {a.get('name', '(unnamed)')}")
            try:
                i = int(aqp__ask('Delete number: ')) - 1
            except ValueError:
                print('Invalid selection')
                continue
            if 0 <= i < len(apps) and aqp__ask('Type DELETE to confirm: ') == 'DELETE':
                apps.pop(i)
                aqp__save_apps_atomic(apps_path, apps)

def aqp__save_apps_atomic(path, value):
    _AQP_ROOT.mkdir(parents=True, exist_ok=True)
    if path.is_symlink():
        raise ValueError('built apps path must not be a symlink')
    raw = _aqp_json.dumps(value, ensure_ascii=False, indent=2).encode('utf8')
    if len(raw) > _AQP_MAX_BYTES:
        raise ValueError('built apps exceed 2 MiB')
    fd, tmp = _aqp_tempfile.mkstemp(prefix='.aq-apps-', dir=str(path.parent))
    try:
        with _aqp_os.fdopen(fd, 'wb') as f:
            f.write(raw)
            f.flush()
            _aqp_os.fsync(f.fileno())
        _aqp_os.replace(tmp, path)
    finally:
        if _aqp_os.path.exists(tmp):
            _aqp_os.unlink(tmp)
_AQP__OLD_SAVE = aqp__save

def aqp__save(name, value):
    target = aqp__path(name)
    settings = aqp__load('settings', {}) if name != 'settings' else value
    if target.is_symlink():
        raise ValueError(f'{target.name} must not be a symlink')
    if isinstance(settings, dict) and settings.get('backup_before_write', True) and target.exists():
        if target.is_symlink() or target.stat().st_size > _AQP_MAX_BYTES:
            raise ValueError('existing file is unsafe or exceeds backup size limit')
        backup = target.with_suffix(target.suffix + '.bak')
        if backup.is_symlink():
            raise ValueError('backup path must not be a symlink')
        tmp = backup.with_suffix(backup.suffix + '.tmp')
        try:
            tmp.write_bytes(target.read_bytes())
            _aqp_os.replace(tmp, backup)
        finally:
            if tmp.exists():
                tmp.unlink()
    return _AQP__OLD_SAVE(name, value)

def aqp_settings_app():
    defaults = {'task_sort': 'created', 'preferred_display': 'primary', 'backup_before_write': True, 'confirm_delete': True, 'notes_theme': 'light', 'notes_font_size': 12, 'date_format': 'iso'}
    saved = aqp__load('settings', {})
    s = {**defaults, **(saved if isinstance(saved, dict) else {})}
    while True:
        header('PRODUCTIVITY & DISPLAYS','Changes are saved immediately')
        mini_header('TASKS & DISPLAYS')
        _aq_settings_option(1,'Task sorting',s['task_sort'])
        _aq_settings_option(2,'Preferred display',s['preferred_display'])
        mini_header('NOTES & SAFETY')
        _aq_settings_option(3,'Backup before overwriting',str(s['backup_before_write']))
        _aq_settings_option(4,'Confirm deletions',str(s['confirm_delete']))
        _aq_settings_option(5,'Notes appearance',s['notes_theme'])
        _aq_settings_option(6,'Notes font size',str(s['notes_font_size']))
        _aq_settings_option(7,'Journal date format',s['date_format'])
        mini_header('TOOLS')
        _aq_settings_option(8,'Display inventory','show detected monitor details')
        _aq_settings_option(9,'Restore defaults','reset productivity preferences')
        print()
        _aq_settings_option(0,'Back','return to Settings')
        c = aqp__ask('Select an option: ')
        if c == '0': return
        if c == '1':
            v = aqp__ask('Sort tasks by created or due: ').lower()
            if v in {'created', 'due'}: s['task_sort'] = v; aqp__save('settings', s)
            else: _aq_settings_print('Choose created or due')
        elif c == '2':
            inv = aqp_display_inventory()
            header('DISPLAY INVENTORY','Choose a display')
            for i, m in enumerate(inv['monitors'], 1): _aq_settings_option(i,str(m))
            val = aqp__ask('Display number, display name, or primary: ')[:100]
            if val: s['preferred_display'] = val; aqp__save('settings', s)
            _aq_settings_print('Used when opening GUI Notes; terminal position is not controlled.')
        elif c == '3': s['backup_before_write'] = not bool(s['backup_before_write']); aqp__save('settings', s)
        elif c == '4': s['confirm_delete'] = not bool(s['confirm_delete']); aqp__save('settings', s)
        elif c == '5': s['notes_theme'] = 'dark' if s['notes_theme'] == 'light' else 'light'; aqp__save('settings', s)
        elif c == '6':
            try: v = int(aqp__ask('GUI font size (10–24): '))
            except ValueError: _aq_settings_print('Enter a whole number'); continue
            if 10 <= v <= 24: s['notes_font_size'] = v; aqp__save('settings', s)
            else: _aq_settings_print('Allowed range: 10–24')
        elif c == '7': s['date_format'] = 'local' if s['date_format'] == 'iso' else 'iso'; aqp__save('settings', s)
        elif c == '8':
            d = aqp_display_inventory(); _aq_settings_print(d['system'], '—', d['method'])
            for i, m in enumerate(d['monitors'], 1): _aq_settings_option(i,str(m))
            if not d['monitors']: _aq_settings_print('No monitor metadata available.')
            input('Press Enter to return...')
        elif c == '9': s = defaults.copy(); aqp__save('settings', s)
        else: _aq_settings_print('Choose a number shown in the menu.')

def aqp_app_menu():
    """Productivity suite launcher with clear groups and readable menu rows."""
    actions={
        '1':aqp_notes_app,'2':aqp_tasks_app,'3':aqp_export_tasks_csv,
        '4':aqp_import_tasks_csv,'6':aqp_settings_app,'7':aqp_calculator_app,
        '8':aqp_daily_journal_app,'9':aqp_focus_timer_app,
        '10':aqp_build_apps_studio,'11':aqp_gui_notes_app,
    }
    while True:
        header('🧠 PRODUCTIVITY SUITE','A calmer space for notes, tasks and focus')
        mini_header('WORKSPACE')
        _aq_settings_option(1,'Notes','create, edit and organize your notes')
        _aq_settings_option(2,'Tasks','track work and mark items complete')
        _aq_settings_option(8,'Daily journal','capture a daily entry')
        mini_header('TOOLS & DATA')
        _aq_settings_option(7,'Calculator','safe arithmetic expressions')
        _aq_settings_option(3,'Export tasks','save a CSV copy')
        _aq_settings_option(4,'Import tasks','load tasks from CSV')
        mini_header('PREFERENCES & WINDOWS')
        _aq_settings_option(6,'Suite settings','sorting, theme and confirmations')
        _aq_settings_option(9,'Focus timer','start a focus session')
        _aq_settings_option(10,'BuildApps studio','create a local utility')
        _aq_settings_option(11,'Notes window','open the desktop notes editor')
        _aq_settings_option(5,'Display inventory','inspect connected displays')
        print()
        _aq_settings_option(0,'Back','return to Applications')
        c=input(f"\n{YELLOW}❯{RESET} ").strip()
        if c=='0': return
        if c=='5':
            d=aqp_display_inventory()
            header('🖥️ DISPLAY INVENTORY',d.get('system',''))
            _aq_settings_print(d.get('method',''))
            if d.get('monitors'):
                for i,m in enumerate(d['monitors'],1):
                    _aq_settings_print(f"🖥️ Display {i}: {m.get('name','Monitor')} · {m.get('width','?')}×{m.get('height','?')} · {'Primary' if m.get('primary') else 'Extended'}")
            else: _aq_settings_print('No monitor records were found.')
            _aq_settings_print('Desktop window placement is available in GUI Notes when supported.')
            input('\nPress Enter to return...')
        elif c in actions: actions[c]()
        else: notify('Choose a number shown in the menu.','warning')

# Retain the old applications, but route user-facing entry points to local-first tools.
_legacy_apps_menu=apps_menu
_legacy_settings_menu=settings_menu
_legacy_build_apps_creator=build_apps_creator
_legacy_terminal_app=terminal_app

def app_library_hub():
    """Full app library with all legacy destinations retained and grouped for quick scanning."""
    groups=[
        ('📝 PRODUCTIVITY',[(1,'Notepad','personal notes',notepad_app),(2,'Calculator','quick calculations',calculator_app),(3,'Calendar','dates and reminders',calendar_app),(4,'File Explorer','browse local files',file_explorer_pro_app),(5,'NoteSync','synchronize notes locally',note_sync_app),(6,'Contacts','manage contacts',contacts_manager_app),(7,'Task Manager','view AirQuantinum tasks',task_manager)]),
        ('🖼️ MEDIA',[(8,'Gallery','browse image files',gallery_app),(9,'Image Viewer','open and inspect images',image_viewer_app),(10,'Audio Player','play local audio',audio_player_app),(11,'PDF Reader','read local documents',pdf_reader_app)]),
        ('📡 INFORMATION',[(12,'System Monitor','live system overview',system_monitor_app),(13,'Weather','local weather view',weather_pro_app),(14,'News Reader','browse news sources',news_reader_app),(15,'Network Scanner','inspect reachable local devices',network_scanner_app)]),
        ('🔐 PRIVACY & BACKUPS',[(16,'Password Manager','manage saved credentials',password_manager_app),(17,'Backup Tool','create or restore backups',backup_tool_app),(18,'Disk Analyzer','understand storage use',disk_analyzer_app)]),
        ('⚡ QUICK UTILITIES',[(19,'Clock','current time',time_app),(20,'Stopwatch','measure elapsed time',stopwatch_app),(21,'Timer','countdown timer',timer_app),(22,'Unit Converter','convert common units',unit_converter_app),(23,'Duplicate Finder','find duplicate files',duplicate_finder_app),(24,'Terminal+','advanced command line',terminal_plus_app),(25,'Network Diagnostics','troubleshoot connectivity',network_diagnostics_app)]),
    ]
    routes={str(n):fn for _,items in groups for n,_,_,fn in items}
    while True:
        header('📚 APP LIBRARY','Browse the tools included with AirQuantinum')
        for title,items in groups:
            mini_header(title)
            for number,label,detail,_ in items: _aq_settings_option(number,label,detail)
        print()
        _aq_settings_option(0,'Back','return to Applications')
        choice=input(f"\n{YELLOW}❯{RESET} ").strip()
        if choice=='0': return
        action=routes.get(choice)
        if action: action()
        else: notify('Choose an app shown in the library.','warning')

def apps_menu():
    """Polished application hub with clear categories and sensible shortcuts."""
    if not logged_in:
        notify(t('login_required'),'warning'); return
    groups=[
        ('📌 EVERYDAY',[(1,'App library','notes, files, media and everyday apps'),
                       (2,'Productivity suite','notes, tasks, journal and focus tools')]),
        ('🛠️ EXPLORE',[(3,'System tools','maintenance, security and diagnostics'),
                       (4,'Games','puzzles, arcade and party games'),
                       (5,'Animator','create and share text animations'),
                       (6,'Package catalog','browse local AirQuantinum packages')]),
        ('🌐 COMMUNITY',[(7,'🔥 Flare','local-first rooms, posts and news'),
                        (8,'Terminal & system console','BIOS, loader, Recovery and shell')]),
    ]
    actions={'1':app_library_hub,'2':aqp_app_menu,'3':system_tools_menu,
             '4':games_menu,'5':animator_app,'6':aq_air_catalog,
             '7':flare_app,'8':terminal_app}
    while True:
        header('✨ APPLICATIONS','Choose what you want to do')
        for title,items in groups:
            mini_header(title)
            for number,label,detail in items: _aq_settings_option(number,label,detail)
        print()
        _aq_settings_option(0,'Back','return to the main menu')
        choice=input(f"\n{YELLOW}❯{RESET} ").strip()
        if choice=='0': return
        action=actions.get(choice)
        if action: action()
        else: notify('Choose an app group shown in the menu.','warning')



def _aq_settings_print(*args, **kwargs):
    """Render settings text as compact, theme-aware rows instead of dense inline lists."""
    import re as _re
    text=' '.join(str(x) for x in args)
    end=kwargs.get('end','\n')
    colors=get_theme_colors()
    number_re=_re.compile(r'^\s*(\d{1,2})\s*[-.)]\s*(.*?)\s*$')
    ansi_re=_re.compile(r'\x1b\[[0-9;]*m')
    for raw in text.splitlines():
        line=raw.strip()
        if not line: continue
        clean=ansi_re.sub('',line).strip()
        match=number_re.match(clean)
        if match:
            number,label=match.groups()
            if number=='0' and ('back' in label.casefold() or 'return' in label.casefold()):
                print(f"{colors['primary']}  {'─'*34}{RESET}")
                print(f" {colors['secondary']} 0{RESET}  {colors['accent']}›{RESET} {label}")
            else:
                value_color=GREEN if re.search(r'\bON\b|ENABLED|ACTIVE',label,re.I) else (DIM if re.search(r'\bOFF\b|DISABLED|INACTIVE',label,re.I) else RESET)
                print(f" {colors['secondary']}{int(number):>2}{RESET}  {colors['accent']}›{RESET} {value_color}{label}{RESET}")
            continue
        # Section captions traditionally end in ':' or are plain named labels.
        if clean.endswith(':') and len(clean)<64:
            mini_header(clean.rstrip(':'))
            continue
        print(line)
    if end!='\n': print('',end=end)


def _aq_settings_option(number,label,detail=''):
    colors=get_theme_colors()
    suffix=f"  {DIM}— {detail}{RESET}" if detail else ''
    print(f" {colors['secondary']}{number:>2}{RESET}  {colors['accent']}›{RESET} {label}{suffix}")

def settings_menu():
    """Settings navigation; firmware and recovery tools are terminal commands."""
    while True:
        header('⚙️ SETTINGS','Personalize AirQuantinum')
        mini_header('PERSONALIZATION & NETWORK')
        _aq_settings_option(1,'Full settings','profile, appearance, notifications and privacy')
        _aq_settings_option(2,'Data settings','history and sync controls')
        _aq_settings_option(3,'Local network','LAN overview, peers and invitations')
        mini_header('PRODUCTIVITY')
        _aq_settings_option(4,'Productivity & displays','tasks, notes and display preferences')
        mini_header('TERMINAL COMMANDS')
        _aq_settings_print('Open Terminal and run aq-bios, aq-loader or aq-recovery.')
        print()
        _aq_settings_option(0,'Back','return to the previous menu')
        choice=safe_input(f"\n{YELLOW}❯{RESET} ",int)
        if choice in (None,0): return
        if choice==1: _legacy_settings_menu()
        elif choice==2: aq_data_settings()
        elif choice==3: aq_network_menu()
        elif choice==4: aqp_settings_app()
        else:
            notify('Choose a number shown in the menu.','warning')
            input('Press Enter to continue...')


def build_apps_creator():
    aqp_build_apps_studio()

def terminal_app():
    """Terminal hub with command names shown beside each destination."""
    if not logged_in:
        notify(t('login_required'),'warning'); return
    while True:
        header('⌨️ AIRQUANTINUM TERMINAL','Local shell and system workspaces')
        mini_header('SYSTEM WORKSPACES')
        _aq_settings_option(1,'BIOS configuration','aq-bios')
        _aq_settings_option(2,'Startup loader','aq-loader')
        _aq_settings_option(3,'Recovery workspace','aq-recovery')
        mini_header('LOCAL & COMMUNITY')
        _aq_settings_option(4,'Local networks','aq-net')
        _aq_settings_option(5,'🔥 Flare','aq-flare')
        _aq_settings_option(6,'Package catalog','aq-packages')
        mini_header('COMMAND LINE')
        _aq_settings_option(7,'Interactive shell','open the classic command prompt')
        print()
        _aq_settings_option(0,'Back','return to Applications')
        choice=input(f"\n{YELLOW}❯{RESET} ").strip()
        routes={'1':bios_boot_screen,'2':aq_loader,'3':aq_recovery,
                '4':aq_network_menu,'5':flare_app,'6':aq_packages_menu}
        if choice=='0': return
        if choice in routes: routes[choice]()
        elif choice=='7': _legacy_terminal_app()
        else: notify('Choose a destination shown in the menu.','warning')

def _aq_boot():
    bios=_aq_read(_aq_path("modules","bios"),{}) or {}
    if bios.get("debug","false").lower()=="true": globals()["debug_mode"]=True
    if bios.get("animations","true").lower()=="false": globals()["animations_enabled"]=False
    _aq_start_listener()



# ============================================================================
# AirQuantinum System Suite Plus — read-only diagnostics and focused utilities
# All new inspection tools avoid modifying host OS configuration. Destructive
# legacy actions stay explicit and are not silently invoked by these tools.
# ============================================================================

def _aqp_system_bytes(path):
    try:
        total=0; files=0; dirs=0
        for root, dnames, fnames in os.walk(path, followlinks=False):
            dnames[:]=[d for d in dnames if not os.path.islink(os.path.join(root,d))]
            dirs+=len(dnames)
            for name in fnames:
                fp=os.path.join(root,name)
                try:
                    if not os.path.islink(fp): total+=os.path.getsize(fp); files+=1
                except OSError: pass
        return {"bytes":total,"files":files,"directories":dirs}
    except (OSError,TypeError) as exc:
        return {"bytes":0,"files":0,"directories":0,"error":str(exc)}


def _aqp_memory_info():
    """Return memory metadata without requiring psutil or an external command."""
    try:
        if os.path.exists('/proc/meminfo'):
            values={}
            with open('/proc/meminfo',encoding='ascii',errors='replace') as f:
                for line in f:
                    parts=line.split()
                    if len(parts)>=2 and parts[0].rstrip(':') in {'MemTotal','MemAvailable','MemFree','SwapTotal','SwapFree'}:
                        values[parts[0].rstrip(':')]=int(parts[1])*1024
            return values
        if platform.system()=='Windows':
            import ctypes
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_=[('dwLength',ctypes.c_ulong),('dwMemoryLoad',ctypes.c_ulong),('ullTotalPhys',ctypes.c_ulonglong),('ullAvailPhys',ctypes.c_ulonglong),('ullTotalPageFile',ctypes.c_ulonglong),('ullAvailPageFile',ctypes.c_ulonglong),('ullTotalVirtual',ctypes.c_ulonglong),('ullAvailVirtual',ctypes.c_ulonglong),('ullAvailExtendedVirtual',ctypes.c_ulonglong)]
            m=MEMORYSTATUSEX(); m.dwLength=ctypes.sizeof(m)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
                return {'MemTotal':m.ullTotalPhys,'MemAvailable':m.ullAvailPhys,'LoadPercent':m.dwMemoryLoad}
    except (OSError,ValueError,AttributeError): pass
    return {}


def _aqp_health_snapshot():
    import socket
    uname=platform.uname()
    try: load=list(os.getloadavg())
    except (AttributeError,OSError): load=[]
    try:
        with open('/proc/uptime',encoding='ascii') as f: uptime=float(f.read().split()[0])
    except (OSError,ValueError,IndexError): uptime=None
    roots=[]
    for label,path in [('AirQuantinum',AIRQ_ROOT),('Home',os.path.expanduser('~'))]:
        try:
            u=shutil.disk_usage(path)
            roots.append({'name':label,'path':path,'total':u.total,'used':u.used,'free':u.free,'percent':round(100*u.used/max(1,u.total),1)})
        except OSError as exc: roots.append({'name':label,'path':path,'error':str(exc)})
    aqtree=_aqp_system_bytes(AIRQ_ROOT)
    return {'generated':datetime.now().astimezone().isoformat(timespec='seconds'),
            'host':socket.gethostname(),'os':platform.system(),'release':platform.release(),
            'version':platform.version(),'machine':platform.machine(),'architecture':platform.architecture()[0],
            'python':platform.python_version(),'processor':platform.processor() or 'unknown',
            'cpu_count':os.cpu_count(),'load_average':load,'uptime_seconds':uptime,
            'memory':_aqp_memory_info(),'disks':roots,'airquantinum_storage':aqtree,
            'user':str(current_user or 'guest'),'logged_in':bool(logged_in)}


def _aqp_print_health(report):
    print(f"\n{BOLD}AirQuantinum Health Center{RESET} — {report['generated']}")
    print(f"Host: {report['host']} | {report['os']} {report['release']} | {report['machine']} | Python {report['python']}")
    print(f"CPU cores: {report['cpu_count']} | Load: {report['load_average'] or 'not available'} | Uptime: {report['uptime_seconds'] if report['uptime_seconds'] is not None else 'not available'} s")
    mem=report['memory']; total=mem.get('MemTotal'); avail=mem.get('MemAvailable')
    if total: print(f"Memory: {format_size(total-avail if avail is not None else 0)} used / {format_size(total)} total")
    elif mem.get('LoadPercent') is not None: print(f"Memory load: {mem['LoadPercent']}%")
    else: print('Memory: metadata unavailable (no optional dependency required)')
    for d in report['disks']:
        if 'total' in d: print(f"Disk {d['name']}: {format_size(d['used'])}/{format_size(d['total'])} used ({d['percent']}%), free {format_size(d['free'])}")
        else: print(f"Disk {d['name']}: {d.get('error','unavailable')}")
    tree=report['airquantinum_storage']; print(f"AirQuantinum files: {tree['files']} | folders: {tree['directories']} | size: {format_size(tree['bytes'])}")


def system_health_center_app():
    """Cross-platform local system overview; inspection only, export is opt-in."""
    while True:
        try: report=_aqp_health_snapshot()
        except Exception as exc:
            print('Health snapshot failed:',exc); return
        _aqp_print_health(report)
        print('\nR refresh | E export JSON report | L recent AirQuantinum events | 0 back')
        c=(input('> ').strip().lower() or 'r')
        if c=='0': return
        if c=='r': continue
        if c=='l':
            for row in list(system_logs)[-30:]: print(f"{row.get('time','')} [{row.get('level','')}] {row.get('message','')}")
            if not system_logs: print('No in-memory events yet.')
        elif c=='e':
            try:
                os.makedirs(AIRQ_EXPORT,exist_ok=True)
                out=os.path.join(AIRQ_EXPORT,'system-health-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'.json')
                with open(out,'x',encoding='utf-8') as f: json.dump(report,f,ensure_ascii=False,indent=2)
                print('Report saved:',out); add_log('INFO','System health report exported')
            except OSError as exc: print('Export failed:',exc)


def storage_explorer_app():
    """Read-only storage inventory with extension totals and largest files."""
    raw=input('Root path to inspect [AirQuantinum]: ').strip().strip('"')
    root=os.path.abspath(os.path.expanduser(raw or AIRQ_ROOT))
    if not os.path.isdir(root): print('Not a readable directory.'); return
    totals={}; largest=[]; scanned=0; errors=0; limit=100000
    for current,dirs,files in os.walk(root,followlinks=False):
        dirs[:]=[d for d in dirs if not os.path.islink(os.path.join(current,d))]
        for name in files:
            fp=os.path.join(current,name)
            try:
                if os.path.islink(fp): continue
                size=os.path.getsize(fp); ext=os.path.splitext(name)[1].lower() or '[no extension]'
                slot=totals.setdefault(ext,{'files':0,'bytes':0}); slot['files']+=1; slot['bytes']+=size
                largest.append((size,fp)); scanned+=1
                if scanned>=limit: break
            except OSError: errors+=1
        if scanned>=limit: break
    print(f"\nStorage inventory: {root}\nFiles scanned: {scanned}{' (limit reached)' if scanned>=limit else ''} | unreadable: {errors}")
    for ext,data in sorted(totals.items(),key=lambda x:x[1]['bytes'],reverse=True)[:25]:
        print(f"{ext:22} {data['files']:>7} files  {format_size(data['bytes']):>12}")
    print('\nLargest files:')
    for size,fp in sorted(largest,reverse=True)[:20]: print(f"{format_size(size):>12}  {os.path.relpath(fp,root)}")
    if input('Export inventory JSON to AirQuantinum exports? [y/N] ').strip().lower()=='y':
        try:
            os.makedirs(AIRQ_EXPORT,exist_ok=True)
            out=os.path.join(AIRQ_EXPORT,'storage-inventory-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'.json')
            with open(out,'x',encoding='utf-8') as f: json.dump({'root':root,'files_scanned':scanned,'by_extension':totals,'largest':[{'bytes':z,'path':os.path.relpath(q,root)} for z,q in sorted(largest,reverse=True)[:100]]},f,ensure_ascii=False,indent=2)
            print('Saved:',out)
        except OSError as exc: print('Export failed:',exc)


def duplicate_finder_app():
    """Find identical files by size then SHA-256. It never deletes files."""
    raw=input('Folder to scan [AirQuantinum]: ').strip().strip('"')
    root=os.path.abspath(os.path.expanduser(raw or AIRQ_ROOT))
    if not os.path.isdir(root): print('Not a directory.'); return
    by_size={}; scanned=0; errors=0; max_file=512*1024*1024; max_files=100000
    for current,dirs,files in os.walk(root,followlinks=False):
        dirs[:]=[d for d in dirs if not os.path.islink(os.path.join(current,d))]
        for name in files:
            fp=os.path.join(current,name)
            try:
                if os.path.islink(fp): continue
                size=os.path.getsize(fp)
                if size>0 and size<=max_file: by_size.setdefault(size,[]).append(fp)
                scanned+=1
                if scanned>=max_files: break
            except OSError: errors+=1
        if scanned>=max_files: break
    candidates=[(size,paths) for size,paths in by_size.items() if len(paths)>1]
    import hashlib
    groups={}
    for size,paths in candidates:
        for fp in paths:
            try:
                h=hashlib.sha256()
                with open(fp,'rb') as f:
                    for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
                groups.setdefault((size,h.hexdigest()),[]).append(fp)
            except OSError: errors+=1
    matches=[(key[0],paths) for key,paths in groups.items() if len(paths)>1]
    print(f"\nScanned {scanned} files; unreadable {errors}; duplicate groups {len(matches)}")
    recoverable=0
    for i,(size,paths) in enumerate(sorted(matches,key=lambda x:x[0]*len(x[1]),reverse=True)[:100],1):
        recoverable+=size*(len(paths)-1); print(f"\n{i}. {format_size(size)} × {len(paths)}")
        for fp in paths: print('  '+os.path.relpath(fp,root))
    print('Potential duplicate bytes (not necessarily reclaimable):',format_size(recoverable))
    print('Safety: this finder is report-only; it does not remove or quarantine files.')


def event_viewer_app():
    """Search the current AirQuantinum in-memory event ring."""
    query=input('Filter text or level (blank = all): ').strip().lower()
    rows=list(system_logs)[-1000:]
    if query: rows=[r for r in rows if query in str(r.get('level','')).lower() or query in str(r.get('message','')).lower()]
    print(f"\nShowing {min(len(rows),200)} of {len(rows)} matching recent entries")
    for r in rows[-200:]: print(f"{r.get('time','')} [{r.get('level','')}] {r.get('message','')}")
    if not rows: print('No matching events in the current session.')
    if input('Export these events to JSON? [y/N] ').strip().lower()=='y':
        try:
            os.makedirs(AIRQ_EXPORT,exist_ok=True); out=os.path.join(AIRQ_EXPORT,'events-'+datetime.now().strftime('%Y%m%d-%H%M%S')+'.json')
            with open(out,'x',encoding='utf-8') as f: json.dump(rows,f,ensure_ascii=False,indent=2)
            print('Saved:',out)
        except OSError as exc: print('Export failed:',exc)


def environment_inspector_app():
    """Show environment keys; redact likely credentials by default."""
    sensitive=('key','token','secret','password','passwd','credential','auth')
    rows=sorted(os.environ.items(),key=lambda x:x[0].lower())
    reveal=input('Reveal secret-like values? Type SHOW-SECRETS (avoid on shared screens): ').strip()=='SHOW-SECRETS'
    for key,value in rows:
        is_secret=any(x in key.lower() for x in sensitive)
        shown=value if (reveal or not is_secret) else '[REDACTED]'
        print(f"{key}={shown[:300]}")
    print(f"\n{len(rows)} variables; secret-like values {'revealed' if reveal else 'redacted'}.")


def file_type_inspector_app():
    """Inspect a file's header and metadata without executing it."""
    import mimetypes
    raw=input('File path: ').strip().strip('"'); path=os.path.abspath(os.path.expanduser(raw))
    try:
        st=os.stat(path,follow_symlinks=False)
        if not os.path.isfile(path) or os.path.islink(path): print('Regular non-symlink file required.'); return
        with open(path,'rb') as f: head=f.read(64)
        mime,_=mimetypes.guess_type(path)
        signatures=[(b'\x7fELF','ELF executable'),(b'MZ','Windows PE/DOS executable'),(b'PK\x03\x04','ZIP container'),(b'\x89PNG\r\n\x1a\n','PNG image'),(b'\xff\xd8\xff','JPEG image'),(b'%PDF-','PDF document'),(b'GIF8','GIF image'),(b'\x1f\x8b','GZIP archive')]
        signature=next((name for magic,name in signatures if head.startswith(magic)),'unknown/text or unrecognized')
        print(f"Name: {os.path.basename(path)}\nSize: {format_size(st.st_size)}\nModified: {datetime.fromtimestamp(st.st_mtime).isoformat(timespec='seconds')}\nExtension MIME guess: {mime or 'unknown'}\nHeader signature: {signature}\nSHA-256: ",end='')
        import hashlib
        h=hashlib.sha256()
        with open(path,'rb') as f:
            for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
        print(h.hexdigest())
    except OSError as exc: print('Inspection failed:',exc)


def unit_converter_app():
    """Independent unit conversion app (no longer an alias to Calculator)."""
    units={
      'length':{'m':1.0,'km':1000.0,'cm':.01,'mm':.001,'mi':1609.344,'ft':.3048,'in':.0254},
      'mass':{'kg':1.0,'g':.001,'mg':.000001,'lb':.45359237,'oz':.028349523125},
      'time':{'s':1.0,'min':60.0,'h':3600.0,'day':86400.0},
      'data':{'B':1.0,'KB':1000.0,'MB':1e6,'GB':1e9,'KiB':1024.0,'MiB':1048576.0,'GiB':1073741824.0}}
    while True:
        print('\nUnit Converter | length, mass, time, data, temperature | 0 back')
        group=input('Category: ').strip().lower()
        if group in {'0','q','quit','back'}: return
        if group=='temperature':
            try:
                value=float(input('Value: ')); src=input('From C/F/K: ').strip().upper(); dst=input('To C/F/K: ').strip().upper()
                if src=='C': c=value
                elif src=='F': c=(value-32)*5/9
                elif src=='K': c=value-273.15
                else: raise ValueError('unknown source unit')
                result={'C':c,'F':c*9/5+32,'K':c+273.15}.get(dst)
                if result is None: raise ValueError('unknown target unit')
                print(f'{value:g} {src} = {result:.8g} {dst}')
            except (ValueError,OverflowError) as exc: print('Conversion error:',exc)
            continue
        table=units.get(group)
        if table is None: print('Unknown category.'); continue
        print('Units:',', '.join(table))
        try:
            value=float(input('Value: ')); src=input('From: ').strip(); dst=input('To: ').strip()
            if src not in table or dst not in table: raise ValueError('unit is not in the listed set')
            print(f'{value:g} {src} = {value*table[src]/table[dst]:.10g} {dst}')
        except (ValueError,OverflowError) as exc: print('Conversion error:',exc)


def integrity_audit_app():
    """Check AirQuantinum's core storage paths and writable status without mutation."""
    paths={'root':AIRQ_ROOT,'users':AIRQ_USERS,'config':AIRQ_CONFIG,'logs':AIRQ_LOGS_SYSTEM,'exports':AIRQ_EXPORT,'temporary':AIRQ_TEMP}
    print('\nAirQuantinum storage integrity audit (read-only)')
    failures=[]
    for label,path in paths.items():
        try:
            exists=os.path.exists(path); is_dir=os.path.isdir(path); real=os.path.realpath(path)
            writable=os.access(path,os.W_OK) if exists else os.access(os.path.dirname(path) or '.',os.W_OK)
            state='OK' if exists and is_dir and writable else ('MISSING' if not exists else 'CHECK')
            print(f'{label:12} {state:8} exists={exists} directory={is_dir} writable={writable} path={real}')
            if state!='OK': failures.append(label)
        except OSError as exc: print(f'{label:12} ERROR {exc}'); failures.append(label)
    if failures: print('Items requiring review:',', '.join(failures))
    else: print('All checked AirQuantinum folders are present and writable.')
    add_log('INFO',f'Integrity audit complete; issues={len(failures)}')


# ==================== REAL HOST SYSTEM CONTROLS ====================
def _aq_host_audit(action, target='', outcome='attempted'):
    """Append a privacy-conscious JSONL record for a confirmed host mutation."""
    try:
        log_path=Path(AIRQ_LOGS_SYSTEM)/'host_actions.jsonl'
        log_path.parent.mkdir(parents=True,exist_ok=True)
        record={
            'time':datetime.now().astimezone().isoformat(timespec='seconds'),
            'user':os.environ.get('USERNAME') or os.environ.get('USER') or 'unknown',
            'os':platform.system(), 'action':str(action)[:80],
            'target':str(target)[:180], 'outcome':str(outcome)[:160]
        }
        with log_path.open('a',encoding='utf-8') as stream:
            stream.write(json.dumps(record,ensure_ascii=False)+'\n')
        try: log_path.chmod(0o600)
        except OSError: pass
    except Exception:
        # Auditing must not prevent or alter a user-confirmed OS operation.
        pass


def _aq_host_privilege_status():
    """Return (elevated, explanation) without attempting elevation."""
    system=platform.system().lower()
    if system=='windows':
        try:
            import ctypes
            elevated=bool(ctypes.windll.shell32.IsUserAnAdmin())
            return elevated,('Administrator' if elevated else 'standard user')
        except Exception:
            return False,'status unavailable; run with administrator rights if needed'
    if hasattr(os,'geteuid'):
        elevated=os.geteuid()==0
        return elevated,('root' if elevated else 'non-root user')
    return False,'status unavailable'


def _aq_host_mutation(argv):
    """Classify only known mutating commands used by this host-tools section."""
    try: a=[str(x) for x in argv]; low=[x.lower() for x in a]
    except Exception: return None
    if not low: return None
    exe=Path(low[0].replace('\\','/')).name
    if exe=='taskkill' and '/pid' in low:
        i=low.index('/pid'); return ('process_stop',a[i+1] if i+1<len(a) else '')
    if exe in {'sc.exe','sc'} and len(low)>2 and low[1] in {'start','stop'}: return ('service_'+low[1],a[2])
    if exe=='systemctl' and len(low)>1 and low[1] in {'start','stop','restart','suspend'}: return ('service_'+low[1] if low[1]!='suspend' else 'power_sleep',a[2] if low[1]!='suspend' and len(a)>2 else 'host')
    if exe=='launchctl' and len(low)>1 and low[1]=='kickstart': return ('service_restart',a[-1])
    if exe=='shutdown': return ('power_cancel' if '-c' in low or '/a' in low else 'power_schedule','host')
    if exe=='rundll32.exe' and any('setsuspendstate' in x for x in low): return ('power_sleep','host')
    if exe=='netsh' and len(low)>3 and low[1:3]==['interface','set']: return ('network_interface_'+(low[-1].split('=')[-1]),a[-2].split('=',1)[-1] if len(a)>1 else '')
    if exe=='ip' and len(low)>3 and low[1:3]==['link','set']: return ('network_interface_'+low[-1],a[low.index('dev')+1] if 'dev' in low and low.index('dev')+1<len(a) else '')
    if exe=='networksetup' and len(low)>2 and low[1]=='-setairportpower': return ('network_interface_'+low[-1],a[2])
    if exe=='ifconfig' and len(low)>2 and low[-1] in {'up','down'}: return ('network_interface_'+low[-1],a[1])
    return None


def _aq_host_run(argv, timeout=12):
    """Run a fixed-argument native OS command; never invoke a shell."""
    import subprocess
    mutation=_aq_host_mutation(argv)
    try:
        result=subprocess.run(argv, capture_output=True, text=True, timeout=timeout, check=False)
        if mutation:
            _aq_host_audit(mutation[0],mutation[1],f'exit={result.returncode}')
        return result
    except (OSError, subprocess.SubprocessError) as exc:
        if mutation: _aq_host_audit(mutation[0],mutation[1],f'error={type(exc).__name__}')
        print(f'Host command unavailable/failed: {type(exc).__name__}: {exc}')
        return None


def _aq_host_ui_option(number, label, detail=''):
    """Print one compact menu row using AirQuantinum's active theme."""
    colors=get_theme_colors()
    suffix=f"  {DIM}— {detail}{RESET}" if detail else ''
    print(f" {colors['secondary']}{number:>2}{RESET}  {colors['accent']}›{RESET} {BOLD}{label}{RESET}{suffix}")


def _aq_host_ui_prompt(label):
    """Theme-aware prompt shared by native host control screens."""
    colors=get_theme_colors()
    return input(f"\n{colors['secondary']}❯{RESET} {label}: ")


def host_process_manager_app():
    """List real host processes and send a graceful termination to a selected PID."""
    import csv, io, signal
    header('HOST PROCESS MANAGER','Live processes · graceful stop only')
    system=platform.system().lower()
    rows=[]
    if system=='windows':
        result=_aq_host_run(['tasklist','/FO','CSV','/NH'])
        if result and result.returncode==0:
            for r in csv.reader(io.StringIO(result.stdout)):
                if len(r)>=2:
                    try: rows.append((int(r[1].replace(',','')),r[0]))
                    except ValueError: pass
    elif system in {'linux','darwin'}:
        result=_aq_host_run(['ps','-axo','pid=,comm='])
        if result and result.returncode==0:
            for line in result.stdout.splitlines():
                parts=line.strip().split(None,1)
                if len(parts)==2:
                    try: rows.append((int(parts[0]),parts[1]))
                    except ValueError: pass
    else:
        print(f'Process controls are unsupported on {platform.system()}.'); return
    if not rows:
        print('No process list returned.'); return
    rows.sort(key=lambda x:x[0])
    print(f'\nHost processes ({len(rows)} found; first 60 shown):')
    for pid,name in rows[:60]: print(f'{pid:>8}  {name[:100]}')
    raw=input('PID to gracefully stop (0 = back): ').strip()
    if raw in {'','0'}: return
    try: pid=int(raw)
    except ValueError: print('PID must be a number.'); return
    selected=next((name for p,name in rows if p==pid),None)
    if selected is None: print('PID was not in the displayed process snapshot.'); return
    if pid in {1,2,os.getpid(),os.getppid()}:
        print('Refusing to stop a protected system/current process.'); return
    print(f'Warning: stopping {selected!r} may lose unsaved work.')
    if _aq_host_ui_prompt(f'Type STOP {pid} to confirm').strip()!=f'STOP {pid}':
        print('Cancelled.'); return
    try:
        if system=='windows': result=_aq_host_run(['taskkill','/PID',str(pid),'/T'],timeout=20)
        else:
            try:
                os.kill(pid,signal.SIGTERM); result=True
                _aq_host_audit('process_stop',str(pid),'SIGTERM sent')
            except (OSError,ValueError) as exc:
                _aq_host_audit('process_stop',str(pid),f'error={type(exc).__name__}')
                raise
        if result is True or (result is not None and result.returncode==0): print('Termination request sent.')
        else: print('OS rejected the request; check process ownership/permissions.')
    except (OSError, ValueError) as exc: print(f'Could not stop process: {exc}')


def host_service_manager_app():
    """Inspect/control a named OS service; privilege failures are reported, not elevated."""
    header('HOST SERVICE MANAGER','Inspect and control a native OS service')
    system=platform.system().lower()
    mini_header('SERVICE TARGET')
    print(f'{DIM}Native manager: {platform.system()} · administrator/root rights may be needed.{RESET}')
    service=_aq_host_ui_prompt('Service or unit name (0 to return)').strip()
    if service in {'','0'}: return
    if not re.fullmatch(r'[A-Za-z0-9_.@:-]{1,128}',service):
        print('Rejected service name: use only letters, digits, dot, underscore, @, colon, hyphen.'); return
    if system=='windows': status_cmd=['sc.exe','query',service]
    elif system=='linux': status_cmd=['systemctl','status',service,'--no-pager','--full']
    elif system=='darwin': status_cmd=['launchctl','print',f'gui/{os.getuid()}/{service}']
    else: print('Service control unsupported on this OS.'); return
    status=_aq_host_run(status_cmd,timeout=20)
    if status:
        mini_header('CURRENT SERVICE STATUS')
        print((status.stdout or status.stderr or '(no status text)')[-6000:])
    mini_header('AVAILABLE ACTIONS')
    for n,label,detail in [(1,'Start','start the service'),(2,'Stop','stop the service'),(3,'Restart','restart where supported'),(0,'Back','return to System Tools')]:
        _aq_host_ui_option(n,label,detail)
    action=_aq_host_ui_prompt('Action name, or 0 to return').strip().lower()
    if action in {'','0','status'}: return
    if action not in {'start','stop','restart'}: print('Unknown action.'); return
    if system=='windows':
        if action=='restart': print('Restart is not offered on Windows; use stop then start after checking status.'); return
        command=['sc.exe',action,service]
    elif system=='linux': command=['systemctl',action,service]
    else:
        if action=='restart': command=['launchctl','kickstart','-k',f'gui/{os.getuid()}/{service}']
        else:
            print('macOS start/stop requires the service property-list path; this safe UI only supports status/restart.'); return
    if _aq_host_ui_prompt(f'Type {action.upper()} {service} to confirm').strip()!=f'{action.upper()} {service}':
        print('Cancelled.'); return
    result=_aq_host_run(command,timeout=30)
    if result:
        print((result.stdout or result.stderr or f'Command exited {result.returncode}.')[-4000:])
        if result.returncode==0: print('Service action completed.')
        else: print('Service action failed; inspect permissions and service state.')


def host_startup_integration_app():
    """Install/remove only AirQuantinum's own per-user login-start entry."""
    import plistlib
    header('HOST STARTUP INTEGRATION','Manage only AirQuantinum’s per-user login entry')
    system=platform.system().lower()
    if system not in {'windows','linux','darwin'}:
        print('Per-user startup integration unsupported on this OS.'); return
    if getattr(sys,'frozen',False): command=[os.path.abspath(sys.executable)]
    else:
        script=os.path.abspath(sys.argv[0]) if sys.argv and sys.argv[0] else ''
        if not script or not os.path.isfile(script):
            print('Cannot locate the running script; launch AirQuantinum from its saved .py file first.'); return
        command=[os.path.abspath(sys.executable),script]
    home=Path.home()
    if system=='windows':
        base=Path(os.environ.get('APPDATA',str(home/'AppData'/'Roaming')))/'Microsoft'/'Windows'/'Start Menu'/'Programs'/'Startup'
        target=base/'AirQuantinum-startup.cmd'
    elif system=='linux': target=home/'.config'/'autostart'/'AirQuantinum.desktop'
    else: target=home/'Library'/'LaunchAgents'/'ai.airquantinum.user.plist'
    mini_header('LOGIN STARTUP ENTRY')
    colors=get_theme_colors()
    print(f"{DIM}Managed file:{RESET} {colors['accent']}{target}{RESET}\n")
    _aq_host_ui_option(1,'Enable at login','create or replace AirQuantinum’s own entry')
    _aq_host_ui_option(2,'Disable at login','remove only AirQuantinum’s entry')
    _aq_host_ui_option(0,'Back','return to System Tools')
    choice=_aq_host_ui_prompt('Select an option').strip()
    if choice=='0' or not choice: return
    if choice=='1':
        if target.exists() and _aq_host_ui_prompt('Type REPLACE AIRQUANTINUM to replace the existing entry').strip()!='REPLACE AIRQUANTINUM':
            print('Cancelled.'); return
        try:
            target.parent.mkdir(parents=True,exist_ok=True)
            if system=='windows':
                # Batch expansion metacharacters are rejected to prevent path injection.
                if any(ch in ''.join(command) for ch in '%!&|<>^\r\n'):
                    print('Cannot safely create the Windows entry: path contains cmd metacharacters.'); return
                import subprocess
                payload='@echo off\r\nstart "" '+subprocess.list2cmdline(command)+'\r\n'
                target.write_text(payload,encoding='utf-8')
            elif system=='linux':
                def desktop_arg(value):
                    value=str(value).replace('\\','\\\\').replace('"','\\"').replace('`','\\`').replace('$','\\$')
                    return '"'+value+'"'
                payload='[Desktop Entry]\nType=Application\nName=AirQuantinum\nComment=Start AirQuantinum at user login\nExec='+' '.join(desktop_arg(x) for x in command)+'\nX-GNOME-Autostart-enabled=true\n'
                target.write_text(payload,encoding='utf-8')
                try: target.chmod(0o600)
                except OSError: pass
            else:
                with target.open('wb') as f: plistlib.dump({'Label':'ai.airquantinum.user','ProgramArguments':command,'RunAtLoad':True},f)
                try: target.chmod(0o600)
                except OSError: pass
            print('AirQuantinum will start at the next login for this user.')
            _aq_host_audit('startup_enable',target.name,'success')
        except OSError as exc:
            _aq_host_audit('startup_enable',target.name,f'error={type(exc).__name__}')
            print(f'Could not enable startup: {exc}')
    elif choice=='2':
        if not target.exists(): print('No AirQuantinum startup entry found.'); return
        if _aq_host_ui_prompt('Type REMOVE AIRQUANTINUM STARTUP to confirm').strip()!='REMOVE AIRQUANTINUM STARTUP':
            print('Cancelled.'); return
        try:
            target.unlink(); print('AirQuantinum startup entry removed.')
            _aq_host_audit('startup_disable',target.name,'success')
        except OSError as exc:
            _aq_host_audit('startup_disable',target.name,f'error={type(exc).__name__}')
            print(f'Could not remove startup entry: {exc}')
    else: print('Choose 1, 2, or 0.')


def host_power_controls_app():
    """Schedule real host power actions with an exact confirmation; never elevate."""
    system=platform.system().lower()
    header('HOST POWER CONTROLS','Changes affect the real computer')
    mini_header('POWER OPTIONS')
    _aq_host_ui_option(1,'Shut down','scheduled after 60 seconds')
    _aq_host_ui_option(2,'Restart','scheduled after 60 seconds')
    _aq_host_ui_option(3,'Sleep','put the computer to sleep now')
    _aq_host_ui_option(4,'Cancel scheduled shutdown','cancel a pending power-off/restart')
    _aq_host_ui_option(0,'Back','return to System Tools')
    choice=_aq_host_ui_prompt('Select an option').strip()
    if choice in {'','0'}: return
    if choice=='4':
        if system=='windows': command=['shutdown.exe','/a']
        elif system in {'linux','darwin'}: command=['shutdown','-c']
        else: print('Unsupported OS.'); return
        if _aq_host_ui_prompt('Type CANCEL SHUTDOWN to confirm').strip()!='CANCEL SHUTDOWN': print('Cancelled.'); return
    elif choice in {'1','2'}:
        action='SHUTDOWN' if choice=='1' else 'RESTART'
        if system=='windows': command=['shutdown.exe','/s' if choice=='1' else '/r','/t','60','/c','Requested from AirQuantinum']
        elif system in {'linux','darwin'}: command=['shutdown','-h' if choice=='1' else '-r','+1']
        else: print('Unsupported OS.'); return
        print('This affects the real computer and may close other applications. Save your work first.')
        if _aq_host_ui_prompt(f'Type {action} THIS COMPUTER to confirm').strip()!=f'{action} THIS COMPUTER': print('Cancelled.'); return
    elif choice=='3':
        if system=='windows': command=['rundll32.exe','powrprof.dll,SetSuspendState','0,1,0']
        elif system=='linux': command=['systemctl','suspend']
        elif system=='darwin': command=['pmset','sleepnow']
        else: print('Unsupported OS.'); return
        if _aq_host_ui_prompt('Type SLEEP THIS COMPUTER to confirm').strip()!='SLEEP THIS COMPUTER': print('Cancelled.'); return
    else: print('Choose 1–4 or 0.'); return
    result=_aq_host_run(command,timeout=30)
    if result:
        print((result.stdout or result.stderr or f'Command exit code: {result.returncode}')[-3000:])
        if result.returncode==0: print('Power action accepted by the OS; permissions may be required.')
        else: print('OS refused the action. No privilege escalation was attempted.')


def host_network_interface_app():
    """Show real host interfaces and toggle a selected interface after warning/confirmation."""
    header('HOST NETWORK INTERFACES','Inspect or toggle a real network adapter')
    system=platform.system().lower(); devices=[]
    if system=='windows':
        result=_aq_host_run(['netsh','interface','show','interface'])
        if result and result.returncode==0:
            for line in result.stdout.splitlines()[2:]:
                parts=line.strip().split(None,3)
                if len(parts)==4: devices.append((parts[3],line.strip()))
    elif system=='linux':
        result=_aq_host_run(['ip','-brief','link','show'])
        if result and result.returncode==0:
            for line in result.stdout.splitlines():
                parts=line.split()
                if parts: devices.append((parts[0].split('@')[0],line.strip()))
    elif system=='darwin':
        result=_aq_host_run(['networksetup','-listallhardwareports'])
        if result and result.returncode==0:
            current=''
            for line in result.stdout.splitlines():
                if line.startswith('Hardware Port:'): current=line.split(':',1)[1].strip()
                elif line.startswith('Device:'):
                    dev=line.split(':',1)[1].strip(); devices.append((dev,current+' — '+dev))
    else: print('Interface control unsupported on this OS.'); return
    if not devices: print('No network interfaces found (or required OS command is unavailable).'); return
    mini_header('AVAILABLE INTERFACES')
    colors=get_theme_colors()
    for i,(_,label) in enumerate(devices,1): print(f" {colors['secondary']}{i:>2}{RESET}  {colors['accent']}›{RESET} {label}")
    print(f"\n{YELLOW}Warning:{RESET} disabling an interface can disconnect this session.")
    raw=_aq_host_ui_prompt('Interface number (0 to return)').strip()
    if raw in {'','0'}: return
    try: index=int(raw)-1; device=devices[index][0]
    except (ValueError,IndexError): print('Invalid interface selection.'); return
    if device.lower() in {'lo','lo0','loopback'}: print('Loopback interface cannot be changed here.'); return
    mini_header(f'INTERFACE: {device}')
    _aq_host_ui_option(1,'Enable','bring the adapter up')
    _aq_host_ui_option(2,'Disable','turn the adapter off; may disconnect you')
    _aq_host_ui_option(0,'Back','return without changes')
    action=_aq_host_ui_prompt('Action: enable / disable / 0').strip().lower()
    if action in {'','0'}: return
    if action not in {'enable','disable'}: print('Unknown action.'); return
    if system=='windows': command=['netsh','interface','set','interface',f'name={device}','admin=enabled' if action=='enable' else 'admin=disabled']
    elif system=='linux': command=['ip','link','set','dev',device,'up' if action=='enable' else 'down']
    else:
        # networksetup reliably toggles Wi-Fi by hardware device; other adapters use ifconfig.
        if device.lower().startswith(('en','wi-fi','wifi')) and 'wi-fi' in devices[index][1].lower():
            command=['networksetup','-setairportpower',device,'on' if action=='enable' else 'off']
        else: command=['ifconfig',device,'up' if action=='enable' else 'down']
    if _aq_host_ui_prompt(f'Type {action.upper()} {device} to confirm').strip()!=f'{action.upper()} {device}': print('Cancelled.'); return
    result=_aq_host_run(command,timeout=20)
    if result:
        print((result.stdout or result.stderr or f'Command exit code: {result.returncode}')[-3000:])
        if result.returncode==0: print('Interface action accepted by the OS.')
        else: print('OS refused the request; administrator/root rights may be required.')


def host_action_log_app():
    """Show the most recent locally recorded, confirmed host-change attempts."""
    header('HOST ACTION LOG','Recent local audit records · last 100')
    path=Path(AIRQ_LOGS_SYSTEM)/'host_actions.jsonl'
    mini_header('RECENT HOST CHANGES')
    print(f'{DIM}Log file: {path}{RESET}\n')
    try:
        if not path.is_file():
            print('No host changes have been logged yet.'); return
        rows=path.read_text(encoding='utf-8',errors='replace').splitlines()[-100:]
        if not rows: print('Log is empty.'); return
        for raw in rows:
            try:
                item=json.loads(raw)
                colors=get_theme_colors()
                print(f"{colors['secondary']}{item.get('time','?')}{RESET}  {colors['accent']}›{RESET} {BOLD}{item.get('action','?')}{RESET}  {item.get('target','')}  {DIM}{item.get('outcome','')}{RESET}")
            except (ValueError,TypeError): print('[malformed log record skipped]')
    except OSError as exc: print(f'Could not read host action log: {exc}')


def system_tools_menu():
    """Compact category navigation in AirQuantinum's original themed UI style."""
    if not logged_in:
        notify(t('login_required'), 'warning'); input(t('press_enter')); return
    entries=[
      ('System Cleaner',system_cleaner_app),('Disk Defragmenter',disk_defragmenter_app),('System Restore',system_restore_app),
      ('Startup Manager',startup_manager_app),('Performance Monitor',performance_monitor_app),('Task Scheduler',task_scheduler_app),
      ('Energy Saver',energy_saver_app),('Firewall Manager',firewall_manager_app),('User Account Control',user_account_control_app),
      ('Registry Editor',registry_editor_app),('Driver Manager',driver_manager_app),('Network Diagnostics',network_diagnostics_app),
      ('File Compressor',file_compressor_app),('Clipboard Manager',clipboard_manager_app),('Virtual Desktops',virtual_desktops_app),
      ('System Health Center',system_health_center_app),('Storage Explorer',storage_explorer_app),('Duplicate Finder',duplicate_finder_app),
      ('Event Viewer',event_viewer_app),('Environment Inspector',environment_inspector_app),('File Type Inspector + SHA-256',file_type_inspector_app),
      ('Integrity Audit',integrity_audit_app),('Unit Converter',unit_converter_app),
      ('Host Process Manager',host_process_manager_app),('Host Service Manager',host_service_manager_app),
      ('Host Startup Integration',host_startup_integration_app),('Host Power Controls',host_power_controls_app),
      ('Host Network Interfaces',host_network_interface_app),('Host Action Log',host_action_log_app)]
    groups=[
      ('System Maintenance',1,4,'Cleanup, disk, restore and startup'),
      ('Performance',5,7,'Monitoring, tasks and energy'),
      ('Security & Hardware',8,12,'Firewall, registry, drivers and network diagnostics'),
      ('Utilities',13,18,'Compression, clipboard, desktops and storage'),
      ('Diagnostics & Information',19,23,'Events, environment, integrity and conversion'),
      ('Real Host Controls',24,29,'Manage the actual operating system'),
    ]
    host_details={
      24:'view processes; optionally request graceful stop',
      25:'inspect or manage a native service',
      26:'manage AirQuantinum’s own login entry',
      27:'schedule shutdown, restart, sleep or cancel',
      28:'inspect and toggle network adapters',
      29:'review the local host-action audit log',
    }
    while True:
        header('SYSTEM TOOLS','Choose a category')
        colors=get_theme_colors()
        elevated,privilege_label=_aq_host_privilege_status()
        state_color=GREEN if elevated else YELLOW
        print(f"{state_color}●{RESET} OS privilege: {privilege_label}  {DIM}· no automatic elevation{RESET}")
        print(f"{DIM}Host changes always require confirmation.{RESET}")
        mini_header('TOOL CATEGORIES')
        for index,(title,first,last,detail) in enumerate(groups,1):
            _aq_host_ui_option(index,title,detail)
        print()
        _aq_host_ui_option(0,'Back','return to the previous menu')
        category=safe_input(f"\n{colors['secondary']}❯{RESET} Select a category: ",int)
        if category in (None,0): return
        if not 1<=category<=len(groups):
            notify('Choose a category shown in the menu.','warning')
            input(f"{DIM}Press Enter to continue...{RESET}")
            continue
        title,first,last,_=groups[category-1]
        while True:
            header(title,'Select a tool')
            _aq_host_ui_option(0,'Back','return to tool categories')
            for local_index,global_index in enumerate(range(first,last+1),1):
                name,_=entries[global_index-1]
                _aq_host_ui_option(local_index,name,host_details.get(global_index,''))
            tool=safe_input(f"\n{colors['secondary']}❯{RESET} Select a tool: ",int)
            if tool in (None,0): break
            count=last-first+1
            if not 1<=tool<=count:
                notify('Choose a tool shown in this category.','warning')
                input(f"{DIM}Press Enter to continue...{RESET}")
                continue
            name,fn=entries[first+tool-2]
            try: fn()
            except (KeyboardInterrupt,EOFError): print(f'\n{YELLOW}Cancelled; returned to {title}.{RESET}')
            except Exception as exc:
                print(f'{RED_TEXT}{name} failed safely: {type(exc).__name__}: {exc}{RESET}')
                try: add_log('ERROR',f'{name} failed: {type(exc).__name__}: {exc}')
                except Exception: pass
            input(f"\n{DIM}Press Enter to return to {title}...{RESET}")


def aqp_build_apps_studio():
    """Build declarative checklists or explicitly opt-in, unrestricted local Python apps."""
    apps_path=_AQP_ROOT/'built_apps.airq'
    try: _AQP_ROOT.mkdir(parents=True,exist_ok=True)
    except OSError as exc: print('Cannot create BuildApps storage:',exc); return
    if apps_path.is_symlink(): print('Refusing symlink BuildApps store.'); return
    def load_apps():
        try:
            if apps_path.stat().st_size>_AQP_MAX_BYTES: raise ValueError('store exceeds 2 MiB')
            data=_aqp_json.loads(apps_path.read_text(encoding='utf-8'))
            return data if isinstance(data,list) else []
        except FileNotFoundError: return []
        except (OSError,ValueError,_aqp_json.JSONDecodeError) as exc: print('Cannot load apps:',exc); return []
    def read_code_line(prompt):
        try: return input(prompt).rstrip('\r\n')
        except (EOFError,KeyboardInterrupt): return '.END'
    while True:
        apps=load_apps()
        print('\nBuildApps Studio — 1 create checklist | 2 create Python app | 3 run | 4 edit code | 5 delete | 0 back')
        c=aqp__ask('> ')
        if c=='0': return
        if c=='1':
            name=aqp__ask('App name: ')[:80]
            items=[x.strip()[:160] for x in aqp__ask('Items separated by |: ').split('|') if x.strip()][:100]
            if name and items:
                apps.append({'id':_aqp_uuid.uuid4().hex,'name':name,'kind':'checklist','items':items,'completed':[]})
                aqp__save_apps_atomic(apps_path,apps); print('Checklist app saved.')
            else: print('Name and at least one item are required.')
            continue
        if c=='2':
            print(f"{YELLOW}{BOLD}{'='*72}\nWARNING — BUILDAPPS PYTHON EXECUTION\n{'='*72}{RESET}")
            print(f"{YELLOW}Custom apps run arbitrary Python with the current user's permissions. They are NOT sandboxed.\nCode can read/change files, launch programs, access the network, or damage data.\nOnly run code you wrote and trust. The yellow warning is not a protection boundary.{RESET}")
            if aqp__ask('Type I UNDERSTAND to continue: ')!='I UNDERSTAND': print('Cancelled.'); continue
            name=aqp__ask('Python app name: ')[:80]
            print('Enter code; finish with a single line containing .END')
            lines=[]
            while len(lines)<1000:
                line=read_code_line(f'{len(lines)+1:03d}> ')
                if line=='.END': break
                lines.append(line)
            source='\n'.join(lines)
            if not name or not source: print('Name and code are required.'); continue
            try: compile(source,'<BuildApps>','exec')
            except (SyntaxError,ValueError) as exc: print(f'Syntax check failed at line {getattr(exc,"lineno",None)}: {exc}'); continue
            apps.append({'id':_aqp_uuid.uuid4().hex,'name':name,'kind':'python','code':source,'created':datetime.now().isoformat(timespec='seconds')})
            aqp__save_apps_atomic(apps_path,apps); print('Python app saved (not run).')
            continue
        if c in {'3','4','5'}:
            if not apps: print('No BuildApps projects yet.'); continue
            for i,a in enumerate(apps,1): print(f"{i}. {a.get('name','(unnamed)')} [{a.get('kind','?')}]")
            try: idx=int(aqp__ask('Project number: '))-1; app=apps[idx]
            except (ValueError,IndexError): print('Invalid selection.'); continue
            if c=='5':
                if aqp__ask('Type DELETE to confirm: ')=='DELETE': apps.pop(idx); aqp__save_apps_atomic(apps_path,apps); print('Deleted.')
                continue
            if c=='4':
                if app.get('kind')!='python': print('Only Python projects have editable source.'); continue
                print('Current source:\n'+app.get('code',''))
                print('Enter replacement source; single .END line finishes; blank first line cancels.')
                lines=[]
                while len(lines)<1000:
                    line=read_code_line(f'{len(lines)+1:03d}> ')
                    if line=='.END': break
                    lines.append(line)
                if not lines: print('Edit cancelled.'); continue
                source='\n'.join(lines)
                try: compile(source,'<BuildApps>','exec')
                except SyntaxError as exc: print(f'Syntax check failed: {exc}'); continue
                app['code']=source; app['updated']=datetime.now().isoformat(timespec='seconds'); aqp__save_apps_atomic(apps_path,apps); print('Source updated.')
                continue
            if app.get('kind')=='checklist':
                items=app.get('items',[]); done=set(app.get('completed',[]))
                for i,item in enumerate(items,1): print(f"{i}. [{'x' if i in done else ' '}] {item}")
                raw=aqp__ask('Completed numbers (comma-separated), blank=keep: ')
                if raw:
                    try: done={int(x.strip()) for x in raw.split(',') if 1<=int(x.strip())<=len(items)}
                    except ValueError: print('Invalid list; previous progress kept.')
                app['completed']=sorted(done); aqp__save_apps_atomic(apps_path,apps); continue
            if app.get('kind')=='python':
                print(f"{YELLOW}{BOLD}{'='*72}\nUNSANDBOXED PYTHON — REVIEW BEFORE RUNNING\n{'='*72}{RESET}")
                print(f"{YELLOW}The code runs with your account's full permissions. It can modify/delete files,\nrun commands and use network access. It is not isolated by this application.{RESET}")
                print('\n'.join(f'{i:4}: {line}' for i,line in enumerate(app.get('code','').splitlines(),1)))
                if aqp__ask('Type RUN TRUSTED CODE to execute, or anything else to cancel: ')!='RUN TRUSTED CODE': print('Cancelled.'); continue
                import types
                api=types.SimpleNamespace(
                    version=str(globals().get('VERSION','unknown')),
                    log=lambda message,level='INFO': add_log(str(level).upper(),str(message)),
                    notify=lambda message,kind='info': notify(str(message),str(kind)),
                    format_size=format_size,
                    user=lambda: str(current_user or 'guest'),
                    logged_in=lambda: bool(logged_in),
                    apps_menu=apps_menu,
                    system_tools=system_tools_menu,
                    health=system_health_center_app,
                    storage=storage_explorer_app,
                    search_files=search_files_app,
                    calculator=calculator_app,
                    call=lambda name,*args,**kwargs: _aq_buildapps_call(name,*args,**kwargs))
                namespace={'__name__':'__airquantinum_buildapp__','__file__':str(apps_path),'aq':api,
                           'VERSION':globals().get('VERSION'),'AIRQ_ROOT':AIRQ_ROOT,
                           'current_user':current_user,'logged_in':logged_in}
                try:
                    exec(compile(app.get('code',''),f'<BuildApps:{app.get("name","app")}>','exec'),namespace,namespace)
                    entry=namespace.get('main')
                    if callable(entry): entry()
                    print('BuildApps Python app finished.')
                    add_log('INFO',f'BuildApps code ran: {app.get("name","app")}')
                except SystemExit as exc: print('App requested exit:',exc)
                except Exception as exc:
                    print(f'App error: {type(exc).__name__}: {exc}')
                    try: add_log('ERROR',f'BuildApps app {app.get("name","app")}: {type(exc).__name__}: {exc}')
                    except Exception: pass
                continue
            print('Unknown project type.')


def _aq_buildapps_call(name,*args,**kwargs):
    """Allowlisted bridge for custom apps to call common AirQuantinum functions."""
    allowed={'log':add_log,'notify':notify,'format_size':format_size,'health':system_health_center_app,
             'storage':storage_explorer_app,'search_files':search_files_app,'calculator':calculator_app,
             'system_tools':system_tools_menu,'apps_menu':apps_menu,'user':lambda:str(current_user or 'guest')}
    fn=allowed.get(str(name))
    if fn is None: raise ValueError(f'AirQuantinum function is not exposed: {name}')
    return fn(*args,**kwargs)


class _AQGameExit(BaseException):
    pass


def _aq_run_game_session(game_fn):
    """Temporarily make q/quit/back work at any ordinary input() prompt."""
    had_global='input' in globals(); old_global=globals().get('input')
    real_input=old_global if had_global else __builtins__['input'] if isinstance(__builtins__,dict) else __builtins__.input
    def game_input(prompt=''):
        answer=real_input(prompt)
        if str(answer).strip().lower() in {'q','quit','exit','back'}: raise _AQGameExit()
        return answer
    globals()['input']=game_input
    print('Tip: type q, quit, or back at an input prompt to leave this game.')
    try: game_fn()
    except _AQGameExit: print('\nGame closed; returned to Games menu.')
    except KeyboardInterrupt: print('\nGame cancelled; returned to Games menu.')
    except EOFError: print('\nInput closed; returned to Games menu.')
    except Exception as exc:
        print(f'Game stopped safely: {type(exc).__name__}: {exc}')
        try: add_log('ERROR',f'Game {game_fn.__name__}: {type(exc).__name__}: {exc}')
        except Exception: pass
    finally:
        if had_global: globals()['input']=old_global
        else: globals().pop('input',None)


def games_menu():
    """Searchable, grouped game library; every original game route is preserved."""
    if not logged_in:
        notify(t('login_required'),'warning'); return
    games=[
      ('Guess the Number',game_guess_number),('Hangman',game_hangman),('Number Memory',game_number_memory),('Pattern Recall',game_pattern_recall),('Mastermind',game_mastermind),('Snake Deluxe',snake_game_demo),('Space Invaders',game_space_invaders),('Flappy Bird',game_flappy_bird),('Pong',game_pong),('Tetris',game_tetris),('Tic Tac Toe',game_tictactoe),('Connect Four',game_connect_four),('Battleship',game_battleship),('Minesweeper',game_minesweeper),('Sudoku',game_sudoku),('Blackjack',game_blackjack),('Slots',game_slots),('Roulette',game_roulette),('Poker',game_poker),('Bingo',game_bingo),('Wordle',game_wordle),('Crossword',game_crossword),('Anagrams',game_anagrams),('Scrabble Helper',game_scrabble_helper),('Typing Race',game_typing_race),('Math Quiz',game_math_quiz),('2048',game_2048),('Tower of Hanoi',game_tower_of_hanoi),('Lights Out',game_lights_out),('Rubik 2D',game_rubiks_2d),('Rock Paper Scissors',game_rps),('Dice Game',game_dice),('Coin Flip',game_coin),('High-Low',game_high_low),('Lucky Number',game_lucky_number),('Trivia Battle',game_trivia_battle),('Guess the Drawing',game_guess_drawing),('Charades',game_charades),('Werewolf',game_werewolf),('Mafia',game_mafia),('AI Chat Game',game_ai_chat),('Story Generator',game_story_gen),('Escape Room',game_escape_room),('RPG Lite',game_rpg_lite),('Text Adventure',game_text_adventure)]
    groups=[('🧩 PUZZLE & MEMORY',0,5),('🕹️ ARCADE',5,10),('♟️ STRATEGY',10,15),('🎲 TABLE & CASINO',15,20),('🔤 WORD GAMES',20,25),('🧠 LOGIC & MATH',25,30),('⚡ QUICK PLAY',30,35),('👥 PARTY & STORY',35,45)]
    utility={46:('Leaderboards',view_all_leaderboards),47:('Achievements',show_achievements),48:('Game statistics',show_game_stats),49:('Daily challenge',daily_challenge)}
    while True:
        header('🎮 ARCADE','Pick a mood, then choose a game')
        for title,start,end in groups:
            mini_header(title)
            for i in range(start,end): _aq_settings_option(i+1,games[i][0])
        mini_header('YOUR PROGRESS')
        for number,(name,_) in utility.items(): _aq_settings_option(number,name)
        _aq_settings_option(50,'Surprise me','launch a random game')
        print()
        _aq_settings_option(0,'Back','return to the previous menu')
        choice=safe_input(f"\n{YELLOW}🎲 ❯{RESET} ",int)
        if choice in (None,0): return
        if 1<=choice<=len(games): _aq_run_game_session(games[choice-1][1])
        elif choice in utility: utility[choice][1]()
        elif choice==50: _aq_run_game_session(random.choice([fn for _,fn in games]))
        else: notify('Choose a game or action shown in the menu.','warning')



# ==================== REAL IMPLEMENTATIONS FOR LEGACY SYSTEM TOOLS ====================
def disk_defragmenter_app():
    """Real disk inventory and OS-backed analysis/optimization; never guesses fragmentation."""
    while True:
        print('\nDISK & FILESYSTEM TOOL — real host volumes')
        try:
            if platform.system() == 'Windows':
                result=_aq_host_run(['wmic','logicaldisk','get','DeviceID,FileSystem,FreeSpace,Size,VolumeName'],timeout=20)
                if not result or result.returncode!=0:
                    result=_aq_host_run(['powershell','-NoProfile','-Command','Get-Volume | Select DriveLetter,FileSystem,Size,SizeRemaining,HealthStatus | Format-Table -AutoSize'],timeout=25)
                print((result.stdout or result.stderr) if result else 'Volume query unavailable.')
            else:
                result=_aq_host_run(['df','-hT'] if platform.system()=='Linux' else ['df','-h'],timeout=20)
                print((result.stdout or result.stderr) if result else 'Volume query unavailable.')
        except Exception as exc: print('Volume query failed:',exc)
        print('\n1 Analyze/optimize a Windows volume | 2 Open native disk utility | 3 AirQuantinum storage inventory | 0 Back')
        choice=input('Select: ').strip()
        if choice in {'','0'}: return
        if choice=='3': storage_explorer_app(); continue
        if choice=='2':
            system=platform.system()
            commands={'Windows':['dfrgui.exe'],'Darwin':['open','-a','Disk Utility'],'Linux':['gnome-disks']}
            cmd=commands.get(system)
            if not cmd: print('No known native disk utility for this platform.'); continue
            result=_aq_host_run(cmd,timeout=8)
            print('Native utility launch requested.' if result and result.returncode==0 else 'Could not launch native utility; it may not be installed.')
            continue
        if choice=='1':
            if platform.system()!='Windows':
                print('Native optimization from this tool is Windows-only; use your OS disk utility.'); continue
            volume=input('Drive letter (example C:) or 0 back: ').strip().upper()
            if volume in {'','0'}: continue
            if not re.fullmatch(r'[A-Z]:?',volume): print('Invalid drive letter.'); continue
            volume=volume.rstrip(':')+':'
            print('First run is analysis only. Optimization may require administrator rights; Windows chooses defrag/TRIM based on media.')
            action=input('A = analyze | O = optimize | 0 back: ').strip().lower()
            if action=='a': cmd=['defrag.exe',volume,'/A','/V']
            elif action=='o':
                if input(f'Type OPTIMIZE {volume}: ').strip()!=f'OPTIMIZE {volume}': print('Cancelled.'); continue
                cmd=['defrag.exe',volume,'/O','/U','/V']
            elif action in {'','0'}: continue
            else: print('Unknown action.'); continue
            result=_aq_host_run(cmd,timeout=1800)
            if result:
                print((result.stdout or result.stderr or f'Exit code {result.returncode}')[-7000:])
                if result.returncode: print('OS rejected/failed the operation; try an elevated terminal if appropriate.')
            continue
        print('Choose 0–3.')


def file_compressor_app():
    """Create/list/extract real ZIP, TAR.GZ and GZIP files with traversal/overwrite safeguards."""
    import gzip, tarfile, zipfile
    while True:
        print('\nFILE ARCHIVER — ZIP / TAR.GZ / GZIP')
        print('1 Create archive | 2 List archive | 3 Extract safely | 0 Back')
        choice=input('Select: ').strip()
        if choice in {'','0'}: return
        if choice=='1':
            raw=input('Input files/folders (comma-separated paths): ').strip()
            sources=[Path(x.strip().strip('"')).expanduser().resolve() for x in raw.split(',') if x.strip()]
            sources=[x for x in sources if x.exists() and not x.is_symlink()]
            if not sources: print('No existing non-symlink input paths.'); continue
            fmt=input('Format: zip / tar.gz / gz (gz accepts one file): ').strip().lower()
            out=Path(input('Output archive path: ').strip().strip('"')).expanduser()
            if out.exists() or out.is_symlink(): print('Refusing to overwrite an existing output or symlink.'); continue
            level=input('Compression level 0–9 [6]: ').strip() or '6'
            if not level.isdigit() or not 0<=int(level)<=9: print('Level must be 0–9.'); continue
            try:
                out.parent.mkdir(parents=True,exist_ok=True)
                if fmt=='zip':
                    with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=int(level)) as zf:
                        for src in sources:
                            items=[src] if src.is_file() else [q for q in src.rglob('*') if q.is_file() and not q.is_symlink()]
                            for item in items:
                                arc=item.name if src.is_file() else str(Path(src.name)/item.relative_to(src))
                                zf.write(item,arc)
                elif fmt=='tar.gz':
                    with tarfile.open(out,'x:gz',compresslevel=int(level)) as tf:
                        for src in sources: tf.add(src,arcname=src.name,recursive=True)
                elif fmt=='gz' and len(sources)==1 and sources[0].is_file():
                    with sources[0].open('rb') as inp, out.open('xb') as rawout, gzip.GzipFile(fileobj=rawout,mode='wb',compresslevel=int(level),mtime=0) as gz:
                        shutil.copyfileobj(inp,gz)
                else: print('Unsupported format/input combination.'); continue
                src_bytes=sum(q.stat().st_size for src in sources for q in ([src] if src.is_file() else src.rglob('*')) if q.is_file())
                out_bytes=out.stat().st_size
                print(f'Created {out} — {format_size(out_bytes)} (inputs {format_size(src_bytes)}, change {((1-out_bytes/src_bytes)*100 if src_bytes else 0):.1f}%).')
            except Exception as exc:
                try: out.unlink(missing_ok=True)
                except OSError: pass
                print(f'Archive creation failed: {type(exc).__name__}: {exc}')
            continue
        if choice in {'2','3'}:
            archive=Path(input('Archive path: ').strip().strip('"')).expanduser()
            if not archive.is_file() or archive.is_symlink(): print('Regular non-symlink archive required.'); continue
            try:
                if zipfile.is_zipfile(archive):
                    with zipfile.ZipFile(archive) as zf: names=zf.namelist()
                elif tarfile.is_tarfile(archive):
                    with tarfile.open(archive,'r:*') as tf: names=tf.getnames()
                elif archive.suffix.lower()=='.gz': names=[archive.stem]
                else: print('Unsupported or corrupt archive.'); continue
                if choice=='2':
                    for name in names[:500]: print(name)
                    if len(names)>500: print(f'… plus {len(names)-500} entries')
                    continue
                dest=Path(input('Extraction directory (must not exist): ').strip().strip('"')).expanduser()
                if dest.exists() or dest.is_symlink(): print('Destination must be new/nonexistent; this prevents overwrites.'); continue
                if input(f'Type EXTRACT {archive.name}: ').strip()!=f'EXTRACT {archive.name}': print('Cancelled.'); continue
                dest.mkdir(parents=True,exist_ok=False)
                root=dest.resolve()
                try:
                    if zipfile.is_zipfile(archive):
                        with zipfile.ZipFile(archive) as zf:
                            for info in zf.infolist():
                                target=(root/info.filename).resolve()
                                if target!=root and root not in target.parents: raise ValueError('archive contains path traversal')
                                mode=(info.external_attr>>16)&0o170000
                                if mode==0o120000: raise ValueError('symbolic links in archive are refused')
                            zf.extractall(root)
                    elif tarfile.is_tarfile(archive):
                        with tarfile.open(archive,'r:*') as tf:
                            for member in tf.getmembers():
                                target=(root/member.name).resolve()
                                if target!=root and root not in target.parents: raise ValueError('archive contains path traversal')
                                if member.issym() or member.islnk() or member.isdev(): raise ValueError('links/devices in archive are refused')
                            tf.extractall(root,filter='data')
                    else:
                        with gzip.open(archive,'rb') as src, (root/archive.stem).open('xb') as dst: shutil.copyfileobj(src,dst)
                    print(f'Extracted safely to {root}')
                except Exception:
                    shutil.rmtree(root,ignore_errors=True); raise
            except Exception as exc: print(f'Archive operation failed: {type(exc).__name__}: {exc}')
            continue
        print('Choose 0–3.')


def network_diagnostics_app():
    """Real DNS, ping and routing diagnostics, with bounded native commands."""
    import ipaddress, socket
    while True:
        print('\nNETWORK DIAGNOSTICS — real host queries')
        print('1 DNS lookup | 2 Ping host | 3 Show route table | 4 Show local addresses | 0 Back')
        choice=input('Select: ').strip()
        if choice in {'','0'}: return
        if choice=='1':
            host=input('Hostname/IP: ').strip().rstrip('.')
            if not host or len(host)>253: print('Invalid hostname.'); continue
            try:
                infos=socket.getaddrinfo(host,None,type=socket.SOCK_STREAM)
                for family,_,_,_,addr in infos: print(('IPv6' if family==socket.AF_INET6 else 'IPv4'),addr[0])
            except (OSError,ValueError) as exc: print('DNS lookup failed:',exc)
        elif choice=='2':
            host=input('Host/IP (no options): ').strip()
            if not host or len(host)>253 or any(c.isspace() for c in host) or host.startswith('-'):
                print('Enter one hostname or IP only.'); continue
            system=platform.system()
            cmd=(['ping.exe','-n','4','-w','2000',host] if system=='Windows' else ['ping','-c','4','-W','2',host])
            result=_aq_host_run(cmd,timeout=15)
            print((result.stdout or result.stderr)[-5000:] if result else 'Ping command unavailable.')
        elif choice=='3':
            system=platform.system()
            cmd=['route','print'] if system=='Windows' else (['ip','route','show','table','all'] if system=='Linux' else ['netstat','-rn'])
            result=_aq_host_run(cmd,timeout=15); print((result.stdout or result.stderr) if result else 'Route query unavailable.')
        elif choice=='4':
            try:
                names=sorted({x[4][0] for x in socket.getaddrinfo(socket.gethostname(),None) if x[0] in (socket.AF_INET,socket.AF_INET6)})
                print('Hostname:',socket.gethostname())
                for addr in names: print(('IPv6' if ':' in addr else 'IPv4'),addr)
            except OSError as exc: print('Address query failed:',exc)
        else: print('Choose 0–4.')


def driver_manager_app():
    """Read-only inventory of actual host devices/drivers; never pretends to install drivers."""
    while True:
        print('\nDEVICE / DRIVER INVENTORY — read-only')
        print('1 Connected devices | 2 Storage devices | 3 Network devices | 4 Refresh | 0 Back')
        choice=input('Select: ').strip()
        if choice in {'','0'}: return
        system=platform.system()
        if system=='Windows':
            if choice=='1': cmd=['pnputil.exe','/enum-devices','/connected']
            elif choice=='2': cmd=['powershell','-NoProfile','-Command','Get-CimInstance Win32_DiskDrive | Select Model,InterfaceType,MediaType,Size,Status | Format-List']
            elif choice=='3': cmd=['powershell','-NoProfile','-Command','Get-NetAdapter | Select Name,InterfaceDescription,Status,LinkSpeed,MacAddress | Format-Table -AutoSize']
            elif choice=='4': continue
            else: print('Choose 0–4.'); continue
        elif system=='Linux':
            if choice=='1':
                inventory_tool=shutil.which('lspci') or shutil.which('lsusb')
                if inventory_tool: cmd=[inventory_tool,'-nnk'] if inventory_tool.endswith('lspci') else [inventory_tool]
                else: cmd=['cat','/proc/devices']
            elif choice=='2': cmd=['lsblk','-o','NAME,MODEL,SIZE,TYPE,FSTYPE,MOUNTPOINTS']
            elif choice=='3': cmd=['ip','-brief','link','show']
            elif choice=='4': continue
            else: print('Choose 0–4.'); continue
        elif system=='Darwin':
            cmd={'1':['system_profiler','SPPCIDataType','SPUSBDataType'],'2':['diskutil','list'],'3':['networksetup','-listallhardwareports']}.get(choice)
            if choice=='4': continue
            if not cmd: print('Choose 0–4.'); continue
        else: print('Read-only inventory unsupported on this OS.'); return
        result=_aq_host_run(cmd,timeout=45)
        if result:
            print((result.stdout or result.stderr or f'Command exit code {result.returncode}')[-12000:])
            if result.returncode: print('Some details may require OS tools/permissions.')
        else: print('Required OS inventory command is unavailable.')


def firewall_manager_app():
    """Query native firewall status and optionally change its global state with confirmation."""
    while True:
        system=platform.system()
        print(f'\nNATIVE FIREWALL CONTROL — {system}')
        if system=='Windows': status_cmd=['netsh','advfirewall','show','allprofiles']; toggle=['netsh','advfirewall','set','allprofiles','state']
        elif system=='Linux': status_cmd=['ufw','status','verbose']; toggle=['ufw']
        elif system=='Darwin': status_cmd=['/usr/libexec/ApplicationFirewall/socketfilterfw','--getglobalstate']; toggle=['/usr/libexec/ApplicationFirewall/socketfilterfw']
        else: print('Native firewall actions unsupported.'); return
        result=_aq_host_run(status_cmd,timeout=15)
        print((result.stdout or result.stderr) if result else 'Firewall status command unavailable.')
        print('1 Refresh | 2 Enable firewall | 3 Disable firewall | 0 Back')
        choice=input('Select: ').strip()
        if choice in {'','0'}: return
        if choice=='1': continue
        if choice not in {'2','3'}: print('Choose 0–3.'); continue
        enabling=choice=='2'; word='ENABLE' if enabling else 'DISABLE'
        if not enabling: print('Warning: disabling the host firewall reduces protection for every application.')
        if input(f'Type {word} FIREWALL: ').strip()!=f'{word} FIREWALL': print('Cancelled.'); continue
        if system=='Windows': cmd=toggle+['on' if enabling else 'off']
        elif system=='Linux': cmd=toggle+['--force','enable' if enabling else 'disable']
        else: cmd=toggle+(['--setglobalstate','on' if enabling else 'off'])
        result=_aq_host_run(cmd,timeout=20)
        if result:
            print((result.stdout or result.stderr or f'Exit code {result.returncode}')[-4000:])
            if result.returncode: print('OS refused the change. No privilege escalation was attempted.')
        else: print('Firewall command unavailable.')


def startup_manager_app():
    """Inspect real per-user startup entries and safely open their configuration directory."""
    system=platform.system()
    home=Path.home()
    paths=[]
    if system=='Windows':
        try:
            import winreg
            for hive,label in ((winreg.HKEY_CURRENT_USER,'HKCU Run'),):
                for sub in (r'Software\Microsoft\Windows\CurrentVersion\Run',r'Software\Microsoft\Windows\CurrentVersion\RunOnce'):
                    try:
                        with winreg.OpenKey(hive,sub) as key:
                            i=0
                            while True:
                                try: name,value,kind=winreg.EnumValue(key,i); paths.append((label+'\\'+sub,name,str(value))) ; i+=1
                                except OSError: break
                    except OSError: pass
        except ImportError: print('Windows registry API unavailable.')
        folder=Path(os.environ.get('APPDATA',str(home/'AppData'/'Roaming')))/'Microsoft/Windows/Start Menu/Programs/Startup'
    elif system=='Linux':
        folder=home/'.config/autostart'
        for base in (folder,home/'.local/share/applications'):
            if base.is_dir():
                for item in sorted(base.glob('*.desktop')): paths.append((str(base),item.name,item.read_text(encoding='utf-8',errors='replace')[:1000].replace('\n',' | ')))
        result=_aq_host_run(['systemctl','--user','list-unit-files','--state=enabled','--no-pager'],timeout=15)
        if result and result.returncode==0: print('\nEnabled systemd user units:\n'+result.stdout[-5000:])
    elif system=='Darwin':
        folder=home/'Library/LaunchAgents'
        if folder.is_dir():
            for item in sorted(folder.glob('*.plist')): paths.append((str(folder),item.name,'LaunchAgent plist'))
    else: print('Startup inventory unsupported.'); return
    print(f'\nDetected user startup entries ({len(paths)}):')
    for i,(where,name,value) in enumerate(paths[:150],1): print(f'{i:3}. {name}\n     {where}\n     {value[:300]}')
    if len(paths)>150: print(f'… {len(paths)-150} more entries omitted')
    print(f'\nStartup folder: {folder}')
    print('1 Refresh | 2 Open startup folder | 3 Create AirQuantinum startup entry | 4 Remove AirQuantinum startup entry | 0 Back')
    choice=input('Select: ').strip()
    if choice in {'','0','1'}:
        if choice=='1': return startup_manager_app()
        return
    if choice=='2':
        if system=='Windows': cmd=['explorer.exe',str(folder)]
        elif system=='Darwin': cmd=['open',str(folder)]
        else: cmd=['xdg-open',str(folder)]
        result=_aq_host_run(cmd,timeout=8); print('Folder-open request sent.' if result and result.returncode==0 else 'Could not open folder.')
        return
    if choice in {'3','4'}:
        # Use the dedicated installer/remover, which owns only its own entry.
        host_startup_integration_app(); return
    print('Choose 0–4.')


def registry_editor_app():
    """Replace pretend registry edits with a safe, read-only Windows registry browser."""
    if platform.system()!='Windows':
        print('The Windows registry does not exist on this OS. No fake registry is shown.')
        print('For cross-platform app preferences, use AirQuantinum Settings.'); return
    try: import winreg
    except ImportError: print('Python winreg module unavailable.'); return
    roots=[('HKCU',winreg.HKEY_CURRENT_USER),('HKLM',winreg.HKEY_LOCAL_MACHINE),('HKCR',winreg.HKEY_CLASSES_ROOT),('HKU',winreg.HKEY_USERS)]
    while True:
        print('\nWINDOWS REGISTRY BROWSER — read-only')
        for i,(name,_) in enumerate(roots,1): print(f'{i}. {name}')
        print('0 Back')
        raw=input('Hive: ').strip()
        if raw in {'','0'}: return
        try: hive=roots[int(raw)-1][1]
        except (ValueError,IndexError): print('Invalid hive.'); continue
        keypath=input('Subkey path (blank = hive root): ').strip().strip('\\')
        if any(part=='..' for part in keypath.split('\\')): print('Parent traversal refused.'); continue
        try:
            with winreg.OpenKey(hive,keypath,0,winreg.KEY_READ) as key:
                i=0; shown=0
                while shown<200:
                    try:
                        name,value,kind=winreg.EnumValue(key,i); print(f'{name or "(Default)"} = {str(value)[:300]} [type {kind}]'); i+=1; shown+=1
                    except OSError: break
                print(f'Values shown: {shown}')
                i=0; shown=0
                while shown<100:
                    try: print('Subkey:',winreg.EnumKey(key,i)); i+=1; shown+=1
                    except OSError: break
        except OSError as exc: print('Registry read failed:',exc)

if __name__ == "__main__":
    _aq_boot()
    if len(sys.argv)>1 and sys.argv[1] == "--productivity":
        aqp_app_menu()
        raise SystemExit(0)
    if len(sys.argv)>1 and sys.argv[1] in ("--bios","--loader","--recovery"):
        {"--bios":lambda:aq_module_menu("bios"),"--loader":aq_loader,"--recovery":aq_recovery}[sys.argv[1]]()
        raise SystemExit(0)
    add_log("INFO", "System boot initiated [3018]")
    add_log("INFO", f"AirQuantinum UI v{VERSION or "???"} - {CODENAME or "???"}")# type:ignore
    starts = 0 
    # Цикл перезапуска вместо рекурсии
    while True:
        try:
            starts += 1
            main()
            break  # штатный выход
        except RestartSignal:
            continue  # перезапуск
        except SystemExit:
            break
        except Exception as e:
            print(f"{RED_TEXT}Fatal error in main loop: {e}{RESET}")
            print(f"{RED_TEXT}--------------------------------------------{RESET}")
            print(f"{RED_TEXT}Traceback:{RESET}")
            print(traceback.format_exc())
            print(f"{RED_TEXT}--------------------------------------------{RESET}")
            print(f"{RED_TEXT}AirQuantinum can not start. Please report this error to the developers.")
            time.sleep(10)
            print(f"{RED_TEXT}Trying again... {RESET}")
            print(f"{RED_TEXT}Total attempts: {starts} {RESET}")
            time.sleep(1)
'''








'''
