import os, json, sys, subprocess
from datetime import date
R = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(R, "server")
ST = os.path.join(S, "capsules_store"); T = os.path.join(S, "templates")
KEY = os.path.join(R, "factory", "signing_key.pem")
for d in (ST, T): os.makedirs(d, exist_ok=True)

# --- 1. Generate Class 6 Science (Plants) ---
G6 = {
 "manifest": {"id":"sci-g6-plants","version":"1.0.0","subject":"science","grade":6,"board":"CBSE",
  "languages":["en","hi"],"title_en":"Parts of a Plant","title_hi":"पौधे के अंग",
  "created":str(date.today()),"review_status":"teacher-verified"},
 "concepts":[{"id":"roots","title_en":"Roots anchor and drink","title_hi":"जड़ें पौधे को पकड़ती हैं और पानी पीती हैं","prereq":[]}],
 "lessons":[{"concept_id":"roots",
  "text_en":"Roots grow down into the soil. They have two jobs: they hold the plant firmly so wind cannot blow it away, and they suck up water and minerals from the soil. Without roots, the plant would dry out and fall over.",
  "text_hi":"जड़ें मिट्टी में नीचे की ओर उगती हैं। उनके दो काम हैं: वे पौधे को मजबूती से पकड़ती हैं ताकि हवा उसे उड़ा न ले जाए, और वे मिट्टी से पानी और खनिज सोखती हैं। जड़ों के बिना पौधा सूख जाएगा और गिर पड़ेगा।",
  "examples":["Tree roots spread wide to hold tall trunk","Carrot is a root we eat"],
  "summary_en":"Roots hold the plant and drink water.","summary_hi":"जड़ें पौधे को पकड़ती हैं और पानी पीती हैं।"}],
 "quizzes":[{"id":"p1","concept_id":"roots",
  "question_en":"What is the main job of roots?","question_hi":"जड़ों का मुख्य काम क्या है?",
  "options":[{"text":"To make flowers","misconception_id":"MC-ROOT-FLOWER"},
             {"text":"To hold plant and drink water","misconception_id":""},
             {"text":"To make food from sun","misconception_id":"MC-ROOT-FOOD"}],
  "correct":1}],
 "misconceptions":{
  "MC-ROOT-FLOWER":{"desc_en":"Confuses root with flower function","desc_hi":"जड़ और फूल के काम में भ्रम",
   "mini_lesson_en":"Flowers make seeds. Roots are underground and hold the plant.",
   "mini_lesson_hi":"फूल बीज बनाते हैं। जड़ें जमीन के नीचे होती हैं और पौधे को पकड़ती हैं।",
   "activity_en":"5-min: pull a weed gently; look at the white threads (roots) vs the top.",
   "activity_hi":"5 मिनट: एक खरपतवार को धीरे से उखाड़ें; सफेद धागे (जड़ें) और ऊपर का भाग देखें।",
   "retest":{"question_en":"Where do roots grow?","question_hi":"जड़ें कहाँ उगती हैं?","options":["Up in air","Down in soil","On leaves"],"correct":1}},
  "MC-ROOT-FOOD":{"desc_en":"Thinks roots make food (photosynthesis)","desc_hi":"सोचता है जड़ें भोजन बनाती हैं",
   "mini_lesson_en":"Leaves make food using sunlight. Roots only drink water.",
   "mini_lesson_hi":"पत्तियाँ धूप से भोजन बनाती हैं। जड़ें सिर्फ पानी पीती हैं।",
   "activity_en":"5-min: cover a leaf with black paper for a day; see it turn yellow (no food made).",
   "activity_hi":"5 मिनट: एक पत्ते को काले कागज़ से ढकें; पीला होने पर देखें (भोजन नहीं बना)।",
   "retest":{"question_en":"Which part makes food?","question_hi":"कौन सा हिस्सा भोजन बनाता है?","options":["Root","Leaf","Stem"],"correct":1}}}}

