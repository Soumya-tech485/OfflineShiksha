package com.offlineshiksha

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
