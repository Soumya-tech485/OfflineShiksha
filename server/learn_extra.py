"""Adaptive learning, 365-day study plan, weak-spot doubt loop, leaderboard, teacher analytics, and batch sync."""
import os
import json
import sqlite3
from datetime import date, datetime, timedelta
from fastapi import Form
import database as db
import syllabus_data
import ai_engine
import extras

BASE = os.path.dirname(os.path.abspath(__file__))
ST = os.path.join(BASE, "capsules_store")
ANCHOR = date(2026, 6, 1)
YEAR_DAYS = 365

# Credit-based rank unlock ladder (no competitive shaming; mastery-driven progression)
RANK_TIERS = [
    {"id": "beginner", "name": "Beginner", "name_hi": "शुरुआती", "icon": "🌱", "min_credits": 0},
    {"id": "explorer", "name": "Explorer", "name_hi": "खोजी", "icon": "🥉", "min_credits": 50},
    {"id": "scholar", "name": "Scholar", "name_hi": "विद्वान", "icon": "🥈", "min_credits": 150},
    {"id": "achiever", "name": "Achiever", "name_hi": "उपलब्धिधारी", "icon": "🥇", "min_credits": 300},
    {"id": "champion", "name": "Champion", "name_hi": "चैंपियन", "icon": "💎", "min_credits": 500},
    {"id": "legend", "name": "Legend", "name_hi": "महारथी", "icon": "👑", "min_credits": 800},
]


def compute_rank_tier(credits):
    credits = int(credits or 0)
    current = RANK_TIERS[0]
    next_tier = None
    for i, t in enumerate(RANK_TIERS):
        if credits >= t["min_credits"]:
            current = t
            next_tier = RANK_TIERS[i + 1] if i + 1 < len(RANK_TIERS) else None
    if next_tier:
        span = max(1, next_tier["min_credits"] - current["min_credits"])
        prog = min(100, round(((credits - current["min_credits"]) / span) * 100))
        needed = max(0, next_tier["min_credits"] - credits)
    else:
        prog = 100
        needed = 0
    return {
        "id": current["id"],
        "name": current["name"],
        "name_hi": current["name_hi"],
        "icon": current["icon"],
        "min_credits": current["min_credits"],
        "next_name": next_tier["name"] if next_tier else "",
        "next_name_hi": next_tier["name_hi"] if next_tier else "",
        "next_icon": next_tier["icon"] if next_tier else "",
        "next_credits": next_tier["min_credits"] if next_tier else current["min_credits"],
        "credits_to_next": needed,
        "progress_pct": prog,
        "tiers": [
            {**t, "unlocked": credits >= t["min_credits"]}
            for t in RANK_TIERS
        ],
    }


def q(sql, a=()):
    c = db.get_conn()
    r = c.execute(sql, a).fetchall()
    c.close()
    return r


def ex(sql, a=()):
    c = db.get_conn()
    c.execute(sql, a)
    c.commit()
    c.close()


def verified(cid):
    mp = os.path.join(ST, cid, "manifest.json")
    if not os.path.isfile(mp):
        return False
    try:
        return json.load(open(mp, encoding="utf-8")).get("review_status") == "teacher-verified"
    except Exception:
        return False


def content(cid):
    cp = os.path.join(ST, cid, "content.json")
    try:
        return json.load(open(cp, encoding="utf-8"))
    except Exception:
        return {}


def manifest(cid):
    mp = os.path.join(ST, cid, "manifest.json")
    try:
        return json.load(open(mp, encoding="utf-8"))
    except Exception:
        return {}


def units(grade):
    out = []
    for subj, rows in syllabus_data.SYLLABUS.get(str(grade), {}).items():
        for num, cid, te, th, cap in rows:
            if cap and verified(cap):
                out.append({"subj": subj, "num": num, "chapter_id": cid, "te": te, "th": th, "cap": cap})
    return out


