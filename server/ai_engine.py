"""Retrieval-first grounded AI tutor backed by local Ollama with strict anti-hallucination guardrails."""
import os
import re
import json
import urllib.request
import extras

BASE = os.path.dirname(os.path.abspath(__file__))
CAPSULE_STORE = os.path.join(BASE, "capsules_store")
REFS = os.path.join(BASE, "reference_notes.json")
OLLAMA_BASE = os.environ.get("OLLAMA_URL", "http://localhost:11434")
PREFERRED_MODELS = ["qwen2.5:1.5b", "qwen2.5:0.5b", "qwen2.5:3b", "llama3.2:1b"]

STOP_WORDS = {
    "what", "is", "are", "the", "a", "an", "of", "in", "on", "to", "for", "and", "or",
    "how", "why", "when", "where", "which", "who", "does", "do", "can", "explain", "tell",
    "me", "about", "give", "with", "from", "this", "that", "it", "be", "by", "as", "at",
    "क्या", "है", "हैं", "का", "की", "के", "में", "से", "को", "पर", "और", "या", "कैसे", "क्यों",
}

REFUSAL_TEXT = (
    "I am not sure about this — it is not covered in your verified class lessons yet. "
    "I have logged your doubt for your teacher! "
    "(मुझे इस विषय पर पक्का पता नहीं है — यह अभी सत्यापित पाठों में नहीं है। मैंने आपका प्रश्न शिक्षक को भेज दिया है।)"
)


def tokenize(text):
    tokens = re.findall(r"[\w\u0900-\u097F]+", (text or "").lower())
    return [t for t in tokens if len(t) > 1 and t not in STOP_WORDS]


