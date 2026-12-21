import os, json
R = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(R, "android_app"); SRC = os.path.join(A, "app", "src", "main")
J = os.path.join(SRC, "java", "com", "offlineshiksha"); AS = os.path.join(SRC, "assets")
SC = os.path.join(R, "scripts")
for d in (J, AS, SC, os.path.join(SRC, "res", "values")): os.makedirs(d, exist_ok=True)
def put(p, t): open(p, "w", encoding="utf-8").write(t)

put(os.path.join(A, "settings.gradle.kts"), '''pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement { repositories { google(); mavenCentral() } }
rootProject.name = "OfflineShiksha"
include(":app")
''')
put(os.path.join(A, "build.gradle.kts"), '''plugins {
    id("com.android.application") version "8.5.2" apply false
    kotlin("android") version "1.9.24" apply false
}
''')
put(os.path.join(A, "gradle.properties"), "org.gradle.jvmargs=-Xmx2048m\norg.gradle.parallel=true\n")
put(os.path.join(A, "app", "build.gradle.kts"), '''plugins { id("com.android.application"); kotlin("android") }
android {
    namespace = "com.offlineshiksha"
    compileSdk = 34
    defaultConfig { applicationId = "com.offlineshiksha"; minSdk = 26; targetSdk = 34; versionCode = 1; versionName = "1.0" }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = "17" }
    buildTypes { getByName("release") { isMinifyEnabled = false } }
}
dependencies { }
''')
put(os.path.join(SRC, "AndroidManifest.xml"), '''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.INTERNET"/>
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE"/>
    <application android:label="OfflineShiksha" android:usesCleartextTraffic="true"
        android:allowBackup="true" android:theme="@android:style/Theme.Material.Light.NoActionBar">
        <activity android:name=".MainActivity" android:exported="true"
            android:configChanges="orientation|screenSize|keyboardHidden">
            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>
        </activity>
    </application>
</manifest>
''')
put(os.path.join(J, "MainActivity.kt"), '''package com.offlineshiksha

import android.annotation.SuppressLint
import android.app.Activity
import android.content.Context
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.WebView
import android.webkit.WebViewClient
import org.json.JSONArray
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder

class MainActivity : Activity() {
    private lateinit var web: WebView
    private val prefs by lazy { getSharedPreferences("os", Context.MODE_PRIVATE) }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(s: Bundle?) {
        super.onCreate(s)
        web = WebView(this)
        web.settings.javaScriptEnabled = true
        web.settings.domStorageEnabled = true
        web.webViewClient = WebViewClient()
        web.addJavascriptInterface(Bridge(), "Android")
        setContentView(web)
        web.loadUrl("file:///android_asset/app.html")
    }

    inner class Bridge {
        @JavascriptInterface fun capsules(): String =
            assets.open("capsules.json").bufferedReader().use { it.readText() }

        @JavascriptInterface fun hub(): String = prefs.getString("hub", "http://192.168.1.10:8000") ?: ""
        @JavascriptInterface fun setHub(u: String) { prefs.edit().putString("hub", u).apply() }
        @JavascriptInterface fun student(): String = prefs.getString("code", "STU011") ?: "STU011"
        @JavascriptInterface fun setStudent(c: String) { prefs.edit().putString("code", c).apply() }

        @JavascriptInterface fun queue(payload: String) {
            val a = JSONArray(prefs.getString("q", "[]"))
            a.put(payload); prefs.edit().putString("q", a.toString()).apply()
        }
        @JavascriptInterface fun pending(): Int = JSONArray(prefs.getString("q", "[]")).length()

        @JavascriptInterface fun sync(): String {
            val a = JSONArray(prefs.getString("q", "[]"))
            if (a.length() == 0) return "Nothing to sync"
            val left = JSONArray(); var sent = 0
            for (i in 0 until a.length()) {
                val item = a.getJSONObject(i)
                try { post(hub() + item.getString("path"), item.getJSONObject("data")); sent++ }
                catch (e: Exception) { left.put(item) }
            }
            prefs.edit().putString("q", left.toString()).apply()
            return "Synced " + sent + ", " + left.length() + " pending"
        }

        @JavascriptInterface fun ask(question: String, capsule: String, subject: String): String {
            return try {
                val d = org.json.JSONObject()
                d.put("question", question); d.put("capsule_id", capsule); d.put("subject", subject)
                val r = post(hub() + "/api/ask", d)
                org.json.JSONObject(r).optString("answer", "No answer")
            } catch (e: Exception) { "AI needs the teacher hub. Lessons and quizzes still work offline." }
        }

        private fun post(url: String, data: org.json.JSONObject): String {
            val sb = StringBuilder()
            for (k in data.keys()) {
                if (sb.isNotEmpty()) sb.append("&")
                sb.append(URLEncoder.encode(k, "UTF-8")).append("=")
                    .append(URLEncoder.encode(data.get(k).toString(), "UTF-8"))
            }
            val c = URL(url).openConnection() as HttpURLConnection
            c.requestMethod = "POST"; c.connectTimeout = 8000; c.readTimeout = 120000
            c.doOutput = true
            c.setRequestProperty("Content-Type", "application/x-www-form-urlencoded")
            c.outputStream.use { it.write(sb.toString().toByteArray()) }
            return c.inputStream.bufferedReader().use { it.readText() }
        }
    }
}
''')

