@file:OptIn(ExperimentalMaterial3Api::class)

package com.example.zenshift

import android.Manifest
import android.app.AlarmManager
import android.app.AppOpsManager
import android.app.NotificationManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.Process
import android.provider.Settings
import android.widget.Toast
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import java.util.Calendar

class MainActivity : ComponentActivity() {
    private val resumeTick = mutableIntStateOf(0)

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { ZenTheme { App(resumeTick.intValue) } }
    }

    override fun onResume() {
        super.onResume()
        resumeTick.intValue++
        Schedule.rescheduleAll(this)
        Schedule.evaluateNow(this)
        GuardService.start(this)
    }
}

// ---------- theme ----------

@Composable
fun ZenTheme(content: @Composable () -> Unit) {
    val light = lightColorScheme(
        primary = Color(0xFF0F766E), onPrimary = Color.White,
        primaryContainer = Color(0xFFCCFBF1), onPrimaryContainer = Color(0xFF042F2E),
        secondaryContainer = Color(0xFFE2F3F1),
        background = Color(0xFFF7FAF9), surface = Color(0xFFF7FAF9),
    )
    val dark = darkColorScheme(
        primary = Color(0xFF5EEAD4), onPrimary = Color(0xFF042F2E),
        primaryContainer = Color(0xFF134E4A), onPrimaryContainer = Color(0xFFCCFBF1),
    )
    MaterialTheme(colorScheme = if (isSystemInDarkTheme()) dark else light, content = content)
}

// ---------- navigation ----------

@Composable
fun App(tick: Int) {
    var editing by remember { mutableStateOf<Mode?>(null) }
    val e = editing
    if (e != null) {
        BackHandler { editing = null }
        EditScreen(e, onDone = { editing = null })
    } else {
        HomeScreen(tick, onEdit = { editing = it })
    }
}

// ---------- home ----------

@Composable
fun HomeScreen(tick: Int, onEdit: (Mode) -> Unit) {
    val ctx = LocalContext.current
    val modes by Store.modes.collectAsState()
    val active by Store.active.collectAsState()
    var defaultWp by remember { mutableStateOf(Store.defaultWallpaper) }
    val pickDefault = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        uri?.let { persist(ctx, it); Store.defaultWallpaper = it.toString(); defaultWp = it.toString() }
    }

    Scaffold(
        topBar = { TopAppBar(title = { Text("Zenshift") }) },
        floatingActionButton = {
            ExtendedFloatingActionButton(onClick = { onEdit(Mode(name = "")) }) { Text("New mode") }
        },
    ) { pad ->
        LazyColumn(
            Modifier.padding(pad).fillMaxSize(),
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            item { ActiveBanner(active, modes) }
            item { PermissionsCard(tick) }
            item {
                Card(Modifier.fillMaxWidth()) {
                    Row(Modifier.padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
                        Column(Modifier.weight(1f)) {
                            Text("Default wallpaper", style = MaterialTheme.typography.titleSmall)
                            Text(
                                "Put back when a mode ends",
                                style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                        TextButton(onClick = { pickDefault.launch(arrayOf("image/*")) }) {
                            Text(if (defaultWp != null) "Change" else "Choose")
                        }
                    }
                }
            }
            item { Text("Modes", style = MaterialTheme.typography.titleMedium, modifier = Modifier.padding(top = 8.dp)) }
            items(modes, key = { it.id }) { m ->
                ModeCard(m, isActive = active?.modeId == m.id, onEdit = { onEdit(m) })
            }
            item { Spacer(Modifier.height(80.dp)) }
        }
    }
}

@Composable
fun ActiveBanner(active: ActiveState?, modes: List<Mode>) {
    val ctx = LocalContext.current
    val m = active?.let { a -> modes.find { it.id == a.modeId } }
    Card(
        Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = if (m != null) MaterialTheme.colorScheme.primaryContainer
            else MaterialTheme.colorScheme.surfaceVariant
        ),
    ) {
        Column(Modifier.padding(20.dp)) {
            if (m != null && active != null) {
                Text("${m.name} is on", style = MaterialTheme.typography.headlineSmall)
                val how = when (active.source) {
                    SRC_TIME -> "Started by schedule"
                    SRC_WIFI -> "Started by Wi-Fi"
                    else -> "Started by you"
                }
                val lock = if (active.strictUntil > System.currentTimeMillis())
                    " · Locked until ${clock(active.strictUntil)}" else ""
                Text(how + lock, style = MaterialTheme.typography.bodyMedium)
                Spacer(Modifier.height(12.dp))
                Button(onClick = {
                    val left = ModeEngine.deactivate(ctx)
                    if (left > 0) toast(ctx, "Strict mode: ${left / 60000 + 1} min left")
                }) { Text("End mode") }
            } else {
                Text("No mode on", style = MaterialTheme.typography.headlineSmall)
                Text(
                    "Start one below, or let a schedule or Wi-Fi network start it for you.",
                    style = MaterialTheme.typography.bodyMedium,
                )
            }
        }
    }
}