def detect_ollama_model():
    """Return installed Ollama model name or None if Ollama is offline."""
    try:
        with urllib.request.urlopen(f"{OLLAMA_BASE}/api/tags", timeout=1.5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        names = [m.get("name", "") for m in data.get("models", [])]
        if not names:
            return None
        for pref in PREFERRED_MODELS:
            if pref in names:
                return pref
        for n in names:
            if "qwen" in n.lower() or "llama" in n.lower() or "gemma" in n.lower():
                return n
        return names[0]
    except Exception:
        return None


def ai_status():
    model = detect_ollama_model()
    return {
        "online": bool(model),
        "model": model or "",
        "mode": f"Local LLM ({model})" if model else "Tier 0 (Verified Excerpts Only)",
        "ollama_url": OLLAMA_BASE,
    }


def _collect_docs(capsule_id=None, subject=None, grade=None):
    docs = []
    if os.path.isdir(CAPSULE_STORE):
        for cid in sorted(os.listdir(CAPSULE_STORE)):
            if capsule_id and cid != capsule_id:
                continue
            mp = os.path.join(CAPSULE_STORE, cid, "manifest.json")
            cp = os.path.join(CAPSULE_STORE, cid, "content.json")
            if not (os.path.isfile(mp) and os.path.isfile(cp)):
                continue
            try:
                man = json.load(open(mp, encoding="utf-8"))
                if man.get("review_status") != "teacher-verified":
                    continue
                if not capsule_id:
                    if subject and man.get("subject", "").lower() != subject.lower():
                        continue
                    if grade and str(man.get("grade", "")) != str(grade):
                        continue
                data = json.load(open(cp, encoding="utf-8"))
                title = man.get("title_en", cid)
                for l in data.get("lessons", []):
                    text = (l.get("text_en", "") + "\n" + l.get("text_hi", "")).strip()
                    ex = " ".join(l.get("examples", []))
                    if text:
                        docs.append({
                            "source": f"{cid} ({title})",
                            "cid": cid,
                            "text": (text + ("\nExamples: " + ex if ex else "")).strip(),
                        })
                for k, mc in data.get("misconceptions", {}).items():
                    mtxt = (mc.get("mini_lesson_en", "") + "\n" + mc.get("mini_lesson_hi", "")).strip()
                    if mtxt:
                        docs.append({
                            "source": f"{cid} · tip",
                            "cid": cid,
                            "text": mtxt,
                        })
            except Exception:
                continue

    if os.path.isfile(REFS) and not capsule_id:
        try:
            for n in json.load(open(REFS, encoding="utf-8")):
                if subject and n.get("subject", "").lower() != subject.lower():
                    continue
                if grade and str(n.get("grade", "")) != str(grade):
                    continue
                text = (n.get("notes_en", "") + "\n" + n.get("notes_hi", "")).strip()
                if text:
                    docs.append({
                        "source": f"ref:{n.get('chapter', 'notes')}",
                        "cid": n.get("chapter", ""),
                        "text": text,
                    })
        except Exception:
            pass
    return docs


def retrieve(question, capsule_id=None, subject=None, grade=None, top_k=3):
    q_tokens = set(tokenize(question))
    if not q_tokens:
        return [], 0.0
    docs = _collect_docs(capsule_id=capsule_id, subject=subject, grade=grade)
    # Also search across all verified capsules in the grade if subject filter yielded nothing
    scored = []
    for d in docs:
        d_tokens = set(tokenize(d["text"] + " " + d["source"]))
        overlap = q_tokens & d_tokens
        if not overlap:
            continue
        # Coverage score + exact stem bonus
        coverage = len(overlap) / len(q_tokens)
        score = coverage * 2.0 + len(overlap) * 0.25
        scored.append((score, coverage, d))
    scored.sort(key=lambda x: -x[0])
    if not scored:
        return [], 0.0
    return [x[2] for x in scored[:top_k]], scored[0][1]


def _grounding_overlap(answer, context):
    a_tok = set(tokenize(answer))
    c_tok = set(tokenize(context))
    if not a_tok or not c_tok:
        return 0.0
    return len(a_tok & c_tok) / len(a_tok)


def ask(question, capsule_id="", subject="", grade=""):
    q = (question or "").strip()
    if not q:
        return {
            "answer": "Please type a question from your lesson. (कृपया अपना प्रश्न लिखें।)",
            "sources": [],
            "grounded": False,
            "confidence": "empty",
            "mode": "validation",
        }

    passages, top_cov = retrieve(
        q,
        capsule_id=capsule_id or None,
        subject=subject or None,
        grade=grade or None,
        top_k=3,
    )
    # Fallback: broaden across entire verified library if narrow filter failed
    if not passages and (capsule_id or subject or grade):
        passages, top_cov = retrieve(q, capsule_id=None, subject=None, grade=None, top_k=3)

    # Anti-hallucination Gate 1: Refuse if no verified lesson matches the question
    if not passages or top_cov < 0.25:
        extras.log_gap(q, capsule_id or f"grade-{grade or 'all'}")
        return {
            "answer": REFUSAL_TEXT,
            "sources": [],
            "grounded": False,
            "confidence": "refused",
            "mode": "retrieval-gate",
        }

    sources = list(dict.fromkeys(p["source"] for p in passages))
    context = "\n\n".join(f"[{p['source']}]\n{p['text']}" for p in passages)
    confidence = "high" if top_cov >= 0.5 else "medium"
    model = detect_ollama_model()

    # Tier 0 graceful fallback: verified excerpt only (zero hallucination!)
    if not model:
        return {
            "answer": f"From your verified lesson ({passages[0]['source']}):\n\n{passages[0]['text']}",
            "sources": sources,
            "grounded": True,
            "confidence": confidence,
            "mode": "verified-excerpt",
        }

    system_prompt = (
        "You are OfflineShiksha, a patient school teacher for rural Indian students. "
        "STRICT RULES:\n"
        "1. Answer ONLY using facts explicitly present in the VERIFIED LESSON TEXT provided.\n"
        "2. Do NOT add outside facts, dates, formulas, or guesses.\n"
        "3. Use simple language and everyday examples from the lesson.\n"
        "4. Reply in the same language as the student's question (English or Hindi).\n"
        "5. If the lesson text does not contain the answer, reply EXACTLY: "
        "'I am not sure, please ask your teacher (मुझे पक्का पता नहीं है)'."
    )
    prompt = f"VERIFIED LESSON TEXT:\n{context}\n\nSTUDENT QUESTION: {q}\n\nGROUNDED ANSWER:"
    payload = json.dumps({
        "model": model,
        "system": system_prompt,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.1, "top_p": 0.85, "num_ctx": 2048, "num_predict": 220},
    }).encode("utf-8")

    try:
        req = urllib.request.Request(
            f"{OLLAMA_BASE}/api/generate",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            ans = json.loads(resp.read().decode("utf-8")).get("response", "").strip()
    except Exception:
        return {
            "answer": f"From your verified lesson ({passages[0]['source']}):\n\n{passages[0]['text']}",
            "sources": sources,
            "grounded": True,
            "confidence": confidence,
            "mode": "verified-excerpt",
        }

    # Anti-hallucination Gate 2: Detect explicit refusal from LLM
    low = ans.lower()
    if not ans or "not sure" in low or "पक्का पता नहीं" in ans:
        extras.log_gap(q, capsule_id or f"grade-{grade or 'all'}")
        return {
            "answer": REFUSAL_TEXT,
            "sources": [],
            "grounded": False,
            "confidence": "refused",
            "mode": f"llm-refusal ({model})",
        }

    # Anti-hallucination Gate 3: Post-generation grounding verification
    overlap = _grounding_overlap(ans, context)
    if overlap < 0.18:
        extras.log_gap(q, capsule_id or f"grade-{grade or 'all'}")
        return {
            "answer": f"Here is the exact verified lesson note to keep your answer accurate:\n\n{passages[0]['text']}",
            "sources": sources,
            "grounded": True,
            "confidence": "medium",
            "mode": "grounding-guard-fallback",
        }

    return {
        "answer": ans,
        "sources": sources,
        "grounded": True,
        "confidence": confidence,
        "mode": f"local-llm ({model})",
    }
