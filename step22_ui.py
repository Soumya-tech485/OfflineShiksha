import os
R = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(R, "server")
ST = os.path.join(S, "static"); T = os.path.join(S, "templates")

open(os.path.join(ST, "ui.js"), "w", encoding="utf-8").write(r'''(function(){
var d=document,r=d.documentElement;
var pref=localStorage.getItem("os-theme")||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light");
r.setAttribute("data-theme",pref);
function meta(){var m=d.querySelector('meta[name=theme-color]');if(m)m.setAttribute("content",pref==="dark"?"#0a0e1c":"#4f46e5");}
meta();
var path=location.pathname;
var STUDENT=["/student","/learn","/me"];
var TEACHER=["/","/review","/author","/delta","/bench","/export"];
var isStudent=STUDENT.indexOf(path)>=0;
var isTeacher=TEACHER.indexOf(path)>=0;
var NAV=isStudent?[["/student","Home"],["/learn","Library"],["/me","My progress"]]
 :[["/","Dashboard"],["/review","Review"],["/author","Author"],["/delta","Updates"],["/bench","Device Lab"],["/learn","Library"]];
if(!d.getElementById("ui-topbar")){
 var nav=NAV.map(function(x){return '<a href="'+x[0]+'"'+(path===x[0]?' class="active"':'')+'>'+x[1]+"</a>";}).join("");
 var b=d.createElement("header");b.id="ui-topbar";b.className="ui-topbar";
 b.innerHTML='<span class="ui-brand"><span class="ui-logo"><svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"><path d="M2 4h7a3 3 0 0 1 3 3v13a2 2 0 0 0-2-2H2z"/><path d="M22 4h-7a3 3 0 0 0-3 3v13a2 2 0 0 1 2-2h8z"/></svg></span>OfflineShiksha</span><nav class="ui-nav">'+nav+'</nav><span class="ui-dot" id="ui-net" title="online"></span><button class="ui-btn" id="ui-theme" aria-label="Toggle theme"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>';
 d.body.prepend(b);
 d.getElementById("ui-theme").onclick=function(){pref=(r.getAttribute("data-theme")==="dark")?"light":"dark";r.setAttribute("data-theme",pref);localStorage.setItem("os-theme",pref);meta();};
 var dot=d.getElementById("ui-net");
 function net(){var on=navigator.onLine;dot.className="ui-dot"+(on?"":" off");dot.title=on?"online":"offline";}
 addEventListener("online",net);addEventListener("offline",net);net();
}
/* teacher gate: student never sees teacher pages without PIN */
if(isTeacher && sessionStorage.getItem("os_teacher_ok")!=="1"){
 var st=d.createElement("style");
 st.textContent=".ui-gate{position:fixed;inset:0;background:rgba(8,10,20,.72);backdrop-filter:blur(6px);z-index:999;display:grid;place-items:center}.ui-gate .box{background:var(--sf,#fff);border:1px solid var(--ln,#e6e8f0);border-radius:20px;padding:28px;max-width:340px;width:90%;box-shadow:0 30px 60px -30px rgba(0,0,0,.5);text-align:center}.ui-gate h2{margin:0 0 6px}.ui-gate p{color:var(--mu,#667085);font-size:13.5px;margin:0 0 16px}.ui-gate input{width:100%;margin-bottom:12px}.ui-gate .err{color:#dc2653;font-size:13px;min-height:18px}";
 d.head.appendChild(st);
 var g=d.createElement("div");g.className="ui-gate";
 g.innerHTML='<div class="box"><h2>Teacher area</h2><p>This device is a teacher hub. Enter the hub PIN to continue.<br>Default PIN: 1234</p><input id="ui-pin" type="password" inputmode="numeric" placeholder="PIN"><button class="btn" id="ui-go" style="width:100%">Unlock</button><div class="err" id="ui-err"></div></div>';
 d.body.appendChild(g);
 var go=function(){
  var fd=new FormData();fd.append("p",d.getElementById("ui-pin").value);
  fetch("/api/teacher_login",{method:"POST",body:fd}).then(function(r){
   if(r.ok){sessionStorage.setItem("os_teacher_ok","1");g.remove();}
   else{d.getElementById("ui-err").textContent="Wrong PIN. Try again.";}
  }).catch(function(){d.getElementById("ui-err").textContent="Hub unreachable.";});
 };
 d.getElementById("ui-go").onclick=go;
 d.getElementById("ui-pin").onkeydown=function(e){if(e.key==="Enter")go();};
}
window.uiToast=function(m){var t=d.createElement("div");t.className="ui-toast";t.textContent=m;d.body.appendChild(t);setTimeout(function(){t.remove();},3000);};
requestAnimationFrame(function(){d.body.classList.add("ui-ready");});
})();
''')