@Composable
fun PermissionsCard(tick: Int) {
    val ctx = LocalContext.current
    val locLauncher = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) {}

    val notifLauncher = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) {}
    val usage = remember(tick) { hasUsageAccess(ctx) }
    val overlay = remember(tick) { Settings.canDrawOverlays(ctx) }
    val notif = remember(tick) { Build.VERSION.SDK_INT < 33 || granted(ctx, Manifest.permission.POST_NOTIFICATIONS) }
    val dnd = remember(tick) { ctx.getSystemService(NotificationManager::class.java).isNotificationPolicyAccessGranted }
    val fineLoc = remember(tick) { granted(ctx, Manifest.permission.ACCESS_FINE_LOCATION) }
    val bgLoc = remember(tick) { Build.VERSION.SDK_INT < 29 || granted(ctx, Manifest.permission.ACCESS_BACKGROUND_LOCATION) }
    val exact = remember(tick) {
        Build.VERSION.SDK_INT < 31 || ctx.getSystemService(AlarmManager::class.java).canScheduleExactAlarms()
    }
    if (usage && overlay && notif && dnd && fineLoc && bgLoc && exact) return

    Card(Modifier.fillMaxWidth()) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("Finish setup", style = MaterialTheme.typography.titleMedium)
            PermRow("See which app is open", "Usage access → Zenshift", usage) {
                ctx.startActivity(Intent(Settings.ACTION_USAGE_ACCESS_SETTINGS))
            }
            PermRow("Cover paused apps", "Display over other apps", overlay) {
                ctx.startActivity(
                    Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:${ctx.packageName}"))
                )
            }
            if (Build.VERSION.SDK_INT >= 33) {
                PermRow("Keep running", "Allow notifications", notif) {
                    notifLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
                }
            }
            PermRow("Do Not Disturb", "Allow Zenshift to change it", dnd) {
                ctx.startActivity(Intent(Settings.ACTION_NOTIFICATION_POLICY_ACCESS_SETTINGS))
            }
            PermRow("Wi-Fi name", "Location, then \"Allow all the time\"", fineLoc && bgLoc) {
                if (!fineLoc) locLauncher.launch(Manifest.permission.ACCESS_FINE_LOCATION)
                else ctx.startActivity(
                    Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:${ctx.packageName}"))
                )
            }
            if (Build.VERSION.SDK_INT >= 31) {
                PermRow("On-time schedules", "Alarms & reminders", exact) {
                    ctx.startActivity(
                        Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM, Uri.parse("package:${ctx.packageName}"))
                    )
                }
            }
        }
    }
}

@Composable
fun PermRow(title: String, hint: String, ok: Boolean, onFix: () -> Unit) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text(title, style = MaterialTheme.typography.bodyLarge)
            Text(hint, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        if (ok) Text("Done", color = MaterialTheme.colorScheme.primary)
        else FilledTonalButton(onClick = onFix) { Text("Allow") }
    }
}

