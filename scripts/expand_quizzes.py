import os, json, random, subprocess
from fractions import Fraction
R = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(R, "server")
ST = os.path.join(S, "capsules_store"); SC = os.path.join(R, "scripts"); DO = os.path.join(R, "docs")
KEY = os.path.join(R, "factory", "signing_key.pem")
for d in (SC, DO): os.makedirs(d, exist_ok=True)
def fs(f): return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"

def gen_fractions():
    items = []; rnd = random.Random(7); seen = set()
    for (n1,d1,n2,d2) in [(1,2,1,3),(1,3,1,6),(1,4,1,4),(2,3,1,3),(1,2,1,6),(3,4,1,4),(1,5,2,5),(2,5,3,5),(1,6,1,3),(1,8,1,4),(1,2,1,2),(2,7,3,7)]:
        cor = fs(Fraction(n1,d1)+Fraction(n2,d2))
        wrongs = [(fs(Fraction(n1+n2,d1+d2)),"MC-ADD-DEN"), (fs(Fraction(n1+n2,d1*d2)),"MC-NO-LCM")]
        opts = [(cor,"")] + [w for w in wrongs if w[0] != cor]
        texts = [o[0] for o in opts]
        if len(set(texts)) != len(opts): continue
        q = f"What is {n1}/{d1} + {n2}/{d2}?"
        if q in seen: continue
        seen.add(q); rnd.shuffle(opts)
        items.append({"id":"fa"+str(len(items)),"concept_id":"frac-add","question_en":q,
          "question_hi":f"{n1}/{d1} + {n2}/{d2} क्या है?","options":[{"text":t,"misconception_id":g} for t,g in opts],
          "correct":[i for i,(t,g) in enumerate(opts) if g==""][0]})
    for (n,d) in [(1,4),(2,5),(3,8),(1,6),(2,3),(3,4),(1,5),(2,7),(4,5),(1,3),(5,6),(2,9)]:
        cor = f"{n}/{d}"; w = []
        if d != n: w.append((f"{d}/{n}","MC-INVERT"))
        if d > 2: w.append((f"{n}/{d-1}","MC-COUNT-WRONG"))
        if d-n > 0: w.append((f"{d-n}/{d}","MC-REMAINING"))
        opts = [(cor,"")] + [x for x in w if x[0] != cor]
        if len({t for t,_ in opts}) != len(opts): continue
        q = f"A roti is cut into {d} equal parts. You eat {n}. What fraction did you eat?"
        if q in seen: continue
        seen.add(q); rnd.shuffle(opts)
        items.append({"id":"fi"+str(len(items)),"concept_id":"frac-intro","question_en":q,
          "question_hi":f"एक रोटी {d} बराबर हिस्सों में कटी। आपने {n} खाए। कितनी भिन्न खाई?",
          "options":[{"text":t,"misconception_id":g} for t,g in opts],"correct":[i for i,(t,g) in enumerate(opts) if g==""][0]})
    return items

def gen_decimals():
    items = []; rnd = random.Random(11); seen = set()
    for (a,b) in [(0.5,0.45),(0.9,0.89),(0.3,0.29),(0.7,0.65),(0.2,0.19),(0.6,0.58),(0.8,0.79),(0.4,0.38),(0.1,0.09),(0.25,0.3)]:
        big, small = (a,b) if a>b else (b,a)
        more_digits = len(str(small).split(".")[1]) > len(str(big).split(".")[1])
        opts = [(str(big),""), (str(small), "MC-MORE-DIGITS" if more_digits else "MC-IGNORE-PLACE"), ("Both equal","MC-IGNORE-PLACE")]
        if len({t for t,_ in opts}) != 3: continue
        q = f"Which is bigger: {a} or {b}?"
        if q in seen: continue
        seen.add(q); rnd.shuffle(opts)
        items.append({"id":"dc"+str(len(items)),"concept_id":"dec-compare","question_en":q,
          "question_hi":f"कौन बड़ा है: {a} या {b}?","options":[{"text":t,"misconception_id":g} for t,g in opts],
          "correct":[i for i,(t,g) in enumerate(opts) if g==""][0]})
    return items

def gen_heat():
    items = []; rnd = random.Random(13)
    out = []
    for k in [2,3,4,5]:
        opts = [(f"{k} cups",""), ("Both the same","MC-HEAT-EQ-TEMP"), ("Neither has heat","MC-HEAT-EQ-TEMP")]
        rnd.shuffle(opts)
        out.append({"id":"ht"+str(len(out)),"concept_id":"heat-vs-temp",
          "question_en":f"One cup of water at 50 C and {k} cups at 50 C. Which holds more heat?",
          "question_hi":f"एक कप पानी 50 C और {k} कप 50 C। किसमें ऊष्मा ज़्यादा?",
          "options":[{"text":t,"misconception_id":g} for t,g in opts],"correct":[i for i,(t,g) in enumerate(opts) if g==""][0]})
    for obj, mat in [("spoon","wooden spoon"),("plate","plastic plate"),("rod","wooden rod")]:
        opts = [(f"Metal takes heat from your hand faster",""), (f"Metal {obj} is at a lower temperature","MC-METAL-COLDER"),
                ("Cold flows from metal into your hand","MC-COLD-SUBSTANCE"), (f"The {mat} produces heat","MC-COLD-SUBSTANCE")]
        rnd.shuffle(opts)
        out.append({"id":"ht"+str(len(out)),"concept_id":"conduction",
          "question_en":f"In one room a metal {obj} feels colder than a {mat}. Why?",
          "question_hi":f"एक कमरे में धातु की {obj} {mat} से ठंडी लगती है। क्यों?",
          "options":[{"text":t,"misconception_id":g} for t,g in opts],"correct":[i for i,(t,g) in enumerate(opts) if g==""][0]})
    return out

def gen_water():
    items = []; rnd = random.Random(17); out = []
    for src in ["handpump","pond","river","well"]:
        opts = [("Not always, germs are invisible",""), ("Yes, clear means safe","MC-CLEAR-SAFE"), ("Yes, if it smells normal","MC-SMELL-TEST")]
        rnd.shuffle(opts)
        out.append({"id":"wt"+str(len(out)),"concept_id":"water-germs",
          "question_en":f"{src.capitalize()} water looks clear. Is it safe to drink?",
          "question_hi":f"{src} का पानी साफ दिखता है। क्या पीना सुरक्षित है?",
          "options":[{"text":t,"misconception_id":g} for t,g in opts],"correct":[i for i,(t,g) in enumerate(opts) if g==""][0]})
    for m in ["a cloth","a sieve","leaves"]:
        opts = [("Boil it properly",""), (f"Strain through {m}","MC-CLOTH-GERMS"), ("Let it settle overnight","MC-CLOTH-GERMS")]
        rnd.shuffle(opts)
        out.append({"id":"wt"+str(len(out)),"concept_id":"water-boil",
          "question_en":"Best way to make water safe at home?",
          "question_hi":"घर पर पानी सुरक्षित बनाने का सबसे अच्छा तरीका?",
          "options":[{"text":t,"misconception_id":g} for t,g in opts],"correct":[i for i,(t,g) in enumerate(opts) if g==""][0]})
    return out

GEN = {"math-g7-fractions": gen_fractions, "math-g7-decimals": gen_decimals,
       "sci-g7-heat": gen_heat, "health-all-water": gen_water}
print('run via step15')
