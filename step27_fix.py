import os
R = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(R, "server"); TA = os.path.join(R, "teacher-app", "public")

open(os.path.join(S, "roster_extra.py"), "w", encoding="utf-8").write('''import os
from fastapi import Form, HTTPException
import database as db
BASE = os.path.dirname(os.path.abspath(__file__))
def _cols(t):
    c = db.get_conn(); r = {x[1] for x in c.execute("PRAGMA table_info(%s)" % t)}; c.close(); return r
def _pin():
    p = os.path.join(BASE, "hub_pin.txt")
    if not os.path.isfile(p): open(p, "w").write("1234")
    return open(p).read().strip()
def setup(app):
    ex = {getattr(r, "path", "") for r in app.routes}
    async def students():
        c = db.get_conn(); cs = _cols("students")
        code = "code" if "code" in cs else "student_code"
        name = "name" if "name" in cs else code
        gexp = "grade" if "grade" in cs else "''"
        rows = c.execute("SELECT %s, %s, %s FROM students ORDER BY 1" % (code, name, gexp)).fetchall(); c.close()
        return [{"code": a, "name": b, "grade": cc} for a, b, cc in rows]
    async def add_student(name: str = Form(...), grade: str = Form("7"), p: str = Form("")):
        if p != _pin(): raise HTTPException(403, "wrong PIN")
        c = db.get_conn(); n = c.execute("SELECT COUNT(*) FROM students").fetchone()[0]
        code = "STU%03d" % (n + 1)
        while c.execute("SELECT 1 FROM students WHERE code=?", (code,)).fetchone():
            n += 1; code = "STU%03d" % (n + 1)
        c.execute("INSERT INTO students(code,name,grade) VALUES(?,?,?)", (code, name, grade)); c.commit(); c.close()
        return {"code": code}
    async def heatmap():
        c = db.get_conn(); cs = _cols("results")
        mc = "misconception_id" if "misconception_id" in cs else None
        if not mc: c.close(); return {}
        rows = c.execute("SELECT %s, COUNT(*) FROM results WHERE %s IS NOT NULL AND %s != '' GROUP BY 1 ORDER BY 2 DESC" % (mc, mc, mc)).fetchall(); c.close()
        return {a: b for a, b in rows}
    async def help_list():
        c = db.get_conn(); cs = _cols("mastery")
        s = "student_code" if "student_code" in cs else ("student" if "student" in cs else "code")
        conc = "concept_id" if "concept_id" in cs else "concept"
        p = "p" if "p" in cs else ("p_known" if "p_known" in cs else "mastery")
        at = "attempts" if "attempts" in cs else "n"
        rows = c.execute("SELECT %s,%s,%s,%s FROM mastery WHERE %s<0.5 AND %s>=3 ORDER BY %s" % (s, conc, p, at, p, at, p)).fetchall(); c.close()
        return [{"student": a, "concept": b, "pct": round(pp * 100), "attempts": d} for a, b, pp, d in rows]
    for path, fn, meth in [("/api/students", students, ["GET"]), ("/api/students", add_student, ["POST"]),
                           ("/api/heatmap", heatmap, ["GET"]), ("/api/help", help_list, ["GET"])]:
        if path not in ex: app.add_api_route(path, fn, methods=meth)
''')
mp = os.path.join(S, "main.py"); src = open(mp, encoding="utf-8").read()
if "# OFFLINE_STEP27_V1" not in src:
    open(mp, "a", encoding="utf-8").write("\n# OFFLINE_STEP27_V1\nimport roster_extra as _rx\n_rx.setup(app)\n")
    print("main.py: roster + dashboard API routes added")

HTML = open(os.path.join(TA, "index.html"), encoding="utf-8").read()
if "b-students" not in HTML:
    HTML = HTML.replace('<button id="tr" onclick="showTab(\'reqs\')">Requests</button>',
      '<button id="b-students" onclick="showTab(\'students\')">Students</button>\n<button id="b-reqs" onclick="showTab(\'reqs\')">Requests</button>')
    HTML = HTML.replace('<button id="tb" class="on" onclick="showTab(\'dash\')">Dashboard</button>',
      '<button id="b-dash" class="on" onclick="showTab(\'dash\')">Dashboard</button>')
    HTML = HTML.replace('<button id="ta" onclick="showTab(\'assign\')">Broadcast</button>',
      '<button id="b-assign" onclick="showTab(\'assign\')">Broadcast</button>')
    HTML = HTML.replace('<button id="te" onclick="showTab(\'export\')">Export</button>',
      '<button id="b-export" onclick="showTab(\'export\')">Export</button>')
    HTML = HTML.replace("document.getElementById('t'+t[0]).classList.add('on');",
      "document.getElementById('b-'+t).classList.add('on');")
    HTML = HTML.replace('<div id="reqs" class="tab">',
      '<div id="students" class="tab"><div class="card"><h2>Student roster</h2><div id="stu-list"></div>'
      '<label>New student name</label><input id="st-name" placeholder="e.g. Diya Sharma">'
      '<label>Class</label><select id="st-grade"><option>6</option><option selected>7</option><option>8</option></select>'
      '<button class="btn" onclick="addSt()">Add student & get code</button>'
      '<p id="st-out" style="margin-top:10px;font-weight:800;color:var(--ok)"></p></div></div>\n<div id="reqs" class="tab">')
    HTML = HTML.replace("document.getElementById('reqs-list').innerHTML=",
      "var st=await (await fetch(HUB+'/api/students')).json();document.getElementById('stu-list').innerHTML=st.map(x=>'<div class=\"row\"><b>'+x.code+'</b><div class=\"sub\">'+x.name+' · Class '+x.grade+'</div></div>').join('')||'<p class=\"sub\">No students yet.</p>';document.getElementById('reqs-list').innerHTML=")
    HTML = HTML.replace("</script>", '''async function addSt(){var fd=new FormData();fd.append('name',document.getElementById('st-name').value);
 fd.append('grade',document.getElementById('st-grade').value);fd.append('p',document.getElementById('pin').value);
 var r=await fetch(HUB+'/api/students',{method:'POST',body:fd});var d=await r.json();
 document.getElementById('st-out').textContent=r.ok?('Added! Share code: '+d.code):'Failed (check PIN)';load();}
</script>''', 1)
    open(os.path.join(TA, "index.html"), "w", encoding="utf-8").write(HTML)
    print("teacher-app: tabs fixed + Students roster tab added")
print("STEP27 COMPLETE")
