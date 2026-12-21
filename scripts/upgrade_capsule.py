import json, os
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(BASE, "server", "capsules_store", "math-g7-fractions", "content.json")
c = json.load(open(p, encoding="utf-8"))
ADD = {
 "MC-ADD-DEN": {"retest": {"question_en":"1/4 + 1/4 = ?", "question_hi":"1/4 + 1/4 = ?", "options":["2/8","2/4","1/8"], "correct":1},
   "activity_en":"5-min: pairs add 1/3+1/6 using paper strips folded into sixths.", "activity_hi":"5 मिनट: जोड़ियों में कागज़ की पट्टियों से 1/3+1/6 जोड़ें।"},
 "MC-INVERT": {"retest": {"question_en":"2 eaten of 5 parts = ?", "question_hi":"5 में से 2 खाए = ?", "options":["5/2","2/5","2/3"], "correct":1},
   "activity_en":"5-min: shade 2 of 5 circles; write top=shaded, bottom=total.", "activity_hi":"5 मिनट: 5 में से 2 गोले रंगें; ऊपर=रंगे, नीचे=कुल लिखें।"},
 "MC-COUNT-WRONG": {"retest": {"question_en":"Roti in 4 equal parts: denominator = ?", "question_hi":"रोटी 4 बराबर हिस्सों में: हर = ?", "options":["1","4","3"], "correct":1},
   "activity_en":"5-min: count total equal parts in 3 drawn shapes aloud.", "activity_hi":"5 मिनट: 3 आकृतियों के कुल बराबर हिस्से ज़ोर से गिनें।"},
 "MC-REMAINING": {"retest": {"question_en":"Eat 2 of 5. Eaten = ?", "question_hi":"5 में से 2 खाए। खाया = ?", "options":["3/5","2/5","5/2"], "correct":1},
   "activity_en":"5-min: 'ate vs left' sorting cards with fraction labels.", "activity_hi":"5 मिनट: 'खाया बनाम बचा' कार्ड छाँटें।"},
 "MC-NO-LCM": {"retest": {"question_en":"1/3 + 1/6 = ?", "question_hi":"1/3 + 1/6 = ?", "options":["2/9","3/6","1/9"], "correct":1},
   "activity_en":"5-min: LCM hop game on a number line (2s and 3s meet at 6).", "activity_hi":"5 मिनट: संख्या रेखा पर LCM कूद खेल (2 और 3, 6 पर मिलें)।"},
}
for mid, m in c["misconceptions"].items():
    if mid in ADD: m.update(ADD[mid])
json.dump(c, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("capsule upgraded: retest + activities")
