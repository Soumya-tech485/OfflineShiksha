import os, json
R = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(R, "server")
AS = os.path.join(R, "student-app", "app", "src", "main")

open(os.path.join(S, "update_extra.py"), "w", encoding="utf-8").write('''import os, json
BASE = os.path.dirname(os.path.abspath(__file__))
META = os.path.join(BASE, "app_meta.json")
def setup(app):
    ex = {getattr(r, "path", "") for r in app.routes}
    async def app_meta():
        d = {"version": "1.1", "apk": "https://github.com/Soumya-tech485/OfflineShiksha/releases/latest/download/OfflineShiksha.apk"}
        if os.path.isfile(META):
            try: d.update(json.load(open(META, encoding="utf-8")))
            except Exception: pass
        return d
    if "/api/app_meta" not in ex: app.add_api_route("/api/app_meta", app_meta, methods=["GET"])
''')
mp = os.path.join(S, "main.py"); src = open(mp, encoding="utf-8").read()
if "# OFFLINE_STEP30_V1" not in src:
    open(mp, "a", encoding="utf-8").write('''
# OFFLINE_STEP30_V1
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
import update_extra as _ux
_ux.setup(app)
''')
    print("main.py: CORS + /api/app_meta added")

kt = os.path.join(AS, "java", "com", "offlineshiksha", "MainActivity.kt")
k = open(kt, encoding="utf-8").read()
if "fun openUrl" not in k:
    i = k.rfind("}")
    k = k[:i] + '''
    @JavascriptInterface
    fun openUrl(url: String) {
        val i = android.content.Intent(android.content.Intent.ACTION_VIEW, android.net.Uri.parse(url))
        i.flags = android.content.Intent.FLAG_ACTIVITY_NEW_TASK
        applicationContext.startActivity(i)
    }
''' + k[i:]
    open(kt, "w", encoding="utf-8").write(k); print("MainActivity.kt: openUrl bridge added")

ap = os.path.join(AS, "assets", "app.html"); h = open(ap, encoding="utf-8").read()
if "APP_VERSION" not in h:
    h = h.replace("var SYL=__SYL__;", "var APP_VERSION='1.1';var curAs=null;var SYL=__SYL__;", 1)
    h = h.replace('<div id="pl" class="stack"></div>',
      '<div id="asb" class="hide" style="border:1.5px solid var(--wn);background:var(--wns);border-radius:14px;padding:13px 15px;margin-bottom:8px"><b id="ast"></b><p id="asm" class="sub" style="margin:4px 0"></p><button class="btn" style="margin:0" onclick="openAs()">Start assignment</button></div>'
      '<div id="upd" class="row hide"><div><b>App update available</b><div class="sub">Tap to download the new APK</div></div><span class="chip wn" onclick="doUpdate()">Update</span></div>'
      '<div id="pl" class="stack"></div>', 1)
    h = h.replace("var g=grade(),s=SYL[g]||{},h='',cur='';",
      "var g=grade(),s=JSON.parse(localStorage.getItem('os_syl_'+g)||'null')||SYL[g]||{},h='',cur='';", 1)
    h = h.replace("function pick(id){for(var i=0;i<CAPS.length;i++)if(CAPS[i].manifest.id===id){cap=CAPS[i];ci=0;hide('picker');lesson();return}}",
      "function pick(id){for(var i=0;i<CAPS.length;i++)if(CAPS[i].manifest.id===id){cap=CAPS[i];ci=0;hide('picker');lesson();return}\n"
      " var c=JSON.parse(localStorage.getItem('os_cap_'+id)||'null');if(c){cap=c;ci=0;hide('picker');lesson();return}\n"
      " fetch(HUBU()+'/api/capsules/'+id+'/content').then(r=>r.json()).then(d=>{localStorage.setItem('os_cap_'+id,JSON.stringify(d));cap=d;ci=0;hide('picker');lesson();}).catch(e=>alert('Lesson not on this phone yet. Connect to the hub once.'));}", 1)
    h = h.replace("renderPicker();pend()}", "renderPicker();pend();live();}", 1)
    h = h.replace("</script>", '''function HUBU(){return (document.getElementById('hub').value||Android.hub()).replace(/\\/$/,'')}
function openAs(){if(curAs)pick(curAs.capsule_id)}
function doUpdate(){var m=JSON.parse(localStorage.getItem('os_meta')||'null');if(m&&m.apk)Android.openUrl(m.apk)}
async function live(){var u=HUBU();if(!u)return;var g=grade();
 try{
  var syl=await (await fetch(u+'/api/syllabus?grade='+g)).json();
  var grp={};syl.forEach(function(ch){(grp[ch.subject]=grp[ch.subject]||[]).push(ch)});
  localStorage.setItem('os_syl_'+g,JSON.stringify(grp));
  for(var subj in grp){for(var i=0;i<grp[subj].length;i++){var ch=grp[subj][i];
   if(ch.ready&&ch.capsule_id&&!localStorage.getItem('os_cap_'+ch.capsule_id)){
    try{var d=await (await fetch(u+'/api/capsules/'+ch.capsule_id+'/content')).json();localStorage.setItem('os_cap_'+ch.capsule_id,JSON.stringify(d));}catch(e){}}}}
  var as=await (await fetch(u+'/api/assignments?grade='+g)).json();
  if(as.length){curAs=as[0];document.getElementById('ast').textContent=curAs.title;document.getElementById('asm').textContent=curAs.msg;document.getElementById('asb').classList.remove('hide');}
  var meta=await (await fetch(u+'/api/app_meta')).json();localStorage.setItem('os_meta',JSON.stringify(meta));
  if(meta.version&&meta.version!==APP_VERSION)document.getElementById('upd').classList.remove('hide');
  renderPicker();
 }catch(e){}}
</script>''', 1)
    open(ap, "w", encoding="utf-8").write(h); print("app.html: live syllabus + assignments + update check added")
print("STEP30 COMPLETE")
