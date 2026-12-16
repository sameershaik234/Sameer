package com.example.zenshift

import android.app.AlarmManager
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.WallpaperManager
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import java.util.Calendar
import kotlin.concurrent.thread

const val SRC_MANUAL = "manual"
const val SRC_TIME = "time"
const val SRC_WIFI = "wifi"

/** Turns modes on and off and applies their phone changes. */
object ModeEngine {
    private const val MANUAL_STRICT_MS = 60 * 60 * 1000L

    /** Returns false if a strict mode is still locked. */
    fun activate(ctx: Context, mode: Mode, source: String): Boolean {
        val app = ctx.applicationContext
        val cur = Store.active.value
        if (cur?.modeId == mode.id) return true
        if (cur != null && System.currentTimeMillis() < cur.strictUntil) return false

        val until = if (!mode.strict) 0L
        else Schedule.endOfCurrentWindow(mode) ?: (System.currentTimeMillis() + MANUAL_STRICT_MS)

        Store.setActive(ActiveState(mode.id, source, until))
        applyDnd(app, mode.dnd, fresh = cur == null)
        mode.wallpaperUri?.let { setWallpaper(app, it) }
        return true
    }

    /** Returns how many ms of strict lock are left (0 means the mode ended). */
    fun deactivate(ctx: Context, force: Boolean = false): Long {
        val app = ctx.applicationContext
        val cur = Store.active.value ?: return 0
        val left = cur.strictUntil - System.currentTimeMillis()
        if (!force && left > 0) return left

        if (!force && cur.source == SRC_TIME) {
            Store.modeById(cur.modeId)?.let { m ->
                Store.snoozeId = m.id
                Store.snoozeUntil = Schedule.endOfCurrentWindow(m) ?: 0
            }
        }
        Store.setActive(null)
        restoreDnd(app)
        Store.defaultWallpaper?.let { setWallpaper(app, it) }
        return 0
    }

    private fun nm(ctx: Context) = ctx.getSystemService(NotificationManager::class.java)

    private fun applyDnd(ctx: Context, on: Boolean, fresh: Boolean) {
        val nm = nm(ctx)
        if (!nm.isNotificationPolicyAccessGranted) return
        if (fresh) Store.savedFilter = nm.currentInterruptionFilter
        nm.setInterruptionFilter(
            if (on) NotificationManager.INTERRUPTION_FILTER_PRIORITY else previousFilter()
        )
    }

    private fun restoreDnd(ctx: Context) {
        val nm = nm(ctx)
        if (nm.isNotificationPolicyAccessGranted) nm.setInterruptionFilter(previousFilter())
    }

    private fun previousFilter() =
        Store.savedFilter.takeIf { it > NotificationManager.INTERRUPTION_FILTER_UNKNOWN }
            ?: NotificationManager.INTERRUPTION_FILTER_ALL

    private fun setWallpaper(ctx: Context, uri: String) = thread {
        runCatching {
            ctx.contentResolver.openInputStream(Uri.parse(uri))?.use {
                WallpaperManager.getInstance(ctx).setStream(it)
            }
        }
    }
}

/** Time windows and the alarms that start and end them. */
object Schedule {
    const val ACTION_START = "com.example.zenshift.START"
    const val ACTION_END = "com.example.zenshift.END"

    fun isActiveNow(m: Mode, now: Calendar = Calendar.getInstance()): Boolean {
        if (!m.hasSchedule) return false
        val s = m.startMin!!
        val e = m.endMin!!
        val min = now.get(Calendar.HOUR_OF_DAY) * 60 + now.get(Calendar.MINUTE)
        val today = now.get(Calendar.DAY_OF_WEEK)
        val yesterday = if (today == Calendar.SUNDAY) Calendar.SATURDAY else today - 1
        return if (s < e) min in s until e && today in m.days
        else (min >= s && today in m.days) || (min < e && yesterday in m.days)
    }

    fun endOfCurrentWindow(m: Mode): Long? =
        if (isActiveNow(m)) nextOccurrence(m.endMin!!, null) else null

    fun nextOccurrence(minOfDay: Int, days: Set<Int>?): Long {
        val now = System.currentTimeMillis()
        val c = Calendar.getInstance().apply {
            set(Calendar.HOUR_OF_DAY, minOfDay / 60)
            set(Calendar.MINUTE, minOfDay % 60)
            set(Calendar.SECOND, 0)
            set(Calendar.MILLISECOND, 0)
        }
        repeat(8) {
            if (c.timeInMillis > now && (days == null || c.get(Calendar.DAY_OF_WEEK) in days)) return c.timeInMillis
            c.add(Calendar.DAY_OF_YEAR, 1)
        }
        return c.timeInMillis
    }

    private fun pending(ctx: Context, m: Mode, start: Boolean): PendingIntent {
        val i = Intent(ctx, TriggerReceiver::class.java)
            .setAction(if (start) ACTION_START else ACTION_END)
            .putExtra("id", m.id)
        return PendingIntent.getBroadcast(
            ctx, m.id.hashCode() * 2 + if (start) 0 else 1, i,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
    }

    fun cancel(ctx: Context, m: Mode) {
        val am = ctx.getSystemService(AlarmManager::class.java)
        am.cancel(pending(ctx, m, true))
        am.cancel(pending(ctx, m, false))
    }

    fun rescheduleAll(ctx: Context) {
        for (m in Store.modes.value) {
            cancel(ctx, m)
            if (!m.hasSchedule) continue
            setAlarm(ctx, nextOccurrence(m.startMin!!, m.days), pending(ctx, m, true))
            setAlarm(ctx, nextOccurrence(m.endMin!!, null), pending(ctx, m, false))
        }
    }

    private fun setAlarm(ctx: Context, at: Long, pi: PendingIntent) {
        val am = ctx.getSystemService(AlarmManager::class.java)
        if (Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms())
            am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pi)
        else
            am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pi)
    }

    /** Catches up if the phone was off or an alarm ran late. */
    fun evaluateNow(ctx: Context) {
        val cur = Store.active.value
        val now = System.currentTimeMillis()
        if (cur == null) {
            Store.modes.value.firstOrNull {
                isActiveNow(it) && !(Store.snoozeId == it.id && now < Store.snoozeUntil)
            }?.let { ModeEngine.activate(ctx, it, SRC_TIME) }
        } else if (cur.source == SRC_TIME) {
            val m = Store.modeById(cur.modeId)
            if (m == null || !isActiveNow(m)) ModeEngine.deactivate(ctx, force = true)
        }
    }
}

class TriggerReceiver : BroadcastReceiver() {
    override fun onReceive(ctx: Context, intent: Intent) {
        Store.init(ctx)
        GuardService.start(ctx)
        val id = intent.getStringExtra("id")
        val mode = id?.let { Store.modeById(it) }
        when (intent.action) {
            Schedule.ACTION_START ->
                if (mode != null && Schedule.isActiveNow(mode)) ModeEngine.activate(ctx, mode, SRC_TIME)
            Schedule.ACTION_END -> {
                val cur = Store.active.value
                if (cur != null && cur.modeId == id && cur.source == SRC_TIME) ModeEngine.deactivate(ctx, force = true)
            }
        }
        Schedule.rescheduleAll(ctx)
        Schedule.evaluateNow(ctx)
    }
}
