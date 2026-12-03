        # 1) في حلقة عرض المبيدات (sorted_pests):
        for p in sorted_pests:
            hrs = hours_since(p.get("ts", 0))
            breached = is_sla_breached(p.get("ts", 0))
            is_late_marked = p["state"] == ST_PEST_LATE
            card_c = "task-card task-sla" if (breached or is_late_marked) else "task-card task-worker"
            late_tag = " • ⚠️ <b>تم التأكيد: لم يُسلّم بعد</b>" if is_late_marked else ""
            sla_line = (
                f"<br><small style='color:#fda4af;'>🚨 <b>تجاوز مهلة 48 ساعة (متأخر {hrs} ساعة)</b>{late_tag} — درع العدالة مفعّل 🛡️</small>"
                if breached
                else f"<br><small style='color:#c4b5fd;'>⏳ منذ {hrs} ساعة{late_tag} • درع العدالة مفعّل 🛡️</small>"
            )
            st.markdown(f"<div class='{card_c}'><b>🪲 {p['loc']}</b> — دواء حشرات{sla_line}</div>", unsafe_allow_html=True)

        # 2) في حلقة عرض الصيانة (sorted_reps):
        for r in sorted_reps:
            hrs = hours_since(r.get("ts", 0))
            rep_cnt = r.get("repeat", 1)
            breached = is_sla_breached(r.get("ts", 0))
            card_c = "task-card task-sla" if (breached or rep_cnt >= 2) else "task-card task-worker"
            rep_tag = f" • ❗ مرّة {rep_cnt}" if rep_cnt > 1 else ""
            sla_line = (
                f"<br><small style='color:#fda4af;'>🚨 <b>تجاوز مهلة 48 ساعة (متأخر {hrs} ساعة)</b> — درع العدالة مفعّل 🛡️</small>"
                if breached
                else f"<br><small style='color:#bae6fd;'>⏳ منذ {hrs} ساعة • درع العدالة مفعّل 🛡️</small>"
            )
            st.markdown(f"<div class='{card_c}'><b>🛠️ {r['loc']}</b> — {r['item']}{rep_tag}{sla_line}</div>", unsafe_allow_html=True)
