package com.offlineshiksha

import android.annotation.SuppressLint
import android.app.Activity
import android.content.Context
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.WebView
import android.webkit.WebViewClient
import org.json.JSONArray
import org.json.JSONObject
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

    override fun onDestroy() {
        OnDeviceAI.stop()
        super.onDestroy()
    }

    inner class Bridge {
        @JavascriptInterface
        fun capsules(): String = assets.open("capsules.json").bufferedReader().use { it.readText() }

        @JavascriptInterface fun hub(): String = prefs.getString("hub", "http://192.168.1.10:8000") ?: ""
        @JavascriptInterface fun setHub(u: String) { prefs.edit().putString("hub", u).apply() }
        @JavascriptInterface fun student(): String = prefs.getString("code", "STU011") ?: "STU011"
        @JavascriptInterface fun setStudent(c: String) { prefs.edit().putString("code", c).apply() }

        @JavascriptInterface fun queue(payload: String) {
            val a = JSONArray(prefs.getString("q", "[]")); a.put(payload)
            prefs.edit().putString("q", a.toString()).apply()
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
            return "Synced $sent, ${left.length()} pending"
        }

        /** Fallback chain: on-phone 0.5B -> hub 1.5B -> grounded refusal. */
        @JavascriptInterface fun ask(question: String, capsule: String, subject: String): String {
            val grounded = ground(question, capsule)
            if (grounded == null) {
                queue(JSONObject().put("path", "/api/flag").put("data", JSONObject()
                    .put("student_code", student()).put("capsule_id", capsule)
                    .put("item_id", "ai-gap").put("note", "not-sure: $question")).toString())
                return "I couldn't find this in the lesson. Please ask your teacher. (मुझे इस विषय पर जानकारी नहीं मिली।)"
            }
            if (OnDeviceAI.start(this@MainActivity)) {
                val a = OnDeviceAI.ask(grounded)
                if (a != null) return a
            }
            return try {
                val d = JSONObject()
                d.put("question", question); d.put("capsule_id", capsule); d.put("subject", subject)
                JSONObject(post(hub() + "/api/ask", d)).optString("answer", "No answer")
            } catch (e: Exception) {
                "AI needs the teacher hub or a Tier-1 phone model. Lessons and quizzes still work offline."
            }
        }

        /** Retrieve-first grounding on device (doc guardrail 30). */
        private fun ground(q: String, capsuleId: String): String? {
            val all = JSONArray(capsules())
            val qt = q.lowercase().split(Regex("\\W+")).filter { it.length > 2 }.toSet()
            var best: String? = null; var bestScore = 0
            for (i in 0 until all.length()) {
                val c = all.getJSONObject(i)
                if (c.getJSONObject("manifest").optString("id") != capsuleId) continue
                val les = c.getJSONArray("lessons")
                for (j in 0 until les.length()) {
                    val t = les.getJSONObject(j).optString("text_en", "") + " " +
                            les.getJSONObject(j).optString("text_hi", "")
                    val tt = t.lowercase().split(Regex("\\W+")).toSet()
                    val s = qt.count { tt.contains(it) }
                    if (s > bestScore) { bestScore = s; best = t }
                }
            }
            return if (bestScore > 0)
                "Lesson content:\n$best\n\nStudent question: $q\n\nGrounded answer (use ONLY the lesson text; if not there say you are not sure):"
            else null
        }

        private fun post(url: String, data: JSONObject): String {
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

    @JavascriptInterface
    fun openUrl(url: String) {
        val i = android.content.Intent(android.content.Intent.ACTION_VIEW, android.net.Uri.parse(url))
        i.flags = android.content.Intent.FLAG_ACTIVITY_NEW_TASK
        applicationContext.startActivity(i)
    }
}
