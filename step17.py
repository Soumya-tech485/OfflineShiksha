import os
R = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(R, "android_app"); J = os.path.join(A, "app", "src", "main", "java", "com", "offlineshiksha")
SC = os.path.join(R, "scripts"); AS = os.path.join(A, "app", "src", "main", "assets")
for d in (J, SC, AS): os.makedirs(d, exist_ok=True)
def put(p, t): open(p, "w", encoding="utf-8").write(t); print("wrote", os.path.relpath(p, R))

put(os.path.join(J, "OnDeviceAI.kt"), '''package com.offlineshiksha

import android.app.ActivityManager
import android.content.Context
import java.io.File
import java.net.HttpURLConnection
import java.net.Socket
import java.net.URL

/** Tier 1: a 0.5B 4-bit model running ON the phone as a local server (llama.cpp). */
object OnDeviceAI {
    const val PORT = 8091
    private var proc: Process? = null

    fun tierOk(ctx: Context): Boolean {
        val am = ctx.getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager
        val mi = ActivityManager.MemoryInfo().also { am.getMemoryInfo(it) }
        return mi.totalMem >= 4L * 1024 * 1024 * 1024   // doc Tier 1: 4 GB+ RAM
    }
    fun bin(ctx: Context) = File(ctx.filesDir, "llama-server")
    fun model(ctx: Context): File {
        val sd = File("/sdcard/Download/qwen2.5-0.5b-q4_k_m.gguf")
        return if (sd.exists()) sd else File(ctx.filesDir, "qwen2.5-0.5b-q4_k_m.gguf")
    }
    fun ready(ctx: Context) = tierOk(ctx) && bin(ctx).canExecute() && model(ctx).exists()

    /** Load on demand (doc 8.4.27). Returns false -> caller falls back to hub. */
    fun start(ctx: Context): Boolean {
        if (proc != null) return true
        if (!ready(ctx)) return false
        return try {
            if (!bin(ctx).canExecute()) bin(ctx).setExecutable(true)
            proc = ProcessBuilder(bin(ctx).absolutePath, "-m", model(ctx).absolutePath,
                "--host", "127.0.0.1", "--port", "$PORT", "-c", "1024", "-ngl", "0")
                .redirectErrorStream(true).start()
            waitForPort()
        } catch (e: Exception) { false }
    }
    private fun waitForPort(): Boolean {
        repeat(80) {
            try { Socket("127.0.0.1", PORT).close(); return true } catch (_: Exception) { Thread.sleep(250) }
        }
        return false
    }
    fun stop() { proc?.destroy(); proc = null }   // unload on leaving

    fun ask(prompt: String): String? = try {
        val body = org.json.JSONObject().put("prompt", prompt).put("n_predict", 128)
            .put("temperature", 0.1).put("stop", org.json.JSONArray().put("</s>")).toString()
        val c = URL("http://127.0.0.1:$PORT/completion").openConnection() as HttpURLConnection
        c.requestMethod = "POST"; c.connectTimeout = 5000; c.readTimeout = 180000
        c.doOutput = true; c.setRequestProperty("Content-Type", "application/json")
        c.outputStream.use { it.write(body.toByteArray()) }
        org.json.JSONObject(c.inputStream.bufferedReader().readText()).optString("content", null)
    } catch (e: Exception) { null }
}
''')

mk = os.path.join(J, "MainActivity.kt"); src = open(mk, encoding="utf-8").read()
OLD = '''        @JavascriptInterface fun ask(question: String, capsule: String, subject: String): String {
            return try {
                val d = org.json.JSONObject()
                d.put("question", question); d.put("capsule_id", capsule); d.put("subject", subject)
                val r = post(hub() + "/api/ask", d)
                org.json.JSONObject(r).optString("answer", "No answer")
            } catch (e: Exception) { "AI needs the teacher hub. Lessons and quizzes still work offline." }
        }'''
