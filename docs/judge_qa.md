# OfflineShiksha - Judge Q&A
## How is this different from Kolibri or an offline PDF app?
Those deliver content. We diagnose. Every wrong option carries a misconception id, so a wrong answer routes to the exact mini-lesson and then a re-test. The teacher sees a class heatmap of misconceptions with a suggested 5-minute activity, not just scores.
## Why not just run ChatGPT offline on the phone?
A 1B-class model on a 2-3 GB phone is slow and hallucinates. We invert it: verified content lives in signed capsules, the model only rephrases retrieved text and runs on the teacher hub, not the student phone. Tier 0 works with zero LLM.
## What stops the AI from teaching something wrong?
Retrieval-first grounding plus an explicit 'I am not sure' instruction. Off-syllabus questions return a refusal and are logged as content gaps that flow back to the factory. You can demo this live.
## Does it really run on a 6000-rupee phone?
Tier 0 is plain content, quizzes and local storage - no model. We built a device-lab page that measures cold start, fetch time, RAM and battery delta on each handset, so this is measured, not claimed.
## How good is the Hindi?
Content is human-reviewed before it ships; the review tool blocks publishing until a teacher approves each item. We do not ship raw machine output to children.
## How does content reach a village with no internet?
Three ways: local Wi-Fi hotspot from the hub, USB/SD seeding on a mule day, and content-addressed chunk sync that resumes and deduplicates. A fix to one lesson ships as a delta patch of kilobytes.
## What if someone tampers with content on the mule network?
Every capsule manifest is Ed25519 signed and every chunk is hash-verified. Flip one byte and the receiving hub rejects it. We also implemented key revocation, which invalidates every capsule instantly.
## Children's data and the DPDP Act?
Learning data stays on the hub. Export is PIN-protected and emits only concept-level counts - no names, no codes, no phone numbers. Parental consent flow is a pre-launch legal gate, not an afterthought.
## Who pays for this?
Free for students and families forever. Institutions - state education departments, NGOs, CSR - license per village or district. The same engine sells health, agriculture and scheme capsules.
## What is your moat? A competitor can copy the app.
The moat is the teacher-verified signed capsule library, the misconception-tagged format, and a working distribution network. A rival can copy a model in a weekend; they cannot copy a trusted library and a village mule network.
## Why a laptop hub instead of phone-only?
One stronger device per village amortises the cost of the bigger model across 30 students, and gives the teacher a dashboard. Student phones stay cheap and cool. The doc's tier design is exactly this.
## What have you actually measured?
Capsule bytes, delta patch savings, answer events, misconception counts, content gaps, and device benchmarks. The submission page is auto-generated from the live database, not typed by hand.
## What happens if the teacher leaves?
Content is already signed and cached on student phones; lessons, quizzes and re-tests keep working offline. The hub role can be transferred to another phone by re-seeding from USB.
## What is not built yet?
A native Kotlin APK (we ship an installable offline web app today), speech recognition and pre-rendered audio, and a real village pilot. Those are Phase 2-4, and we are honest about it.