def day_item(grade, d):
    us = units(grade)
    if not us:
        return None
    # 3-day mastery cycle per chapter: learn -> practice -> revise
    u = us[(d // 3) % len(us)]
    kinds = ("learn", "practice", "revise")
    return {
        "kind": kinds[d % 3],
        "title_en": u["te"],
        "title_hi": u["th"],
        "subj": u["subj"],
        "capsule": u["cap"],
    }


def _concept_titles():
    titles = {}
    if not os.path.isdir(ST):
        return titles
    for cid in os.listdir(ST):
        d = content(cid)
        for con in d.get("concepts", []):
            titles[con["id"]] = {
                "title_en": con.get("title_en", con["id"]),
                "title_hi": con.get("title_hi", con.get("title_en", con["id"])),
                "capsule_id": cid,
            }
    return titles


def pts_of(code):
    a = q("SELECT SUM(CASE WHEN correct=1 THEN 10 ELSE 0 END) FROM results WHERE student_code=?", (code,))
    b = q("SELECT SUM(pts) FROM tests WHERE student_code=?", (code,))
    c = q("SELECT SUM(pts) FROM doubts_solved WHERE student_code=?", (code,))
    d = q("SELECT COUNT(*) * 5 FROM plan_items WHERE student_code=? AND done=1", (code,))
    return int((a[0][0] or 0) + (b[0][0] or 0) + (c[0][0] or 0) + (d[0][0] or 0))


def streak_of(code):
    r_days = {r[0][:10] for r in q("SELECT ts FROM results WHERE student_code=? AND ts IS NOT NULL", (code,)) if r[0]}
    p_days = {r[0][:10] for r in q("SELECT ts FROM plan_items WHERE student_code=? AND done=1 AND ts IS NOT NULL", (code,)) if r[0]}
    days = sorted(r_days | p_days, reverse=True)
    if not days:
        return 0
    streak = 0
    cur = date.today()
    for dstr in days:
        try:
            dd = date.fromisoformat(dstr)
        except Exception:
            continue
        if dd == cur:
            streak += 1
            cur = dd - timedelta(days=1)
        elif dd == cur - timedelta(days=1) and streak == 0:
            streak += 1
            cur = dd - timedelta(days=1)
        else:
            break
    return streak


def board(grade):
    names = {c: (n, str(g)) for c, n, g in q("SELECT code,name,grade FROM students")}
    sc = {}
    for code, p in q("SELECT student_code, SUM(CASE WHEN correct=1 THEN 10 ELSE 0 END) FROM results GROUP BY student_code"):
        sc[code] = sc.get(code, 0) + int(p or 0)
    for code, p in q("SELECT student_code, SUM(pts) FROM tests GROUP BY student_code"):
        sc[code] = sc.get(code, 0) + int(p or 0)
    for code, p in q("SELECT student_code, SUM(pts) FROM doubts_solved GROUP BY student_code"):
        sc[code] = sc.get(code, 0) + int(p or 0)
    for code, p in q("SELECT student_code, COUNT(*) * 5 FROM plan_items WHERE done=1 GROUP BY student_code"):
        sc[code] = sc.get(code, 0) + int(p or 0)
    # Include all registered students in the grade even if they have 0 pts
    for code, (_, g) in names.items():
        if g == str(grade) and code not in sc:
            sc[code] = 0
    rows = []
    for c, pts in sc.items():
        info = names.get(c, (c, str(grade)))
        if str(grade) == "all" or info[1] == str(grade):
            rows.append({"code": c, "name": info[0], "grade": info[1], "pts": pts})
    rows.sort(key=lambda x: (-x["pts"], x["name"].lower()))
    for i, r in enumerate(rows):
        r["rank"] = i + 1
    return rows


def _save_test_tx(code, grade, chapter_id, title, total, correct, items_list, client_uid=""):
    pts = int(correct) * 5
    conn = db.get_conn()
    try:
        if client_uid:
            existed = conn.execute("SELECT id, pts FROM tests WHERE client_uid=?", (client_uid,)).fetchone()
            if existed:
                return existed[0], existed[1], False
        cur = conn.execute(
            "INSERT INTO tests(student_code,grade,chapter_id,title,total,correct,pts,ts,client_uid) "
            "VALUES(?,?,?,?,?,?,?,?,?)",
            (code, str(grade), chapter_id, title, int(total), int(correct), pts,
             datetime.now().isoformat(), client_uid or None),
        )
        tid = cur.lastrowid
        for it in items_list:
            ok = 1 if it.get("ok") else 0
            conn.execute(
                "INSERT INTO test_items(test_id,qid,concept_id,chosen,correct,q_en,q_hi,sol_en,sol_hi,ans) "
                "VALUES(?,?,?,?,?,?,?,?,?,?)",
                (tid, it.get("qid", ""), it.get("concept", ""), it.get("chosen", -1), ok,
                 it.get("q_en", ""), it.get("q_hi", ""), it.get("sol_en", ""), it.get("sol_hi", ""), it.get("ans", "")),
            )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return None, 0, False
    conn.close()
    # Update BKT mastery & log results cleanly for each test item
    for idx, it in enumerate(items_list):
        cid = it.get("concept", "")
        if cid:
            db.update_mastery(code, cid, bool(it.get("ok")))
        if not it.get("ok") and it.get("mc"):
            uid = f"{client_uid}:{idx}" if client_uid else ""
            db.save_result(code, chapter_id, it.get("qid", ""), cid, int(it.get("chosen", -1)), False, it.get("mc", ""), uid)
    return tid, pts, True


def _profile_data(code):
    st = q("SELECT grade, name FROM students WHERE code=?", (code,))
    grade = str(st[0][0]) if st else "7"
    name = st[0][1] if st else code
    pts = pts_of(code)
    rk = board(grade)
    rank = next((r["rank"] for r in rk if r["code"] == code), 0)
    acc = q("SELECT AVG(correct) FROM results WHERE student_code=?", (code,))[0][0]
    tests_cnt = q("SELECT COUNT(*) FROM tests WHERE student_code=?", (code,))[0][0]
    doubts_cnt = q("SELECT COUNT(*) FROM doubts_solved WHERE student_code=?", (code,))[0][0]
    ms = q("SELECT concept_id, p_known, attempts FROM mastery WHERE student_code=? ORDER BY p_known DESC", (code,))
    titles = _concept_titles()
    strengths = [
        {"concept_id": c, "title": titles.get(c, {}).get("title_en", c), "pct": round(p * 100)}
        for c, p, a in ms if p >= 0.7 and a >= 1
    ][:3]
    weaknesses = [
        {"concept_id": c, "title": titles.get(c, {}).get("title_en", c), "pct": round(p * 100),
         "capsule_id": titles.get(c, {}).get("capsule_id", "")}
        for c, p, a in reversed(ms) if p < 0.65 and a >= 1
    ][:3]
    return {
        "code": code,
        "name": name,
        "grade": grade,
        "pts": pts,
        "credits": pts,
        "rank": rank,
        "rank_tier": compute_rank_tier(pts),
        "streak": streak_of(code),
        "accuracy": round((acc or 0) * 100),
        "tests": tests_cnt,
        "doubts_solved": doubts_cnt,
        "mastered": sum(1 for _, p, _ in ms if p >= 0.75),
        "strengths": strengths,
        "weaknesses": weaknesses,
        "weak": [w["concept_id"] for w in weaknesses],
    }


def _weak_spots_data(code):
    solved_rows = q("SELECT concept_id, misconception_id FROM doubts_solved WHERE student_code=?", (code,))
    solved = {(c, m) for c, m in solved_rows}
    wrong_rows = q("""
        SELECT capsule_id, concept_id, misconception_id, COUNT(*) as cnt, MAX(ts) as last_ts
        FROM results
        WHERE student_code=? AND correct=0 AND misconception_id IS NOT NULL AND misconception_id != ''
        GROUP BY capsule_id, concept_id, misconception_id
        ORDER BY cnt DESC, last_ts DESC
    """, (code,))
    spots = []
    for cap, con, mc, cnt, last_ts in wrong_rows:
        if (con, mc) in solved:
            continue
        data = content(cap)
        if not data:
            continue
        mc_info = data.get("misconceptions", {}).get(mc, {})
        con_info = next((x for x in data.get("concepts", []) if x["id"] == con), {})
        # Collect same-concept practice questions for the adaptive drill loop
        drill_qs = [qz for qz in data.get("quizzes", []) if qz.get("concept_id") == con]
        if mc_info.get("retest"):
            rt = mc_info["retest"]
            drill_qs.append({
                "id": f"rt-{mc}",
                "concept_id": con,
                "question_en": rt.get("question_en", ""),
                "question_hi": rt.get("question_hi", rt.get("question_en", "")),
                "options": [{"text": t, "misconception_id": "" if i == rt.get("correct") else mc}
                            for i, t in enumerate(rt.get("options", []))],
                "correct": rt.get("correct", 0),
                "explanation_en": mc_info.get("mini_lesson_en", ""),
                "explanation_hi": mc_info.get("mini_lesson_hi", ""),
            })
        spots.append({
            "capsule_id": cap,
            "concept_id": con,
            "concept_title_en": con_info.get("title_en", con),
            "concept_title_hi": con_info.get("title_hi", con_info.get("title_en", con)),
            "misconception_id": mc,
            "desc_en": mc_info.get("desc_en", mc),
            "desc_hi": mc_info.get("desc_hi", mc_info.get("desc_en", mc)),
            "mini_lesson_en": mc_info.get("mini_lesson_en", ""),
            "mini_lesson_hi": mc_info.get("mini_lesson_hi", ""),
            "wrong_count": cnt,
            "drill_questions": drill_qs,
        })
    return spots


def setup(app):
    exs = {getattr(r, "path", "") for r in app.routes}
    db.init_db()

    async def plan(code: str = "", grade: str = "7"):
        d = max(0, (date.today() - ANCHOR).days) % YEAR_DAYS
        done_rows = q("SELECT day,kind,done FROM plan_items WHERE student_code=?", (code,))
        done = {(r[0], r[1]): r[2] for r in done_rows}
        done_days = len({r[0] for r in done_rows if r[2] == 1})
        cust = {
            r[0]: (r[1], r[2])
            for r in q("SELECT day,custom_en,custom_hi FROM plan_items WHERE student_code=? AND custom_en IS NOT NULL", (code,))
        }
        week = []
        for i in range(7):
            dd = (d + i) % YEAR_DAYS
            it = day_item(grade, dd) or {}
            it.update({
                "day": dd,
                "date": str(date.today() + timedelta(days=i)),
                "done": done.get((dd, it.get("kind", "learn")), 0),
            })
            if dd in cust:
                it["custom_en"], it["custom_hi"] = cust[dd]
            week.append(it)
        return {
            "day_index": d,
            "day_of_year": d + 1,
            "total_days": YEAR_DAYS,
            "completed_days": done_days,
            "year_pct": round((done_days / YEAR_DAYS) * 100, 1),
            "today": week[0],
            "week": week,
            "units": len(units(grade)),
        }

    async def plan_done(code: str = Form(""), day: str = Form(""), kind: str = Form("learn"), done: str = Form("1")):
        ex(
            "INSERT OR REPLACE INTO plan_items(student_code,day,kind,done,ts) VALUES(?,?,?,?,?)",
            (code, int(day), kind, int(done), datetime.now().isoformat()),
        )
        return {"status": "ok"}

    async def plan_custom(code: str = Form(""), day: str = Form(""), title_en: str = Form(""), title_hi: str = Form("")):
        ex(
            "INSERT OR REPLACE INTO plan_items(student_code,day,kind,done,custom_en,custom_hi,ts) VALUES(?,?,?,?,?,?,?)",
            (code, int(day), "custom", 0, title_en, title_hi or title_en, datetime.now().isoformat()),
        )
        return {"status": "ok"}

    async def test_submit(
        code: str = Form(""), grade: str = Form("7"), chapter_id: str = Form(""),
        title: str = Form(""), total: str = Form("0"), correct: str = Form("0"),
        items: str = Form("[]"), client_uid: str = Form(""),
    ):
        tid, pts, created = _save_test_tx(
            code, grade, chapter_id, title, total, correct, json.loads(items or "[]"), client_uid
        )
        return {"test_id": tid, "pts": pts, "duplicate": not created}

    async def test_review(test_id: str = "0"):
        return [
            {"qid": a, "concept": b, "chosen": c, "correct": d, "q_en": e, "q_hi": f, "sol_en": g, "sol_hi": h, "ans": i}
            for a, b, c, d, e, f, g, h, i in q(
                "SELECT qid,concept_id,chosen,correct,q_en,q_hi,sol_en,sol_hi,ans FROM test_items WHERE test_id=?",
                (int(test_id),),
            )
        ]

    async def weak_spots(code: str = ""):
        return _weak_spots_data(code)

    async def doubt_solved(
        code: str = Form(""), capsule_id: str = Form(""),
        concept_id: str = Form(""), misconception_id: str = Form(""),
    ):
        if not code or not concept_id or not misconception_id:
            return {"status": "ignored", "pts": 0}
        conn = db.get_conn()
        existed = conn.execute(
            "SELECT 1 FROM doubts_solved WHERE student_code=? AND concept_id=? AND misconception_id=?",
            (code, concept_id, misconception_id),
        ).fetchone()
        conn.execute(
            "INSERT OR IGNORE INTO doubts_solved(student_code,capsule_id,concept_id,misconception_id,pts,ts) "
            "VALUES(?,?,?,?,?,?)",
            (code, capsule_id, concept_id, misconception_id, 15, datetime.now().isoformat()),
        )
        conn.commit()
        conn.close()
        # Boost mastery score slightly on verified doubt resolution
        db.update_mastery(code, concept_id, True)
        return {"status": "solved", "pts": 0 if existed else 15, "already_solved": bool(existed)}

    async def leaderboard(grade: str = "7", code: str = ""):
        rows = board(grade)
        for r in rows:
            r["me"] = (r["code"] == code)
        return rows

    async def profile(code: str = ""):
        return _profile_data(code)

    async def chapter_progress(code: str = "", grade: str = "7"):
        out = []
        for u in units(grade):
            con = content(u["cap"]).get("concepts", [])
            ids = [x["id"] for x in con]
            ps = (
                [
                    r[0]
                    for r in q(
                        "SELECT p_known FROM mastery WHERE student_code=? AND concept_id IN (%s)" % ",".join("?" * len(ids)),
                        (code, *ids),
                    )
                ]
                if ids
                else []
            )
            qcnt = len(content(u["cap"]).get("quizzes", []))
            out.append({
                "cap": u["cap"],
                "te": u["te"],
                "th": u["th"],
                "subj": u["subj"],
                "num": u["num"],
                "pct": round(sum(ps) / len(ps) * 100) if ps else 0,
                "questions": qcnt,
                "concepts": len(ids),
            })
        return out

    async def students_overview(grade: str = "all"):
        lb = board(grade)
        d = max(1, (date.today() - ANCHOR).days) % YEAR_DAYS
        titles = _concept_titles()
        out = []
        for r in lb:
            code = r["code"]
            ms = q("SELECT concept_id, p_known, attempts FROM mastery WHERE student_code=? ORDER BY p_known DESC", (code,))
            acc = q("SELECT AVG(correct), COUNT(*) FROM results WHERE student_code=?", (code,))[0]
            done_days = q("SELECT COUNT(DISTINCT day) FROM plan_items WHERE student_code=? AND done=1", (code,))[0][0]
            tests_cnt = q("SELECT COUNT(*) FROM tests WHERE student_code=?", (code,))[0][0]
            solved_cnt = q("SELECT COUNT(*) FROM doubts_solved WHERE student_code=?", (code,))[0][0]
            wrong_mc = q("""
                SELECT misconception_id, COUNT(*) FROM results
                WHERE student_code=? AND correct=0 AND misconception_id IS NOT NULL AND misconception_id != ''
                GROUP BY misconception_id ORDER BY COUNT(*) DESC LIMIT 3
            """, (code,))
            strongest = (
                {"concept_id": ms[0][0], "title": titles.get(ms[0][0], {}).get("title_en", ms[0][0]), "pct": round(ms[0][1] * 100)}
                if ms and ms[0][1] >= 0.6 else None
            )
            weakest = (
                {"concept_id": ms[-1][0], "title": titles.get(ms[-1][0], {}).get("title_en", ms[-1][0]), "pct": round(ms[-1][1] * 100)}
                if ms and ms[-1][1] < 0.7 else None
            )
            out.append({
                "rank": r["rank"],
                "code": code,
                "name": r["name"],
                "grade": r["grade"],
                "pts": r["pts"],
                "credits": r["pts"],
                "rank_tier": compute_rank_tier(r["pts"]),
                "streak": streak_of(code),
                "accuracy": round((acc[0] or 0) * 100),
                "attempts": int(acc[1] or 0),
                "plan_pct": min(100, round((done_days / max(min(d, 30), 1)) * 100)),
                "tests": tests_cnt,
                "doubts_solved": solved_cnt,
                "strongest": strongest,
                "weakest": weakest,
                "needs_help": bool(weakest and weakest["pct"] < 55),
                "top_misconceptions": [{"id": m, "count": c} for m, c in wrong_mc],
            })
        return out

    async def assignment_performance(grade: str = "all"):
        """Per-assignment student completion and score analytics for teachers."""
        conn = db.get_conn()
        try:
            if grade and grade != "all":
                asgs = conn.execute(
                    "SELECT id, grade, capsule_id, title, msg, created FROM assignments WHERE grade=? ORDER BY id DESC LIMIT 10",
                    (str(grade),),
                ).fetchall()
            else:
                asgs = conn.execute(
                    "SELECT id, grade, capsule_id, title, msg, created FROM assignments ORDER BY id DESC LIMIT 10"
                ).fetchall()
        except Exception:
            conn.close()
            return []
        result = []
        for aid, ag, cap_id, title, msg, created in asgs:
            students = conn.execute(
                "SELECT code, name FROM students WHERE grade=? ORDER BY name",
                (str(ag),),
            ).fetchall()
            cap_man = manifest(cap_id)
            stu_rows = []
            completed = in_prog = pending = 0
            accs = []
            for sc, sn in students:
                r_stats = conn.execute(
                    "SELECT COUNT(*), SUM(correct), MAX(ts) FROM results WHERE student_code=? AND capsule_id=? AND ts>=?",
                    (sc, cap_id, created or ""),
                ).fetchone()
                t_stats = conn.execute(
                    "SELECT COUNT(*), MAX(correct), MAX(total), MAX(ts) FROM tests WHERE student_code=? AND chapter_id=? AND ts>=?",
                    (sc, cap_id, created or ""),
                ).fetchone()
                # Also fall back to all-time attempts on this capsule if none after timestamp
                attempts = int(r_stats[0] or 0)
                correct = int(r_stats[1] or 0)
                test_cnt = int(t_stats[0] or 0)
                last_ts = max(r_stats[2] or "", t_stats[3] or "")
                all_time = False
                if attempts == 0 and test_cnt == 0:
                    r_all = conn.execute(
                        "SELECT COUNT(*), SUM(correct), MAX(ts) FROM results WHERE student_code=? AND capsule_id=?",
                        (sc, cap_id),
                    ).fetchone()
                    if (r_all[0] or 0) > 0:
                        attempts = int(r_all[0] or 0)
                        correct = int(r_all[1] or 0)
                        last_ts = r_all[2] or ""
                        all_time = True
                mc_rows = conn.execute(
                    "SELECT DISTINCT misconception_id FROM results WHERE student_code=? AND capsule_id=? AND correct=0 AND misconception_id IS NOT NULL AND misconception_id != ''",
                    (sc, cap_id),
                ).fetchall()
                acc = round((correct / attempts) * 100) if attempts > 0 else (
                    round(((t_stats[1] or 0) / max(1, t_stats[2] or 1)) * 100) if test_cnt > 0 else None
                )
                if test_cnt > 0 or attempts >= 3:
                    status = "completed"
                    completed += 1
                elif attempts > 0:
                    status = "in_progress"
                    in_prog += 1
                else:
                    status = "pending"
                    pending += 1
                if acc is not None:
                    accs.append(acc)
                stu_rows.append({
                    "code": sc,
                    "name": sn,
                    "status": status,
                    "attempts": attempts,
                    "correct": correct,
                    "test_taken": test_cnt > 0,
                    "test_score": f"{t_stats[1]}/{t_stats[2]}" if test_cnt > 0 else "",
                    "accuracy": acc,
                    "misconceptions": [m[0] for m in mc_rows[:3]],
                    "last_ts": last_ts[:16].replace("T", " ") if last_ts else "",
                    "prior_work": all_time,
                })
            # Show completed first, then in_progress, then pending
            order = {"completed": 0, "in_progress": 1, "pending": 2}
            stu_rows.sort(key=lambda x: (order[x["status"]], -(x["accuracy"] or -1), x["name"].lower()))
            result.append({
                "id": aid,
                "grade": str(ag),
                "capsule_id": cap_id,
                "capsule_title": cap_man.get("title_en", cap_id),
                "title": title,
                "msg": msg or "",
                "created": (created or "")[:16].replace("T", " "),
                "total_students": len(students),
                "completed": completed,
                "in_progress": in_prog,
                "pending": pending,
                "avg_accuracy": round(sum(accs) / len(accs)) if accs else 0,
                "students": stu_rows,
            })
        conn.close()
        return result

    async def class_analytics(grade: str = "7"):
        lb = board(grade)
        d = max(1, (date.today() - ANCHOR).days) % YEAR_DAYS
        adh = {}
        for code, dn in q("SELECT student_code, COUNT(*) FROM plan_items WHERE done=1 GROUP BY student_code"):
            adh[code] = round(dn / max(min(d, 30), 1) * 100)
        weak = {}
        for code, cn in q(
            "SELECT student_code, COUNT(DISTINCT concept_id) FROM mastery WHERE p_known < 0.55 GROUP BY student_code"
        ):
            weak[code] = cn
        return {"standings": lb[:20], "adherence": adh, "weak_counts": weak, "days_elapsed": min(d, 30)}

    async def sync_push(payload: str = Form("[]")):
        """Idempotent batch push for offline queues from Web PWA & Android apps."""
        try:
            items = json.loads(payload)
        except Exception:
            return {"synced": 0, "skipped": 0, "failed": 1, "error": "invalid JSON"}
        synced = skipped = failed = 0
        last_code = ""
        for item in items:
            path = item.get("path", "") or item.get("p", "")
            d = item.get("data") or item.get("d") or {}
            uid = item.get("uid", "") or d.get("client_uid", "")
            try:
                if path == "/api/submit_result":
                    sc = d.get("student_code", "")
                    last_code = sc or last_code
                    saved = db.save_result(
                        sc, d.get("capsule_id", ""), d.get("question_id", ""),
                        d.get("concept_id", ""), int(d.get("chosen", 0)),
                        bool(int(d.get("correct", 0))), d.get("misconception_id", ""), uid,
                    )
                    if saved:
                        db.update_mastery(sc, d.get("concept_id", ""), bool(int(d.get("correct", 0))))
                        synced += 1
                    else:
                        skipped += 1
                elif path == "/api/test_submit":
                    sc = d.get("code", "")
                    last_code = sc or last_code
                    raw_items = d.get("items", "[]")
                    parsed = json.loads(raw_items) if isinstance(raw_items, str) else raw_items
                    _, _, created = _save_test_tx(
                        sc, d.get("grade", "7"), d.get("chapter_id", ""),
                        d.get("title", ""), int(d.get("total", 0)), int(d.get("correct", 0)),
                        parsed, uid,
                    )
                    if created:
                        synced += 1
                    else:
                        skipped += 1
                elif path == "/api/plan_done":
                    ex(
                        "INSERT OR REPLACE INTO plan_items(student_code,day,kind,done,ts) VALUES(?,?,?,?,?)",
                        (d.get("code", ""), int(d.get("day", 0)), d.get("kind", "learn"),
                         int(d.get("done", 1)), datetime.now().isoformat()),
                    )
                    synced += 1
                elif path == "/api/plan_custom":
                    ex(
                        "INSERT OR REPLACE INTO plan_items(student_code,day,kind,done,custom_en,custom_hi,ts) VALUES(?,?,?,?,?,?,?)",
                        (d.get("code", ""), int(d.get("day", 0)), "custom", 0,
                         d.get("title_en", ""), d.get("title_hi", d.get("title_en", "")),
                         datetime.now().isoformat()),
                    )
                    synced += 1
                elif path == "/api/doubt_solved":
                    ex(
                        "INSERT OR IGNORE INTO doubts_solved(student_code,capsule_id,concept_id,misconception_id,pts,ts) VALUES(?,?,?,?,?,?)",
                        (d.get("code", ""), d.get("capsule_id", ""), d.get("concept_id", ""),
                         d.get("misconception_id", ""), 15, datetime.now().isoformat()),
                    )
                    synced += 1
                elif path == "/api/flag":
                    extras.add_feedback(d.get("student_code", ""), d.get("capsule_id", ""), d.get("item_id", ""), d.get("note", ""))
                    synced += 1
                elif path == "/api/request":
                    ex(
                        "INSERT INTO requests(student_code,grade,chapter,title,ts) VALUES(?,?,?,?,?)",
                        (d.get("student_code", ""), d.get("grade", ""), d.get("chapter", ""),
                         d.get("title", ""), datetime.now().isoformat()),
                    )
                    synced += 1
                else:
                    skipped += 1
            except Exception:
                failed += 1
        return {
            "synced": synced,
            "skipped": skipped,
            "failed": failed,
            "server_time": datetime.now().isoformat(),
            "profile": _profile_data(last_code) if last_code else None,
        }

    async def sync_bundle(code: str = "", grade: str = "7"):
        """Return full offline snapshot for zero-network caching on phones & browsers."""
        caps = {}
        for u in units(grade):
            cid = u["cap"]
            caps[cid] = {"manifest": manifest(cid), **content(cid)}
        asgs = q("SELECT grade,capsule_id,title,msg,created FROM assignments WHERE grade=? ORDER BY id DESC LIMIT 5", (str(grade),))
        return {
            "server_time": datetime.now().isoformat(),
            "grade": str(grade),
            "ai": ai_engine.ai_status(),
            "capsules": caps,
            "assignments": [{"grade": a[0], "capsule_id": a[1], "title": a[2], "msg": a[3], "ts": a[4]} for a in asgs],
            "leaderboard": board(grade),
            "profile": _profile_data(code) if code else None,
            "weak_spots": _weak_spots_data(code) if code else [],
        }

    routes = [
        ("/api/plan", plan, ["GET"]),
        ("/api/plan_done", plan_done, ["POST"]),
        ("/api/plan_custom", plan_custom, ["POST"]),
        ("/api/test_submit", test_submit, ["POST"]),
        ("/api/test_review", test_review, ["GET"]),
        ("/api/weak_spots", weak_spots, ["GET"]),
        ("/api/doubt_solved", doubt_solved, ["POST"]),
        ("/api/leaderboard", leaderboard, ["GET"]),
        ("/api/profile", profile, ["GET"]),
        ("/api/chapter_progress", chapter_progress, ["GET"]),
        ("/api/class_analytics", class_analytics, ["GET"]),
        ("/api/teacher/students_overview", students_overview, ["GET"]),
        ("/api/teacher/assignment_performance", assignment_performance, ["GET"]),
        ("/api/sync/push", sync_push, ["POST"]),
        ("/api/sync/bundle", sync_bundle, ["GET"]),
    ]
    for path, fn, meth in routes:
        if path not in exs:
            app.add_api_route(path, fn, methods=meth)
