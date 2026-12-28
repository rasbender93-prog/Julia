package org.jarvis.app

import android.app.NotificationChannel
import android.app.NotificationManager
import android.content.Context
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat

object LocalSyncNotifications {
    fun show(context: Context,title: String,body: String) {
        val manager=context.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        if(Build.VERSION.SDK_INT>=26) manager.createNotificationChannel(NotificationChannel("jarvis_sync","JARVIS sincronização",NotificationManager.IMPORTANCE_DEFAULT))
        val n=NotificationCompat.Builder(context,"jarvis_sync").setSmallIcon(android.R.drawable.stat_notify_sync).setContentTitle(title.take(100)).setContentText(body.take(240)).setStyle(NotificationCompat.BigTextStyle().bigText(body.take(1000))).setAutoCancel(true).build()
        try { NotificationManagerCompat.from(context).notify((title+body).hashCode(),n) } catch (_: SecurityException) { }
    }
}
