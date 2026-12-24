package com.offlineshiksha.teacher

import android.annotation.SuppressLint
import android.app.Activity
import android.content.Context
import android.os.Bundle
import android.webkit.JavascriptInterface
import android.webkit.WebView
import android.webkit.WebViewClient

class MainActivity : Activity() {
    private lateinit var web: WebView
    private val prefs by lazy { getSharedPreferences("os_teacher", Context.MODE_PRIVATE) }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        web = WebView(this)
        web.settings.javaScriptEnabled = true
        web.settings.domStorageEnabled = true
        web.webViewClient = WebViewClient()
        web.addJavascriptInterface(Bridge(), "AndroidTeacher")
        setContentView(web)
        web.loadUrl("file:///android_asset/app.html")
    }

    inner class Bridge {
        @JavascriptInterface
        fun hub(): String = prefs.getString("hub", "http://192.168.1.10:8000") ?: ""

        @JavascriptInterface
        fun setHub(url: String) {
            prefs.edit().putString("hub", url).apply()
        }
    }
}
