package com.example.zenshift

import android.app.Application
import android.content.Context
import android.content.SharedPreferences
import kotlinx.coroutines.flow.MutableStateFlow
import org.json.JSONArray
import org.json.JSONObject
import java.util.Calendar
import java.util.UUID

class ZenshiftApp : Application() {
    override fun onCreate() {
        super.onCreate()
        Store.init(this)
    }
}

/** One phone setup: what gets blocked, silenced and shown, and what turns it on. */
data class Mode(
    val id: String = UUID.randomUUID().toString(),
    val name: String,
    val blockedApps: Set<String> = emptySet(),
    val dnd: Boolean = false,
    val strict: Boolean = false,
    val wallpaperUri: String? = null,
    val startMin: Int? = null,          // minutes after midnight
    val endMin: Int? = null,
    val days: Set<Int> = ALL_DAYS,      // Calendar.SUNDAY..SATURDAY
    val wifiSsid: String? = null,
) {
    val hasSchedule get() = startMin != null && endMin != null && startMin != endMin

    fun toJson(): JSONObject = JSONObject().apply {
        put("id", id)
        put("name", name)
        put("blocked", JSONArray(blockedApps.toList()))
        put("dnd", dnd)
        put("strict", strict)
        put("wallpaper", wallpaperUri ?: JSONObject.NULL)
        put("start", startMin ?: -1)
        put("end", endMin ?: -1)
        put("days", JSONArray(days.toList()))
        put("wifi", wifiSsid ?: JSONObject.NULL)
    }

    companion object {
        val ALL_DAYS = (Calendar.SUNDAY..Calendar.SATURDAY).toSet()
        val WEEKDAYS = (Calendar.MONDAY..Calendar.FRIDAY).toSet()

        fun fromJson(o: JSONObject) = Mode(
            id = o.getString("id"),
            name = o.getString("name"),
            blockedApps = o.optJSONArray("blocked").strings().toSet(),
            dnd = o.optBoolean("dnd"),
            strict = o.optBoolean("strict"),
            wallpaperUri = o.optStringOrNull("wallpaper"),
            startMin = o.optInt("start", -1).takeIf { it >= 0 },
            endMin = o.optInt("end", -1).takeIf { it >= 0 },
            days = o.optJSONArray("days")?.let { a -> (0 until a.length()).map { a.getInt(it) }.toSet() } ?: ALL_DAYS,
            wifiSsid = o.optStringOrNull("wifi"),
        )
    }
}

/** Which mode is on, what turned it on, and (for strict modes) until when it is locked. */
data class ActiveState(val modeId: String, val source: String, val strictUntil: Long)

private fun JSONArray?.strings(): List<String> =
    if (this == null) emptyList() else (0 until length()).map { getString(it) }

private fun JSONObject.optStringOrNull(k: String): String? =
    if (isNull(k)) null else optString(k).ifBlank { null }

/** All app state, kept on-device in SharedPreferences. */
object Store {
    private lateinit var prefs: SharedPreferences
    val modes = MutableStateFlow<List<Mode>>(emptyList())
    val active = MutableStateFlow<ActiveState?>(null)

    @Synchronized
    fun init(ctx: Context) {
        if (::prefs.isInitialized) return
        prefs = ctx.applicationContext.getSharedPreferences("zenshift", Context.MODE_PRIVATE)
        if (!prefs.getBoolean("seeded", false)) {
            saveModes(presets())
            prefs.edit().putBoolean("seeded", true).apply()
        }
        modes.value = loadModes()
        active.value = loadActive()
    }

    fun modeById(id: String) = modes.value.find { it.id == id }

    fun upsert(m: Mode) {
        val list = modes.value.toMutableList()
        val i = list.indexOfFirst { it.id == m.id }
        if (i >= 0) list[i] = m else list += m
        saveModes(list)
    }

    fun delete(id: String) = saveModes(modes.value.filterNot { it.id == id })

    fun setActive(a: ActiveState?) {
        prefs.edit().apply {
            if (a == null) remove("active")
            else putString("active", JSONObject().put("id", a.modeId).put("src", a.source).put("until", a.strictUntil).toString())
        }.apply()
        active.value = a
    }

    var defaultWallpaper: String?
        get() = prefs.getString("defaultWallpaper", null)
        set(v) = prefs.edit().putString("defaultWallpaper", v).apply()

    /** The Do Not Disturb setting from before a mode turned on, so we can put it back. */
    var savedFilter: Int
        get() = prefs.getInt("savedFilter", 0)
        set(v) = prefs.edit().putInt("savedFilter", v).apply()

    /** When you end a scheduled mode by hand, it stays off until its window ends. */
    var snoozeId: String?
        get() = prefs.getString("snoozeId", null)
        set(v) = prefs.edit().putString("snoozeId", v).apply()
    var snoozeUntil: Long
        get() = prefs.getLong("snoozeUntil", 0)
        set(v) = prefs.edit().putLong("snoozeUntil", v).apply()

    private fun saveModes(list: List<Mode>) {
        prefs.edit().putString("modes", JSONArray(list.map { it.toJson() }).toString()).apply()
        modes.value = list
    }

    private fun loadModes(): List<Mode> = runCatching {
        val a = JSONArray(prefs.getString("modes", "[]"))
        (0 until a.length()).map { Mode.fromJson(a.getJSONObject(it)) }
    }.getOrDefault(emptyList())

    private fun loadActive(): ActiveState? = runCatching {
        val o = JSONObject(prefs.getString("active", null) ?: return null)
        ActiveState(o.getString("id"), o.getString("src"), o.optLong("until"))
    }.getOrNull()

    private fun presets() = listOf(
        Mode(name = "Work", dnd = true, startMin = 9 * 60, endMin = 17 * 60, days = Mode.WEEKDAYS),
        Mode(name = "Sleep", dnd = true, startMin = 23 * 60, endMin = 7 * 60),
        Mode(name = "Study", dnd = true),
        Mode(name = "Deep Focus", dnd = true, strict = true),
        Mode(name = "Gym"),
    )
}
