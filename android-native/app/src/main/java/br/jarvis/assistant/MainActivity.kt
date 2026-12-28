package br.jarvis.assistant

import android.app.Activity
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.Manifest
import android.content.pm.PackageManager
import android.os.Build
import android.provider.OpenableColumns
import android.util.Base64
import android.app.AlertDialog
import android.os.Bundle
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.webkit.SslErrorHandler
import android.net.http.SslError
import android.widget.Toast
import android.webkit.WebSettings
import android.webkit.JavascriptInterface
import android.content.Intent
import android.net.Uri
import androidx.webkit.WebViewAssetLoader
import com.google.zxing.integration.android.IntentIntegrator
import com.google.zxing.integration.android.IntentResult
import org.json.JSONObject
import java.net.HttpURLConnection
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.net.URL
import java.util.concurrent.Executors

class MainActivity : Activity() {
    private lateinit var web: WebView
    private lateinit var assetLoader: WebViewAssetLoader
    private lateinit var sessions: DeviceSessionStore
    private val worker = Executors.newSingleThreadExecutor()
    private var allowedOrigin: String? = null
    @Volatile private var setupVisible: Boolean = true
    @Volatile private var trustedAppVisible: Boolean = false
    private val filePickerRequest = 7431
    private var pendingFileCallback: String? = null
    private val notificationChannelId = "jarvis_julia_updates"

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        sessions = DeviceSessionStore(this)
        ensureNotificationChannel()
        web = WebView(this)
        assetLoader = WebViewAssetLoader.Builder().addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(this)).build()
        web.settings.javaScriptEnabled = true
        web.settings.domStorageEnabled = true
        web.settings.cacheMode = WebSettings.LOAD_DEFAULT
        web.settings.mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
        web.settings.allowFileAccess = false
        web.settings.allowContentAccess = false
        web.webChromeClient = WebChromeClient()
        web.addJavascriptInterface(object {
            @JavascriptInterface fun connect(url: String) { if (setupVisible) runOnUiThread { if (setupVisible) openServer(url) } }
            @JavascriptInterface fun scanPairingQr() { if (setupVisible) runOnUiThread { if (setupVisible) startQrScan() } }
            @JavascriptInterface fun sessionInfo(): String = if (setupVisible) sessions.read()?.let {
                JSONObject().put("device_name", it.optString("device_name")).put("device_id", it.optString("device_id"))
                    .put("outbox_count", it.optJSONArray("outbox")?.length() ?: 0)
                    .put("pending_count", it.optJSONArray("pending_remote")?.length() ?: 0)
                    .put("sync_cursor", it.optLong("sync_cursor", 0L)).toString()
            } ?: "{}" else "{}"
            @JavascriptInterface fun revokeSession() { if (setupVisible) runOnUiThread { confirmRevoke() } }
            @JavascriptInterface fun openPairedServer() { if (setupVisible) runOnUiThread { openPairedServer() } }
            @JavascriptInterface fun syncStatus(callbackId: String) { if (setupVisible) runSync(callbackId, "status") }
            @JavascriptInterface fun syncPull(callbackId: String) { if (setupVisible) runSync(callbackId, "pull") }
            @JavascriptInterface fun queueNote(note: String, callbackId: String) { if (setupVisible) queueNoteOperation(note, callbackId) }
            @JavascriptInterface fun syncPushQueued(callbackId: String) { if (setupVisible) runSync(callbackId, "push") }
            @JavascriptInterface fun markRemoteReviewed(opId: String, callbackId: String) { if (setupVisible) markReviewed(opId, callbackId) }
            @JavascriptInterface fun analyzeCallDescription(description: String, callbackId: String) {
                if (!setupVisible) return
                callback(callbackId, analyzeCallLocally(description))
            }
            @JavascriptInterface fun shareText(text: String) {
                if (!trustedAppVisible || text.isBlank() || text.length > 8000) return
                runOnUiThread {
                    val intent = Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, text)
                    startActivity(Intent.createChooser(intent, "Compartilhar com…"))
                }
            }
            @JavascriptInterface fun pickSharedFile(callbackId: String) {
                if (!trustedAppVisible || !callbackId.matches(Regex("[A-Za-z0-9_-]{1,64}"))) return
                runOnUiThread {
                    pendingFileCallback = callbackId
                    val intent = Intent(Intent.ACTION_OPEN_DOCUMENT).setType("*/*").addCategory(Intent.CATEGORY_OPENABLE)
                    startActivityForResult(intent, filePickerRequest)
                }
            }
            @JavascriptInterface fun showLocalNotification(title: String, body: String): Boolean {
                if (!trustedAppVisible || title.isBlank() || body.isBlank() || title.length > 100 || body.length > 500) return false
                if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) {
                    runOnUiThread { requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 7432) }; return false
                }
                val manager = getSystemService(NOTIFICATION_SERVICE) as NotificationManager
                val notification = Notification.Builder(this@MainActivity, notificationChannelId)
                    .setSmallIcon(android.R.drawable.ic_dialog_info).setContentTitle(title).setContentText(body)
                    .setAutoCancel(true).build()
                manager.notify((System.currentTimeMillis() % Int.MAX_VALUE).toInt(), notification); return true
            }
            @JavascriptInterface fun openHttpsUrl(value: String) {
                if (!trustedAppVisible || value.length > 2048) return
                try {
                    val uri = Uri.parse(value)
                    if (uri.scheme != "https" || uri.host.isNullOrBlank()) return
                    runOnUiThread { startActivity(Intent(Intent.ACTION_VIEW, uri)) }
                } catch (_: Exception) { }
            }
        }, "JarvisNative")
        web.webViewClient = object : WebViewClient() {
            override fun onPageStarted(view: WebView, url: String, favicon: android.graphics.Bitmap?) {
                setupVisible = url.startsWith("https://appassets.androidplatform.net/assets/setup.html")
                val expected = allowedOrigin
                trustedAppVisible = !setupVisible && expected != null && try { originOf(url) == expected } catch (_: Exception) { false }
                super.onPageStarted(view, url, favicon)
            }
            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): android.webkit.WebResourceResponse? {
                val local = assetLoader.shouldInterceptRequest(request.url)
                if (local != null) return local
                val allowed = allowedOrigin
                if (allowed != null && request.url.scheme == "https" && originOf(request.url.toString()) != allowed) {
                    return android.webkit.WebResourceResponse("text/plain", "UTF-8", 403, "Blocked", emptyMap(), ByteArrayInputStream(ByteArray(0)))
                }
                return null
            }
            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                val uri = request.url
                val host = uri.host ?: return true
                if (uri.scheme != "https") return true
                val origin = uri.scheme + "://" + host + (if (uri.port != -1) ":${uri.port}" else "")
                if (allowedOrigin != null && origin != allowedOrigin) return true
                return false
            }
            override fun onReceivedSslError(view: WebView, handler: SslErrorHandler, error: SslError) { handler.cancel() }
        }
        setContentView(web)
        val restored = sessions.read()
        if (restored != null) {
            val server = restored.optString("server_url", "")
            if (server.isNotBlank()) allowedOrigin = originOf(server)
        }
        web.loadUrl("https://appassets.androidplatform.net/assets/setup.html")
    }

    private fun ensureNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val manager = getSystemService(NOTIFICATION_SERVICE) as NotificationManager
            manager.createNotificationChannel(NotificationChannel(notificationChannelId, "Atualizações JARVIS", NotificationManager.IMPORTANCE_DEFAULT))
        }
    }

    private fun startQrScan() {
        IntentIntegrator(this).apply {
            setDesiredBarcodeFormats(IntentIntegrator.QR_CODE)
            setPrompt("Leia o QR Code de pareamento exibido pelo JARVIS")
            setBeepEnabled(false)
            setOrientationLocked(false)
            initiateScan()
        }
    }

    @Deprecated("Deprecated in Java")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        if (requestCode == filePickerRequest) {
            val callbackId = pendingFileCallback; pendingFileCallback = null
            if (resultCode == RESULT_OK && data?.data != null && callbackId != null) {
                try {
                    val uri = data.data!!; val mime = contentResolver.getType(uri) ?: "application/octet-stream"
                    val allowed = setOf("application/pdf", "text/plain", "text/csv", "image/png", "image/jpeg", "image/webp", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "application/vnd.openxmlformats-officedocument.presentationml.presentation")
                    require(mime in allowed) { "Tipo de arquivo não permitido." }
                    val bytes = contentResolver.openInputStream(uri)!!.use { input ->
                        val output = ByteArrayOutputStream(); val buffer = ByteArray(8192); var total = 0
                        while (true) { val n = input.read(buffer); if (n < 0) break; total += n
                            require(total <= 8 * 1024 * 1024) { "Arquivo maior que 8 MB." }; output.write(buffer, 0, n) }
                        output.toByteArray()
                    }
                    require(bytes.isNotEmpty()) { "Arquivo vazio." }
                    var name = "arquivo-compartilhado"
                    contentResolver.query(uri, null, null, null, null)?.use { c -> if (c.moveToFirst()) { val ix=c.getColumnIndex(OpenableColumns.DISPLAY_NAME); if (ix>=0) name=c.getString(ix) ?: name } }
                    val payload = JSONObject().put("name", name).put("mime", mime).put("size", bytes.size).put("data_base64", Base64.encodeToString(bytes, Base64.NO_WRAP))
                    callback(callbackId, payload)
                } catch (e: Exception) { callback(callbackId, JSONObject().put("error", e.message ?: "Falha ao ler arquivo.")) }
            } else if (callbackId != null) callback(callbackId, JSONObject().put("cancelled", true))
            return
        }
        val result: IntentResult? = IntentIntegrator.parseActivityResult(requestCode, resultCode, data)
        if (result != null) {
            val contents = result.contents
            if (contents.isNullOrBlank()) { showMessage("Leitura cancelada."); return }
            redeemQr(contents)
            return
        }
        super.onActivityResult(requestCode, resultCode, data)
    }

    private fun redeemQr(raw: String) {
        worker.execute {
            try {
                val qr = JSONObject(raw)
                require(qr.optString("type") == "jarvis-pair-v1") { "QR Code não reconhecido como pareamento JARVIS." }
                val server = validateServer(qr.getString("server_url"))
                val endpoint = URL(server.trimEnd('/') + "/api/v4/devices/pair")
                val body = JSONObject().put("code", qr.getString("code")).put("device_name", "Android ${android.os.Build.MODEL}")
                val connection = (endpoint.openConnection() as HttpURLConnection).apply {
                    requestMethod = "POST"; connectTimeout = 10000; readTimeout = 15000
                    doOutput = true; setRequestProperty("Content-Type", "application/json")
                }
                connection.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
                val status = connection.responseCode
                val stream = if (status in 200..299) connection.inputStream else connection.errorStream
                val response = stream.bufferedReader().use { it.readText() }
                connection.disconnect()
                if (status !in 200..299) throw IllegalStateException("Pareamento recusado pelo servidor (HTTP $status).")
                val result = JSONObject(response)
                val stored = JSONObject().put("server_url", server)
                    .put("device_id", result.getString("device_id"))
                    .put("device_name", result.optString("device_name", "Android"))
                    .put("session_token", result.getString("session_token"))
                sessions.save(stored)
                runOnUiThread { allowedOrigin = originOf(server); showMessage("Dispositivo pareado. Agora você pode sincronizar ou abrir a interface JARVIS.") }
            } catch (e: Exception) { showMessage(e.message ?: "Não foi possível concluir o pareamento.") }
        }
    }

    private fun openPairedServer() {
        val saved = sessions.read()
        if (saved == null) { showMessage("Este aparelho ainda não está pareado."); return }
        try {
            val server = validateServer(saved.getString("server_url"))
            allowedOrigin = originOf(server)
            web.loadUrl(server)
        } catch (e: Exception) { showMessage(e.message ?: "Servidor configurado inválido.") }
    }

    private fun confirmRevoke() {
        AlertDialog.Builder(this)
            .setTitle("Revogar dispositivo")
            .setMessage("A sessão deste Android será revogada no servidor. Será necessário parear novamente para reconectar. Continuar?")
            .setNegativeButton("Cancelar", null)
            .setPositiveButton("Revogar") { _, _ -> revokeCurrentSession() }
            .show()
    }

    private fun revokeCurrentSession() {
        val saved = sessions.read()
        if (saved == null) { showMessage("Não há dispositivo pareado neste aparelho."); return }
        worker.execute {
            try {
                val url = URL(saved.getString("server_url").trimEnd('/') + "/api/v4/device-session/self")
                val conn = url.openConnection() as HttpURLConnection
                conn.requestMethod = "DELETE"; conn.connectTimeout = 10000; conn.readTimeout = 10000
                conn.setRequestProperty("Authorization", "Bearer ${saved.getString("session_token")}")
                val status = conn.responseCode
                conn.disconnect()
                if (status !in 200..299) throw IllegalStateException("Servidor não confirmou a revogação (HTTP $status).")
                sessions.clear(); allowedOrigin = null
                runOnUiThread { showMessage("Sessão revogada no servidor e removida deste aparelho."); web.loadUrl("https://appassets.androidplatform.net/assets/setup.html") }
            } catch (e: Exception) { showMessage(e.message ?: "Falha ao revogar sessão.") }
        }
    }

    private fun originOf(value: String): String {
        val uri = Uri.parse(value)
        val port = if (uri.port != -1) ":${uri.port}" else ""
        return "${uri.scheme}://${uri.host}$port"
    }

    private fun callback(callbackId: String, value: JSONObject) {
        if (!callbackId.matches(Regex("[A-Za-z0-9_-]{1,64}"))) return
        val encoded = JSONObject.quote(value.toString())
        runOnUiThread { web.evaluateJavascript("window.jarvisNativeResult && window.jarvisNativeResult(${JSONObject.quote(callbackId)}, $encoded)", null) }
    }

    private fun queueNoteOperation(note: String, callbackId: String) {
        val clean = note.trim()
        if (clean.isEmpty() || clean.length > 4000) {
            callback(callbackId, JSONObject().put("ok", false).put("error", "A nota deve ter entre 1 e 4000 caracteres.")); return
        }
        try {
            val saved = sessions.read() ?: throw IllegalStateException("Pareie este dispositivo antes de sincronizar.")
            val outbox = saved.optJSONArray("outbox") ?: org.json.JSONArray()
            if (outbox.length() >= 100) throw IllegalStateException("Fila local cheia. Sincronize antes de adicionar mais operações.")
            val operation = JSONObject()
                .put("op_id", java.util.UUID.randomUUID().toString())
                .put("entity_type", "note")
                .put("entity_id", java.util.UUID.randomUUID().toString())
                .put("base_version", 0)
                .put("payload", JSONObject().put("text", clean).put("created_at", java.time.Instant.now().toString()))
            outbox.put(operation)
            if (outbox.toString().toByteArray(Charsets.UTF_8).size > 64 * 1024) throw IllegalStateException("Fila local atingiu o limite cifrado de 64 KiB.")
            saved.put("outbox", outbox); sessions.save(saved)
            callback(callbackId, JSONObject().put("ok", true).put("queued", outbox.length()))
        } catch (e: Exception) { callback(callbackId, JSONObject().put("ok", false).put("error", e.message ?: "Falha ao enfileirar.")) }
    }

    private fun runSync(callbackId: String, action: String) {
        worker.execute {
            try {
                val saved = sessions.read() ?: throw IllegalStateException("Dispositivo não pareado.")
                val base = saved.getString("server_url").trimEnd('/')
                val token = saved.getString("session_token")
                val path: String
                val method: String
                val body: JSONObject?
                when (action) {
                    "status" -> { path = "/api/v4/device-session/status"; method = "GET"; body = null }
                    "pull" -> {
                        val cursor = saved.optLong("sync_cursor", 0L)
                        path = "/api/v4/device-session/sync/pull?cursor=$cursor&limit=50"; method = "GET"; body = null
                    }
                    "push" -> {
                        val outbox = saved.optJSONArray("outbox") ?: org.json.JSONArray()
                        if (outbox.length() == 0) throw IllegalStateException("A fila local está vazia.")
                        path = "/api/v4/device-session/sync/push"; method = "POST"; body = JSONObject().put("operations", outbox)
                    }
                    else -> throw IllegalArgumentException("Ação de sincronização desconhecida.")
                }
                val conn = (URL(base + path).openConnection() as HttpURLConnection).apply {
                    requestMethod = method; connectTimeout = 10000; readTimeout = 20000
                    setRequestProperty("Authorization", "Bearer $token")
                    setRequestProperty("Accept", "application/json")
                    if (body != null) { doOutput = true; setRequestProperty("Content-Type", "application/json") }
                }
                if (body != null) conn.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
                val status = conn.responseCode
                val stream = if (status in 200..299) conn.inputStream else conn.errorStream
                val raw = stream?.bufferedReader()?.use { it.readText() } ?: "{}"
                conn.disconnect()
                if (status !in 200..299) throw IllegalStateException("Sincronização recusada (HTTP $status): ${raw.take(300)}")
                val result = JSONObject(raw)
                when (action) {
                    "pull" -> {
                        val events = result.optJSONArray("events") ?: org.json.JSONArray()
                        val pending = saved.optJSONArray("pending_remote") ?: org.json.JSONArray()
                        val existing = (0 until pending.length()).mapNotNull { pending.optJSONObject(it)?.optString("op_id") }.toMutableSet()
                        for (i in 0 until events.length()) {
                            val event = events.getJSONObject(i)
                            if (existing.add(event.optString("op_id"))) pending.put(event)
                        }
                        if (pending.toString().toByteArray().size > 64 * 1024) throw IllegalStateException("Revisão local excederia 64 KiB. Revise eventos pendentes antes de buscar mais.")
                        saved.put("pending_remote", pending).put("sync_cursor", result.optLong("next_cursor", saved.optLong("sync_cursor", 0L)))
                        sessions.save(saved)
                        result.put("stored_pending", pending.length()).put("note", "Eventos recebidos e guardados cifrados; nenhum conteúdo foi aplicado automaticamente.")
                    }
                    "push" -> {
                        val done = mutableSetOf<String>()
                        val accepted = result.optJSONArray("accepted_op_ids") ?: org.json.JSONArray()
                        val duplicates = result.optJSONArray("duplicate_op_ids") ?: org.json.JSONArray()
                        for (i in 0 until accepted.length()) done.add(accepted.optString(i))
                        for (i in 0 until duplicates.length()) done.add(duplicates.optString(i))
                        val oldOutbox = saved.optJSONArray("outbox") ?: org.json.JSONArray()
                        val remaining = org.json.JSONArray()
                        for (i in 0 until oldOutbox.length()) {
                            val item = oldOutbox.optJSONObject(i) ?: continue
                            if (!done.contains(item.optString("op_id"))) remaining.put(item)
                        }
                        saved.put("outbox", remaining); sessions.save(saved)
                        result.put("remaining_local", remaining.length())
                    }
                }
                callback(callbackId, JSONObject().put("ok", true).put("action", action).put("data", result))
            } catch (e: Exception) { callback(callbackId, JSONObject().put("ok", false).put("error", e.message ?: "Falha de sincronização.")) }
        }
    }

    private fun analyzeCallLocally(description: String): JSONObject = CallSafetyAnalyzer.analyze(description)

    private fun markReviewed(opId: String, callbackId: String) {
        try {
            val saved = sessions.read() ?: throw IllegalStateException("Dispositivo não pareado.")
            val pending = saved.optJSONArray("pending_remote") ?: org.json.JSONArray()
            val reviewed = saved.optJSONArray("reviewed_remote") ?: org.json.JSONArray()
            val found = (0 until pending.length()).any { pending.optJSONObject(it)?.optString("op_id") == opId }
            if (!found) throw IllegalArgumentException("Evento não encontrado.")
            if ((0 until reviewed.length()).none { reviewed.optString(it) == opId }) reviewed.put(opId)
            saved.put("reviewed_remote", reviewed); sessions.save(saved)
            callback(callbackId, JSONObject().put("ok", true).put("reviewed", reviewed.length()))
        } catch (e: Exception) { callback(callbackId, JSONObject().put("ok", false).put("error", e.message ?: "Falha ao marcar revisão.")) }
    }

    private fun validateServer(value: String): String {
        val uri = Uri.parse(value)
        require(uri.scheme == "https" && !uri.host.isNullOrBlank() && uri.userInfo == null) { "O pareamento exige endereço HTTPS válido." }
        return uri.toString().trimEnd('/')
    }

    private fun openServer(value: String) {
        try {
            val server = validateServer(value)
            allowedOrigin = originOf(server)
            web.loadUrl(server)
        } catch (e: Exception) { showMessage(e.message ?: "Endereço inválido.") }
    }

    private fun showMessage(message: String) { runOnUiThread { web.evaluateJavascript("window.jarvisNativeMessage(${JSONObject.quote(message)})", null) } }

    @Deprecated("Deprecated in Java")
    override fun onBackPressed() { if (::web.isInitialized && web.canGoBack()) web.goBack() else super.onBackPressed() }

    override fun onDestroy() { worker.shutdown(); if (::web.isInitialized) web.destroy(); super.onDestroy() }
}
