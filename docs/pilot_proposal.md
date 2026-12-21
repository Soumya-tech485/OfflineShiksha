# OfflineShiksha — One-Page Pilot Proposal
## The problem
Rural students in Classes 6-10 have no subject teachers for every topic and no reliable internet. Cloud AI tutors fail without signal and cost data. Existing offline apps are libraries, not tutors.
## What we built (working software, not slides)
- Teacher Hub server on one laptop/phone: serves lessons, assigns practice, collects results — fully offline over a local hotspot.
- Bilingual Learning Capsule (English + Hindi), teacher-verified, Ed25519 signed.
- Misconception-tagged quizzes: every wrong option maps to a known misconception, triggers a targeted mini-lesson, then a re-test.
- Teacher dashboard: misconception heatmap with a suggested 5-minute classroom activity, who-needs-help list, per-student mastery map.
- Grounded AI tutor: answers only from verified capsule text; says 'I am not sure' otherwise; every 'not sure' is logged as a content gap.
- Village distribution: signed, content-addressed chunks; USB/SD seeding; resumable sync; tampered chunks rejected.
- Privacy: student data stays on the hub; only anonymized concept-level aggregates export, behind a teacher PIN.
## Measured evidence from this build
- Capsule size on disk: 8.8 KB (target: 150-300 MB per subject-grade with audio).
- Students enrolled: 8 | Answer events recorded: 26 | Content gaps logged: 0
- Top misconceptions detected: MC-ADD-DEN (6), MC-REMAINING (3), MC-INVERT (3)
- Device lab runs: 0 (run /bench on 3 budget phones)
## Pilot design (Phase 4)
- 2-3 villages, one grade band, one subject first; comparison group or staggered rollout.
- Pre-test, mid-test, post-test using school exams plus a short independent assessment.
- 150-300 students; 8 weeks of sustained use.
## Decision gates
- Phase 0: cold start under 3 s and capsule fetch under 2 s on ₹7k/₹9k/₹10k phones; battery under 8% per 30-min session.
- Phase 1: 30 students use it unaided for 2 weeks; teachers rate content 4/5 or better.
- Phase 2: a new capsule reaches 20 phones without internet in under a day; sync works on 5+ brands.
- Phase 3: hallucination rate below agreed threshold on a teacher-graded set; 'not sure' behaviour verified.
## Success metrics
- Learning: post-test gain vs comparison; concepts mastered.
- Engagement: weekly active students, sessions/week, retention at 4 and 8 weeks.
- Content: correctness after misconception routing; 'not sure' rate; teacher flag rate.
- Network: time to reach 90% of phones; sync success rate; battery per session.
- Trust: teacher satisfaction; unprompted dashboard use.
## Ask
Support for a device lab (6-8 budget phones), teacher reviewer stipends, content licensing, and field logistics for the 8-week pilot. Free for students and families, always; institutions pay per village/district.
## Risks and mitigations
- Weak language quality: teacher review, pre-generated capsules over live generation.
- Cheap phones slower than expected: Tier 0 is fully useful without any LLM; strict resource rules.
- Tampered content: signed manifests, chunk hash verification, key revocation plan.
- Children's data: on-hub storage, anonymized aggregates only, parental consent flow before launch (DPDP Act 2023).
