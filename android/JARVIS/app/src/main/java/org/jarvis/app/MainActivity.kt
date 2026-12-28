package org.jarvis.app

import android.os.Bundle
import android.view.ViewGroup
import android.webkit.WebView
import android.webkit.WebViewClient
import android.webkit.WebResourceRequest
import android.widget.*
import androidx.appcompat.app.AppCompatActivity
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey
import com.journeyapps.barcodescanner.ScanContract
import com.journeyapps.barcodescanner.ScanOptions
import okhttp3.*
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.net.URI
import java.util.concurrent.TimeUnit
import androidx.work.WorkManager

class MainActivity : AppCompatActivity() {
    private val http = OkHttpClient.Builder().callTimeout(20, TimeUnit.SECONDS).build()
    private val jsonType = "application/json; charset=utf-8".toMediaType()
    private lateinit var prefs: android.content.SharedPreferences
    private lateinit var root: LinearLayout
    private var web: WebView? = null
    private val scanner = registerForActivityResult(ScanContract()) { result ->
        val raw = result.contents ?: return@registerForActivityResult
        try { val data = JSONObject(raw); require(data.optString("type") == "jarvis-pair-v1")
            pair(data.getString("server_url"), data.getString("code"), "Android")
        } catch (_: Exception) { toast("QR Code JARVIS inválido.") }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val master = MasterKey.Builder(this).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build()
        prefs = EncryptedSharedPreferences.create(this, "jarvis_secure", master,
            EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
            EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM)
        SyncWorker.schedule(this)
        if (android.os.Build.VERSION.SDK_INT >= 33 && checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED) {
            requestPermissions(arrayOf(android.Manifest.permission.POST_NOTIFICATIONS), 745)
        }
        val savedUrl = prefs.getString("server_url", "") ?: ""
        val savedToken = prefs.getString("session_token", "") ?: ""
        if (savedUrl.isNotBlank() && savedToken.isNotBlank()) openJarvis(savedUrl, savedToken) else showSetup()
    }

    private fun showSetup() {
        root = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(36, 48, 36, 24); setBackgroundColor(0xFF071525.toInt()) }
        fun label(t: String) { root.addView(TextView(this).apply { text=t; textSize=16f; setTextColor(0xFFFFFFFF.toInt()); setPadding(0,16,0,8) }) }
        label("JARVIS · conectar dispositivo")
        val url = EditText(this).apply { hint="https://seu-servidor ou http://192.168.x.x:8765"; setSingleLine(); setTextColor(-1); setHintTextColor(0xFFAAAAAA.toInt()) }
        val code = EditText(this).apply { hint="Código temporário de 8 dígitos"; setSingleLine(); inputType=2; setTextColor(-1); setHintTextColor(0xFFAAAAAA.toInt()) }
        root.addView(url, LinearLayout.LayoutParams(-1, ViewGroup.LayoutParams.WRAP_CONTENT)); root.addView(code, LinearLayout.LayoutParams(-1, ViewGroup.LayoutParams.WRAP_CONTENT))
        val scan = Button(this).apply { text="Ler QR Code de pareamento"; setOnClickListener { scanner.launch(ScanOptions().setDesiredBarcodeFormats(ScanOptions.QR_CODE).setPrompt("Leia o QR Code exibido no JARVIS").setBeepEnabled(false).setOrientationLocked(false)) } }
        val connect = Button(this).apply { text="Conectar com código"; setOnClickListener { pair(url.text.toString().trim(), code.text.toString().trim(), "Android") } }
        root.addView(scan); root.addView(connect)
        label("O QR Code/código é temporário e de uso único. Use HTTPS em redes públicas. HTTP só deve ser usado em uma rede local privada e confiável.")
        setContentView(root)
    }

    private fun validServer(raw: String): String {
        val u = URI(raw.trim()); require(u.scheme == "https" || u.scheme == "http")
        require(u.host != null && u.userInfo == null && u.query == null && u.fragment == null)
        if (u.scheme == "http") {
            val h = u.host.lowercase(); require(h == "localhost" || h == "10.0.2.2" || h.startsWith("192.168.") || h.startsWith("10.") || h.matches(Regex("172\\.(1[6-9]|2[0-9]|3[01])\\..*")))
        }
        return u.toString().trimEnd('/')
    }

    private fun pair(rawUrl: String, code: String, deviceName: String) {
        val base = try { validServer(rawUrl) } catch (_: Exception) { toast("Endereço inválido. Use HTTPS ou IP privado da rede local."); return }
        if (!code.matches(Regex("\\d{8}"))) { toast("Informe o código de 8 dígitos ou leia o QR Code."); return }
        val body = JSONObject().put("code", code).put("device_name", deviceName).toString().toRequestBody(jsonType)
        val req = Request.Builder().url("$base/api/v4/devices/pair").post(body).build()
        Thread {
            try {
                http.newCall(req).execute().use { response ->
                    val text = response.body?.string().orEmpty(); if (!response.isSuccessful) throw Exception("Pareamento recusado (${response.code}).")
                    val paired = JSONObject(text)
                    val token = paired.getString("session_token")
                    prefs.edit().putString("server_url", base).putString("session_token", token).putString("device_id", paired.optString("device_id")).apply()
                    SyncWorker.schedule(this)
                    runOnUiThread { openJarvis(base, token) }
                }
            } catch (e: Exception) { runOnUiThread { toast(e.message ?: "Falha no pareamento.") } }
        }.start()
    }

    private fun openJarvis(base: String, token: String) {
        val browser = WebView(this).apply {
            settings.javaScriptEnabled = true; settings.domStorageEnabled = true
            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                    val target = request.url
                    val allowed = target.scheme == URI(base).scheme && target.host == URI(base).host && target.port == URI(base).port
                    return !allowed
                }
                override fun onPageFinished(view: WebView, url: String) {
                    try {
                        val current = URI(url); val expected = URI(base)
                        if (current.scheme == expected.scheme && current.host == expected.host && current.port == expected.port) {
                            view.evaluateJavascript("sessionStorage.setItem('jarvis_token', ${JSONObject.quote(token)});", null)
                        }
                    } catch (_: Exception) { }
                }
            }
            loadUrl(base)
        }
        web = browser
        setContentView(browser)
    }

    override fun onBackPressed() { if (web?.canGoBack() == true) web?.goBack() else super.onBackPressed() }
    private fun toast(s: String) = runOnUiThread { Toast.makeText(this, s, Toast.LENGTH_LONG).show() }
}
