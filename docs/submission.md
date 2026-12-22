# OfflineShiksha - Offline Learning Network for Rural India
## One-line
A village-scale offline learning network: one teacher laptop becomes the hub, students learn bilingual, misconception-aware capsules on any budget phone over local Wi-Fi, and content spreads on signed chunks without internet.
## Problem
Rural Class 6-10 students have no subject teacher for every topic and no reliable connectivity. Cloud AI tutors need internet and cost data. Existing offline platforms are libraries, not tutors - they show content but do not diagnose why a child is wrong.
## Solution
- Teacher Hub: one laptop serves lessons, practice, results and a dashboard over a local hotspot. No internet.
- Learning Capsules: bilingual (English + Hindi), teacher-verified, Ed25519 signed, versioned.
- Misconception routing: every wrong option carries a misconception id, triggering a targeted mini-lesson and a re-test.
- Grounded AI tutor: answers only from verified capsule text, says 'I am not sure' otherwise, and logs every gap back to the content factory.
- Teacher review gate: unreviewed content cannot be published. Publish signs the capsule.
- Distribution: content-addressed chunks, USB/SD seeding, resumable sync, tampered chunks rejected, delta patches ship kilobytes.
- Privacy: student data stays on the hub; only anonymized concept-level aggregates export, behind a teacher PIN.
## Technical approach
Python FastAPI hub, SQLite with FTS5 search, Bayesian Knowledge Tracing for mastery, OpenSSL Ed25519 signing, content-addressed chunk store, mobile web student app with offline queue and append-only progress logs, optional grounded LLM (Qwen2.5-1.5B, 4-bit) on the hub only.
## Novelty
- Misconception-tagged capsule format with a re-test loop, not just quiz scoring.
- A review-and-sign pipeline: trust is enforced by software, not policy.
- Village distribution with delta patches and key revocation, designed for weeks without signal.
- Tier-0 design: fully useful with zero LLM on the weakest phone; AI is an upgrade, never a dependency.
## Measured evidence from this build
- Capsules built and signed: 14 (math-g6-whole, math-g7-fractions, math-g7-integers, math-g7-rational, math-g7-simple-equations, math-g8-algebra, math-g8-exponents, sci-g6-plants, sci-g7-acids, sci-g7-heat, sci-g7-light, sci-g7-motion, sci-g8-cell, sci-g8-force)
- Library size on disk: 72.7 KB
- Students enrolled: 8 | Answer events recorded: 28
- Distinct misconceptions detected: 5 | top: MC-ADD-DEN (6), MC-REMAINING (3), MC-INVERT (3)
- Content gaps auto-logged from 'not sure': 2
- Delta patch saving measured: 0.0% fewer bytes than shipping the full capsule
- Device-lab benchmark runs: 0
## Feasibility
Runs on hardware a village already has: one laptop and ₹6-10k Android phones. No cloud bill at runtime. No always-on background sync, so Android battery killers do not break it. Every capability degrades gracefully offline.
## Impact
Free for students and families. Institutions (state education departments, NGOs, CSR) license per village or district. Same engine serves health, agriculture and scheme literacy by swapping the capsule.
## Pilot plan and gates
2-3 villages, 150-300 students, 8 weeks, comparison group, pre/mid/post tests. Gates: cold start under 3 s on budget phones; 30 students using it unaided for 2 weeks; a new capsule reaching 20 phones without internet in under a day; hallucination rate below threshold on a teacher-graded set.
## Risks and mitigations
Language quality -> teacher review and pre-generated content. Weak phones -> Tier 0 has no LLM. Tampered content -> signed manifests, chunk hashes, key revocation. Children's data -> on-hub storage, anonymized aggregates, parental consent before launch (DPDP Act 2023).