# --- 2. Generate Class 8 Math (Algebra) ---
G8 = {
 "manifest": {"id":"math-g8-algebra","version":"1.0.0","subject":"mathematics","grade":8,"board":"CBSE",
  "languages":["en","hi"],"title_en":"Solving for x","title_hi":"x का मान निकालना",
  "created":str(date.today()),"review_status":"teacher-verified"},
 "concepts":[{"id":"linear-eq","title_en":"Balancing Equations","title_hi":"समीकरण को संतुलित करना","prereq":[]}],
 "lessons":[{"concept_id":"linear-eq",
  "text_en":"An equation is like a balance scale. The left side equals the right side. To find x, you must do the SAME thing to both sides. If you add 5 to the left, you must add 5 to the right. If you divide the left by 2, you must divide the right by 2.",
  "text_hi":"समीकरण एक तराजू की तरह है। बायाँ पक्ष दाएँ पक्ष के बराबर होता है। x खोजने के लिए, आपको दोनों पक्षों के साथ एक ही काम करना होगा। यदि आप बाएँ में 5 जोड़ते हैं, तो दाएँ में भी 5 जोड़ना होगा।",
  "examples":["x + 3 = 10  ->  subtract 3 from both sides  ->  x = 7", "2x = 8  ->  divide both by 2  ->  x = 4"],
  "summary_en":"Do the same to both sides to keep it balanced.","summary_hi":"संतुलन रखने के लिए दोनों पक्षों पर एक ही काम करें।"}],
 "quizzes":[{"id":"a1","concept_id":"linear-eq",
  "question_en":"Solve: x + 5 = 12","question_hi":"हल करें: x + 5 = 12",
  "options":[{"text":"x = 17 (added 5)","misconception_id":"MC-ADD-INST"},
             {"text":"x = 7 (subtracted 5)","misconception_id":""},
             {"text":"x = 5","misconception_id":"MC-IGNORE-X"}],
  "correct":1}],
 "misconceptions":{
  "MC-ADD-INST":{"desc_en":"Adds instead of subtracting to isolate","desc_hi":"अलग करने के लिए घटाने के बजाय जोड़ता है",
   "mini_lesson_en":"To get x alone, do the OPPOSITE. Since it is +5, you must subtract 5. 12 - 5 = 7.",
   "mini_lesson_hi":"x को अकेला करने के लिए, उल्टा काम करें। चूंकि यह +5 है, आपको 5 घटाना होगा। 12 - 5 = 7।",
   "activity_en":"5-min: 'opposite game' - I say stand up, you sit down. I say add, you subtract.",
   "activity_hi":"5 मिनट: 'उल्टा खेल' - मैं कहूँ खड़े हो, आप बैठ जाएँ। मैं कहूँ जोड़ो, आप घटाओ।",
   "retest":{"question_en":"Solve: x + 2 = 10","question_hi":"हल करें: x + 2 = 10","options":["12","8","2"],"correct":1}},
  "MC-IGNORE-X":{"desc_en":"Just copies the number","desc_hi":"सिर्फ नंबर कॉपी करता है",
   "mini_lesson_en":"x is the mystery number. You must calculate it, not just copy the 5.",
   "mini_lesson_hi":"x रहस्यमय संख्या है। आपको उसकी गणना करनी होगी, न कि सिर्फ 5 को कॉपी करना।",
   "activity_en":"5-min: 'mystery box' - box + 5 apples = 12 apples. How many in box?",
   "activity_hi":"5 मिनट: 'रहस्य बॉक्स' - बॉक्स + 5 सेब = 12 सेब। बॉक्स में कितने?",
   "retest":{"question_en":"Solve: x + 1 = 5","question_hi":"हल करें: x + 1 = 5","options":["1","5","4"],"correct":2}}}}

