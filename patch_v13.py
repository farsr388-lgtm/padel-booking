"""يطبّق تعديلات الأمان وعدد الغرف (102) وتصحيح حد الضريبة على ملف v13.

الاستخدام:
    python patch_v13.py app_v13.py            # يعمل مباشرة بدون قفل (الرمز 9900 كما كان)
    python patch_v13.py app_v13.py --secure   # يضيف قفل الأمان (يتطلب MAQSOOM_PIN)
"""
import re
import sys

R = []  # (وصف، نمط regex، بديل)


def rep(desc, pat, new, flags=0):
    R.append((desc, pat, new, flags))


# --- الأمان (اختياري: يعمل فقط مع --secure) ---
SEC_START = len(R)
rep("حذف الرمز الافتراضي 9900", r'\("9900", False\)[^\n]*', '("", False)')
rep("منع الدخول برمز فارغ", r'if hmac\.compare_digest\(given, ADMIN_PIN\.encode\("utf-8"\)\):',
    'if ADMIN_PIN and hmac.compare_digest(given, ADMIN_PIN.encode("utf-8")):')
rep("لا مالك تلقائي بلا Secrets", r'elif not RBAC_ON:\n(\s+)CURRENT_ROLE = "owner"',
    r'elif not RBAC_ON and PIN_FROM_SECRETS:\n\1CURRENT_ROLE = "owner"')
rep("تحذير غياب الرمز", r'st\.warning\("⚠️ الرمز الافتراضي القديم[^\n]*\)',
    'st.error("🔒 الموقع مقفل: عرّف MAQSOOM_PIN في Secrets (8 خانات أو أكثر).")')

SEC_END = len(R)

# --- الغرف: 102 ---
rep("الدور M = 19 غرفة", r'("2": \{ short: "M",[^\n]*?count: )7', r'\g<1>19')
rep("TOTAL_ROOMS", r'const TOTAL_ROOMS = 90;', 'const TOTAL_ROOMS = 102;')
rep("/90", r'/90(?!\d)', '/102')
rep("90 غرفة", r'90 غرفة', '102 غرفة')
rep("المتبقي", r'\$\{90 - k\.checkedCount\}', '${TOTAL_ROOMS - k.checkedCount}')
rep("حاسبة التوسع", r'90 \* s', '102 * s')

# --- ضريبة القيمة المضافة ---
rep("حالة 187.5 ألف", r'"اختياري"', '"فوترة إلكترونية"')
rep("نص1", r'والاختياري فوق 187,500', 'وفوق 187,500 التزامات الفوترة الإلكترونية (راجع الهيئة)')
rep("نص2", r'الاختياري > 187\.5 ألف', 'الفوترة الإلكترونية > 187.5 ألف')
rep("نص3", r'200 ألف ← اختياري', '200 ألف ← فوترة إلكترونية')
rep("نص4", r'حد التسجيل الاختياري', 'حد الفوترة الإلكترونية')


def main(path):
    src = open(path, encoding="utf-8").read()
    secure = "--secure" in sys.argv
    for i, (desc, pat, new, fl) in enumerate(R):
        if SEC_START <= i < SEC_END and not secure:
            continue
        src, n = re.subn(pat, new, src, flags=fl)
        print(("✅" if n else "⚠️ لم يُوجد"), desc, f"({n})")
    out = path.rsplit(".", 1)[0] + "_patched.py"
    open(out, "w", encoding="utf-8").write(src)
    print("->", out)


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if not a.startswith("--")][0])