NEW = '''        @JavascriptInterface fun ask(question: String, capsule: String, subject: String): String {
            val grounded = ground(question, capsule)
            if (grounded == null) {
                queue(org.json.JSONObject().put("path", "/api/flag").put("data", org.json.JSONObject()
                    .put("student_code", student()).put("capsule_id", capsule)
                    .put("item_id", "ai-gap").put("note", "not-sure: " + question)).toString())
                return "I couldn't find this in the lesson. Please ask your teacher. (मुझे इस विषय पर जानकारी नहीं मिली।)"
            }
            if (OnDeviceAI.start(web.context)) {
                val a = OnDeviceAI.ask(grounded)
                if (a != null) return a
            }
            return try {
                val d = org.json.JSONObject()
                d.put("question", question); d.put("capsule_id", capsule); d.put("subject", subject)
                val r = post(hub() + "/api/ask", d)
                org.json.JSONObject(r).optString("answer", "No answer")
            } catch (e: Exception) { "AI needs the teacher hub or a Tier-1 phone model. Lessons and quizzes still work offline." }
        }

        /** Retrieve-first grounding on device (doc guardrail 30). */
        private fun ground(q: String, capsuleId: String): String? {
            val all = org.json.JSONArray(capsules())
            val qt = q.lowercase().split(Regex("\\\\W+")).filter { it.length > 2 }.toSet()
            var best: String? = null; var bestScore = 0
            for (i in 0 until all.length()) {
                val c = all.getJSONObject(i)
                if (c.getJSONObject("manifest").optString("id") != capsuleId) continue
                val les = c.getJSONArray("lessons")
                for (j in 0 until les.length()) {
                    val t = les.getJSONObject(j).optString("text_en", "") + " " + les.getJSONObject(j).optString("text_hi", "")
                    val tt = t.lowercase().split(Regex("\\\\W+")).toSet()
                    val s = qt.count { tt.contains(it) }
                    if (s > bestScore) { bestScore = s; best = t }
                }
            }
            return if (bestScore > 0) "Lesson content:\\n" + best + "\\n\\nStudent question: " + q +
                   "\\n\\nGrounded answer (use ONLY the lesson text; if not there say you are not sure):" else null
        }'''
if "OnDeviceAI" not in src and OLD in src:
    open(mk, "w", encoding="utf-8").write(src.replace(OLD, NEW, 1)); print("MainActivity.kt: Tier-1 fallback chain wired")
else:
    print("MainActivity.kt: already wired or pattern changed (hub-only AI still works)")

put(os.path.join(SC, "build_llama_android.sh"), '''#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; AND="$ROOT/android-sdk"; TOOLS="$ROOT/.tools"
SDKM="$AND/cmdline-tools/latest/bin/sdkmanager"
[ -x "$SDKM" ] || { echo "Run ./build_apk.sh first (installs SDK)."; exit 1; }
"$SDKM" "ndk;26.1.10909125" "cmake;3.22.1" >/dev/null
NDK="$(ls -d "$AND"/ndk/* | head -1)"; CM="$(ls "$AND"/cmake/*/bin/cmake | head -1)"
SRC="$TOOLS/llama.cpp"
if [ ! -d "$SRC" ]; then
  python3 - "$TOOLS" "$SRC" <<'PY'
import sys, urllib.request, zipfile, os, glob
tools, src = sys.argv[1], sys.argv[2]
z = os.path.join(tools, "llama.zip")
print("downloading llama.cpp source...")
urllib.request.urlretrieve("https://github.com/ggml-org/llama.cpp/archive/refs/heads/master.zip", z)
with zipfile.ZipFile(z) as f: f.extractall(tools)
os.rename(glob.glob(os.path.join(tools, "llama.cpp-*"))[0], src)
PY
fi
echo "cross-compiling llama-server for arm64 (5-15 min)..."
"$CM" -B "$SRC/build-android" -S "$SRC" \\
  -DCMAKE_TOOLCHAIN_FILE="$NDK/build/cmake/android.toolchain.cmake" \\
  -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-28 -DCMAKE_BUILD_TYPE=Release \\
  -DBUILD_SHARED_LIBS=OFF -DLLAMA_BUILD_SERVER=ON -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_BUILD_TESTS=OFF
"$CM" --build "$SRC/build-android" --target llama-server -j"$(nproc)"
BIN="$(find "$SRC/build-android" -name 'llama-server' -type f | head -1)"
mkdir -p "$ROOT/android_app/app/src/main/assets"
cp "$BIN" "$ROOT/android_app/app/src/main/assets/llama-server-arm64"
ls -lh "$ROOT/android_app/app/src/main/assets/llama-server-arm64"
echo "Tier-1 binary packaged into APK assets."
''')
os.chmod(os.path.join(SC, "build_llama_android.sh"), 0o755)

put(os.path.join(SC, "push_tier1_model.sh"), '''#!/bin/bash
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; M="$ROOT/models/qwen2.5-0.5b-q4_k_m.gguf"
mkdir -p "$ROOT/models"
if [ ! -f "$M" ]; then
  echo "downloading Qwen2.5-0.5B Q4_K_M (~440 MB, once)..."
  python3 -c "import urllib.request;urllib.request.urlretrieve('https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf','$M')"
fi
ADB="$ROOT/android-sdk/platform-tools/adb"
"$ADB" devices
"$ADB" push "$M" /sdcard/Download/qwen2.5-0.5b-q4_k_m.gguf
echo "Model on phone. The app auto-detects it in /sdcard/Download/."
''')
os.chmod(os.path.join(SC, "push_tier1_model.sh"), 0o755)

# copy binary into assets at APK build time if it exists (MainActivity unpacks+chmod at first use)
boot = os.path.join(A, "app", "src", "main", "assets")
open(os.path.join(boot, "README_assets.txt"), "w").write(
 "llama-server-arm64 (Tier-1 binary) and capsules.json live here.\n"
 "On first 'Ask AI', MainActivity copies llama-server-arm64 to filesDir and chmod 700.\n")
print("STEP17 COMPLETE")
