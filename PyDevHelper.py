#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PyDevHelper - כלי עזר למפתחי פייתון
מפתח: ישראל אמיתי
"""

import sys
import os
import re
import json
import ssl
import socket
import platform
import subprocess
import urllib.request
import urllib.error
import tempfile
from pathlib import Path
from datetime import datetime

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QCheckBox, QProgressBar, QTextEdit,
    QFileDialog, QDialog, QScrollArea, QFrame, QLineEdit,
    QDialogButtonBox, QMessageBox, QSizePolicy, QStackedWidget,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QUrl
from PyQt6.QtGui import QFont, QCursor, QDesktopServices

# ─── קבועים ───────────────────────────────────────────────────────────────────

APP_DIR = (
    Path(sys.executable).parent
    if getattr(sys, "frozen", False)
    else Path(__file__).parent
)
OFFLINE_DIR = APP_DIR / "packages"
REPORTS_DIR = APP_DIR / "reports"

# UPX: חפש בתיקיית upx\ ליד הכלי, ואם לא — ישירות ליד הכלי
def _find_upx_dir():
    candidates = [
        APP_DIR / "upx",       # תיקיית upx\ ליד הכלי (מומלץ)
        APP_DIR,               # ישירות ליד הכלי
    ]
    for c in candidates:
        if (c / "upx.exe").exists() or (c / "upx").exists():
            return c
    return APP_DIR / "upx"    # fallback — מיקום ברירת מחדל

UPX_DIR = _find_upx_dir()
VERSION     = "8.0.0"
DEVELOPER   = "ישראל אמיתי"
DEV_URL     = (
    "https://mitmachim.top/user/"
    "%D7%99%D7%A9%D7%A8%D7%90%D7%9C-%D7%90%D7%9E%D7%99%D7%AA%D7%99"
)

# ─── רשימת חבילות ─────────────────────────────────────────────────────────────

PACKAGES = [
    # מדע נתונים
    ("pandas",                  "מדע נתונים",      "ניתוח נתונים טבלאיים"),
    ("numpy",                   "מדע נתונים",      "חישובים וקטוריים ומטריצות"),
    ("polars",                  "מדע נתונים",      "טבלאות נתונים מהירות"),
    ("scipy",                   "מדע נתונים",      "מדע והנדסה מתקדמים"),
    ("dask",                    "מדע נתונים",      "עיבוד מקבילי לנתונים גדולים"),
    ("statsmodels",             "מדע נתונים",      "ניתוח סטטיסטי"),
    ("sympy",                   "מדע נתונים",      "מתמטיקה סימבולית"),
    ("astral",                  "אסטרונומיה",      "חישובי שמש וירח"),
    ("pymeeus",                 "אסטרונומיה",      "אלגוריתמים אסטרונומיים"),
    ("convertdate",             "כלי עזר",         "המרת לוחות שנה"),
    # בינה מלאכותית
    ("scikit-learn",            "בינה מלאכותית",   "למידת מכונה קלאסית"),
    ("torch",                   "בינה מלאכותית",   "למידה עמוקה"),
    ("tensorflow",              "בינה מלאכותית",   "פלטפורמת בינה מלאכותית"),
    ("keras",                   "בינה מלאכותית",   "ממשק לרשתות נוירונים"),
    ("transformers",            "בינה מלאכותית",   "מודלי שפה מתקדמים"),
    ("langchain",               "בינה מלאכותית",   "בניית אפליקציות מבוססות מודל שפה"),
    ("openai",                  "בינה מלאכותית",   "ממשק רשמי לשירותי אופן אי.אי"),
    ("nltk",                    "עיבוד שפה",       "עיבוד שפה טבעית"),
    ("spacy",                   "עיבוד שפה",       "עיבוד שפה מתקדם ומהיר"),
    ("google-api-python-client","גוגל",            "שירותי ממשק גוגל"),
    ("google-auth",             "גוגל",            "אימות והרשאות גוגל"),
    ("oauthlib",                "אבטחה",           "אימות אוּאות"),
    # אתרים ו-APIs
    ("django",                  "אתרים ו-APIs",    "מסגרת עבודה מלאה"),
    ("flask",                   "אתרים ו-APIs",    "מיקרו-מסגרת גמישה"),
    ("fastapi",                 "אתרים ו-APIs",    "ממשקים מהירים עם הקלדות"),
    ("tornado",                 "אתרים ו-APIs",    "שרת אסינכרוני"),
    ("sanic",                   "אתרים ו-APIs",    "שרת מהיר אסינכרוני"),
    ("strawberry-graphql",      "אתרים ו-APIs",    "גרף-קיואל מודרני"),
    ("gunicorn",                "אתרים ו-APIs",    "שרת ייצור לינוקס"),
    ("uvicorn",                 "אתרים ו-APIs",    "שרת אסינכרוני מהיר"),
    ("aiohttp",                 "אתרים ו-APIs",    "בקשות ושרת אסינכרוני"),
    # אוטומציה
    ("requests",                "אוטומציה",        "בקשות רשת פשוטות ונוחות"),
    ("beautifulsoup4",          "אוטומציה",        "חילוץ נתונים מדפי אינטרנט"),
    ("selenium",                "אוטומציה",        "אוטומציה של דפדפן"),
    ("playwright",              "אוטומציה",        "אוטומציה מודרנית של דפדפן"),
    ("scrapy",                  "אוטומציה",        "מסגרת לסריקת אתרים"),
    ("httpx",                   "אוטומציה",        "בקשות רשת אסינכרוניות"),
    ("schedule",                "אוטומציה",        "תזמון משימות"),
    ("pyautogui",               "אוטומציה",        "שליטה בעכבר ומקלדת"),
    # ויזואליזציה
    ("matplotlib",              "ויזואליזציה",     "גרפים ודיאגרמות"),
    ("seaborn",                 "ויזואליזציה",     "גרפים סטטיסטיים מעוצבים"),
    ("plotly",                  "ויזואליזציה",     "גרפים אינטראקטיביים"),
    ("bokeh",                   "ויזואליזציה",     "ויזואליזציה לנתונים גדולים"),
    ("streamlit",               "ויזואליזציה",     "אפליקציות נתונים מהירות"),
    # ממשק משתמש
    ("pyqt6",                   "ממשק משתמש",      "ממשק גרפי מתקדם"),
    ("pyqt5",                   "ממשק משתמש",      "ממשק גרפי גרסה ישנה"),
    ("pyside6",                 "ממשק משתמש",      "ממשק גרפי רשמי"),
    ("tkinterdnd2",             "ממשק משתמש",      "גרירה והשלכה לטיקינטר"),
    ("pystray",                 "ממשק משתמש",      "אייקון בשורת המשימות"),
    ("kivy",                    "ממשק משתמש",      "אפליקציות חוצות פלטפורמות"),
    ("customtkinter",           "ממשק משתמש",      "טיקינטר מעוצב ומודרני"),
    # בסיסי נתונים
    ("sqlalchemy",              "בסיסי נתונים",    "מיפוי עצמים-יחסים מוביל"),
    ("peewee",                  "בסיסי נתונים",    "מיפוי עצמים-יחסים קטן"),
    ("redis",                   "בסיסי נתונים",    "מאגר נתונים מהיר בזיכרון"),
    ("pymongo",                 "בסיסי נתונים",    "ממשק למסד נתונים מונגו"),
    ("motor",                   "בסיסי נתונים",    "מונגו אסינכרוני"),
    ("tortoise-orm",            "בסיסי נתונים",    "מיפוי עצמים-יחסים אסינכרוני"),
    ("sqlmodel",                "בסיסי נתונים",    "מיפוי מודרני עם הקלדות"),
    ("alembic",                 "בסיסי נתונים",    "מיגרציות למסד נתונים"),
    # מדיה ומסמכים
    ("pillow",                  "מדיה",            "עריכה ועיבוד תמונות"),
    ("pymupdf",                 "מסמכים",          "עיבוד קובצי פי.די.אף מהיר"),
    ("pypdf2",                  "מסמכים",          "קריאה וכתיבת פי.די.אף"),
    ("opencv-python",           "מדיה",            "ראייה ממוחשבת ועיבוד וידאו"),
    ("moviepy",                 "מדיה",            "עריכת וידאו"),
    ("librosa",                 "מדיה",            "ניתוח ועיבוד אודיו"),
    ("pydub",                   "מדיה",            "מניפולציה של קבצי קול"),
    ("pygame",                  "משחקים",          "פיתוח משחקי דו-מימד"),
    ("piexif",                  "מדיה",            "עריכת נתוני אקסיף בתמונות"),
    ("pyttsx3",                 "מדיה",            "המרת טקסט לדיבור"),
    ("python-docx",             "מסמכים",          "יצירה ועריכת מסמכי וורד"),
    ("openpyxl",                "מסמכים",          "קריאה וכתיבת קבצי אקסל"),
    # אבטחה ורשתות
    ("scapy",                   "אבטחה",           "ניתוח ויצירת חבילות רשת"),
    ("cryptography",            "אבטחה",           "הצפנה ופענוח"),
    ("pyjwt",                   "אבטחה",           "אסימוני אימות"),
    ("paramiko",                "אבטחה",           "חיבור מרחוק מאובטח"),
    ("certifi",                 "רשתות",           "תעודות אבטחה"),
    ("urllib3",                 "רשתות",           "לקוח רשת"),
    ("pefile",                  "כלי מערכת",       "ניתוח קובצי הרצה"),
    # בדיקות ואיכות
    ("pytest",                  "בדיקות",          "מסגרת בדיקות מובילה"),
    ("tox",                     "בדיקות",          "ניהול בדיקות"),
    ("locust",                  "בדיקות",          "בדיקות עומסים"),
    ("black",                   "איכות קוד",       "עיצוב קוד אוטומטי"),
    ("flake8",                  "איכות קוד",       "בדיקת סגנון קוד"),
    ("pylint",                  "איכות קוד",       "בדיקת תקינות קוד"),
    ("mypy",                    "איכות קוד",       "בדיקת טיפוסים סטטית"),
    ("isort",                   "איכות קוד",       "מיון שורות ייבוא"),
    # כלי מערכת
    ("pywin32",                 "Windows",         "גישה לממשק מערכת וינדוס"),
    ("psutil",                  "כלי מערכת",       "ניטור משאבי מערכת"),
    ("pyinstaller",             "כלי מערכת",       "הפיכת סקריפט לקובץ הרצה"),
    ("pynput",                  "כלי מערכת",       "שליטה במקלדת ועכבר"),
    ("click",                   "CLI",             "ממשקי שורת פקודה"),
    ("typer",                   "CLI",             "ממשקי שורת פקודה עם הקלדות"),
    ("loguru",                  "כלי מערכת",       "ניהול לוגים נוח"),
    ("python-dotenv",           "כלי מערכת",       "ניהול משתני סביבה"),
    ("rich",                    "CLI",             "תצוגה עשירה בטרמינל"),
    ("tqdm",                    "כלי עזר",         "פסי התקדמות"),
    ("colorama",                "CLI",             "צבעים בטרמינל וינדוס"),
    ("pydantic",                "כלי עזר",         "ולידציה ועיצוב נתונים"),
    ("arrow",                   "כלי עזר",         "תאריכים ושעות נוח"),
    ("packaging",               "כלי עזר",         "ניהול גרסאות חבילות"),
    ("setuptools",              "כלי עזר",         "כלי התקנה"),
    ("virtualenv",              "כלי עזר",         "ניהול סביבות וירטואליות"),
    ("wheel",                   "כלי עזר",         "בניית חבילות"),
    ("twine",                   "כלי עזר",         "פרסום חבילות"),
    ("winshell",                "Windows",         "עבודה עם ממשק המעטפת"),
    ("send2trash",              "כלי עזר",         "שליחת קבצים לאשפה"),
    ("pyperclip",               "כלי עזר",         "גישה ללוח הגזרים"),
    ("keyboard",                "כלי מערכת",       "האזנה לאירועי מקלדת"),
    ("qrcode",                  "כלי עזר",         "יצירת קודי תגובה מהירה"),
    ("faker",                   "כלי עזר",         "יצירת נתוני דמה"),
    ("tabulate",                "כלי עזר",         "הדפסת טבלאות מעוצבות"),
]

# ─── צבעים ────────────────────────────────────────────────────────────────────

C = {
    "bg":       "#F0F2F5",
    "sidebar":  "#1E2A3A",
    "sid_sel":  "#2563EB",
    "sid_hov":  "#2D3E50",
    "card":     "#FFFFFF",
    "border":   "#DDE1E7",
    "text":     "#1A202C",
    "muted":    "#64748B",
    "ok_bg":    "#D1FAE5", "ok_fg":   "#065F46",
    "warn_bg":  "#FEF3C7", "warn_fg": "#92400E",
    "err_bg":   "#FEE2E2", "err_fg":  "#991B1B",
    "info_bg":  "#DBEAFE", "info_fg": "#1E40AF",
    "accent":   "#2563EB",
    "acc_hov":  "#1D4ED8",
}

APP_STYLE = f"""
QMainWindow, QWidget {{
    background-color:{C['bg']};
    color:{C['text']};
    font-family:'Segoe UI',Arial,sans-serif;
    font-size:13px;
}}
QScrollArea {{ border:none; background:transparent; }}
QScrollArea > QWidget > QWidget {{ background:transparent; }}
QScrollBar:vertical {{
    background:{C['border']}; width:6px; border-radius:3px;
}}
QScrollBar::handle:vertical {{
    background:#94A3B8; border-radius:3px; min-height:20px;
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height:0; }}
QLineEdit {{
    background:white; border:1px solid {C['border']};
    border-radius:6px; padding:6px 10px;
}}
QLineEdit:focus {{ border-color:{C['accent']}; }}
QTextEdit {{
    background:white; border:1px solid {C['border']};
    border-radius:6px; padding:8px;
    font-family:Consolas,monospace; font-size:12px;
}}
QProgressBar {{
    background:{C['border']}; border:none;
    border-radius:4px; height:8px;
}}
QProgressBar::chunk {{ background:{C['accent']}; border-radius:4px; }}
QCheckBox {{ spacing:8px; background:transparent; }}
QCheckBox::indicator {{
    width:16px; height:16px;
    border:2px solid {C['border']}; border-radius:4px; background:white;
}}
QCheckBox::indicator:checked {{
    background:{C['accent']}; border-color:{C['accent']};
}}
QToolTip {{
    background:#1E2A3A; color:white;
    border:none; border-radius:6px;
    padding:8px 12px; font-size:12px;
}}
"""

# ─── פונקציות עזר ─────────────────────────────────────────────────────────────

def run_hidden(cmd, cwd=None, timeout=300):
    """הרץ פקודה ללא חלון שחור — תואם Windows ולינוקס"""
    try:
        kw = {}
        if sys.platform == "win32":
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            si.wShowWindow = 0          # SW_HIDE
            kw["startupinfo"] = si
        return subprocess.run(
            cmd, capture_output=True,
            text=True, encoding="utf-8", errors="replace",
            cwd=cwd, timeout=timeout, **kw,
        )
    except Exception:
        return None

def get_python_exe():
    """
    החזר את נתיב מפרש Python הנכון.
    ב-EXE מקומפל (PyInstaller), sys.executable הוא ה-EXE עצמו —
    ולכן יש לחפש את python.exe ב-PATH.
    """
    if not getattr(sys, "frozen", False):
        return sys.executable          # סקריפט רגיל — תמיד נכון
    # ── EXE מקומפל: חפש python ב-PATH ──
    import shutil
    for name in ("python", "python3"):
        found = shutil.which(name)
        if found and Path(found).is_file():
            return found
    # נסה מיקומים קבועים נפוצים ב-Windows
    common = [
        r"C:\Python313\python.exe",
        r"C:\Python312\python.exe",
        r"C:\Python311\python.exe",
        r"C:\Python310\python.exe",
        r"C:\Python39\python.exe",
        r"C:\Users\{}\AppData\Local\Programs\Python\Python313\python.exe".format(
            os.environ.get("USERNAME", "")),
        r"C:\Users\{}\AppData\Local\Programs\Python\Python312\python.exe".format(
            os.environ.get("USERNAME", "")),
        r"C:\Users\{}\AppData\Local\Programs\Python\Python311\python.exe".format(
            os.environ.get("USERNAME", "")),
    ]
    for p in common:
        if Path(p).is_file():
            return p
    return "python"    # fallback אחרון

def check_network():
    """בדיקת רשת מהירה ואמינה דרך DNS"""
    for host, port in [("8.8.8.8", 53), ("1.1.1.1", 53)]:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(3)
            s.connect((host, port))
            s.close()
            return True
        except Exception:
            continue
    return False

def get_installed_packages():
    r = run_hidden([get_python_exe(), "-m", "pip", "list", "--format=json"])
    if r and r.returncode == 0:
        try:
            return {p["name"].lower().replace("_", "-"): p["version"]
                    for p in json.loads(r.stdout)}
        except Exception:
            pass
    return {}

def get_python_version():
    v = sys.version_info
    return f"{v.major}.{v.minor}.{v.micro}"

def get_imports_from_file(filepath):
    imports = set()
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        for m in re.finditer(r"^import\s+([\w, ]+)", content, re.MULTILINE):
            for mod in m.group(1).split(","):
                imports.add(mod.strip().split()[0].split(".")[0])
        for m in re.finditer(r"^from\s+([\w.]+)\s+import", content, re.MULTILINE):
            imports.add(m.group(1).split(".")[0])
    except Exception:
        pass
    mapping = {
        "cv2": "opencv-python", "PIL": "pillow",
        "bs4": "beautifulsoup4", "sklearn": "scikit-learn",
        "yaml": "pyyaml", "dotenv": "python-dotenv",
        "jwt": "pyjwt", "fitz": "pymupdf",
        "win32api": "pywin32", "win32con": "pywin32",
        "win32gui": "pywin32", "pywintypes": "pywin32",
        "pkg_resources": "setuptools",
        "docx": "python-docx", "pptx": "python-pptx",
    }
    stdlib = {
        "sys","os","re","io","json","math","time","copy","enum","abc","ast",
        "csv","cmd","dis","gc","queue","random","signal","stat","string",
        "struct","subprocess","tempfile","textwrap","threading","traceback",
        "typing","unittest","urllib","uuid","warnings","weakref","xml",
        "zipfile","zlib","hashlib","hmac","http","email","html","ftplib",
        "getpass","glob","shutil","socket","ssl","base64","binascii",
        "calendar","cmath","collections","contextlib","dataclasses",
        "datetime","decimal","difflib","fnmatch","fractions","functools",
        "gzip","heapq","inspect","itertools","keyword","locale","logging",
        "multiprocessing","operator","pathlib","pickle","platform","pprint",
        "sqlite3","statistics","tkinter","types","unicodedata","builtins",
        "argparse","configparser","secrets","site","sysconfig","importlib",
        "ctypes","ssl","socket",
    }
    result = set()
    for imp in imports:
        if not imp or imp.startswith("_") or imp in stdlib:
            continue
        result.add(mapping.get(imp, imp.lower().replace("_", "-")))
    return sorted(result)

def save_report(action, ok_list, fail_list):
    REPORTS_DIR.mkdir(exist_ok=True)
    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = REPORTS_DIR / f"report_{action}_{ts}.txt"
    path.write_text(
        "\n".join([
            f'דו"ח: {action}',
            f"תאריך: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            "", "✓ הצליח:", *[f"  {p}" for p in ok_list],
            "", "✗ נכשל:",  *[f"  {p}" for p in fail_list],
        ]),
        encoding="utf-8",
    )
    return str(path)

def read_pkg_file(path):
    try:
        if path.lower().endswith((".xlsx", ".xls")):
            import openpyxl
            wb = openpyxl.load_workbook(path)
            return [str(r[0].value).strip()
                    for r in wb.active.iter_rows()
                    if r[0].value and str(r[0].value).strip()]
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return [ln.strip() for ln in f
                    if ln.strip() and not ln.startswith("#")]
    except ImportError:
        return None
    except Exception:
        return []

# ─── Workers — UI updates only via signals ────────────────────────────────────

class NetCheckWorker(QThread):
    result = pyqtSignal(bool)
    def run(self):
        self.result.emit(check_network())

class ListPkgsWorker(QThread):
    result = pyqtSignal(dict)
    def run(self):
        self.result.emit(get_installed_packages())

class Worker(QThread):
    progress = pyqtSignal(int)
    status   = pyqtSignal(str)
    log_line = pyqtSignal(str)
    finished = pyqtSignal(bool, str)

    def __init__(self, task, **kw):
        super().__init__()
        self.task  = task
        self.kw    = kw
        self._stop = False

    def stop(self):
        self._stop = True

    def run(self):
        try:
            getattr(self, f"_task_{self.task}")()
        except Exception as ex:
            self.finished.emit(False, str(ex))

    # ── install online ─────────────────────────────────────────────────────────
    def _task_install_online(self):
        packages  = self.kw.get("packages", [])
        overwrite = self.kw.get("overwrite", True)
        total = len(packages)
        if not total:
            self.finished.emit(True, "לא נבחרו חבילות"); return
        ok_l, fail_l = [], []
        for i, pkg in enumerate(packages):
            if self._stop: break
            self.status.emit(f"מתקין: {pkg}  ({i+1}/{total})")
            self.progress.emit(int(i / total * 100))
            cmd = [get_python_exe(), "-m", "pip", "install"]
            if overwrite:
                # המשתמש בחר "לדרוס" — ודא שהגרסה האחרונה מותקנת
                cmd.append("--upgrade")
            # אם לא לדרוס ("לדלג") — pip מדלג על חבילות שכבר מותקנות
            cmd.append(pkg)
            r = run_hidden(cmd, timeout=300)
            if r and r.returncode == 0:
                ok_l.append(pkg); self.log_line.emit(f"✓ {pkg}")
            else:
                fail_l.append(pkg)
                self.log_line.emit(f"✗ {pkg}  —  {(r.stderr[:100] if r else '?')}")
        self.progress.emit(100)
        rp = save_report("install_online", ok_l, fail_l)
        self.finished.emit(not fail_l,
            f"הותקנו {len(ok_l)}, נכשלו {len(fail_l)}.\nדו\"ח: {rp}")

    # ── install offline ────────────────────────────────────────────────────────
    def _task_install_offline(self):
        packages = self.kw.get("packages", [])
        pkg_dir  = self.kw.get("pkg_dir", str(OFFLINE_DIR))
        if not Path(pkg_dir).exists():
            self.finished.emit(False, f"תיקייה לא קיימת: {pkg_dir}"); return
        ok_l, fail_l = [], []
        total = len(packages)
        for i, pkg in enumerate(packages):
            if self._stop: break
            self.status.emit(f"מתקין אופליין: {pkg}  ({i+1}/{total})")
            self.progress.emit(int(i / total * 100))
            r = run_hidden(
                [get_python_exe(), "-m", "pip", "install",
                 "--no-index", f"--find-links={pkg_dir}", pkg],
                timeout=120,
            )
            if r and r.returncode == 0:
                ok_l.append(pkg); self.log_line.emit(f"✓ {pkg}")
            else:
                fail_l.append(pkg); self.log_line.emit(f"✗ {pkg}")
        self.progress.emit(100)
        self.finished.emit(True, f"הותקנו {len(ok_l)}, נכשלו {len(fail_l)}.")

    # ── download ───────────────────────────────────────────────────────────────
    def _task_download(self):
        packages = self.kw.get("packages", [])
        dest     = self.kw.get("dest_dir", str(OFFLINE_DIR))
        Path(dest).mkdir(parents=True, exist_ok=True)
        ok_l, fail_l = [], []
        total = len(packages)
        for i, pkg in enumerate(packages):
            if self._stop: break
            self.status.emit(f"מוריד: {pkg}  ({i+1}/{total})")
            self.progress.emit(int(i / total * 100))
            r = run_hidden(
                [get_python_exe(), "-m", "pip", "download", pkg, "-d", dest],
                timeout=300,
            )
            if r and r.returncode == 0:
                ok_l.append(pkg); self.log_line.emit(f"✓ {pkg}")
            else:
                fail_l.append(pkg); self.log_line.emit(f"✗ {pkg}")
        self.progress.emit(100)
        rp = save_report("download", ok_l, fail_l)
        self.finished.emit(True, f"הורדו {len(ok_l)}, נכשלו {len(fail_l)}.\nדו\"ח: {rp}")

    # ── remove ─────────────────────────────────────────────────────────────────
    def _task_remove(self):
        packages = self.kw.get("packages", [])
        ok_l, fail_l = [], []
        total = len(packages)
        for i, pkg in enumerate(packages):
            if self._stop: break
            self.status.emit(f"מסיר: {pkg}  ({i+1}/{total})")
            self.progress.emit(int(i / total * 100))
            r = run_hidden(
                [get_python_exe(), "-m", "pip", "uninstall", "-y", pkg],
                timeout=60,
            )
            if r and r.returncode == 0:
                ok_l.append(pkg); self.log_line.emit(f"✓ {pkg} הוסר")
            else:
                fail_l.append(pkg); self.log_line.emit(f"✗ {pkg}")
        self.progress.emit(100)
        self.finished.emit(True, f"הוסרו {len(ok_l)}, נכשלו {len(fail_l)}.")

    # ── compile ────────────────────────────────────────────────────────────────
    def _task_compile(self):
        script = self.kw.get("script", "")
        cmd    = self.kw.get("cmd", [])
        if not cmd or not script:
            self.finished.emit(False, "פקודת קמפול חסרה"); return

        self.status.emit("מקמפל...")
        self.progress.emit(10)
        self.log_line.emit("פקודה: " + " ".join(str(c) for c in cmd))

        # ── בדוק ש-PyInstaller מותקן ──────────────────────────────────────────
        py_exe = cmd[0]
        chk = run_hidden([py_exe, "-m", "PyInstaller", "--version"], timeout=20)
        if not chk or chk.returncode != 0:
            self.finished.emit(False,
                "PyInstaller לא מותקן.\n"
                "הרץ: pip install pyinstaller\n"
                "ואז נסה שוב.")
            return

        self.log_line.emit(f"PyInstaller {chk.stdout.strip()} — מוצא")
        self.progress.emit(20)

        # ── הרץ קמפול עם stdout+stderr גלויים ────────────────────────────────
        cwd = str(Path(script).parent)
        try:
            kw = {}
            if sys.platform == "win32":
                si = subprocess.STARTUPINFO()
                si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                si.wShowWindow = 0
                kw["startupinfo"] = si

            proc = subprocess.Popen(
                [str(c) for c in cmd],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
                cwd=cwd, **kw,
            )
            output_lines = []
            for line in proc.stdout:
                line = line.rstrip()
                if line:
                    output_lines.append(line)
                    self.log_line.emit(line)
                    # עדכן התקדמות על פי שלבים ידועים של PyInstaller
                    if "Analysing" in line or "Analysis" in line:
                        self.progress.emit(30)
                    elif "PKG-00" in line or "Building PKG" in line:
                        self.progress.emit(50)
                    elif "Building EXE" in line or "COLLECT" in line:
                        self.progress.emit(70)
                    elif "successfully" in line.lower() or "completed" in line.lower():
                        self.progress.emit(90)
            proc.wait(timeout=600)
            ret = proc.returncode
        except subprocess.TimeoutExpired:
            proc.kill()
            self.finished.emit(False, "הקמפול נמשך יותר מ-10 דקות ובוטל."); return
        except Exception as e:
            self.finished.emit(False, f"שגיאה בהרצת PyInstaller:\n{e}"); return

        self.progress.emit(100)

        # ── בדוק אם קובץ ה-EXE נוצר ─────────────────────────────────────────
        script_name = Path(script).stem
        dist_dir    = Path(cwd) / "dist"
        exe_file    = dist_dir / f"{script_name}.exe"

        if ret == 0 and exe_file.exists():
            size_mb = exe_file.stat().st_size / 1_048_576
            self.log_line.emit(f"✓ קובץ EXE נוצר: {exe_file}  ({size_mb:.1f} MB)")
            self.finished.emit(True,
                f"הקובץ קומפל בהצלחה!\n\n"
                f"נמצא ב:\n{exe_file}\n\n"
                f"גודל: {size_mb:.1f} MB")
        elif ret == 0:
            self.finished.emit(True,
                f"PyInstaller דיווח על הצלחה.\n"
                f"חפש את הקובץ בתיקיית dist:\n{dist_dir}")
        else:
            last_lines = "\n".join(output_lines[-15:])
            self.finished.emit(False,
                f"קימפול נכשל (קוד {ret}).\n\n"
                f"פלט אחרון:\n{last_lines}")

    # ── update offline ─────────────────────────────────────────────────────────
    def _task_update_offline(self):
        """
        בדיקת עדכונים לחבילות בתיקיית האופליין:
        1. צור venv זמני
        2. התקן את כל החבילות מהתיקייה
        3. בדוק מה מיושן ברשת
        4. הורד גרסאות מעודכנות
        5. מחק קבצים ישנים
        """
        pkg_dir  = self.kw.get("pkg_dir", str(OFFLINE_DIR))
        pkg_path = Path(pkg_dir)

        self.status.emit("סורק תיקייה...")
        self.progress.emit(5)

        if not pkg_path.exists():
            self.finished.emit(False, "תיקיית החבילות לא נמצאה"); return

        whl_files = list(pkg_path.glob("*.whl")) + list(pkg_path.glob("*.tar.gz"))
        if not whl_files:
            self.finished.emit(True, "התיקייה ריקה — אין חבילות לבדיקה"); return

        self.log_line.emit(f"נמצאו {len(whl_files)} קבצי חבילות")
        py_exe = get_python_exe()

        with tempfile.TemporaryDirectory() as tmp:
            venv_dir = Path(tmp) / "venv"

            # שלב 1: venv
            self.log_line.emit("▶ שלב 1: יוצר סביבה וירטואלית זמנית...")
            self.progress.emit(10)
            r = run_hidden([py_exe, "-m", "venv", str(venv_dir)], timeout=90)
            if not r or r.returncode != 0:
                self.finished.emit(False,
                    "לא ניתן ליצור venv.\n"
                    "ודא שפייתון מותקן ונמצא ב-PATH."); return

            pip_exe = str(venv_dir / "Scripts" / "pip.exe")
            if not Path(pip_exe).exists():
                pip_exe = str(venv_dir / "bin" / "pip")

            # שלב 2: התקן מהתיקייה
            self.log_line.emit("▶ שלב 2: מתקין חבילות לסביבה הזמנית...")
            self.progress.emit(20)
            # אסוף שמות חבילות ייחודיים מתוך שמות הקבצים
            pkg_names = set()
            for f in whl_files:
                # שם חבילה הוא החלק עד המקף הראשון ב-wheel
                parts = f.stem.split("-")
                if parts:
                    pkg_names.add(parts[0].replace("_", "-").lower())

            if pkg_names:
                r2 = run_hidden(
                    [pip_exe, "install", "--no-index",
                     f"--find-links={pkg_dir}", "--upgrade",
                     *pkg_names],
                    timeout=300,
                )
                self.log_line.emit(
                    f"  הותקנו {len(pkg_names)} חבילות"
                    if (r2 and r2.returncode == 0)
                    else "  חלק מהחבילות לא הותקנו (ממשיך)"
                )

            # שלב 3: בדוק מה מיושן
            self.log_line.emit("▶ שלב 3: בודק עדכונים זמינים ברשת...")
            self.progress.emit(50)
            r3 = run_hidden(
                [pip_exe, "list", "--outdated", "--format=json"],
                timeout=120,
            )
            outdated = []
            if r3 and r3.stdout.strip():
                try:
                    outdated = json.loads(r3.stdout)
                except Exception:
                    pass

            if not outdated:
                self.progress.emit(100)
                self.finished.emit(True, "✅ כל החבילות בתיקייה מעודכנות!"); return

            self.log_line.emit(f"  נמצאו {len(outdated)} חבילות עם עדכונים:")
            for p in outdated:
                self.log_line.emit(
                    f"  • {p['name']}:  {p.get('version','?')} → {p.get('latest_version','?')}"
                )

            # שלב 4: הורד גרסאות חדשות
            self.log_line.emit("▶ שלב 4: מוריד גרסאות מעודכנות...")
            downloaded = []
            total = len(outdated)
            for i, p in enumerate(outdated):
                if self._stop: break
                name    = p["name"]
                new_ver = p.get("latest_version", "")
                old_ver = p.get("version", "")
                self.status.emit(f"מוריד: {name} {new_ver}  ({i+1}/{total})")
                self.progress.emit(55 + int(i / total * 33))

                r4 = run_hidden(
                    [py_exe, "-m", "pip", "download", name, "-d", pkg_dir],
                    timeout=300,
                )
                if r4 and r4.returncode == 0:
                    downloaded.append((name, old_ver, new_ver))
                    self.log_line.emit(f"  ✓ {name} {new_ver} הורד")
                else:
                    self.log_line.emit(f"  ✗ {name} — הורדה נכשלה")

            # שלב 5: מחק קבצים ישנים
            self.log_line.emit("▶ שלב 5: מוחק קבצים ישנים...")
            self.progress.emit(90)
            deleted = 0
            for name, old_ver, new_ver in downloaded:
                if not old_ver or not new_ver: continue
                name_norm = name.lower().replace("-", "_")
                for f in list(pkg_path.iterdir()):
                    if not f.is_file(): continue
                    fn = f.name.lower()
                    # זהה קבצים של הגרסה הישנה בלבד
                    nm_match = fn.startswith(name_norm) or fn.startswith(name.lower())
                    ver_match = old_ver in fn and new_ver not in fn
                    if nm_match and ver_match:
                        try:
                            f.unlink()
                            deleted += 1
                            self.log_line.emit(f"  🗑 נמחק: {f.name}")
                        except Exception as e:
                            self.log_line.emit(f"  ⚠ לא ניתן למחוק {f.name}: {e}")

        self.progress.emit(100)
        self.finished.emit(
            True,
            f"✅ עדכון הושלם!\n"
            f"עודכנו: {len(downloaded)} חבילות\n"
            f"נמחקו:  {deleted} קבצים ישנים"
        )


# ─── Widget עזר ───────────────────────────────────────────────────────────────

class Card(QFrame):
    """כרטיסיה עם מסגרת ורקע לבן"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background:{C['card']};
                border:1px solid {C['border']};
                border-radius:10px;
            }}
        """)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(8)


class PlainSection(QFrame):
    """רקע לבן ללא קו מסגרת — כמו Card אבל ללא border"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background:{C['card']};
                border:none;
                border-radius:10px;
            }}
        """)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(8)

def make_btn(text, primary=True):
    btn = QPushButton(text)
    btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
    btn.setMinimumHeight(34)
    btn.setFont(QFont("Segoe UI", 12))
    if primary:
        btn.setStyleSheet(f"""
            QPushButton {{
                background:{C['accent']};color:white;border:none;
                border-radius:8px;padding:4px 14px;font-weight:bold;
            }}
            QPushButton:hover    {{ background:{C['acc_hov']}; }}
            QPushButton:disabled {{ background:#94A3B8; }}
        """)
    else:
        btn.setStyleSheet(f"""
            QPushButton {{
                background:white;color:{C['accent']};
                border:2px solid {C['accent']};
                border-radius:8px;padding:4px 14px;font-weight:bold;
            }}
            QPushButton:hover    {{ background:{C['info_bg']}; }}
            QPushButton:disabled {{ color:#94A3B8;border-color:#94A3B8; }}
        """)
    return btn

def make_help_btn(tip):
    btn = QPushButton("?")
    btn.setFixedSize(20, 20)
    btn.setToolTip(tip)
    btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    btn.setCursor(QCursor(Qt.CursorShape.WhatsThisCursor))
    btn.setStyleSheet("""
        QPushButton {
            background:#94A3B8;color:white;
            border-radius:10px;font-size:11px;
            font-weight:bold;border:none;padding:0;
        }
        QPushButton:hover { background:#2563EB; }
    """)
    return btn

class SidebarBtn(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setMinimumHeight(50)
        self.setFont(QFont("Segoe UI", 12))
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self._active = False
        self._repaint()

    def set_active(self, v):
        self._active = v
        self._repaint()

    def _repaint(self):
        if self._active:
            self.setStyleSheet(f"""
                QPushButton {{
                    background:{C['sid_sel']};color:white;border:none;
                    text-align:right;padding-right:14px;font-weight:bold;
                }}
            """)
        else:
            self.setStyleSheet(f"""
                QPushButton {{
                    background:transparent;color:#94A3B8;border:none;
                    text-align:right;padding-right:14px;
                }}
                QPushButton:hover {{ background:{C['sid_hov']};color:white; }}
            """)


# ─── פס סטטוס עליון ───────────────────────────────────────────────────────────

class TopStatusBar(QWidget):
    """פס סטטוס קבוע — גרסת פייתון וחיבור רשת כטקסט בלבד, ללא תיבות"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(36)
        self.setStyleSheet(f"QWidget {{ background:{C['sidebar']}; }}")
        self.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        outer = QHBoxLayout(self)
        outer.setContentsMargins(14, 0, 14, 0)
        outer.setSpacing(0)

        # כפתור רענון — שמאל
        self._btn_ref = QPushButton("🔄")
        self._btn_ref.setFixedSize(30, 26)
        self._btn_ref.setFlat(True)
        self._btn_ref.setToolTip("רענן סטטוס")
        self._btn_ref.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self._btn_ref.setStyleSheet("""
            QPushButton {
                background:transparent;color:#64748B;
                border:1px solid #2D3E50;border-radius:5px;font-size:13px;
            }
            QPushButton:hover { color:white;border-color:#64748B; }
        """)
        self._btn_ref.clicked.connect(self._do_refresh)

        # אזור מרכזי — סדר: רשת | פייתון
        center = QWidget()
        center.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        center.setStyleSheet("background:transparent;")
        cl = QHBoxLayout(center)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(6)

        def _t(txt, color="#94A3B8", bold=False):
            l = QLabel(txt)
            l.setStyleSheet(
                f"color:{color};font-size:12px;"
                f"font-weight:{'bold' if bold else 'normal'};"
                "background:transparent;"
            )
            return l

        # רשת קודם
        cl.addWidget(_t("🌐"))
        cl.addWidget(_t("רשת:"))
        self._net_val = _t("בודק...", "#94A3B8", True)
        cl.addWidget(self._net_val)
        cl.addSpacing(20)
        cl.addWidget(_t("|", "#2D3E50"))
        cl.addSpacing(20)
        # פייתון אחר כך
        cl.addWidget(_t("🐍"))
        cl.addWidget(_t("Python:"))
        self._py_val = _t(get_python_version(), "#4ADE80", True)
        cl.addWidget(self._py_val)

        outer.addWidget(self._btn_ref)
        outer.addStretch(1)
        outer.addWidget(center)
        outer.addStretch(1)
        outer.addSpacing(30)

        self._net_w = None
        # בדיקת רשת אחרי שה-UI מוכן
        QTimer.singleShot(500, self._do_refresh)

    def _do_refresh(self):
        self._py_val.setText(get_python_version())
        self._net_val.setText("בודק...")
        self._net_val.setStyleSheet(
            "color:#94A3B8;font-size:12px;font-weight:bold;background:transparent;"
        )
        self._net_w = NetCheckWorker()
        self._net_w.result.connect(self._on_net)
        self._net_w.start()

    def _on_net(self, ok):
        color = "#4ADE80" if ok else "#F87171"
        text  = "מחובר ✓" if ok else "לא מחובר ✗"
        self._net_val.setText(text)
        self._net_val.setStyleSheet(
            f"color:{color};font-size:12px;font-weight:bold;background:transparent;"
        )

    def is_online(self):
        return "✓" in self._net_val.text()


# ─── דיאלוג בחירת חבילות ──────────────────────────────────────────────────────

class PackageDialog(QDialog):
    def __init__(self, parent, installed=None, offline_dir=None,
                 title="בחר חבילות", preselect=None,
                 packages_override=None, show_offline_status=False,
                 filter_offline=False):
        super().__init__(parent)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setWindowTitle(title)
        self.resize(800, 580)
        self.setMinimumSize(640, 420)
        self.installed           = installed or {}
        self.offline_dir         = offline_dir
        self.preselect           = {p.lower() for p in (preselect or [])}
        self.packages_override   = packages_override
        self.show_offline_status = show_offline_status
        self.filter_offline      = filter_offline  # True = הצג רק חבילות שקיימות בתיקייה
        self.checks  = {}   # name -> QCheckBox
        self._rows   = []   # (type, widget, key)
        self.cat_cbs = {}   # cat_name -> (QCheckBox, [pkg_names])
        self._build()

    def _in_offline(self, name):
        if not self.offline_dir:
            return False
        pd = Path(self.offline_dir)
        if not pd.exists():
            return False
        nm = name.lower().replace("-", "_")
        return any(
            f.stem.lower().replace("-", "_").startswith(nm)
            for f in pd.iterdir() if f.is_file()
        )

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setSpacing(8)

        # Toolbar
        top = QHBoxLayout()
        self._search = QLineEdit()
        self._search.setPlaceholderText("חפש חבילה...")
        self._search.textChanged.connect(self._filter)

        b_all    = make_btn("הכל",   False); b_all.setFixedWidth(76)
        b_none   = make_btn("ביטול", False); b_none.setFixedWidth(76)
        b_uninst = make_btn("חסרות",  False); b_uninst.setFixedWidth(76)
        b_all.setToolTip("סמן את כל החבילות")
        b_none.setToolTip("בטל את כל הסימונים")
        if self.show_offline_status and self.offline_dir:
            b_uninst.setToolTip("סמן חבילות שאינן קיימות בתיקייה האופליין")
        else:
            b_uninst.setToolTip("סמן רק חבילות שאינן מותקנות")
        b_all.clicked.connect(lambda:    self._toggle(True))
        b_none.clicked.connect(lambda:   self._toggle(False))
        b_uninst.clicked.connect(self._select_missing)

        top.addWidget(QLabel("חיפוש:"))
        top.addWidget(self._search, 1)
        top.addSpacing(6)
        top.addWidget(b_uninst)
        top.addWidget(b_all)
        top.addWidget(b_none)
        lay.addLayout(top)

        hint_parts = ["🟢 = מותקן"]
        if self.show_offline_status:
            hint_parts.append("📦 = קיים אופליין")
        hint = QLabel("  ".join(hint_parts))
        hint.setStyleSheet(f"color:{C['muted']};font-size:12px;")
        lay.addWidget(hint)

        # Package list
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        cont = QWidget()
        self._pkg_lay = QVBoxLayout(cont)
        self._pkg_lay.setSpacing(1)
        self._pkg_lay.setContentsMargins(4, 4, 4, 4)
        scroll.setWidget(cont)
        lay.addWidget(scroll)

        # Build source
        if self.packages_override is not None:
            pkg_src = [(n, "רשימה מותאמת", "") for n in self.packages_override]
        else:
            pkg_src = PACKAGES
            # סינון לפי תיקייה רק אם filter_offline=True (לשונית התקנה אופליין)
            if self.offline_dir and self.filter_offline:
                pkg_src = [(n, c, d) for n, c, d in pkg_src
                           if self._in_offline(n)]

        cats = {}
        for name, cat, desc in pkg_src:
            cats.setdefault(cat, []).append((name, desc))

        for cat, pkgs in cats.items():
            if not pkgs:
                continue
            # שורת קטגוריה עם תיבת סימון לבחירת כל הקטגוריה
            cat_row = QWidget()
            cat_row.setStyleSheet(
                f"background:{C['info_bg']};border-radius:4px;"
            )
            cr_lay = QHBoxLayout(cat_row)
            cr_lay.setContentsMargins(6, 3, 6, 3)
            cr_lay.setSpacing(6)
            cat_cb = QCheckBox()
            cat_cb.setTristate(False)
            cat_lbl = QLabel(f"── {cat} ──")
            cat_lbl.setStyleSheet(
                f"color:{C['accent']};font-weight:bold;"
                "font-size:12px;background:transparent;"
            )
            cr_lay.addWidget(cat_cb)
            cr_lay.addWidget(cat_lbl)
            cr_lay.addStretch()
            self.cat_cbs[cat] = (cat_cb, [])
            cat_cb.toggled.connect(lambda v, c=cat: self._toggle_cat(c, v))
            self._pkg_lay.addWidget(cat_row)
            self._rows.append(("cat", cat_row, cat.lower()))

            for name, desc in pkgs:
                # Register package with its category
                if cat in self.cat_cbs:
                    self.cat_cbs[cat][1].append(name)

                row = QWidget()
                rl  = QHBoxLayout(row)
                rl.setContentsMargins(2, 1, 2, 1)
                rl.setSpacing(6)

                cb = QCheckBox()
                cb.setChecked(name.lower() in self.preselect)
                self.checks[name] = cb

                nm_lbl = QLabel(name)
                nm_lbl.setMinimumWidth(150)
                nm_lbl.setMaximumWidth(190)
                nm_lbl.setStyleSheet("font-weight:500;font-size:12px;")

                # desc tight (no stretch) — stretch goes after so desc stays close to badge
                desc_lbl = QLabel(desc if desc else "")
                desc_lbl.setStyleSheet(f"color:{C['muted']};font-size:12px;")

                rl.addWidget(cb)
                rl.addWidget(nm_lbl)

                key = name.lower().replace("_", "-")
                if key in self.installed:
                    badge = QLabel(f"מותקן {self.installed[key]}")
                    badge.setStyleSheet(
                        f"background:{C['ok_bg']};color:{C['ok_fg']};"
                        "border-radius:10px;padding:2px 8px;"
                        "font-size:11px;font-weight:bold;"
                    )
                    rl.addWidget(badge)
                elif self.show_offline_status and self._in_offline(name):
                    badge = QLabel("📦 קיים אופליין")
                    badge.setStyleSheet(
                        f"background:{C['warn_bg']};color:{C['warn_fg']};"
                        "border-radius:10px;padding:2px 8px;"
                        "font-size:11px;font-weight:bold;"
                    )
                    rl.addWidget(badge)

                rl.addWidget(desc_lbl)   # tight — no stretch factor
                rl.addStretch()          # stretch fills leftward in RTL
                self._pkg_lay.addWidget(row)
                self._rows.append(("pkg", row, name.lower()))

        self._pkg_lay.addStretch()

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok |
            QDialogButtonBox.StandardButton.Cancel
        )
        btns.button(QDialogButtonBox.StandardButton.Ok).setText("אישור")
        btns.button(QDialogButtonBox.StandardButton.Cancel).setText("ביטול")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        lay.addWidget(btns)

    def _filter(self, text):
        t = text.lower()
        for kind, widget, key in self._rows:
            widget.setVisible(kind == "cat" or t in key)

    def _toggle(self, v):
        for name, cb in self.checks.items():
            if not cb.parent().isHidden():
                cb.setChecked(v)

    def _select_missing(self):
        """בחר חסרות — תלוי הקשר: לא מותקן / לא קיים אופליין"""
        for name, cb in self.checks.items():
            if cb.parent().isHidden():
                continue
            if self.show_offline_status and self.offline_dir:
                cb.setChecked(not self._in_offline(name))
            else:
                key = name.lower().replace("_", "-")
                cb.setChecked(key not in self.installed)

    def _toggle_cat(self, cat, v):
        """סמן/בטל כל החבילות בקטגוריה"""
        if cat not in self.cat_cbs:
            return
        for name in self.cat_cbs[cat][1]:
            if name in self.checks and not self.checks[name].parent().isHidden():
                self.checks[name].setChecked(v)

    def get_selected(self):
        return [n for n, cb in self.checks.items() if cb.isChecked()]


# ─── מחלקת בסיס לכל לשונית ────────────────────────────────────────────────────

class BaseTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._worker = None

    def _prog_card(self):
        card = PlainSection()
        self._status_lbl = QLabel("מוכן")
        self._status_lbl.setStyleSheet(f"color:{C['muted']};background:transparent;")
        self._progress   = QProgressBar()
        self._progress.setValue(0)
        card.layout().addWidget(self._status_lbl)
        card.layout().addWidget(self._progress)
        return card

    def _make_log(self, h=120):
        t = QTextEdit()
        t.setReadOnly(True)
        t.setMinimumHeight(h)
        t.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        return t

    def _connect_worker(self, log):
        self._worker.progress.connect(self._progress.setValue)
        self._worker.status.connect(self._status_lbl.setText)
        self._worker.log_line.connect(log.append)

    def _stop(self):
        if self._worker:
            self._worker.stop()


# ─── לשונית: התקנה אונליין ────────────────────────────────────────────────────

class OnlineTab(BaseTab):
    def __init__(self):
        super().__init__()
        self._selected  = []
        self._overwrite = True
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(10)

        ac = Card()
        br = QHBoxLayout()
        self._btn_sel  = make_btn("בחר חבילות")
        self._btn_load = make_btn("טען מקובץ", False)
        self._venv_cb  = QCheckBox("סביבה וירטואלית")
        self._btn_inst = make_btn("התקן")
        self._btn_inst.setEnabled(False)
        self._btn_sel.clicked.connect(self._pkg_dlg)
        self._btn_load.clicked.connect(self._load_file)
        self._btn_inst.clicked.connect(self._install)
        for w in [self._btn_sel, self._btn_load, self._venv_cb]:
            br.addWidget(w)
        br.addStretch()
        br.addWidget(self._btn_inst)
        ac.layout().addLayout(br)

        # שדה הקלדה מהירה
        quick_lbl = QLabel("הקלדה/הדבקה מהירה:")
        quick_lbl.setStyleSheet(f"color:{C['muted']};font-size:12px;")
        self._quick_edit = QLineEdit()
        self._quick_edit.setPlaceholderText(
            "הדבק שמות חבילות מופרדות בפסיק או רווח, לדוגמה:  requests flask numpy"
        )
        self._quick_edit.returnPressed.connect(self._quick_install)
        self._quick_edit.textChanged.connect(self._on_quick_changed)
        qr = QHBoxLayout()
        qr.addWidget(quick_lbl)
        qr.addWidget(self._quick_edit, 1)
        ac.layout().addLayout(qr)

        self._sel_lbl = QLabel("לא נבחרו חבילות")
        self._sel_lbl.setStyleSheet(f"color:{C['muted']};font-size:12px;")
        ac.layout().addWidget(self._sel_lbl)
        lay.addWidget(ac)

        lay.addWidget(self._prog_card())
        self._log = self._make_log(150)
        lay.addWidget(self._log)

        bot = QHBoxLayout()
        self._btn_stop = make_btn("עצור", False)
        self._btn_stop.setEnabled(False)
        self._btn_stop.clicked.connect(self._stop)
        bot.addWidget(self._btn_stop)
        bot.addStretch()
        lay.addLayout(bot)

    def _on_quick_changed(self, text):
        """כאשר מקלידים בשדה החופשי — מפעיל כפתור התקן"""
        has_text = bool(text.strip())
        if has_text:
            self._btn_inst.setEnabled(True)
        elif not self._selected:
            self._btn_inst.setEnabled(False)

    def _quick_install(self):
        """התקנה מהירה מהשדה החופשי"""
        text = self._quick_edit.text().strip()
        if not text: return
        import re
        pkgs = [p.strip() for p in re.split(r'[,;\s]+', text) if p.strip()]
        if not pkgs: return
        inst = get_installed_packages()
        self._set_selected(pkgs, inst)
        if self._selected:
            self._install()

    def _pkg_dlg(self):
        inst = get_installed_packages()
        dlg  = PackageDialog(self, installed=inst,
                             title="בחר חבילות להתקנה אונליין")
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self._set_selected(dlg.get_selected(), inst)

    def _load_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "בחר קובץ רשימה", "",
            "קבצי טקסט (*.txt);;Excel (*.xlsx *.csv);;הכל (*)",
        )
        if not path:
            return
        pkgs = read_pkg_file(path)
        if pkgs is None:
            QMessageBox.warning(self, "שגיאה", "openpyxl לא מותקן."); return
        if not pkgs:
            QMessageBox.warning(self, "שגיאה", "הקובץ ריק."); return
        inst = get_installed_packages()
        dlg  = PackageDialog(self, installed=inst,
                             title=f"חבילות מהקובץ: {Path(path).name}",
                             packages_override=pkgs, preselect=pkgs)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self._set_selected(dlg.get_selected(), inst)

    def _set_selected(self, packages, installed):
        if not packages:
            return
        already = [p for p in packages
                   if p.lower().replace("_", "-") in installed]
        if already:
            r = QMessageBox.question(
                self, "חבילות קיימות",
                f"{len(already)} חבילות כבר מותקנות.\n"
                "לדרוס (Yes) או לדלג (No)?",
                QMessageBox.StandardButton.Yes |
                QMessageBox.StandardButton.No  |
                QMessageBox.StandardButton.Cancel,
            )
            if r == QMessageBox.StandardButton.Cancel: return
            self._overwrite = (r == QMessageBox.StandardButton.Yes)
        else:
            self._overwrite = True
        self._selected = packages
        prev = ", ".join(packages[:6]) + ("..." if len(packages) > 6 else "")
        self._sel_lbl.setText(f"נבחרו {len(packages)}: {prev}")
        self._btn_inst.setEnabled(True)

    def _install(self):
        # אם השדה המהיר מלא ו-_selected ריק — קרא מהשדה
        if not self._selected:
            text = self._quick_edit.text().strip() if hasattr(self, '_quick_edit') else ''
            if text:
                self._quick_install()
                return
            return
        self._log.clear()
        self._btn_inst.setEnabled(False)
        self._btn_stop.setEnabled(True)
        self._worker = Worker("install_online",
                              packages=self._selected,
                              overwrite=self._overwrite)
        self._connect_worker(self._log)
        self._worker.finished.connect(self._done)
        self._worker.start()

    def _done(self, ok, msg):
        self._btn_inst.setEnabled(True)
        self._btn_stop.setEnabled(False)
        QMessageBox.information(self, "סיום", msg)


# ─── לשונית: התקנה אופליין ────────────────────────────────────────────────────

class OfflineTab(BaseTab):
    def __init__(self):
        super().__init__()
        self._inst_dir = str(OFFLINE_DIR)
        self._dl_dir   = str(OFFLINE_DIR)
        self._sel_inst = []
        self._sel_dl   = []
        self._build()

    def _h(self, txt):
        l = QLabel(txt)
        l.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        return l

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(10)

        # Install from folder
        ic = PlainSection()
        ic.layout().addWidget(self._h("🔧 התקנה מתיקייה מקומית"))
        dr = QHBoxLayout()
        self._inst_dir_lbl = QLabel(f"תיקייה: {self._inst_dir}")
        self._inst_dir_lbl.setStyleSheet(f"color:{C['muted']};font-size:12px;")
        b_di = make_btn("שנה", False); b_di.setFixedWidth(70)
        b_di.clicked.connect(self._chg_inst)
        dr.addWidget(self._inst_dir_lbl, 1); dr.addWidget(b_di)
        ic.layout().addLayout(dr)
        br = QHBoxLayout()
        self._b_sel_inst  = make_btn("בחר חבילות")
        self._b_load_inst = make_btn("טען מקובץ", False)
        self._venv_cb_off = QCheckBox("סביבה וירטואלית")
        self._b_inst      = make_btn("התקן נבחרים")
        self._b_inst.setEnabled(False)
        self._b_sel_inst.clicked.connect(self._dlg_inst)
        self._b_load_inst.clicked.connect(self._load_file_inst)
        self._b_inst.clicked.connect(self._do_inst)
        br.addWidget(self._b_sel_inst)
        br.addWidget(self._b_load_inst)
        br.addWidget(self._venv_cb_off)
        br.addStretch()
        br.addWidget(self._b_inst)
        ic.layout().addLayout(br)
        self._lbl_inst = QLabel("לא נבחרו")
        self._lbl_inst.setStyleSheet(f"color:{C['muted']};font-size:12px;")
        ic.layout().addWidget(self._lbl_inst)

        # שדה הקלדה מהירה — התקנה אופליין
        qr2 = QHBoxLayout()
        ql2 = QLabel("הקלדה מהירה:")
        ql2.setStyleSheet(f"color:{C['muted']};font-size:12px;")
        self._quick_edit_inst = QLineEdit()
        self._quick_edit_inst.setPlaceholderText(
            "שמות חבילות מופרדות בפסיק/רווח"
        )
        self._quick_edit_inst.returnPressed.connect(self._quick_inst_offline)
        self._quick_edit_inst.textChanged.connect(
            lambda t: self._b_inst.setEnabled(bool(t.strip()) or bool(self._sel_inst))
        )
        qr2.addWidget(ql2)
        qr2.addWidget(self._quick_edit_inst, 1)
        ic.layout().addLayout(qr2)
        lay.addWidget(ic)

        # Download block
        dc = PlainSection()
        dc.layout().addWidget(self._h("⬇️ הורדת חבילות להתקנה אופליין"))
        ddr = QHBoxLayout()
        self._dl_dir_lbl = QLabel(f"שמור ב: {self._dl_dir}")
        self._dl_dir_lbl.setStyleSheet(f"color:{C['muted']};font-size:12px;")
        b_dd = make_btn("שנה", False); b_dd.setFixedWidth(70)
        b_dd.clicked.connect(self._chg_dl)
        ddr.addWidget(self._dl_dir_lbl, 1); ddr.addWidget(b_dd)
        dc.layout().addLayout(ddr)
        dbr = QHBoxLayout()
        self._b_sel_dl   = make_btn("בחר חבילות")
        self._b_load_dl  = make_btn("טען מקובץ", False)
        self._b_dl       = make_btn("הורד"); self._b_dl.setEnabled(False)
        self._b_upd      = make_btn("עדכן בתיקייה", False)
        self._b_sel_dl.clicked.connect(self._dlg_dl)
        self._b_load_dl.clicked.connect(self._load_file_dl)
        self._b_dl.clicked.connect(self._do_dl)
        self._b_upd.clicked.connect(self._do_upd)
        dbr.addWidget(self._b_sel_dl)
        dbr.addWidget(self._b_load_dl)
        dbr.addWidget(self._b_upd)
        dbr.addStretch()
        dbr.addWidget(self._b_dl)
        dc.layout().addLayout(dbr)
        self._lbl_dl = QLabel("לא נבחרו")
        self._lbl_dl.setStyleSheet(f"color:{C['muted']};font-size:12px;")
        dc.layout().addWidget(self._lbl_dl)
        # שדה הקלדה מהירה — הורדה
        qr3 = QHBoxLayout()
        ql3 = QLabel("הורדה מהירה:")
        ql3.setStyleSheet(f"color:{C['muted']};font-size:12px;")
        self._quick_edit_dl = QLineEdit()
        self._quick_edit_dl.setPlaceholderText("שמות חבילות להורדה מופרדות בפסיק/רווח")
        self._quick_edit_dl.returnPressed.connect(self._quick_dl)
        self._quick_edit_dl.textChanged.connect(
            lambda t: self._b_dl.setEnabled(bool(t.strip()) or bool(self._sel_dl))
        )
        qr3.addWidget(ql3); qr3.addWidget(self._quick_edit_dl, 1)
        dc.layout().addLayout(qr3)
        lay.addWidget(dc)

        lay.addWidget(self._prog_card())
        self._log = self._make_log()
        lay.addWidget(self._log)

        bot = QHBoxLayout()
        self._btn_stop = make_btn("עצור", False)
        self._btn_stop.setEnabled(False)
        self._btn_stop.clicked.connect(self._stop)
        bot.addWidget(self._btn_stop); bot.addStretch()
        lay.addLayout(bot)

    def _quick_dl(self):
        import re as _re
        text = self._quick_edit_dl.text().strip()
        if not text: return
        pkgs = [p.strip() for p in _re.split(r'[,;\s]+', text) if p.strip()]
        if not pkgs: return
        self._sel_dl = pkgs
        self._lbl_dl.setText(f"מוריד {len(pkgs)}: {', '.join(pkgs[:4])}{'...' if len(pkgs)>4 else ''}")
        self._b_dl.setEnabled(False)
        self._launch("download", packages=pkgs, dest_dir=self._dl_dir)

    def _quick_inst_offline(self):
        import re
        text = self._quick_edit_inst.text().strip()
        if not text: return
        pkgs = [p.strip() for p in re.split(r'[,;\s]+', text) if p.strip()]
        if not pkgs: return
        self._sel_inst = pkgs
        self._lbl_inst.setText(f"נבחרו {len(pkgs)}: {', '.join(pkgs[:4])}{'...' if len(pkgs)>4 else ''}")
        self._b_inst.setEnabled(True)
        self._do_inst()

    def _chg_inst(self):
        d = QFileDialog.getExistingDirectory(self, "תיקיית חבילות")
        if d: self._inst_dir = d; self._inst_dir_lbl.setText(f"תיקייה: {d}")

    def _chg_dl(self):
        d = QFileDialog.getExistingDirectory(self, "תיקיית שמירה")
        if d: self._dl_dir = d; self._dl_dir_lbl.setText(f"שמור ב: {d}")

    def _dlg_inst(self):
        inst = get_installed_packages()
        dlg  = PackageDialog(self, installed=inst,
                             offline_dir=self._inst_dir,
                             title="בחר חבילות להתקנה אופליין",
                             show_offline_status=True,
                             filter_offline=True)   # מציג רק חבילות שקיימות בתיקייה
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self._sel_inst = dlg.get_selected()
            self._lbl_inst.setText(f"נבחרו {len(self._sel_inst)}")
            self._b_inst.setEnabled(bool(self._sel_inst))

    def _load_file_inst(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "בחר קובץ רשימה", "",
            "קבצי טקסט (*.txt);;Excel (*.xlsx *.csv);;הכל (*)",
        )
        if not path: return
        pkgs = read_pkg_file(path)
        if pkgs is None:
            QMessageBox.warning(self, "שגיאה", "openpyxl לא מותקן."); return
        if not pkgs:
            QMessageBox.warning(self, "שגיאה", "הקובץ ריק."); return
        inst = get_installed_packages()
        dlg  = PackageDialog(self, installed=inst,
                             offline_dir=self._inst_dir,
                             title=f"חבילות מהקובץ: {Path(path).name}",
                             packages_override=pkgs, preselect=pkgs,
                             show_offline_status=True)
        if dlg.exec() != QDialog.DialogCode.Accepted: return
        selected = dlg.get_selected()
        if not selected: return
        # בדוק חבילות חסרות
        pkg_path = Path(self._inst_dir)
        missing_offline = []
        for pkg in selected:
            nm = pkg.lower().replace("-", "_")
            found = pkg_path.exists() and any(
                f.stem.lower().replace("-", "_").startswith(nm)
                for f in pkg_path.iterdir() if f.is_file()
            )
            if not found:
                missing_offline.append(pkg)
        if missing_offline and check_network():
            r = QMessageBox.question(
                self, "חבילות חסרות במאגר",
                f"{len(missing_offline)} חבילות חסרות מהתיקייה המקומית.\n"
                "להוריד אותן עכשיו?\n"
                f"({', '.join(missing_offline[:5])}{'...' if len(missing_offline)>5 else ''})",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if r == QMessageBox.StandardButton.Yes:
                self._b_dl.setEnabled(False)
                self._launch("download",
                             packages=missing_offline, dest_dir=self._dl_dir)
                return
        self._sel_inst = selected
        self._lbl_inst.setText(f"נבחרו {len(selected)}")
        self._b_inst.setEnabled(True)

    def _dlg_dl(self):
        # הורדה: מציג את כל הרשימה המלאה, עם badge על חבילות שכבר בתיקייה
        dlg = PackageDialog(
            self,
            installed={},                  # אין סטטוס התקנה
            offline_dir=self._dl_dir,
            show_offline_status=True,      # badge "קיים אופליין"
            filter_offline=False,          # מציג את כל הרשימה (לא מסנן)
            title="בחר חבילות להורדה",
        )
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self._sel_dl = dlg.get_selected()
            self._lbl_dl.setText(f"נבחרו {len(self._sel_dl)}")
            self._b_dl.setEnabled(bool(self._sel_dl))

    def _load_file_dl(self):
        """טען רשימה מקובץ לבחירת חבילות להורדה"""
        path, _ = QFileDialog.getOpenFileName(
            self, "בחר קובץ רשימה", "",
            "קבצי טקסט (*.txt);;Excel (*.xlsx *.csv);;הכל (*)",
        )
        if not path:
            return
        pkgs = read_pkg_file(path)
        if pkgs is None:
            QMessageBox.warning(self, "שגיאה", "openpyxl לא מותקן."); return
        if not pkgs:
            QMessageBox.warning(self, "שגיאה", "הקובץ ריק."); return
        # פתח חלונית בחירה — סטטוס אופליין בלבד, ללא סטטוס התקנה
        dlg = PackageDialog(
            self,
            installed={},                  # לא מציג סטטוס התקנה
            offline_dir=self._dl_dir,
            show_offline_status=True,
            title=f"חבילות מהקובץ: {Path(path).name}",
            packages_override=pkgs,
            preselect=pkgs,
        )
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self._sel_dl = dlg.get_selected()
            self._lbl_dl.setText(f"נבחרו {len(self._sel_dl)}")
            self._b_dl.setEnabled(bool(self._sel_dl))

    def _launch(self, task, **kw):
        self._log.clear()
        self._btn_stop.setEnabled(True)
        self._worker = Worker(task, **kw)
        self._connect_worker(self._log)
        self._worker.finished.connect(self._done)
        self._worker.start()

    def _do_inst(self):
        if not self._sel_inst:
            # נסה לקרוא מהשדה המהיר
            import re as _re
            text = self._quick_edit_inst.text().strip() if hasattr(self, '_quick_edit_inst') else ''
            if text:
                self._quick_inst_offline()
                return
            return
        self._b_inst.setEnabled(False)
        self._launch("install_offline",
                     packages=self._sel_inst, pkg_dir=self._inst_dir)

    def _do_dl(self):
        if not self._sel_dl:
            import re as _re
            text = self._quick_edit_dl.text().strip() if hasattr(self, '_quick_edit_dl') else ''
            if text:
                self._quick_dl()
                return
            return
        self._b_dl.setEnabled(False)
        self._launch("download", packages=self._sel_dl, dest_dir=self._dl_dir)

    def _do_upd(self):
        self._launch("update_offline", pkg_dir=self._dl_dir)

    def _done(self, ok, msg):
        self._b_inst.setEnabled(True)
        self._b_dl.setEnabled(True)
        self._btn_stop.setEnabled(False)
        QMessageBox.information(self, "סיום", msg)


# ─── לשונית: הסרה ─────────────────────────────────────────────────────────────

class RemoveTab(BaseTab):
    def __init__(self):
        super().__init__()
        self._checks = {}
        self._rows   = []
        self._list_w = None
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(10)

        br = QHBoxLayout()
        b_ref = make_btn("רענן", False)
        b_all = make_btn("הכל",   False);    b_all.setFixedWidth(76)
        b_non = make_btn("ביטול", False);  b_non.setFixedWidth(76)
        self._b_rm = make_btn("הסר נבחרים")
        b_exp = make_btn("ייצא רשימה", False)
        b_ref.clicked.connect(self._reload)
        b_all.clicked.connect(lambda: self._tog(True))
        b_non.clicked.connect(lambda: self._tog(False))
        self._b_rm.clicked.connect(self._remove)
        b_exp.clicked.connect(self._export)
        for b in [b_ref, b_all, b_non]: br.addWidget(b)
        br.addStretch()
        br.addWidget(b_exp)
        br.addWidget(self._b_rm)
        lay.addLayout(br)

        sr = QHBoxLayout()
        self._search = QLineEdit()
        self._search.setPlaceholderText("חפש...")
        self._search.textChanged.connect(self._filter)
        sr.addWidget(QLabel("חיפוש:"))
        sr.addWidget(self._search)
        lay.addLayout(sr)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self._list_container = QWidget()
        self._list_lay = QVBoxLayout(self._list_container)
        self._list_lay.setSpacing(1)
        self._list_lay.setContentsMargins(4, 4, 4, 4)
        scroll.setWidget(self._list_container)
        lay.addWidget(scroll)

        lay.addWidget(self._prog_card())
        self._log = self._make_log(80)
        lay.addWidget(self._log)

        # ← טעינה רק אחרי שה-UI מוכן לחלוטין — מונע race condition
        QTimer.singleShot(0, self._reload)

    def _reload(self):
        for i in reversed(range(self._list_lay.count())):
            it = self._list_lay.itemAt(i)
            if it and it.widget():
                it.widget().deleteLater()
        self._checks.clear()
        self._rows.clear()
        self._status_lbl.setText("טוען רשימה...")
        self._list_w = ListPkgsWorker()
        self._list_w.result.connect(self._on_loaded)
        self._list_w.start()

    def _on_loaded(self, installed):
        for name, ver in sorted(installed.items()):
            row = QWidget()
            rl  = QHBoxLayout(row)
            rl.setContentsMargins(4, 2, 4, 2)
            cb = QCheckBox()
            nm = QLabel(name)
            nm.setMinimumWidth(200)
            vr = QLabel(ver)
            vr.setStyleSheet(f"color:{C['muted']};font-size:12px;")
            rl.addWidget(cb); rl.addWidget(nm)
            rl.addWidget(vr); rl.addStretch()
            self._list_lay.addWidget(row)
            self._checks[name] = cb
            self._rows.append((row, name.lower(), cb))
        self._list_lay.addStretch()
        self._status_lbl.setText(f"נמצאו {len(installed)} חבילות מותקנות")

    def _filter(self, text):
        t = text.lower()
        for row, name, _ in self._rows:
            row.setVisible(t in name)

    def _tog(self, v):
        for row, _, cb in self._rows:
            if not row.isHidden():
                cb.setChecked(v)

    def _remove(self):
        sel = [n for n, cb in self._checks.items() if cb.isChecked()]
        if not sel:
            QMessageBox.warning(self, "אזהרה", "לא נבחרו חבילות."); return
        r = QMessageBox.question(
            self, "אישור",
            f"להסיר {len(sel)} חבילות?\n" + ", ".join(sel[:10]),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if r != QMessageBox.StandardButton.Yes: return
        self._log.clear()
        self._b_rm.setEnabled(False)
        self._worker = Worker("remove", packages=sel)
        self._connect_worker(self._log)
        self._worker.finished.connect(self._done)
        self._worker.start()

    def _done(self, ok, msg):
        self._b_rm.setEnabled(True)
        QMessageBox.information(self, "סיום", msg)
        self._reload()

    def _export(self):
        inst = get_installed_packages()
        p, _ = QFileDialog.getSaveFileName(
            self, "שמור רשימה", "installed.txt", "Text (*.txt)"
        )
        if p:
            Path(p).write_text(
                "\n".join(f"{n}=={v}" for n, v in sorted(inst.items())),
                encoding="utf-8",
            )
            QMessageBox.information(self, "שמור", f"נשמר:\n{p}")


# ─── לשונית: קמפול ────────────────────────────────────────────────────────────

class CompileTab(BaseTab):
    def __init__(self):
        super().__init__()
        self._script = ""
        self._cmd    = []
        self._miss   = []
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(10)

        # בחירת קובץ
        fc = PlainSection()
        fc.layout().addWidget(QLabel("קובץ פייתון לקמפול:"))
        fr = QHBoxLayout()
        self._file_edit = QLineEdit()
        self._file_edit.setReadOnly(True)
        self._file_edit.setPlaceholderText("לא נבחר קובץ...")
        b_br = make_btn("בחר קובץ", False)
        b_br.clicked.connect(self._browse)
        fr.addWidget(self._file_edit, 1); fr.addWidget(b_br)
        fc.layout().addLayout(fr)
        lay.addWidget(fc)

        # תוצאת סריקה
        sc = PlainSection()
        sc.layout().addWidget(QLabel("ספריות שנמצאו בסריקה:"))
        self._scan_lbl = QLabel("—")
        self._scan_lbl.setWordWrap(True)
        self._scan_lbl.setStyleSheet(f"color:{C['muted']};font-size:12px;")
        self._miss_lbl = QLabel("")
        self._miss_lbl.setStyleSheet("color:#EF4444;font-size:12px;")
        self._miss_lbl.setWordWrap(True)
        self._b_inst_miss = make_btn("התקן חסרים", False)
        self._b_inst_miss.setVisible(False)
        self._b_inst_miss.clicked.connect(self._install_miss)
        sc.layout().addWidget(self._scan_lbl)
        sc.layout().addWidget(self._miss_lbl)
        sc.layout().addWidget(self._b_inst_miss)
        lay.addWidget(sc)

        # אפשרויות קמפול עם ? tooltips — כל אפשרות בשורה נפרדת עם מרווח
        oc = PlainSection()
        oc.layout().setSpacing(0)
        oc.layout().setContentsMargins(14, 14, 14, 14)
        oc.layout().addWidget(QLabel("אפשרויות קמפול:"))

        def _opt(cb, hbtn, tip_short):
            """שורת אפשרות: [תיבת סימון] [?] [תיאור קצר]"""
            w = QWidget()
            w.setStyleSheet("background:transparent;")
            rl = QHBoxLayout(w)
            rl.setContentsMargins(4, 8, 4, 8)
            rl.setSpacing(8)
            rl.addWidget(cb)
            rl.addWidget(hbtn)
            short = QLabel(tip_short)
            short.setStyleSheet(f"color:{C['muted']};font-size:11px;background:transparent;")
            rl.addWidget(short)
            rl.addStretch()
            return w

        self._cb_one = QCheckBox("--onefile"); self._cb_one.setChecked(True)
        h1 = make_help_btn(
            "--onefile\n"
            "אורז את כל הקוד לקובץ EXE יחיד.\n"
            "קל לחלוקה, אך ההפעלה הראשונה איטית יותר."
        )
        self._cb_win = QCheckBox("--noconsole"); self._cb_win.setChecked(True)
        h2 = make_help_btn(
            "--noconsole  (aka --windowed)\n"
            "מסתיר את חלון הטרמינל השחור.\n"
            "מומלץ לאפליקציות עם ממשק גרפי.\n"
            "אל תסמן אם הקוד מדפיס פלט לקונסול."
        )
        self._cb_upx = QCheckBox("UPX")
        h3 = make_help_btn(
            "UPX — דחיסת קובץ ה-EXE.\n"
            "מקטין גודל בכ-40-60%.\n"
            "דורש: תיקיית 'upx' עם upx.exe ליד הכלי.\n"
            "מאט מעט את זמן האתחול."
        )

        oc.layout().addWidget(_opt(self._cb_one, h1, "אורז הכל לקובץ EXE אחד (מומלץ)"))
        oc.layout().addWidget(_opt(self._cb_win, h2, "מסתיר חלון טרמינל שחור — לאפליקציות GUI"))
        oc.layout().addWidget(_opt(self._cb_upx, h3, "דחיסת EXE עם UPX (דורש upx\\ ליד הכלי)"))

        # שורת אייקון
        ico_row = QHBoxLayout()
        ico_row.setSpacing(8)
        self._cb_ico = QCheckBox("הוסף אייקון:")
        h4 = make_help_btn(
            "--icon\n"
            "מגדיר אייקון לקובץ ה-EXE.\n"
            "חובה קובץ .ico בלבד.\n"
            "המרה חינמית: convertio.co/png-ico"
        )
        self._ico_edit = QLineEdit()
        self._ico_edit.setPlaceholderText("נתיב לקובץ .ico  (אופציונלי)")
        self._ico_edit.setEnabled(False)
        self._b_ico = make_btn("בחר", False)
        self._b_ico.setFixedWidth(68)
        self._b_ico.setEnabled(False)
        self._b_ico.clicked.connect(self._browse_ico)
        self._cb_ico.toggled.connect(self._ico_edit.setEnabled)
        self._cb_ico.toggled.connect(self._b_ico.setEnabled)
        ico_row.addWidget(self._cb_ico)
        ico_row.addWidget(h4)
        ico_row.addWidget(self._ico_edit, 1)
        ico_row.addWidget(self._b_ico)
        oc.layout().addLayout(ico_row)
        lay.addWidget(oc)

        # תצוגת פקודה
        cc = PlainSection()
        cc.layout().addWidget(QLabel("פקודת קמפול שתורץ:"))
        self._cmd_preview = QTextEdit()
        self._cmd_preview.setFixedHeight(54)
        self._cmd_preview.setReadOnly(True)
        cc.layout().addWidget(self._cmd_preview)
        lay.addWidget(cc)

        cr = QHBoxLayout()
        b_gen      = make_btn("צור פקודה", False)
        self._b_cp = make_btn("קמפל!")
        self._b_cp.setEnabled(False)
        b_gen.clicked.connect(self._gen)
        self._b_cp.clicked.connect(self._compile)
        cr.addWidget(b_gen); cr.addStretch(); cr.addWidget(self._b_cp)
        lay.addLayout(cr)

        lay.addWidget(self._prog_card())
        self._log = self._make_log()
        lay.addWidget(self._log)

    def _browse(self):
        p, _ = QFileDialog.getOpenFileName(
            self, "בחר קובץ פייתון", "", "Python (*.py)"
        )
        if p:
            self._script = p
            self._cmd    = []          # ← איפוס הפקודה הישנה תמיד!
            self._file_edit.setText(p)
            self._cmd_preview.clear()  # ← ניקוי תצוגת פקודה ישנה
            self._b_cp.setEnabled(False)  # ← חובה לייצר פקודה חדשה
            self._scan()

    def _browse_ico(self):
        p, _ = QFileDialog.getOpenFileName(
            self, "בחר אייקון", "", "Icon (*.ico)"
        )
        if p:
            self._ico_edit.setText(p)
            self._cmd = []   # שינוי אייקון → פקודה מתאפסת

    def _scan(self):
        imps = get_imports_from_file(self._script)
        inst = get_installed_packages()
        self._scan_lbl.setText(
            "נמצאו: " + (", ".join(imps) if imps else "אין ספריות חיצוניות")
        )
        self._miss = [p for p in imps if p not in inst]
        if self._miss:
            self._miss_lbl.setText("⚠️ לא מותקנות: " + ", ".join(self._miss))
            self._b_inst_miss.setVisible(True)
        else:
            self._miss_lbl.setText("✓ כל הספריות מותקנות")
            self._b_inst_miss.setVisible(False)

    def _install_miss(self):
        if not self._miss: return
        self._log.clear()
        self._b_cp.setEnabled(False)
        self._worker = Worker("install_online", packages=self._miss)
        self._connect_worker(self._log)
        def _after(ok, msg):
            QMessageBox.information(self, "סיום", msg)
            self._scan()
        self._worker.finished.connect(_after)
        self._worker.start()

    def _gen(self):
        if not self._script:
            QMessageBox.warning(self, "שגיאה", "אנא בחר קובץ פייתון תחילה.")
            return
        cmd = [get_python_exe(), "-m", "PyInstaller"]
        # --clean: מחק build/ ו-.spec ישנים לפני כל קמפול — מונע שימוש בקאש ישן
        cmd.append("--clean")
        # --noconfirm: אל תשאל אם למחוק dist/ קיים
        cmd.append("--noconfirm")
        if self._cb_one.isChecked(): cmd.append("--onefile")
        if self._cb_win.isChecked(): cmd.append("--noconsole")
        if self._cb_upx.isChecked():
            upx_exe = UPX_DIR / "upx.exe"
            upx_dir_found = UPX_DIR.exists() and (upx_exe.exists() or (UPX_DIR / "upx").exists())
            if upx_dir_found:
                cmd += ["--upx-dir", str(UPX_DIR)]
                self._log.append(f"UPX נמצא: {UPX_DIR}")
            else:
                self._log.append(
                    f"⚠️ UPX לא נמצא.\n"
                    f"   הנח את upx.exe בתיקייה: {APP_DIR / 'upx'}\n"
                    f"   הורדה: https://github.com/upx/upx/releases"
                )
        if self._cb_ico.isChecked() and self._ico_edit.text().strip():
            cmd += ["--icon", self._ico_edit.text().strip()]
        cmd.append(self._script)
        self._cmd = cmd
        self._cmd_preview.setText(" ".join(str(c) for c in cmd))
        self._b_cp.setEnabled(True)

    def _compile(self):
        # תמיד ייצר פקודה טרייה לפי הקובץ הנוכחי — לא מסתמך על פקודה ישנה
        self._gen()
        if not self._cmd: return
        self._log.clear()
        self._b_cp.setEnabled(False)
        self._worker = Worker("compile", script=self._script, cmd=self._cmd)
        self._connect_worker(self._log)
        self._worker.finished.connect(self._done)
        self._worker.start()

    def _done(self, ok, msg):
        self._b_cp.setEnabled(True)
        QMessageBox.information(
            self, "קמפול " + ("הצליח" if ok else "נכשל"), msg
        )


# ─── לשונית: אודות ────────────────────────────────────────────────────────────

class AboutTab(QWidget):
    def __init__(self):
        super().__init__()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        panel = QWidget()
        panel.setMaximumWidth(520)
        panel.setSizePolicy(
            QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred
        )

        lay = QVBoxLayout(panel)
        lay.setSpacing(18)
        lay.setContentsMargins(70, 55, 70, 55)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)

        def _lbl(txt, size=12, bold=False, color=None):
            l = QLabel(txt)
            f = QFont("Segoe UI", size)
            if bold: f.setWeight(QFont.Weight.Bold)
            l.setFont(f)
            l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            l.setStyleSheet(
                f"color:{color or C['text']};background:transparent;"
            )
            return l

        def _sep():
            f = QFrame()
            f.setFrameShape(QFrame.Shape.HLine)
            f.setStyleSheet(
                f"background:{C['border']};border:none;max-height:1px;"
            )
            return f

        lay.addWidget(_lbl("🐍  PyDevHelper", 26, True, C["accent"]))
        lay.addWidget(_lbl("כלי עזר מתקדם למפתחי פייתון", 13, False, C["muted"]))
        lay.addWidget(_sep())
        lay.addWidget(_lbl(
            "ניהול חבילות אונליין ואופליין\n"
            "הורדת חבילות להתקנה מאוחרת\n"
            "סריקת קוד וקמפול ל-EXE\n"
            "הסרת חבילות מותקנות",
            12, False, C["text"],
        ))
        lay.addWidget(_lbl(f"גרסה {VERSION}", 12, False, C["muted"]))
        lay.addWidget(_sep())
        lay.addWidget(_lbl("פותח על ידי", 11, False, C["muted"]))

        link = QPushButton(DEVELOPER)
        link.setFlat(True)
        link.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        link.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        link.setStyleSheet(f"""
            QPushButton {{
                color:{C['accent']};border:none;
                background:transparent;text-decoration:underline;
            }}
            QPushButton:hover {{ color:{C['acc_hov']}; }}
        """)
        link.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(DEV_URL)))
        lay.addWidget(link)

        # קישור הורדה ועדכונים
        DOWNLOAD_URL = (
            "https://mitmachim.top/topic/97118/"
            "%D7%9C%D7%94%D7%95%D7%A8%D7%93%D7%94-%D7%9B%D7%9C%D7%99-%D7%A2%D7%96%D7%A8"
            "-%D7%9C%D7%9E%D7%A4%D7%AA%D7%97%D7%99%D7%9D-%D7%91%D7%A4%D7%99%D7%99%D7%AA%D7%95%D7%9F"
        )
        dl_link = QPushButton("להורדה ועדכונים")
        dl_link.setFlat(True)
        dl_link.setFont(QFont("Segoe UI", 12))
        dl_link.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        dl_link.setStyleSheet(f"""
            QPushButton {{
                color:{C['muted']};border:none;
                background:transparent;text-decoration:underline;
            }}
            QPushButton:hover {{ color:{C['accent']}; }}
        """)
        dl_link.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(DOWNLOAD_URL)))
        lay.addWidget(dl_link)

        outer.addStretch()
        outer.addWidget(panel, 0, Qt.AlignmentFlag.AlignCenter)
        outer.addStretch()