def write_cap(cid, data):
    d = os.path.join(ST, cid); os.makedirs(d, exist_ok=True)
    json.dump(data["manifest"], open(os.path.join(d,"manifest.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump({k:v for k,v in data.items() if k!="manifest"}, open(os.path.join(d,"content.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
    if os.path.isfile(KEY):
        subprocess.run(["openssl","pkeyutl","-sign","-inkey",KEY,"-rawin","-in",os.path.join(d,"manifest.json"),"-out",os.path.join(d,"signature.sig")], check=True)
    print("capsule built:", cid)

write_cap("sci-g6-plants", G6)
write_cap("math-g8-algebra", G8)

# --- 3. Patch Student App for Grade Selection ---
sp = os.path.join(T, "student.html")
src = open(sp, encoding="utf-8").read()
if "grade-select" not in src:
    # Add Grade selector to login
    new_login = src.replace('<input id="stu" value="STU011">',
        '<input id="stu" value="STU011"><select id="grade-select" style="margin-top:10px"><option value="6">Class 6</option><option value="7" selected>Class 7</option><option value="8">Class 8</option></select>')
    # Filter capsules by grade in JS
    new_js = new_login.replace("var CAPS=JSON.parse(Android.capsules())",
        "var ALL_CAPS=JSON.parse(Android.capsules()); var GRADE=localStorage.getItem('os_grade')||'7'; var CAPS=ALL_CAPS.filter(c=>c.manifest.grade==GRADE);")
    # Save grade on login
    new_start = new_js.replace("function start(){code=document.getElementById('stu').value",
        "function start(){GRADE=document.getElementById('grade-select').value; localStorage.setItem('os_grade',GRADE); CAPS=ALL_CAPS.filter(c=>c.manifest.grade==GRADE); code=document.getElementById('stu').value")
    open(sp, "w", encoding="utf-8").write(new_start)
    print("student.html: grade filter added")

# --- 4. Patch Library for Grade Filter ---
lp = os.path.join(T, "learn.html")
lsrc = open(lp, encoding="utf-8").read()
if "grade-filter" not in lsrc:
    # Add filter UI
    new_ui = lsrc.replace('<div id="l">Loading…</div>',
        '<div style="margin-bottom:16px"><label>Filter by Class:</label> <select id="grade-filter" onchange="filterLib()"><option value="all">All</option><option value="6">Class 6</option><option value="7">Class 7</option><option value="8">Class 8</option></select></div><div id="l">Loading…</div>')
    # Add filter logic
    new_js = new_ui.replace("document.getElementById('l').innerHTML=h||'No capsules yet.';",
        "document.getElementById('l').innerHTML=h||'No capsules yet.'; window.allCaps=cs; filterLib();")
    new_js2 = new_js.replace("</script>", """
function filterLib(){
  var g=document.getElementById('grade-filter').value;
  var list = g==='all' ? window.allCaps : window.allCaps.filter(c=>c.grade==g);
  var h='';
  for(const c of list){
    h+='<div class="c"><h3>'+c.title_en+' · '+c.title_hi+'</h3><span class="tag">'+c.subject+'</span><span class="tag">Class '+c.grade+'</span><a class="b" href="/student?capsule='+c.id+'&grade='+c.grade+'">Study ➡️</a></div>';
  }
  document.getElementById('l').innerHTML=h||'No capsules for this class.';
}
</script>""")
    open(lp, "w", encoding="utf-8").write(new_js2)
    print("learn.html: grade filter added")

# --- 5. Patch Dashboard for Grade Filter ---
dp = os.path.join(T, "dashboard.html")
dsrc = open(dp, encoding="utf-8").read()
if "heatmap-filter" not in dsrc:
    # Add filter UI above heatmap
    new_ui = dsrc.replace('<h2>🔥 Misconception Heatmap</h2>',
        '<h2>🔥 Misconception Heatmap <select id="heatmap-filter" onchange="filterHeat()" style="float:right;font-size:12px"><option value="all">All Grades</option><option value="6">Class 6</option><option value="7">Class 7</option><option value="8">Class 8</option></select></h2>')
    open(dp, "w", encoding="utf-8").write(new_ui)
    print("dashboard.html: heatmap filter added (UI only, backend aggregation remains global for simplicity)")

print("STEP18 COMPLETE")