@Composable
fun ModeCard(m: Mode, isActive: Boolean, onEdit: () -> Unit) {
    val ctx = LocalContext.current
    Card(onClick = onEdit, modifier = Modifier.fillMaxWidth()) {
        Row(Modifier.padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text(m.name, style = MaterialTheme.typography.titleMedium)
                Text(summary(m), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            if (isActive) {
                Text("On", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelLarge)
            } else {
                FilledTonalButton(onClick = {
                    if (!ModeEngine.activate(ctx, m, SRC_MANUAL)) toast(ctx, "The current strict mode is still locked")
                }) { Text("Start") }
            }
        }
    }
}

// ---------- edit ----------

data class AppInfo(val pkg: String, val label: String)

@Composable
fun EditScreen(initial: Mode, onDone: () -> Unit) {
    val ctx = LocalContext.current
    val isNew = remember { Store.modeById(initial.id) == null }

    var name by remember { mutableStateOf(initial.name) }
    var dnd by remember { mutableStateOf(initial.dnd) }
    var strict by remember { mutableStateOf(initial.strict) }
    var wallpaper by remember { mutableStateOf(initial.wallpaperUri) }
    var scheduled by remember { mutableStateOf(initial.hasSchedule) }
    var start by remember { mutableStateOf(initial.startMin?.let(::fmt) ?: "09:00") }
    var end by remember { mutableStateOf(initial.endMin?.let(::fmt) ?: "17:00") }
    var days by remember { mutableStateOf(initial.days) }
    var wifi by remember { mutableStateOf(initial.wifiSsid ?: "") }
    var blocked by remember { mutableStateOf(initial.blockedApps) }
    var query by remember { mutableStateOf("") }
    val apps by produceState(emptyList<AppInfo>()) { value = loadApps(ctx) }

    val pickWp = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        uri?.let { persist(ctx, it); wallpaper = it.toString() }
    }

    fun save() {
        val s = parseTime(start)
        val e = parseTime(end)
        if (name.isBlank()) return toast(ctx, "Give the mode a name")
        if (scheduled && (s == null || e == null || s == e)) return toast(ctx, "Use times like 09:00 and 17:00")
        if (scheduled && days.isEmpty()) return toast(ctx, "Pick at least one day")
        val m = initial.copy(
            name = name.trim(), dnd = dnd, strict = strict, wallpaperUri = wallpaper,
            startMin = if (scheduled) s else null, endMin = if (scheduled) e else null,
            days = days, wifiSsid = wifi.trim().ifBlank { null }, blockedApps = blocked,
        )
        Store.upsert(m)
        Schedule.rescheduleAll(ctx)
        Schedule.evaluateNow(ctx)
        onDone()
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(if (isNew) "New mode" else "Edit mode") },
                navigationIcon = { TextButton(onClick = onDone) { Text("Cancel") } },
                actions = { TextButton(onClick = { save() }) { Text("Save") } },
            )
        }
    ) { pad ->
        LazyColumn(
            Modifier.padding(pad).fillMaxSize(),
            contentPadding = PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            item {
                OutlinedTextField(
                    value = name, onValueChange = { name = it },
                    label = { Text("Name") }, singleLine = true, modifier = Modifier.fillMaxWidth(),
                )
            }
            item { SwitchRow("Do Not Disturb", "Quiet everything except priority", dnd) { dnd = it } }
            item {
                SwitchRow(
                    "Strict", "Can't end early. Settings is paused too. Started by hand, it locks for 1 hour.", strict
                ) { strict = it }
            }
            item {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text("Wallpaper", style = MaterialTheme.typography.bodyLarge)
                        Text(
                            if (wallpaper != null) "Changes when this mode starts" else "Keep the current one",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                    if (wallpaper != null) TextButton(onClick = { wallpaper = null }) { Text("Clear") }
                    TextButton(onClick = { pickWp.launch(arrayOf("image/*")) }) { Text("Choose") }
                }
            }

            item { Section("Schedule") }
            item { SwitchRow("Start on a schedule", "Turns on and off by itself", scheduled) { scheduled = it } }
            if (scheduled) {
                item {
                    Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        OutlinedTextField(start, { start = it }, label = { Text("From") }, singleLine = true, modifier = Modifier.weight(1f))
                        OutlinedTextField(end, { end = it }, label = { Text("To") }, singleLine = true, modifier = Modifier.weight(1f))
                    }
                }
                item {
                    Row(
                        Modifier.horizontalScroll(rememberScrollState()),
                        horizontalArrangement = Arrangement.spacedBy(4.dp),
                    ) {
                        DAY_ORDER.forEach { (d, label) ->
                            FilterChip(
                                selected = d in days,
                                onClick = { days = if (d in days) days - d else days + d },
                                label = { Text(label) },
                            )
                        }
                    }
                }
            }

            item { Section("Wi-Fi") }
            item {
                OutlinedTextField(
                    value = wifi, onValueChange = { wifi = it },
                    label = { Text("Start when connected to (network name)") },
                    singleLine = true, modifier = Modifier.fillMaxWidth(),
                )
            }

            item { Section("Pause apps (${blocked.size})") }
            item {
                OutlinedTextField(
                    value = query, onValueChange = { query = it },
                    label = { Text("Search apps") }, singleLine = true, modifier = Modifier.fillMaxWidth(),
                )
            }
            val shown = apps.filter { query.isBlank() || it.label.contains(query, ignoreCase = true) }
            items(shown, key = { it.pkg }) { app ->
                val on = app.pkg in blocked
                Row(
                    Modifier.fillMaxWidth().clickable { blocked = if (on) blocked - app.pkg else blocked + app.pkg },
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Checkbox(checked = on, onCheckedChange = { blocked = if (it) blocked + app.pkg else blocked - app.pkg })
                    Text(app.label)
                }
            }

            if (!isNew) {
                item {
                    Spacer(Modifier.height(16.dp))
                    OutlinedButton(
                        onClick = {
                            if (Store.active.value?.modeId == initial.id) {
                                if (ModeEngine.deactivate(ctx) > 0) return@OutlinedButton toast(ctx, "Can't delete a locked strict mode")
                            }
                            Schedule.cancel(ctx, initial)
                            Store.delete(initial.id)
                            onDone()
                        },
                        colors = ButtonDefaults.outlinedButtonColors(contentColor = MaterialTheme.colorScheme.error),
                        modifier = Modifier.fillMaxWidth(),
                    ) { Text("Delete mode") }
                }
            }
            item { Spacer(Modifier.height(32.dp)) }
        }
    }
}

