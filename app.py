# -*- coding: utf-8 -*-
"""
منظومة سكن جامعة 3 المتكاملة — الإصدار 14 (خادمي)
=====================================================
المشرف: فارس العصيمي | مدير الإدارة: أستاذ باسم السلمي | السعة: 90 غرفة / 6 أدوار.

أربعة محاور فوق قاعدة بيانات واحدة حتمية:
  1) ⚡ قمرة التشغيل الميداني     2) 📱 بوابة الساكن (NFC)
  3) 🛠️ الجودة والأصول والمقاول   4) 🧪 مختبر المحاكاة السلوكية

مبدأ المعمارية (فصل صارم بين مسارين):
  • المسار الحتمي  : القرارات، العدالة، العقود، الضمان، المؤقتات، الصلاحيات، الحفظ.
                     دوال نقية على قاموس بيانات واحد (db) + وقت صريح (now) ← قابلة للاختبار.
  • المسار اللغوي  : الإملاء الذكي NLP، الترجمة للأوردو، صياغة الرسائل.
                     يقترح نوايا/نصوصاً فقط ولا يغيّر البيانات أبداً؛ التنفيذ دائماً للمسار الحتمي.

الحفظ والتزامن:
  sakan_u3_os.json          بيانات التشغيل (كتابة ذرية: ملف مؤقت ثم os.replace)
  sakan_u3_os_audit.jsonl   سجل التدقيق: إضافة فقط + سلسلة بصمات SHA-256 (لا حذف ولا تعديل)
  ذاكرة مشتركة بين كل المستخدمين عبر @st.cache_resource + threading.RLock.

الأسرار — ملف .streamlit/secrets.toml أو Settings ← Secrets في Streamlit Cloud (أو متغيرات بيئة بنفس الأسماء):
    OWNER_PIN = "..."        # المالك (فارس): كل الصلاحيات + معاينة الأدوار
    MANAGER_PIN = "..."      # المدير (أستاذ باسم): المؤشرات والتقارير فقط
    ASSISTANT_PIN = "..."    # المشرف المساعد: الجولة والمراجعة فقط
    TECH_PIN = "..."         # الفني: قائمة أعطاله وزر «تم الإصلاح» فقط
    RESIDENT_TAG_SECRET = "..."   # اختياري: يجعل رابط كل ملصق NFC موقّعاً ?room=304&k=...
  التحقق من الرموز في بايثون فقط (hmac.compare_digest + قفل 60 ثانية بعد 3 محاولات) والصفحة لا ترى أي رمز.
  إن لم يُضبط OWNER_PIN يُولَّد رمز مؤقت يظهر في سجل الخادم فقط (لا رمز افتراضي ثابت).
  الساكن لا يحتاج رمزاً: يفتح رابط ملصق غرفته (?room=304) فتُفعَّل بوابته تلقائياً.

التشغيل:  streamlit run app.py        (يتطلب Streamlit 1.40 أو أحدث)
"""
from __future__ import annotations

import copy
import hashlib
import hmac
import html
import inspect
import io
import json
import logging
import math
import os
import random
import re
import secrets
import shutil
import tempfile
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote

import streamlit as st

LOG = logging.getLogger("sakan")

# =============================================================================
# 0) الثوابت
# =============================================================================
APP_NAME = "منظومة سكن جامعة 3"
APP_VER = "v14"
SUPERVISOR = "فارس العصيمي"
MANAGER_NAME = "أستاذ باسم السلمي"
DAY = 86400
TOTAL_ROOMS = 90
UNDO_LIMIT = 30          # عدد خطوات التراجع
RESET_DAYS = 5           # الغرف المنجزة تعود بيضاء بعد 5 أيام
RES_REPORT_LIMIT = 6     # بلاغات الساكن لكل غرفة خلال 24 ساعة
RES_CLAIM_LIMIT = 3      # ادعاءات تسليم السخان لكل غرفة خلال 24 ساعة
TZ = timezone(timedelta(hours=3), "AST")   # توقيت السعودية (بلا توقيت صيفي)
DATA_NAME = "sakan_u3_os.json"
BACKUP_VERSION = 1

FLOORS = {
    "1": {"short": "M2", "name": "الدور M2", "urdu": "ایم ٹو فلور M2", "count": 7},
    "2": {"short": "M", "name": "الدور M", "urdu": "ایم فلور M", "count": 7},
    "3": {"short": "د1", "name": "الدور الأول", "urdu": "پہلی منزل 1", "count": 19},
    "4": {"short": "د2", "name": "الدور الثاني", "urdu": "دوسری منزل 2", "count": 19},
    "5": {"short": "د3", "name": "الدور الثالث", "urdu": "تیسری منزل 3", "count": 19},
    "6": {"short": "د4", "name": "الدور الرابع", "urdu": "چوتھی منزل 4", "count": 19},
}
ALL_ROOMS = [f"{fc}{i:02d}" for fc, F in FLOORS.items() for i in range(1, F["count"] + 1)]
assert len(ALL_ROOMS) == TOTAL_ROOMS
ROOM_RE = re.compile(r"[1-6][0-9]{2}")          # يُستعمل مع fullmatch دائماً

# أنواع الصيانة (الكود ثابت، والعرض عربي + أوردو)
ITEMS = {
    "ac": {"ar": "المكيف", "emoji": "❄️", "urdu": "اے سی ٹھیک کرنا ہے", "prefix": "AC"},
    "plumb": {"ar": "تهريب مياه (صوبر)", "emoji": "💧", "urdu": "پانی لیکج / فلوٹ والو ٹھیک کرنا ہے", "prefix": "PL"},
    "elec": {"ar": "كهرباء / فيش", "emoji": "⚡", "urdu": "بجلی / ساکٹ ٹھیک کرنا ہے", "prefix": "EL"},
}

# تصنيفات الجولة اليومية
CATS = {
    "clean": {"ar": "نظيفة", "emoji": "🌟", "state": "clean", "violation": False, "streak": False},
    "locked": {"ar": "مقفلة", "emoji": "🔒", "state": "locked", "violation": False, "streak": False},
    "pest": {"ar": "دواء حشرات", "emoji": "🪲", "state": "pest_wait", "violation": False, "streak": False},
    "cook": {"ar": "يطبخ — ينزّله في السبت", "emoji": "🍳", "state": "cooking", "violation": False, "streak": False},
    "heater": {"ar": "سحب سخان", "emoji": "🔌", "state": "check", "violation": True, "streak": True},
    "hygiene": {"ar": "إنذار نظافة", "emoji": "🗑️", "state": "check", "violation": True, "streak": True},
    "both": {"ar": "سخان ونظافة", "emoji": "⚠️", "state": "check", "violation": True, "streak": True},
}

STATES = {
    "clean": "غرفة نظيفة 🌟",
    "locked": "🔒 مقفلة",
    "cooking": "🍳 يطبخ — ينزّله في السبت",
    "basket": "📥 في سبت المُسلّم ✅",
    "check": "بانتظار التشيك",
    "pest_wait": "📦 بانتظار تسليم المبيد",
    "pest_late": "⚠️ لم يُسلّم المبيد بعد",
    "done": "تم ✅",
}
VANISH = {"clean", "done", "basket"}                       # تختفي من الشبكة
RESOLVED = {"clean", "done", "basket"}                      # تُحسب ملتزمة
REPLACEABLE = {"check", "cooking", "pest_wait", "pest_late", "clean", "locked"}
REP_LABEL = {"open": "مفتوح", "verify": "بانتظار تأكيد الساكن 👍", "fixed": "تم الإصلاح"}
ROOT_CAUSES = ["غير محدد", "نقص تجهيزات بالمبنى", "عدم وضوح التعليمات", "تأخر صيانة سابقة", "تكرار مخالفة متعمدة"]
TR_STAGES = ["تم الاستلام", "وُجّه للفني", "جاري الإصلاح", "بانتظار تأكيدك"]

# الأدوار والصلاحيات (تُقرَّر على الخادم فقط)
ROLE_ORDER = ("owner", "manager", "assistant", "tech")
ROLE_LABEL = {
    "owner": "👑 المالك", "manager": "🏛️ المدير", "assistant": "🧑‍💼 المشرف المساعد",
    "tech": "🔧 الفني", "resident": "🙋 الساكن", "guest": "👀 زائر",
}
ROLE_ACTOR = {"owner": SUPERVISOR, "manager": MANAGER_NAME, "assistant": "المشرف المساعد", "tech": "الفني"}
PERMS = {
    "owner": {"field", "review", "tech_fix", "msgs", "reports", "kpi", "admin", "contract_edit", "audit", "lab", "portal_sim", "science"},
    "manager": {"reports", "kpi", "audit", "science"},
    "assistant": {"field", "review", "tech_fix", "msgs", "portal_sim", "science"},
    "tech": {"tech_fix"},
    "resident": set(),
    "guest": set(),
}
SECTIONS = {
    "owner": ["ops", "portal", "quality", "lab", "admin"],
    "manager": ["quality"],
    "assistant": ["ops", "quality"],
    "tech": ["tech"],
    "resident": ["portal"],
    "guest": [],
}
SECTION_LABEL = {
    "ops": "⚡ قمرة التشغيل", "portal": "📱 بوابة الساكن", "quality": "🛠️ الجودة والأصول والمقاول",
    "lab": "🧪 المختبر", "admin": "⚙️ الإدارة", "tech": "🔧 قائمة الفني",
}


def can(role: str, perm: str) -> bool:
    return perm in PERMS.get(role, ())


# =============================================================================
# 1) أدوات النص والوقت (آمنة)
# =============================================================================
_AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
_CTRL_RE = re.compile("[\x00-\x08\x0b-\x1f\x7f‪-‮⁦-⁩]")


def norm_digits(s) -> str:
    """يحوّل الأرقام العربية/الفارسية إلى لاتينية."""
    return str(s if s is not None else "").translate(_AR_DIGITS)


def esc(v) -> str:
    """ترميز كامل للمحارف الخاصة قبل أي إدخال في HTML (ضد Stored XSS)."""
    return html.escape(str(v if v is not None else ""), quote=True)


def clean_text(s, n: int = 200) -> str:
    """تنظيف نص مُدخَل: إزالة محارف التحكم وتجاوز الاتجاه، ضغط المسافات، تقصير."""
    s = _CTRL_RE.sub("", str(s if s is not None else ""))
    s = re.sub(r"\s+", " ", s).strip()
    return s[:n]


MONTHS_AR = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]


def fmt_dt(ts) -> str:
    if not ts:
        return "—"
    return datetime.fromtimestamp(float(ts), TZ).strftime("%Y-%m-%d %H:%M")


def month_start(now: float) -> float:
    d = datetime.fromtimestamp(now, TZ)
    return datetime(d.year, d.month, 1, tzinfo=TZ).timestamp()


def month_label(now: float) -> str:
    d = datetime.fromtimestamp(now, TZ)
    return f"{MONTHS_AR[d.month - 1]} {d.year}"


