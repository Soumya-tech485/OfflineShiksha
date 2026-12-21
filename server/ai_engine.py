import requests, json, os, re
import extras
OLLAMA = "http://localhost:11434/api/generate"
MODEL = "qwen2.5:1.5b"
CAPSULE_STORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "capsules_store")
SUBJECT_EXPERTS = {
 "mathematics": "You are an expert Mathematics teacher for rural Indian students. Use local examples (roti, farms, markets). ONLY answer using the provided lesson text. If NOT in text, say exactly: 'I am not sure, please ask your teacher (मुझे पक्का पता नहीं है)'. Answer in the question's language.",
 "default": "You are a helpful teacher. ONLY use provided text. Say 'not sure' if missing."}
def tokenize(t): return re.findall(r'\w+', t.lower())
def retrieve(q, cid):
    p = os.path.join(CAPSULE_STORE, cid, "content.json")
    if not os.path.isfile(p): return []
    content = json.load(open(p, encoding="utf-8")); qt = set(tokenize(q)); scored = []
    for l in content.get("lessons", []):
        text = l.get("text_en","") + " " + l.get("text_hi",""); pt = set(tokenize(text))
        if pt:
            s = len(qt & pt) / (len(qt) + 1)
            if s > 0: scored.append((s, text))
    scored.sort(key=lambda x: -x[0]); return [t for s, t in scored[:2]]
def ask(question, capsule_id, subject="mathematics"):
    passages = retrieve(question, capsule_id)
    if not passages:
        extras.log_gap(question, capsule_id)
        return {"answer": "I couldn't find this in the lesson. Please ask your teacher. (मुझे इस विषय पर जानकारी नहीं मिली।)", "sources": []}
    prompt = "Lesson content:\n" + "\n".join(passages) + "\n\nStudent question: " + question + "\n\nGrounded answer:"
    try:
        r = requests.post(OLLAMA, json={"model": MODEL, "prompt": prompt, "system": SUBJECT_EXPERTS.get(subject.lower(), SUBJECT_EXPERTS["default"]), "stream": False, "options": {"temperature": 0.1, "num_ctx": 2048, "num_predict": 256}}, timeout=120)
        ans = r.json().get("response", "Error")
        if "not sure" in ans.lower() or "पक्का पता नहीं" in ans: extras.log_gap(question, capsule_id)
        return {"answer": ans, "sources": ["capsule_text"]}
    except requests.exceptions.ConnectionError:
        return {"answer": "AI Brain is offline. Ask your teacher to start Ollama.", "sources": []}
