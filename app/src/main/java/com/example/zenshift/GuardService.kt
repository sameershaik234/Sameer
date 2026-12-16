package com.example.zenshift

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.app.usage.UsageEvents
import android.app.usage.UsageStatsManager
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.net.ConnectivityManager
import android.net.Network
import android.net.NetworkCapabilities
import android.net.NetworkRequest
import android.net.wifi.WifiInfo
import android.net.wifi.WifiManager
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.SystemClock
import androidx.annotation.RequiresApi
import androidx.core.app.ServiceCompat

/**
 * Lite guard: a small background service (shown as a quiet notification) that
 * - checks which app is in front using Android's usage data, and covers paused apps
 * - listens for Wi-Fi changes to run Wi-Fi triggers.
 * It doesn't use Accessibility, so Play Protect allows sideloading it.
 */
class GuardService : Service() {
    private val handler = Handler(Looper.getMainLooper())
    private var wifiCallback: WifiCallback? = null
    private var lastBlockAt = 0L
    private var lastSsid: String? = "\u0000"
    private var foreground: String? = null
    private var lastQuery = System.currentTimeMillis() - 5_000

    private val poll = object : Runnable {
        override fun run() {
            runCatching { checkForeground() }
            handler.postDelayed(this, 700)
        }
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        Store.init(this)
        val nm = getSystemService(NotificationManager::class.java)
        nm.createNotificationChannel(
            NotificationChannel(CHANNEL, "Zenshift running", NotificationManager.IMPORTANCE_MIN)
        )
        ServiceCompat.startForeground(
            this, 1, buildNotification(),
            if (Build.VERSION.SDK_INT >= 34) ServiceInfo.FOREGROUND_SERVICE_TYPE_SPECIAL_USE else 0
        )
        registerWifi()
        handler.post(poll)
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int) = START_STICKY

    override fun onDestroy() {
        handler.removeCallbacks(poll)
        wifiCallback?.let { runCatching { getSystemService(ConnectivityManager::class.java).unregisterNetworkCallback(it) } }
        super.onDestroy()
    }

    private fun buildNotification(): Notification {
        val open = PendingIntent.getActivity(
            this, 0, Intent(this, MainActivity::class.java), PendingIntent.FLAG_IMMUTABLE
        )
        return Notification.Builder(this, CHANNEL)
            .setSmallIcon(R.drawable.ic_launcher)
            .setContentTitle("Zenshift is keeping your modes running")
            .setContentIntent(open)
            .setOngoing(true)
            .build()
    }

    // ---------- app pausing ----------

    private fun checkForeground() {
        val state = Store.active.value ?: return
        val mode = Store.modeById(state.modeId) ?: return
        val locked = System.currentTimeMillis() < state.strictUntil
        val blocked = if (locked) mode.blockedApps + STRICT_EXTRA else mode.blockedApps
        if (blocked.isEmpty()) return

        val usm = getSystemService(UsageStatsManager::class.java)
        val now = System.currentTimeMillis()
        val events = usm.queryEvents(lastQuery - 1_000, now)
        lastQuery = now
        val e = UsageEvents.Event()
        while (events.hasNextEvent()) {
            events.getNextEvent(e)
            if (e.eventType == RESUMED) foreground = e.packageName
        }
        val pkg = foreground ?: return
        if (pkg == packageName || pkg !in blocked) return

        val t = SystemClock.elapsedRealtime()
        if (t - lastBlockAt < 1_500) return
        lastBlockAt = t
        startActivity(
            Intent(this, BlockedActivity::class.java)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK)
                .putExtra("pkg", pkg)
                .putExtra("mode", mode.name)
        )
    }

    // ---------- Wi-Fi triggers ----------

    private fun registerWifi() {
        val cm = getSystemService(ConnectivityManager::class.java)
        val req = NetworkRequest.Builder().addTransportType(NetworkCapabilities.TRANSPORT_WIFI).build()
        val cb = if (Build.VERSION.SDK_INT >= 31)
            WifiCallback(ConnectivityManager.NetworkCallback.FLAG_INCLUDE_LOCATION_INFO)
        else WifiCallback()
        runCatching { cm.registerNetworkCallback(req, cb); wifiCallback = cb }
    }

    @Suppress("DEPRECATION")
    private fun readSsid(caps: NetworkCapabilities): String? {
        val info = (if (Build.VERSION.SDK_INT >= 29) caps.transportInfo as? WifiInfo else null)
            ?: applicationContext.getSystemService(WifiManager::class.java)?.connectionInfo
        return info?.ssid?.trim('"')?.takeIf { it.isNotBlank() && it != "<unknown ssid>" }
    }

    @Synchronized
    private fun onSsid(ssid: String?) {
        if (ssid == lastSsid) return
        lastSsid = ssid
        val cur = Store.active.value
        val match = ssid?.let { s -> Store.modes.value.firstOrNull { it.wifiSsid.equals(s, ignoreCase = true) } }
        if (match != null) {
            if (cur == null || cur.source == SRC_WIFI) ModeEngine.activate(this, match, SRC_WIFI)
        } else if (cur?.source == SRC_WIFI) {
            ModeEngine.deactivate(this, force = true)
        }
    }

    private inner class WifiCallback : ConnectivityManager.NetworkCallback {
        constructor() : super()
        @RequiresApi(31) constructor(flags: Int) : super(flags)

        override fun onCapabilitiesChanged(network: Network, caps: NetworkCapabilities) {
            readSsid(caps)?.let { onSsid(it) }
        }

        override fun onLost(network: Network) = onSsid(null)
    }

    companion object {
        private const val CHANNEL = "guard"
        private const val RESUMED = 1 // UsageEvents.Event.ACTIVITY_RESUMED / MOVE_TO_FOREGROUND

        /** While a strict mode is locked, Settings is paused too. */
        val STRICT_EXTRA = setOf("com.android.settings")

        fun start(ctx: Context) {
            runCatching {
                ctx.startForegroundService(Intent(ctx, GuardService::class.java))
            }
        }
    }
}
