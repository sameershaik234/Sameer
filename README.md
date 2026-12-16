# Zenshift

An original focus-modes app for Android: one phone setup per part of your day.

## What it does
- **Modes**: Work, Sleep, Study, Deep Focus and Gym come built in, and you can add as many as you like.
- **Per mode**: pause chosen apps, turn on Do Not Disturb, change the wallpaper, and turn on Strict.
- **Triggers**: a time window on chosen days, or joining a named Wi-Fi network. You can also start a mode by hand.
- **Strict**: a strict mode can't be ended early. It locks until its schedule ends, or for 1 hour if you started it by hand. Settings is paused too while it's locked.
- **Default wallpaper**: put back when a mode ends.
- Everything stays on the phone. There's no account, network code or analytics.

## Build and run
1. Open this folder in Android Studio (Ladybug or newer) and let Gradle sync. If it asks, let it create the Gradle wrapper.
2. Connect your phone with USB debugging turned on, then press **Run**.
3. In the app, tap each **Allow** button in "Finish setup":
   - Accessibility → *Zenshift app guard* (needed for app blocking and Wi-Fi triggers)
   - Do Not Disturb access
   - Location, then **Allow all the time** (Android only shares the Wi-Fi name this way)
   - Alarms & reminders (Android 12+), so schedules start on the minute

## Files
| File | Purpose |
|---|---|
| `Model.kt` | `Mode` data, the on-device `Store`, and the built-in presets |
| `Engine.kt` | `ModeEngine` (DND, wallpaper, strict lock) and `Schedule` (time windows, alarms, `TriggerReceiver`) |
| `GuardService.kt` | Accessibility service that pauses blocked apps and watches Wi-Fi |
| `BlockedActivity.kt` | The "Not right now" screen |
| `MainActivity.kt` | Compose UI: home, setup checklist, mode editor |

## Not included yet
- Location (geofence) triggers
- Custom home-screen layouts and widgets per mode. That needs a full launcher app.
- Double-tap-to-sleep and other gestures

## Notes
- If you plan to publish on Google Play, Play has strict rules for apps that use the Accessibility API. You'd need to fill in the Accessibility declaration and show a clear in-app explanation before sending users to the setting.
- If you get stuck in a strict mode, the lock ends at the time shown on the home screen.
