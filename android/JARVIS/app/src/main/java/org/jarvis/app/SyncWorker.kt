package org.jarvis.app

import android.content.Context
import androidx.work.*
import androidx.security.crypto.EncryptedSharedPreferences
import androidx.security.crypto.MasterKey
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import okhttp3.MediaType.Companion.toMediaType
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.TimeUnit

/** Durable at-least-once event pull; acknowledgements happen only after local handling. */
class SyncWorker(ctx: Context, params: WorkerParameters) : Worker(ctx, params) {
    override fun doWork(): Result {
        val master = MasterKey.Builder(applicationContext).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build()
        val prefs = EncryptedSharedPreferences.create(applicationContext,"jarvis_secure",master,
            EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,
            EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM)
        val base=prefs.getString("server_url","").orEmpty(); val token=prefs.getString("session_token","").orEmpty()
        if (base.isBlank() || token.isBlank()) return Result.success()
        val client=OkHttpClient.Builder().callTimeout(25,TimeUnit.SECONDS).build()
        return try {
            // Upload encrypted local outbox first. Each event has a stable ID for idempotent retry.
            val outbox=JSONArray(prefs.getString("sync_outbox_v745","[]") ?: "[]")
            val remaining=JSONArray()
            for (i in 0 until outbox.length()) {
                val item=outbox.getJSONObject(i)
                val postBody=JSONObject().put("event_id",item.getString("event_id")).put("type",item.optString("type","workflow_result")).put("payload",item.optJSONObject("payload") ?: JSONObject()).toString().toRequestBody("application/json".toMediaType())
                val post=Request.Builder().url("$base/api/v745/android/events").header("Authorization","Bearer $token").post(postBody).build()
                val sent=client.newCall(post).execute().use { it.isSuccessful }
                if(!sent) remaining.put(item)
            }
            prefs.edit().putString("sync_outbox_v745",remaining.toString()).apply()
            val get=Request.Builder().url("$base/api/v745/android/events?limit=50").header("Authorization","Bearer $token").get().build()
            val events=client.newCall(get).execute().use { r -> if (!r.isSuccessful) throw IllegalStateException("HTTP ${r.code}"); JSONObject(r.body?.string().orEmpty()).optJSONArray("events") ?: JSONArray() }
            val ack=JSONArray()
            for (i in 0 until events.length()) {
                val event=events.getJSONObject(i)
                // Event payloads are data only. Never execute commands received from the server.
                val type=event.optString("type")
                val payload=event.optJSONObject("payload") ?: JSONObject()
                if (type in setOf("notification","workflow_result","file_available")) {
                    val title=payload.optString("title", if(type=="workflow_result") "Resultado JARVIS" else "JARVIS")
                    val body=payload.optString("body",payload.optString("summary","Há uma atualização sincronizada."))
                    LocalSyncNotifications.show(applicationContext,title,body)
                }
                ack.put(event.getString("event_id"))
            }
            if (ack.length()>0) {
                val body=JSONObject().put("event_ids",ack).toString().toRequestBody("application/json".toMediaType())
                val post=Request.Builder().url("$base/api/v745/android/events/ack").header("Authorization","Bearer $token").post(body).build()
                client.newCall(post).execute().use { if(!it.isSuccessful) throw IllegalStateException("ACK HTTP ${it.code}") }
            }
            Result.success()
        } catch (_: Exception) { if (runAttemptCount < 8) Result.retry() else Result.failure() }
    }
    companion object {
        fun enqueueOutbound(context: Context,type: String,payload: JSONObject) {
            require(type in setOf("workflow_result","notification","file_available","sync_receipt"))
            val master=MasterKey.Builder(context).setKeyScheme(MasterKey.KeyScheme.AES256_GCM).build()
            val prefs=EncryptedSharedPreferences.create(context,"jarvis_secure",master,EncryptedSharedPreferences.PrefKeyEncryptionScheme.AES256_SIV,EncryptedSharedPreferences.PrefValueEncryptionScheme.AES256_GCM)
            val queue=JSONArray(prefs.getString("sync_outbox_v745","[]") ?: "[]")
            queue.put(JSONObject().put("event_id",java.util.UUID.randomUUID().toString()).put("type",type).put("payload",payload))
            prefs.edit().putString("sync_outbox_v745",queue.toString()).apply()
            schedule(context)
        }
        fun schedule(context: Context) {
            val constraints=Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build()
            val periodic=PeriodicWorkRequestBuilder<SyncWorker>(15,TimeUnit.MINUTES).setConstraints(constraints).build()
            WorkManager.getInstance(context).enqueueUniquePeriodicWork("jarvis-sync-v745",ExistingPeriodicWorkPolicy.UPDATE,periodic)
            val once=OneTimeWorkRequestBuilder<SyncWorker>().setConstraints(constraints).build()
            WorkManager.getInstance(context).enqueueUniqueWork("jarvis-sync-now-v745",ExistingWorkPolicy.KEEP,once)
        }
    }
}