# ─── חלון ראשי ────────────────────────────────────────────────────────────────

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyDevHelper — כלי עזר למפתחי פייתון")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.resize(980, 840)
        self.setMinimumSize(980, 840)   # נעילה — לא ניתן להקטין מתחת לגודל הפתיחה
        self.setStyleSheet(APP_STYLE)
        self._build()

    def _build(self):
        central = QWidget()
        self.setCentralWidget(central)

        outer = QVBoxLayout(central)
        outer.setSpacing(0)
        outer.setContentsMargins(0, 0, 0, 0)

        # 1. פס סטטוס עליון
        self._top_bar = TopStatusBar()
        outer.addWidget(self._top_bar)

        # 2. אזור תוכן עם סרגל צידי
        content = QWidget()
        main    = QHBoxLayout(content)
        main.setSpacing(0)
        main.setContentsMargins(0, 0, 0, 0)

        # ── Sidebar ─────────────────────────────────────────────────────────
        sidebar = QWidget()
        sidebar.setFixedWidth(172)
        sidebar.setStyleSheet(f"background:{C['sidebar']};")
        sb = QVBoxLayout(sidebar)
        sb.setSpacing(0)
        sb.setContentsMargins(0, 0, 0, 0)

        logo = QLabel("🐍  PyDevHelper")
        logo.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        logo.setStyleSheet(
            f"color:white;background:{C['sidebar']};"
            f"border-bottom:1px solid {C['sid_hov']};"
            "padding:14px 10px;"
        )
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sb.addWidget(logo)

        nav_items = [
            ("📦  התקנה אונליין",  0),
            ("💾  התקנה אופליין",  1),
            ("🗑️  הסרה",           2),
            ("⚙️  קמפול",          3),
            ("ℹ️   אודות",         4),
        ]
        self._btns = []
        for text, idx in nav_items:
            btn = SidebarBtn(text)
            btn.clicked.connect(lambda _, i=idx: self._switch(i))
            sb.addWidget(btn)
            self._btns.append(btn)

        sb.addStretch()
        ver_lbl = QLabel(f"v{VERSION}")
        ver_lbl.setStyleSheet(
            f"color:{C['sid_hov']};font-size:10px;padding:8px;"
        )
        ver_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sb.addWidget(ver_lbl)

        # ── Content stack ────────────────────────────────────────────────────
        self._stack = QStackedWidget()
        self._tabs = [
            OnlineTab(),
            OfflineTab(),
            RemoveTab(),
            CompileTab(),
            AboutTab(),
        ]
        for tab in self._tabs:
            self._stack.addWidget(tab)

        # RTL: sidebar is first → appears on RIGHT ✓
        main.addWidget(sidebar)
        main.addWidget(self._stack)

        outer.addWidget(content, 1)

        self._switch(0)

    def _switch(self, idx):
        self._stack.setCurrentIndex(idx)
        for i, btn in enumerate(self._btns):
            btn.set_active(i == idx)


# ─── נקודת כניסה ──────────────────────────────────────────────────────────────

def main():
    OFFLINE_DIR.mkdir(exist_ok=True)
    REPORTS_DIR.mkdir(exist_ok=True)

    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 12))

    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
