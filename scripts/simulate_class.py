"""Simulates 8 students taking the fractions quiz so the dashboard shows real data."""
import urllib.request, urllib.parse

BASE = "http://localhost:8000"

def post(path, data):
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(BASE + path, data=body)
    with urllib.request.urlopen(req) as r:
        return r.read()

QUESTIONS = {
    "q1": {"concept": "frac-intro", "correct": 0,
           "mc": {1: "MC-INVERT", 2: "MC-COUNT-WRONG", 3: "MC-REMAINING"}},
    "q2": {"concept": "frac-add", "correct": 1,
           "mc": {0: "MC-ADD-DEN", 2: "MC-NO-LCM", 3: "MC-ADD-DEN"}},
}

STUDENTS = [("STU001","Aarav"),("STU002","Diya"),("STU003","Kabir"),("STU004","Meera"),
            ("STU005","Raju"),("STU006","Ananya"),("STU007","Vikas"),("STU008","Pooja")]

# Each student's answer history: (question_id, chosen_option_index)
PLAN = {
    "STU001": [("q1",1),("q1",0),("q2",1)],
    "STU002": [("q2",0),("q2",3),("q2",0),("q2",3)],
    "STU003": [("q1",3),("q1",0),("q2",2),("q2",1)],
    "STU004": [("q1",0),("q2",1)],
    "STU005": [("q2",0),("q2",0),("q2",1)],
    "STU006": [("q1",2),("q1",0),("q2",1)],
    "STU007": [("q1",1),("q1",3),("q1",1),("q1",3)],
    "STU008": [("q1",0),("q2",2),("q2",1)],
}

for code, name in STUDENTS:
    post("/api/register", {"code": code, "name": name, "grade": "7"})
    print("Registered:", name)

for code, name in STUDENTS:
    for qid, chosen in PLAN[code]:
        q = QUESTIONS[qid]
        correct = 1 if chosen == q["correct"] else 0
        mc = q["mc"].get(chosen, "")
        post("/api/submit_result", {
            "student_code": code, "capsule_id": "math-g7-fractions",
            "question_id": qid, "concept_id": q["concept"],
            "chosen": chosen, "correct": correct, "misconception_id": mc,
        })
    print("Submitted results for:", name)

print("\n✅ Done! Now REFRESH http://localhost:8000 in your browser.")
