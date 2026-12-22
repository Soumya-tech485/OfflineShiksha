import os
R = os.path.dirname(os.path.abspath(__file__)); DO = os.path.join(R, "docs")
QA = [
 ("How is this different from Kolibri or an offline PDF app?",
  "Those deliver content. We diagnose. Every wrong option carries a misconception id, so a wrong answer routes to the exact mini-lesson and a re-test, and the teacher sees a class heatmap with a suggested 5-minute activity, not just scores."),
 ("Why not just run ChatGPT offline on the phone?",
  "A 1B-class model on a 2-3 GB phone is slow and hallucinates. We invert it: verified content lives in signed capsules, the model only rephrases retrieved text, and it runs on the teacher hub, not the student phone. Tier 0 works with zero LLM."),
 ("What stops the AI from teaching something wrong?",
  "Retrieval-first grounding plus an explicit refusal. It answers only from approved chapter text and reference notes; anything else returns 'I am not sure' and is logged as a content gap the teacher sees. Demo it live."),
 ("Does it really run on a 6000-rupee phone?",
  "Tier 0 is plain content, quizzes and local storage - no model. The device-lab page measures cold start, fetch, RAM and battery per handset, so this is measured, not claimed."),
 ("How good is the Hindi?",
  "Content is human-reviewed before shipping; the review tool blocks publishing until a teacher approves each item. We never ship raw machine output to children."),
 ("How does content reach a village with no internet?",
  "Local Wi-Fi hotspot from the hub, USB/SD seeding on a mule day, and content-addressed chunk sync that resumes and deduplicates. A one-lesson fix ships as a delta patch of kilobytes."),
 ("What if someone tampers with content on the mule network?",
  "Every manifest is Ed25519 signed and every chunk hash-verified; flip one byte and the receiver rejects it. Key revocation invalidates every capsule instantly."),
 ("Children's data and the DPDP Act?",
  "Learning data stays on the hub. Export is PIN-protected and emits only concept-level counts - no names, codes or phone numbers. Parental consent is a pre-launch legal gate."),
 ("Who pays for this?",
  "Free for families forever. Institutions - state education departments, NGOs, CSR - license per village or district. The same engine serves health, agriculture and scheme capsules."),
 ("What is your moat?",
  "The teacher-verified signed library, the misconception-tagged format with a re-test loop, and the village distribution network. A rival copies a model in a weekend; not a trusted library and a mule network."),
 ("Why a laptop hub instead of phone-only?",
  "One stronger device amortises the bigger model across 30 students and gives the teacher a dashboard; student phones stay cheap and cool."),
 ("What have you actually measured?",
  "Capsule bytes, delta savings, answer events, misconception counts, content gaps, device benchmarks. The submission page is auto-generated from the live database."),
 ("What happens if the teacher leaves?",
  "Signed content is cached on student phones; lessons and re-tests keep working offline. The hub role transfers by re-seeding from USB."),
 ("Do you cover a full year of syllabus?",
  "The student sees the entire CBSE year for their class, chapter-numbered and grouped by subject. Built chapters open instantly; unwritten ones show 'in preparation' with a Request button, so gaps become a teacher to-do list ranked by student demand."),
 ("Can a student reach teacher controls?",
  "No. Student pages show only student navigation; every teacher page sits behind a hub PIN gate on the device. Roles are separated in the app shell itself."),
 ("Can the AI answer a doubt from a chapter the student hasn't opened?",
  "Yes. Grounding searches every approved chapter of that class and subject plus a detailed reference-notes library on the hub, not just the open capsule."),
 ("What if a chapter isn't ready yet?",
  "The student taps Request; it lands in a content-requests card on the dashboard with an ask count. The teacher authors it in the authoring tool, it passes automatic checks, gets approved and signed, and appears in the syllabus as ready."),
 ("What is in the APK versus the web app?",
  "Same product. The APK bundles the capsules and the syllabus inside the install, works in airplane mode from first launch, queues answers and syncs when the hub is reachable. The web app adds the live PWA install path."),
 ("Did you train or fine-tune a model?",
  "No, deliberately. We ship pre-quantized open models unmodified; our engineering is grounding, signing and distribution. LoRA adapters are a Phase-2 optimization after the pipeline proves out."),
 ("What is NOT built yet?",
  "A release-signed APK (CI builds debug-signed today), voice/ASR and capsule audio, camera OCR, and a real village pilot. All are phased, and the pilot has decision gates we can pass."),
]
md = ["# OfflineShiksha - Judge Q&A (updated)"]
for q, a in QA: md += ["## " + q, a]
open(os.path.join(DO, "judge_qa.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
out = []
for ln in md:
    if ln.startswith("## "): out.append("<h2>" + ln[3:] + "</h2>")
    elif ln.startswith("# "): out.append("<h1>" + ln[2:] + "</h1>")
    else: out.append("<p>" + ln + "</p>")
open(os.path.join(DO, "judge_qa.html"), "w", encoding="utf-8").write(
 "<html><head><meta charset='utf-8'><title>Judge Q&A</title><style>body{font-family:system-ui;max-width:820px;margin:auto;padding:26px;line-height:1.6}h1{color:#4f46e5}h2{margin-top:20px;font-size:17px}p{color:#334155}</style></head><body>" + "".join(out) + "</body></html>")
print("judge_qa refreshed:", len(QA), "questions")
