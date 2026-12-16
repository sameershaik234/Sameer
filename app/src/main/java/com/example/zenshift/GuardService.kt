package com.example.zenshift

import android.accessibilityservice.AccessibilityService
import android.content.Intent
import android.net.ConnectivityManager
import android.net.Network
import android.net.NetworkCapabilities
import android.net.NetworkRequest
import android.net.wifi.WifiInfo
import android.net.wifi.WifiManager
import android.os.Build
import android.os.SystemClock
import android.view.accessibility.AccessibilityEvent
import androidx.annotation.RequiresApi

/**
 * Watches which app comes to the front and sends you home if the current mode pauses it.
 * Also listens for Wi-Fi changes to run Wi-Fi triggers.
 */
class GuardService : AccessibilityService() {
    private var wifiCallback: WifiCallback? = null
    private var lastBlockAt = 0L
    private var lastSsid: String? = "\u0000"

    override fun onServiceConnected() {
        Store.init(this)
        registerWifi()
    }

    override fun onAccessibilityEvent(e: AccessibilityEvent) {
        if (e.eventType != AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) return
        val pkg = e.packageName?.toString() ?: return
        if (pkg == packageName) return
        val state = Store.active.value ?: return
        val mode = Store.modeById(state.modeId) ?: return

        val locked = System.currentTimeMillis() < state.strictUntil
        val blocked = if (locked) mode.blockedApps + STRICT_EXTRA else mode.blockedApps
        if (pkg !in blocked) return

        val now = SystemClock.elapsedRealtime()
        if (now - lastBlockAt < 800) return
        lastBlockAt = now

        performGlobalAction(GLOBAL_ACTION_HOME)
        startActivity(
            Intent(this, BlockedActivity::class.java)
                .addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK)
                .putExtra("pkg", pkg)
                .putExtra("mode", mode.name)
        )
    }

    override fun onInterrupt() {}

    override fun onDestroy() {
        wifiCallback?.let { runCatching { getSystemService(ConnectivityManager::class.java).unregisterNetworkCallback(it) } }
        super.onDestroy()
    }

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
        /** While a strict mode is locked, Settings is paused too so the guard can't just be switched off. */
        val STRICT_EXTRA = setOf("com.android.settings")
    }
}