store = os.path.join(R, "server", "capsules_store")
out = []
if os.path.isdir(store):
    for cid in sorted(os.listdir(store)):
        mp = os.path.join(store, cid, "manifest.json"); cp = os.path.join(store, cid, "content.json")
        if os.path.isfile(mp) and os.path.isfile(cp):
            m = json.load(open(mp, encoding="utf-8")); c = json.load(open(cp, encoding="utf-8"))
            out.append(dict(manifest=m, **c))
put(os.path.join(AS, "capsules.json"), json.dumps(out, ensure_ascii=False))
print("bundled capsules into APK assets:", [c["manifest"]["id"] for c in out])

put(os.path.join(AS, "app.html"), '''<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body{font-family:system-ui,sans-serif;background:#f8fafc;color:#0f172a;margin:0;padding:14px;max-width:640px;margin:auto}
.card{background:#fff;border-radius:14px;padding:16px;margin-bottom:12px;box-shadow:0 2px 6px rgba(0,0,0,.06)}
h1{color:#2563eb;font-size:22px;margin:0 0 6px}h2{font-size:17px;margin:0 0 8px}
.btn{display:block;width:100%;padding:13px;border:none;border-radius:11px;font-size:16px;font-weight:600;margin-top:8px;background:#2563eb;color:#fff}
.sec{background:#e2e8f0;color:#334155}.opt{border:2px solid #e2e8f0;padding:13px;border-radius:10px;margin-bottom:8px;font-size:16px}
.sel{border-color:#2563eb;background:#dbeafe;font-weight:600}.hide{display:none}
.mc{background:#fef2f2;border-left:4px solid #dc2626;padding:13px;border-radius:8px;margin-top:12px}
.ok{background:#f0fdf4;border-left:4px solid #16a34a;padding:13px;border-radius:8px;margin-top:12px}
.row{display:flex;gap:8px}.row>button{flex:1;padding:9px;border-radius:8px;border:1px solid #cbd5e1;background:#fff;font-weight:600}
.row>button.on{background:#2563eb;color:#fff}input,textarea{width:100%;padding:11px;border:1px solid #cbd5e1;border-radius:8px;box-sizing:border-box;font-size:15px;font-family:inherit}
.pill{font-size:12px;background:#dcfce7;color:#166534;padding:3px 9px;border-radius:12px}
</style></head><body>
<div class="card"><h1>📖 OfflineShiksha</h1><span class="pill" id="st">offline-ready</span>
<div class="row" style="margin-top:10px"><button id="ben" class="on" onclick="lang='en';paint()">English</button><button id="bhi" onclick="lang='hi';paint()">हिंदी</button></div></div>
<div class="card" id="pick"></div>
<div class="card hide" id="lesson"><h2 id="lt"></h2><p id="lx" style="line-height:1.6"></p><button class="btn" onclick="startQuiz()">Start Quiz 📝</button></div>
<div class="card hide" id="quiz"><h2 id="qq"></h2><div id="qo"></div><button class="btn sec hide" id="sub" onclick="check()">Submit</button></div>
<div class="card hide" id="fb"><div id="fbc"></div><button class="btn hide" id="nx" onclick="next()">Next ➡️</button></div>
<div class="card"><h2>🤖 Ask the AI Tutor</h2><textarea id="aq" rows="2" placeholder="Why do we need LCM?"></textarea><button class="btn" onclick="ask()">Ask ✨</button><div id="ar" class="hide" style="margin-top:10px"></div></div>
<div class="card"><h2>🔄 Teacher hub</h2><input id="hub" placeholder="http://192.168.1.10:8000"><input id="code" placeholder="Student code" style="margin-top:8px">
<button class="btn" onclick="save()">Save settings</button><button class="btn sec" onclick="sync()">Sync with teacher</button><div id="sy" style="margin-top:8px;font-size:14px"></div></div>
<script>
var CAPS=JSON.parse(Android.capsules()),lang='en',cap=null,ci=0,cq=null,sel=-1,mode='main',rt=null;
document.getElementById('hub').value=Android.hub();document.getElementById('code').value=Android.student();
function pend(){document.getElementById('st').textContent=Android.pending()+' pending · offline-ready';}
function save(){Android.setHub(document.getElementById('hub').value);Android.setStudent(document.getElementById('code').value);document.getElementById('sy').textContent='Saved ✅';}
function sync(){document.getElementById('sy').textContent=Android.sync();pend();}
function paint(){document.getElementById('ben').className=lang==='en'?'on':'';document.getElementById('bhi').className=lang==='hi'?'on':'';
 var h='<h2>📚 Capsules</h2>';for(var i=0;i<CAPS.length;i++){var c=CAPS[i];h+='<div class="opt" onclick="open_('+i+')">'+c.manifest['title_'+lang]+' <small>· '+c.manifest.subject+'</small></div>';}
 document.getElementById('pick').innerHTML=h;if(cap)lesson();}
function open_(i){cap=CAPS[i];ci=0;document.getElementById('pick').classList.add('hide');lesson();}
function show(id){document.getElementById(id).classList.remove('hide')}function hide(id){document.getElementById(id).classList.add('hide')}
function lesson(){if(ci>=cap.concepts.length){document.getElementById('lt').textContent='🎉 Capsule complete';document.getElementById('lx').textContent='';show('lesson');hide('quiz');hide('fb');return;}
 var c=cap.concepts[ci],l=null;for(var i=0;i<cap.lessons.length;i++)if(cap.lessons[i].concept_id===c.id)l=cap.lessons[i];
 document.getElementById('lt').textContent=c['title_'+lang];document.getElementById('lx').textContent=l['text_'+lang];
 show('lesson');hide('quiz');hide('fb');}
function startQuiz(){var c=cap.concepts[ci];cq=null;for(var i=0;i<cap.quizzes.length;i++)if(cap.quizzes[i].concept_id===c.id)cq=cap.quizzes[i];
 mode='main';sel=-1;render();hide('lesson');show('quiz');}
function render(){var q=mode==='main'?cq:rt;document.getElementById('qq').textContent=q['question_'+lang];
 var b=document.getElementById('qo');b.innerHTML='';sel=-1;hide('sub');
 for(var i=0;i<q.options.length;i++){(function(i){var o=q.options[i],t=typeof o==='string'?o:o.text;var d=document.createElement('div');
  d.className='opt';d.textContent=t;d.onclick=function(){sel=i;var all=document.querySelectorAll('#qo .opt');
  for(var k=0;k<all.length;k++)all[k].className='opt';d.className='opt sel';show('sub');};b.appendChild(d);})(i);}}
function send(qid,con,ch,ok,mc){Android.queue(JSON.stringify({path:'/api/submit_result',data:{student_code:Android.student(),
 capsule_id:cap.manifest.id,question_id:qid,concept_id:con,chosen:ch,correct:ok?1:0,misconception_id:mc}}));pend();}
function check(){if(sel<0)return;
 if(mode==='main'){var ok=sel===cq.correct,mc=cq.options[sel].misconception_id||'';send(cq.id,cq.concept_id,sel,ok,mc);
  hide('quiz');show('fb');hide('nx');
  if(ok){document.getElementById('fbc').innerHTML='<div class="ok"><b>✅ Correct!</b></div>';show('nx');}
  else{var m=cap.misconceptions[mc];document.getElementById('fbc').innerHTML='<b>❌ Not quite</b><div class="mc"><b>Hint ('+mc+')</b><p>'+m['mini_lesson_'+lang]+'</p></div>';
   if(m.retest){rt=m.retest;mode='retest';render();show('quiz');hide('fb');}}}
 else{var ok2=sel===rt.correct;send(cq.id+'-retest',cq.concept_id,sel,ok2,'');hide('quiz');show('fb');
  document.getElementById('fbc').innerHTML=ok2?'<div class="ok"><b>✅ Re-test passed! Misconception fixed.</b></div>':'<div class="mc"><b>Review again tomorrow.</b></div>';show('nx');mode='main';}}
function next(){ci++;lesson();}
function ask(){var q=document.getElementById('aq').value;if(!q||!cap)return;
 var a=Android.ask(q,cap.manifest.id,cap.manifest.subject);document.getElementById('ar').innerHTML='<b>🤖</b> '+a;show('ar');}
paint();pend();
</script></body></html>''')

