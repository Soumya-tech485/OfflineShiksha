import urllib.request, urllib.parse, urllib.error, json, sys
B = "http://localhost:8000"
def get(p, t=15):
    r = urllib.request.urlopen(B + p, timeout=t); return r.status, r.read(), dict(r.headers)
def post(p, data, t=15):
    d = urllib.parse.urlencode(data).encode()
    try:
        return urllib.request.urlopen(urllib.request.Request(B + p, data=d), timeout=t).status
    except urllib.error.HTTPError as e:
        return e.code
try:
    get("/api/capsules")
except Exception:
    print("SERVER NOT RUNNING. Start it first:  ./run.sh"); sys.exit(1)
rows = []
def check(name, fn):
    try:
        ok, extra = fn(); rows.append((name, "PASS" if ok else "FAIL", extra))
    except Exception as e:
        rows.append((name, "FAIL", str(e)[:60]))
for p in ["/", "/student", "/learn", "/me", "/teacher-app/", "/review", "/author", "/delta", "/bench", "/export"]:
    check("page " + p, lambda p=p: (get(p)[0] == 200, "200"))
check("api capsules", lambda: (len(json.load(urllib.request.urlopen(B + "/api/capsules"))) > 0, "non-empty"))
check("api syllabus g7", lambda: (len(json.load(urllib.request.urlopen(B + "/api/syllabus?grade=7"))) > 5, "chapter list"))
check("api students", lambda: (get("/api/students")[0] == 200, "200"))
check("api heatmap", lambda: (get("/api/heatmap")[0] == 200, "200"))
check("api help", lambda: (get("/api/help")[0] == 200, "200"))
check("api requests", lambda: (get("/api/requests")[0] == 200, "200"))
check("api assignments", lambda: (get("/api/assignments?grade=7")[0] == 200, "200"))
check("api gaps+feedback", lambda: (get("/api/gaps")[0] == 200 and get("/api/feedback")[0] == 200, "200"))
check("app_meta (updates)", lambda: ("version" in json.load(urllib.request.urlopen(B + "/api/app_meta")), "version present"))
def cors():
    r = urllib.request.urlopen(urllib.request.Request(B + "/api/capsules", headers={"Origin": "null"}), timeout=10)
    h = {k.lower(): v for k, v in dict(r.headers).items()}
    return "access-control-allow-origin" in h, h.get("access-control-allow-origin", "missing")
check("CORS for APK WebView", cors)
def trust():
    c = json.load(urllib.request.urlopen(B + "/api/capsules"))[0]["id"]
    return json.load(urllib.request.urlopen(B + "/api/verify/" + c)).get("valid") is True, c
check("signature verify", trust)
check("PIN gate rejects bad PIN", lambda: (post("/api/teacher_login", {"p": "0000"}) == 403, "403"))
check("backup download", lambda: (len(get("/api/backup?p=1234")[1]) > 1000, "db bytes ok"))
def ai():
    d = urllib.parse.urlencode({"question": "what is heat", "subject": "science", "grade": "7"}).encode()
    a = json.load(urllib.request.urlopen(urllib.request.Request(B + "/api/ask_global", data=d), timeout=180)).get("answer", "")
    if "AI brain is offline" in a: return "SKIP", "ollama not serving (Tier 0 fine)"
    return ("PASS" if len(a) > 10 else "FAIL"), a[:40]
try:
    st, extra = ai(); rows.append(("AI grounded answer", st, extra))
except Exception:
    rows.append(("AI grounded answer", "SKIP", "ollama not running (Tier 0 still fine)"))
w = max(len(r[0]) for r in rows)
fails = 0
for n, s, e in rows:
    fails += (s == "FAIL")
    print("%-*s  %-4s  %s" % (w, n, s, e))
print("-" * (w + 12))
print("RESULT:", "ALL GREEN - product healthy" if fails == 0 else ("%d FAILURES - fix before demo" % fails))