sp = os.path.join(T, "student.html"); s = open(sp, encoding="utf-8").read()
if "async function renderPicker()" not in s:
    a = s.find("function renderPicker(){"); b = s.find("async function fetchAs")
    if a > 0 and b > a:
        new = '''async function renderPicker(){
 var g=grade();var syl=[];try{syl=await (await fetch('/api/syllabus?grade='+g)).json();}catch(e){syl=[];}
 var h='',cur='';
 syl.forEach(function(ch){
  if(ch.subject!==cur){cur=ch.subject;h+='<div class="sub" style="margin:12px 0 6px;text-transform:uppercase;letter-spacing:.07em;font-weight:800">'+cur+'</div>';}
  if(ch.ready){h+='<button class="row" onclick="pick(\\''+ch.capsule_id+'\\')"><div><b>'+ch.num+'. '+ch.title_en+'</b> · '+ch.title_hi+'<div class="sub">'+ch.concepts+' concept(s) · ready to study</div></div><span class="chip ok" style="margin-left:auto">Open</span></button>';}
  else{h+='<button class="row" onclick="req(\\''+ch.id+'\\',\\''+ch.title_en.replace(/'/g,"")+'\\')"><div><b>'+ch.num+'. '+ch.title_en+'</b> · '+ch.title_hi+'<div class="sub">in preparation</div></div><span class="chip wn" style="margin-left:auto">Request</span></button>';}
 });
 document.getElementById('pick-list').innerHTML=h||'<p class="empty">No syllabus for this class yet.</p>';
}
function req(cid,title){queue('/api/request',{student_code:code,grade:grade(),chapter:cid,title:title});flush();uiToast('Request sent to teacher: '+title);}
'''
        s = s[:a] + new + s[b:]; open(sp, "w", encoding="utf-8").write(s); print("student.html: syllabus picker wired")
if "/api/ask_global" not in s:
    s = s.replace("fetch('/api/ask',", "fetch('/api/ask_global',").replace("fd.append('subject',cap.manifest.subject);", "fd.append('subject',cap.manifest.subject);fd.append('grade',grade());")
    open(sp, "w", encoding="utf-8").write(s); print("student.html: AI now uses whole-class knowledge base")

lp = os.path.join(T, "learn.html"); l = open(lp, encoding="utf-8").read()
if "os_grade" not in l:
    l = l.replace("async function load(){ALL=await (await fetch('/api/capsules')).json();render();}",
      "async function load(){var sg=localStorage.getItem('os_grade');if(sg)document.getElementById('gf').value=sg;ALL=await (await fetch('/api/capsules')).json();render();}")
    open(lp, "w", encoding="utf-8").write(l); print("learn.html: defaults to the student's own class")

dp = os.path.join(T, "dashboard.html"); dd = open(dp, encoding="utf-8").read()
if "Content requests" not in dd:
    card = '''<div class="card plain"><h2>Content requests from students</h2><div id="reqs"><p class="empty">Loading…</p></div></div>
'''
    dd = dd.replace('<div class="card plain"><h2>Content trust</h2>', card + '<div class="card plain"><h2>Content trust</h2>', 1)
    dd = dd.replace('</body>', '''<script>
(async()=>{try{const r=await (await fetch('/api/requests')).json();
document.getElementById('reqs').innerHTML=r.length?('<table><tr><th>Chapter</th><th>Class</th><th>Asks</th></tr>'+r.map(x=>'<tr><td>'+x.title+'</td><td>'+x.grade+'</td><td><b>'+x.count+'</b></td></tr>').join('')+'</table>'):'<p class="empty">No requests yet.</p>';}catch(e){}})();
</script></body>''', 1)
    open(dp, "w", encoding="utf-8").write(dd); print("dashboard.html: content-requests card added")
print("STEP22 UI COMPLETE")