put(os.path.join(SC, "fetch.py"), '''import sys, os, urllib.request, zipfile
url, dest = sys.argv[1], sys.argv[2]
z = dest + ".zip"
if not os.path.exists(dest):
    print("downloading", url)
    urllib.request.urlretrieve(url, z)
    print("extracting...")
    with zipfile.ZipFile(z) as f: f.extractall(dest)
    os.remove(z)
print("ready:", dest)
''')

put(os.path.join(R, "build_apk.sh"), '''#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"; AND="$ROOT/android-sdk"; TOOLS="$ROOT/.tools"
mkdir -p "$TOOLS" "$AND"
if ! command -v java >/dev/null 2>&1; then
  echo "Installing JDK 17 (sudo required)..."
  sudo apt-get update && sudo apt-get install -y openjdk-17-jdk
fi
export JAVA_HOME="$(dirname "$(dirname "$(readlink -f "$(which java)")")")"
echo "JAVA_HOME=$JAVA_HOME"
if [ ! -x "$AND/cmdline-tools/latest/bin/sdkmanager" ]; then
  python3 "$ROOT/scripts/fetch.py" https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip "$TOOLS/cmdline"
  mkdir -p "$AND/cmdline-tools"
  rm -rf "$AND/cmdline-tools/latest"
  mv "$TOOLS/cmdline/cmdline-tools" "$AND/cmdline-tools/latest"
fi
export ANDROID_HOME="$AND"; export ANDROID_SDK_ROOT="$AND"
SDKM="$AND/cmdline-tools/latest/bin/sdkmanager"
yes | "$SDKM" --licenses >/dev/null 2>&1 || true
"$SDKM" "platform-tools" "platforms;android-34" "build-tools;34.0.0"
if [ ! -x "$TOOLS/gradle/gradle-8.7/bin/gradle" ]; then
  python3 "$ROOT/scripts/fetch.py" https://services.gradle.org/distributions/gradle-8.7-bin.zip "$TOOLS/gradle"
fi
GRADLE="$TOOLS/gradle/gradle-8.7/bin/gradle"
echo "sdk.dir=$AND" > "$ROOT/android_app/local.properties"
cd "$ROOT/android_app"
"$GRADLE" assembleDebug --no-daemon
mkdir -p "$ROOT/dist"
cp app/build/outputs/apk/debug/app-debug.apk "$ROOT/dist/OfflineShiksha.apk"
echo ""
echo "APK READY: $ROOT/dist/OfflineShiksha.apk"
ls -lh "$ROOT/dist/OfflineShiksha.apk"
''')
os.chmod(os.path.join(R, "build_apk.sh"), 0o755)
print("Android project written to android_app/  |  build with ./build_apk.sh")
print("STEP14 COMPLETE")
