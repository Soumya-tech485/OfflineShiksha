# OfflineShiksha Roadmap - modification plan ("Antigravity" phases)

Current: production-ready offline hub + student/teacher apps,
signed capsules, misconception engine, grounded AI (optional).

## Phase 1 - Antigravity core (next 90 days)
1. Multi-hub sync: CRDT-based delta sync between school hubs over
   intermittent internet; district admin view. Keeps offline-first.
2. Voice layer: offline ASR (Whisper-tiny in APK) + TTS lessons so
   pre-literate students can learn; Web Speech API on web.
3. Teacher authoring studio: in-browser capsule builder with quiz +
   misconception tagging and local signing - no developer needed.
4. Peer collaboration: same-network WebRTC shared whiteboard and
   group challenges, synced through the hub.

## Phase 2 - Scale & depth
- Perf: hub boot <2s, APK <10MB, battery <3%/hr (lazy capsules,
  IndexedDB, WebP).
- Content: Classes 9-12 + vocational (computer, financial, agri)
  + more Indian languages.
- Analytics: at-risk prediction, spaced-repetition scheduling,
  parent reports (SMS/WhatsApp/QR report cards).

## Phase 3 - Advanced
- Gamification: badges, class-vs-class leagues, real-world rewards.
- Adaptive personalization: difficulty + pacing per student.
- Offline mesh: Bluetooth-LE student-to-student sync with delayed
  reconciliation when the hub returns.
- Verifiable certificates: hash-anchored completion credentials.

## Phase 4 - Ecosystem
- Teacher training + certification portal.
- Content marketplace with review pipeline and revenue share.
- Government alignment: NCERT mapping, EMIS integration.
- International: localization framework for Africa/SE-Asia/LatAm.

## Maintenance & risks
Quarterly security audits; monthly dependency patches; load-test
to 100+ students; CRDT conflict tests for multi-hub; accessibility
(screen reader, high contrast) in Phase 2.

## Success metrics
P1: 3 hubs syncing, 50 teacher-made capsules, voice in 2 langs.
P2: 100+ capsules, 90% teacher satisfaction, 30% parent engagement.
P3: +40% learning outcomes, mesh with 10 devices.
P4: 500 trained teachers, 2 state adoptions, 3 countries.

Next review: after Phase 1 ship.