@Composable
fun Section(title: String) =
    Text(title, style = MaterialTheme.typography.titleMedium, modifier = Modifier.padding(top = 16.dp))

@Composable
fun SwitchRow(title: String, hint: String, checked: Boolean, onChange: (Boolean) -> Unit) {
    Row(Modifier.fillMaxWidth().clickable { onChange(!checked) }.padding(vertical = 4.dp), verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text(title, style = MaterialTheme.typography.bodyLarge)
            Text(hint, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        Switch(checked = checked, onCheckedChange = onChange)
    }
}

// ---------- helpers ----------

val DAY_ORDER = listOf(
    Calendar.MONDAY to "M", Calendar.TUESDAY to "T", Calendar.WEDNESDAY to "W", Calendar.THURSDAY to "T",
    Calendar.FRIDAY to "F", Calendar.SATURDAY to "S", Calendar.SUNDAY to "S",
)

fun fmt(min: Int) = "%02d:%02d".format(min / 60, min % 60)

fun clock(ms: Long): String {
    val c = Calendar.getInstance().apply { timeInMillis = ms }
    return fmt(c.get(Calendar.HOUR_OF_DAY) * 60 + c.get(Calendar.MINUTE))
}

fun parseTime(s: String): Int? {
    val p = s.trim().split(':', '.')
    if (p.size != 2) return null
    val h = p[0].toIntOrNull() ?: return null
    val m = p[1].toIntOrNull() ?: return null
    return if (h in 0..23 && m in 0..59) h * 60 + m else null
}

fun summary(m: Mode): String {
    val parts = mutableListOf<String>()
    if (m.hasSchedule) {
        val d = if (m.days == Mode.ALL_DAYS) "daily" else if (m.days == Mode.WEEKDAYS) "weekdays"
        else DAY_ORDER.filter { it.first in m.days }.joinToString("") { it.second }
        parts += "${fmt(m.startMin!!)}–${fmt(m.endMin!!)} $d"
    }
    m.wifiSsid?.let { parts += "Wi-Fi: $it" }
    if (m.blockedApps.isNotEmpty()) parts += "${m.blockedApps.size} apps paused"
    if (m.dnd) parts += "DND"
    if (m.strict) parts += "Strict"
    return parts.joinToString(" · ").ifEmpty { "Start by hand" }
}

fun toast(ctx: Context, msg: String) = Toast.makeText(ctx, msg, Toast.LENGTH_SHORT).show()

fun granted(ctx: Context, perm: String) =
    ContextCompat.checkSelfPermission(ctx, perm) == PackageManager.PERMISSION_GRANTED

fun persist(ctx: Context, uri: Uri) {
    runCatching { ctx.contentResolver.takePersistableUriPermission(uri, Intent.FLAG_GRANT_READ_URI_PERMISSION) }
}

@Suppress("DEPRECATION")
fun hasUsageAccess(ctx: Context): Boolean {
    val ops = ctx.getSystemService(AppOpsManager::class.java)
    val mode = if (Build.VERSION.SDK_INT >= 29)
        ops.unsafeCheckOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS, Process.myUid(), ctx.packageName)
    else ops.checkOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS, Process.myUid(), ctx.packageName)
    return mode == AppOpsManager.MODE_ALLOWED
}

@Suppress("DEPRECATION")
fun loadApps(ctx: Context): List<AppInfo> {
    val pm = ctx.packageManager
    val i = Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER)
    return pm.queryIntentActivities(i, 0)
        .map { AppInfo(it.activityInfo.packageName, it.loadLabel(pm).toString()) }
        .filter { it.pkg != ctx.packageName }
        .distinctBy { it.pkg }
        .sortedBy { it.label.lowercase() }
}