def hours_since(ts, now) -> int:
    return int(max(0, (now - ts)) // 3600) if ts else 0


def days_since(ts, now) -> int:
    return int(max(0, (now - ts)) // DAY) if ts else 0


def age_label(ts, now) -> str:
    h = hours_since(ts, now)
    return f"{h} س" if h < 48 else f"{h // 24} يوم"


def sar(n) -> str:
    return f"{round(float(n)):,} ريال"


def sar2(n) -> str:
    return f"{round(float(n), 2):,.2f} ريال"


def _stretch(fn) -> dict:
    """عرض الزر كاملاً بما يناسب إصدار Streamlit (width='stretch' أو use_container_width)."""
    try:
        return {"width": "stretch"} if "width" in inspect.signature(fn).parameters else {"use_container_width": True}
    except (TypeError, ValueError):
        return {"use_container_width": True}


BTN_W = _stretch(st.button)


@dataclass(frozen=True)
class Who:
    """الفاعل في سجل التدقيق."""
    name: str
    role: str


SYSTEM = Who("النظام", "system")


@dataclass
class Res:
    """نتيجة أي عملية حتمية: ok | noop | warn | block | err | report | dup | heater | claim | fixed | reopen."""
    ok: bool
    kind: str = "ok"
    msg: str = ""
    room: str = ""
    data: dict | None = None


# =============================================================================
# 2) سجل التدقيق (إضافة فقط + سلسلة بصمات) وقفل المحاولات
# =============================================================================
def _audit_hash(prev: str, e: dict) -> str:
    body = {k: e.get(k) for k in ("n", "t", "actor", "role", "action", "target", "note")}
    raw = prev + "|" + json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def audit(db: dict, action: str, target: str, note: str, who: Who, now: float) -> dict:
    """يضيف حركة لسجل التدقيق. لا توجد أي دالة حذف أو تعديل لهذا السجل في التطبيق."""
    log = db["audit"]
    prev = log[-1]["h"] if log else "GENESIS"
    e = {
        "n": len(log) + 1, "t": round(float(now), 3), "actor": clean_text(who.name, 80), "role": who.role,
        "action": clean_text(action, 40), "target": clean_text(target, 120), "note": clean_text(note, 300),
    }
    e["prev"] = prev
    e["h"] = _audit_hash(prev, e)
    log.append(e)
    return e


def verify_audit(entries: list) -> tuple[bool, int]:
    """يتحقق من سلامة السلسلة. يعيد (سليمة؟، فهرس أول خلل أو -1)."""
    prev = "GENESIS"
    for i, e in enumerate(entries):
        try:
            if e["prev"] != prev or e["n"] != i + 1 or e["h"] != _audit_hash(prev, e):
                return False, i
        except (KeyError, TypeError):
            return False, i
        prev = e["h"]
    return True, -1


class AuthGuard:
    """قفل محاولات الدخول: لكل مفتاح (جلسة/عنوان) 3 محاولات ثم 60 ثانية،
    وحد عام عبر كل الجلسات يمنع تدوير الجلسات للتخمين."""

    def __init__(self, max_fails: int = 3, lock_s: int = 60, global_max: int = 12, global_window: int = 600):
        self.max_fails, self.lock_s = max_fails, lock_s
        self.global_max, self.global_window = global_max, global_window
        self._fails: dict = {}
        self._until: dict = {}
        self._glob: list = []
        self._glob_until = 0.0
        self._mu = threading.Lock()

    def remaining(self, keys, now: float) -> int:
        with self._mu:
            r = max([self._until.get(k, 0.0) for k in keys] + [self._glob_until]) - now
        return int(math.ceil(r)) if r > 0 else 0

    def fail(self, keys, now: float) -> None:
        with self._mu:
            for k in keys:
                n = self._fails.get(k, 0) + 1
                if n >= self.max_fails:
                    self._until[k] = now + self.lock_s
                    n = 0
                self._fails[k] = n
            self._glob = [t for t in self._glob if now - t <= self.global_window] + [now]
            if len(self._glob) >= self.global_max:
                self._glob_until = now + self.lock_s
                self._glob = []
            if len(self._until) > 400:                      # تنظيف دوري للذاكرة
                self._until = {k: v for k, v in self._until.items() if v > now}
                self._fails = {k: v for k, v in self._fails.items() if k in self._until or v}

    def ok(self, keys) -> None:
        with self._mu:
            for k in keys:
                self._fails.pop(k, None)
                self._until.pop(k, None)


# =============================================================================
# 3) نموذج البيانات + التحقق + الاستيراد (يشمل نسخ v13 القديمة)
# =============================================================================
def default_contract() -> dict:
    return {
        "type": "fixed", "sla_h": 48, "monthly": 30000, "penalty_per_day": 100, "cap_pct": 10,
        "tm_rate": 80, "tm_hours": 2, "warranty_days": 30, "manager": MANAGER_NAME, "contractor": "مقاول الصيانة",
    }


def default_db(now: float | None = None) -> dict:
    now = time.time() if now is None else now
    return {
        "schema": 1, "created": now,
        "followups": [], "repairs": [], "claims": [],
        "history": {}, "assets": {}, "floor_viol": {}, "streak_start": now,
        "contract": default_contract(), "sci_done": {}, "sci_xp": 0, "settings": {"nfc_base": ""}, "demo": False,
        "audit": [],
    }


CORE_KEYS = tuple(k for k in default_db(0.0) if k != "audit")


def merge_defaults(raw: dict, now: float | None = None) -> dict:
    """يدمج بيانات محمّلة مع الافتراضيات (مفاتيح ناقصة/أنواع خاطئة تُستبدل بالافتراضي)."""
    base = default_db(now)
    for k in CORE_KEYS:
        v = base[k]
        if k not in raw:
            continue
        rv = raw[k]
        if isinstance(v, float) and isinstance(rv, (int, float)) and not isinstance(rv, bool):
            base[k] = float(rv)
        elif isinstance(rv, type(v)):
            base[k] = rv
    c = default_contract()
    if isinstance(raw.get("contract"), dict):
        c.update({k: raw["contract"][k] for k in c if k in raw["contract"]})
    base["contract"] = c
    return base


def _num(x, lo=None, hi=None, default=None):
    try:
        v = float(x)
    except (TypeError, ValueError):
        if default is not None:
            return default
        raise ValueError("رقم غير صالح")
    if math.isnan(v) or math.isinf(v) or (lo is not None and v < lo) or (hi is not None and v > hi):
        if default is not None:
            return default
        raise ValueError("رقم خارج النطاق")
    return v


def _opt_ts(x):
    return _num(x, 0, 4e9) if x not in (None, "", 0) else None


ASSET_RE = re.compile(r"[A-Z]{2}-[1-6][0-9]{2}")


def clean_followup(f: dict) -> dict:
    room = norm_digits(f["room"])
    if not valid_room(room):
        raise ValueError(f"غرفة غير صالحة ({clean_text(room, 8)})")
    cat, state = f["cat"], f["state"]
    if cat not in CATS or state not in STATES:
        raise ValueError("تصنيف أو حالة غير معروفة")
    rc = clean_text(f.get("root_cause", ""), 60)
    return {
        "id": clean_text(f.get("id") or new_id("f"), 40), "room": room, "cat": cat,
        "detail": clean_text(f.get("detail") or CATS[cat]["ar"], 80), "ts": _num(f["ts"], 0, 4e9), "state": state,
        "count": int(_num(f.get("count", 1), 1, 1000)), "not_done": bool(f.get("not_done")),
        "root_cause": rc if rc in ROOT_CAUSES and rc != "غير محدد" else "", "claim": None,
    }


def clean_repair(r: dict) -> dict:
    room = norm_digits(r["room"])
    if not valid_room(room):
        raise ValueError(f"غرفة غير صالحة ({clean_text(room, 8)})")
    item, status = r["item"], r["status"]
    if item not in ITEMS or status not in REP_LABEL:
        raise ValueError("نوع أو حالة بلاغ غير معروفة")
    asset = clean_text(r.get("asset") or "", 12)
    if not ASSET_RE.fullmatch(asset):
        asset = f"{ITEMS[item]['prefix']}-{room}"
    closed_by = r.get("closed_by") if r.get("closed_by") in ("", "resident", "admin") else ""
    return {
        "id": clean_text(r.get("id") or new_id("r"), 40), "room": room, "item": item, "ts": _num(r["ts"], 0, 4e9),
        "status": status, "repeat": int(_num(r.get("repeat", 1), 1, 1000)), "asset": asset,
        "assigned_at": _opt_ts(r.get("assigned_at")), "started_at": _opt_ts(r.get("started_at")),
        "verify_at": _opt_ts(r.get("verify_at")), "fixed_at": _opt_ts(r.get("fixed_at")),
        "closed_by": closed_by or "", "close_reason": clean_text(r.get("close_reason", ""), 120),
        "warranty": bool(r.get("warranty")), "replace": bool(r.get("replace")),
        "by_resident": bool(r.get("by_resident")), "urgent": bool(r.get("urgent")),
        "reopened": int(_num(r.get("reopened", 0), 0, 1000)),
    }


def clean_claim(c: dict) -> dict:
    room = norm_digits(c["room"])
    if not valid_room(room):
        raise ValueError("غرفة غير صالحة في ادعاء")
    return {
        "id": clean_text(c.get("id") or new_id("c"), 40), "room": room, "ts": _num(c["ts"], 0, 4e9),
        "status": c.get("status") if c.get("status") in ("pending", "accepted", "rejected") else "pending",
        "handled_at": _opt_ts(c.get("handled_at")),
    }


def validate_core(d: dict) -> dict:
    """يتحقق من بيانات مستوردة بصرامة ويعيد نسخة نظيفة؛ يرفع ValueError برسالة عربية."""
    if not isinstance(d, dict):
        raise ValueError("البنية غير صالحة")
    out = merge_defaults(d)
    probs: list[str] = []

    def many(key, fn, label):
        res = []
        for i, x in enumerate(d.get(key, []) if isinstance(d.get(key, []), list) else []):
            try:
                res.append(fn(x))
            except (KeyError, TypeError, ValueError, AttributeError) as e:
                probs.append(f"{label} #{i + 1}: {e}")
        return res

    by_room: dict = {}
    for f in many("followups", clean_followup, "متابعة"):
        by_room[f["room"]] = f                              # متابعة واحدة لكل غرفة
    out["followups"] = list(by_room.values())
    out["repairs"] = many("repairs", clean_repair, "بلاغ")
    out["claims"] = many("claims", clean_claim, "ادعاء")
    hist = {}
    for k, v in (d.get("history") or {}).items() if isinstance(d.get("history"), dict) else []:
        m = re.fullmatch(r"([1-6][0-9]{2})\|([a-z]+)", str(k))
        if m and valid_room(m.group(1)) and m.group(2) in CATS:
            hist[str(k)] = int(_num(v, 0, 100000, 0))
    out["history"] = hist
    assets = {}
    for aid, A in (d.get("assets") or {}).items() if isinstance(d.get("assets"), dict) else []:
        if ASSET_RE.fullmatch(str(aid)) and isinstance(A, dict):
            assets[str(aid)] = {"faults": [_num(t, 0, 4e9) for t in A.get("faults", []) if isinstance(t, (int, float))],
                                "fixes": [_num(t, 0, 4e9) for t in A.get("fixes", []) if isinstance(t, (int, float))]}
    out["assets"] = assets
    out["floor_viol"] = {str(k): _num(v, 0, 4e9) for k, v in (d.get("floor_viol") or {}).items()
                         if str(k) in FLOORS and isinstance(v, (int, float))} if isinstance(d.get("floor_viol"), dict) else {}
    out["streak_start"] = _num(d.get("streak_start", time.time()), 0, 4e9, default=time.time())
    out["contract"] = clean_contract(out["contract"])
    out["sci_done"] = {str(k): True for k, v in (d.get("sci_done") or {}).items() if v} if isinstance(d.get("sci_done"), dict) else {}
    out["sci_xp"] = int(_num(d.get("sci_xp", 0), 0, 10 ** 7, 0))
    out["settings"] = {"nfc_base": clean_text((d.get("settings") or {}).get("nfc_base", ""), 120) if isinstance(d.get("settings"), dict) else ""}
    out["demo"] = bool(d.get("demo"))
    out.pop("audit", None)
    if probs:
        raise ValueError("؛ ".join(probs[:3]) + (f" … (+{len(probs) - 3} أخرى)" if len(probs) > 3 else ""))
    return out


# ---- استيراد نسخ المنظومة القديمة (v13 — حفظ المتصفح) ----
_LEG_CAT = {"نظيفة": "clean", "مقفلة": "locked", "مبيد": "pest", "تنزيل سخان": "cook",
            "سحب سخان": "heater", "إنذار نظافة": "hygiene", "سخان ونظافة": "both"}
_LEG_ITEM = {"المكيف": "ac", "تهريب خفيف": "plumb", "كهرباء / فيش": "elec"}


def _leg_state(s) -> str:
    s = str(s or "")
    if "المبيد" in s:
        return "pest_late" if "بعد" in s else "pest_wait"
    for key, code in (("مقفلة", "locked"), ("نظيفة", "clean"), ("يطبخ", "cooking"), ("سبت", "basket"), ("التشيك", "check")):
        if key in s:
            return code
    return "done" if s.strip().startswith("تم") else "check"


def _leg_status(s) -> str:
    s = str(s or "")
    return "verify" if "تأكيد" in s else ("fixed" if "الإصلاح" in s else "open")


def _ms(x):
    if not x:
        return None
    v = float(x)
    return v / 1000.0 if v > 1e11 else v


def convert_legacy_v5(obj: dict) -> tuple[dict, dict]:
    """يحوّل نسخة احتياطية من المنظومة القديمة (v13: {v:5, data:{...}}) إلى نموذج الخادم."""
    data = obj.get("data") if isinstance(obj, dict) else None
    if not isinstance(data, dict):
        raise ValueError("ملف قديم غير صالح")
    skipped = 0
    by_room: dict = {}
    for f in data.get("followups", []) if isinstance(data.get("followups"), list) else []:
        try:
            by_room[norm_digits(f["room_code"])] = clean_followup({
                "id": f.get("id"), "room": f["room_code"], "cat": _LEG_CAT[f["cat"]], "state": _leg_state(f.get("state")),
                "ts": _ms(f.get("ts")) or time.time(), "count": f.get("count", 1), "not_done": f.get("not_done"),
                "root_cause": f.get("root_cause", ""), "detail": f.get("detail")})
        except (KeyError, TypeError, ValueError, AttributeError):
            skipped += 1
    repairs = []
    for r in data.get("repairs", []) if isinstance(data.get("repairs"), list) else []:
        try:
            repairs.append(clean_repair({
                "id": r.get("id"), "room": r["room_code"], "item": _LEG_ITEM[r["item"]], "ts": _ms(r.get("ts")) or time.time(),
                "status": _leg_status(r.get("status")), "repeat": r.get("repeat", 1), "asset": r.get("asset"),
                "assigned_at": _ms(r.get("assignedAt")), "started_at": _ms(r.get("startedAt")),
                "verify_at": _ms(r.get("verifyAt")), "fixed_at": _ms(r.get("fixedAt")),
                "closed_by": "resident" if _leg_status(r.get("status")) == "fixed" else "", "warranty": r.get("warranty"),
                "replace": r.get("replace"), "by_resident": r.get("byResident")}))
        except (KeyError, TypeError, ValueError, AttributeError):
            skipped += 1
    hist = {}
    for k, v in (data.get("history") or {}).items() if isinstance(data.get("history"), dict) else []:
        m = re.match(r"غرفة\s*([0-9]{3}).*_(.+)$", norm_digits(k))
        if m and m.group(2) in _LEG_CAT and valid_room(m.group(1)):
            hist[f"{m.group(1)}|{_LEG_CAT[m.group(2)]}"] = int(_num(v, 0, 100000, 0))
    assets = {}
    for aid, A in (data.get("assets") or {}).items() if isinstance(data.get("assets"), dict) else []:
        if ASSET_RE.fullmatch(str(aid)) and isinstance(A, dict):
            assets[str(aid)] = {"faults": [_ms(t) for t in A.get("faults", []) if t], "fixes": [_ms(t) for t in A.get("fixes", []) if t]}
    lc = data.get("contract") if isinstance(data.get("contract"), dict) else {}
    contract = {"type": "tm" if lc.get("type") == "tm" else "fixed", "sla_h": lc.get("slaH", 48), "monthly": lc.get("monthly", 30000),
                "penalty_per_day": lc.get("penaltyPerDay", 100), "cap_pct": lc.get("capPct", 10), "tm_rate": lc.get("tmRate", 80),
                "tm_hours": lc.get("tmHours", 2), "warranty_days": lc.get("warrantyDays", 30),
                "manager": lc.get("manager", MANAGER_NAME), "contractor": lc.get("contractor", "مقاول الصيانة")}
    core = validate_core({
        "followups": list(by_room.values()), "repairs": repairs, "history": hist, "assets": assets, "contract": contract,
        "floor_viol": {k: _ms(v) for k, v in (data.get("floorViol") or {}).items() if v} if isinstance(data.get("floorViol"), dict) else {},
        "streak_start": _ms(data.get("streakStart")) or time.time()})
    return core, {"followups": len(core["followups"]), "repairs": len(core["repairs"]), "skipped": skipped}


def new_id(prefix: str) -> str:
    return f"{prefix}_{secrets.token_hex(4)}"


# =============================================================================
# 4) المخزن: ذاكرة مشتركة + قفل + كتابة ذرية
# =============================================================================
def default_data_path() -> Path:
    env = os.environ.get("SAKAN_DATA_FILE")
    if env:
        return Path(env)
    base = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
    try:
        probe = base / ".sakan_write_probe"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        return base / DATA_NAME
    except OSError:
        return Path(tempfile.gettempdir()) / DATA_NAME


class Store:
    """مخزن البيانات المشترك. كل التعديلات عبر transact() تحت قفل واحد، والحفظ ذرّي:
    كتابة ملف مؤقت + fsync + os.replace. سجل التدقيق في ملف JSONL منفصل بالإضافة فقط."""

    def __init__(self, path, audit_path=None, clock=time.time):
        self.path = Path(path)
        self.audit_path = Path(audit_path) if audit_path else self.path.with_name(self.path.stem + "_audit.jsonl")
        self._clock = clock
        self.lock = threading.RLock()
        self.guard = AuthGuard()
        self.version = 0
        self.notes: list[str] = []
        self.ephemeral_owner_pin = ""
        self._audit_flushed = 0
        self.db = self._load()

    # ---- تحميل ----
    def _load(self) -> dict:
        now = self._clock()
        db = default_db(now)
        if self.path.exists():
            try:
                raw = json.loads(self.path.read_text(encoding="utf-8"))
                if not isinstance(raw, dict):
                    raise ValueError("الجذر ليس كائناً")
                db = merge_defaults(raw, now)
            except (OSError, ValueError) as e:
                bad = self.path.with_name(f"{self.path.name}.corrupt-{int(now)}")
                try:
                    os.replace(self.path, bad)
                except OSError:
                    pass
                self.notes.append(f"تعذّرت قراءة ملف البيانات ({type(e).__name__}) فنُقل إلى {bad.name} وبدأ ملف جديد")
        db["audit"] = self._load_audit()
        self._audit_flushed = len(db["audit"])
        fresh = []
        if not db["audit"]:
            fresh.append(audit(db, "INIT", "store", "بدء سجل التدقيق", SYSTEM, now))
        for n in self.notes:
            fresh.append(audit(db, "STORE_RECOVERY", "store", n, SYSTEM, now))
        if fresh:
            try:
                self._append_audit(fresh)
                self._audit_flushed = len(db["audit"])
            except OSError as e:
                LOG.warning("تعذّر كتابة سجل التدقيق: %s", e)
        return db

    def _load_audit(self) -> list:
        out: list = []
        try:
            with open(self.audit_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        e = json.loads(line)
                    except ValueError:
                        continue                              # سطر مقطوع (انقطاع أثناء الكتابة)
                    if isinstance(e, dict) and "h" in e and "n" in e:
                        out.append(e)
        except FileNotFoundError:
            pass
        except OSError as e:
            LOG.warning("تعذّرت قراءة سجل التدقيق: %s", e)
        return out

    # ---- كتابة ----
    def _append_audit(self, entries: list) -> None:
        self.audit_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.audit_path, "a", encoding="utf-8") as f:
            for e in entries:
                f.write(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n")
            f.flush()
            os.fsync(f.fileno())

    def _write_core(self, core: dict) -> None:
        data = dict(core)
        data["saved_at"] = self._clock()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_name(f".{self.path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, self.path)                        # كتابة ذرّية: لا يُرى ملف نصف مكتوب أبداً
        finally:
            try:
                if tmp.exists():
                    tmp.unlink()
            except OSError:
                pass

    # ---- واجهة الاستخدام ----
    def snapshot(self) -> dict:
        """نسخة معزولة للقراءة (بدون سجل التدقيق) — آمنة مع تعدد الجلسات."""
        with self.lock:
            return {k: copy.deepcopy(v) for k, v in self.db.items() if k != "audit"}

    def snapshot_v(self) -> tuple[dict, int]:
        with self.lock:
            return {k: copy.deepcopy(v) for k, v in self.db.items() if k != "audit"}, self.version

    def audit_entries(self) -> list:
        with self.lock:
            return list(self.db["audit"])

    def audit_count(self, action: str | None = None) -> int:
        with self.lock:
            return len(self.db["audit"]) if action is None else sum(1 for e in self.db["audit"] if e.get("action") == action)

    def verify(self) -> tuple[bool, int]:
        with self.lock:
            return verify_audit(self.db["audit"])

    def transact(self, fn):
        """ينفّذ fn(db) تحت القفل على نسخة عمل؛ يحفظ فقط إذا تغيّر شيء؛ يتراجع كاملاً عند أي خطأ."""
        with self.lock:
            core_old = {k: v for k, v in self.db.items() if k != "audit"}
            work = copy.deepcopy(core_old)
            work["audit"] = self.db["audit"]
            n0 = len(work["audit"])
            try:
                out = fn(work)
            except Exception:
                del work["audit"][n0:]
                raise
            new_audit = work["audit"][n0:]
            core_new = {k: v for k, v in work.items() if k != "audit"}
            if core_new == core_old and not new_audit:
                return out
            try:
                if new_audit:
                    self._append_audit(new_audit)
            except OSError:
                del work["audit"][n0:]
                raise
            self._audit_flushed = len(work["audit"])
            try:
                self._write_core(core_new)
            except Exception:
                e = audit(work, "PERSIST_FAILED", "store", "تعذّر حفظ ملف البيانات بعد تسجيل الحركة", SYSTEM, self._clock())
                try:
                    self._append_audit([e])
                except OSError:
                    pass
                raise
            self.db.update(core_new)
            self.version += 1
            return out

    def backup_file(self, tag: str, keep: int = 5) -> Path | None:
        """نسخة احتياطية جانبية قبل الاستيراد/التصفير (آخر 5 فقط لكل وسم)."""
        with self.lock:
            if not self.path.exists():
                return None
            dst = self.path.with_name(f"{self.path.stem}.{tag}-{datetime.fromtimestamp(self._clock(), TZ):%Y%m%d-%H%M%S}.json")
            try:
                shutil.copy2(self.path, dst)
                olds = sorted(self.path.parent.glob(f"{self.path.stem}.{tag}-*.json"))
                for p in olds[:-keep]:
                    p.unlink()
                return dst
            except OSError:
                return None


@st.cache_resource(show_spinner=False)
def get_store() -> Store:
    store = Store(default_data_path())
    active_pins(store)        # إن لم يُضبط OWNER_PIN يُولَّد الرمز المؤقت ويُطبع في سجل الخادم فور أول تحميل (لا عند أول محاولة دخول)
    return store


# =============================================================================
# 5) المسار الحتمي: قواعد التشغيل (دوال نقية على db + now؛ بلا أي واجهة)
# =============================================================================
def valid_room(rc) -> bool:
    rc = str(rc or "")
    return bool(ROOM_RE.fullmatch(rc)) and 1 <= int(rc[1:]) <= FLOORS[rc[0]]["count"]


def format_room(rc) -> str:
    rc = str(rc)
    return f"غرفة {rc} ({FLOORS[rc[0]]['name']})" if valid_room(rc) else f"غرفة {rc}"


def floor_rooms(fc: str) -> list:
    return [f"{fc}{i:02d}" for i in range(1, FLOORS[fc]["count"] + 1)]


def get_followup(db: dict, room: str):
    cur = None
    for f in db["followups"]:
        if f["room"] == room:
            cur = f
    return cur


def find_repair(db: dict, rid: str):
    return next((r for r in db["repairs"] if r["id"] == rid), None)


def room_index(db: dict) -> dict:
    """فهرس O(N): آخر متابعة لكل غرفة + البلاغات المفتوحة/بانتظار التأكيد."""
    idx: dict = {}
    for f in db["followups"]:
        idx.setdefault(f["room"], {"f": None, "r": []})["f"] = f
    for r in db["repairs"]:
        if r["status"] in ("open", "verify"):
            idx.setdefault(r["room"], {"f": None, "r": []})["r"].append(r)
    return idx


def shield_reasons(db: dict, room: str, idx: dict | None = None) -> list:
    """أسباب درع العدالة: بلاغ صيانة مفتوح أو مبيد لم يُسلَّم (Poka-Yoke)."""
    idx = idx if idx is not None else room_index(db)
    info = idx.get(room)
    if not info:
        return []
    out = [f"{ITEMS[r['item']]['emoji']} {ITEMS[r['item']]['ar']}" for r in info["r"] if r["status"] == "open"]
    if info["f"] and info["f"]["state"] in ("pest_wait", "pest_late"):
        out.append("🪲 مبيد معلّق")
    return out


def is_vanished(info) -> bool:
    return bool(info and not info["r"] and info["f"] and info["f"]["state"] in VANISH)


def unvisited(db: dict, fc: str, idx: dict | None = None) -> list:
    idx = idx if idx is not None else room_index(db)
    return [r for r in floor_rooms(fc) if r not in idx]


def nearest_unvisited(db: dict, room: str, idx: dict | None = None):
    """الشبكة المتبخرة: يقفز المؤشر لأقرب غرفة لم تُفحص في نفس الدور."""
    if not valid_room(room):
        return None
    unv = unvisited(db, room[0], idx)
    if not unv:
        return None
    cur = int(room)
    return min(unv, key=lambda r: (abs(int(r) - cur), int(r)))


def push_undo(undo, entry: dict) -> None:
    if undo is None:
        return
    undo.append(entry)
    del undo[:-UNDO_LIMIT]


# ---- الجولة اليومية ----
def record_daily(db, room, cat, *, who, now, undo=None) -> Res:
    if not valid_room(room):
        return Res(False, "err", "⚠️ رقم غرفة غير صالح")
    C = CATS.get(cat)
    if not C:
        return Res(False, "err", "⚠️ تصنيف غير معروف")
    loc = format_room(room)
    idx = room_index(db)
    if C["violation"]:                                       # درع العدالة الإجرائية
        reasons = shield_reasons(db, room, idx)
        if reasons:
            why = " + ".join(reasons)
            audit(db, "SHIELD_BLOCKED", loc, f"منع «{C['ar']}» بسبب {why}", who, now)
            return Res(False, "block", f"🛡️ درع العدالة منع «{C['ar']}» على {loc}: يوجد طلب معلّق ({why}) — أصلح العطل قبل المخالفة!", room)
    cur = get_followup(db, room)
    if cur is not None and cur["state"] in REPLACEABLE and cur["cat"] == cat:
        return Res(True, "noop", f"ℹ️ «{C['ar']}» مسجّلة مسبقاً في {loc}", nearest_unvisited(db, room, idx) or room)
    if cur is not None:
        db["followups"].remove(cur)                          # متابعة واحدة لكل غرفة
    hk, cnt = None, 1
    if cat != "locked":
        hk = f"{room}|{cat}"
        db["history"][hk] = db["history"].get(hk, 0) + 1
        cnt = db["history"][hk]
    fid = new_id("f")
    db["followups"].append({
        "id": fid, "room": room, "cat": cat, "detail": C["ar"], "ts": now, "state": C["state"], "count": cnt,
        "not_done": bool(C["violation"] and cnt >= 2), "root_cause": "", "claim": None,
    })
    entry = {"type": "daily", "fid": fid, "room": room, "state": C["state"], "replaced": copy.deepcopy(cur), "hist": hk, "viol": None}
    if C["streak"]:                                          # تنزيل السخان طوعاً لا يكسر السلسلة
        fc = room[0]
        entry["viol"] = {"fc": fc, "prev": db["floor_viol"].get(fc), "set": now}
        db["floor_viol"][fc] = now
        audit(db, "STREAK_BROKEN", FLOORS[fc]["name"], f"انكسرت سلسلة الدور بسبب «{C['ar']}»", who, now)
    push_undo(undo, entry)
    audit(db, "RECORD_DAILY", loc, f"{C['ar']} (مرّة {cnt})", who, now)
    return Res(True, "ok", f"✅ سُجّل «{C['ar']}» في {loc}", nearest_unvisited(db, room) or room, {"fid": fid})


def record_maint(db, room, item, *, who, now, undo=None, by_resident=False) -> Res:
    if not valid_room(room):
        return Res(False, "err", "⚠️ رقم غرفة غير صالح")
    if item not in ITEMS:
        return Res(False, "err", "⚠️ نوع عطل غير معروف")
    I, loc = ITEMS[item], format_room(room)
    for r in db["repairs"]:
        if r["room"] == room and r["item"] == item and r["status"] in ("open", "verify"):
            return Res(True, "dup", f"ℹ️ بلاغ {I['ar']} في {loc} مسجّل مسبقاً", nearest_unvisited(db, room) or room, {"rid": r["id"]})
    aid = f"{I['prefix']}-{room}"
    A = db["assets"].setdefault(aid, {"faults": [], "fixes": []})
    last_fix = max(A["fixes"]) if A["fixes"] else 0
    warranty = bool(last_fix and now - last_fix <= db["contract"]["warranty_days"] * DAY)
    A["faults"].append(now)
    replace = sum(1 for t in A["faults"] if now - t <= 60 * DAY) >= 3
    rid = new_id("r")
    db["repairs"].append({
        "id": rid, "room": room, "item": item, "ts": now, "status": "open", "repeat": 1, "asset": aid,
        "assigned_at": None if by_resident else now, "started_at": None, "verify_at": None, "fixed_at": None,
        "closed_by": "", "close_reason": "", "warranty": warranty, "replace": replace, "by_resident": by_resident,
        "urgent": False, "reopened": 0,
    })
    push_undo(undo, {"type": "maint", "rid": rid, "room": room, "aid": aid, "fault_ts": now})
    audit(db, "RECORD_MAINT", loc, f"{I['ar']} + تفعيل درع العدالة (أصل {aid})", who, now)
    note = ""
    if warranty:
        d = int((now - last_fix) // DAY)
        audit(db, "WARRANTY_CLAIM", aid, f"أُصلح قبل {d} يوم — مطالبة ضمان على حساب المقاول (0 ريال)", who, now)
        note += f" • 🛡️ ضمان: أُصلح قبل {d} يوم (على حساب المقاول)"
    if replace:
        audit(db, "REPLACE_RULE", aid, "3 أعطال خلال 60 يوماً ← استبدال بدل إصلاح", who, now)
        note += " • ♻️ يُوصى بالاستبدال (3 أعطال/60 يوماً)"
    return Res(True, "ok", f"🛠️ سُجّل بلاغ {I['emoji']} {I['ar']} في {loc} — الغرفة محمية بدرع العدالة 🛡️{note}",
               nearest_unvisited(db, room) or room, {"rid": rid, "aid": aid, "warranty": warranty, "replace": replace})


def undo_last(db, undo, *, who, now) -> Res:
    """تراجع متعدد حتى 30 خطوة (الأمان النفسي): يتحقق أن لا أحد غيّر السجل بعدك."""
    if not undo:
        return Res(False, "noop", "ℹ️ لا توجد حركة للتراجع عنها")
    a = undo.pop()
    t, room = a.get("type"), a.get("room", "")
    if t == "daily":
        f = next((x for x in db["followups"] if x["id"] == a["fid"]), None)
        if f is None or f["state"] != a["state"]:
            return Res(False, "warn", "⚠️ تعذّر التراجع: تغيّرت حالة الغرفة بواسطة مستخدم آخر", room)
        db["followups"].remove(f)
        if a.get("replaced"):
            db["followups"].append(a["replaced"])
        hk = a.get("hist")
        if hk and db["history"].get(hk, 0) > 0:
            db["history"][hk] -= 1
            if db["history"][hk] == 0:
                del db["history"][hk]
        v = a.get("viol")
        if v and db["floor_viol"].get(v["fc"]) == v["set"]:
            if v["prev"]:
                db["floor_viol"][v["fc"]] = v["prev"]
            else:
                db["floor_viol"].pop(v["fc"], None)
    elif t == "maint":
        r = find_repair(db, a["rid"])
        if r is None or r["status"] != "open" or r.get("started_at"):
            return Res(False, "warn", "⚠️ تعذّر التراجع: تقدّم العمل على البلاغ", room)
        db["repairs"].remove(r)
        A = db["assets"].get(a.get("aid") or "")
        if A and a.get("fault_ts") in A["faults"]:
            A["faults"].remove(a["fault_ts"])
    elif t == "clear":
        have_f = {f["id"] for f in db["followups"]}
        have_r = {r["id"] for r in db["repairs"]}
        db["followups"].extend(f for f in a["followups"] if f["id"] not in have_f)
        db["repairs"].extend(r for r in a["repairs"] if r["id"] not in have_r)
        for aid, ts_list in a.get("faults", {}).items():
            db["assets"].setdefault(aid, {"faults": [], "fixes": []})["faults"].extend(ts_list)
    else:
        return Res(False, "err", "⚠️ حركة غير معروفة")
    audit(db, "UNDO", format_room(room) if room else "—", "تراجع فوري (الأمان النفسي)", who, now)
    return Res(True, "ok", f"↩️ تم التراجع في غرفة {room}", room)


def clear_room(db, room, *, who, now, undo=None) -> Res:
    if not valid_room(room):
        return Res(False, "err", "⚠️ رقم غرفة غير صالح")
    fl = [f for f in db["followups"] if f["room"] == room]
    rp = [r for r in db["repairs"] if r["room"] == room and r["status"] != "fixed"]
    if not fl and not rp:
        return Res(False, "noop", "ℹ️ لا يوجد شيء لتصفيره في هذه الغرفة")
    faults: dict = {}
    for r in rp:
        A = db["assets"].get(r.get("asset") or "")
        if A and r["ts"] in A["faults"]:
            A["faults"].remove(r["ts"])
            faults.setdefault(r["asset"], []).append(r["ts"])
    db["followups"] = [f for f in db["followups"] if f["room"] != room]
    db["repairs"] = [r for r in db["repairs"] if not (r["room"] == room and r["status"] != "fixed")]
    push_undo(undo, {"type": "clear", "room": room, "followups": copy.deepcopy(fl), "repairs": copy.deepcopy(rp), "faults": faults})
    audit(db, "CLEAR_ROOM", format_room(room), f"تصفير حالة الغرفة ({len(fl)} متابعة، {len(rp)} بلاغ) — قابل للتراجع", who, now)
    return Res(True, "ok", f"🧹 صُفّرت حالة {format_room(room)} (يمكنك التراجع)", room)


# ---- سبت المُسلّم وادعاءات الساكن ----
def mark_basket(db, fid, *, who, now) -> Res:
    f = next((x for x in db["followups"] if x["id"] == fid), None)
    if f is None:
        return Res(False, "err", "⚠️ السجل غير موجود")
    f["state"], f["ts"], f["claim"] = "basket", now, None
    audit(db, "BASKET_RETURN", format_room(f["room"]), "تسليم السخان في سبت المُسلّم", who, now)
    return Res(True, "heater", f"🌟 بطل يا راعي {format_room(f['room'])}! تم توثيق تسليم السخان.")


def handle_claim(db, cid, accept, *, who, now) -> Res:
    c = next((x for x in db["claims"] if x["id"] == cid), None)
    if c is None or c["status"] != "pending":
        return Res(False, "warn", "⚠️ الادعاء غير متاح للمراجعة")
    c["status"], c["handled_at"] = ("accepted" if accept else "rejected"), now
    loc = format_room(c["room"])
    if accept:
        cur = get_followup(db, c["room"])
        if cur is None:
            db["followups"].append({"id": new_id("f"), "room": c["room"], "cat": "cook", "detail": "سخان سُلّم في السبت (ادعاء مؤكد)",
                                    "ts": now, "state": "basket", "count": 1, "not_done": False, "root_cause": "", "claim": None})
        elif cur["state"] in ("check", "cooking", "clean", "locked"):
            cur["state"], cur["ts"] = "basket", now
    audit(db, "CLAIM_ACCEPTED" if accept else "CLAIM_REJECTED", loc, "مراجعة ادعاء تسليم السخان", who, now)
    return Res(True, "ok", ("✅ اعتُمد ادعاء التسليم في " if accept else "❌ رُفض ادعاء التسليم في ") + loc)


def resident_report(db, room, item, *, who, now) -> Res:
    if not valid_room(room):
        return Res(False, "err", "⚠️ رقم غرفة غير صالح")
    recent = sum(1 for r in db["repairs"] if r["room"] == room and r.get("by_resident") and now - r["ts"] < DAY)
    if recent >= RES_REPORT_LIMIT:
        return Res(False, "warn", "⚠️ وصلت الحد اليومي للبلاغات من هذه الغرفة — تواصل مع المشرف مباشرة")
    res = record_maint(db, room, item, who=who, now=now, undo=None, by_resident=True)
    return Res(res.ok, "dup" if res.kind == "dup" else ("report" if res.ok else res.kind), res.msg, room, res.data)


def resident_heater(db, room, *, who, now) -> Res:
    """تأكيد ثنائي سبق في الواجهة. إذا سجّل المشرف «يطبخ» يُغلق ذاتياً؛ وفي غير ذلك يُسجَّل ادعاء
    يراجعه المشرف ولا يُمسح أي سجل للمشرف أبداً."""
    if not valid_room(room):
        return Res(False, "err", "⚠️ رقم غرفة غير صالح")
    cur = get_followup(db, room)
    if cur is not None and cur["state"] == "cooking":
        return mark_basket(db, cur["id"], who=who, now=now)
    mine = [c for c in db["claims"] if c["room"] == room and now - c["ts"] < DAY]
    if any(c["status"] == "pending" for c in mine):
        return Res(True, "claim", "ℹ️ تأكيدك مسجّل ويُراجع", room)
    if len(mine) >= RES_CLAIM_LIMIT:
        return Res(False, "warn", "⚠️ وصلت الحد اليومي — تواصل مع المشرف مباشرة")
    db["claims"].append({"id": new_id("c"), "room": room, "ts": now, "status": "pending", "handled_at": None})
    audit(db, "RESIDENT_HEATER_CLAIM", format_room(room), "الساكن يؤكد تسليم السخان — يراجعه المشرف (لا يُمسح أي سجل)", who, now)
    return Res(True, "claim", "🙏 وصل تأكيدك", room)


def resident_verify(db, rid, ok, *, who, now, room=None) -> Res:
    r = find_repair(db, rid)
    if r is None or r["status"] != "verify" or (room is not None and r["room"] != room):
        return Res(False, "warn", "⚠️ هذا البلاغ ليس بانتظار تأكيدك")
    loc, I = format_room(r["room"]), ITEMS[r["item"]]
    if ok:
        r["status"], r["fixed_at"], r["closed_by"] = "fixed", now, "resident"
        if r.get("asset"):
            db["assets"].setdefault(r["asset"], {"faults": [], "fixes": []})["fixes"].append(now)
        audit(db, "RESIDENT_VERIFIED_OK", loc, f"تأكيد الساكن: {I['ar']}", who, now)
        return Res(True, "fixed", f"🌟 شكراً! أُغلق البلاغ ({I['ar']})", r["room"])
    r["status"], r["repeat"], r["urgent"] = "open", r["repeat"] + 1, True
    r["reopened"] = r.get("reopened", 0) + 1
    r["started_at"] = r["verify_at"] = r["fixed_at"] = None  # الزمن يستمر من أول بلاغ (لا مهلة جديدة للمقاول)
    audit(db, "RESIDENT_REJECTED", loc, f"إعادة فتح بأولوية عاجلة: {I['ar']}", who, now)
    return Res(True, "reopen", f"🔁 أُعيد فتح البلاغ ({I['ar']}) بأولوية عاجلة", r["room"])


# ---- مسار الفني والمراجعة ----
def assign_repair(db, rid, *, who, now) -> Res:
    r = find_repair(db, rid)
    if r is None or r["status"] != "open":
        return Res(False, "warn", "⚠️ البلاغ غير متاح للتوجيه")
    if r.get("assigned_at"):
        return Res(True, "noop", "ℹ️ البلاغ موجّه مسبقاً")
    r["assigned_at"] = now
    audit(db, "REPAIR_ASSIGNED", format_room(r["room"]), f"وُجّه للفني: {ITEMS[r['item']]['ar']}", who, now)
    return Res(True, "ok", f"📤 وُجّه بلاغ {format_room(r['room'])} للفني")


def start_repair(db, rid, *, who, now) -> Res:
    r = find_repair(db, rid)
    if r is None or r["status"] != "open":
        return Res(False, "warn", "⚠️ البلاغ غير متاح")
    r["assigned_at"] = r.get("assigned_at") or now
    r["started_at"] = r.get("started_at") or now
    audit(db, "REPAIR_STARTED", format_room(r["room"]), f"بدأ الإصلاح: {ITEMS[r['item']]['ar']}", who, now)
    return Res(True, "ok", f"🔧 بدأ العمل في {format_room(r['room'])}")


def fix_repair(db, rid, *, who, now) -> Res:
    r = find_repair(db, rid)
    if r is None or r["status"] != "open":
        return Res(False, "warn", "⚠️ البلاغ غير متاح")
    r["status"], r["verify_at"] = "verify", now
    r["assigned_at"] = r.get("assigned_at") or now
    r["started_at"] = r.get("started_at") or now
    audit(db, "REPAIR_TO_VERIFY", format_room(r["room"]), f"أفاد الفني بالإصلاح: {ITEMS[r['item']]['ar']} — بانتظار تأكيد الساكن", who, now)
    return Res(True, "ok", f"✅ أُرسل بلاغ {format_room(r['room'])} لتأكيد الساكن")


def bump_repair(db, rid, *, who, now) -> Res:
    r = find_repair(db, rid)
    if r is None or r["status"] != "open":
        return Res(False, "warn", "⚠️ البلاغ غير متاح")
    r["repeat"] += 1
    audit(db, "REPAIR_PENDING", format_room(r["room"]), f"لم يُصلَح بعد ({ITEMS[r['item']]['ar']}) — مرّة {r['repeat']}", who, now)
    return Res(True, "ok", f"⏳ سُجّل أن بلاغ {format_room(r['room'])} لم يُصلَح بعد")


def admin_close(db, rid, reason, *, who, now) -> Res:
    """إغلاق إداري لبلاغ لم يردّ عليه الساكن: يُسجَّل بوضوح (closed_by=admin) ولا يُحتسب كتأكيد ساكن."""
    r = find_repair(db, rid)
    if r is None or r["status"] != "verify":
        return Res(False, "warn", "⚠️ الإغلاق الإداري لبلاغ بانتظار تأكيد الساكن فقط")
    reason = clean_text(reason, 120)
    if len(reason) < 3:
        return Res(False, "warn", "⚠️ اكتب سبب الإغلاق الإداري (3 أحرف على الأقل)")
    r["status"], r["fixed_at"], r["closed_by"], r["close_reason"] = "fixed", now, "admin", reason
    if r.get("asset"):
        db["assets"].setdefault(r["asset"], {"faults": [], "fixes": []})["fixes"].append(now)
    audit(db, "ADMIN_CLOSE", format_room(r["room"]), f"إغلاق إداري بدون تأكيد الساكن: {reason}", who, now)
    return Res(True, "ok", f"🔒 أُغلق بلاغ {format_room(r['room'])} إدارياً")


def resolve_check(db, fid, *, who, now) -> Res:
    f = next((x for x in db["followups"] if x["id"] == fid), None)
    if f is None:
        return Res(False, "err", "⚠️ السجل غير موجود")
    f["state"], f["not_done"], f["ts"] = "done", False, now
    audit(db, "CHECK_DONE", format_room(f["room"]), f["detail"], who, now)
    return Res(True, "ok", f"✅ تم ضبط {format_room(f['room'])}")


def repeat_check(db, fid, *, who, now) -> Res:
    f = next((x for x in db["followups"] if x["id"] == fid), None)
    if f is None:
        return Res(False, "err", "⚠️ السجل غير موجود")
    f["count"], f["not_done"], f["ts"] = f["count"] + 1, True, now
    audit(db, "CHECK_REPEAT", format_room(f["room"]), f"مرّة {f['count']}", who, now)
    return Res(True, "ok", f"❗ سُجّل أن {format_room(f['room'])} لم يُضبط (مرّة {f['count']})")


def set_root_cause(db, fid, cause, *, who, now) -> Res:
    f = next((x for x in db["followups"] if x["id"] == fid), None)
    if f is None or cause not in ROOT_CAUSES:
        return Res(False, "err", "⚠️ سبب غير صالح")
    f["root_cause"] = "" if cause == "غير محدد" else cause
    audit(db, "ISHIKAWA", format_room(f["room"]), f["root_cause"] or "مسح السبب", who, now)
    return Res(True, "ok", "🐟 حُفظ السبب الجذري")


def deliver_pest(db, fid, *, who, now) -> Res:
    f = next((x for x in db["followups"] if x["id"] == fid), None)
    if f is None or f["state"] not in ("pest_wait", "pest_late"):
        return Res(False, "warn", "⚠️ السجل غير متاح")
    f["state"], f["ts"] = "check", now
    audit(db, "PEST_DELIVERED", format_room(f["room"]), "وصول المبيد", who, now)
    return Res(True, "ok", f"✅ وصل المبيد لـ {format_room(f['room'])}")


def pest_late(db, fid, *, who, now) -> Res:
    f = next((x for x in db["followups"] if x["id"] == fid), None)
    if f is None or f["state"] not in ("pest_wait", "pest_late"):
        return Res(False, "warn", "⚠️ السجل غير متاح")
    f["state"] = "pest_late"
    audit(db, "PEST_LATE", format_room(f["room"]), "لم يُسلّم المبيد بعد", who, now)
    return Res(True, "ok", f"⚠️ سُجّل تأخر المبيد في {format_room(f['room'])}")


def expire_resolved(db, now, *, who=SYSTEM) -> int:
    """إعادة ضبط تلقائية: الغرف المنجزة (نظيفة/تم/في السبت) تعود بيضاء بعد 5 أيام لتُفحص في الدورة التالية."""
    keep, gone = [], []
    for f in db["followups"]:
        (gone if f["state"] in RESOLVED and now - f["ts"] > RESET_DAYS * DAY else keep).append(f)
    if gone:
        db["followups"] = keep
        audit(db, "RESOLVED_EXPIRED", "السكن", f"عادت {len(gone)} غرفة بيضاء بعد {RESET_DAYS} أيام", who, now)
    return len(gone)


def sci_award(db, key, *, who, now) -> int:
    if db["sci_done"].get(key):
        return 0
    db["sci_done"][key] = True
    db["sci_xp"] = int(db.get("sci_xp", 0)) + 15
    audit(db, "SCI_RECALL", key, "+15 XP استرجاع نشط", who, now)
    return 15


def clean_contract(c: dict) -> dict:
    c = c if isinstance(c, dict) else {}
    d = default_contract()
    return {
        "type": c.get("type") if c.get("type") in ("fixed", "tm") else "fixed",
        "sla_h": _num(c.get("sla_h"), 1, 720, d["sla_h"]), "monthly": _num(c.get("monthly"), 0, 1e9, d["monthly"]),
        "penalty_per_day": _num(c.get("penalty_per_day"), 0, 1e7, d["penalty_per_day"]), "cap_pct": _num(c.get("cap_pct"), 0, 100, d["cap_pct"]),
        "tm_rate": _num(c.get("tm_rate"), 0, 1e6, d["tm_rate"]), "tm_hours": _num(c.get("tm_hours"), 0, 1000, d["tm_hours"]),
        "warranty_days": _num(c.get("warranty_days"), 0, 3650, d["warranty_days"]),
        "manager": clean_text(c.get("manager"), 60) or d["manager"], "contractor": clean_text(c.get("contractor"), 60) or d["contractor"],
    }


def set_contract(db, new, *, who, now) -> Res:
    old = db["contract"]
    db["contract"] = clean_contract({**old, **new})
    diff = [k for k in old if old[k] != db["contract"][k]]
    if diff:
        audit(db, "CONTRACT_EDIT", "العقد", "تعديل: " + "، ".join(diff), who, now)
    return Res(True, "ok", "💼 حُفظت بنود العقد")


# ---- مؤشرات وسلاسل ----
def streak_days(db: dict, fc: str, now: float) -> int:
    base = db["floor_viol"].get(fc) or db["streak_start"]
    return int(max(0.0, now - base) // DAY)


BADGES = ((30, "🥇 ذهبي"), (14, "🥈 فضي"), (7, "🥉 برونزي"))


def badge_for(d: int) -> str:
    return next((lbl for n, lbl in BADGES if d >= n), "")


def next_badge_gap(d: int):
    return next((n - d for n in (7, 14, 30) if n > d), None)


def compute_kpis(db: dict, now: float) -> dict:
    latest: dict = {}
    for f in db["followups"]:
        latest[f["room"]] = f
    insp = [f for f in latest.values() if f["state"] != "locked"]
    checked = len(insp)
    compliant = sum(1 for f in insp if f["state"] in RESOLVED)
    sla_s = db["contract"]["sla_h"] * 3600
    sla = sum(1 for r in db["repairs"] if r["status"] == "open" and now - r["ts"] >= sla_s) \
        + sum(1 for f in db["followups"] if f["state"] in ("pest_wait", "pest_late") and now - f["ts"] >= sla_s)
    basket = sum(1 for f in db["followups"] if f["state"] == "basket")
    confirmed = sum(1 for r in db["repairs"] if r["status"] == "fixed" and r.get("closed_by") == "resident")
    xp = compliant * 15 + basket * 25 + confirmed * 30 + int(db.get("sci_xp", 0))
    review = sum(1 for f in db["followups"] if f["state"] in ("cooking", "check", "pest_wait", "pest_late")) \
        + sum(1 for r in db["repairs"] if r["status"] in ("open", "verify")) + sum(1 for c in db["claims"] if c["status"] == "pending")
    lvl = "🌱 المستوى 1: التأسيس الذكي"
    if xp >= 400:
        lvl = "🏆 المستوى 4: قيادة ابتكارية محصّنة"
    elif xp >= 200:
        lvl = "🚀 المستوى 3: بيئة تعاونية نشطة"
    elif xp >= 90:
        lvl = "🌟 المستوى 2: انطلاقة الجودة"
    return {"checked": checked, "cov": round(checked / TOTAL_ROOMS * 100), "comp": round(compliant / checked * 100) if checked else 0,
            "sla": sla, "xp": xp, "lvl": lvl, "review": review, "compliant": compliant}


def sample_label(n: int) -> tuple[str, str]:
    """قانون الأعداد الصغيرة: ملصق صادق لحجم العينة."""
    if n < 5:
        return "عينة صغيرة جداً", "إشارة للفحص، لا حكم ولا عقوبة"
    if n < 20:
        return "عينة محدودة", "اتجاه أولي — راقب أسبوعاً آخر"
    return "عينة مقبولة", "يمكن البناء عليها مع الحذر"


# تقديرات تقريبية قابلة للمراجعة (ريال): (تكلفة وقائية للغرفة، خسارة محتملة للغرفة)
PARETO = {
    "plumb": (20, 400, "مهندس السباكة", "💧", "صوبر السيفونات"),
    "ac": (30, 900, "مهندس التكييف", "❄️", "ليّ التصريف والفلاتر"),
}


def predictive_alerts(db: dict) -> list:
    """باريتو 80/20: عطلان أو أكثر من نفس النوع في نفس الدور = بؤرة تستحق مسحاً وقائياً."""
    groups: dict = {}
    for r in db["repairs"]:
        if r["status"] != "fixed" and r["item"] in PARETO:
            groups.setdefault((r["room"][0], r["item"]), set()).add(r["room"])
    out = []
    sla = int(db["contract"]["sla_h"])
    for (fc, item), rooms in groups.items():
        if len(rooms) < 2:
            continue
        rooms = sorted(rooms)
        prev, loss, eng, emo, what = PARETO[item]
        n, fname, rl = len(rooms), FLOORS[fc]["name"], "، ".join(rooms)
        saving = round((n * loss - n * prev) / (n * loss) * 100)
        if item == "plumb":
            script = (f"السلام عليكم يا {eng} {emo}\nعندنا {n} غرف في *{fname}* ({rl}) فيها تهريب مياه (صوبر سيفون). "
                      f"جهّز معك {n + 2} عوامات صوبر وعدتك، نمسح الدور كامل في 15 دقيقة ونقفلها اليوم ✅")
        else:
            script = (f"حياك الله يا {eng} {emo}\nجمعت لك بلاغات *{fname}* ({rl}) في خط سير واحد لتوفير وقتك ({what}). "
                      f"نبدأ بالدور الحين ونقفلها قبل {sla} ساعة ✅")
        out.append({
            "item": item, "floor": fc, "rooms": rooms, "n": n,
            "title": f"{emo} بؤرة {ITEMS[item]['ar']} (باريتو 80/20) في {fname} ({n} غرف: {rl})",
            "action": f"{'اجتماع سباك 10 دقائق + ' if item == 'plumb' else ''}مسح وقائي لـ {what} في {fname} بزيارة واحدة.",
            "math": f"تكلفة وقائية ~{n * prev} ريال تمنع خسارة ~{n * loss} ريال (وفر ~{saving}%) — أرقام تقريبية قابلة للمراجعة.",
            "script": script,
        })
    out.sort(key=lambda a: (-a["n"], a["floor"], a["item"]))
    return out


def transparency_stages(r: dict) -> list:
    """الشفافية التشغيلية: 4 مراحل مرئية للساكن (اسم، منجزة؟، وقت)."""
    v = r["status"] in ("verify", "fixed")
    s3 = v or bool(r.get("started_at"))
    s2 = s3 or bool(r.get("assigned_at"))
    return [(TR_STAGES[0], True, r["ts"]), (TR_STAGES[1], s2, r.get("assigned_at")),
            (TR_STAGES[2], s3, r.get("started_at")), (TR_STAGES[3], v, r.get("verify_at"))]


def repair_end(r: dict, now: float) -> float:
    """نهاية الزمن المحتسب على المقاول: الآن للمفتوح، وإلا لحظة إفادة الفني بالإصلاح."""
    if r["status"] == "open":
        return now
    return r.get("verify_at") or r.get("fixed_at") or r["ts"]


def contract_calc(db: dict, now: float) -> dict:
    """حسميات المقاول: سعر ثابت (حسم/يوم + سقف %) أو قطع وزمن (ساعات غير مستحقة)."""
    C, ms = db["contract"], month_start(now)
    rows, warr = [], []
    for r in db["repairs"]:
        end = repair_end(r, now)
        if end < ms:
            continue
        if r.get("warranty"):
            warr.append(r)
            continue
        late_h = (end - r["ts"]) / 3600.0 - C["sla_h"]
        if late_h > 0:
            rows.append({"r": r, "late_h": late_h, "days": int(math.ceil(late_h / 24.0)), "open": r["status"] == "open"})
    raw = sum(x["days"] for x in rows) * C["penalty_per_day"] if C["type"] == "fixed" else 0
    cap = C["monthly"] * C["cap_pct"] / 100.0
    return {"rows": rows, "warranty": warr, "raw": raw, "cap": cap, "due": min(raw, cap), "capped": raw > cap,
            "tm_saved": len(warr) * C["tm_hours"] * C["tm_rate"] if C["type"] == "tm" else 0}


def service_recovery(db: dict, now: float) -> dict:
    """مؤشر استعادة الخدمة: من البلاغات المتعثرة (تأخر أو إعادة فتح) كم استُعيد بتأكيد الساكن."""
    sla = db["contract"]["sla_h"] * 3600
    failed = [r for r in db["repairs"] if r.get("reopened", 0) > 0 or r["repeat"] > 1 or (repair_end(r, now) - r["ts"]) > sla]
    rec = [r for r in failed if r["status"] == "fixed" and r.get("closed_by") == "resident"]
    return {"failed": len(failed), "recovered": len(rec), "pending": sum(1 for r in failed if r["status"] != "fixed"),
            "rate": round(len(rec) / len(failed) * 100) if failed else None}


def asset_rows(db: dict, now: float) -> list:
    wd = db["contract"]["warranty_days"]
    rows = []
    for aid, A in db["assets"].items():
        f60 = sum(1 for t in A["faults"] if now - t <= 60 * DAY)
        last_fix = max(A["fixes"]) if A["fixes"] else 0
        wleft = int(wd - (now - last_fix) // DAY) if last_fix else -1
        advice = "♻️ استبدال + سبب جذري (إيشيكاوا)" if f60 >= 3 else ("🛡️ أي عطل الآن على المقاول" if wleft > 0 else ("👀 راقب" if f60 >= 2 else "—"))
        rows.append({"aid": aid, "f60": f60, "total": len(A["faults"]), "last_fix": last_fix, "wleft": wleft, "advice": advice})
    rows.sort(key=lambda r: (-r["f60"], r["aid"]))
    return rows


def replace_core(db, core, *, who, now, why) -> Res:
    n_f, n_r = len(core["followups"]), len(core["repairs"])
    for k in CORE_KEYS:
        db[k] = copy.deepcopy(core[k])
    audit(db, why, "المنظومة", f"استبدال بيانات التشغيل: {n_f} متابعة، {n_r} بلاغ (السجل الدائم لم يُمس)", who, now)
    return Res(True, "ok", f"✅ تم الاستيراد: {n_f} متابعة و{n_r} بلاغ")


def reset_operational(db, *, who, now) -> Res:
    n_f, n_r = len(db["followups"]), len(db["repairs"])
    fresh = default_db(now)
    for k in ("followups", "repairs", "claims", "history", "assets", "floor_viol", "streak_start", "demo"):
        db[k] = fresh[k]
    audit(db, "FACTORY_RESET", "المنظومة", f"تصفير بيانات التشغيل ({n_f} متابعة، {n_r} بلاغ) — السجل الدائم والعقد محفوظان", who, now)
    return Res(True, "ok", "🗑️ صُفّرت بيانات التشغيل (السجل الدائم محفوظ)")


def seed_demo(db, *, who, now) -> Res:
    if db["followups"] or db["repairs"]:
        return Res(False, "warn", "⚠️ التحميل التجريبي مسموح فقط على قاعدة فارغة")

    def fu(room, cat, ago, count=1, not_done=False, root=""):
        C = CATS[cat]
        state = {"clean": "clean", "cook": "cooking", "heater": "check", "pest": "pest_wait"}[cat]
        db["followups"].append({"id": new_id("f"), "room": room, "cat": cat, "detail": C["ar"], "ts": now - ago, "state": state,
                                "count": count, "not_done": not_done, "root_cause": root, "claim": None})
        db["history"][f"{room}|{cat}"] = count

    def rp(room, item, ago, status="open", **kw):
        aid = f"{ITEMS[item]['prefix']}-{room}"
        r = {"id": new_id("r"), "room": room, "item": item, "ts": now - ago, "status": status, "repeat": 1, "asset": aid,
             "assigned_at": now - ago, "started_at": None, "verify_at": None, "fixed_at": None, "closed_by": "", "close_reason": "",
             "warranty": False, "replace": False, "by_resident": False, "urgent": False, "reopened": 0}
        r.update(kw)
        db["repairs"].append(r)
        A = db["assets"].setdefault(aid, {"faults": [], "fixes": []})
        A["faults"].append(now - ago)
        if r["fixed_at"]:
            A["fixes"].append(r["fixed_at"])

    for rm in ("101", "105", "301", "302", "303", "304", "305", "307"):
        if rm != "304":
            fu(rm, "clean", 2 * 3600)
    db["followups"] = [f for f in db["followups"] if f["room"] != "304"]
    fu("102", "cook", 3600)
    fu("304", "heater", 4 * DAY, count=2, not_done=True, root="نقص تجهيزات بالمبنى")
    fu("203", "pest", 30 * 3600)
    rp("103", "ac", 5 * 3600)
    rp("404", "plumb", 50 * 3600)
    rp("407", "plumb", 6 * 3600, "verify", started_at=now - 3 * 3600, verify_at=now - 3600)
    rp("205", "ac", 3 * DAY + 7200, "fixed", started_at=now - 3 * DAY, verify_at=now - 3 * DAY + 1800,
       fixed_at=now - 3 * DAY + 3600, closed_by="resident")
    db["streak_start"] = now - 16 * DAY
    db["floor_viol"] = {"3": now - 4 * DAY, "5": now - 9 * DAY, "6": now - 31 * DAY}
    db["demo"] = True
    audit(db, "DEMO_SEED", "المنظومة", "تحميل بيانات تجريبية (قاعدة فارغة)", who, now)
    return Res(True, "ok", "🧪 حُمّلت بيانات تجريبية")


def tag_key(secret: str, room: str) -> str:
    return hmac.new(secret.encode("utf-8"), f"room:{room}".encode("utf-8"), hashlib.sha256).hexdigest()[:10]


def tag_ok(secret: str, room: str, k: str) -> bool:
    return (not secret) or hmac.compare_digest(tag_key(secret, room), (k or "").lower())


# =============================================================================
# 6) المسار اللغوي: الإملاء الذكي (NLP) + صياغة الرسائل + الترجمة للأوردو
#    قاعدة صارمة: هذه الدوال تقترح نوايا ونصوصاً فقط ولا تغيّر البيانات.
#    التنفيذ الفعلي دائماً عبر run_intent → المسار الحتمي (درع العدالة، التحقق، التدقيق).
# =============================================================================
_PUNCT = re.compile("[،؛؟,.;:!?()\\[\\]{}«»\"'`~@#$%^&*_+=|\\\\/<>\\-–—]")
_DIAC = re.compile("[ً-ٰٟـ]")
_NORM_MAP = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه"})


def norm_ar(s: str) -> str:
    return _DIAC.sub("", str(s)).translate(_NORM_MAP)


def _nset(words) -> frozenset:
    return frozenset(norm_ar(w) for w in words.split())


NEG = _nset("مو ما مش مب ليس بدون لا غير مافي بلا ماهو مهو")
FILL_BEFORE = _nset("في فيه فيها عنده عندها")
OK_WORDS = _nset("سليم سليمة شغال شغالة تمام زين ممتاز ممتازة يشتغل طيب مضبوط")
NEG_CONT = _nset("خربان خربانة خراب عطلان عطل معطل مكسور تعبان يسرب يهرب يقطر فيه فيها في شي شيء مشكلة مشاكل اي")
_KW: dict = {}
for _code, _words in {
    "ac": "مكيف تكييف سبلت مكيّف",
    "plumb": "موية ماء مياه تهريب صوبر سيفون تسريب تسرب سباكة حنفية خلاط",
    "elec": "كهرباء فيش كهربا إضاءة اضاءة مفتاح ضوء",
}.items():
    for _w in _words.split():
        _KW[norm_ar(_w)] = ("item", _code)
for _code, _words in {
    "clean": "نظيفة نظيف نظيفه",
    "locked": "مقفلة مقفل مقفله مغلقة مقفولة",
    "pest": "مبيد دواء دوا حشرات حشرة صراصير صرصور",
    "cook": "يطبخ طبخ يطبخون طابخ سبت",
    "heater": "سخان سخانات هيتر سخانه",
    "hygiene": "نظافة نظافه وسخ اوساخ أوساخ قمامة زبالة",
}.items():
    for _w in _words.split():
        _KW[norm_ar(_w)] = ("cat", _code)


def _variants(t: str) -> list:
    out = [t]
    if t.startswith("و") and len(t) > 2:
        out.append(t[1:])
    for v in list(out):
        for pre in ("بال", "لل", "ال"):
            if v.startswith(pre) and len(v) > len(pre) + 1:
                out.append(v[len(pre):])
    return out


def _kind(t: str):
    if not t:
        return None
    for v in _variants(t):
        if v in _KW:
            return _KW[v]
    return None


def _in(t: str, S) -> bool:
    return bool(t) and (t in S or (t.startswith("و") and t[1:] in S))


def _negated(toks: list, i: int) -> bool:
    """كاشف النفي: «مو مكيف» / «المكيف مو خربان» / «سليم» ← لا عطل.  و«المكيف مو شغال» ← عطل (نفي النفي)."""
    b1, b2 = (toks[i - 1] if i >= 1 else ""), (toks[i - 2] if i >= 2 else "")
    a1, a2 = (toks[i + 1] if i + 1 < len(toks) else ""), (toks[i + 2] if i + 2 < len(toks) else "")
    if _in(b1, NEG) or (_in(b1, FILL_BEFORE) and _in(b2, NEG)):
        return True
    if _in(a1, NEG):
        if _kind(a2) or _in(a2, OK_WORDS):
            return False                     # «مو شغال» عطل • «مو صوبر» النفي للعنصر التالي
        return _in(a2, NEG_CONT)
    return _in(a1, OK_WORDS)


@dataclass
class Intent:
    room: str = ""
    maint: list | None = None
    daily: str = ""
    negated: list | None = None
    multi_room: bool = False
    understood: bool = False

    def __post_init__(self):
        self.maint = self.maint if self.maint is not None else []
        self.negated = self.negated if self.negated is not None else []


def parse_command(text: str, default_room: str = "") -> Intent:
    it = Intent()
    txt = norm_digits(clean_text(text, 200))
    txt = re.sub(r"([0-9])([^\s0-9])", r"\1 \2", txt)
    txt = re.sub(r"([^\s0-9])([0-9])", r"\1 \2", txt)
    toks = [norm_ar(t) for t in _PUNCT.sub(" ", txt).split()]
    rooms: list = []
    for t in toks:
        if ROOM_RE.fullmatch(t) and valid_room(t) and t not in rooms:
            rooms.append(t)
    if len(rooms) > 1:
        it.multi_room = True
        it.understood = True
        return it
    it.room = rooms[0] if rooms else (default_room if valid_room(default_room) else "")
    cats: set = set()
    for i, t in enumerate(toks):
        k = _kind(t)
        if not k:
            continue
        kind, code = k
        neg = _negated(toks, i)
        if kind == "item":
            if neg:
                it.negated.append(ITEMS[code]["ar"])
            elif code not in it.maint:
                it.maint.append(code)
        elif neg:
            it.negated.append(CATS[code]["ar"])
        else:
            cats.add(code)
    for code in ("clean", "locked", "pest", "cook"):
        if code in cats:
            it.daily = code
            break
    else:
        if "heater" in cats and "hygiene" in cats:
            it.daily = "both"
        elif "heater" in cats:
            it.daily = "heater"
        elif "hygiene" in cats:
            it.daily = "hygiene"
    it.understood = bool(it.maint or it.daily or it.negated or rooms)
    return it


def run_intent(db, it: Intent, *, who, now, undo=None) -> Res:
    """ينفّذ نية الإملاء عبر المسار الحتمي (البلاغات أولاً ثم المخالفة ← يطبّق درع العدالة)."""
    if it.multi_room:
        return Res(False, "warn", "⚠️ فهمت أكثر من رقم غرفة — اكتب أمراً لكل غرفة")
    if not it.room:
        return Res(False, "warn", "⚠️ اكتب رقم غرفة صحيحاً (مثل: 304 صوبر ومكيف)")
    done, blocked = [], []
    for item in it.maint:
        r = record_maint(db, it.room, item, who=who, now=now, undo=undo)
        lbl = f"{ITEMS[item]['emoji']} {ITEMS[item]['ar']}"
        if r.kind == "dup":
            done.append(f"{lbl} (مسجّل مسبقاً)")
        elif r.ok:
            done.append(lbl)
    if it.daily:
        r = record_daily(db, it.room, it.daily, who=who, now=now, undo=undo)
        if r.kind == "block":
            blocked.append(r.msg)
        elif r.ok:
            done.append(f"{CATS[it.daily]['emoji']} {CATS[it.daily]['ar']}")
    parts = []
    if it.negated:
        parts.append("🙅 فهمت النفي فلم أسجّل: " + "، ".join(it.negated))
    if done:
        parts.append(f"✅ نُفّذ لغرفة {it.room}: " + " + ".join(done))
    parts.extend(blocked)
    nxt = nearest_unvisited(db, it.room) or it.room
    if blocked:
        return Res(False, "block", "\n".join(parts), it.room)
    if done:
        return Res(True, "ok", "\n".join(parts), nxt)
    if it.negated:
        return Res(True, "noop", "\n".join(parts), it.room)
    return Res(True, "goto", f"🚪 تم الانتقال لغرفة {it.room}", it.room)


# ---- الرسائل (نصوص عادية للواتساب؛ لا HTML) ----
def compress_ranges(codes) -> str:
    """ضغط الغرف المتتالية: 301..315 ← «من 301 إلى 315»."""
    nums = sorted({int(c) for c in codes if str(c).isdigit()})
    out, i = [], 0
    while i < len(nums):
        s = e = nums[i]
        while i + 1 < len(nums) and nums[i + 1] == e + 1:
            i += 1
            e = nums[i]
        n = e - s + 1
        out.append(f"من {s} إلى {e}" if n >= 3 else (f"{s}، {e}" if n == 2 else f"{s}"))
        i += 1
    return "، ".join(out)


def msg_operator(db: dict, now: float) -> str:
    """رسالة ثنائية اللغة (عربي + أوردو) للفني والعامل بخياري ✅ نعم | ❌ لا."""
    sla_s = db["contract"]["sla_h"] * 3600
    sla_lbl = f"{db['contract']['sla_h']:g}"
    lines = ["السلام عليكم ورحمة الله وبركاته 🌹", "🏢 *سكن جامعة 3* | *یونیورسٹی ہاسٹل 3*", f"المشرف: *{SUPERVISOR}*"]
    n0 = len(lines)
    for r in sorted((x for x in db["repairs"] if x["status"] == "open"), key=lambda x: x["room"]):
        I = ITEMS[r["item"]]
        flags = ""
        if now - r["ts"] >= sla_s:
            flags += f" 🚨+{sla_lbl}س"
        if r.get("urgent"):
            flags += " 🔴عاجل (فوری)"
        if r.get("warranty"):
            flags += " 🛡️ضمان (ضمانت)"
        if r.get("replace"):
            flags += " ♻️استبدال (تبدیل)"
        lines.append(f"• {I['emoji']} *{r['room']}* ({FLOORS[r['room'][0]]['urdu']}) : *{I['ar']}* ({I['urdu']}){flags} — ✅ نعم | ❌ لا")
    for f in sorted((x for x in db["followups"] if x["state"] in ("pest_wait", "pest_late")), key=lambda x: x["room"]):
        lines.append(f"• 🪲 *{f['room']}* ({FLOORS[f['room'][0]]['urdu']}) : دواء حشرات (کیڑے مار دوا) — ✅ نعم | ❌ لا")
    if len(lines) == n0:
        lines.append("لا توجد مهام معلّقة حالياً ✅ (کوئی کام باقی نہیں)")
    else:
        lines.append("براہ کرم ہر لائن کا جواب ✅ نعم (ہاں) یا ❌ لا (نہیں) سے دیں")
    return "\n".join(lines)


def msg_management(db: dict, now: float) -> str:
    k, rec = compute_kpis(db, now), service_recovery(db, now)
    cleans = [f["room"] for f in db["followups"] if f["state"] == "clean"]
    opens = sum(1 for r in db["repairs"] if r["status"] == "open")
    verify = sum(1 for r in db["repairs"] if r["status"] == "verify")
    lines = ["السلام عليكم ورحمة الله وبركاته 🌹", f"🏢 *سكن جامعة 3* — المشرف: *{SUPERVISOR}*",
             f"📊 *المؤشرات:* التغطية *{k['checked']}/{TOTAL_ROOMS}* ({k['cov']}%) | الالتزام: *{k['comp']}%* | متأخرات +{db['contract']['sla_h']:g}س: *{k['sla']}*"]
    if cleans:
        lines.append(f"🌟 *الغرف النظيفة ({len(cleans)}):* {compress_ranges(cleans)}")
    lines.append(f"🛠️ *بلاغات مفتوحة:* {opens} • بانتظار تأكيد الساكن: {verify}")
    if rec["rate"] is not None:
        lines.append(f"🔁 *مؤشر استعادة الخدمة:* {rec['rate']}% ({rec['recovered']}/{rec['failed']} متعثرة استُعيدت)")
    return "\n".join(lines)


def msg_streak(db: dict, now: float) -> tuple[str, dict]:
    """رسالة قروب مؤطرة إيجابياً: 5 إشادات (حقيقية من البيانات) مقابل كل تنبيه — وبلا تسمية أفراد.
    إن لم تتوفر 5 إشادات صادقة لا يُضاف أي تنبيه (النسبة قاعدة عملية مستمدة من أبحاث جوتمان)."""
    rows = sorted(((streak_days(db, fc, now), fc) for fc in FLOORS), reverse=True)
    praises: list = []
    if rows[0][0] >= 1:
        praises.append(f"🏆 {FLOORS[rows[0][1]]['name']} متصدّر: {rows[0][0]} يوم بدون أي مخالفة سخان أو نظافة 👏")
    for d, fc in rows[1:]:
        if d >= 7:
            praises.append(f"{badge_for(d)} {FLOORS[fc]['name']}: {d} يوم بلا مخالفة — ما شاء الله 👏")
    baskets = sum(1 for f in db["followups"] if f["state"] == "basket")
    cleans = sum(1 for f in db["followups"] if f["state"] == "clean")
    confirmed = sum(1 for r in db["repairs"] if r["status"] == "fixed" and r.get("closed_by") == "resident")
    k = compute_kpis(db, now)
    if baskets:
        praises.append(f"📥 {baskets} غرفة سلّمت سخانها في «سبت المُسلّم» بنفسها — شكراً لتعاونكم 🌟")
    if cleans:
        praises.append(f"🌟 {cleans} غرفة نظيفة في الجولة الأخيرة — ممتاز 👏")
    if confirmed:
        praises.append(f"👍 {confirmed} بلاغ أُغلق بتأكيد الساكن نفسه — شكراً لمشاركتكم في الجودة")
    if k["cov"] >= 50:
        praises.append(f"🗺️ تغطية الجولة {k['cov']}% — جهد مشكور")
    praises = praises[:6]
    reminder = None
    if len(praises) >= 5:
        reminder = "💡 تذكير واحد لطيف: السخان ينزل في «سبت المُسلّم» بدون أي مخالفة — وإن شاء الله كل الأدوار تلحق بالمتصدرين 💪"
    lines = ["السلام عليكم ورحمة الله وبركاته 🌹", f"🏢 *سكن جامعة 3* — رسالة شكر وتشجيع من {SUPERVISOR}"] + praises
    if reminder:
        lines.append(reminder)
    meta = {"praises": len(praises), "reminders": 1 if reminder else 0, "ok": len(praises) >= 5 * (1 if reminder else 0)}
    return "\n".join(lines), meta


def report_executive(db: dict, now: float) -> str:
    """التقرير التنفيذي الرسمي المرفوع لمدير الإدارة: الحسميات والضمانات ومؤشر استعادة الخدمة."""
    C, x, rec, k = db["contract"], contract_calc(db, now), service_recovery(db, now), compute_kpis(db, now)
    fixed = C["type"] == "fixed"
    lines = [
        f"سعادة {C['manager']} المحترم", "السلام عليكم ورحمة الله وبركاته",
        f"الموضوع: البلاغات المتجاوزة لمهلة {C['sla_h']:g} ساعة وأثرها على مستخلص {C['contractor']} — {month_label(now)}",
        f"نوع العقد: {'سعر ثابت (بند حسم عن التأخير)' if fixed else 'قطع وزمن (ساعات + مواد)'}", "",
        f"عدد البلاغات المتجاوزة: {len(x['rows'])}",
    ]
    for o in x["rows"]:
        r = o["r"]
        lines.append(f"• {format_room(r['room'])} ({ITEMS[r['item']]['ar']} — أصل {r['asset']}): تأخير {o['days']} يوم"
                     + (f" × {C['penalty_per_day']:g} = {o['days'] * C['penalty_per_day']:g} ريال" if fixed else "")
                     + (" (ما زال مفتوحاً)" if o["open"] else ""))
    if not x["rows"]:
        lines.append("• لا يوجد")
    lines.append("")
    if fixed:
        lines += [f"إجمالي الحسم قبل السقف: {x['raw']:g} ريال",
                  f"سقف الحسم ({C['cap_pct']:g}% من {C['monthly']:g} ريال): {x['cap']:g} ريال",
                  f"الحسم المستحق: {x['due']:g} ريال" + (" (بلغ السقف)" if x["capped"] else "")]
    else:
        lines.append(f"ساعات غير مستحقة الدفع (إصلاحات متكررة ضمن الضمان): {len(x['warranty'])} × {C['tm_hours']:g} س × {C['tm_rate']:g} ريال = {x['tm_saved']:g} ريال")
    lines += ["", f"إصلاحات مشمولة بالضمان (تكرر العطل خلال {C['warranty_days']:g} يوماً من إصلاحه): "
              + ("، ".join(r["asset"] for r in x["warranty"]) or "لا يوجد") + " — لا تُحتسب لها أي تكلفة.",
              ""]
    repl = [a["aid"] for a in asset_rows(db, now) if a["f60"] >= 3]
    lines.append("أصول يُوصى باستبدالها (3 أعطال خلال 60 يوماً): " + ("، ".join(repl) or "لا يوجد"))
    lines.append("مؤشر استعادة الخدمة (Service Recovery): "
                 + ("لا بلاغات متعثرة" if rec["rate"] is None else f"{rec['rate']}% — استُعيد {rec['recovered']} من {rec['failed']} بلاغ متعثر بتأكيد الساكن؛ المعلّق {rec['pending']}"))
    lines.append(f"مؤشرات التشغيل: التغطية {k['checked']}/{TOTAL_ROOMS} ({k['cov']}%) • الالتزام {k['comp']}% • متأخرات +{C['sla_h']:g}س: {k['sla']}")
    lines += ["", "المرفقات: سجل التدقيق من المنظومة (إضافة فقط، بصمات SHA-256 متسلسلة).",
              f"مقدّمه: {SUPERVISOR} — مشرف سكن جامعة 3", "",
              "(⚠️ الأرقام حسب البنود المُدخلة في المنظومة؛ المرجع النهائي نص العقد الموقّع.)"]
    return "\n".join(lines)


def repairs_csv(db: dict) -> str:
    import csv
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["room", "item", "asset", "reported", "status", "assigned", "started", "verify", "fixed", "closed_by", "warranty", "replace", "reopened"])
    for r in sorted(db["repairs"], key=lambda x: (x["room"], x["ts"])):
        w.writerow([r["room"], ITEMS[r["item"]]["ar"], r.get("asset", ""), fmt_dt(r["ts"]), REP_LABEL[r["status"]], fmt_dt(r.get("assigned_at")),
                    fmt_dt(r.get("started_at")), fmt_dt(r.get("verify_at")), fmt_dt(r.get("fixed_at")), r.get("closed_by", ""),
                    int(bool(r.get("warranty"))), int(bool(r.get("replace"))), r.get("reopened", 0)])
    return "﻿" + buf.getvalue()


def wa_link(text: str) -> str:
    return "https://wa.me/?text=" + quote(text, safe="")


# =============================================================================
# 7) الصلاحيات على الخادم (RBAC): الرموز لا تغادر بايثون أبداً
# =============================================================================
def read_secret(name: str) -> str:
    v = None
    try:
        v = st.secrets.get(name)
    except Exception:
        v = None
    if v in (None, ""):
        v = os.environ.get(name)
    return norm_digits(str(v)).strip() if v not in (None, "") else ""


def active_pins(store: Store) -> list:
    """قائمة (دور، رمز). إن لم يُضبط OWNER_PIN يُولَّد رمز مؤقت يظهر في سجل الخادم فقط (لا رمز افتراضي ثابت)."""
    pins = []
    for role, key in (("owner", "OWNER_PIN"), ("manager", "MANAGER_PIN"), ("assistant", "ASSISTANT_PIN"), ("tech", "TECH_PIN")):
        v = read_secret(key)
        if role == "owner" and not v:
            if not store.ephemeral_owner_pin:
                store.ephemeral_owner_pin = f"{secrets.randbelow(10 ** 8):08d}"
                note = f"[sakan] OWNER_PIN غير مضبوط — رمز المالك المؤقت (حتى إعادة تشغيل الخادم): {store.ephemeral_owner_pin}"
                print(note, flush=True)
                LOG.warning(note)
            v = store.ephemeral_owner_pin
        if v:
            pins.append((role, v))
    return pins


def pin_role(given: str, pins: list):
    """يعيد الدور المطابق أو None. مقارنة بزمن ثابت مع المرور على كل الرموز؛ الأعلى صلاحية يفوز عند التطابق."""
    g = norm_digits(given).strip().encode("utf-8")
    hit = None
    for role, pin in pins:
        if hmac.compare_digest(g, pin.encode("utf-8")) and hit is None:
            hit = role
    return hit


def who_for(role: str, room: str = "") -> Who:
    if role == "resident":
        return Who(f"الساكن (غرفة {room})" if room else "الساكن", "resident")
    return Who(ROLE_ACTOR.get(role, "زائر"), role)


# =============================================================================
# 8) رسوم SVG بسيطة (بلا مكتبات؛ نصوص عربية آمنة بـ esc)
# =============================================================================
def _t(x, y, s, size=11, fill="#cbd5e1", anchor="middle", weight=700) -> str:
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-weight="{weight}">{esc(s)}</text>')


def _wrap2(s: str, n: int = 17) -> list:
    if len(s) <= n or " " not in s:
        return [s]
    words, a, b = s.split(" "), [], []
    for w in words:
        (a if len(" ".join(a + [w])) <= n and not b else b).append(w)
    return [" ".join(a), " ".join(b)] if b else [" ".join(a)]


def svg_lines(series: dict, colors: dict, *, ymin=0.0, ymax=100.0, w=640, h=250, xlabels=None, vmarks=None, label="رسم بياني") -> str:
    pl, pr, pt, pb = 44, 14, 14, 30
    n = max(len(v) for v in series.values())
    X = lambda i: pl + (w - pl - pr) * (i / max(1, n - 1))
    Y = lambda v: pt + (h - pt - pb) * (1 - (v - ymin) / ((ymax - ymin) or 1))
    p = [f'<svg viewBox="0 0 {w} {h}" direction="ltr" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(label)}">',
         f'<rect width="{w}" height="{h}" rx="14" fill="#0b1220"/>']
    for g in range(5):
        v = ymin + (ymax - ymin) * g / 4
        p.append(f'<line x1="{pl}" x2="{w - pr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#1e293b" stroke-width="1"/>')
        p.append(_t(pl - 6, Y(v) + 3, f"{v:g}", 10, "#64748b", "end", 600))
    for i in range(n):
        if xlabels and i < len(xlabels):
            p.append(_t(X(i), h - 10, str(xlabels[i]), 10, "#64748b"))
    for idx, col in (vmarks or []):
        p.append(f'<line x1="{X(idx):.1f}" x2="{X(idx):.1f}" y1="{pt}" y2="{h - pb}" stroke="{col}" stroke-width="1.5" stroke-dasharray="4 4"/>')
    for name, vals in series.items():
        pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))
        p.append(f'<polyline points="{pts}" fill="none" stroke="{colors[name]}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
        p.extend(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="3" fill="{colors[name]}"/>' for i, v in enumerate(vals))
    p.append("</svg>")
    return "".join(p)


def svg_value_curve(x: float, alpha: float, beta: float, lam: float) -> str:
    """دالة القيمة في نظرية الاحتمال: المكسب ينحني للأعلى بقدر α، والخسارة أشد انحداراً بمعامل λ."""
    w, h, xm = 640, 250, max(20.0, x * 1.4)
    ym = max(pt_value(xm, alpha, beta, lam), -pt_value(-xm, alpha, beta, lam))
    X = lambda t: 320 + 290 * t / xm
    Y = lambda v: 125 - 105 * v / ym
    pts = " ".join(f"{X(t):.1f},{Y(pt_value(t, alpha, beta, lam)):.1f}" for t in [(-xm + 2 * xm * i / 80) for i in range(81)])
    vg, vl = pt_value(x, alpha, beta, lam), pt_value(-x, alpha, beta, lam)
    return (f'<svg viewBox="0 0 {w} {h}" direction="ltr" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="دالة القيمة">'
            f'<rect width="{w}" height="{h}" rx="14" fill="#0b1220"/>'
            f'<line x1="20" x2="{w - 20}" y1="125" y2="125" stroke="#475569"/><line x1="320" x2="320" y1="12" y2="{h - 12}" stroke="#475569"/>'
            f'<polyline points="{pts}" fill="none" stroke="#38bdf8" stroke-width="3"/>'
            f'<circle cx="{X(x):.1f}" cy="{Y(vg):.1f}" r="6" fill="#34d399"/><circle cx="{X(-x):.1f}" cy="{Y(vl):.1f}" r="6" fill="#fb7185"/>'
            + _t(X(x), Y(vg) - 10, f"+{vg:.1f}", 12, "#34d399") + _t(X(-x), Y(vl) + 20, f"{vl:.1f}", 12, "#fb7185")
            + _t(580, 118, "مكسب", 11, "#94a3b8") + _t(60, 118, "خسارة", 11, "#94a3b8") + "</svg>")


def svg_fishbone(counts: dict, total: int) -> str:
    """مخطط إيشيكاوا الحي: الرأس = تكرار المخالفة، والأضلاع = الأسباب الجذرية المسجّلة."""
    causes = [c for c in ROOT_CAUSES if c != "غير محدد"]
    p = ['<svg viewBox="0 0 700 230" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="مخطط إيشيكاوا">',
         '<rect width="700" height="230" rx="14" fill="#0b1220"/>',
         '<line x1="30" x2="540" y1="115" y2="115" stroke="#fbbf24" stroke-width="4"/>',
         '<polygon points="540,95 560,115 540,135" fill="#fbbf24"/>',
         '<rect x="560" y="85" width="130" height="60" rx="12" fill="#1c1917" stroke="#fbbf24" stroke-width="2"/>',
         _t(625, 112, "تكرار المخالفة", 13, "#fde68a", weight=900), _t(625, 132, f"{total} حالة", 11, "#fbbf24")]
    pos = [(150, -1), (370, -1), (150, 1), (370, 1)]
    for (x, s), c in zip(pos, causes):
        y2 = 115 + s * 80
        p.append(f'<line x1="{x}" x2="{x - 50}" y1="115" y2="{y2}" stroke="#94a3b8" stroke-width="2.5"/>')
        n = counts.get(c, 0)
        col = "#fb7185" if n else "#475569"
        p.append(f'<rect x="{x - 125}" y="{y2 - (22 if s < 0 else 0)}" width="150" height="22" rx="8" fill="#111827" stroke="{col}"/>')
        p.append(_t(x - 50, y2 - (7 if s < 0 else -15), f"{c} ({n})", 10.5, "#e2e8f0"))
    p.append("</svg>")
    return "".join(p)


BP_LANES = (("الدليل المادي", "#a78bfa"), ("أفعال الساكن", "#34d399"), ("الواجهة (يراها الساكن)", "#38bdf8"),
            ("الكواليس (الفني والمشرف)", "#f59e0b"), ("العمليات الداعمة (النظام)", "#94a3b8"))
BP_STEPS = (   # الخطوة 1 في أقصى اليمين
    ("ملصق NFC على الباب", "يمسح الملصق", "صفحة غرفته ?room=", "—", "فحص رقم الغرفة بتعبير صارم"),
    ("—", "يختار «أبلّغ عن عطل»", "«وصل بلاغك» + درع العدالة", "يظهر البلاغ في المراجعة", "تسجيل + رقم أصل + سجل تدقيق"),
    ("—", "يتابع المرحلة", "شريط المراحل الأربع", "المشرف يوجّه + سطر أوردو للفني", "عدّاد مهلة العقد (48 ساعة)"),
    ("الجهاز المُصلَح", "ينتظر", "«جاري الإصلاح»", "الفني يصلح ويضغط «تم»", "سجل الضمان والاستبدال"),
    ("—", "👍 يؤكد أو 👎 يرفض", "بطاقة الشكر + سلسلة الدور", "إغلاق أو إعادة فتح بأولوية", "الحسميات + مؤشر الاستعادة"),
)
BP_LINES = {"interaction": ("خط التفاعل", 2), "visibility": ("خط الرؤية", 3), "internal": ("خط التفاعل الداخلي", 4)}


def svg_blueprint(sel: str = "visibility") -> str:
    W, lane_h, top, cw, x_right = 760, 58, 6, 126, 628
    p = [f'<svg viewBox="0 0 {W} {top * 2 + lane_h * 5}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="مخطط الخدمة">']
    for i, (name, col) in enumerate(BP_LANES):
        p.append(f'<rect x="0" y="{top + i * lane_h}" width="{W}" height="{lane_h}" fill="{col}" fill-opacity="0.09"/>')
        ls = _wrap2(name, 14)
        for k, ln in enumerate(ls):          # مرتكز المنتصف فقط: لا يتأثر بانعكاس start/end في اتجاه RTL
            p.append(_t(W - 65, top + i * lane_h + lane_h / 2 + (4 if len(ls) == 1 else -2 + k * 12), ln, 10.5, col, "middle", 800))
    for j, step in enumerate(BP_STEPS):
        x0 = x_right - (j + 1) * cw
        for i, txt in enumerate(step):
            if txt == "—":
                continue
            col = BP_LANES[i][1]
            y0 = top + i * lane_h
            p.append(f'<rect x="{x0 + 6}" y="{y0 + 7}" width="{cw - 12}" height="{lane_h - 14}" rx="9" fill="#0b1220" stroke="{col}" stroke-opacity="0.8"/>')
            ls = _wrap2(txt)
            for k, ln in enumerate(ls):
                p.append(_t(x0 + cw / 2, y0 + lane_h / 2 + (4 if len(ls) == 1 else -2 + k * 12), ln, 9.5, "#e2e8f0", weight=600))
    for key, (name, idx) in BP_LINES.items():
        y = top + idx * lane_h
        on = key == sel
        lc = "#facc15" if on else "#f43f5e"
        p.append(f'<line x1="0" x2="{W}" y1="{y}" y2="{y}" stroke="{lc}" stroke-width="{3 if on else 2}" stroke-dasharray="7 5"/>')
        p.append(f'<rect x="{W - 127}" y="{y - 8}" width="124" height="16" rx="8" fill="#0b1220" stroke="{lc}"/>')
        p.append(_t(W - 65, y + 3.5, name, 9.5, "#fde68a" if on else "#fda4af", "middle", 900))
    p.append("</svg>")
    return "".join(p)


# =============================================================================
# 9) محاكيات المختبر السلوكي (حتمية بذرة ثابتة؛ الافتراضات معلنة وقابلة للتعديل)
# =============================================================================
@lru_cache(maxsize=64)
def sim_ab(p0=0.20, d_pun=0.10, c_pun=0.25, e_basket=0.08, e_streak=0.10, e_fb=0.05, f_open=0.15, c_beh=0.08,
           weeks=12, n_rooms=90, runs=100, seed=7, c_unfair=0.60) -> dict:
    """ذراع عقابي (تفتيش + مخالفة) مقابل ذراع سلوكي (سبت المُسلّم + درع العدالة + شارات الأدوار + 5:1).
    نموذج توضيحي: الأرقام افتراضات للتجربة الذهنية لا قياسات لمبناك."""
    rng = random.Random(seed)
    p_pun = p0 * (1 - d_pun)
    p_beh = p0 * (1 - e_basket) * (1 - e_streak) * (1 - e_fb)
    pc, bc = [0.0] * weeks, [0.0] * weeks
    tot = {"pun_viol": 0.0, "beh_viol": 0.0, "pun_cmp": 0.0, "beh_cmp": 0.0, "prevented": 0.0}
    for _ in range(runs):
        for w in range(weeks):
            vp = sum(1 for _ in range(n_rooms) if rng.random() < p_pun)
            vb = sum(1 for _ in range(n_rooms) if rng.random() < p_beh)
            prevented = sum(1 for _ in range(vb) if rng.random() < f_open)   # مخالفات ظالمة يمنعها الدرع
            unfair_p = sum(1 for _ in range(vp) if rng.random() < f_open)
            cp = sum(1 for _ in range(vp - unfair_p) if rng.random() < c_pun) + sum(1 for _ in range(unfair_p) if rng.random() < c_unfair)
            cb = sum(1 for _ in range(vb - prevented) if rng.random() < c_beh)
            pc[w] += 100 * (1 - vp / n_rooms)
            bc[w] += 100 * (1 - vb / n_rooms)
            tot["pun_viol"] += vp
            tot["beh_viol"] += vb
            tot["pun_cmp"] += cp
            tot["beh_cmp"] += cb
            tot["prevented"] += prevented
    return {"weeks": weeks, "pun": [round(v / runs, 2) for v in pc], "beh": [round(v / runs, 2) for v in bc],
            **{k: round(v / runs, 1) for k, v in tot.items()}}


def pt_value(x: float, alpha: float = 0.88, beta: float = 0.88, lam: float = 2.25) -> float:
    """دالة القيمة (Tversky & Kahneman 1992): v(x)=x^α للمكسب، و v(x)=−λ(−x)^β للخسارة."""
    return x ** alpha if x >= 0 else -lam * ((-x) ** beta)


def accept_threshold(loss: float, alpha: float = 0.88, beta: float = 0.88, lam: float = 2.25) -> float:
    """أقل مكسب G يقبل به شخص رهاناً 50/50 على خسارة L:  G^α ≥ λ·L^β."""
    return (lam * loss ** beta) ** (1.0 / alpha)


JS_ROOMS = (
    {"id": "أ", "tidy": 9, "defects": 2, "desc": "غرفة مرتبة جداً، لكن سخاناً مخفياً خلف الستارة وفيشة محمّلة فوق طاقتها."},
    {"id": "ب", "tidy": 5, "defects": 0, "desc": "فوضى بسيطة (ملابس على الكرسي) ولا توجد أي ملاحظة سلامة."},
    {"id": "ج", "tidy": 7, "defects": 1, "desc": "ترتيب معقول، وفيها فيشة مكسورة."},
)


def rubric_score(tidy: float, defects: float) -> float:
    """المعيار المرجعي الموحد: السلامة 65% والترتيب الظاهر 35% (أوزان توضيحية)."""
    return round(0.35 * tidy + 0.65 * max(0.0, 10 - 3.5 * defects), 2)


def js_report(single: dict, joint: dict) -> dict:
    rub = {r["id"]: rubric_score(r["tidy"], r["defects"]) for r in JS_ROOMS}
    err = lambda d: round(sum(abs(d[k] - rub[k]) for k in rub) / len(rub), 2)
    rank = lambda d: sorted(d, key=lambda k: (-d[k], k))
    return {"rubric": rub, "single_err": err(single), "joint_err": err(joint), "rank_single": rank(single),
            "rank_joint": rank(joint), "rank_rubric": rank(rub), "reversal": rank(single) != rank(joint)}


@lru_cache(maxsize=32)
def sim_regression(seed=11, n=200, weeks=10, skill_sd=6.0, noise_sd=10.0, mean=75.0) -> dict:
    """أداء متعاقدين بمهارة ثابتة + ضجيج أسبوعي: أسوأ 10% في الأسبوع 1 يتحسنون في الثاني بلا أي تدخل."""
    rng = random.Random(seed)
    skill = [rng.gauss(mean, skill_sd) for _ in range(n)]
    obs = [[s + rng.gauss(0, noise_sd) for _ in range(weeks)] for s in skill]
    order = sorted(range(n), key=lambda j: obs[j][0])
    k = max(1, n // 10)
    worst, best = order[:k], order[-k:]
    m = lambda idx, w: sum(obs[j][w] for j in idx) / len(idx)
    return {"obs": obs, "skill": skill, "k": k, "worst1": m(worst, 0), "worst2": m(worst, 1), "best1": m(best, 0), "best2": m(best, 1),
            "worst_idx": worst[0], "mean": mean}


# =============================================================================
# 10) المراجع + الدليل العلمي السياقي (قاعدة ← بيانات حية ← مرجع ← استرجاع نشط)
# =============================================================================
EVID = {"peer": ("🟢", "محكّم"), "book": ("🔵", "كتاب / إطار"), "std": ("⚪", "نظام / معيار"), "debated": ("🟣", "محل نقاش علمي")}
REFS = {
    "shingo1986": ("Shingo, S. (1986)", "Zero Quality Control: Source Inspection and the Poka-Yoke System. Productivity Press.", "book", "منع الخطأ من المصدر؛ أصله من نظام إنتاج تويوتا."),
    "thibaut1975": ("Thibaut, J., & Walker, L. (1975)", "Procedural Justice: A Psychological Analysis. Lawrence Erlbaum.", "book", "الناس تتقبل القرار إذا كان الإجراء عادلاً ومتسقاً."),
    "tyler2006": ("Tyler, T. R. (2006)", "Why People Obey the Law. Princeton University Press.", "book", "الشرعية الإجرائية تدفع للامتثال الطوعي أكثر من التهديد بالعقاب."),
    "brehm1966": ("Brehm, J. W. (1966)", "A Theory of Psychological Reactance. Academic Press.", "book", "الشعور بتقييد الحرية يولّد دافعاً لاستعادتها؛ الأثر يتفاوت بالسياق."),
    "norton2012": ("Norton, M. I., Mochon, D., & Ariely, D. (2012)", "The IKEA effect: When labor leads to love. Journal of Consumer Psychology, 22(3), 453–460.", "peer", "الأثر يظهر عند إكمال المهمة بنجاح؛ المهمة المحبطة لا ترفع القيمة."),
    "hick1952": ("Hick, W. E. (1952)", "On the rate of gain of information. Quarterly Journal of Experimental Psychology, 4(1), 11–26.", "peer", "زمن الاختيار يزداد لوغاريتمياً بعدد البدائل."),
    "fitts1954": ("Fitts, P. M. (1954)", "The information capacity of the human motor system in controlling the amplitude of movement. Journal of Experimental Psychology, 47(6), 381–391.", "peer", "زمن الوصول للهدف يقل بكبره وقربه."),
    "sweller1988": ("Sweller, J. (1988)", "Cognitive load during problem solving: Effects on learning. Cognitive Science, 12(2), 257–285.", "peer", "تقليل الحمل المعرفي يحسّن الأداء، وتأثيره يقل مع الخبرة."),
    "cialdini1990": ("Cialdini, R. B., Reno, R. R., & Kallgren, C. A. (1990)", "A focus theory of normative conduct. Journal of Personality and Social Psychology, 58(6), 1015–1026.", "peer", "الأعراف الوصفية تؤثر حين تُبرز في لحظة السلوك."),
    "schultz2007": ("Schultz, P. W., Nolan, J. M., Cialdini, R. B., Goldstein, N. J., & Griskevicius, V. (2007)", "The constructive, destructive, and reconstructive power of social norms. Psychological Science, 18(5), 429–434.", "peer", "أثر الارتداد: عرض المتوسط قد يُنزل الملتزمين؛ إشارة الاستحسان تعالجه."),
    "kivetz2006": ("Kivetz, R., Urminsky, O., & Zheng, Y. (2006)", "The goal-gradient hypothesis resurrected: Purchase acceleration, illusionary goal progress, and customer retention. Journal of Marketing Research, 43(1), 39–58.", "peer", "التجارب على برامج ولاء تجارية؛ نقلها للسكن قياس تقريبي."),
    "gottman1992": ("Gottman, J. M., & Levenson, R. W. (1992)", "Marital processes predictive of later dissolution: Behavior, physiology, and health. Journal of Personality and Social Psychology, 63(2), 221–233.", "peer", "نسبة 5:1 من ملاحظات الأزواج؛ تعميمها على السكن قياس بالتشابه، وادعاءات Losada لفرق الأعمال انتُقدت بشدة."),
    "buell2011": ("Buell, R. W., & Norton, M. I. (2011)", "The labor illusion: How operational transparency increases perceived value. Management Science, 57(9), 1564–1579.", "peer", "تجارب على خدمات إلكترونية؛ إظهار الجهد رفع القيمة المدركة."),
    "kahneman1993": ("Kahneman, D., Fredrickson, B. L., Schreiber, C. A., & Redelmeier, D. A. (1993)", "When more pain is preferred to less: Adding a better end. Psychological Science, 4(6), 401–405.", "peer", "تجربة مخبرية؛ تعميمها على الخدمات مدعوم بدراسات لاحقة."),
    "redelmeier1996": ("Redelmeier, D. A., & Kahneman, D. (1996)", "Patients' memories of painful medical treatments. Pain, 66(1), 3–8.", "peer", "تقييم المرضى ارتبط بالذروة والنهاية لا بطول الإجراء."),
    "juran1951": ("Juran, J. M. (1951)", "Quality Control Handbook. McGraw-Hill.", "book", "مبدأ «القلة الحيوية والكثرة التافهة» (باريتو)."),
    "tversky1971": ("Tversky, A., & Kahneman, D. (1971)", "Belief in the law of small numbers. Psychological Bulletin, 76(2), 105–110.", "peer", "حتى الباحثون يثقون بالعينات الصغيرة أكثر مما يجب."),
    "ishikawa1985": ("Ishikawa, K. (1985)", "What Is Total Quality Control? The Japanese Way. Prentice-Hall.", "book", "مخطط السبب والأثر لتحليل الجذور."),
    "iso55000": ("ISO 55000:2014", "Asset management — Overview, principles and terminology. International Organization for Standardization.", "std", "قاعدة «3 أعطال» في المنظومة تبسيط عملي؛ المعيار يقارن تكلفة دورة الحياة."),
    "govproc": ("نظام المنافسات والمشتريات الحكومية (1440هـ) ولائحته التنفيذية", "وزارة المالية — المملكة العربية السعودية.", "std", "نسب الغرامات وحدودها تؤخذ من العقد الموقّع والنص الرسمي لا من المنظومة."),
    "mccollough1992": ("McCollough, M. A., & Bharadwaj, S. G. (1992)", "The recovery paradox. In Marketing Theory and Applications (AMA Conference Proceedings).", "book", "فرضية مفارقة الاستعادة؛ لم تُثبَّت كقاعدة عامة."),
    "dematos2007": ("de Matos, C. A., Henrique, J. L., & Rossi, C. A. V. (2007)", "Service recovery paradox: A meta-analysis. Journal of Service Research, 10(1), 60–77.", "peer", "التحليل التجميعي: الأثر على الرضا لا على الولاء وإعادة الشراء."),
    "edmondson1999": ("Edmondson, A. (1999)", "Psychological safety and learning behavior in work teams. Administrative Science Quarterly, 44(2), 350–383.", "peer", "الأمان النفسي يسهّل التعلم من الخطأ ولا يعني غياب المحاسبة."),
    "sandhu1996": ("Sandhu, R. S., Coyne, E. J., Feinstein, H. L., & Youman, C. E. (1996)", "Role-based access control models. IEEE Computer, 29(2), 38–47.", "peer", "التطبيق الصحيح للأدوار يكون في الخادم وقاعدة البيانات."),
    "saltzer1975": ("Saltzer, J. H., & Schroeder, M. D. (1975)", "The protection of information in computer systems. Proceedings of the IEEE, 63(9), 1278–1308.", "peer", "مبدأ أقل صلاحية ما زال معيار التصميم الآمن."),
    "owasp2021": ("OWASP Foundation (2021)", "OWASP Top 10 — A03:2021 Injection (يشمل XSS) و A01 Broken Access Control.", "std", "ترميز المخرجات والتحقق من الصلاحيات في الخادم."),
    "pdpl": ("نظام حماية البيانات الشخصية (م/19 لعام 1443هـ) ولائحته التنفيذية", "الهيئة السعودية للبيانات والذكاء الاصطناعي (سدايا).", "std", "تقليل البيانات وتحديد الغرض؛ راجع النص الرسمي."),
    "kahneman2011": ("Kahneman, D. (2011)", "Thinking, Fast and Slow. Farrar, Straus and Giroux.", "book", "بعض فصوله (التهيئة السلوكية) لم تصمد أمام إعادة الإنتاج."),
    "tk1981": ("Tversky, A., & Kahneman, D. (1981)", "The framing of decisions and the psychology of choice. Science, 211(4481), 453–458.", "peer", "مسألة «المرض الآسيوي» الشهيرة."),
    "tk1992": ("Tversky, A., & Kahneman, D. (1992)", "Advances in prospect theory: Cumulative representation of uncertainty. Journal of Risk and Uncertainty, 5(4), 297–323.", "peer", "المعاملات λ=2.25 وα=β=0.88 تقديرات وسيطة من عينة طلاب؛ تختلف بين الأفراد والسياقات."),
    "gal2018": ("Gal, D., & Rucker, D. D. (2018)", "The loss of loss aversion: Will it loom larger than its gain? Journal of Consumer Psychology, 28(3), 497–516.", "debated", "يشكك في إطلاق «النفور من الخسارة» كقاعدة عامة."),
    "yechiam2019": ("Yechiam, E. (2019)", "Acceptable losses: The debatable origins of loss aversion. Psychological Research, 83(7), 1327–1339.", "debated", "يبيّن أن النفور يظهر في بعض السياقات ويغيب في غيرها."),
    "hsee1996": ("Hsee, C. K. (1996)", "The evaluability hypothesis: An explanation for preference reversals between joint and separate evaluations of alternatives. Organizational Behavior and Human Decision Processes, 67(3), 247–257.", "peer", "الصفات صعبة التقييم تُهمل في التقييم المنفرد وتُوزن في المشترك."),
    "hsee2004": ("Hsee, C. K., & Zhang, J. (2004)", "Distinction bias: Misprediction and mischoice due to joint evaluation. Journal of Personality and Social Psychology, 86(5), 680–695.", "peer", "التقييم المشترك قد يضخّم فروقاً لا تهم التجربة الفعلية."),
    "galton1886": ("Galton, F. (1886)", "Regression towards mediocrity in hereditary stature. Journal of the Anthropological Institute, 15, 246–263.", "peer", "أصل مفهوم الانحدار نحو المتوسط."),
    "tversky1974": ("Tversky, A., & Kahneman, D. (1974)", "Judgment under uncertainty: Heuristics and biases. Science, 185(4157), 1124–1131.", "peer", "مراجعة كلاسيكية لانحيازات الحكم."),
    "shostack1984": ("Shostack, G. L. (1984)", "Designing services that deliver. Harvard Business Review, 62(1), 133–139.", "peer", "المقال المؤسِّس لمخطط الخدمة وخط الرؤية."),
}


def _prot_rooms(db) -> int:
    return len({r["room"] for r in db["repairs"] if r["status"] == "open"} | {f["room"] for f in db["followups"] if f["state"] in ("pest_wait", "pest_late")})


# المفتاح: (العنوان، القاعدة، دالة بيانات حية(db, now, ac)، المراجع، سؤال الاسترجاع، الخيارات، رقم الصحيح)
SCIENCE = {
    "shield": ("🛡️ درع العدالة (Poka-Yoke)", "لا تُسجَّل مخالفة على غرفة فيها عطل مفتوح أو مبيد معلّق: نمنع الخطأ من المصدر بدل اكتشافه بعد وقوعه، ونعامل الساكن بإجراء عادل ومتّسق.",
               lambda db, now, ac: f"{_prot_rooms(db)} غرفة محمية الآن • {ac('SHIELD_BLOCKED')} مخالفة ظالمة مُنعت (في السجل الدائم)",
               ["shingo1986", "thibaut1975", "tyler2006"], "Poka-Yoke يعني:", ["تصميم يمنع الخطأ من المصدر", "عقوبة تُطبَّق بعد وقوع الخطأ", "تقرير شهري عن الأخطاء"], 0),
    "basket": ("📥 سبت المُسلّم", "نمنح الساكن طريقاً كريماً ليصحّح بنفسه (يسلّم السخان في السبت) بدل الأمر والمصادرة: التقييد المفاجئ يولّد مقاومة نفسية، والمشاركة الذاتية ترفع قيمة النظام عنده.",
               lambda db, now, ac: f"{sum(1 for f in db['followups'] if f['state'] == 'basket')} سخان سُلّم طوعاً • {sum(1 for f in db['followups'] if f['state'] == 'cooking')} بانتظار السبت",
               ["brehm1966", "norton2012"], "لماذا نتجنب الأوامر الحادة مع الساكن؟", ["لأن الشعور بتقييد الحرية يدفع للعناد", "لأنها أطول في الكتابة", "لأن الساكن لا يقرؤها"], 0),
    "vanish": ("✨ الشبكة المتبخرة", "الغرفة التي انتهت تختفي ويقفز المؤشر لأقرب غرفة غير مفحوصة: خيارات أقل = قرار أسرع (هيك)، وهدف أكبر وأقرب (فيتس)، وحمل معرفي أقل (سويلر).",
               lambda db, now, ac: f"فُحصت {compute_kpis(db, now)['checked']}/{TOTAL_ROOMS} غرفة ({compute_kpis(db, now)['cov']}%)",
               ["hick1952", "fitts1954", "sweller1988"], "قانون هيك ينص على أن:", ["زمن القرار يزيد بزيادة عدد الخيارات", "الهدف الأكبر أصعب نقراً", "الذاكرة تتسع لسبعة عناصر دائماً"], 0),
    "streak": ("🔥 سلسلة التزام الأدوار وقاعدة 5:1", "نبرز السلوك الجيد الشائع (أيام بلا مخالفة) على مستوى الدور لا الفرد وبلا تشهير، ونقرّب الهدف (باقي كذا يوم للشارة). في الرسائل: 5 إشادات حقيقية مقابل كل تنبيه كقاعدة عملية.",
               lambda db, now, ac: "المتصدّر: " + max(((streak_days(db, fc, now), FLOORS[fc]["name"]) for fc in FLOORS))[1] + f" ({max(streak_days(db, fc, now) for fc in FLOORS)} يوم)",
               ["cialdini1990", "schultz2007", "kivetz2006", "gottman1992"], "لماذا لا نكتب «أغلب الطلاب يخالفون»؟", ["لأنها تُطبّع المخالفة وقد تزيدها", "لأنها طويلة", "لأنها بالفصحى"], 0),
    "transparency": ("👁️ الشفافية التشغيلية", "إظهار مراحل العمل للساكن (استلام ← توجيه ← إصلاح ← تأكيد) يرفع القيمة المدركة ويقلل القلق وتكرار البلاغ.",
                     lambda db, now, ac: f"{sum(1 for r in db['repairs'] if r['status'] in ('open', 'verify'))} بلاغ مفتوح ظاهرة مراحله للساكن الآن",
                     ["buell2011"], "إظهار الجهد المبذول للعميل:", ["يرفع القيمة المدركة حتى مع انتظار أطول قليلاً", "يضعف الثقة لأنه يكشف التفاصيل", "لا أثر له"], 0),
    "peak": ("🌟 قاعدة الذروة والنهاية", "نتذكر التجربة بأقوى لحظاتها ونهايتها لا بمتوسطها؛ لذلك نختم كل فعل للساكن ببطاقة شكر دافئة تحفظ كرامته.",
             lambda db, now, ac: f"{sum(1 for r in db['repairs'] if r.get('closed_by') == 'resident')} إغلاق بتأكيد الساكن حتى الآن",
             ["kahneman1993", "redelmeier1996"], "كيف يُقيّم الناس تجربة طويلة غالباً؟", ["بذروتها ونهايتها", "بالمتوسط الحسابي للحظاتها", "بأول لحظة فقط"], 0),
    "pareto": ("🔮 باريتو الوقائي", "عطلان من نفس النوع في نفس الدور = بؤرة: عالج السبب الجذري للدور قبل الغرفة التالية — مع التنبّه أن العدد الصغير إشارة للفحص لا دليل قاطع.",
               lambda db, now, ac: (f"{len(predictive_alerts(db))} بؤرة: " + "؛ ".join(a["title"] for a in predictive_alerts(db)[:2])) if predictive_alerts(db) else "لا توجد بؤرة حالياً ✅",
               ["juran1951", "tversky1971"], "بؤرة من غرفتين فقط (n=2) تعني:", ["إشارة تستحق الفحص لا حكماً نهائياً", "دليلاً قاطعاً على عيب دائم", "لا شيء"], 0),
    "ishikawa": ("🐟 مخطط إيشيكاوا", "عند تكرار المخالفة لا نسأل «من المخطئ؟» بل «ما السبب الجذري؟»: نقص تجهيزات، عدم وضوح تعليمات، تأخر صيانة سابقة، أم تكرار متعمد.",
                 lambda db, now, ac: f"{sum(1 for f in db['followups'] if f.get('root_cause'))} حالة موسومة بسبب جذري من {sum(1 for f in db['followups'] if f['not_done'] or f['count'] >= 2)} متكررة",
                 ["ishikawa1985", "thibaut1975"], "الغاية من تسجيل السبب الجذري:", ["علاج المصدر بدل معاقبة العَرَض", "زيادة عدد المخالفات", "تأخير القرار"], 0),
    "assets": ("🏷️ سجل الأصول والضمان", "كل جهاز له رقم أصل (AC-304) مطابق لملصق NFC؛ عطل خلال مدة الضمان من الإصلاح = على المقاول (0 ريال)، و3 أعطال خلال 60 يوماً = استبدال بدل الإصلاح (قاعدة عملية مبسّطة).",
               lambda db, now, ac: f"{len(db['assets'])} أصل مسجّل • {sum(1 for a in asset_rows(db, now) if a['f60'] >= 3)} يوصى باستبداله • {sum(1 for r in db['repairs'] if r.get('warranty'))} مطالبة ضمان",
               ["iso55000"], "ماذا نقارن عند قرار الاستبدال؟", ["تكلفة دورة حياة الجهاز لا ثمن إصلاح واحد", "لون الجهاز", "اسم الفني"], 0),
    "contract": ("💼 الحسميات والمستخلص", "الحسم يُحسب بمعادلة معلنة وبسقف، ويُطبّق فقط إذا نص عليه العقد؛ والبلاغ المشمول بالضمان لا يُحسم ولا يُدفع. والزمن يُحسب من أول بلاغ ولو أُعيد فتحه.",
                 lambda db, now, ac: f"{len(contract_calc(db, now)['rows'])} بلاغ متجاوز هذا الشهر • الحسم المستحق {sar(contract_calc(db, now)['due'])}",
                 ["govproc", "thibaut1975"], "متى يُطبَّق الحسم؟", ["إذا نص عليه العقد الموقّع", "متى رأى المشرف ذلك", "دائماً بنسبة 100%"], 0),
    "recovery": ("🔁 استعادة الخدمة", "من البلاغات المتعثرة (تأخر أو إعادة فتح) نقيس كم استُعيد بتأكيد الساكن. الاستعادة الممتازة قد ترفع الرضا لكن أثرها على الولاء ضعيف — فالهدف منع التعثر لا افتعاله.",
                 lambda db, now, ac: (lambda r: "لا بلاغات متعثرة" if r["rate"] is None else f"{r['rate']}% ({r['recovered']}/{r['failed']})")(service_recovery(db, now)),
                 ["mccollough1992", "dematos2007"], "الأفضل استراتيجياً:", ["منع التعثر أصلاً", "افتعال أعطال لنحسن الاستعادة", "إخفاء البلاغات المتأخرة"], 0),
    "dictation": ("🎙️ الإملاء الذكي (المسار اللغوي)", "ننقل التعقيد من يد المشرف إلى الآلة: جملة واحدة = عدة سجلات، ونفهم النفي حتى لا نسجل عطلاً وهمياً. المحلل اللغوي يقترح فقط، والتنفيذ للقواعد الحتمية (درع العدالة والتحقق والتدقيق).",
                  lambda db, now, ac: f"{ac('RECORD_MAINT') + ac('RECORD_DAILY')} حركة مسجّلة في السجل الدائم",
                  ["kahneman2011", "hick1952"], "ماذا يفعل المسار اللغوي في المنظومة؟", ["يقترح نوايا ونصوصاً ولا يغيّر البيانات", "يقرر العقوبات", "يحذف السجلات"], 0),
    "undo": ("↩️ الأمان النفسي والتراجع", "التراجع الآمن (حتى 30 خطوة) يشجّع على التسجيل المبكر وعدم إخفاء الأخطاء؛ الأمان النفسي = الاعتقاد بأن الخطأ لن يُعاقَب. ولا يمكن تعديل سجل التدقيق أو حذفه.",
             lambda db, now, ac: f"{ac('UNDO')} تراجع موثّق بلا عقاب",
             ["edmondson1999"], "ما الأمان النفسي؟", ["اعتقاد الفريق أن الاعتراف بالخطأ لا يُعاقَب", "غياب المحاسبة", "تشفير البيانات"], 0),
    "rbac": ("🔐 الصلاحيات (RBAC)", "كل دور يأخذ أقل صلاحية تكفي عمله، والتحقق في الخادم: الرمز لا يصل للصفحة أبداً ولا يمكن لمتصفح أن «يختار» دوره.",
             lambda db, now, ac: f"{ac('LOGIN_OK')} دخول ناجح • {ac('LOGIN_FAIL')} محاولة فاشلة في السجل",
             ["sandhu1996", "saltzer1975", "owasp2021"], "أين يجب أن يحدث التحقق من الصلاحيات المهمة؟", ["على الخادم", "داخل الصفحة في المتصفح", "في رسالة واتساب"], 0),
    "portal": ("📱 بوابة NFC بلا احتكاك", "كل خطوة زائدة تستهلك صبر الساكن: 3 أزرار بلا تسجيل دخول، ولا نجمع إلا رقم الغرفة (تقليل البيانات). الرابط يُفحص بتعبير صارم، واختيارياً يُوقَّع كل ملصق.",
               lambda db, now, ac: f"{sum(1 for r in db['repairs'] if r.get('by_resident'))} بلاغ من السكان • {len(db['claims'])} ادعاء تسليم",
               ["pdpl", "owasp2021", "fitts1954"], "ما الذي نجمعه من الساكن؟", ["رقم الغرفة فقط", "الاسم والجوال والهوية", "الموقع الجغرافي"], 0),
    "ab": ("⚖️ عقاب أم تحفيز", "التفتيش العقابي يرفع المقاومة والشكاوى؛ التصميم السلوكي (سبت، درع، شارات، 5:1) يغيّر البيئة بدل مواجهة الساكن. النموذج هنا توضيحي بافتراضات قابلة للتعديل، والدليل الحقيقي يأتي من تجربة على دورين لعدة أسابيع.",
           lambda db, now, ac: "نموذج توضيحي — لا يستخدم بيانات مبناك",
           ["brehm1966", "tyler2006", "thibaut1975"], "كيف نثبت أثر النهج السلوكي فعلاً؟", ["تجربة مقارنة على دورين لعدة أسابيع", "الاعتماد على الحدس", "قراءة محاكاة واحدة"], 0),
    "framing": ("🖼️ التأطير والنفور من الخسارة", "نفس الحقيقة بصياغة «لا تخسر» قد تكون أقوى من «وفّر» — بشرط أن تكون الأرقام حقيقية حرفياً، مع التنبّه أن حجم النفور من الخسارة محل نقاش حديث.",
                lambda db, now, ac: "الرسائل في تبويب الإدارة تُبنى من أرقامك الفعلية",
                ["tk1981", "tk1992", "gal2018", "yechiam2019"], "متى يصير التأطير تلاعباً؟", ["إذا كانت الأرقام أو الندرة غير حقيقية", "إذا اخترنا صياغة الخسارة أصلاً", "إذا كتبنا الرسالة بالعامية"], 0),
    "joint": ("🔎 التقييم المنفرد مقابل المشترك", "عند التقييم المنفرد نعطي وزناً زائداً لما يسهل تقييمه (الترتيب الظاهر) ونهمل ما يصعب تقييمه بدون مقارنة (عدد ملاحظات السلامة). معيار مرجعي موحد يعيد الوزن للسلامة.",
              lambda db, now, ac: "جرّب المحاكي: قيّم كل غرفة وحدها ثم معاً",
              ["hsee1996", "hsee2004"], "ما الذي يزيله المعيار المرجعي الموحد؟", ["انحياز الانطباع الأول للصفة الظاهرة", "الحاجة للجولة", "عدد الغرف"], 0),
    "regression": ("📉 الانحدار نحو المتوسط", "بعد أسبوع شاذ (سيئ أو ممتاز) يأتي غالباً أسبوع أقرب للمتوسط بلا أي سبب؛ لا تنسب التحسن للعقاب. احكم على المقاول بالمتوسط التراكمي لا بأسوأ أسبوع.",
                   lambda db, now, ac: "المحاكاة تُظهر تحسن «الأسوأ» تلقائياً بلا أي تدخل",
                   ["galton1886", "tversky1974", "kahneman2011"], "دور سجّل 6 مخالفات هذا الأسبوع ومتوسطه 1. الأسبوع القادم غالباً:", ["أقل بلا أي تدخل لأن الشاذ يرجع للمتوسط", "أعلى لأن المخالفات تتراكم", "يساوي 6"], 0),
    "blueprint": ("🗺️ مخطط الخدمة", "خط الرؤية يفصل ما يراه الساكن عن الكواليس؛ إخفاء كل المراحل تحت الخط يوهم الساكن أن لا أحد يعمل فيكرر البلاغ.",
                  lambda db, now, ac: f"{sum(1 for r in db['repairs'] if r['status'] in ('open', 'verify'))} بلاغ مفتوح مراحله فوق خط الرؤية",
                  ["buell2011", "shostack1984"], "ما خط الرؤية؟", ["الحد بين ما يراه الساكن وما يجري في الكواليس", "خط الجولة", "حد المبنى"], 0),
}


def sanitize_room(s) -> str:
    """فحص معاملات الرابط: أرقام لاتينية فقط وبتعبير صارم ^[1-6][0-9]{2}$ (fullmatch)."""
    s = norm_digits(s).strip()
    return s if ROOM_RE.fullmatch(s) else ""


def db_digest(db: dict) -> str:
    return hashlib.sha256(json.dumps({k: v for k, v in db.items() if k != "audit"}, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


# =============================================================================
# 11) الاختبارات الآلية الحتمية (15) — تعمل على نسخ مؤقتة ولا تمس بياناتك الحقيقية أبداً
# =============================================================================
T0 = 1_800_000_000.0           # لحظة ثابتة داخل شهر (منتصف يناير 2027)
_OWN = Who("اختبار", "owner")
_RES = Who("الساكن (غرفة 304)", "resident")


class _Chk:
    def __init__(self):
        self.bad: list = []

    def __call__(self, cond, label):
        if not cond:
            self.bad.append(label)


def _db(now=T0) -> dict:
    return default_db(now)


def _close(db, rid, now, who=_OWN):
    fix_repair(db, rid, who=who, now=now)
    resident_verify(db, rid, True, who=_RES, now=now + 60)


def t_xss(c):
    e = esc('<img src=x onerror=alert(1)>')
    c("<" not in e and ">" not in e and "&lt;img" in e, "ترميز الوسوم")
    c('"' not in esc('"x"') and "'" not in esc("'x'"), "ترميز علامات الاقتباس")
    c(clean_text("a‮b⁦c") == "abc", "إزالة محارف تجاوز الاتجاه")
    c("<script" not in esc("<script>alert(1)</script>"), "ترميز script")
    db = _db()
    record_maint(db, "304", "ac", who=Who("<b>x</b>", "owner"), now=T0)
    stored = db["audit"][-1]["actor"]                                   # يُخزَّن نصاً ويُرمَّز عند كل عرض
    c(stored.startswith("<b>") and "<" not in esc(stored) and "&lt;b&gt;" in esc(stored), "ترميز الفاعل عند العرض")


def t_params(c):
    c(sanitize_room("٣٠٤") == "304", "أرقام عربية")
    for bad in ("3a4", "3041", "<b>", "700", "", "30", "30 4", "3.4"):
        c(sanitize_room(bad) == "", f"رفض «{bad}»")
    c(valid_room("319") and valid_room("107") and valid_room("207"), "غرف صحيحة")
    c(not valid_room("108") and not valid_room("208") and not valid_room("320") and not valid_room("000"), "غرف غير موجودة")
    c(len(ALL_ROOMS) == 90, "90 غرفة")


def t_shield_block(c):
    db = _db()
    record_maint(db, "305", "ac", who=_OWN, now=T0)
    n = len(db["followups"])
    r = record_daily(db, "305", "heater", who=_OWN, now=T0 + 1)
    c(r.kind == "block" and len(db["followups"]) == n, "منع سحب سخان مع عطل مفتوح")
    c(any(e["action"] == "SHIELD_BLOCKED" for e in db["audit"]), "توثيق المنع")
    record_daily(db, "306", "pest", who=_OWN, now=T0)
    c(record_daily(db, "306", "hygiene", who=_OWN, now=T0 + 1).kind == "block", "المبيد المعلّق يحمي الغرفة")
    c(record_daily(db, "305", "cook", who=_OWN, now=T0 + 2).ok, "تنزيل السخان الطوعي لا يُمنع")


def t_shield_lift(c):
    db = _db()
    rid = record_maint(db, "306", "ac", who=_OWN, now=T0).data["rid"]
    c(record_daily(db, "306", "heater", who=_OWN, now=T0 + 1).kind == "block", "محمية قبل الإصلاح")
    fix_repair(db, rid, who=_OWN, now=T0 + 10)
    c(record_daily(db, "306", "heater", who=_OWN, now=T0 + 11).ok, "بانتظار التأكيد لا تحمي")
    db2 = _db()
    rid2 = record_maint(db2, "306", "ac", who=_OWN, now=T0).data["rid"]
    fix_repair(db2, rid2, who=_OWN, now=T0 + 10)
    resident_verify(db2, rid2, True, who=_RES, now=T0 + 20)
    c(record_daily(db2, "306", "heater", who=_OWN, now=T0 + 30).ok, "تُسجَّل المخالفة بعد تأكيد الساكن")
    db3 = _db()
    rid3 = record_maint(db3, "306", "ac", who=_OWN, now=T0).data["rid"]
    fix_repair(db3, rid3, who=_OWN, now=T0 + 10)
    resident_verify(db3, rid3, False, who=_RES, now=T0 + 20)
    c(record_daily(db3, "306", "heater", who=_OWN, now=T0 + 30).kind == "block", "رفض الساكن يعيد الدرع")


def t_negation(c):
    cases = [
        ("304 مكيف وصوبر", ["ac", "plumb"], ""), ("٣٠٤ المكيف", ["ac"], ""),
        ("304 المكيف مو خربان", [], ""), ("308 مو مكيف", [], ""), ("304 مكيف سليم", [], ""),
        ("304 المكيف مو شغال", ["ac"], ""), ("304 مكيف مو خربان وصوبر", ["plumb"], ""),
        ("304 مكيف مو صوبر", ["ac"], ""), ("304 ما فيه سخان", [], ""), ("304 مكيف ما يبرد", ["ac"], ""),
        ("102 يطبخ", [], "cook"), ("104 نظيفة", [], "clean"), ("304 سخان ونظافة", [], "both"), ("203 مبيد", [], "pest"),
        ("304 سخان بالسبت", [], "cook"),
    ]
    for txt, items, daily in cases:
        it = parse_command(txt)
        c(it.maint == items and it.daily == daily, f"«{txt}» ← {it.maint}/{it.daily}")
    c(parse_command("304 305 نظيفة").multi_room, "رقما غرفة")
    c(parse_command("مكيف", default_room="307").room == "307", "الغرفة المحددة افتراضياً")
    db = _db()
    before = copy.deepcopy({k: v for k, v in db.items() if k != "audit"})
    parse_command("304 مكيف وصوبر")
    c(before == {k: v for k, v in db.items() if k != "audit"}, "المحلل اللغوي لا يغيّر البيانات")


def t_multi(c):
    db = _db()
    r = run_intent(db, parse_command("٣٠٤ مكيف وصوبر"), who=_OWN, now=T0)
    c(r.ok and sorted(x["item"] for x in db["repairs"]) == ["ac", "plumb"], "بلاغان من جملة واحدة")
    c({x["asset"] for x in db["repairs"]} == {"AC-304", "PL-304"}, "أرقام الأصول")
    r2 = run_intent(db, parse_command("304 سخان"), who=_OWN, now=T0 + 1)
    c(r2.kind == "block", "الإملاء يطبّق درع العدالة")
    c(run_intent(db, parse_command("304 مكيف"), who=_OWN, now=T0 + 2).ok and len(db["repairs"]) == 2, "تكرار البلاغ لا يضاعفه")
    c(run_intent(db, parse_command("304 المكيف مو خربان"), who=_OWN, now=T0 + 3).kind in ("noop", "ok"), "النفي لا يسجل")


def t_undo(c):
    db, undo = _db(), []
    rooms = [f"3{i:02d}" for i in range(1, 20)] + [f"4{i:02d}" for i in range(1, 17)]
    for rm in rooms:
        record_daily(db, rm, "clean", who=_OWN, now=T0, undo=undo)
    c(len(undo) == UNDO_LIMIT == 30, "سقف 30 خطوة")
    for _ in range(30):
        undo_last(db, undo, who=_OWN, now=T0)
    c(len(db["followups"]) == 5 and not undo, "تراجع 30 خطوة")
    c(undo_last(db, undo, who=_OWN, now=T0).kind == "noop", "لا شيء للتراجع")
    d2, u2 = _db(), []
    record_daily(d2, "301", "heater", who=_OWN, now=T0, undo=u2)
    c(d2["history"].get("301|heater") == 1 and "3" in d2["floor_viol"], "مخالفة تكسر السلسلة")
    undo_last(d2, u2, who=_OWN, now=T0)
    c(not d2["followups"] and not d2["history"] and "3" not in d2["floor_viol"], "التراجع يعيد العداد والسلسلة")
    record_maint(d2, "302", "ac", who=_OWN, now=T0, undo=u2)
    undo_last(d2, u2, who=_OWN, now=T0)
    c(not d2["repairs"] and d2["assets"]["AC-302"]["faults"] == [], "التراجع يزيل العطل من سجل الأصل")
    record_daily(d2, "303", "heater", who=_OWN, now=T0, undo=u2)
    resolve_check(d2, d2["followups"][0]["id"], who=_OWN, now=T0 + 5)
    c(undo_last(d2, u2, who=_OWN, now=T0 + 6).kind == "warn" and len(d2["followups"]) == 1, "لا تراجع عن تغيير غيرك")
    record_daily(d2, "310", "heater", who=_OWN, now=T0, undo=u2)
    record_maint(d2, "310", "ac", who=_OWN, now=T0, undo=u2)
    clear_room(d2, "310", who=_OWN, now=T0 + 1, undo=u2)
    c(not [f for f in d2["followups"] if f["room"] == "310"], "تصفير الغرفة")
    undo_last(d2, u2, who=_OWN, now=T0 + 2)
    c(len([f for f in d2["followups"] if f["room"] == "310"]) == 1 and len([r for r in d2["repairs"] if r["room"] == "310"]) == 1, "التراجع عن التصفير")


def t_transparency(c):
    db = _db()
    rid = resident_report(db, "315", "ac", who=_RES, now=T0).data["rid"]
    r = find_repair(db, rid)
    st1 = transparency_stages(r)
    c([s[0] for s in st1] == TR_STAGES and [s[1] for s in st1] == [True, False, False, False], "بلاغ الساكن: استلام فقط")
    assign_repair(db, rid, who=_OWN, now=T0 + 10)
    c([s[1] for s in transparency_stages(r)] == [True, True, False, False], "بعد التوجيه")
    start_repair(db, rid, who=_OWN, now=T0 + 20)
    c([s[1] for s in transparency_stages(r)] == [True, True, True, False], "جاري الإصلاح")
    fix_repair(db, rid, who=_OWN, now=T0 + 30)
    c(all(s[1] for s in transparency_stages(r)), "بانتظار التأكيد")
    c(not resident_verify(db, rid, True, who=_RES, now=T0 + 35, room="316").ok and r["status"] == "verify", "ساكن غرفة أخرى لا يؤكد")
    resident_verify(db, rid, False, who=_RES, now=T0 + 40, room="315")
    c(r["status"] == "open" and r["urgent"] and r["repeat"] == 2 and not transparency_stages(r)[2][1], "الرفض يعيد الفتح بأولوية")
    c(not resident_verify(db, rid, True, who=_RES, now=T0 + 50).ok, "لا تأكيد لبلاغ غير جاهز")


def t_warranty(c):
    db = _db()
    r1 = record_maint(db, "311", "ac", who=_OWN, now=T0)
    _close(db, r1.data["rid"], T0 + 3600)
    r2 = record_maint(db, "311", "ac", who=_OWN, now=T0 + 3 * DAY)
    c(r2.data["warranty"] and not r2.data["replace"], "عطل بعد 3 أيام ← ضمان")
    _close(db, r2.data["rid"], T0 + 3 * DAY + 3600)
    r3 = record_maint(db, "311", "ac", who=_OWN, now=T0 + 4 * DAY)
    c(r3.data["replace"] and r3.data["aid"] == "AC-311", "3 أعطال خلال 60 يوماً ← استبدال")
    _close(db, r3.data["rid"], T0 + 4 * DAY + 3600)
    db2 = _db()
    a = record_maint(db2, "312", "plumb", who=_OWN, now=T0)
    _close(db2, a.data["rid"], T0 + 3600)
    b = record_maint(db2, "312", "plumb", who=_OWN, now=T0 + 31 * DAY)
    c(not b.data["warranty"], "خارج مدة الضمان")
    c(any(e["action"] == "WARRANTY_CLAIM" for e in db["audit"]) and any(e["action"] == "REPLACE_RULE" for e in db["audit"]), "توثيق الضمان والاستبدال")


def t_contract(c):
    db = _db()
    db["contract"].update(type="fixed", sla_h=48, penalty_per_day=100, monthly=30000, cap_pct=10)
    record_maint(db, "310", "ac", who=_OWN, now=T0 - 5 * DAY)           # 120 ساعة ← 72 متأخرة ← 3 أيام
    x = contract_calc(db, T0)
    c(len(x["rows"]) == 1 and x["rows"][0]["days"] == 3 and x["raw"] == 300 and x["due"] == 300, "حسم 3 أيام × 100")
    db["contract"]["cap_pct"] = 0.5
    y = contract_calc(db, T0)
    c(y["due"] == 150 and y["capped"], "السقف يعمل")
    db["contract"]["cap_pct"] = 10
    record_maint(db, "311", "ac", who=_OWN, now=T0 - 10 * 3600)         # ضمن المهلة
    c(len(contract_calc(db, T0)["rows"]) == 1, "ضمن المهلة لا يُحسم")
    rid = record_maint(db, "312", "elec", who=_OWN, now=T0 - 3 * DAY).data["rid"]
    fix_repair(db, rid, who=_OWN, now=T0 - int(2.5 * DAY))
    resident_verify(db, rid, False, who=_RES, now=T0 - 2 * DAY)         # أُعيد فتحه: الزمن من أول بلاغ
    z = contract_calc(db, T0)
    row = next(o for o in z["rows"] if o["r"]["id"] == rid)
    c(row["days"] == 1 and row["open"], "الزمن يُحسب من أول بلاغ بعد إعادة الفتح")
    w = _db()
    w["contract"].update(type="tm", tm_rate=80, tm_hours=2)
    r1 = record_maint(w, "313", "ac", who=_OWN, now=T0 - 20 * 3600)
    _close(w, r1.data["rid"], T0 - 19 * 3600)
    record_maint(w, "313", "ac", who=_OWN, now=T0 - 3600)
    c(contract_calc(w, T0)["tm_saved"] == 160, "قطع وزمن: ساعات غير مستحقة")
    rep = report_executive(db, T0)
    c("سعادة" in rep and db["contract"]["manager"] in rep and "Service Recovery" in rep, "التقرير التنفيذي")


def t_ranges(c):
    c(compress_ranges([f"3{i:02d}" for i in range(1, 16)]) == "من 301 إلى 315", "301..315")
    c(compress_ranges(["301", "302"]) == "301، 302", "زوج")
    c(compress_ranges(["301", "303", "304", "305", "310"]) == "301، من 303 إلى 305، 310", "مختلط")
    db = _db()
    for i in range(1, 16):
        record_daily(db, f"3{i:02d}", "clean", who=_OWN, now=T0)
    m = msg_management(db, T0 + 10)
    c("من 301 إلى 315" in m, "الرسالة المضغوطة تضغط النطاق")
    c("التغطية" in m and "الالتزام" in m, "مؤشرات الإدارة")


def t_grid(c):
    db = _db()
    record_daily(db, "304", "clean", who=_OWN, now=T0)
    idx = room_index(db)
    c(is_vanished(idx.get("304")), "الغرفة النظيفة تختفي")
    c(nearest_unvisited(db, "304") == "303", "أقرب غرفة غير مفحوصة")
    record_daily(db, "303", "clean", who=_OWN, now=T0)
    c(nearest_unvisited(db, "303") == "302", "القفز للأقرب")
    record_maint(db, "304", "ac", who=_OWN, now=T0)
    c(not is_vanished(room_index(db).get("304")), "غرفة بها عطل لا تختفي")
    d2 = _db()
    record_daily(d2, "101", "clean", who=_OWN, now=T0)
    record_daily(d2, "102", "cook", who=_OWN, now=T0)
    c(expire_resolved(d2, T0 + 4 * DAY) == 0, "قبل 5 أيام لا تعود")
    c(expire_resolved(d2, T0 + 5 * DAY + 1) == 1 and [f["room"] for f in d2["followups"]] == ["102"], "بعد 5 أيام تعود النظيفة بيضاء فقط")


def t_claim(c):
    db = _db()
    record_daily(db, "304", "heater", who=_OWN, now=T0)
    r = resident_heater(db, "304", who=_RES, now=T0 + 1)
    f = get_followup(db, "304")
    c(r.kind == "claim" and f["cat"] == "heater" and f["state"] == "check", "الادعاء لا يمسح سجل المشرف")
    c(len(db["claims"]) == 1 and any(e["action"] == "RESIDENT_HEATER_CLAIM" for e in db["audit"]), "الادعاء موثّق")
    resident_heater(db, "304", who=_RES, now=T0 + 2)
    c(len(db["claims"]) == 1, "لا ادعاء مكرر")
    record_daily(db, "305", "cook", who=_OWN, now=T0)
    c(resident_heater(db, "305", who=_Who_for("305"), now=T0 + 3).kind == "heater" and get_followup(db, "305")["state"] == "basket", "«يطبخ» يُغلق ذاتياً")
    handle_claim(db, db["claims"][0]["id"], True, who=_OWN, now=T0 + 4)
    c(get_followup(db, "304")["state"] == "basket", "اعتماد الادعاء")
    d2 = _db()
    for rnd in range(2):
        for it in ITEMS:
            rid = resident_report(d2, "316", it, who=_RES, now=T0 + rnd * 100).data["rid"]
            _close(d2, rid, T0 + rnd * 100 + 10)
    c(resident_report(d2, "316", "ac", who=_RES, now=T0 + 500).kind == "warn", "سقف بلاغات الساكن اليومي")
    c(resident_report(d2, "316", "ac", who=_RES, now=T0 + DAY + 1000).ok, "يتجدد السقف بعد 24 ساعة")


def _Who_for(room):
    return Who(f"الساكن (غرفة {room})", "resident")


def t_rbac(c):
    pins = [("owner", "12345678"), ("manager", "2222"), ("assistant", "3333"), ("tech", "4444")]
    c(pin_role("12345678", pins) == "owner" and pin_role("٣٣٣٣", pins) == "assistant" and pin_role(" 4444 ", pins) == "tech", "مطابقة الرموز")
    c(pin_role("0000", pins) is None and pin_role("", pins) is None and pin_role("1234567", pins) is None, "رفض الخاطئ والفارغ")
    c(pin_role("1111", [("owner", "1111"), ("manager", "1111")]) == "owner", "الأعلى صلاحية يفوز")
    g, keys = AuthGuard(), ["s:1", "ip:1.2.3.4"]
    for i in range(3):
        c(g.remaining(keys, 1000 + i) == 0, "غير مقفل قبل الثالثة")
        g.fail(keys, 1000 + i)
    c(g.remaining(keys, 1003) > 55, "قفل 60 ثانية بعد 3 محاولات")
    c(g.remaining(keys, 1063) == 0, "ينتهي القفل")
    g.ok(keys)
    g2 = AuthGuard()
    for i in range(12):
        g2.fail([f"s:{i}"], 2000 + i)
    c(g2.remaining(["s:new"], 2013) > 0, "القفل العام يمنع تدوير الجلسات")
    c(not can("tech", "field") and can("tech", "tech_fix") and not can("manager", "admin") and can("manager", "reports"), "مصفوفة الأدوار 1")
    c(not can("assistant", "admin") and can("owner", "admin") and not can("resident", "field") and not can("guest", "tech_fix"), "مصفوفة الأدوار 2")
    c(SECTIONS["tech"] == ["tech"] and SECTIONS["resident"] == ["portal"] and SECTIONS["manager"] == ["quality"], "أقسام الأدوار")


def t_store(c):
    d = Path(tempfile.mkdtemp(prefix="sakan_selftest_"))
    try:
        s1 = Store(d / "t.json")

        def bump(db):
            db["settings"]["n"] = db["settings"].get("n", 0) + 1
            audit(db, "TEST_BUMP", "x", "n", _OWN, time.time())
        ths = [threading.Thread(target=lambda: [s1.transact(bump) for _ in range(25)]) for _ in range(8)]
        [t.start() for t in ths]
        [t.join() for t in ths]
        c(s1.db["settings"]["n"] == 200, "تزامن: 200 تعديل من 8 خيوط")
        ok, _bad = s1.verify()
        c(ok and s1.audit_count("TEST_BUMP") == 200, "سلسلة التدقيق سليمة بعد التزامن")
        s2 = Store(d / "t.json")
        c(s2.db["settings"]["n"] == 200 and s2.verify()[0] and len(s2.db["audit"]) == len(s1.db["audit"]), "إعادة التحميل من الملفات")
        c(not [p for p in d.iterdir() if p.name.endswith(".tmp")], "لا ملفات مؤقتة متروكة")
        src = inspect.getsource(Store._write_core)
        c("os.replace" in src and "fsync" in src and ".tmp" in src, "الكتابة الذرّية: ملف مؤقت + fsync + os.replace")
        raw_before = (d / "t.json").read_bytes()
        try:
            s1.transact(lambda db: db["settings"].__setitem__("bad", {1, 2}))     # غير قابل للتسلسل ← يفشل الحفظ في منتصف الكتابة
            c(False, "كان يجب أن يفشل الحفظ")
        except TypeError:
            c(True, "")
        c((d / "t.json").read_bytes() == raw_before and "bad" not in s1.db["settings"], "فشل الحفظ لا يمس الملف القديم ولا الذاكرة")
        c(not [p for p in d.iterdir() if p.name.endswith(".tmp")] and s1.audit_count("PERSIST_FAILED") == 1 and s1.verify()[0], "توثيق فشل الحفظ بلا ملفات متروكة")
        lines = (d / "t_audit.jsonl").read_text(encoding="utf-8").splitlines()
        lines[5] = lines[5].replace('"INIT"', '"HACK"').replace("TEST_BUMP", "HACKED")
        (d / "t_audit.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
        c(not Store(d / "t.json").verify()[0], "كشف العبث بسجل التدقيق")
        core = validate_core({"followups": [{"room": "304", "cat": "heater", "state": "check", "ts": T0}], "repairs": []})
        n0 = s1.audit_count()
        s1.transact(lambda db: replace_core(db, core, who=_OWN, now=T0, why="BACKUP_IMPORT"))
        c(len(s1.db["followups"]) == 1 and s1.audit_count() > n0 and s1.verify()[0], "الاستيراد يحفظ سجل التدقيق")
        try:
            validate_core({"followups": [{"room": "999", "cat": "heater", "state": "check", "ts": T0}]})
            c(False, "رفض غرفة غير صالحة")
        except ValueError:
            c(True, "")
        leg = {"v": 5, "data": {"followups": [{"room_code": "304", "cat": "سحب سخان", "state": "بانتظار التشيك", "ts": 1.8e12, "count": 2, "not_done": True}],
                                "repairs": [{"room_code": "404", "item": "تهريب خفيف", "status": "بانتظار تأكيد الساكن 👍", "ts": 1.8e12}]}}
        core2, summ = convert_legacy_v5(leg)
        c(summ["followups"] == 1 and summ["repairs"] == 1 and core2["followups"][0]["state"] == "check" and core2["repairs"][0]["item"] == "plumb"
          and core2["repairs"][0]["status"] == "verify", "تحويل نسخة v13 القديمة")
    finally:
        shutil.rmtree(d, ignore_errors=True)


SELF_TESTS = [
    ("t_xss", "ترميز XSS وتنظيف النص", "الوسوم تتحول لنص ميت، ومحارف تجاوز الاتجاه تُزال", t_xss),
    ("t_params", "فحص معاملات الرابط", "^[1-6][0-9]{2}$ بـ fullmatch: 304 ✓ ، 3a4/3041/<b> ✗ ، 108 غير موجودة", t_params),
    ("t_shield_block", "درع العدالة يمنع", "عطل أو مبيد معلّق ← لا مخالفة، ويُوثَّق المنع", t_shield_block),
    ("t_shield_lift", "رفع الدرع بعد التأكيد", "تأكيد الساكن يرفعه ورفضه يعيده", t_shield_lift),
    ("t_negation", "فهم النفي في الإملاء", "«مو خربان» لا تسجل • «مو شغال» تسجل • والمحلل لا يغيّر البيانات", t_negation),
    ("t_multi", "أوامر متعددة بجملة", "«٣٠٤ مكيف وصوبر» = بلاغان + أصلان + درع", t_multi),
    ("t_undo", "التراجع 30 خطوة", "السقف والتحقق من تغيير الغير وتصفير الغرفة", t_undo),
    ("t_transparency", "الشفافية التشغيلية", "4 مراحل بالترتيب + إعادة الفتح بأولوية", t_transparency),
    ("t_warranty", "الضمان والاستبدال", "عطل خلال 30 يوماً = ضمان • 3 أعطال/60 يوماً = استبدال", t_warranty),
    ("t_contract", "حسميات المقاول", "سعر ثابت وسقف وقطع وزمن وإعادة الفتح", t_contract),
    ("t_ranges", "ضغط نطاقات الغرف", "من 301 إلى 315 في تقرير الإدارة", t_ranges),
    ("t_grid", "الشبكة المتبخرة", "الاختفاء + القفز للأقرب + عودة النظيفة بعد 5 أيام", t_grid),
    ("t_claim", "ادعاء تسليم الساكن", "لا يمسح سجل المشرف + سقف يومي", t_claim),
    ("t_rbac", "الصلاحيات على الخادم", "hmac + قفل 60 ثانية + قفل عام + مصفوفة الأدوار", t_rbac),
    ("t_store", "الحفظ الذرّي والتدقيق", "تزامن 8 خيوط + os.replace + سلسلة SHA-256 + استيراد v13", t_store),
]
assert len(SELF_TESTS) == 15


def run_self_tests(store: Store | None = None) -> dict:
    before = db_digest(store.snapshot()) if store else ""
    out = []
    for tid, name, desc, fn in SELF_TESTS:
        ck, t0 = _Chk(), time.perf_counter()
        try:
            fn(ck)
        except Exception as e:                                # أي استثناء = فشل الاختبار
            ck.bad.append(f"استثناء {type(e).__name__}: {e}")
        out.append({"id": tid, "name": name, "desc": desc, "ok": not ck.bad, "detail": "؛ ".join(b for b in ck.bad if b) or "ناجح",
                    "ms": (time.perf_counter() - t0) * 1000})
    after = db_digest(store.snapshot()) if store else ""
    return {"results": out, "pass": sum(1 for r in out if r["ok"]), "total": len(out), "untouched": before == after, "digest": before[:12]}


# =============================================================================
# 12) الواجهة — أساسات: CSS داكن RTL بأزرار 54px+ ، بطاقات HTML آمنة، الجلسة، الدخول
# =============================================================================
CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&display=swap');
:root{color-scheme:dark}
html,body,.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"],[data-testid="stDialog"]{direction:rtl}
.stApp,.stMarkdown,.stMarkdown *,button,button p,input,textarea,label,label p,[data-baseweb="tab"] p,[data-testid="stExpander"] summary p,
[data-testid="stCaptionContainer"] *,[data-testid="stWidgetLabel"] *,[data-baseweb="select"] *,[data-baseweb="popover"] li{font-family:'Cairo','Segoe UI',Tahoma,Arial,sans-serif!important}
.stApp{background:#080c14!important;color:#e2e8f0!important}
header[data-testid="stHeader"],#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="stStatusWidget"],[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"]{display:none!important}
.block-container{padding:.55rem .7rem 5rem!important;max-width:980px!important;margin:0 auto!important}
h1,h2,h3,h4,h5,h6,.stMarkdown p,.stMarkdown li,label,[data-testid="stWidgetLabel"] p,[data-testid="stCaptionContainer"] *{color:#e2e8f0!important}
[data-testid="stCaptionContainer"] *{color:#94a3b8!important}
a{color:#7dd3fc!important}
pre,code{direction:ltr;text-align:left}
/* ---- مدخلات (تعمل مع الإصدارات القديمة والجديدة من Streamlit) ---- */
[data-testid="stTextInputRootElement"],[data-testid="stNumberInputContainer"],[data-testid="stTextAreaRootElement"],[data-baseweb="select"]>div,[data-baseweb="input"],[data-baseweb="textarea"],[data-baseweb="base-input"]{background:#161f30!important;border:1px solid rgba(255,255,255,.2)!important;border-radius:14px!important}
.stTextInput input,.stTextArea textarea,.stNumberInput input,[data-testid="stTextInputField"],[data-testid="stNumberInputField"]{background:transparent!important;color:#f8fafc!important;border:0!important}
[data-testid="stNumberInputContainer"] button,[data-testid="stTextInputRootElement"] button{background:transparent!important;border:0!important;min-height:0!important;color:#cbd5e1!important}
input,textarea{direction:rtl;text-align:right;color:#f8fafc!important;-webkit-text-fill-color:#f8fafc!important}
input[type="number"],input[type="password"]{direction:ltr;text-align:right}
::placeholder{color:#94a3b8!important;-webkit-text-fill-color:#94a3b8!important;opacity:1}
[data-testid="stSlider"]{direction:ltr}
[data-testid="stSlider"] label,[data-testid="stSlider"] [data-testid="stWidgetLabel"]{direction:rtl;text-align:right}
[data-baseweb="popover"] ul,[data-baseweb="menu"],[role="listbox"]{background:#111827!important;color:#e2e8f0!important}
[data-baseweb="popover"] li:hover{background:#1e293b!important}
[data-testid="stForm"]{border:0!important;padding:0!important;background:transparent!important}
[data-testid="stFileUploader"] section{background:#111827!important;border:1px dashed rgba(255,255,255,.25)!important;border-radius:14px!important}
[data-testid="stFileUploader"] *{color:#cbd5e1!important}
/* ---- أزرار: منطقة الإبهام ---- */
.stButton>button,.stDownloadButton>button,.stFormSubmitButton>button,[data-testid="stLinkButton"] a,a[data-testid="stBaseLinkButton-secondary"]{min-height:56px;border-radius:16px;font-weight:800;font-size:1.02rem;background:#111827;color:#f8fafc!important;border:1px solid rgba(255,255,255,.2);line-height:1.35}
.stButton>button p,.stDownloadButton>button p,.stFormSubmitButton>button p{font-weight:800;color:inherit!important}
.stButton>button:active,.stFormSubmitButton>button:active{transform:scale(.97)}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:#7dd3fc;color:#fff!important}
.stButton>button[kind="primary"],button[data-testid="stBaseButton-primary"],button[data-testid="stBaseButton-primaryFormSubmit"]{background:#10b981!important;color:#04130d!important;border-color:#34d399!important}
.stButton>button[kind="primary"] p,button[data-testid="stBaseButton-primary"] p,button[data-testid="stBaseButton-primaryFormSubmit"] p{color:#04130d!important}
.stButton>button:disabled{opacity:.45}
.st-key-b_clean button{background:linear-gradient(135deg,#047857,#10b981)!important;border-color:#6ee7b7!important;min-height:64px;font-size:1.15rem}
.st-key-b_clean button p{color:#ecfdf5!important}
.st-key-b_cook button{background:#713f12!important;border-color:#eab308!important}
.st-key-b_pull button,.st-key-b_hyg button,.st-key-b_both button{background:#451a03!important;border-color:#f59e0b!important}
.st-key-b_pest button{background:#3b0764!important;border-color:#a855f7!important}
.st-key-b_ac button,.st-key-b_plumb button,.st-key-b_elec button,.st-key-p_item_ac button,.st-key-p_item_plumb button,.st-key-p_item_elec button{background:#0c4a6e!important;border-color:#38bdf8!important}
.st-key-b_undo button{background:#4c0519!important;border-color:#fb7185!important}
.st-key-p_report button{background:#0ea5e9!important;border-color:#7dd3fc!important;color:#04121f!important;min-height:64px}
.st-key-p_report button p{color:#04121f!important}
.st-key-p_heater button{background:#f59e0b!important;border-color:#fde68a!important;min-height:64px}
.st-key-p_heater button p{color:#1c1203!important}
.st-key-p_yes button,div[class*="st-key-p_ok_"] button{background:#10b981!important;color:#04130d!important}
.st-key-p_yes button p,div[class*="st-key-p_ok_"] button p{color:#04130d!important}
.st-key-p_no button,div[class*="st-key-p_bad_"] button{background:#4c0519!important;border-color:#fb7185!important}
div[class*="st-key-quick_"] button{font-size:.78rem!important;padding:0 4px!important;min-height:50px!important}
div[class*="st-key-quick_"] button p{font-size:.78rem!important;white-space:normal!important;overflow:visible!important;text-overflow:clip!important;line-height:1.2!important}
div[class*="st-key-sci_"] button{min-height:34px!important;font-size:.78rem!important;padding:0 12px!important;border-radius:12px!important;background:#0c1a2e!important;border-color:#38bdf8!important;color:#bae6fd!important}
div[class*="st-key-sci_"] button p{color:#bae6fd!important;font-size:.78rem}
div[class*="st-key-sci_"]{width:auto!important}
/* ---- صفوف أزرار لا تتكدس على الجوال ---- */
div[class*="st-key-row_"] [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;gap:.45rem!important}
div[class*="st-key-row_"] [data-testid="stColumn"],div[class*="st-key-row_"] [data-testid="column"]{min-width:0!important;flex:1 1 0!important;width:auto!important}
div[class*="st-key-row_"] .stButton>button{padding:0 6px}
/* ---- أزرار الاختيار (الأدوار/الغرف) ---- */
[data-testid="stButtonGroup"]{gap:.35rem!important;flex-wrap:wrap!important}
[data-testid="stButtonGroup"] button{min-height:46px!important;border-radius:14px!important;background:#161f30!important;color:#e2e8f0!important;border:1px solid rgba(255,255,255,.18)!important;font-weight:800!important}
[data-testid="stButtonGroup"] button p{color:inherit!important;font-weight:800!important}
[data-testid="stButtonGroup"] button[aria-checked="true"],[data-testid="stButtonGroup"] button[aria-pressed="true"],[data-testid="stButtonGroup"] button[data-testid*="Active"]{background:#0ea5e9!important;color:#04121f!important;border-color:#7dd3fc!important}
[data-testid="stButtonGroup"] button[aria-checked="true"] p,[data-testid="stButtonGroup"] button[aria-pressed="true"] p,[data-testid="stButtonGroup"] button[data-testid*="Active"] p{color:#04121f!important}
/* ---- تبويبات (تلتف على أسطر بدل التمرير الأفقي) ---- */
[role="tablist"],[data-baseweb="tab-list"]{gap:.3rem!important;flex-wrap:wrap!important;overflow:visible!important}
[data-testid="stTab"],button[role="tab"],[data-baseweb="tab"]{background:#111827!important;border:1px solid rgba(255,255,255,.14)!important;border-radius:12px!important;padding:.4rem .75rem!important;color:#cbd5e1!important;font-weight:800;height:auto!important}
[data-testid="stTab"] *,button[role="tab"] *,[data-baseweb="tab"] *{color:inherit!important;font-weight:800}
[data-testid="stTab"][aria-selected="true"],button[role="tab"][aria-selected="true"],[aria-selected="true"][data-baseweb="tab"]{background:#0c4a6e!important;color:#fff!important;border-color:#38bdf8!important}
[data-baseweb="tab-highlight"],[data-baseweb="tab-border"],[role="tablist"]>div[style*="width"]{display:none!important}
button[aria-label*="scroll"],[role="tablist"]~button{display:none!important}
[data-testid="stExpander"] details{background:#111827!important;border:1px solid rgba(255,255,255,.14)!important;border-radius:16px!important}
[data-testid="stExpander"] summary,[data-testid="stExpander"] summary *{color:#e2e8f0!important}
div[role="dialog"]{background:#0f172a!important;color:#e2e8f0!important;border:1px solid rgba(56,189,248,.5);border-radius:20px}
div[role="dialog"] *{color:#e2e8f0}
[data-testid="stToggle"] label p,[data-testid="stCheckbox"] label p{color:#e2e8f0!important}
[data-testid="stAlert"]{border-radius:14px}
/* ---- بطاقات المنظومة ---- */
.c-card{background:#111827;border:1px solid rgba(255,255,255,.13);border-radius:18px;padding:11px 14px;margin:6px 0;color:#e2e8f0}
.c-card b{color:#f8fafc}
.c-hero{border-width:2px;text-align:center}
.c-title{font-weight:900;font-size:1.05rem;color:#f8fafc}
.c-big{font-weight:900;font-size:2.4rem;line-height:1.1;color:#fff}
.c-sub{font-size:.8rem;color:#94a3b8;font-weight:600}
.c-note{font-size:.76rem;color:#94a3b8;line-height:1.7}
.c-badge{display:inline-block;padding:2px 10px;border-radius:999px;font-weight:800;font-size:.78rem;border:1px solid rgba(255,255,255,.22);margin:2px;background:rgba(255,255,255,.04)}
.c-grid{display:grid;gap:8px;margin:6px 0}
.c-g2{grid-template-columns:repeat(2,minmax(0,1fr))}.c-g3{grid-template-columns:repeat(3,minmax(0,1fr))}
.c-g4{grid-template-columns:repeat(4,minmax(0,1fr))}.c-g6{grid-template-columns:repeat(6,minmax(0,1fr))}
@media (max-width:560px){.c-g4{grid-template-columns:repeat(2,minmax(0,1fr))}.c-g6{grid-template-columns:repeat(3,minmax(0,1fr))}}
.c-stat{background:#0b1220;border:1px solid rgba(255,255,255,.1);border-radius:14px;padding:8px 6px;text-align:center}
.c-stat small{display:block;font-size:.68rem;color:#94a3b8;font-weight:700}
.c-stat b{display:block;font-size:1.12rem;font-weight:900}
.c-stat em{display:block;font-style:normal;font-size:.62rem;color:#64748b}
.c-mini{background:#161f30;border:1px solid rgba(255,255,255,.1);border-radius:14px;padding:6px 4px;text-align:center}
.c-mini.gold{border-color:#fcd34d;background:rgba(245,158,11,.14)}
.c-mini b{display:block;font-size:.72rem;color:#cbd5e1}.c-mini big{display:block;font-size:1.15rem;font-weight:900;color:#fff}.c-mini small{display:block;font-size:.58rem;color:#94a3b8}
.c-bar{height:6px;background:#1e293b;border-radius:99px;overflow:hidden;margin:3px 0}
.c-bar>i{display:block;height:100%;background:#fb923c;border-radius:99px}
.c-tr{display:flex;gap:4px;margin-top:4px}
.c-tr>.tr{flex:1;text-align:center}
.c-tr>.tr>i{display:block;height:7px;border-radius:99px;background:#334155}
.c-tr>.tr>span{display:block;font-size:.64rem;color:#64748b;margin-top:2px;font-weight:700}
.c-tr>.tr.on>i{background:#34d399}.c-tr>.tr.on>span{color:#e2e8f0}
.c-tr>.tr.now>i{background:#38bdf8;animation:pulse 1.2s ease-in-out infinite}
@keyframes pulse{50%{opacity:.45}}
.c-tbl{width:100%;border-collapse:collapse;font-size:.76rem}
.c-tbl th{background:#161f30;color:#7dd3fc;text-align:right;padding:5px 7px;border:1px solid rgba(255,255,255,.1)}
.c-tbl td{padding:5px 7px;border:1px solid rgba(255,255,255,.08);color:#cbd5e1;vertical-align:top}
.c-scroll{overflow-x:auto}
.c-svg svg{width:100%;height:auto;display:block}
.c-flash{border-radius:14px;padding:9px 12px;margin:6px 0;font-weight:800;font-size:.9rem;white-space:pre-line}
.f-ok{background:rgba(16,185,129,.16);border:1px solid #34d399;color:#a7f3d0}
.f-warn{background:rgba(245,158,11,.16);border:1px solid #fbbf24;color:#fde68a}
.f-block{background:rgba(56,189,248,.16);border:2px solid #38bdf8;color:#bae6fd}
.f-err{background:rgba(251,113,133,.16);border:1px solid #fb7185;color:#fecdd3}
</style>"""

TONES = {"green": "#10b981", "sky": "#38bdf8", "amber": "#f59e0b", "rose": "#fb7185", "purple": "#a78bfa",
         "slate": "#94a3b8", "pink": "#f472b6", "lime": "#a3e635", "teal": "#2dd4bf", "orange": "#fb923c"}


def H(s: str) -> None:
    """يعرض HTML (كله مُرمَّز بـ esc عند إدخال أي نص ديناميكي). نزيل الأسطر الفارغة والمسافات البادئة
    حتى لا يحوّلها مفسّر الماركداون إلى كتل برمجية."""
    st.markdown("\n".join(ln.strip() for ln in str(s).strip().splitlines() if ln.strip()), unsafe_allow_html=True)


def card(inner: str, tone: str = "slate", extra: str = "", cls: str = "") -> str:
    return f'<div class="c-card {cls}" style="border-color:{TONES[tone]}66;{extra}">{inner}</div>'


def stat(label, value, tone: str = "slate", sub: str = "") -> str:
    s = f"<em>{esc(sub)}</em>" if sub else ""
    return f'<div class="c-stat"><small>{esc(label)}</small><b style="color:{TONES[tone]}">{esc(value)}</b>{s}</div>'


def badge(txt, tone: str = "slate") -> str:
    return f'<span class="c-badge" style="border-color:{TONES[tone]}88;color:{TONES[tone]}">{esc(txt)}</span>'


def table_html(head: list, rows: list) -> str:
    th = "".join(f"<th>{esc(h)}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="c-scroll"><table class="c-tbl"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def tr_bar_html(r: dict) -> str:
    S = transparency_stages(r)
    cur = sum(1 for s in S if s[1])
    cells = []
    for i, (name, done, _ts) in enumerate(S):
        cls = ("on" if done else "") + (" now" if done and i == cur - 1 and r["status"] != "fixed" else "")
        cells.append(f'<div class="tr {cls}"><i></i><span>{i + 1}. {esc(name)}</span></div>')
    return '<div class="c-tr">' + "".join(cells) + "</div>"


def streak_html(db: dict, now: float) -> str:
    cells = []
    for fc, F in FLOORS.items():
        d = streak_days(db, fc, now)
        gap = next_badge_gap(d)
        tail = (f"باقي {gap} ي" if gap else "🏆")
        cells.append(f'<div class="c-mini {"gold" if d >= 30 else ""}"><b>{esc(F["short"])}</b><big>{d}🔥</big>'
                     f'<div class="c-bar"><i style="width:{min(100, round(d / 30 * 100))}%"></i></div><small>{esc(badge_for(d))} {esc(tail)}</small></div>')
    return '<div class="c-grid c-g6">' + "".join(cells) + "</div>"


# ---- الجلسة ----
SS_DEFAULTS = {
    "role": "", "login_at": 0.0, "preview": "", "sid": "", "login_msg": "", "flash": None, "shield_msg": "",
    "sel_floor": "1", "sel_room": "101", "show_hidden": False, "undo": [], "portal_step": "", "peak": None,
    "portal_room_sim": "", "auto_refresh": False, "test_res": None, "js_step": 0, "js_single": {}, "js_joint": {},
    "portal_init": False,
}


def init_session() -> None:
    ss = st.session_state
    for k, v in SS_DEFAULTS.items():
        if k not in ss:
            ss[k] = copy.deepcopy(v)
    if not ss["sid"]:
        ss["sid"] = secrets.token_hex(8)


def nonce(key: str) -> int:
    return st.session_state.get(f"{key}__n", 0)


def bump(key: str) -> None:
    st.session_state[f"{key}__n"] = nonce(key) + 1


def _qp(key: str) -> str:
    try:
        v = st.query_params.get(key, "")
    except Exception:
        v = ""
    if isinstance(v, (list, tuple)):
        v = v[0] if v else ""
    return str(v).strip()


def read_params() -> dict:
    """معاملات الرابط (ملصقات NFC): كل قيمة تُفحص بتعبير صارم قبل أي استخدام."""
    k = _qp("k").lower()
    return {"room": sanitize_room(_qp("room")), "basket": _qp("basket") == "1", "verify": _qp("verify") == "1",
            "k": k if re.fullmatch(r"[0-9a-f]{6,32}", k) else ""}


def resident_room() -> str:
    """غرفة الساكن من الرابط بعد التحقق (الغرفة موجودة + توقيع الملصق إن فُعّل)."""
    p = read_params()
    rm = p["room"]
    if not rm or not valid_room(rm):
        return ""
    secret = read_secret("RESIDENT_TAG_SECRET")
    return "" if secret and not tag_ok(secret, rm, p["k"]) else rm


def link_problem() -> str:
    p = read_params()
    if not (p["room"] or _qp("room")):
        return ""
    if not p["room"]:
        return "رابط غير صالح: رقم الغرفة غير مقبول."
    if not valid_room(p["room"]):
        return f"الغرفة {p['room']} غير موجودة في السكن."
    return "" if resident_room() else "رابط الملصق غير موقَّع صحيحاً — امسح الملصق مجدداً أو تواصل مع المشرف."


def current_role() -> str:
    ss = st.session_state
    real = ss.get("role", "")
    if real == "owner" and ss.get("preview") in ("manager", "assistant", "tech"):
        return ss["preview"]
    if real:
        return real
    return "resident" if resident_room() else "guest"


def portal_room_now() -> str:
    """غرفة بوابة الساكن: للساكن من الرابط فقط؛ وللموظف (محاكاة) من خانة المحاكاة."""
    if current_role() == "resident":
        return resident_room()
    ss = st.session_state
    return sanitize_room(ss.get("portal_room_sim", "")) or resident_room() or ss.get("sel_room", "")


def current_who(room: str = "") -> Who:
    role = current_role()
    if role == "resident":
        return who_for("resident", room or resident_room())
    if st.session_state.get("role") == "owner" and st.session_state.get("preview"):
        return Who(f"{SUPERVISOR} (معاينة {ROLE_LABEL[role]})", "owner")
    return who_for(role)


def client_keys() -> list:
    keys = [f"s:{st.session_state.get('sid', '')}"]
    try:
        ip = str(st.context.headers.get("X-Forwarded-For", "") or "").split(",")[0].strip()
    except Exception:
        ip = ""
    if re.fullmatch(r"[0-9a-fA-F:.]{3,45}", ip):
        keys.append(f"ip:{ip}")
    return keys


def request_host() -> str:
    try:
        h = str(st.context.headers.get("Host", ""))
    except Exception:
        h = ""
    return h if re.fullmatch(r"[A-Za-z0-9.\-]{1,200}(:[0-9]{1,5})?", h) else ""


# ---- التنفيذ الحتمي مع فحص الصلاحية على الخادم ----
def flash(kind: str, msg: str) -> None:
    st.session_state["flash"] = (kind, msg) if msg else None


def act(perm: str, fn, *args, who: Who | None = None, **kw):
    """كل تعديل للبيانات يمر من هنا: صلاحية على الخادم ← معاملة ذرّية تحت القفل ← نتيجة Res."""
    role = current_role()
    if not can(role, perm):
        get_store().transact(lambda d: audit(d, "RBAC_DENY", ROLE_LABEL.get(role, role), f"محاولة بلا صلاحية: {perm}", SYSTEM, time.time()))
        flash("err", f"🔒 دورك ({ROLE_LABEL.get(role, role)}) لا يملك هذه الصلاحية")
        return None
    who = who or current_who()
    now = time.time()
    try:
        return get_store().transact(lambda d: fn(d, *args, who=who, now=now, **kw))
    except OSError as e:
        flash("err", f"⛔ تعذّر الحفظ على الخادم ({type(e).__name__}) — لم تُحفظ الحركة")
        return None


def act_resident(fn, *args, **kw):
    """أفعال الساكن: من رابط الملصق فقط، أو محاكاة من موظف يملك portal_sim. لا تُمرَّر الغرفة من الواجهة."""
    role = current_role()
    room = portal_room_now()
    if not valid_room(room) or not (role == "resident" or can(role, "portal_sim")):
        flash("err", "🔒 افتح الرابط من ملصق غرفتك")
        return None
    who = who_for("resident", room) if role == "resident" else Who(f"{current_who().name} (محاكاة ساكن غرفة {room})", st.session_state.get("role", "owner"))
    try:
        return get_store().transact(lambda d: fn(d, room, *args, who=who, now=time.time(), **kw))
    except OSError as e:
        flash("err", f"⛔ تعذّر الحفظ ({type(e).__name__})")
        return None


def select_room(rm: str) -> None:
    ss = st.session_state
    ss["sel_room"], ss["sel_floor"] = rm, rm[0]
    bump("rp")
    bump("fp")


def after(res, jump: bool = True) -> None:
    if res is None:
        return
    ss = st.session_state
    flash("block" if res.kind == "block" else ("ok" if res.ok else ("warn" if res.kind in ("warn", "noop") else "err")), res.msg)
    ss["shield_msg"] = res.msg if res.kind == "block" else ""
    if res.room and valid_room(res.room) and (jump or res.kind == "goto"):
        select_room(res.room)


def render_flash() -> None:
    f = st.session_state.get("flash")
    if f:
        kind, msg = f
        cls = {"ok": "ok", "warn": "warn", "block": "block", "err": "err"}.get(kind, "ok")
        H(f'<div class="c-flash f-{cls}">{esc(msg)}</div>')
        st.session_state["flash"] = None


def row(n: int, name: str):
    """صف أعمدة لا يتكدس على الجوال (CSS على الحاوية المفتاحية row_*)."""
    try:
        box = st.container(key=f"row_{name}")
    except TypeError:                                      # إصدار أقدم بلا key للحاويات: يعمل التطبيق بلا إصلاح CSS للجوال
        box = st.container()
    with box:
        return st.columns(n)


# ---- الدخول (على الخادم) ----
def cb_login() -> None:
    ss, store, now = st.session_state, get_store(), time.time()
    keys = client_keys()
    left = store.guard.remaining(keys, now)
    if left > 0:
        ss["login_msg"] = f"🔒 مقفل مؤقتاً. حاول بعد {left} ثانية."
        return
    role = pin_role(ss.get("login_pin", ""), active_pins(store))
    if role:
        store.guard.ok(keys)
        ss.update(role=role, login_at=now, preview="", login_msg="", auto_refresh=role in ("tech", "manager"), portal_init=False)
        who = who_for(role)
        store.transact(lambda d: audit(d, "LOGIN_OK", ROLE_LABEL[role], "دخول ناجح", who, now))
    else:
        store.guard.fail(keys, now)
        left = store.guard.remaining(keys, now)
        store.transact(lambda d: audit(d, "LOGIN_FAIL", "—", "رمز دخول خاطئ", Who("زائر", "guest"), now))
        ss["login_msg"] = f"🔒 3 محاولات خاطئة: قفل {left} ثانية." if left else "❌ رمز خاطئ."


def cb_logout() -> None:
    ss = st.session_state
    role = ss.get("role", "")
    if role:
        who = who_for(role)
        get_store().transact(lambda d: audit(d, "LOGOUT", ROLE_LABEL.get(role, role), "تسجيل خروج", who, time.time()))
    ss.update(role="", preview="", login_msg="", undo=[], flash=None, shield_msg="")


def locked_view(left: int) -> None:
    @st.fragment(run_every=1)
    def _tick():
        r = get_store().guard.remaining(client_keys(), time.time())
        if r <= 0:
            st.rerun()
        H(f'<div class="c-flash f-err">🔒 مقفل مؤقتاً بعد محاولات خاطئة. المتبقي <b>{r}</b> ثانية.</div>')
    _tick()


def render_login(store: Store) -> None:
    ss = st.session_state
    left = store.guard.remaining(client_keys(), time.time())
    if left > 0:
        locked_view(left)
        return
    with st.form("login_form", clear_on_submit=True):
        st.text_input("رمز الدخول", type="password", key="login_pin", placeholder="رمز الدخول", label_visibility="collapsed")
        st.form_submit_button("🔓 دخول", on_click=cb_login, type="primary", **_stretch(st.form_submit_button))
    if ss.get("login_msg"):
        H(f'<div class="c-flash f-err">{esc(ss["login_msg"])}</div>')
    if not read_secret("OWNER_PIN"):
        H('<div class="c-note">⚠️ لم يُضبط <b>OWNER_PIN</b> في Secrets: وُلّد رمز مؤقت يظهر في سجل الخادم (Terminal أو Manage app ← Logs). عرّف الرموز الأربعة في Secrets للاستخدام الفعلي.</div>')


def science_body(key: str) -> None:
    """بطاقة الدليل العلمي: القاعدة ← أرقامك الحية ← المراجع ← استرجاع نشط (+15 XP مرة واحدة)."""
    ss, store, now = st.session_state, get_store(), time.time()
    title, rule, live, refs, q, opts, ans = SCIENCE[key]
    db = store.snapshot()
    try:
        live_txt = live(db, now, store.audit_count)
    except Exception:
        live_txt = "—"
    H(card(f'<div class="c-title">{esc(title)}</div>', "sky"))
    H(card(f'<div class="c-sub">1. القاعدة العملية</div><b>{esc(rule)}</b>', "slate"))
    H(card(f'<div class="c-sub">2. عندك الآن (أرقام حية)</div><b style="color:#6ee7b7">{esc(live_txt)}</b>', "green"))
    items = []
    for rid in refs:
        a, t, ev, note = REFS[rid]
        e = EVID[ev]
        items.append(f'<div dir="ltr" style="text-align:left;margin:4px 0"><span class="c-badge">{e[0]} {esc(e[1])}</span> {esc(a)}. <i>{esc(t)}</i>'
                     f'<div dir="rtl" class="c-note" style="text-align:right">⚠️ {esc(note)}</div></div>')
    H(card('<div class="c-sub">3. الدليل العلمي (APA + مستوى الدليل + هامش نقدي)</div>' + "".join(items), "purple"))
    done = bool(db["sci_done"].get(key))
    chosen = ss.get(f"sciA_{key}")
    H(card(f'<div class="c-sub">4. استرجاع نشط {"(✅ أخذت الـ XP)" if done else "(+15 XP)"}</div><b>{esc(q)}</b>', "amber"))
    for i, o in enumerate(opts):
        mark = ""
        if chosen is not None:
            mark = "✅ " if i == ans else ("❌ " if i == chosen else "")
        st.button(mark + o, key=f"sq_{key}_{i}", on_click=cb_sci_answer, args=(key, i), disabled=chosen is not None, **BTN_W)
    if chosen is not None:
        H(f'<div class="c-flash {"f-ok" if chosen == ans else "f-warn"}">{"✅ صح" if chosen == ans else "❌ ليس هذا — الصحيح معلَّم ✅"}</div>')


def cb_sci_answer(key: str, i: int) -> None:
    ss = st.session_state
    if ss.get(f"sciA_{key}") is not None:
        return
    ss[f"sciA_{key}"] = i
    if i == SCIENCE[key][6]:
        res = act("science", sci_award, key)
        if res is None:
            ss.pop(f"sciA_{key}", None)


if hasattr(st, "dialog"):
    @st.dialog("🔬 الدليل العلمي", width="large")
    def science_dialog(key: str) -> None:
        science_body(key)
else:                                                       # إصدارات أقدم بلا st.dialog
    def science_dialog(key: str) -> None:
        with st.expander("🔬 الدليل العلمي", expanded=True):
            science_body(key)


def sci_btn(key: str, where: str = "") -> None:
    """زر 🔬 صغير بجانب كل ميزة رئيسية؛ يظهر لمن يملك صلاحية العرض (غير الساكن)."""
    if can(current_role(), "science") and st.button("🔬 الدليل العلمي", key=f"sci_{key}_{where}", help="القاعدة + المرجع + سؤال استرجاع (+15 XP)"):
        st.session_state.pop(f"sciA_{key}", None)
        science_dialog(key)


# =============================================================================
# 13) ⚡ قمرة التشغيل الميداني (النظام 1: صامتة وسريعة — أزرار كبيرة وشبكة متبخرة)
# =============================================================================
def cb_daily(cat: str) -> None:
    ss = st.session_state
    after(act("field", record_daily, ss["sel_room"], cat, undo=ss["undo"]))


def cb_maint(item: str) -> None:
    ss = st.session_state
    after(act("field", record_maint, ss["sel_room"], item, undo=ss["undo"]))


def cb_undo() -> None:
    after(act("field", undo_last, st.session_state["undo"]))


def cb_clear() -> None:
    ss = st.session_state
    after(act("field", clear_room, ss["sel_room"], undo=ss["undo"]), jump=False)


def cb_dictation(text: str | None = None) -> None:
    ss = st.session_state
    txt = text if text is not None else ss.get("dict_input", "")
    if not clean_text(txt):
        return
    it = parse_command(txt, default_room=ss["sel_room"])
    if not it.understood:
        flash("warn", "🤔 لم أفهم الأمر — اكتب رقم الغرفة والحالة (مثل: 304 صوبر ومكيف)")
        return
    after(act("field", run_intent, it, undo=ss["undo"]))


def cb_basket(fid: str) -> None:
    after(act("field", mark_basket, fid), jump=False)


def room_icon(info) -> str:
    if not info:
        return "⚪"
    if info["r"]:
        return "🛡️"
    f = info["f"]
    if not f:
        return "⚪"
    s = f["state"]
    if s == "locked":
        return "🔒"
    if s in ("done", "basket"):
        return "☑️"
    if s == "cooking":
        return "🍳"
    if f["not_done"] or f["count"] >= 2:
        return "❗"
    if s == "clean":
        return "🟢"
    if s in ("pest_wait", "pest_late"):
        return "🟣"
    return "🟠"


def hero_html(db: dict, idx: dict, room: str) -> str:
    info = idx.get(room) or {"f": None, "r": []}
    sts = []
    f = info["f"]
    if f:
        sts.append(f"🟠 {f['detail']}" + (f" (مرّة {f['count']})" if f["count"] > 1 else "") if f["state"] == "check" else STATES[f["state"]])
        if f.get("root_cause"):
            sts.append(f"🐟 {f['root_cause']}")
    for r in info["r"]:
        sts.append(f"{ITEMS[r['item']]['emoji']} {ITEMS[r['item']]['ar']}" + (" (بانتظار تأكيد الساكن 👍)" if r["status"] == "verify" else ""))
    sh = shield_reasons(db, room, idx)
    shield_b = f'<div style="margin-top:6px">{badge("🛡️ درع العدالة مفعّل (" + " + ".join(sh) + ")", "sky")}</div>' if sh else ""
    F = FLOORS[room[0]]
    inner = (f'<div class="c-title">🚪 {esc(format_room(room))}</div><div class="c-sub">{esc(F["urdu"])}</div>'
             f'<div style="margin-top:4px;font-weight:800;color:#e2e8f0">{esc(" | ".join(sts)) if sts else "⚪ لم تُفحص بعد"}</div>{shield_b}')
    return card(inner, "sky" if sh else "green", cls="c-hero")


def render_ops(db: dict, now: float) -> None:
    ss = st.session_state
    idx = room_index(db)

    # --- سلسلة التزام الأدوار + رسالة الشكر ---
    c = row(2, "streakhd")
    with c[0]:
        H('<div class="c-title" style="font-size:.95rem">🔥 سلسلة الالتزام (أيام بلا مخالفة سخان/نظافة)</div>')
    with c[1]:
        sci_btn("streak", "ops")
    H(streak_html(db, now))
    with st.expander("📣 رسالة شكر للقروب (5 إشادات مقابل كل تنبيه)"):
        text, meta = msg_streak(db, now)
        st.text_area("الرسالة", value=text, height=200, key=f"ta_streak_{abs(hash(text)) % 10**8}", label_visibility="collapsed")
        H(f'<div class="c-note">إشادات حقيقية من بياناتك: <b>{meta["praises"]}</b> • تنبيهات: <b>{meta["reminders"]}</b>'
          + ("" if meta["reminders"] else " — لا تنبيه حتى تتوفر 5 إشادات صادقة") + "</div>")
        st.link_button("📲 فتح واتساب بالرسالة", wa_link(text), **_stretch(st.link_button))

    render_flash()

    # --- الإملاء الذكي ---
    with st.form("dict_form", clear_on_submit=True):
        st.text_input("إملاء سريع", key="dict_input", placeholder="🎙️ إملاء سريع: 304 صوبر ومكيف — أو: 105 نظيفة", label_visibility="collapsed")
        st.form_submit_button("⚡ نفّذ", on_click=cb_dictation, type="primary", **_stretch(st.form_submit_button))
    q = row(4, "quick")
    for i, txt in enumerate(("102 يطبخ", "304 صوبر ومكيف", "104 نظيفة", "203 مبيد")):
        with q[i]:
            st.button(txt, key=f"quick_{i}", on_click=cb_dictation, args=(txt,), **BTN_W)

    # --- الشبكة المتبخرة ---
    fl = st.pills("الدور", list(FLOORS), default=ss["sel_floor"], selection_mode="single", format_func=lambda c_: FLOORS[c_]["short"],
                  key=f"fp_{nonce('fp')}", label_visibility="collapsed")
    if fl is None:
        bump("fp")
        st.rerun()
    if fl != ss["sel_floor"]:
        ss["sel_floor"] = fl
        ss["sel_room"] = (unvisited(db, fl, idx) or floor_rooms(fl))[0]
        bump("rp")
    fc = ss["sel_floor"]
    rooms = floor_rooms(fc)
    hidden = [r for r in rooms if is_vanished(idx.get(r))]
    vis = rooms if ss["show_hidden"] else [r for r in rooms if r not in hidden]
    if vis:
        pick = st.pills("الغرفة", vis, default=ss["sel_room"] if ss["sel_room"] in vis else None, selection_mode="single",
                        format_func=lambda r: f"{room_icon(idx.get(r))} {r}", key=f"rp_{nonce('rp')}", label_visibility="collapsed")
        if pick and pick != ss["sel_room"]:
            ss["sel_room"], ss["shield_msg"] = pick, ""
    else:
        H(f'<div class="c-flash f-ok">🎉 {esc(FLOORS[fc]["name"])} منجز بالكامل!</div>')
    if ss["sel_room"][0] != fc:
        ss["sel_room"] = (unvisited(db, fc, idx) or rooms)[0]
    unv = unvisited(db, fc, idx)
    H(f'<div class="c-sub">📍 {esc(FLOORS[fc]["name"])} | ✅ منجزة: <b style="color:#34d399">{len(hidden)}/{len(rooms)}</b> | ⚪ متبقي: <b style="color:#fcd34d">{len(unv)}</b></div>')
    if hidden:
        st.toggle(f"👁️ إظهار المنجزة ({len(hidden)})", key="show_hidden")
    sci_btn("vanish", "ops")

    room = ss["sel_room"]
    H(hero_html(db, idx, room))
    if ss["shield_msg"]:
        H(f'<div class="c-flash f-block">{esc(ss["shield_msg"])}</div>')

    # --- أزرار الإبهام ---
    st.button("🌟 نظيفة — تبخير فوري", key="b_clean", on_click=cb_daily, args=("clean",), type="primary", **BTN_W)
    c = row(2, "heat")
    with c[0]:
        st.button("🍳 يطبخ (سبت المُسلّم)", key="b_cook", on_click=cb_daily, args=("cook",), **BTN_W)
    with c[1]:
        st.button("🔌 سحب سخان", key="b_pull", on_click=cb_daily, args=("heater",), **BTN_W)
    c = row(2, "hyg")
    with c[0]:
        st.button("🗑️ إنذار نظافة", key="b_hyg", on_click=cb_daily, args=("hygiene",), **BTN_W)
    with c[1]:
        st.button("⚠️ سخان + نظافة", key="b_both", on_click=cb_daily, args=("both",), **BTN_W)
    st.button("🪲 دواء حشرات (يُفعّل درع العدالة 🛡️)", key="b_pest", on_click=cb_daily, args=("pest",), **BTN_W)
    c = row(3, "maint")
    for i, it in enumerate(ITEMS):
        with c[i]:
            st.button(f"{ITEMS[it]['emoji']} " + ("مكيف" if it == "ac" else ("موية" if it == "plumb" else "كهرباء")), key=f"b_{it}", on_click=cb_maint, args=(it,), **BTN_W)
    c = row(3, "ctl")
    with c[0]:
        st.button("🔒 مقفلة", key="b_lock", on_click=cb_daily, args=("locked",), **BTN_W)
    with c[1]:
        st.button(f"↩️ رجوع ({len(ss['undo'])})", key="b_undo", on_click=cb_undo, disabled=not ss["undo"], **BTN_W)
    with c[2]:
        st.button("🧹 تصفير", key="b_clear", on_click=cb_clear, **BTN_W)
    c = row(3, "sci_ops")
    with c[0]:
        sci_btn("shield", "ops")
    with c[1]:
        sci_btn("undo", "ops")
    with c[2]:
        sci_btn("dictation", "ops")

    # --- سخانات بانتظار السبت في هذا الدور + ادعاءات الساكن ---
    cooking = [f for f in db["followups"] if f["state"] == "cooking" and f["room"][0] == fc]
    if cooking:
        H(card(f'<div class="c-title" style="font-size:.9rem">🍳 سخانات بانتظار السبت في {esc(FLOORS[fc]["name"])}</div>', "amber"))
        for i in range(0, len(cooking), 3):
            c = row(3, f"cook_{i}")
            for j, f in enumerate(cooking[i:i + 3]):
                with c[j]:
                    st.button(f"📥 {f['room']} بالسبت", key=f"bk_{f['id']}", on_click=cb_basket, args=(f["id"],), **BTN_W)
        sci_btn("basket", "ops")
    pend = [x for x in db["claims"] if x["status"] == "pending"]
    if pend:
        H(f'<div class="c-flash f-warn">📨 {len(pend)} ادعاء تسليم سخان من السكان بانتظار مراجعتك (الجودة ← المراجعة).</div>')


# =============================================================================
# 14) 📱 بوابة الساكن (?room=304) — ثلاثة أزرار بلا تسجيل دخول + شفافية + ذروة ونهاية
# =============================================================================
PEAK = {
    "heater": ("🌟 بطل! تعاونك موثّق", "حطيت السخان بنفسك بدون أي مخالفة — هذا يحفظ لك ولدورك سجلاً نظيفاً.", "شکریہ! آپ کا تعاون درج ہو گیا"),
    "fixed": ("💚 شكراً لتأكيدك!", "تأكيدك هو اللي يقفل البلاغ رسمياً — صوتك هو معيار الجودة هنا.", "تصدیق کا شکریہ"),
    "report": ("✅ وصل بلاغك", "سجلنا العطل، وغرفتك محمية بدرع العدالة: ما تنكتب عليها أي مخالفة لين ينصلح.", "آپ کی شکایت درج ہو گئی"),
    "dup": ("ℹ️ بلاغك موجود مسبقاً", "العطل هذا مسجّل ويُتابَع — شوف مرحلته تحت.", "یہ شکایت پہلے سے درج ہے"),
    "reopen": ("🔁 فتحنا البلاغ من جديد", "آسفين إن الإصلاح ما كان كامل — رجع البلاغ للفني بأولوية عاجلة.", "شکایت دوبارہ کھول دی گئی"),
    "claim": ("🙏 وصل تأكيدك", "شكراً لتعاونك! المشرف بيطّلع على السبت ويحدّث حالة غرفتك.", "آپ کی تصدیق موصول ہوئی"),
}


def res_verify(db, room, rid, ok, *, who, now):
    return resident_verify(db, rid, ok, who=who, now=now, room=room)


def cb_portal_step(step: str) -> None:
    ss = st.session_state
    ss["portal_step"], ss["peak"] = step, None


def cb_portal_report(item: str) -> None:
    ss = st.session_state
    res = act_resident(resident_report, item)
    ss["portal_step"] = ""
    if res is not None:
        ss["peak"] = {"k": res.kind} if res.kind in ("report", "dup") else None
        if res.kind not in ("report", "dup"):
            flash("warn", res.msg)


def cb_portal_heater(yes: bool) -> None:
    ss = st.session_state
    ss["portal_step"] = ""
    if not yes:
        return
    res = act_resident(resident_heater)
    if res is not None:
        ss["peak"] = {"k": res.kind} if res.kind in ("heater", "claim") else None
        if res.kind not in ("heater", "claim"):
            flash("warn", res.msg)


def cb_portal_verify(rid: str, ok: bool) -> None:
    res = act_resident(res_verify, rid, ok)
    if res is not None:
        st.session_state["peak"] = {"k": res.kind} if res.kind in ("fixed", "reopen") else None
        if res.kind not in ("fixed", "reopen"):
            flash("warn", res.msg)


def cb_peak_done() -> None:
    st.session_state["peak"] = None


def peak_html(db: dict, now: float, room: str, kind: str) -> str:
    t = PEAK[kind]
    extra = ""
    if kind in ("heater", "fixed"):
        fc = room[0]
        d = streak_days(db, fc, now)
        gap = next_badge_gap(d)
        extra = (f'<div style="background:rgba(0,0,0,.3);border-radius:14px;padding:8px;margin-top:8px"><div class="c-sub">🔥 سلسلة {esc(FLOORS[fc]["name"])} بدون مخالفة</div>'
                 f'<div class="c-big">{d} يوم</div><div class="c-bar"><i style="width:{min(100, round(d / 30 * 100))}%"></i></div>'
                 f'<div class="c-sub">{esc("باقي " + str(gap) + " يوم للشارة التالية — أنت جزء منها 💪" if gap else "🏆 دوركم وصل الذهبية")}</div></div>')
    return card(f'<div class="c-title" style="font-size:1.2rem;color:#a7f3d0">{esc(t[0])}</div><div>{esc(t[1])}</div><div class="c-sub">{esc(t[2])}</div>{extra}',
                "green", "background:linear-gradient(135deg,#064e3b,#0b1220);text-align:center;border-width:2px")


def portal_tickets(mine: list) -> None:
    for r in sorted(mine, key=lambda x: x["ts"]):
        I = ITEMS[r["item"]]
        tags = (" " + badge("🔴 عاجل", "rose")) if r.get("urgent") else ""
        H(card(f'<div class="c-title" style="font-size:.95rem">{I["emoji"]} {esc(I["ar"])}{tags}</div><div class="c-sub">{esc(I["urdu"])}</div>{tr_bar_html(r)}', "sky"))
        if r["status"] == "verify":
            c = row(2, f"pv_{r['id']}")
            with c[0]:
                st.button("👍 ضبط 100%", key=f"p_ok_{r['id']}", on_click=cb_portal_verify, args=(r["id"], True), **BTN_W)
            with c[1]:
                st.button("👎 لسا خربان", key=f"p_bad_{r['id']}", on_click=cb_portal_verify, args=(r["id"], False), **BTN_W)


def render_portal(db: dict, now: float) -> None:
    ss = st.session_state
    role = current_role()
    is_res = role == "resident"
    if not is_res:
        H('<div class="c-note">🧪 محاكاة مسح ملصق NFC: اكتب رقم غرفة (التسجيل يتم باسمك كمحاكاة ساكن وفي سجل التدقيق).</div>')
        st.text_input("غرفة المحاكاة", key="portal_room_sim", max_chars=3, placeholder="مثلاً 304", label_visibility="collapsed")
    room = portal_room_now()
    if not valid_room(room):
        H(card('<div class="c-title">📱 امسح الملصق الموجود على باب غرفتك</div><div class="c-sub">ملصق NFC لغرفتك يفتح هذه الصفحة تلقائياً</div>', "sky"))
        return
    p = read_params()
    if is_res and p["basket"] and not ss["portal_init"]:
        ss["portal_step"], ss["portal_init"] = "heater", True
    F = FLOORS[room[0]]
    H(card(f'<div class="c-sub">هلا فيك يا راعي غرفة</div><div class="c-big">{esc(room)}</div>'
           f'<div class="c-sub">{esc(F["name"])} • {esc(F["urdu"])}</div>', "green", "text-align:center;border-width:2px"))
    render_flash()
    if ss["peak"]:
        H(peak_html(db, now, room, ss["peak"]["k"]))
        st.button("تمام 👌", key="p_peak_ok", on_click=cb_peak_done, **BTN_W)
    mine = [r for r in db["repairs"] if r["room"] == room and r["status"] in ("open", "verify")]
    verify = [r for r in mine if r["status"] == "verify"]
    if p["verify"] and verify:
        H('<div class="c-title">👍 بانتظار تأكيدك</div>')
        portal_tickets(verify)
        mine = [r for r in mine if r["status"] != "verify"]
    step = ss["portal_step"]
    if step == "report":
        H('<div class="c-title">🛠️ وش العطل؟ <span class="c-sub">— خرابی کیا ہے؟</span></div>')
        for it in ITEMS:
            st.button(f"{ITEMS[it]['emoji']} {ITEMS[it]['ar']}", key=f"p_item_{it}", on_click=cb_portal_report, args=(it,), **BTN_W)
        st.button("رجوع", key="p_back", on_click=cb_portal_step, args=("",), **BTN_W)
    elif step == "heater":
        H(card('<div class="c-title" style="color:#fde68a">تأكيد: حطيت سخانك في سبت المُسلّم الآن؟</div><div class="c-sub">کیا آپ نے ہیٹر ٹوکری میں رکھ دیا؟</div>', "amber", "text-align:center;border-width:2px"))
        c = row(2, "pheater")
        with c[0]:
            st.button("✅ إيه حطيته", key="p_yes", on_click=cb_portal_heater, args=(True,), **BTN_W)
        with c[1]:
            st.button("❌ لا", key="p_no", on_click=cb_portal_heater, args=(False,), **BTN_W)
    else:
        st.button("🛠️ أبلّغ عن عطل", key="p_report", on_click=cb_portal_step, args=("report",), type="primary", **BTN_W)
        H('<div class="c-sub" style="text-align:center;margin-top:-6px">خرابی کی اطلاع دیں</div>')
        st.button("🔥 حطيت السخان بالسبت", key="p_heater", on_click=cb_portal_step, args=("heater",), **BTN_W)
        H('<div class="c-sub" style="text-align:center;margin-top:-6px">ہیٹر ٹوکری میں رکھ دیا</div>')
        if verify and not p["verify"]:
            H(f'<div class="c-flash f-ok">👍 عندك {len(verify)} بلاغ بانتظار تأكيدك — شوفه تحت (مرمت کی تصدیق کریں)</div>')
    if mine:
        H('<div class="c-title" style="margin-top:6px">📍 حالة بلاغاتك</div>')
        portal_tickets(mine)
    elif not verify:
        H('<div class="c-sub" style="text-align:center">لا توجد بلاغات مفتوحة لغرفتك ✅</div>')
    st.button("🔄 تحديث الحالة", key="p_refresh", **BTN_W)
    H('<div class="c-note" style="text-align:center">🔐 لا نحفظ اسمك ولا جوالك — رقم الغرفة فقط.</div>')
    c = row(2, "portal_sci")
    with c[0]:
        sci_btn("transparency", "portal")
    with c[1]:
        sci_btn("peak", "portal")


# =============================================================================
# 15) 🔧 قائمة الفني (عربي + أوردو) — زر «تم الإصلاح» فقط
# =============================================================================
def cb_tech(kind: str, rid: str) -> None:
    fn = start_repair if kind == "start" else fix_repair
    after(act("tech_fix", fn, rid), jump=False)


def render_tech(db: dict, now: float) -> None:
    render_flash()
    opens = sorted([r for r in db["repairs"] if r["status"] == "open"], key=lambda r: (not r.get("urgent"), r["room"]))
    waiting = sum(1 for r in db["repairs"] if r["status"] == "verify")
    sla_h = db["contract"]["sla_h"]
    H(card(f'<div class="c-title">🔧 الأعطال المفتوحة ({len(opens)}) — <span class="c-sub">کھلی خرابیاں</span></div>'
           f'<div class="c-sub">بانتظار تأكيد الساكن: {waiting} • المهلة المتفق عليها {sla_h:g} ساعة</div>', "purple"))
    if not opens:
        H('<div class="c-flash f-ok">🏆 لا أعطال مفتوحة — کوئی کھلی خرابی نہیں</div>')
    for r in opens:
        I, F = ITEMS[r["item"]], FLOORS[r["room"][0]]
        late = now - r["ts"] >= sla_h * 3600
        tags = ""
        if late:
            tags += badge(f"🚨 +{sla_h:g}س", "rose")
        if r.get("urgent"):
            tags += badge("🔴 عاجل (فوری)", "rose")
        if r.get("warranty"):
            tags += badge("🛡️ ضمان — على المقاول (ضمانت)", "green")
        if r.get("replace"):
            tags += badge("♻️ استبدال (تبدیل)", "amber")
        H(card(f'<div class="c-title">{I["emoji"]} {esc(r["room"])} — {esc(I["ar"])}</div><div>{esc(I["urdu"])}</div>'
               f'<div class="c-sub">{esc(F["name"])} • {esc(F["urdu"])} • أصل {esc(r["asset"])} • منذ {esc(age_label(r["ts"], now))}</div>{tags}',
               "rose" if late else "sky"))
        c = row(2, f"t_{r['id']}")
        with c[0]:
            st.button("🔧 بدأت العمل", key=f"t_start_{r['id']}", on_click=cb_tech, args=("start", r["id"]), disabled=bool(r.get("started_at")), **BTN_W)
        with c[1]:
            st.button("✅ تم الإصلاح", key=f"t_fix_{r['id']}", on_click=cb_tech, args=("fix", r["id"]), type="primary", **BTN_W)
    H('<div class="c-note">«تم الإصلاح» يرسل البلاغ لتأكيد الساكن — الإغلاق النهائي بيد الساكن (حلقة الجودة).</div>')


# =============================================================================
# 16) 🛠️ الجودة والأصول والمقاول: المراجعة المكانية • الوقائي • العقد • الرسائل • لوحة المدير
# =============================================================================
def cb_review(kind: str, rid: str) -> None:
    table = {"assign": ("review", assign_repair), "start": ("tech_fix", start_repair), "fix": ("tech_fix", fix_repair),
             "bump": ("review", bump_repair), "resolve": ("review", resolve_check), "repeat": ("review", repeat_check),
             "pest_ok": ("review", deliver_pest), "pest_late": ("review", pest_late)}
    perm, fn = table[kind]
    after(act(perm, fn, rid), jump=False)


def cb_rootcause(fid: str) -> None:
    after(act("review", set_root_cause, fid, st.session_state.get(f"rc_{fid}", "غير محدد")), jump=False)


def cb_claim(cid: str, accept: bool) -> None:
    after(act("review", handle_claim, cid, accept), jump=False)


def cb_admin_close(rid: str) -> None:
    after(act("review", admin_close, rid, st.session_state.get(f"acr_{rid}", "")), jump=False)


def repair_card(r: dict, now: float, sla_s: float, tone: str = "sky") -> str:
    I = ITEMS[r["item"]]
    late = r["status"] == "open" and now - r["ts"] >= sla_s
    tags = ""
    if late:
        tags += badge(f"🚨 تجاوز المهلة ({hours_since(r['ts'], now)}س)", "rose")
    if r.get("urgent"):
        tags += badge("🔴 عاجل (أُعيد فتحه)", "rose")
    if r.get("warranty"):
        tags += badge("🛡️ ضمان — على المقاول", "green")
    if r.get("replace"):
        tags += badge("♻️ يوصى بالاستبدال", "amber")
    if r.get("by_resident"):
        tags += badge("🙋 بلاغ ساكن", "pink")
    return card(f'<div class="c-title" style="font-size:.95rem">{I["emoji"]} {esc(format_room(r["room"]))} — {esc(I["ar"])}</div>'
                f'<div class="c-sub">أصل {esc(r["asset"])} • منذ {esc(age_label(r["ts"], now))} • 🛡️ محمية بدرع العدالة</div>{tags}{tr_bar_html(r)}',
                "rose" if late else tone)


def render_review(db: dict, now: float) -> None:
    sla_s = db["contract"]["sla_h"] * 3600
    render_flash()
    sci_btn("pareto", "rv")
    for a in predictive_alerts(db):
        lbl, hint = sample_label(a["n"])
        H(card(f'<div class="c-title" style="font-size:.92rem">🔮 {esc(a["title"])}</div><div>{esc(a["action"])}</div>'
               f'<div style="color:#6ee7b7;font-weight:700">{esc(a["math"])}</div><div class="c-note">📏 حجم العينة n={a["n"]}: {esc(lbl)} — {esc(hint)}</div>', "amber", "border-width:2px"))
    pend = [x for x in db["claims"] if x["status"] == "pending"]
    if pend:
        H('<div class="c-title">📨 ادعاءات تسليم السخان (الساكن يؤكد — وأنت تتحقق)</div>')
        for x in pend:
            H(card(f'<b>{esc(format_room(x["room"]))}</b> — ادّعى تسليم السخان في السبت <span class="c-sub">منذ {esc(age_label(x["ts"], now))}</span>', "pink"))
            c = row(2, f"cl_{x['id']}")
            with c[0]:
                st.button("✅ تحققت: موجود بالسبت", key=f"cl_ok_{x['id']}", on_click=cb_claim, args=(x["id"], True), **BTN_W)
            with c[1]:
                st.button("❌ غير صحيح", key=f"cl_no_{x['id']}", on_click=cb_claim, args=(x["id"], False), **BTN_W)
    verify = sorted([r for r in db["repairs"] if r["status"] == "verify"], key=lambda r: r["room"])
    if verify:
        H('<div class="c-title">👍 بانتظار تأكيد الساكن (الإغلاق بيده — حلقة الجودة)</div>')
        for r in verify:
            H(repair_card(r, now, sla_s, "sky"))
            if now - (r.get("verify_at") or r["ts"]) >= 24 * 3600:
                with st.expander(f"🔒 إغلاق إداري — {r['room']} (لم يردّ الساكن منذ 24 ساعة)"):
                    st.text_input("سبب الإغلاق الإداري", key=f"acr_{r['id']}", placeholder="مثال: تحققت ميدانياً والعطل منتهٍ", max_chars=120)
                    st.button("🔒 أغلق إدارياً (يُسجَّل «إغلاق إداري» لا «تأكيد ساكن»)", key=f"ac_{r['id']}", on_click=cb_admin_close, args=(r["id"],), **BTN_W)
    opens = sorted([r for r in db["repairs"] if r["status"] == "open"], key=lambda r: (not r.get("urgent"), r["room"]))
    pests = sorted([f for f in db["followups"] if f["state"] in ("pest_wait", "pest_late")], key=lambda f: f["room"])
    if opens or pests:
        H('<div class="c-title">👷 عند المشغّل (مرتبة مكانياً حسب الدور + مهلة العقد)</div>')
    last_fc = ""
    for r in opens:
        if r["room"][0] != last_fc:
            last_fc = r["room"][0]
            H(f'<div class="c-badge" style="border-color:#38bdf8aa;color:#7dd3fc">📍 {esc(FLOORS[last_fc]["name"])}</div>')
        H(repair_card(r, now, sla_s))
        c = row(3, f"op_{r['id']}")
        with c[0]:
            st.button("📤 وجّه للفني", key=f"rv_as_{r['id']}", on_click=cb_review, args=("assign", r["id"]), disabled=bool(r.get("assigned_at")), **BTN_W)
        with c[1]:
            st.button("🔧 بدأ", key=f"rv_st_{r['id']}", on_click=cb_review, args=("start", r["id"]), disabled=bool(r.get("started_at")), **BTN_W)
        with c[2]:
            st.button("✅ تصلّح", key=f"rv_fx_{r['id']}", on_click=cb_review, args=("fix", r["id"]), type="primary", **BTN_W)
        st.button("❌ ما تصلّح بعد (تذكير)", key=f"rv_bp_{r['id']}", on_click=cb_review, args=("bump", r["id"]), **BTN_W)
    for f in pests:
        late = now - f["ts"] >= sla_s
        H(card(f'<div class="c-title" style="font-size:.95rem">🪲 {esc(format_room(f["room"]))} — دواء حشرات ({hours_since(f["ts"], now)}س) • 🛡️ محمية</div>', "rose" if late else "purple"))
        c = row(2, f"ps_{f['id']}")
        with c[0]:
            st.button("✅ وصل", key=f"ps_ok_{f['id']}", on_click=cb_review, args=("pest_ok", f["id"]), **BTN_W)
        with c[1]:
            st.button("❌ ما وصل", key=f"ps_no_{f['id']}", on_click=cb_review, args=("pest_late", f["id"]), **BTN_W)
    checks = sorted([f for f in db["followups"] if f["state"] == "check"], key=lambda f: f["room"])
    if checks:
        H('<div class="c-title">🔍 مراجعة المخالفات (مرتبة مكانياً لتوفير حركة المصعد 🗺️)</div>')
    last_fc = ""
    for f in checks:
        if f["room"][0] != last_fc:
            last_fc = f["room"][0]
            H(f'<div class="c-badge" style="border-color:#38bdf8aa;color:#7dd3fc">📍 {esc(FLOORS[last_fc]["name"])}</div>')
        rep = f["not_done"] or f["count"] >= 2
        H(card(f'<div class="c-title" style="font-size:.95rem">{esc(format_room(f["room"]))} — {esc(f["detail"])}'
               + (f' • ❗ مرّة {f["count"]}' if f["count"] > 1 else "") + f' <span class="c-sub">(مرّ {days_since(f["ts"], now)} أيام)</span></div>',
               "rose" if rep else "slate"))
        if rep:
            st.selectbox("🐟 السبب الجذري (إيشيكاوا)", ROOT_CAUSES, index=ROOT_CAUSES.index(f["root_cause"] or "غير محدد"),
                         key=f"rc_{f['id']}", on_change=cb_rootcause, args=(f["id"],))
        c = row(2, f"ck_{f['id']}")
        with c[0]:
            st.button("✅ تم (ضبطت)", key=f"ck_ok_{f['id']}", on_click=cb_review, args=("resolve", f["id"]), **BTN_W)
        with c[1]:
            st.button("❌ ما تم", key=f"ck_no_{f['id']}", on_click=cb_review, args=("repeat", f["id"]), **BTN_W)
    if not (pend or verify or opens or pests or checks):
        H('<div class="c-flash f-ok">🏆 لا توجد مهام معلّقة للمراجعة!</div>')
    cnt = cause_counts(db)
    H(f'<div class="c-svg">{svg_fishbone(cnt, sum(1 for f in db["followups"] if f["not_done"] or f["count"] >= 2))}</div>')
    c = row(3, "sci_rv")
    with c[0]:
        sci_btn("ishikawa", "rv")
    with c[1]:
        sci_btn("transparency", "rv")
    with c[2]:
        sci_btn("shield", "rv")


def cause_counts(db: dict) -> dict:
    out: dict = {}
    for f in db["followups"]:
        if f.get("root_cause"):
            out[f["root_cause"]] = out.get(f["root_cause"], 0) + 1
    return out


def render_preventive(db: dict, now: float) -> None:
    alerts = predictive_alerts(db)
    H(card('<div class="c-title">🔮 البؤر الوقائية (باريتو 80/20) ورسائل المهندس</div><div class="c-note">عطلان أو أكثر من نفس النوع في نفس الدور = مسح وقائي للدور بزيارة واحدة. الأرقام المالية تقديرية.</div>', "amber"))
    if not alerts:
        H('<div class="c-flash f-ok">لا توجد بؤر حالياً ✅ (أضف بلاغين من نفس النوع في نفس الدور لتفعيلها)</div>')
    for i, a in enumerate(alerts):
        lbl, hint = sample_label(a["n"])
        H(card(f'<div class="c-title" style="font-size:.92rem">{esc(a["title"])}</div><div>{esc(a["action"])}</div>'
               f'<div style="color:#6ee7b7;font-weight:700">{esc(a["math"])}</div><div class="c-note">📏 n={a["n"]}: {esc(lbl)} — {esc(hint)}</div>', "amber"))
        st.text_area("رسالة المهندس", value=a["script"], height=120, key=f"ta_pa_{i}_{abs(hash(a['script'])) % 10**8}", label_visibility="collapsed")
        st.link_button(f"📲 أرسل لـ{PARETO[a['item']][2]} عبر واتساب", wa_link(a["script"]), **_stretch(st.link_button))
    rows = asset_rows(db, now)
    H(card('<div class="c-title">🏷️ سجل الأصول والضمان (رقم الأصل = ملصق NFC بجانب الجهاز)</div>'
           f'<div class="c-note">القاعدة: عطل خلال {db["contract"]["warranty_days"]:g} يوماً من الإصلاح = مطالبة ضمان على المقاول • 3 أعطال خلال 60 يوماً = استبدال بدل الإصلاح (قاعدة عملية مبسّطة).</div>', "sky"))
    shown = [r for r in rows if r["f60"] >= 2 or r["wleft"] > 0]
    if shown:
        H(table_html(["الأصل", "أعطال 60 يوماً", "آخر إصلاح", "الضمان", "التوصية"],
                     [[r["aid"], r["f60"], (f"قبل {days_since(r['last_fix'], now)} يوم" if r["last_fix"] else "—"),
                       (f"✅ باقي {r['wleft']} يوم" if r["wleft"] > 0 else "منتهٍ"), r["advice"]] for r in shown]))
    else:
        H('<div class="c-note">لا أصول متكررة الأعطال ولا ضمانات سارية حالياً.</div>')
    H(f'<div class="c-note">إجمالي الأصول المسجّلة: {len(rows)}</div>')
    c = row(2, "sci_pv")
    with c[0]:
        sci_btn("pareto", "pv")
    with c[1]:
        sci_btn("assets", "pv")


def cb_contract_save() -> None:
    ss = st.session_state
    new = {"type": ss.get("ct_type", "fixed"), "sla_h": ss.get("ct_sla"), "monthly": ss.get("ct_monthly"), "penalty_per_day": ss.get("ct_pen"),
           "cap_pct": ss.get("ct_cap"), "tm_rate": ss.get("ct_tmr"), "tm_hours": ss.get("ct_tmh"), "warranty_days": ss.get("ct_war"),
           "manager": ss.get("ct_mgr"), "contractor": ss.get("ct_con")}
    after(act("contract_edit", set_contract, new), jump=False)


def render_contract(db: dict, now: float, can_edit: bool) -> None:
    C = db["contract"]
    render_flash()
    if can_edit:
        with st.expander("⚙️ بنود العقد (للمالك فقط)", expanded=False):
            with st.form("contract_form"):
                st.radio("نوع العقد", ["fixed", "tm"], index=0 if C["type"] == "fixed" else 1, horizontal=True, key="ct_type",
                         format_func=lambda v: "📄 سعر ثابت (حسم عن التأخير)" if v == "fixed" else "⏱️ قطع وزمن (ساعات + مواد)")
                c = st.columns(2)
                with c[0]:
                    st.number_input("المهلة (ساعة)", 1.0, 720.0, float(C["sla_h"]), key="ct_sla")
                    st.number_input("قيمة المستخلص الشهري (ريال)", 0.0, 1e9, float(C["monthly"]), key="ct_monthly")
                    st.number_input("حسم/يوم تأخير (ريال)", 0.0, 1e7, float(C["penalty_per_day"]), key="ct_pen")
                    st.number_input("سقف الحسم %", 0.0, 100.0, float(C["cap_pct"]), key="ct_cap")
                with c[1]:
                    st.number_input("أجر الساعة (قطع وزمن)", 0.0, 1e6, float(C["tm_rate"]), key="ct_tmr")
                    st.number_input("ساعات/إصلاح", 0.0, 1000.0, float(C["tm_hours"]), key="ct_tmh")
                    st.number_input("ضمان الإصلاح (يوم)", 0.0, 3650.0, float(C["warranty_days"]), key="ct_war")
                    st.text_input("يُرفع إلى", value=C["manager"], key="ct_mgr", max_chars=60)
                st.text_input("المقاول", value=C["contractor"], key="ct_con", max_chars=60)
                st.form_submit_button("💾 حفظ بنود العقد", on_click=cb_contract_save, type="primary", **_stretch(st.form_submit_button))
    x = contract_calc(db, now)
    rec = service_recovery(db, now)
    fixed = C["type"] == "fixed"
    H('<div class="c-grid c-g4">'
      + stat("بلاغات متجاوزة هذا الشهر", len(x["rows"]), "rose")
      + stat("الحسم المستحق" if fixed else "ساعات غير مستحقة", sar(x["due"] if fixed else x["tm_saved"]), "amber", "بلغ السقف" if x["capped"] else "")
      + stat("إصلاحات ضمن الضمان", len(x["warranty"]), "green", "0 ريال على المقاول")
      + stat("مؤشر استعادة الخدمة", "—" if rec["rate"] is None else f"{rec['rate']}%", "sky", f"{rec['recovered']}/{rec['failed']} متعثرة") + "</div>")
    if x["rows"]:
        H(table_html(["البلاغ", "الأصل", "التأخير", "الحسم"],
                     [[format_room(o["r"]["room"]) + (" (مفتوح)" if o["open"] else ""), o["r"]["asset"], f"{o['days']} يوم",
                       sar(o["days"] * C["penalty_per_day"]) if fixed else "—"] for o in x["rows"]]))
    text = report_executive(db, now)
    st.text_area(f"📄 التقرير التنفيذي المرفوع لـ {C['manager']}", value=text, height=340, key=f"ta_exec_{abs(hash(text)) % 10**8}")
    c = row(2, "exec")
    with c[0]:
        st.download_button("⬇️ تنزيل التقرير (TXT)", data=text.encode("utf-8-sig"), file_name=f"report-{datetime.fromtimestamp(now, TZ):%Y%m}.txt", mime="text/plain", **_stretch(st.download_button))
    with c[1]:
        st.link_button("📲 واتساب", wa_link(text), **_stretch(st.link_button))
    H('<div class="c-note">⚖️ الحسم يُطبَّق فقط إذا نص عليه العقد؛ والبلاغ المشمول بالضمان لا يُحسم ولا يُدفع. في العقود الحكومية تحكم نسب الغرامات النص الرسمي والعقد الموقّع.</div>')
    c = row(2, "sci_ct")
    with c[0]:
        sci_btn("contract", "ct")
    with c[1]:
        sci_btn("recovery", "ct")


def render_messages(db: dict, now: float) -> None:
    H(card('<div class="c-title">📲 مولّد الرسائل (المسار اللغوي — نصوص من بياناتك الحية، بلا أي تغيير للبيانات)</div>', "green"))
    items = [("👷 رسالة الفني والعامل (عربي + أوردو، ✅ نعم | ❌ لا)", "op", msg_operator(db, now)),
             ("📋 تقرير الإدارة المضغوط (يضغط الغرف النظيفة المتتالية)", "mg", msg_management(db, now))]
    for title, k, text in items:
        H(f'<div class="c-title" style="font-size:.9rem">{esc(title)}</div>')
        st.text_area(title, value=text, height=190, key=f"ta_{k}_{abs(hash(text)) % 10**8}", label_visibility="collapsed")
        st.link_button("📲 فتح واتساب بالرسالة", wa_link(text), **_stretch(st.link_button))
    t, meta = msg_streak(db, now)
    H('<div class="c-title" style="font-size:.9rem">🔥 رسالة شكر للقروب (5 إشادات : 1 تنبيه)</div>')
    st.text_area("streak", value=t, height=190, key=f"ta_st_{abs(hash(t)) % 10**8}", label_visibility="collapsed")
    H(f'<div class="c-note">إشادات حقيقية: {meta["praises"]} • تنبيهات: {meta["reminders"]}</div>')
    st.link_button("📲 فتح واتساب بالرسالة", wa_link(t), **_stretch(st.link_button))
    c = row(2, "sci_msg")
    with c[0]:
        sci_btn("streak", "msg")
    with c[1]:
        sci_btn("dictation", "msg")


def floor_rows(db: dict, now: float) -> list:
    latest: dict = {}
    for f in db["followups"]:
        latest[f["room"]] = f
    rows = []
    for fc, F in FLOORS.items():
        fl = [f for r, f in latest.items() if r[0] == fc]
        rows.append([F["name"], f"{len(fl)}/{F['count']}", sum(1 for f in fl if f["state"] in RESOLVED), sum(1 for f in fl if f["state"] == "check"),
                     sum(1 for r in db["repairs"] if r["room"][0] == fc and r["status"] in ("open", "verify")), f"{streak_days(db, fc, now)} يوم"])
    return rows


def render_dashboard(db: dict, now: float, store: Store) -> None:
    k, rec, x = compute_kpis(db, now), service_recovery(db, now), contract_calc(db, now)
    fixed = [r for r in db["repairs"] if r["status"] == "fixed" and r.get("verify_at")]
    avg_h = sum((r["verify_at"] - r["ts"]) / 3600 for r in fixed) / len(fixed) if fixed else None
    H('<div class="c-title">📊 لوحة المؤشرات التنفيذية</div>')
    H('<div class="c-grid c-g4">'
      + stat("التغطية", f"{k['cov']}%", "sky", f"{k['checked']}/{TOTAL_ROOMS} غرفة")
      + stat("الالتزام", f"{k['comp']}%", "green")
      + stat(f"متأخرات +{db['contract']['sla_h']:g}س", k["sla"], "rose")
      + stat("بلاغات مفتوحة", sum(1 for r in db["repairs"] if r["status"] == "open"), "amber", f"بانتظار الساكن: {sum(1 for r in db['repairs'] if r['status'] == 'verify')}") + "</div>")
    H('<div class="c-grid c-g4">'
      + stat("متوسط زمن الإصلاح", "—" if avg_h is None else f"{avg_h:.1f} س", "teal")
      + stat("استعادة الخدمة", "—" if rec["rate"] is None else f"{rec['rate']}%", "sky", f"{rec['recovered']}/{rec['failed']}")
      + stat("الحسم المستحق" if db["contract"]["type"] == "fixed" else "ساعات غير مستحقة", sar(x["due"] if db["contract"]["type"] == "fixed" else x["tm_saved"]), "amber")
      + stat("⚡ XP", k["xp"], "purple", k["lvl"]) + "</div>")
    H(card('<div class="c-sub">حسب الدور</div>' + table_html(["الدور", "فُحصت", "ملتزمة", "مخالفات", "بلاغات", "سلسلة الالتزام"], floor_rows(db, now)), "slate"))
    H(streak_html(db, now))
    st.download_button("⬇️ تصدير البلاغات (CSV)", data=repairs_csv(db).encode("utf-8"), file_name="repairs.csv", mime="text/csv", **_stretch(st.download_button))
    if can(current_role(), "audit"):
        ok, bad = store.verify()
        H(f'<div class="c-flash {"f-ok" if ok else "f-err"}">🧾 سجل التدقيق: {store.audit_count()} حركة — '
          + ("السلسلة سليمة ✅ (لا تعديل ولا حذف)" if ok else f"⚠️ خلل في الحركة رقم {bad + 1}") + "</div>")
        tail = store.audit_entries()[-30:][::-1]
        H(card('<div class="c-sub">آخر 30 حركة (للقراءة فقط)</div>' + table_html(["الوقت", "الفاعل", "الحركة", "الهدف", "ملاحظة"],
                                                                               [[fmt_dt(e["t"]), e["actor"], e["action"], e["target"], e["note"]] for e in tail]), "green"))


def render_quality(db: dict, now: float, store: Store) -> None:
    role = current_role()
    tabs: list = []
    if can(role, "review"):
        tabs.append(("🔍 المراجعة", lambda: render_review(db, now)))
    if can(role, "review") or can(role, "kpi"):
        tabs.append(("🔮 الوقائي والأصول", lambda: render_preventive(db, now)))
    if can(role, "reports"):
        tabs.append(("💼 العقد والتقارير", lambda: render_contract(db, now, can(role, "contract_edit"))))
    if can(role, "msgs"):
        tabs.append(("📲 الرسائل", lambda: render_messages(db, now)))
    if can(role, "kpi"):
        tabs.append(("📊 لوحة المؤشرات", lambda: render_dashboard(db, now, store)))
    if not tabs:
        return
    for tab, (_lbl, fn) in zip(st.tabs([t[0] for t in tabs]), tabs):
        with tab:
            fn()


# =============================================================================
# 17) 🧪 مختبر المحاكاة السلوكية والموسوعة التفاعلية
# =============================================================================
def legend_html(items: list) -> str:
    return '<div style="display:flex;gap:10px;flex-wrap:wrap;margin:4px 0">' + "".join(
        f'<span class="c-badge" style="border-color:{c}aa;color:{c}">● {esc(t)}</span>' for t, c in items) + "</div>"


def lab_ab(db: dict, now: float) -> None:
    H(card('<div class="c-title">⚖️ التفتيش العقابي مقابل التحفيز السلوكي (A/B)</div>'
           '<div class="c-note">نموذج توضيحي: الأرقام <b>افتراضات قابلة للتعديل</b> لا قياسات لمبناك. الدليل الحقيقي = تجربة على دورين لـ 4 أسابيع.</div>', "amber"))
    c = st.columns(2)
    with c[0]:
        p0 = st.slider("معدل المخالفة الأساسي أسبوعياً %", 5, 40, 20, key="ab_p0")
        d_pun = st.slider("ردع العقوبة (خفض نسبي للمخالفات) %", 0, 40, 10, key="ab_dp")
        c_pun = st.slider("شكاوى لكل مخالفة (عقابي) %", 0, 80, 25, key="ab_cp")
        f_open = st.slider("نسبة المخالفات على غرف فيها عطل مفتوح %", 0, 50, 15, key="ab_fo")
    with c[1]:
        e_b = st.slider("أثر سبت المُسلّم (خفض نسبي) %", 0, 30, 8, key="ab_eb")
        e_s = st.slider("أثر شارات الأدوار/سلسلة الالتزام %", 0, 30, 10, key="ab_es")
        e_f = st.slider("أثر قاعدة 5:1 الإيجابية %", 0, 30, 5, key="ab_ef")
        c_beh = st.slider("شكاوى لكل مخالفة (سلوكي) %", 0, 80, 8, key="ab_cb")
    r = sim_ab(p0 / 100, d_pun / 100, c_pun / 100, e_b / 100, e_s / 100, e_f / 100, f_open / 100, c_beh / 100)
    H('<div class="c-grid c-g4">'
      + stat("امتثال أسبوعي (عقابي)", f"{sum(r['pun']) / len(r['pun']):.1f}%", "rose")
      + stat("امتثال أسبوعي (سلوكي)", f"{sum(r['beh']) / len(r['beh']):.1f}%", "green")
      + stat("شكاوى (12 أسبوعاً)", f"{r['pun_cmp']:.0f} ← {r['beh_cmp']:.0f}", "sky", "عقابي ← سلوكي")
      + stat("مخالفات ظالمة مُنعت بالدرع", f"{r['prevented']:.0f}", "purple") + "</div>")
    H('<div class="c-svg">' + svg_lines({"pun": r["pun"], "beh": r["beh"]}, {"pun": "#fb7185", "beh": "#34d399"}, ymin=60, ymax=100,
                                        xlabels=list(range(1, r["weeks"] + 1)), label="الامتثال الأسبوعي") + "</div>")
    H(legend_html([("عقابي (تفتيش + مخالفة)", "#fb7185"), ("سلوكي (سبت + درع + شارات + 5:1)", "#34d399")]))
    H('<div class="c-note">القراءة الصحيحة: الفرق نتيجة افتراضاتك. غيّر الأثر إلى 0 وسترى الذراعين يتساويان — فالأرقام لا «تثبت» شيئاً بل تُظهر ما يلزم أن يصح ليكون النهج السلوكي أفضل.</div>')
    sci_btn("ab", "lab")


def lab_framing(db: dict, now: float) -> None:
    H(card('<div class="c-title">🖼️ التأطير والنفور من الخسارة (دالة القيمة)</div>'
           '<div class="c-note">v(x)=x^α للمكسب و v(x)=−λ(−x)^β للخسارة. المعاملات الافتراضية λ=2.25 وα=β=0.88 (Tversky &amp; Kahneman, 1992) وهي تقديرات متوسطة لا ثوابت كونية.</div>', "pink"))
    c = st.columns(3)
    with c[0]:
        x = st.slider("المقدار المعرّض (أيام سلسلة/ريال)", 1, 60, 14, key="fr_x")
    with c[1]:
        lam = st.slider("معامل النفور λ", 1.0, 3.5, 2.25, 0.05, key="fr_l")
    with c[2]:
        al = st.slider("انحناء α=β", 0.5, 1.0, 0.88, 0.01, key="fr_a")
    vg, vl = pt_value(x, al, al, lam), pt_value(-x, al, al, lam)
    thr = accept_threshold(x, al, al, lam)
    H('<div class="c-grid c-g4">' + stat("قيمة مكسب +x", f"+{vg:.1f}", "green") + stat("قيمة خسارة −x", f"{vl:.1f}", "rose")
      + stat("نسبة الأثر", f"{abs(vl) / vg:.2f}×", "amber", "تساوي λ عند α=β") + stat("أقل مكسب لقبول رهان 50/50", f"{thr:.1f}", "sky", f"لخسارة {x}") + "</div>")
    H('<div class="c-svg">' + svg_value_curve(float(x), al, al, lam) + "</div>")
    top = max(((streak_days(db, fc, now), FLOORS[fc]["name"]) for fc in FLOORS))
    gain = f"🎁 {top[1]} وصل {top[0]} يوم بلا مخالفة — حافظوا عليه لتصلوا للشارة التالية."
    loss = f"⏳ لا تخسروا سلسلة {top[1]} ({top[0]} يوم): مخالفة سخان أو نظافة واحدة تعيد العدّاد للصفر."
    H(card(f'<div class="c-sub">صياغة المكسب</div><b>{esc(gain)}</b><div class="c-sub" style="margin-top:6px">صياغة الخسارة</div><b>{esc(loss)}</b>', "slate"))
    H('<div class="c-note">✅ الصياغتان صادقتان: الأرقام من سلسلتك الفعلية والمخالفة تصفّر العدّاد فعلاً. ❌ لا تستعمل ندرة أو مهلة وهمية. وتذكّر: حجم النفور من الخسارة محل نقاش حديث (Gal &amp; Rucker, 2018) — اختبر الصياغتين على دورين.</div>')
    sci_btn("framing", "lab")


def cb_js_next(step: int) -> None:
    ss = st.session_state
    ss["js_single"][JS_ROOMS[step]["id"]] = ss.get(f"js_s_{step}", 5)
    ss["js_step"] = step + 1


def cb_js_done() -> None:
    ss = st.session_state
    for i, R in enumerate(JS_ROOMS):
        ss["js_joint"][R["id"]] = ss.get(f"js_j_{i}", 5)
    ss["js_step"] = 4


def cb_js_reset() -> None:
    ss = st.session_state
    ss.update(js_step=0, js_single={}, js_joint={})
    for k in [k for k in ss if str(k).startswith("js_s_") or str(k).startswith("js_j_")]:
        del ss[k]


def lab_joint(db: dict, now: float) -> None:
    ss = st.session_state
    H(card('<div class="c-title">🔎 التقييم المنفرد مقابل المشترك (Hsee)</div>'
           '<div class="c-note">قيّم كل غرفة وحدها بانطباعك العام (1–10)، ثم قيّمها معاً، ثم قارن بالمعيار المرجعي الموحد (السلامة 65% + الترتيب 35%).</div>', "teal"))
    step = ss["js_step"]
    if step < 3:
        R = JS_ROOMS[step]
        H(card(f'<div class="c-title">الغرفة {esc(R["id"])} — تقييم منفرد ({step + 1}/3)</div>'
               f'<div>الترتيب الظاهر: <b>{R["tidy"]}/10</b> • ملاحظات سلامة مسجّلة: <b>{R["defects"]}</b></div>', "slate"))
        st.slider("انطباعك العام (1–10)", 1, 10, 5, key=f"js_s_{step}")
        st.button("التالي ←", key=f"js_next_{step}", on_click=cb_js_next, args=(step,), type="primary", **BTN_W)
    elif step == 3:
        cards = "".join(f'<div class="c-mini"><b>الغرفة {esc(R["id"])}</b><big>{R["tidy"]}/10</big><small>ترتيب • ملاحظات سلامة: {R["defects"]}</small>'
                        f'<small>{esc(R["desc"])}</small></div>' for R in JS_ROOMS)
        H('<div class="c-title">تقييم مشترك: الآن ترى الغرف جنباً إلى جنب</div><div class="c-grid c-g3">' + cards + "</div>")
        for i, R in enumerate(JS_ROOMS):
            st.slider(f"تقييمك المشترك للغرفة {R['id']}", 1, 10, ss["js_single"].get(R["id"], 5), key=f"js_j_{i}")
        st.button("اعرض النتيجة", key="js_done", on_click=cb_js_done, type="primary", **BTN_W)
    else:
        rep = js_report(ss["js_single"], ss["js_joint"])
        rows = [[R["id"], ss["js_single"].get(R["id"]), ss["js_joint"].get(R["id"]), rep["rubric"][R["id"]]] for R in JS_ROOMS]
        H(table_html(["الغرفة", "منفرد", "مشترك", "المعيار المرجعي"], rows))
        H('<div class="c-grid c-g3">' + stat("خطأ التقييم المنفرد", rep["single_err"], "rose") + stat("خطأ التقييم المشترك", rep["joint_err"], "green")
          + stat("ترتيب المعيار", " > ".join(rep["rank_rubric"]), "sky") + "</div>")
        H(f'<div class="c-flash {"f-warn" if rep["rank_single"] != rep["rank_rubric"] else "f-ok"}">'
          + ("انطباعك المنفرد رتّب الغرف بخلاف المعيار: الصفة الظاهرة (الترتيب) غلبت صفة السلامة صعبة التقييم وحدها." if rep["rank_single"] != rep["rank_rubric"]
             else "انطباعك المنفرد طابق المعيار — ممتاز. استعمل المعيار الموحد مع بقية المشرفين لتتسق الأحكام.") + "</div>")
        st.button("🔄 أعد التجربة", key="js_reset", on_click=cb_js_reset, **BTN_W)
    sci_btn("joint", "lab")


def lab_regression(db: dict, now: float) -> None:
    H(card('<div class="c-title">📉 الانحدار نحو المتوسط: لماذا لا نحكم من أسبوع واحد؟</div>'
           '<div class="c-note">200 متعاقد بمهارة ثابتة وضجيج أسبوعي عشوائي. لا أحد «يُعاقَب» هنا، ومع ذلك يتحسن الأسوأ ويتراجع الأفضل.</div>', "orange"))
    c = st.columns(2)
    with c[0]:
        seed = st.number_input("البذرة العشوائية", 1, 9999, 11, key="rg_seed")
    with c[1]:
        noise = st.slider("ضجيج القياس الأسبوعي", 2, 20, 10, key="rg_noise")
    r = sim_regression(int(seed), 200, 10, 6.0, float(noise))
    H('<div class="c-grid c-g4">'
      + stat("أسوأ 10% — الأسبوع 1", f"{r['worst1']:.1f}", "rose") + stat("نفسهم — الأسبوع 2", f"{r['worst2']:.1f}", "green", f"+{r['worst2'] - r['worst1']:.1f} بلا تدخل")
      + stat("أفضل 10% — الأسبوع 1", f"{r['best1']:.1f}", "green") + stat("نفسهم — الأسبوع 2", f"{r['best2']:.1f}", "rose", f"{r['best2'] - r['best1']:.1f} بلا تدخل") + "</div>")
    j = r["worst_idx"]
    vals = r["obs"][j]
    cum = [sum(vals[:i + 1]) / (i + 1) for i in range(len(vals))]
    H('<div class="c-svg">' + svg_lines({"w": [round(v, 1) for v in vals], "c": [round(v, 1) for v in cum], "s": [round(r["skill"][j], 1)] * len(vals)},
                                        {"w": "#fb7185", "c": "#38bdf8", "s": "#facc15"}, ymin=40, ymax=110, xlabels=list(range(1, len(vals) + 1)),
                                        vmarks=[(0, "#fb7185")], label="متعاقد نموذجي") + "</div>")
    H(legend_html([("القياس الأسبوعي", "#fb7185"), ("المتوسط التراكمي", "#38bdf8"), ("المهارة الحقيقية (غير معروفة للمشرف)", "#facc15")]))
    H(f'<div class="c-note">هذا المتعاقد سجّل {vals[0]:.0f} في أسبوعه الأول (من الأسوأ) ثم {vals[1]:.0f} بلا أي تدخل. لو «حسمت» بعد الأسبوع الأول لظننت أن العقوبة نجحت. '
      f'القاعدة: لا حكم على المتعاقد بأقل من 5 أسابيع — استعمل المتوسط التراكمي (الخط الأزرق يقترب من المهارة الحقيقية).</div>')
    sci_btn("regression", "lab")


def lab_blueprint(db: dict, now: float) -> None:
    H(card('<div class="c-title">🗺️ مخطط الخدمة: رحلة بلاغ العطل من الملصق إلى الإغلاق</div><div class="c-note">الرحلة من اليمين لليسار. اختر خطاً لتشرح دوره.</div>', "sky"))
    sel = st.radio("الخط", list(BP_LINES), index=1, horizontal=True, format_func=lambda k: BP_LINES[k][0], key="bp_sel", label_visibility="collapsed")
    H('<div class="c-svg" style="overflow-x:auto"><div style="min-width:640px">' + svg_blueprint(sel) + "</div></div>")
    info = {"visibility": ("كل ما فوق الخط يراه الساكن، وكل ما تحته كواليس. خطأ التصميم الشائع: إخفاء كل المراحل تحت الخط فيظن الساكن أن لا أحد يعمل فيكرر البلاغ.",
                           f"{sum(1 for r in db['repairs'] if r['status'] in ('open', 'verify'))} بلاغ مفتوح تظهر مراحله للساكن الآن"),
            "interaction": ("الحد بين أفعال الساكن وما تقدّمه الواجهة. كل عبور له احتكاك محتمل؛ لذلك 3 أزرار فقط بلا تسجيل دخول.",
                            f"{sum(1 for r in db['repairs'] if r.get('by_resident'))} بلاغ جاء من السكان مباشرة"),
            "internal": ("الحد بين الكواليس البشرية والنظام. هنا تعيش القواعد الحتمية: المهلة والضمان والحسميات.",
                         f"{len(contract_calc(db, now)['rows'])} بلاغ متجاوز للمهلة هذا الشهر")}[sel]
    H(card(f'<b>{esc(BP_LINES[sel][0])}</b><div>{esc(info[0])}</div><div style="color:#6ee7b7;font-weight:800">📍 الآن: {esc(info[1])}</div>', "amber"))
    sci_btn("blueprint", "lab")


def cb_run_tests() -> None:
    st.session_state["test_res"] = run_self_tests(get_store())
    get_store().transact(lambda d: audit(d, "SELF_TEST", "المنظومة", f"{st.session_state['test_res']['pass']}/{st.session_state['test_res']['total']} اختبار ناجح", current_who(), time.time()))


def lab_tests(db: dict, now: float) -> None:
    H(card('<div class="c-title">🧪 15 اختباراً آلياً حتمياً</div><div class="c-note">تعمل كلها على <b>نسخ مؤقتة</b> في مجلد مؤقت ولا تلمس بياناتك الحقيقية إطلاقاً — وتتحقق البصمة قبل/بعد لإثبات ذلك.</div>', "green"))
    st.button("▶️ شغّل كل الاختبارات", key="run_tests", on_click=cb_run_tests, type="primary", **BTN_W)
    res = st.session_state.get("test_res")
    if res:
        tone = "f-ok" if res["pass"] == res["total"] else "f-err"
        H(f'<div class="c-flash {tone}">{"✅" if res["pass"] == res["total"] else "⚠️"} {res["pass"]}/{res["total"]} ناجح • بياناتك الحقيقية '
          + (f'لم تُمسّ ✅ (SHA-256: {esc(res["digest"])}…)' if res["untouched"] else "تغيّرت أثناء التشغيل ⚠️ (جلسة أخرى كانت تعمل)") + "</div>")
        for r in res["results"]:
            H(card(f'<b>{"✅" if r["ok"] else "❌"} {esc(r["name"])}</b> <span class="c-sub">{r["ms"]:.0f}ms</span>'
                   f'<div class="c-sub">{esc(r["desc"])}</div>' + ("" if r["ok"] else f'<div style="color:#fda4af">{esc(r["detail"])}</div>'), "green" if r["ok"] else "rose"))


def render_lab(db: dict, now: float) -> None:
    fns = [("⚖️ عقاب أم تحفيز", lab_ab), ("🖼️ التأطير", lab_framing), ("🔎 المنفرد/المشترك", lab_joint),
           ("📉 الانحدار للمتوسط", lab_regression), ("🗺️ مخطط الخدمة", lab_blueprint), ("🧪 الاختبارات (15)", lab_tests)]
    for tab, (_t, fn) in zip(st.tabs([t for t, _ in fns]), fns):
        with tab:
            fn(db, now)


# =============================================================================
# 18) ⚙️ الإدارة: نسخ احتياطي واستيراد • سجل التدقيق • ملصقات NFC • الأمان والأدوار
# =============================================================================
def export_payload(store: Store) -> dict:
    snap = store.snapshot()
    ok, _bad = store.verify()
    return {"app": "sakan-u3", "v": BACKUP_VERSION, "exported_at": datetime.now(TZ).isoformat(timespec="seconds"),
            "data": snap, "audit": store.audit_entries(), "audit_ok": ok}


def cb_import() -> None:
    ss = st.session_state
    core = ss.get("_import_core")
    if not core or not ss.get("import_ok"):
        flash("warn", "⚠️ أكّد الفهم أولاً ثم اضغط استيراد")
        return
    store = get_store()
    store.backup_file("pre-import")
    after(act("admin", replace_core, core, why="BACKUP_IMPORT"), jump=False)
    ss.pop("_import_core", None)
    ss["import_ok"] = False


def cb_reset() -> None:
    ss = st.session_state
    if not (ss.get("reset_ok") and ss.get("reset_word", "").strip() == "تصفير"):
        flash("warn", "⚠️ التأكيد الثنائي غير مكتمل")
        return
    get_store().backup_file("pre-reset")
    after(act("admin", reset_operational), jump=False)
    ss.update(reset_ok=False, reset_word="", undo=[])


def cb_demo() -> None:
    after(act("admin", seed_demo), jump=False)


def cb_preview(role: str) -> None:
    ss = st.session_state
    ss["preview"] = role
    ss["undo"] = []


def render_admin(db: dict, now: float, store: Store) -> None:
    render_flash()
    tabs = st.tabs(["💾 النسخ والبيانات", "🧾 سجل التدقيق", "🏷️ ملصقات NFC", "🔐 الأمان والأدوار"])
    ss = st.session_state
    with tabs[0]:
        ok, bad = store.verify()
        H(card('<div class="c-title">💾 حالة التخزين</div>'
               f'<div class="c-note">الملف: <b dir="ltr">{esc(store.path.name)}</b> • سجل التدقيق: <b dir="ltr">{esc(store.audit_path.name)}</b> (إضافة فقط) • الإصدار الحي #{store.version}<br>'
               f'متابعات: {len(db["followups"])} • بلاغات: {len(db["repairs"])} • أصول: {len(db["assets"])} • ادعاءات: {len(db["claims"])}'
               f'{" • ⚠️ بيانات تجريبية" if db.get("demo") else ""}</div>', "sky"))
        for n in store.notes:
            H(f'<div class="c-flash f-warn">{esc(n)}</div>')
        payload = json.dumps(export_payload(store), ensure_ascii=False, indent=1)
        st.download_button("⬇️ تنزيل نسخة احتياطية كاملة (JSON)", data=payload.encode("utf-8"), mime="application/json",
                           file_name=f"sakan-u3-backup-{datetime.now(TZ):%Y%m%d-%H%M}.json", type="primary", **_stretch(st.download_button))
        H('<div class="c-note">⚠️ ملفات Streamlit Cloud مؤقتة وقد تُمسح عند إعادة التشغيل: نزّل نسخة دورية. الاستيراد يقبل نسخ هذا الإصدار ونسخ المنظومة القديمة v13 (تصدير المتصفح).</div>')
        up = st.file_uploader("⬆️ استيراد نسخة (JSON)", type=["json"], key="import_file")
        ss.pop("_import_core", None)
        if up is not None:
            try:
                raw = up.getvalue()
                if len(raw) > 8 * 1024 * 1024:
                    raise ValueError("الملف أكبر من 8 ميغابايت")
                obj = json.loads(raw.decode("utf-8-sig"))
                if isinstance(obj, dict) and obj.get("app") == "sakan-u3":
                    core, how = validate_core(obj.get("data") or {}), "نسخة هذا الإصدار"
                elif isinstance(obj, dict) and obj.get("v") == 5 and isinstance(obj.get("data"), dict):
                    core, summ = convert_legacy_v5(obj)
                    how = f"نسخة المنظومة القديمة v13 (تخطّينا {summ['skipped']} سجلاً غير صالح)"
                else:
                    raise ValueError("صيغة غير معروفة")
                ss["_import_core"] = core
                H(f'<div class="c-flash f-ok">✅ ملف صالح ({how}): {len(core["followups"])} متابعة، {len(core["repairs"])} بلاغ، {len(core["assets"])} أصل.</div>')
                st.checkbox("أفهم أن بيانات التشغيل الحالية ستُستبدل (سجل التدقيق الدائم يبقى كما هو)", key="import_ok")
                st.button("⬆️ استيراد الآن", key="do_import", on_click=cb_import, type="primary", **BTN_W)
            except (ValueError, UnicodeDecodeError, KeyError, TypeError) as e:
                H(f'<div class="c-flash f-err">⛔ الملف مرفوض: {esc(e)}</div>')
        if not (db["followups"] or db["repairs"]):
            H('<div class="c-note">القاعدة فارغة. للتجربة السريعة:</div>')
            st.button("🧪 تحميل بيانات تجريبية", key="do_demo", on_click=cb_demo, **BTN_W)
        with st.expander("🗑️ تصفير بيانات التشغيل (تأكيد ثنائي مقصود)"):
            H('<div class="c-flash f-err">سيُمسح كل ما في الجولات والبلاغات والأصول (العقد وسجل التدقيق يبقيان). تُحفظ نسخة جانبية تلقائياً قبل التصفير.</div>')
            st.checkbox("أفهم أن هذا الإجراء لا يمكن التراجع عنه من الواجهة", key="reset_ok")
            st.text_input("اكتب كلمة: تصفير", key="reset_word", max_chars=10)
            st.button("🗑️ نفّذ التصفير", key="do_reset", on_click=cb_reset, disabled=not (ss.get("reset_ok") and ss.get("reset_word", "").strip() == "تصفير"), **BTN_W)
    with tabs[1]:
        okc, badc = store.verify()
        H(f'<div class="c-flash {"f-ok" if okc else "f-err"}">🧾 {store.audit_count()} حركة — ' + ("السلسلة سليمة ✅" if okc else f"⚠️ خلل عند الحركة {badc + 1}") + "</div>")
        flt = st.text_input("بحث (حركة / فاعل / هدف)", key="audit_q", max_chars=40)
        ents = store.audit_entries()[::-1]
        if flt.strip():
            q = flt.strip()
            ents = [e for e in ents if q in e["action"] or q in e["actor"] or q in e["target"] or q in e["note"]]
        H(table_html(["#", "الوقت", "الفاعل", "الحركة", "الهدف", "ملاحظة"], [[e["n"], fmt_dt(e["t"]), e["actor"], e["action"], e["target"], e["note"]] for e in ents[:120]]))
        H(f'<div class="c-note">يُعرض آخر {min(120, len(ents))} من {len(ents)}. لا يوجد في التطبيق أي زر لحذف أو تعديل هذا السجل.</div>')
        full = "\n".join(json.dumps(e, ensure_ascii=False) for e in store.audit_entries())
        st.download_button("⬇️ تنزيل السجل كاملاً (JSONL)", data=full.encode("utf-8"), file_name="sakan-audit.jsonl", mime="application/x-ndjson", **_stretch(st.download_button))
        sci_btn("undo", "adm")
    with tabs[2]:
        host = request_host()
        default = ("http://" if host.startswith(("localhost", "127.")) else "https://") + host if host else "https://YOUR-APP.streamlit.app"
        base = clean_text(st.text_input("رابط التطبيق", value=default, key="nfc_base_in", max_chars=120), 120).rstrip("/")
        secret = read_secret("RESIDENT_TAG_SECRET")
        base_ok = bool(re.fullmatch(r"https?://[A-Za-z0-9.\-]+(:[0-9]{1,5})?(/[A-Za-z0-9_\-./]*)?", base))
        H(f'<div class="c-flash {"f-ok" if secret else "f-warn"}">' + ("🔏 توقيع الملصقات مفعّل (RESIDENT_TAG_SECRET): الرابط لا يُخمَّن." if secret
           else "⚠️ توقيع الملصقات غير مفعّل: أي شخص يعرف رقم غرفة يستطيع تجربة رابطها. عرّف RESIDENT_TAG_SECRET في Secrets لتفعيله.") + "</div>")
        if not base_ok:
            H('<div class="c-flash f-err">رابط غير صالح (يجب أن يبدأ بـ http:// أو https://)</div>')
        else:
            links = [(rm, f"{base}/?room={rm}" + (f"&k={tag_key(secret, rm)}" if secret else "")) for rm in ALL_ROOMS]
            H(table_html(["الغرفة", "الرابط (يُكتب على ملصق NFC)"], [[r, f'{u}'] for r, u in links[:8]]))
            csv_txt = "room,url\n" + "\n".join(f"{r},{u}" for r, u in links)
            st.download_button("⬇️ روابط الغرف الـ 90 (CSV)", data=csv_txt.encode("utf-8"), file_name="nfc-links.csv", mime="text/csv", **_stretch(st.download_button))
            H('<div class="c-note">أضف <b>&amp;basket=1</b> لفتح تأكيد السبت مباشرة، أو <b>&amp;verify=1</b> لفتح قائمة تأكيد الإصلاح. رقم الأصل (مثل AC-304) يمكن طباعته بجانب الجهاز.</div>')
        sci_btn("portal", "adm")
    with tabs[3]:
        pins = {r: bool(read_secret(k)) for r, k in (("owner", "OWNER_PIN"), ("manager", "MANAGER_PIN"), ("assistant", "ASSISTANT_PIN"), ("tech", "TECH_PIN"))}
        H(card('<div class="c-title">🔐 حالة الرموز (لا تُعرض القيم أبداً)</div>' + "".join(
            badge(("✅ " if v else "❌ ") + ROLE_LABEL[r], "green" if v else "rose") for r, v in pins.items())
            + '<div class="c-note">الأدوار بلا رمز لا يستطيع أحد الدخول بها. تأكد أن الرموز مختلفة (عند التطابق يفوز الأعلى صلاحية).</div>', "sky"))
        H('<div class="c-title" style="font-size:.9rem">👁️ معاينة المنظومة بعين دور آخر (للمالك فقط)</div>')
        c = row(3, "prev")
        for i, role in enumerate(("manager", "assistant", "tech")):
            with c[i]:
                st.button(ROLE_LABEL[role], key=f"prev_{role}", on_click=cb_preview, args=(role,), **BTN_W)
        H('<div class="c-note">أثناء المعاينة تُطبَّق صلاحيات الدور المختار فعلاً على الخادم. زر «إنهاء المعاينة» يظهر أعلى الصفحة.</div>')
        sci_btn("rbac", "adm")


# =============================================================================
# 19) الصفحة الرئيسية: الهوية ← الصلاحية ← القسم (كلها على الخادم)
# =============================================================================
def cb_end_preview() -> None:
    st.session_state["preview"] = ""
    st.session_state["undo"] = []


def render_header(db: dict, now: float, role: str) -> None:
    ss = st.session_state
    k = compute_kpis(db, now)
    tags = badge(ROLE_LABEL[role], "sky")
    sub = ""
    if role != "tech":                                      # الفني يرى قائمته فقط (أقل صلاحية)
        tags += badge(f"التغطية {k['cov']}%", "green") + badge(f"🔍 مراجعة {k['review']}", "amber")
        if k["sla"]:
            tags += badge(f"🚨 +{db['contract']['sla_h']:g}س: {k['sla']}", "rose")
        tags += badge(f"⚡ {k['xp']} XP", "purple")
        sub = f'<div class="c-sub">{esc(k["lvl"])}</div>'
    H(card(f'<div class="c-title">🏢 {esc(APP_NAME)} <span class="c-badge">{esc(APP_VER)}</span></div><div>{tags}</div>{sub}', "sky"))
    c = row(3, "hd")
    with c[0]:
        st.toggle("🔄 تلقائي", key="auto_refresh", help="يعيد الرسم كل 15 ثانية عند تغيّر بيانات من جلسة أخرى")
    with c[1]:
        st.button("🔄 تحديث", key="hd_refresh", **BTN_W)
    with c[2]:
        st.button("🚪 خروج", key="hd_logout", on_click=cb_logout, **BTN_W)
    if ss.get("role") == "owner" and ss.get("preview"):
        H(f'<div class="c-flash f-warn">👁️ تعاين المنظومة الآن بدور <b>{esc(ROLE_LABEL[role])}</b> — الصلاحيات المطبّقة هي صلاحياته فعلاً.</div>')
        st.button("✖️ إنهاء المعاينة", key="end_prev", on_click=cb_end_preview, **BTN_W)


def render_nav(role: str) -> str:
    ss = st.session_state
    secs = SECTIONS[role]
    if len(secs) == 1:
        return secs[0]
    cur = ss.get("nav") if ss.get("nav") in secs else secs[0]
    sel = st.pills("القسم", secs, default=cur, selection_mode="single", format_func=lambda s: SECTION_LABEL[s],
                   key=f"nav_{nonce('nav')}", label_visibility="collapsed")
    if sel is None:
        bump("nav")
        st.rerun()
    ss["nav"] = sel
    return sel


def start_refresher(version: int) -> None:
    """مراقب خفيف: كل 15 ثانية يقارن إصدار البيانات المشتركة ويعيد الرسم عند تغيّر بيانات من جلسة أخرى."""
    @st.fragment(run_every=15)
    def _watch():
        if get_store().version != version:
            st.rerun()
    _watch()


def render_landing(store: Store) -> None:
    H(card(f'<div class="c-title" style="font-size:1.25rem">🏢 {esc(APP_NAME)}</div><div class="c-sub">المشرف: {esc(SUPERVISOR)} • الإدارة: {esc(MANAGER_NAME)}</div>', "sky", "text-align:center"))
    msg = link_problem()
    if msg:
        H(f'<div class="c-flash f-err">{esc(msg)}</div>')
    H('<div class="c-title" style="font-size:.95rem">🔐 دخول الإدارة (التحقق على الخادم)</div>')
    render_login(store)
    H(card('<div class="c-title" style="font-size:.9rem">🙋 هل أنت ساكن؟</div><div class="c-sub">امسح ملصق NFC الموجود على باب غرفتك — يفتح بوابتك مباشرة بلا تسجيل دخول.<br>اپنے کمرے کے دروازے پر لگا NFC اسٹکر اسکین کریں۔</div>', "green"))


def main() -> None:
    st.set_page_config(page_title=f"{APP_NAME} — {SUPERVISOR}", page_icon="🏢", layout="wide", initial_sidebar_state="collapsed")
    st.markdown(CSS, unsafe_allow_html=True)
    init_session()
    ss = st.session_state
    store = get_store()
    now = time.time()
    if ss["role"] and now - ss["login_at"] > 12 * 3600:           # انتهاء جلسة الموظف بعد 12 ساعة
        cb_logout()
        flash("warn", "انتهت الجلسة (12 ساعة) — سجّل الدخول من جديد")
    try:
        store.transact(lambda d: expire_resolved(d, now))          # عودة الغرف المنجزة بيضاء بعد 5 أيام
    except OSError:
        pass
    role = current_role()
    db, version = store.snapshot_v()
    if role == "guest":
        render_flash()
        render_landing(store)
        return
    if role == "resident":
        render_portal(db, now)
        return
    render_header(db, now, role)
    if ss.get("auto_refresh"):
        start_refresher(version)
    sec = render_nav(role)
    if sec == "ops":
        render_ops(db, now)
    elif sec == "portal":
        render_portal(db, now)
    elif sec == "quality":
        render_quality(db, now, store)
    elif sec == "lab":
        render_lab(db, now)
    elif sec == "admin":
        render_admin(db, now, store)
    elif sec == "tech":
        render_tech(db, now)
    H(f'<div class="c-note" style="text-align:center;margin-top:14px">{esc(APP_NAME)} {esc(APP_VER)} • البيانات محفوظة على الخادم ومشتركة بين الأجهزة • الحفظ الذرّي + سجل تدقيق لا يُحذف</div>')


if __name__ == "__main__":
    main()
